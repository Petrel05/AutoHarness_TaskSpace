from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from collections import deque
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hmac
import json
import mimetypes
from pathlib import Path
import re
import threading
import time
import traceback
from typing import Any, Sequence
from urllib.parse import unquote, urlparse
from uuid import uuid4

from .cases import ScriptCase
from .clients import BaseLLMClient, LLMResponse, Message, OpenAICompatibleClient
from .evaluation import long30_run_workflow_file
from .rubric import ensure_rubric
from .usage import TokenUsage


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSET_ROOT = Path(__file__).with_name("creator_web_assets")
DEFAULT_WORKFLOW = PROJECT_ROOT / "workflows" / "long30_v18_invariant_workflow.py"
DEFAULT_RUBRIC = PROJECT_ROOT / "script_rubric_v1.json"
DEFAULT_RUNS_ROOT = PROJECT_ROOT / "runs" / "creator_web"
WORKFLOW_NAME = "long30_v18_invariant_fact_assertion"
MAX_REQUEST_BYTES = 1_000_000
DEFAULT_RATE_LIMIT_PER_MINUTE = 120


class JobInputError(ValueError):
    pass


class CancelledRun(RuntimeError):
    pass


@dataclass(frozen=True)
class HumanGateSpec:
    stage: str
    title: str
    description: str
    allow_feedback: bool
    feedback_placeholder: str = ""
    mode: str = "review_current"


class JobControl:
    """Coordinates one worker thread with explicit browser approvals."""

    def __init__(
        self,
        *,
        manager: "CreatorJobManager",
        job_id: str,
        cancel_event: threading.Event,
        manual: bool,
        review_replay_purpose: str | None = None,
    ) -> None:
        self.manager = manager
        self.job_id = job_id
        self.cancel_event = cancel_event
        self.manual = bool(manual)
        self._condition = threading.Condition()
        self._response: tuple[str, str, str] | None = None
        self._pending_feedback = ""
        self._review_replay_purpose = str(review_replay_purpose or "")
        self._review_replay_consumed = False

    def prepare_call(
        self,
        *,
        purpose: str,
        messages: Sequence[Message],
        gate_before: bool = False,
    ) -> list[Message]:
        if self.cancel_event.is_set():
            raise CancelledRun("任务已由用户取消")
        prepared = [dict(message) for message in messages]
        if gate_before and self.manual:
            spec = human_gate_spec(purpose)
            if spec is not None:
                gate = self._make_gate(purpose=purpose, spec=spec, mode="confirm_only")
                action, feedback = self._wait_for_gate(gate)
                self.manager._close_human_gate(
                    self.job_id,
                    gate,
                    action=action,
                    feedback=feedback,
                    cancelled=False,
                )

        feedback = ""
        with self._condition:
            if self._pending_feedback and _purpose_accepts_pending_feedback(purpose):
                feedback = self._pending_feedback
                self._pending_feedback = ""
        if feedback:
            prepared = _append_human_feedback(prepared, feedback)
        return prepared

    def review_completion(
        self,
        *,
        purpose: str,
        messages: Sequence[Message],
        response: LLMResponse,
        client: BaseLLMClient,
        temperature: float,
        max_tokens: int | None,
    ) -> LLMResponse:
        """Pause after a stage and optionally replace that stage's output.

        Revisions happen before the workflow receives and parses the result, so
        the existing workflow state machine and downstream decisions stay
        untouched.
        """

        if self.cancel_event.is_set():
            raise CancelledRun("任务已由用户取消")
        spec = human_gate_spec(purpose) if self.manual else None
        if spec is None or spec.mode == "confirm_only":
            return response

        current = response
        combined_usage = TokenUsage(**response.usage.as_dict())
        revision_count = 0
        while True:
            can_revise = spec.mode == "review_current" and revision_count < 3
            mode = spec.mode if can_revise or spec.mode == "route_next" else "confirm_only"
            description = spec.description
            if spec.mode == "review_current" and not can_revise:
                description = "当前阶段已经按人工意见修改 3 次。请确认这个版本后进入下一阶段。"
            gate = self._make_gate(
                purpose=purpose,
                spec=spec,
                mode=mode,
                output_text=current.text,
                revision_count=revision_count,
                allow_feedback=spec.allow_feedback and mode != "confirm_only",
                description=description,
            )
            action, feedback = self._wait_for_gate(gate)
            self.manager._close_human_gate(
                self.job_id,
                gate,
                action=action,
                feedback=feedback,
                cancelled=False,
            )

            if mode == "route_next":
                if feedback:
                    with self._condition:
                        self._pending_feedback = feedback
                return current
            if action != "revise_current":
                return current

            revision_count += 1
            revision_messages = [dict(message) for message in messages]
            revision_messages.extend(
                [
                    {"role": "assistant", "content": current.text},
                    {
                        "role": "user",
                        "content": (
                            "【人工要求：修改当前阶段】\n"
                            f"{feedback}\n\n"
                            "请依据这条意见重做当前阶段，并输出修改后的完整结果。保持原阶段的 JSON/文本格式、"
                            "字段和范围；不得改动 planning contract、全局不变量或已经提交的硬事实。"
                            "不要解释修改过程，只输出可直接替换当前阶段的完整内容。"
                        ),
                    },
                ]
            )
            self.manager._record_human_revision(
                self.job_id,
                purpose=purpose,
                revision_count=revision_count,
                status="start",
            )
            revised = client.complete(
                revision_messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            if self.cancel_event.is_set():
                raise CancelledRun("任务已由用户取消")
            combined_usage.add(revised.usage)
            current = LLMResponse(
                text=revised.text,
                usage=TokenUsage(**combined_usage.as_dict()),
                model=revised.model,
                raw=revised.raw,
            )
            self.manager._record_human_revision(
                self.job_id,
                purpose=purpose,
                revision_count=revision_count,
                status="end",
            )

    def review_replayed_completion(
        self,
        *,
        purpose: str,
        messages: Sequence[Message],
        response: LLMResponse,
        client: BaseLLMClient,
        temperature: float,
        max_tokens: int | None,
    ) -> LLMResponse:
        if (
            self._review_replay_consumed
            or not self._review_replay_purpose
            or purpose != self._review_replay_purpose
        ):
            return response
        self._review_replay_consumed = True
        return self.review_completion(
            purpose=purpose,
            messages=messages,
            response=response,
            client=client,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def _make_gate(
        self,
        *,
        purpose: str,
        spec: HumanGateSpec,
        mode: str,
        output_text: str = "",
        revision_count: int = 0,
        allow_feedback: bool | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        return {
            "id": f"gate_{uuid4().hex[:12]}",
            "purpose": purpose,
            "stage": spec.stage,
            "title": spec.title,
            "description": description or spec.description,
            "mode": mode,
            "allow_feedback": spec.allow_feedback if allow_feedback is None else allow_feedback,
            "feedback_placeholder": spec.feedback_placeholder,
            "output_text": _truncate(output_text, 60_000),
            "revision_count": revision_count,
            "opened_at": _now_iso(),
        }

    def _wait_for_gate(self, gate: dict[str, Any]) -> tuple[str, str]:
        gate_id = str(gate["id"])
        self.manager._open_human_gate(self.job_id, gate)
        with self._condition:
            while not self.cancel_event.is_set():
                if self._response is not None and self._response[0] == gate_id:
                    _, action, feedback = self._response
                    self._response = None
                    return action, feedback
                self._condition.wait(timeout=1.0)
        self.manager._close_human_gate(
            self.job_id,
            gate,
            action="cancel",
            feedback="",
            cancelled=True,
        )
        raise CancelledRun("任务已由用户取消")

    def approve(self, gate_id: str, action: str, feedback: str) -> None:
        with self._condition:
            self._response = (gate_id, action, feedback)
            self._condition.notify_all()

    def wake_for_cancel(self) -> None:
        with self._condition:
            self._condition.notify_all()


class RequestRateLimiter:
    def __init__(self, requests_per_minute: int) -> None:
        self.limit = max(1, int(requests_per_minute))
        self._lock = threading.Lock()
        self._requests: dict[str, deque[float]] = {}

    def allow(self, client: str) -> bool:
        now = time.monotonic()
        cutoff = now - 60.0
        with self._lock:
            bucket = self._requests.setdefault(client, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.limit:
                return False
            bucket.append(now)
            if len(self._requests) > 2048:
                self._requests = {key: value for key, value in self._requests.items() if value}
            return True


class CancelAwareClient(BaseLLMClient):
    def __init__(
        self,
        client: BaseLLMClient,
        cancel_event: threading.Event,
        *,
        control: JobControl | None = None,
        default_purpose: str | None = None,
    ) -> None:
        self.client = client
        self.cancel_event = cancel_event
        self.control = control
        self.default_purpose = default_purpose
        self.model = client.model

    def prepare_workflow_call(
        self,
        *,
        purpose: str,
        messages: Sequence[Message],
        context: Any | None = None,
    ) -> list[Message]:
        del context
        if self.control is None:
            return [dict(message) for message in messages]
        return self.control.prepare_call(purpose=purpose, messages=messages)

    def review_workflow_completion(
        self,
        *,
        purpose: str,
        messages: Sequence[Message],
        response: LLMResponse,
        temperature: float,
        max_tokens: int | None,
        context: Any | None = None,
    ) -> LLMResponse:
        del context
        if self.control is None:
            return response
        return self.control.review_completion(
            purpose=purpose,
            messages=messages,
            response=response,
            client=self.client,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def review_replayed_workflow_completion(
        self,
        *,
        purpose: str,
        messages: Sequence[Message],
        response: LLMResponse,
        temperature: float,
        max_tokens: int | None,
        context: Any | None = None,
    ) -> LLMResponse:
        del context
        if self.control is None:
            return response
        return self.control.review_replayed_completion(
            purpose=purpose,
            messages=messages,
            response=response,
            client=self.client,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = 1600,
        response_format: dict[str, Any] | None = None,
    ) -> LLMResponse:
        if self.cancel_event.is_set():
            raise CancelledRun("任务已由用户取消")
        prepared_messages = [dict(message) for message in messages]
        if self.default_purpose and self.control is not None:
            prepared_messages = self.control.prepare_call(
                purpose=self.default_purpose,
                messages=prepared_messages,
                gate_before=True,
            )
        return self.client.complete(
            prepared_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format=response_format,
        )


@dataclass(frozen=True)
class ValidatedJobInput:
    safe: dict[str, Any]
    api_key: str
    case: ScriptCase


class CreatorJobManager:
    """Runs one local long-form creation job at a time.

    Only non-secret metadata is stored on disk. API keys live in the worker
    thread's call stack for the duration of the job and are never added to job
    metadata, prompts, checkpoints, or stage events.
    """

    def __init__(
        self,
        *,
        runs_root: str | Path = DEFAULT_RUNS_ROOT,
        workflow_path: str | Path = DEFAULT_WORKFLOW,
        rubric_path: str | Path = DEFAULT_RUBRIC,
    ) -> None:
        self.runs_root = Path(runs_root).resolve()
        self.workflow_path = Path(workflow_path).resolve()
        self.rubric_path = Path(rubric_path).resolve()
        self.runs_root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._cancel_events: dict[str, threading.Event] = {}
        self._controls: dict[str, JobControl] = {}
        self._threads: dict[str, threading.Thread] = {}

    def create_job(self, payload: dict[str, Any]) -> dict[str, Any]:
        validated = validate_job_input(payload)
        with self._lock:
            active = [job for job in self.list_jobs() if job.get("status") in {"queued", "running", "cancelling"}]
            if active:
                raise JobInputError("当前已有一个创作任务在运行，请等待它完成或先取消")

            job_id = f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:8]}"
            job_dir = self.runs_root / job_id
            job_dir.mkdir(parents=True)
            prompt_path = job_dir / "creator_input.jsonl"
            prompt_path.write_text(
                json.dumps(_case_payload(validated.case), ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            metadata = {
                "id": job_id,
                "status": "queued",
                "created_at": _now_iso(),
                "updated_at": _now_iso(),
                "workflow_name": WORKFLOW_NAME,
                "workflow_version": "v18",
                "story": validated.safe["story"],
                "provider": validated.safe["provider"],
                "settings": validated.safe["settings"],
                "control": {
                    "manual": bool(validated.safe["settings"].get("manual_control", True)),
                    "state": "running",
                    "gate": None,
                    "feedback_history": [],
                },
                "run_dir": str(job_dir),
                "error": None,
            }
            self._write_metadata(job_dir, metadata)

            cancel_event = threading.Event()
            control = JobControl(
                manager=self,
                job_id=job_id,
                cancel_event=cancel_event,
                manual=bool(validated.safe["settings"].get("manual_control", True)),
            )
            thread = threading.Thread(
                target=self._run_job,
                name=f"creator-{job_id}",
                args=(job_id, validated, cancel_event),
                daemon=True,
            )
            self._cancel_events[job_id] = cancel_event
            self._controls[job_id] = control
            self._threads[job_id] = thread
            thread.start()
        return self.get_job(job_id)

    def resume_job(self, job_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Resume a failed/interrupted job with a newly supplied memory-only key."""

        job_dir = self._job_dir(job_id)
        metadata = self._read_metadata(job_dir)
        if not metadata:
            raise FileNotFoundError(job_id)
        provider = payload.get("provider") if isinstance(payload, dict) else None
        settings_override = payload.get("settings") if isinstance(payload, dict) else None
        if not isinstance(provider, dict):
            raise JobInputError("继续任务时请重新填写模型连接和 API Key")
        stored_story = metadata.get("story") if isinstance(metadata.get("story"), dict) else {}
        stored_settings = metadata.get("settings") if isinstance(metadata.get("settings"), dict) else {}
        merged_settings = dict(stored_settings)
        if isinstance(settings_override, dict):
            merged_settings.update(settings_override)
        validated_fresh = validate_job_input(
            {"provider": provider, "story": stored_story, "settings": merged_settings}
        )
        case = _read_creator_case(job_dir / "creator_input.jsonl")
        validated = ValidatedJobInput(
            safe={
                **validated_fresh.safe,
                "story": dict(stored_story),
            },
            api_key=validated_fresh.api_key,
            case=case,
        )

        with self._lock:
            active = [job for job in self.list_jobs() if job.get("status") in {"queued", "running", "cancelling"}]
            if active:
                raise JobInputError("当前已有一个创作任务在运行，请等待它完成或先取消")
            metadata = self._read_metadata(job_dir) or metadata
            if metadata.get("status") not in {"failed", "interrupted", "cancelled"}:
                raise JobInputError("只有失败、中断或已取消的任务可以从检查点继续")
            previous_control = metadata.get("control") if isinstance(metadata.get("control"), dict) else {}
            previous_gate = previous_control.get("gate") if isinstance(previous_control.get("gate"), dict) else None
            review_replay_purpose = ""
            if previous_gate and bool(validated.safe["settings"].get("manual_control", True)):
                checkpoint_calls = _read_jsonl(job_dir / "llm_checkpoint.jsonl")
                if checkpoint_calls:
                    review_replay_purpose = str(checkpoint_calls[-1].get("purpose") or "")
            metadata.update(
                status="queued",
                provider=validated.safe["provider"],
                settings=validated.safe["settings"],
                error=None,
                summary={},
                resumed_at=_now_iso(),
                updated_at=_now_iso(),
                resume_count=int(metadata.get("resume_count") or 0) + 1,
            )
            metadata["control"] = {
                "manual": bool(validated.safe["settings"].get("manual_control", True)),
                "state": "running",
                "gate": None,
                "feedback_history": list((metadata.get("control") or {}).get("feedback_history") or []),
            }
            metadata.pop("completed_at", None)
            self._write_metadata(job_dir, metadata)
            cancel_event = threading.Event()
            control = JobControl(
                manager=self,
                job_id=job_id,
                cancel_event=cancel_event,
                manual=bool(validated.safe["settings"].get("manual_control", True)),
                review_replay_purpose=review_replay_purpose,
            )
            thread = threading.Thread(
                target=self._run_job,
                name=f"creator-{job_id}-resume-{metadata['resume_count']}",
                args=(job_id, validated, cancel_event),
                daemon=True,
            )
            self._cancel_events[job_id] = cancel_event
            self._controls[job_id] = control
            self._threads[job_id] = thread
            thread.start()
        return self.get_job(job_id)

    def list_jobs(self) -> list[dict[str, Any]]:
        jobs: list[dict[str, Any]] = []
        if not self.runs_root.exists():
            return jobs
        for path in self.runs_root.iterdir():
            if not path.is_dir():
                continue
            metadata = self._read_metadata(path)
            if not metadata:
                continue
            if metadata.get("status") in {"queued", "running", "cancelling"} and metadata.get("id") not in self._threads:
                metadata["status"] = "interrupted"
                metadata["error"] = "上次本地服务停止时任务仍在运行；重新提供 API Key 后可从检查点继续"
                metadata["updated_at"] = _now_iso()
                self._write_metadata(path, metadata)
            jobs.append(_public_job_digest(metadata, path))
        jobs.sort(key=lambda item: str(item.get("created_at") or ""), reverse=True)
        return jobs[:30]

    def get_job(self, job_id: str) -> dict[str, Any]:
        job_dir = self._job_dir(job_id)
        metadata = self._read_metadata(job_dir)
        if not metadata:
            raise FileNotFoundError(job_id)
        return build_public_job(metadata, job_dir)

    def cancel_job(self, job_id: str) -> dict[str, Any]:
        job_dir = self._job_dir(job_id)
        metadata = self._read_metadata(job_dir)
        if not metadata:
            raise FileNotFoundError(job_id)
        with self._lock:
            cancel_event = self._cancel_events.get(job_id)
            if cancel_event is None or metadata.get("status") not in {"queued", "running", "cancelling"}:
                raise JobInputError("这个任务当前不能取消")
            metadata["status"] = "cancelling"
            metadata["updated_at"] = _now_iso()
            self._write_metadata(job_dir, metadata)
            # Publish the transitional state before waking the worker. Otherwise
            # a fast CancelledRun handler can persist ``cancelled`` first and be
            # overwritten by this request's stale ``cancelling`` metadata.
            cancel_event.set()
            control = self._controls.get(job_id)
            if control is not None:
                control.wake_for_cancel()
        return build_public_job(metadata, job_dir)

    def continue_job(self, job_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        job_dir = self._job_dir(job_id)
        metadata = self._read_metadata(job_dir)
        if not metadata:
            raise FileNotFoundError(job_id)
        control_payload = metadata.get("control") if isinstance(metadata.get("control"), dict) else {}
        gate = control_payload.get("gate") if isinstance(control_payload.get("gate"), dict) else None
        control = self._controls.get(job_id)
        if metadata.get("status") != "running" or gate is None or control is None:
            raise JobInputError("当前没有等待人工确认的阶段")
        supplied_gate_id = str(payload.get("gate_id") or "") if isinstance(payload, dict) else ""
        gate_id = str(gate.get("id") or "")
        if not supplied_gate_id or not hmac.compare_digest(supplied_gate_id, gate_id):
            raise JobInputError("这个人工确认已过期，请刷新任务后重试")
        action = str(payload.get("action") or "continue") if isinstance(payload, dict) else "continue"
        mode = str(gate.get("mode") or "legacy_next")
        allowed_actions = {
            "review_current": {"continue", "revise_current"},
            "route_next": {"continue", "continue_with_feedback"},
            "confirm_only": {"continue"},
            "legacy_next": {"continue", "continue_with_feedback"},
        }.get(mode, {"continue"})
        if action not in allowed_actions:
            raise JobInputError("这个人工 Review 操作不适用于当前阶段")
        feedback = _optional_text(payload.get("feedback"), limit=4000) if isinstance(payload, dict) else ""
        if feedback and not bool(gate.get("allow_feedback")):
            raise JobInputError("这个阶段只需要确认开始，不接收剧情意见")
        if action in {"revise_current", "continue_with_feedback"} and not feedback:
            raise JobInputError("请先填写剧情意见")
        if action == "continue" and feedback:
            raise JobInputError("确认继续时不应附带修改意见")
        with self._lock:
            latest = self._read_metadata(job_dir) or metadata
            latest_control = latest.get("control") if isinstance(latest.get("control"), dict) else {}
            latest_control["state"] = "revising" if action == "revise_current" else "continuing"
            latest["control"] = latest_control
            latest["updated_at"] = _now_iso()
            self._write_metadata(job_dir, latest)
            control.approve(gate_id, action, feedback)
        return self.get_job(job_id)

    def download_script(self, job_id: str) -> tuple[str, bytes]:
        job = self.get_job(job_id)
        script = str(job.get("script") or "").strip()
        if not script:
            raise FileNotFoundError("script")
        title = _safe_download_name(str(job.get("story", {}).get("title") or job_id))
        return f"{title}.md", (script + "\n").encode("utf-8")

    def output_detail(self, job_id: str, call_index: int) -> dict[str, Any]:
        job_dir = self._job_dir(job_id)
        metadata = self._read_metadata(job_dir)
        if not metadata:
            raise FileNotFoundError(job_id)
        calls = _read_jsonl(job_dir / "llm_checkpoint.jsonl")
        for item in calls:
            if int(item.get("call_index", -1)) == call_index:
                purpose = str(item.get("purpose") or "")
                return {
                    "call_index": call_index,
                    "purpose": purpose,
                    "label": purpose_label(purpose),
                    "category": purpose_category(purpose),
                    "model": item.get("model"),
                    "usage": item.get("usage") or {},
                    "text": str(item.get("text") or ""),
                }
        raise FileNotFoundError(str(call_index))

    def _run_job(
        self,
        job_id: str,
        validated: ValidatedJobInput,
        cancel_event: threading.Event,
    ) -> None:
        job_dir = self._job_dir(job_id)
        metadata = self._read_metadata(job_dir) or {}
        api_key = validated.api_key
        control = self._controls.get(job_id)
        try:
            metadata.update(status="running", started_at=_now_iso(), updated_at=_now_iso())
            self._write_metadata(job_dir, metadata)
            provider = validated.safe["provider"]
            settings = validated.safe["settings"]
            generator_raw_client = OpenAICompatibleClient(
                base_url=str(provider["base_url"]),
                api_key=api_key,
                model=str(provider["model"]),
                timeout=float(settings["timeout_seconds"]),
                max_retries=int(settings["max_retries"]),
            )
            judge_raw_client = OpenAICompatibleClient(
                base_url=str(provider["base_url"]),
                api_key=api_key,
                model=str(provider.get("judge_model") or provider["model"]),
                timeout=float(settings["timeout_seconds"]),
                max_retries=int(settings["max_retries"]),
            )
            generator = CancelAwareClient(
                generator_raw_client,
                cancel_event,
                control=control,
            )
            judge = CancelAwareClient(
                judge_raw_client,
                cancel_event,
                control=control,
                default_purpose="creator_quality_review",
            )
            rubric = ensure_rubric(self.rubric_path)
            summary = long30_run_workflow_file(
                workflow_path=self.workflow_path,
                prompts_path=job_dir / "creator_input.jsonl",
                cases=[validated.case],
                generator_client=generator,
                judge_client=judge,
                rubric=rubric,
                betas=[0.5],
                out_dir=job_dir,
                emergency_token_cap=int(settings["token_cap"]),
                repeats=1,
                progress=False,
            )
            final_job = build_public_job(metadata, job_dir)
            if cancel_event.is_set():
                status = "cancelled"
                error = "任务已由用户取消"
            elif final_job.get("script"):
                status = "completed"
                error = None
            else:
                status = "failed"
                error = _record_error(job_dir) or "工作流未生成可用剧本"
            metadata = self._read_metadata(job_dir) or metadata
            metadata.update(
                status=status,
                error=error,
                summary={
                    "score": summary.get("mean_quality"),
                    "production_tokens": summary.get("production_tokens"),
                    "judge_tokens": summary.get("judge_tokens"),
                },
                completed_at=_now_iso(),
                updated_at=_now_iso(),
            )
        except CancelledRun:
            metadata = self._read_metadata(job_dir) or metadata
            metadata.update(
                status="cancelled",
                error="任务已由用户取消",
                completed_at=_now_iso(),
                updated_at=_now_iso(),
            )
        except Exception as exc:  # worker boundary: preserve a user-readable failure
            error = _redact_secret(str(exc), api_key)
            metadata = self._read_metadata(job_dir) or metadata
            metadata.update(
                status="failed",
                error=error or "运行失败",
                completed_at=_now_iso(),
                updated_at=_now_iso(),
            )
            (job_dir / "creator_error.log").write_text(
                _redact_secret(traceback.format_exc(limit=10), api_key),
                encoding="utf-8",
            )
        finally:
            api_key = ""
            self._write_metadata(job_dir, metadata)
            with self._lock:
                self._cancel_events.pop(job_id, None)
                self._controls.pop(job_id, None)
                self._threads.pop(job_id, None)

    def _open_human_gate(self, job_id: str, gate: dict[str, Any]) -> None:
        job_dir = self._job_dir(job_id)
        with self._lock:
            metadata = self._read_metadata(job_dir) or {}
            control = metadata.get("control") if isinstance(metadata.get("control"), dict) else {}
            control.update(state="waiting", gate=gate, manual=True)
            control.setdefault("feedback_history", [])
            metadata["control"] = control
            metadata["updated_at"] = _now_iso()
            self._write_metadata(job_dir, metadata)
            _append_jsonl(
                job_dir / "stage_events.jsonl",
                {
                    "timestamp": _now_iso(),
                    "event": "human_gate_opened",
                    "gate_id": gate.get("id"),
                    "purpose": gate.get("purpose"),
                    "stage": gate.get("stage"),
                    "title": gate.get("title"),
                },
            )

    def _close_human_gate(
        self,
        job_id: str,
        gate: dict[str, Any],
        *,
        action: str,
        feedback: str,
        cancelled: bool,
    ) -> None:
        job_dir = self._job_dir(job_id)
        with self._lock:
            metadata = self._read_metadata(job_dir) or {}
            control = metadata.get("control") if isinstance(metadata.get("control"), dict) else {}
            history = list(control.get("feedback_history") or [])
            history.append(
                {
                    "gate_id": gate.get("id"),
                    "purpose": gate.get("purpose"),
                    "stage": gate.get("stage"),
                    "mode": gate.get("mode"),
                    "action": action,
                    "feedback": feedback,
                    "cancelled": cancelled,
                    "submitted_at": _now_iso(),
                }
            )
            control.update(
                state="cancelled" if cancelled else "running",
                gate=None,
                feedback_history=history[-120:],
            )
            metadata["control"] = control
            metadata["updated_at"] = _now_iso()
            self._write_metadata(job_dir, metadata)
            _append_jsonl(
                job_dir / "stage_events.jsonl",
                {
                    "timestamp": _now_iso(),
                    "event": "human_gate_cancelled" if cancelled else "human_gate_continued",
                    "gate_id": gate.get("id"),
                    "purpose": gate.get("purpose"),
                    "stage": gate.get("stage"),
                    "mode": gate.get("mode"),
                    "action": action,
                    "feedback": feedback,
                },
            )

    def _record_human_revision(
        self,
        job_id: str,
        *,
        purpose: str,
        revision_count: int,
        status: str,
    ) -> None:
        job_dir = self._job_dir(job_id)
        _append_jsonl(
            job_dir / "stage_events.jsonl",
            {
                "timestamp": _now_iso(),
                "event": f"human_revision_{status}",
                "purpose": purpose,
                "revision_count": revision_count,
            },
        )

    def _job_dir(self, job_id: str) -> Path:
        if not re.fullmatch(r"job_[A-Za-z0-9_]+", job_id):
            raise FileNotFoundError(job_id)
        candidate = (self.runs_root / job_id).resolve()
        if candidate.parent != self.runs_root:
            raise FileNotFoundError(job_id)
        return candidate

    @staticmethod
    def _read_metadata(job_dir: Path) -> dict[str, Any] | None:
        path = job_dir / "creator_job.json"
        if not path.exists():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
        return payload if isinstance(payload, dict) else None

    def _write_metadata(self, job_dir: Path, metadata: dict[str, Any]) -> None:
        """Atomically publish job state without sharing a fixed temp filename."""

        serialized = json.dumps(metadata, ensure_ascii=False, indent=2) + "\n"
        with self._lock:
            job_dir.mkdir(parents=True, exist_ok=True)
            path = job_dir / "creator_job.json"
            temp = job_dir / f".{path.name}.{uuid4().hex}.tmp"
            try:
                temp.write_text(serialized, encoding="utf-8")
                temp.replace(path)
            finally:
                temp.unlink(missing_ok=True)


def validate_job_input(payload: dict[str, Any]) -> ValidatedJobInput:
    if not isinstance(payload, dict):
        raise JobInputError("请求内容必须是 JSON 对象")
    provider = payload.get("provider")
    story = payload.get("story")
    settings = payload.get("settings") or {}
    if not isinstance(provider, dict) or not isinstance(story, dict):
        raise JobInputError("请完整填写模型连接和剧本需求")

    base_url = _required_text(provider.get("base_url"), "API 地址", limit=500)
    parsed = urlparse(base_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise JobInputError("API 地址必须是有效的 http 或 https 地址")
    model = _required_text(provider.get("model"), "模型名称", limit=200)
    judge_model = _optional_text(provider.get("judge_model"), limit=200) or model
    api_key = _required_text(provider.get("api_key"), "API Key", limit=1000)

    prompt = _required_text(story.get("prompt"), "剧本需求", limit=12_000)
    if len(prompt) < 20:
        raise JobInputError("剧本需求至少写 20 个字，越具体越容易得到稳定结果")
    title = _optional_text(story.get("title"), limit=120) or "未命名创作"
    genre = _optional_text(story.get("genre"), limit=160) or "中文30集连续短剧"
    theme = _optional_text(story.get("theme"), limit=300) or prompt[:80]
    characters = _optional_text(story.get("characters"), limit=20) or "4-7"
    required_elements = _string_list(story.get("required_elements"), max_items=16, item_limit=80)

    token_cap = _bounded_int(settings.get("token_cap"), "生成 Token 上限", 50_000, 1_500_000, 700_000)
    timeout_seconds = _bounded_int(settings.get("timeout_seconds"), "单次请求超时", 15, 900, 180)
    max_retries = _bounded_int(settings.get("max_retries"), "重试次数", 0, 5, 1)
    manual_control = _boolean_value(settings.get("manual_control"), default=True)

    constraints = {
        "episode_count": "30",
        "characters": characters,
        "required_elements": required_elements,
        "output_format": ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"],
        "script_format": "场次剧本体",
    }
    case = ScriptCase(
        id=f"creator_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:6]}",
        genre=genre,
        theme=theme,
        user_prompt=prompt,
        constraints=constraints,
    )
    safe = {
        "provider": {
            "base_url": base_url.rstrip("/"),
            "model": model,
            "judge_model": judge_model,
            "api_key_present": True,
        },
        "story": {
            "title": title,
            "genre": genre,
            "theme": theme,
            "prompt": prompt,
            "characters": characters,
            "required_elements": required_elements,
            "episode_count": 30,
        },
        "settings": {
            "token_cap": token_cap,
            "timeout_seconds": timeout_seconds,
            "max_retries": max_retries,
            "manual_control": manual_control,
        },
    }
    return ValidatedJobInput(safe=safe, api_key=api_key, case=case)


def build_public_job(metadata: dict[str, Any], job_dir: Path) -> dict[str, Any]:
    events = _read_jsonl(job_dir / "stage_events.jsonl")
    calls = _read_jsonl(job_dir / "llm_checkpoint.jsonl")
    record = _latest_record(job_dir)
    stages, progress, active = build_stage_progress(events, calls, str(metadata.get("status") or "queued"))
    script = str((record or {}).get("script") or "")
    judge = (record or {}).get("judge") if isinstance((record or {}).get("judge"), dict) else None
    outputs = []
    for item in calls[-18:][::-1]:
        purpose = str(item.get("purpose") or "")
        text = str(item.get("text") or "")
        outputs.append(
            {
                "call_index": int(item.get("call_index") or 0),
                "purpose": purpose,
                "label": purpose_label(purpose),
                "category": purpose_category(purpose),
                "model": item.get("model"),
                "usage": item.get("usage") or {},
                "preview": _truncate(text, 3200),
                "completion_chars": len(text),
            }
        )
    usage = _sum_usage(calls)
    public = _public_job_digest(metadata, job_dir)
    control = public.get("control") if isinstance(public.get("control"), dict) else {}
    gate = control.get("gate") if isinstance(control.get("gate"), dict) else None
    if gate is not None:
        continuing = control.get("state") == "continuing"
        revising = control.get("state") == "revising"
        active = "正在修改当前阶段" if revising else ("正在进入下一阶段" if continuing else str(gate.get("title") or "等待人工 Review"))
        public["status_label"] = "正在修改" if revising else ("正在继续" if continuing else "等待你的确认")
        for stage in stages:
            if stage.get("id") == gate.get("stage") and stage.get("status") != "done":
                stage["status"] = "active" if continuing or revising else "waiting"
    public.update(
        {
            "progress": progress,
            "active_label": active,
            "stages": stages,
            "outputs": outputs,
            "usage": usage,
            "script": script,
            "episodes": split_script_episodes(script),
            "judge": judge,
            "judge_valid_json": (record or {}).get("judge_valid_json"),
            "recent_events": [_public_event(item) for item in events[-40:][::-1]],
            "download_ready": bool(script.strip()),
        }
    )
    return public


def human_gate_spec(purpose: str) -> HumanGateSpec | None:
    """Return post-stage human Review points without changing workflow decisions."""

    value = str(purpose or "")
    if value == "long30_v17_planning_contract":
        return HumanGateSpec(
            stage="contract",
            title="故事契约已生成，请先 Review",
            description="你可以确认当前契约，或填写意见让 AI 修改这一版契约；确认后才会进入分集规划。",
            allow_feedback=True,
            feedback_placeholder="例如：人物关系要更克制；终局不能靠巧合解决；把主题重点放在代际选择而不是秘密揭晓。",
            mode="review_current",
        )

    plan_match = re.search(r"episode_plan_(\d+)_(\d+)$", value)
    if plan_match and "repair" not in value:
        start, end = (int(plan_match.group(1)), int(plan_match.group(2)))
        return HumanGateSpec(
            stage="plan",
            title=f"第{start}–{end}集规划已生成，请 Review",
            description="先阅读这一段规划。可以直接确认，也可以填写意见让 AI 修改当前这 5 集规划；确认后才会开始下一段。",
            allow_feedback=True,
            feedback_placeholder=f"例如：修改第{start}–{end}集的节奏；让某人物的转变更慢；当前段结尾先埋伏笔，不要立刻揭晓。",
            mode="review_current",
        )

    if value == "long30_v17_planning_reconciliation":
        return HumanGateSpec(
            stage="reconcile",
            title="30集规划对齐已完成，请 Review",
            description="你可以确认对齐结果，也可以要求 AI 修改当前对齐结果；确认后才会锁定全局事实。",
            allow_feedback=True,
            feedback_placeholder="例如：所有回忆必须有明确年份；结尾不能用突然出现的新证据解决主冲突。",
            mode="review_current",
        )

    if value == "long30_v18_global_invariants":
        return HumanGateSpec(
            stage="invariants",
            title="全局事实账本已生成，请 Review",
            description="这是后续正文不能随意漂移的硬事实。可以确认，也可以要求 AI 修改当前账本；确认后才会写正文。",
            allow_feedback=True,
            feedback_placeholder="例如：母亲始终不知道录音来源；这条信息只能在第26集之后由女儿主动说出。",
            mode="review_current",
        )

    rollout_match = re.search(r"episode_batch_(\d+)_(\d+)$", value)
    if rollout_match and "repair" not in value:
        start, end = (int(rollout_match.group(1)), int(rollout_match.group(2)))
        return HumanGateSpec(
            stage="rollout",
            title=f"第{start}–{end}集正文已生成，请 Review",
            description="可以确认当前两集并进入 AI Review，也可以填写意见让 AI 先修改当前两集。",
            allow_feedback=True,
            feedback_placeholder="例如：父亲让步太快；保留当前事件，但先让他用行动补偿，暂时不要直接道歉。",
            mode="review_current",
        )

    verifier_match = re.search(r"batch_verifier_(\d+)_(\d+)_initial$", value)
    if verifier_match:
        start, end = verifier_match.groups()
        return HumanGateSpec(
            stage="verify",
            title=f"第{start}–{end}集 AI Review 已完成",
            description="请同时阅读当前正文和 AI Review。若 Review 要求修复，你的意见会交给局部修复；若已通过，你的意见会交给下一批正文。",
            allow_feedback=True,
            feedback_placeholder="例如：若修复当前两集，请保留关键台词，只补足人物犹豫；若进入下一批，让后果先发酵，不要立刻和解。",
            mode="route_next",
        )

    repair_match = re.search(r"episode_batch_(\d+)_(\d+)_repair_1$", value)
    if repair_match:
        start, end = repair_match.groups()
        return HumanGateSpec(
            stage="repair",
            title=f"第{start}–{end}集局部修复已完成，请 Review",
            description="可以确认这次修复并再次交给 AI Review，也可以填写意见让 AI 修改当前修复版本。",
            allow_feedback=True,
            feedback_placeholder="例如：保留现有场景和关键台词，只补足人物犹豫与选择后果，不要重写整集。",
            mode="review_current",
        )

    if value == "creator_quality_review":
        return HumanGateSpec(
            stage="judge",
            title="30集正文已完成，开始最终 Review？",
            description="最终 Review 使用固定 rubric 评价完整剧本。为避免影响评分，这一步只需要确认开始，不注入剧情意见。",
            allow_feedback=False,
            mode="confirm_only",
        )
    return None


def _purpose_accepts_pending_feedback(purpose: str) -> bool:
    """Route post-Review advice to prose generation/repair, not verifier plumbing."""

    value = str(purpose or "")
    if any(marker in value for marker in ("verifier", "json_repair", "post_repair_extract")):
        return False
    return bool(
        re.search(r"episode_batch_\d+_\d+(?:_repair_\d+)?$", value)
        or re.search(r"long30_v18_[A-Za-z0-9_]+_\d+_\d+_repair_1$", value)
    )


def _append_human_feedback(messages: Sequence[Message], feedback: str) -> list[Message]:
    prepared = [dict(message) for message in messages]
    feedback_block = (
        "\n\n【人工 Review 意见】\n"
        f"{feedback}\n"
        "请在不破坏既有 planning contract、全局不变量、已提交事实和本阶段输出协议的前提下，"
        "把这条意见作为当前调用的创作偏好。若意见与硬事实冲突，以硬事实为准，并采用最小改动。"
    )
    for message in reversed(prepared):
        if message.get("role") == "user":
            message["content"] = str(message.get("content") or "") + feedback_block
            break
    return prepared


def build_stage_progress(
    events: list[dict[str, Any]],
    calls: list[dict[str, Any]],
    job_status: str,
) -> tuple[list[dict[str, Any]], int, str]:
    purposes = [str(item.get("purpose") or "") for item in calls]
    active_purpose = _active_purpose(events)
    plan_segments = {
        match.group(1)
        for purpose in purposes
        if "repair" not in purpose
        for match in [re.search(r"episode_plan_(\d+_\d+)$", purpose)]
        if match
    }
    rollout_batches = {
        match.group(1)
        for purpose in purposes
        if "repair" not in purpose
        for match in [re.search(r"episode_batch_(\d+_\d+)$", purpose)]
        if match
    }
    verifier_batches = {
        match.group(1)
        for purpose in purposes
        for match in [re.search(r"batch_verifier_(\d+_\d+)_", purpose)]
        if match
    }
    repairs = sum(1 for purpose in purposes if "repair" in purpose or "retry" in purpose)
    has_finish = any(item.get("event") == "finish" for item in events)
    judge_started = any(item.get("event") == "judge_start" for item in events)
    judge_done = any(item.get("event") == "judge_end" for item in events)

    specs = [
        ("contract", "故事契约", "锁定主题、人物、世界规则与终局义务", any("planning_contract" in p for p in purposes), None),
        ("plan", "30集分段规划", f"已完成 {len(plan_segments)}/6 个规划段", len(plan_segments) >= 6, len(plan_segments) / 6),
        ("reconcile", "计划对齐", "消除时间线、规则和分集计划冲突", any("planning_reconciliation" in p for p in purposes), None),
        ("invariants", "全局事实锁定", "建立不可漂移的角色、时间与事件事实", any("global_invariants" in p for p in purposes), None),
        ("rollout", "分批写作", f"已生成 {len(rollout_batches)}/15 个两集批次", len(rollout_batches) >= 15, len(rollout_batches) / 15),
        ("verify", "AI Review", f"已 Review {len(verifier_batches)} 个批次的连续性与剧情状态", len(verifier_batches) >= 15, len(verifier_batches) / 15),
        ("repair", "局部修复", f"已触发 {repairs} 次定向修复", has_finish, None),
        ("judge", "最终 Review", "按固定剧本 rubric 给出质量报告", judge_done, None),
        ("delivery", "整理交付", "生成可阅读、可复制、可下载的完整剧本", job_status == "completed", None),
    ]
    stages: list[dict[str, Any]] = []
    active_category = purpose_category(active_purpose) if active_purpose else ""
    for stage_id, name, detail, done, fraction in specs:
        status = "done" if done else "pending"
        if job_status in {"failed", "cancelled", "interrupted"} and not done:
            status = "stopped"
        if _stage_matches_active(stage_id, active_category, active_purpose):
            status = "active"
        if stage_id == "judge" and judge_started and not judge_done:
            status = "active"
        stages.append(
            {
                "id": stage_id,
                "name": name,
                "detail": detail,
                "status": status,
                "fraction": max(0.0, min(1.0, float(fraction))) if fraction is not None else None,
            }
        )

    progress = 0.0
    weights = {"contract": 8, "plan": 14, "reconcile": 6, "invariants": 7, "rollout": 42, "verify": 13, "repair": 3, "judge": 5, "delivery": 2}
    for stage in stages:
        fraction = 1.0 if stage["status"] == "done" else float(stage.get("fraction") or 0.0)
        progress += weights[stage["id"]] * fraction
    if job_status == "completed":
        progress = 100.0
    active_label = purpose_label(active_purpose) if active_purpose else _status_label(job_status)
    return stages, int(min(100, round(progress))), active_label


def purpose_category(purpose: str) -> str:
    value = str(purpose or "").lower()
    if "batch_verifier" in value or "post_repair_extract" in value or "semantic" in value:
        return "verify"
    if "repair" in value or "retry" in value:
        return "repair"
    if "planning_contract" in value:
        return "contract"
    if "episode_plan" in value:
        return "plan"
    if "planning_reconciliation" in value:
        return "reconcile"
    if "global_invariant" in value:
        return "invariants"
    if "episode_batch" in value:
        return "rollout"
    return "other"


def purpose_label(purpose: str) -> str:
    if not purpose:
        return "正在准备"
    category = purpose_category(purpose)
    range_match = re.search(r"_(\d+)_(\d+)(?:_|$)", purpose)
    suffix = f" · 第{range_match.group(1)}–{range_match.group(2)}集" if range_match else ""
    labels = {
        "contract": "正在建立故事契约",
        "plan": "正在规划分集",
        "reconcile": "正在对齐全局计划",
        "invariants": "正在锁定全局事实",
        "rollout": "正在生成正文",
        "verify": "AI Review 正在检查连续性",
        "repair": "正在局部修复",
        "other": "正在处理工作流阶段",
    }
    return labels[category] + suffix


def split_script_episodes(script: str) -> list[dict[str, Any]]:
    if not script.strip():
        return []
    matches = list(re.finditer(r"(?m)^第\s*(\d+)\s*集\s*[:：].*$", script))
    episodes: list[dict[str, Any]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(script)
        text = script[match.start():end].strip()
        episodes.append({"number": int(match.group(1)), "title": match.group(0).strip(), "text": text})
    return episodes


def make_creator_web_server(
    *,
    host: str = "127.0.0.1",
    port: int = 8787,
    runs_root: str | Path = DEFAULT_RUNS_ROOT,
    api_token: str | None = None,
    rate_limit_per_minute: int = DEFAULT_RATE_LIMIT_PER_MINUTE,
) -> ThreadingHTTPServer:
    api_token = str(api_token or "").strip()
    if not _is_loopback_host(host) and not api_token:
        raise ValueError("非本机绑定必须通过 SCRIPTTTS_API_TOKEN 配置 API 访问令牌")
    manager = CreatorJobManager(runs_root=runs_root)
    limiter = RequestRateLimiter(rate_limit_per_minute)

    class Handler(BaseHTTPRequestHandler):
        server_version = "ScriptTTSCreator/1.0"

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = unquote(parsed.path)
            if path == "/healthz":
                self._send_json({"ok": True, "workflow": WORKFLOW_NAME})
                return
            if path == "/openapi.json":
                self._send_json(_creator_openapi_spec(auth_required=bool(api_token)))
                return
            if path.startswith("/api/") and not self._allow_api_request(api_token, limiter):
                return
            if path == "/api/config":
                self._send_json(
                    {
                        "workflow_name": WORKFLOW_NAME,
                        "workflow_version": "v18",
                        "episode_count": 30,
                        "local_only": self.server.server_address[0] in {"127.0.0.1", "localhost", "::1"},
                        "auth_required": bool(api_token),
                        "rate_limit_per_minute": limiter.limit,
                    }
                )
                return
            if path == "/api/jobs":
                self._send_json({"jobs": manager.list_jobs()})
                return
            match = re.fullmatch(r"/api/jobs/(job_[A-Za-z0-9_]+)", path)
            if match:
                self._job_response(lambda: manager.get_job(match.group(1)))
                return
            match = re.fullmatch(r"/api/jobs/(job_[A-Za-z0-9_]+)/outputs/(\d+)", path)
            if match:
                self._job_response(lambda: manager.output_detail(match.group(1), int(match.group(2))))
                return
            match = re.fullmatch(r"/api/jobs/(job_[A-Za-z0-9_]+)/download", path)
            if match:
                try:
                    filename, data = manager.download_script(match.group(1))
                except FileNotFoundError:
                    self.send_error(HTTPStatus.NOT_FOUND, "Script not ready")
                    return
                self.send_response(HTTPStatus.OK)
                self._security_headers(content_type="text/markdown; charset=utf-8")
                self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{_urlquote(filename)}")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self._serve_asset(path)

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            if path.startswith("/api/") and not self._allow_api_request(api_token, limiter):
                return
            if path == "/api/jobs":
                try:
                    payload = self._read_json_body()
                    job = manager.create_job(payload)
                except JobInputError as exc:
                    self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
                    return
                except Exception:
                    self._send_json({"error": "无法创建任务，请检查输入后重试"}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
                    return
                self._send_json(job, status=HTTPStatus.CREATED)
                return
            match = re.fullmatch(r"/api/jobs/(job_[A-Za-z0-9_]+)/cancel", path)
            if match:
                self._job_response(lambda: manager.cancel_job(match.group(1)))
                return
            match = re.fullmatch(r"/api/jobs/(job_[A-Za-z0-9_]+)/continue", path)
            if match:
                try:
                    payload = self._read_json_body()
                    job = manager.continue_job(match.group(1), payload)
                except JobInputError as exc:
                    self._send_json({"error": str(exc)}, status=HTTPStatus.CONFLICT)
                    return
                except FileNotFoundError:
                    self._send_json({"error": "任务不存在"}, status=HTTPStatus.NOT_FOUND)
                    return
                self._send_json(job, status=HTTPStatus.OK)
                return
            match = re.fullmatch(r"/api/jobs/(job_[A-Za-z0-9_]+)/resume", path)
            if match:
                try:
                    payload = self._read_json_body()
                    job = manager.resume_job(match.group(1), payload)
                except JobInputError as exc:
                    self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
                    return
                except FileNotFoundError:
                    self._send_json({"error": "任务不存在"}, status=HTTPStatus.NOT_FOUND)
                    return
                except Exception:
                    self._send_json({"error": "无法继续任务，请检查输入后重试"}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
                    return
                self._send_json(job, status=HTTPStatus.OK)
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _allow_api_request(self, expected_token: str, rate_limiter: RequestRateLimiter) -> bool:
            client = str(self.client_address[0] if self.client_address else "unknown")
            if not rate_limiter.allow(client):
                self.send_response(HTTPStatus.TOO_MANY_REQUESTS)
                self._security_headers(content_type="application/json; charset=utf-8")
                self.send_header("Retry-After", "60")
                data = b'{"error":"request rate limit exceeded"}\n'
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return False
            if not expected_token:
                return True
            authorization = str(self.headers.get("Authorization") or "")
            supplied = authorization[7:].strip() if authorization.lower().startswith("bearer ") else ""
            if not supplied:
                supplied = str(self.headers.get("X-ScriptTTS-Token") or "").strip()
            if supplied and hmac.compare_digest(supplied, expected_token):
                return True
            self._send_json({"error": "missing or invalid API access token"}, status=HTTPStatus.UNAUTHORIZED)
            return False

        def _read_json_body(self) -> dict[str, Any]:
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError as exc:
                raise JobInputError("无效的请求长度") from exc
            if length <= 0 or length > MAX_REQUEST_BYTES:
                raise JobInputError("请求为空或过大")
            try:
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise JobInputError("请求不是有效的 JSON") from exc
            if not isinstance(payload, dict):
                raise JobInputError("请求内容必须是 JSON 对象")
            return payload

        def _job_response(self, callback: Any) -> None:
            try:
                payload = callback()
            except FileNotFoundError:
                self._send_json({"error": "任务不存在"}, status=HTTPStatus.NOT_FOUND)
                return
            except JobInputError as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.CONFLICT)
                return
            self._send_json(payload)

        def _serve_asset(self, path: str) -> None:
            relative = "index.html" if path in {"/", "/index.html"} else path.lstrip("/")
            if relative.startswith("api/") or ".." in Path(relative).parts:
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            candidate = (ASSET_ROOT / relative).resolve()
            if candidate.parent != ASSET_ROOT.resolve() or not candidate.is_file():
                candidate = ASSET_ROOT / "index.html"
            if not candidate.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Web assets not found")
                return
            data = candidate.read_bytes()
            content_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
            if content_type.startswith("text/") or content_type in {"application/javascript", "application/json"}:
                content_type += "; charset=utf-8"
            self.send_response(HTTPStatus.OK)
            self._security_headers(content_type=content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _send_json(self, payload: dict[str, Any], *, status: HTTPStatus = HTTPStatus.OK) -> None:
            data = (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")
            self.send_response(status)
            self._security_headers(content_type="application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _security_headers(self, *, content_type: str) -> None:
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'",
            )

    return ThreadingHTTPServer((host, int(port)), Handler)


def serve_creator_web(
    *,
    host: str = "127.0.0.1",
    port: int = 8787,
    runs_root: str | Path = DEFAULT_RUNS_ROOT,
    api_token: str | None = None,
    rate_limit_per_minute: int = DEFAULT_RATE_LIMIT_PER_MINUTE,
) -> None:
    server = make_creator_web_server(
        host=host,
        port=port,
        runs_root=runs_root,
        api_token=api_token,
        rate_limit_per_minute=rate_limit_per_minute,
    )
    actual_host, actual_port = server.server_address
    print(f"ScriptTTS 创作台：http://{actual_host}:{actual_port}/", flush=True)
    print("API Key 只保留在本次运行内存中，不会写入任务文件。", flush=True)
    if api_token:
        print("HTTP API 已启用 Bearer token 认证。", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def _is_loopback_host(host: str) -> bool:
    return str(host or "").strip().lower() in {"127.0.0.1", "localhost", "::1"}


def _creator_openapi_spec(*, auth_required: bool) -> dict[str, Any]:
    security = [{"bearerAuth": []}] if auth_required else []
    job_id_parameter = {
        "name": "job_id",
        "in": "path",
        "required": True,
        "schema": {"type": "string", "pattern": "^job_[A-Za-z0-9_]+$"},
    }
    return {
        "openapi": "3.1.0",
        "info": {"title": "ScriptTTS Creator API", "version": "1.3.2"},
        "servers": [{"url": "/"}],
        "components": {
            "securitySchemes": {
                "bearerAuth": {"type": "http", "scheme": "bearer"},
            },
            "schemas": {
                "Provider": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["base_url", "model", "api_key"],
                    "properties": {
                        "base_url": {"type": "string", "format": "uri", "maxLength": 500},
                        "model": {"type": "string", "minLength": 1, "maxLength": 200},
                        "judge_model": {
                            "type": "string",
                            "maxLength": 200,
                            "description": "Optional independent judge model; defaults to model.",
                        },
                        "api_key": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 1000,
                            "writeOnly": True,
                            "description": "Memory-only provider credential; never persisted.",
                        },
                    },
                },
                "Story": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["prompt"],
                    "properties": {
                        "title": {"type": "string", "maxLength": 120},
                        "genre": {"type": "string", "maxLength": 160},
                        "theme": {"type": "string", "maxLength": 300},
                        "prompt": {"type": "string", "minLength": 20, "maxLength": 12000},
                        "characters": {"type": "string", "maxLength": 20, "default": "4-7"},
                        "required_elements": {
                            "oneOf": [
                                {"type": "array", "maxItems": 16, "items": {"type": "string", "maxLength": 80}},
                                {"type": "string", "description": "Comma/newline-separated convenience form."},
                            ]
                        },
                    },
                },
                "Settings": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "token_cap": {"type": "integer", "minimum": 50000, "maximum": 1500000, "default": 700000},
                        "timeout_seconds": {"type": "integer", "minimum": 15, "maximum": 900, "default": 180},
                        "max_retries": {"type": "integer", "minimum": 0, "maximum": 5, "default": 1},
                        "manual_control": {
                            "type": "boolean",
                            "default": True,
                            "description": "Pause at human handoff and AI Review boundaries.",
                        },
                    },
                },
                "CreateJobRequest": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["provider", "story"],
                    "properties": {
                        "provider": {"$ref": "#/components/schemas/Provider"},
                        "story": {"$ref": "#/components/schemas/Story"},
                        "settings": {"$ref": "#/components/schemas/Settings"},
                    },
                },
                "ResumeJobRequest": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["provider"],
                    "properties": {
                        "provider": {"$ref": "#/components/schemas/Provider"},
                        "settings": {"$ref": "#/components/schemas/Settings"},
                    },
                },
                "ContinueJobRequest": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["gate_id"],
                    "properties": {
                        "gate_id": {"type": "string", "pattern": "^gate_[A-Za-z0-9]+$"},
                        "action": {
                            "type": "string",
                            "enum": ["continue", "revise_current", "continue_with_feedback"],
                            "default": "continue",
                        },
                        "feedback": {
                            "type": "string",
                            "maxLength": 4000,
                            "description": "Human feedback for revising the current stage or guiding the next eligible story call.",
                        },
                    },
                },
                "Error": {
                    "type": "object",
                    "required": ["error"],
                    "properties": {"error": {"type": "string"}},
                },
            },
        },
        "paths": {
            "/healthz": {"get": {"summary": "Health check", "responses": {"200": {"description": "OK"}}}},
            "/api/config": {"get": {"summary": "Runtime configuration", "security": security, "responses": {"200": {"description": "OK"}}}},
            "/api/jobs": {
                "get": {"summary": "List jobs", "security": security, "responses": {"200": {"description": "OK"}}},
                "post": {
                    "summary": "Create a 30-episode job",
                    "security": security,
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/CreateJobRequest"}}},
                    },
                    "responses": {
                        "201": {"description": "Created"},
                        "400": {"description": "Invalid request or another job is active", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}}}},
                        "401": {"description": "Missing or invalid service token"},
                        "429": {"description": "Rate limit exceeded"},
                    },
                },
            },
            "/api/jobs/{job_id}": {
                "get": {
                    "summary": "Get job progress and result",
                    "security": security,
                    "parameters": [job_id_parameter],
                    "responses": {"200": {"description": "OK"}, "404": {"description": "Not found"}},
                }
            },
            "/api/jobs/{job_id}/outputs/{call_index}": {
                "get": {
                    "summary": "Get the full output of one recorded model call",
                    "security": security,
                    "parameters": [
                        job_id_parameter,
                        {"name": "call_index", "in": "path", "required": True, "schema": {"type": "integer", "minimum": 0}},
                    ],
                    "responses": {"200": {"description": "OK"}, "404": {"description": "Not found"}},
                }
            },
            "/api/jobs/{job_id}/cancel": {
                "post": {
                    "summary": "Cancel a queued or running job",
                    "security": security,
                    "parameters": [job_id_parameter],
                    "responses": {"200": {"description": "OK"}, "400": {"description": "Job cannot be cancelled"}, "404": {"description": "Not found"}},
                }
            },
            "/api/jobs/{job_id}/continue": {
                "post": {
                    "summary": "Approve the pending stage and optionally attach human Review feedback",
                    "security": security,
                    "parameters": [job_id_parameter],
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ContinueJobRequest"}}},
                    },
                    "responses": {
                        "200": {"description": "Stage continued"},
                        "404": {"description": "Not found"},
                        "409": {"description": "Gate is stale or no approval is pending"},
                    },
                }
            },
            "/api/jobs/{job_id}/resume": {
                "post": {
                    "summary": "Resume a failed, interrupted, or cancelled job from its checkpoint",
                    "security": security,
                    "parameters": [job_id_parameter],
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ResumeJobRequest"}}},
                    },
                    "responses": {
                        "200": {"description": "Resumed"},
                        "400": {"description": "Job cannot be resumed or provider input is invalid"},
                        "404": {"description": "Not found"},
                    },
                }
            },
            "/api/jobs/{job_id}/download": {
                "get": {
                    "summary": "Download canonical Markdown script",
                    "security": security,
                    "parameters": [job_id_parameter],
                    "responses": {
                        "200": {"description": "Markdown", "content": {"text/markdown": {"schema": {"type": "string"}}}},
                        "404": {"description": "Script not available"},
                    },
                }
            },
        },
    }


def _public_job_digest(metadata: dict[str, Any], job_dir: Path) -> dict[str, Any]:
    status = str(metadata.get("status") or "queued")
    return {
        "id": metadata.get("id") or job_dir.name,
        "status": status,
        "status_label": _status_label(status),
        "created_at": metadata.get("created_at"),
        "updated_at": metadata.get("updated_at"),
        "started_at": metadata.get("started_at"),
        "completed_at": metadata.get("completed_at"),
        "resumed_at": metadata.get("resumed_at"),
        "resume_count": int(metadata.get("resume_count") or 0),
        "workflow_name": metadata.get("workflow_name") or WORKFLOW_NAME,
        "workflow_version": metadata.get("workflow_version") or "v18",
        "story": metadata.get("story") or {},
        "provider": metadata.get("provider") or {},
        "settings": metadata.get("settings") or {},
        "control": metadata.get("control") or {
            "manual": False,
            "state": "running",
            "gate": None,
            "feedback_history": [],
        },
        "error": metadata.get("error"),
        "summary": metadata.get("summary") or {},
    }


def _active_purpose(events: list[dict[str, Any]]) -> str:
    starts: dict[int, str] = {}
    for item in events:
        event = item.get("event")
        if event == "llm_call_start":
            starts[int(item.get("call_index") or 0)] = str(item.get("purpose") or "")
        elif event == "llm_call_end":
            starts.pop(int(item.get("call_index") or 0), None)
    if not starts:
        return ""
    return starts[sorted(starts)[-1]]


def _stage_matches_active(stage_id: str, category: str, purpose: str) -> bool:
    if not purpose:
        return False
    if stage_id == category:
        return True
    if stage_id == "verify" and category == "repair" and "verifier" in purpose:
        return True
    return False


def _sum_usage(calls: list[dict[str, Any]]) -> dict[str, int]:
    result = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0, "call_count": len(calls)}
    for item in calls:
        usage = item.get("usage") or {}
        for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
            result[key] += int(usage.get(key) or 0)
    return result


def _latest_record(job_dir: Path) -> dict[str, Any] | None:
    records = _read_jsonl(job_dir / "records.jsonl")
    return records[-1] if records else None


def _record_error(job_dir: Path) -> str | None:
    record = _latest_record(job_dir)
    if not record:
        return None
    value = record.get("error") or record.get("judge_skip_reason")
    return str(value) if value else None


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    items: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    for line in lines:
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            items.append(value)
    return items


def _public_event(item: dict[str, Any]) -> dict[str, Any]:
    event = str(item.get("event") or "")
    purpose = str(item.get("purpose") or "")
    label = purpose_label(purpose) if purpose else _event_label(event)
    return {
        "timestamp": item.get("timestamp"),
        "event": event,
        "label": label,
        "purpose": purpose,
        "success": item.get("success"),
        "status": item.get("status"),
        "detail": _truncate(str(item.get("feedback") or item.get("title") or ""), 240),
    }


def _event_label(event: str) -> str:
    labels = {
        "run_initialized": "任务已初始化",
        "start": "工作流开始",
        "finish": "正文工作流结束",
        "judge_start": "质量复核开始",
        "judge_end": "质量复核完成",
        "record_written": "结果已保存",
        "repair_outcome": "局部修复已记录",
        "planning_reconciliation": "计划对齐完成",
        "human_gate_opened": "等待人工 Review 当前阶段",
        "human_gate_continued": "人工 Review 已提交",
        "human_gate_cancelled": "人工确认阶段已取消",
        "human_revision_start": "正在按人工意见修改当前阶段",
        "human_revision_end": "当前阶段已按人工意见重新生成",
    }
    return labels.get(event, event.replace("_", " ") or "阶段更新")


def _status_label(status: str) -> str:
    return {
        "queued": "等待启动",
        "running": "正在创作",
        "cancelling": "正在停止",
        "completed": "创作完成",
        "failed": "生成失败",
        "cancelled": "已取消",
        "interrupted": "运行中断",
    }.get(status, status)


def _case_payload(case: ScriptCase) -> dict[str, Any]:
    return {
        "id": case.id,
        "genre": case.genre,
        "theme": case.theme,
        "user_prompt": case.user_prompt,
        "constraints": case.constraints,
    }


def _read_creator_case(path: Path) -> ScriptCase:
    try:
        line = next(item for item in path.read_text(encoding="utf-8").splitlines() if item.strip())
        payload = json.loads(line)
    except (OSError, StopIteration, json.JSONDecodeError) as exc:
        raise JobInputError("原始创作需求缺失或损坏，无法从检查点继续") from exc
    required = ("id", "genre", "theme", "user_prompt", "constraints")
    if not isinstance(payload, dict) or any(key not in payload for key in required):
        raise JobInputError("原始创作需求缺少必要字段，无法从检查点继续")
    if not isinstance(payload.get("constraints"), dict):
        raise JobInputError("原始创作约束损坏，无法从检查点继续")
    return ScriptCase(
        id=str(payload["id"]),
        genre=str(payload["genre"]),
        theme=str(payload["theme"]),
        user_prompt=str(payload["user_prompt"]),
        constraints=dict(payload["constraints"]),
    )


def _required_text(value: Any, label: str, *, limit: int) -> str:
    text = str(value or "").strip()
    if not text:
        raise JobInputError(f"请填写{label}")
    if len(text) > limit:
        raise JobInputError(f"{label}不能超过 {limit} 个字符")
    return text


def _optional_text(value: Any, *, limit: int) -> str:
    text = str(value or "").strip()
    return text[:limit]


def _string_list(value: Any, *, max_items: int, item_limit: int) -> list[str]:
    if isinstance(value, str):
        parts = re.split(r"[,，\n]", value)
    elif isinstance(value, list):
        parts = [str(item) for item in value]
    else:
        parts = []
    result: list[str] = []
    for part in parts:
        text = part.strip()[:item_limit]
        if text and text not in result:
            result.append(text)
        if len(result) >= max_items:
            break
    return result


def _bounded_int(value: Any, label: str, minimum: int, maximum: int, default: int) -> int:
    if value in {None, ""}:
        return default
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise JobInputError(f"{label}必须是整数") from exc
    if parsed < minimum or parsed > maximum:
        raise JobInputError(f"{label}必须在 {minimum} 到 {maximum} 之间")
    return parsed


def _boolean_value(value: Any, *, default: bool) -> bool:
    if value is None or value == "":
        return bool(default)
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in {"1", "true", "yes", "on"}:
        return True
    if text in {"0", "false", "no", "off"}:
        return False
    raise JobInputError("人工接力设置必须是布尔值")


def _append_jsonl(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


def _truncate(value: str, limit: int) -> str:
    return value if len(value) <= limit else value[:limit].rstrip() + "\n…"


def _redact_secret(value: str, secret: str) -> str:
    return value.replace(secret, "[REDACTED]") if secret else value


def _safe_download_name(value: str) -> str:
    safe = re.sub(r"[\\/:*?\"<>|\r\n]+", "_", value).strip(" ._")
    return (safe or "ScriptTTS_剧本")[:80]


def _urlquote(value: str) -> str:
    from urllib.parse import quote

    return quote(value, safe="")


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")
