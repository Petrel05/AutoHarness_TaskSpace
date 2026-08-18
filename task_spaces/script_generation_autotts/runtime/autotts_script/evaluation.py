from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import traceback
from typing import Any

from .cases import ScriptCase
from .clients import BaseLLMClient, LLMResponse
from .judge import JUDGE_PROTOCOL_VERSION, JudgeResult, evaluate_script
from .rubric import rubric_hash
from .usage import TokenUsage
from .workflow import (
    BudgetExceeded,
    RunContext,
    WorkflowLLM,
    WorkflowResult,
    load_workflow,
    normalize_workflow_result,
)


@dataclass
class EvaluationSummary:
    workflow_name: str
    betas: list[float]
    case_count: int
    repeats: int
    mean_quality: float
    production_tokens: int
    judge_tokens: int
    utility: float
    records_path: str
    summary_path: str


@dataclass
class SampleSummary:
    workflow_name: str
    stage: str
    betas: list[float]
    case_count: int
    repeats: int
    production_tokens: int
    records_path: str
    summary_path: str


class CheckpointCacheMiss(RuntimeError):
    """Expected stop used by an offline checkpoint compatibility preflight."""

    def __init__(self, *, call_index: int, purpose: str, cached_count: int) -> None:
        self.call_index = call_index
        self.purpose = purpose
        self.cached_count = cached_count
        super().__init__(
            f"checkpoint cache ends at call {call_index - 1}; "
            f"first live call would be {call_index}:{purpose}"
        )


class CheckpointWorkflowLLM(WorkflowLLM):
    def __init__(
        self,
        client: BaseLLMClient,
        ctx: RunContext,
        *,
        checkpoint_path: Path,
        record_key: str,
        cache_only: bool = False,
    ) -> None:
        super().__init__(client, ctx)
        self.checkpoint_path = checkpoint_path
        self.record_key = record_key
        self.cache_only = bool(cache_only)
        self.checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        self.checkpoint_path.touch(exist_ok=True)
        self.stage_outputs_dir = self.checkpoint_path.parent / "stage_outputs"
        self.stage_outputs_dir.mkdir(exist_ok=True)
        self.cached_calls = self._load_cached_calls()
        self.call_index = 0

    def complete(
        self,
        *,
        system: str,
        user: str,
        temperature: float = 0.7,
        max_tokens: int | None = 1600,
        purpose: str = "generation",
    ) -> str:
        call_no = self.call_index
        self.call_index += 1
        replay = call_no < len(self.cached_calls)
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

        # Product surfaces may pause before a live stage and add explicit human
        # feedback to that one call. This is an optional runner hook; workflow
        # code and checkpoint replay semantics remain unchanged.
        prepare_call = getattr(self.client, "prepare_workflow_call", None)
        if not replay and not self.cache_only and callable(prepare_call):
            prepared = prepare_call(
                purpose=purpose,
                messages=messages,
                context=self.ctx,
            )
            if prepared is not None:
                messages = [dict(message) for message in prepared]
        prepared_system = str(messages[0].get("content") or system)
        prepared_user = str(messages[-1].get("content") or user)
        prompt_text = "\n".join(str(message.get("content") or "") for message in messages)
        prompt_chars = len(prompt_text)
        self.ctx.record(
            "llm_call_start",
            record_key=self.record_key,
            call_index=call_no,
            purpose=purpose,
            prompt_chars=prompt_chars,
            max_tokens=max_tokens,
            temperature=temperature,
            replay=replay,
        )

        if call_no < len(self.cached_calls):
            item = self.cached_calls[call_no]
            if item.get("purpose") != purpose:
                raise RuntimeError(
                    "Checkpoint call mismatch at "
                    f"{call_no}: cached={item.get('purpose')} current={purpose}"
                )
            usage = TokenUsage(**item["usage"])
            text = str(item["text"])
            review_replay = getattr(self.client, "review_replayed_workflow_completion", None)
            if callable(review_replay):
                reviewed = review_replay(
                    purpose=purpose,
                    messages=messages,
                    response=LLMResponse(
                        text=text,
                        usage=usage,
                        model=str(item.get("model") or ""),
                    ),
                    temperature=temperature,
                    max_tokens=max_tokens,
                    context=self.ctx,
                )
                if reviewed is not None and (
                    reviewed.text != text
                    or reviewed.usage.as_dict() != usage.as_dict()
                    or reviewed.model != str(item.get("model") or "")
                ):
                    text = reviewed.text
                    usage = reviewed.usage
                    item = {
                        **item,
                        "model": reviewed.model,
                        "usage": usage.as_dict(),
                        "completion_chars": len(text),
                        "text": text,
                    }
                    self.cached_calls[call_no] = item
                    self._replace_cached_call(call_no, item)
            stage_output_path = _write_stage_output_file(
                self.stage_outputs_dir,
                record_key=self.record_key,
                call_index=call_no,
                purpose=purpose,
                model=str(item.get("model") or ""),
                usage=usage.as_dict(),
                prompt_chars=int(item.get("prompt_chars") or prompt_chars),
                completion_chars=int(item.get("completion_chars") or len(text)),
                system_prompt=str(item.get("system") or prepared_system),
                user_prompt=str(item.get("user") or prepared_user),
                text=text,
                replay=True,
            )
            self.ctx.record(
                "llm_checkpoint_replay",
                record_key=self.record_key,
                call_index=call_no,
                purpose=purpose,
                completion_chars=len(text),
                stage_output_path=str(stage_output_path),
            )
            self.ctx.record(
                "llm_call_end",
                record_key=self.record_key,
                call_index=call_no,
                purpose=purpose,
                replay=True,
                usage=usage.as_dict(),
                completion_chars=len(text),
                stage_output_path=str(stage_output_path),
            )
            self.ctx.record_call(
                purpose=purpose,
                model=str(item["model"]),
                usage=usage,
                prompt_chars=int(item.get("prompt_chars") or prompt_chars),
                completion_chars=int(item.get("completion_chars") or len(text)),
            )
            return text

        if self.cache_only:
            raise CheckpointCacheMiss(
                call_index=call_no,
                purpose=purpose,
                cached_count=len(self.cached_calls),
            )

        response = self.client.complete(
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        # A product runner may let a person review the just-generated stage
        # before the workflow parses or commits it. The hook may return a
        # revised response, but the workflow still receives one ordinary stage
        # result and keeps its existing control flow unchanged.
        review_completion = getattr(self.client, "review_workflow_completion", None)
        if callable(review_completion):
            reviewed = review_completion(
                purpose=purpose,
                messages=messages,
                response=response,
                temperature=temperature,
                max_tokens=max_tokens,
                context=self.ctx,
            )
            if reviewed is not None:
                response = reviewed
        usage = response.usage
        if usage.total_tokens <= 0:
            usage = TokenUsage.from_text(prompt_text, response.text)
        item = {
            "record_key": self.record_key,
            "call_index": call_no,
            "purpose": purpose,
            "model": response.model,
            "usage": usage.as_dict(),
            "prompt_chars": prompt_chars,
            "completion_chars": len(response.text),
            "system": prepared_system,
            "user": prepared_user,
            "text": response.text,
        }
        with self.checkpoint_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        stage_output_path = _write_stage_output_file(
            self.stage_outputs_dir,
            record_key=self.record_key,
            call_index=call_no,
            purpose=purpose,
            model=response.model,
            usage=usage.as_dict(),
            prompt_chars=prompt_chars,
            completion_chars=len(response.text),
            system_prompt=prepared_system,
            user_prompt=prepared_user,
            text=response.text,
            replay=False,
        )
        self.ctx.record(
            "llm_call_end",
            record_key=self.record_key,
            call_index=call_no,
            purpose=purpose,
            replay=False,
            usage=usage.as_dict(),
            completion_chars=len(response.text),
            stage_output_path=str(stage_output_path),
        )
        self.ctx.record_call(
            purpose=purpose,
            model=response.model,
            usage=usage,
            prompt_chars=prompt_chars,
            completion_chars=len(response.text),
        )
        return response.text

    def _load_cached_calls(self) -> list[dict[str, Any]]:
        calls: list[dict[str, Any]] = []
        for line_no, line in enumerate(
            self.checkpoint_path.read_text(encoding="utf-8").splitlines(),
            start=1,
        ):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                item = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    f"Invalid checkpoint JSON at line {line_no}: {exc}"
                ) from exc
            item_key = str(item.get("record_key") or "")
            if item_key == self.record_key:
                calls.append(item)
        calls.sort(key=lambda item: int(item.get("call_index") or 0))
        return calls

    def _replace_cached_call(self, call_no: int, replacement: dict[str, Any]) -> None:
        """Persist a human-approved replacement for one replayed stage."""

        rewritten: list[str] = []
        replaced = False
        for line in self.checkpoint_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            item = json.loads(stripped)
            if (
                not replaced
                and str(item.get("record_key") or "") == self.record_key
                and int(item.get("call_index") or 0) == call_no
            ):
                rewritten.append(json.dumps(replacement, ensure_ascii=False))
                replaced = True
            else:
                rewritten.append(json.dumps(item, ensure_ascii=False))
        if not replaced:
            raise RuntimeError(f"checkpoint call {call_no} disappeared during human Review")
        temporary = self.checkpoint_path.with_suffix(self.checkpoint_path.suffix + ".rewrite.tmp")
        temporary.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
        temporary.replace(self.checkpoint_path)


def preflight_long30_checkpoint(
    *,
    workflow_path: str | Path,
    cases: list[ScriptCase],
    seed_checkpoint_path: str | Path,
    betas: list[float],
    repeats: int = 1,
    emergency_token_cap: int = 320_000,
) -> dict[str, Any]:
    """Replay a seed without network access and report the first live call.

    This exercises the actual workflow control flow and purpose checks. It does
    not create a formal run directory, call a provider, judge scripts, or turn
    compatibility into quality evidence.
    """

    if not cases:
        raise RuntimeError("checkpoint preflight requires at least one selected case")
    workflow_name, run_fn, _module = load_workflow(workflow_path)
    repeats = max(1, int(repeats))
    results: list[dict[str, Any]] = []

    class _NoLiveClient:
        def complete(self, *_args: Any, **_kwargs: Any) -> Any:
            raise AssertionError("checkpoint preflight attempted a live client call")

    with tempfile.TemporaryDirectory(prefix="scriptts-checkpoint-preflight-") as tmp:
        checkpoint_path = Path(tmp) / "llm_checkpoint.jsonl"
        seed = _seed_long30_checkpoint(
            checkpoint_path=checkpoint_path,
            seed_path=Path(seed_checkpoint_path),
            workflow_name=workflow_name,
            cases=cases,
            betas=betas,
            repeats=repeats,
        )
        for beta in betas:
            for case in cases:
                for sample_index in range(1, repeats + 1):
                    record_key = _long30_record_key(
                        workflow_name=workflow_name,
                        case_id=case.id,
                        beta=beta,
                        sample_index=sample_index,
                    )
                    ctx = RunContext(
                        case_id=case.id,
                        workflow_name=workflow_name,
                        beta=beta,
                        emergency_token_cap=emergency_token_cap,
                        record_key=record_key,
                    )
                    llm = CheckpointWorkflowLLM(
                        _NoLiveClient(),  # type: ignore[arg-type]
                        ctx,
                        checkpoint_path=checkpoint_path,
                        record_key=record_key,
                        cache_only=True,
                    )
                    base = {
                        "record_key": record_key,
                        "case_id": case.id,
                        "beta": beta,
                        "sample_index": sample_index,
                        "cached_call_count": len(llm.cached_calls),
                    }
                    try:
                        run_fn(case, llm, beta, ctx)
                    except CheckpointCacheMiss as exc:
                        results.append(
                            {
                                **base,
                                "status": "ready_for_live_continuation",
                                "compatible": True,
                                "replayed_call_count": exc.call_index,
                                "next_call_index": exc.call_index,
                                "next_purpose": exc.purpose,
                            }
                        )
                    except Exception as exc:
                        results.append(
                            {
                                **base,
                                "status": "incompatible_or_workflow_error",
                                "compatible": False,
                                "replayed_call_count": min(llm.call_index, len(llm.cached_calls)),
                                "error": str(exc),
                            }
                        )
                    else:
                        all_used = llm.call_index == len(llm.cached_calls)
                        results.append(
                            {
                                **base,
                                "status": (
                                    "checkpoint_completes_workflow"
                                    if all_used
                                    else "workflow_finished_before_checkpoint_end"
                                ),
                                "compatible": all_used,
                                "replayed_call_count": llm.call_index,
                                "unused_cached_call_count": max(
                                    0, len(llm.cached_calls) - llm.call_index
                                ),
                            }
                        )

    return {
        "workflow_name": workflow_name,
        "seed_checkpoint": str(Path(seed_checkpoint_path)),
        "selected_call_count": seed["imported_call_count"],
        "network_calls": 0,
        "compatible": all(item["compatible"] for item in results),
        "results": results,
    }


def _write_stage_output_file(
    output_dir: Path,
    *,
    record_key: str,
    call_index: int,
    purpose: str,
    model: str,
    usage: dict[str, Any],
    prompt_chars: int,
    completion_chars: int,
    system_prompt: str,
    user_prompt: str,
    text: str,
    replay: bool,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    stage = _stage_category_from_purpose(purpose)
    filename = f"{_safe_filename(record_key, limit=80)}__{call_index:03d}_{stage}_{_safe_filename(purpose)}.md"
    path = output_dir / filename
    body = (
        f"# LLM Stage Output {call_index}\n\n"
        f"- Record key: `{record_key}`\n"
        f"- Stage: `{stage}`\n"
        f"- Purpose: `{purpose}`\n"
        f"- Model: `{model}`\n"
        f"- Replay: `{str(bool(replay)).lower()}`\n"
        f"- Prompt chars: `{prompt_chars}`\n"
        f"- Completion chars: `{completion_chars}`\n"
        f"- Usage: `{json.dumps(usage, ensure_ascii=False)}`\n\n"
        "## Prompt\n\n"
        "### System\n\n"
        "```text\n"
        f"{system_prompt.rstrip()}\n"
        "```\n\n"
        "### User\n\n"
        "```text\n"
        f"{user_prompt.rstrip()}\n"
        "```\n\n"
        "## Output\n\n"
        "```text\n"
        f"{text.rstrip()}\n"
        "```\n"
    )
    path.write_text(body, encoding="utf-8")
    return path


def _stage_category_from_purpose(purpose: str) -> str:
    value = str(purpose or "").lower()
    if "planning_contract" in value:
        return "planning"
    if "outline" in value or "state_refine" in value or "character_outline" in value:
        return "planning"
    if "header" in value:
        return "header"
    if "verifier" in value or "semantic" in value or "reconciliation" in value:
        return "verifier"
    if "repair" in value or "retry" in value:
        return "repair"
    if "episode_batch" in value:
        return "rollout"
    return "other"


def _safe_filename(value: str, *, limit: int = 96) -> str:
    safe = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in str(value or "stage"))
    safe = "_".join(part for part in safe.split("_") if part)
    return (safe or "stage")[:limit]


def quality_cost_utility(
    *,
    mean_quality: float,
    production_tokens: int,
    direct_baseline_tokens: int,
    penalty_weight: float = 2.0,
) -> float:
    if direct_baseline_tokens <= 0 or production_tokens <= 0:
        return mean_quality
    ratio = production_tokens / direct_baseline_tokens
    penalty = penalty_weight * max(0.0, math.log2(ratio))
    return mean_quality - penalty


def evaluate_workflow_file(
    *,
    workflow_path: str | Path,
    cases: list[ScriptCase],
    generator_client: BaseLLMClient,
    judge_client: BaseLLMClient,
    rubric: dict[str, Any],
    betas: list[float],
    out_dir: str | Path,
    emergency_token_cap: int = 120_000,
    direct_baseline_tokens: int | None = None,
    penalty_weight: float = 2.0,
    repeats: int = 1,
    progress: bool = True,
) -> EvaluationSummary:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    workflow_name, run_fn, _module = load_workflow(workflow_path)
    snapshot_path = out_dir / f"{workflow_name}_snapshot.py"
    shutil.copyfile(workflow_path, snapshot_path)

    records_path = out_dir / "records.jsonl"
    records: list[dict[str, Any]] = []
    total_prod = 0
    total_judge = 0
    scores: list[float] = []
    valid_scores: list[float] = []
    rub_hash = rubric_hash(rubric)
    started_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    repeats = max(1, int(repeats))

    with records_path.open("w", encoding="utf-8") as handle:
        for beta in betas:
            for case in cases:
                for sample_index in range(1, repeats + 1):
                    repeat_text = f" sample={sample_index}/{repeats}" if repeats > 1 else ""
                    if progress:
                        print(
                            f"[eval] workflow={workflow_name} beta={beta} case={case.id}"
                            f"{repeat_text} generating",
                            file=sys.stderr,
                            flush=True,
                        )
                    ctx = RunContext(
                        case_id=case.id,
                        workflow_name=workflow_name,
                        beta=beta,
                        emergency_token_cap=emergency_token_cap,
                    )
                    ctx.record("eval_iteration", sample_index=sample_index, repeats=repeats)
                    workflow_result = _run_one_workflow(
                        run_fn=run_fn,
                        case=case,
                        generator_client=generator_client,
                        beta=beta,
                        ctx=ctx,
                    )
                    if progress:
                        print(
                            f"[eval] workflow={workflow_name} beta={beta} case={case.id}"
                            f"{repeat_text} judging",
                            file=sys.stderr,
                            flush=True,
                        )
                    judge_result = evaluate_script(
                        client=judge_client,
                        rubric=rubric,
                        case=case,
                        script=workflow_result.script,
                    )
                    record = _build_record(
                        case=case,
                        beta=beta,
                        workflow_name=workflow_name,
                        workflow_result=workflow_result,
                        judge_result=judge_result,
                        ctx=ctx,
                        rubric_hash_value=rub_hash,
                        started_at=started_at,
                        sample_index=sample_index,
                        repeats=repeats,
                    )
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                    handle.flush()
                    records.append(record)
                    total_prod += int(record["production_usage"]["total_tokens"])
                    total_judge += int(record["judge_usage"]["total_tokens"])
                    scores.append(float(record["judge"]["overall_score"]))
                    if record["judge_valid_json"]:
                        valid_scores.append(float(record["judge"]["overall_score"]))
                    if progress:
                        print(
                            f"[eval] workflow={workflow_name} beta={beta} case={case.id}"
                            f"{repeat_text} score={record['judge']['overall_score']} "
                            f"prod_tokens={record['production_usage']['total_tokens']} "
                            f"judge_tokens={record['judge_usage']['total_tokens']}",
                            file=sys.stderr,
                            flush=True,
                        )

    mean_quality = sum(scores) / len(scores) if scores else 0.0
    mean_quality_valid = sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
    baseline_tokens = direct_baseline_tokens or total_prod
    utility = quality_cost_utility(
        mean_quality=mean_quality,
        production_tokens=total_prod,
        direct_baseline_tokens=baseline_tokens,
        penalty_weight=penalty_weight,
    )
    summary = {
        "workflow_name": workflow_name,
        "workflow_path": str(workflow_path),
        "workflow_snapshot": str(snapshot_path),
        "rubric_hash": rub_hash,
        "betas": betas,
        "case_count": len(cases),
        "repeats": repeats,
        "record_count": len(records),
        "mean_quality": mean_quality,
        "mean_quality_valid_judges": mean_quality_valid,
        "valid_judge_count": len(valid_scores),
        "invalid_judge_count": len(scores) - len(valid_scores),
        "production_tokens": total_prod,
        "judge_tokens": total_judge,
        "direct_baseline_tokens": baseline_tokens,
        "penalty_weight": penalty_weight,
        "utility": utility,
        "by_beta": _by_beta(records, direct_baseline_tokens=direct_baseline_tokens),
        "best_record": _best_record_digest(records),
        "issue_histogram": _issue_histogram(records),
    }
    summary_path = out_dir / "summary.json"
    with summary_path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    _write_readable_exports(out_dir=out_dir, records=records)
    return EvaluationSummary(
        workflow_name=workflow_name,
        betas=betas,
        case_count=len(cases),
        repeats=repeats,
        mean_quality=mean_quality,
        production_tokens=total_prod,
        judge_tokens=total_judge,
        utility=utility,
        records_path=str(records_path),
        summary_path=str(summary_path),
    )


def sample_workflow_file(
    *,
    workflow_path: str | Path,
    cases: list[ScriptCase],
    generator_client: BaseLLMClient,
    betas: list[float],
    out_dir: str | Path,
    stage: str = "full",
    repeats: int = 1,
    emergency_token_cap: int = 120_000,
    progress: bool = True,
) -> SampleSummary:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    workflow_name, run_fn, module = load_workflow(workflow_path)
    snapshot_path = out_dir / f"{workflow_name}_snapshot.py"
    shutil.copyfile(workflow_path, snapshot_path)
    diagnostic_fn = getattr(module, "diagnose", None)
    if stage != "full" and not callable(diagnostic_fn):
        raise RuntimeError(
            f"Workflow {workflow_path} does not define diagnose(case, llm, beta, ctx, stage)"
        )

    records_path = out_dir / "records.jsonl"
    records: list[dict[str, Any]] = []
    total_prod = 0
    started_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    repeats = max(1, int(repeats))
    with records_path.open("w", encoding="utf-8") as handle:
        for beta in betas:
            for case in cases:
                for sample_index in range(1, repeats + 1):
                    if progress:
                        repeat_text = f" sample={sample_index}/{repeats}" if repeats > 1 else ""
                        print(
                            f"[sample] workflow={workflow_name} stage={stage} beta={beta} "
                            f"case={case.id}{repeat_text} generating",
                            file=sys.stderr,
                            flush=True,
                        )
                    ctx = RunContext(
                        case_id=case.id,
                        workflow_name=workflow_name,
                        beta=beta,
                        emergency_token_cap=emergency_token_cap,
                    )
                    ctx.record("sample_iteration", sample_index=sample_index, repeats=repeats)
                    if stage == "full":
                        workflow_result = _run_one_workflow(
                            run_fn=run_fn,
                            case=case,
                            generator_client=generator_client,
                            beta=beta,
                            ctx=ctx,
                        )
                    else:
                        workflow_result = _run_one_diagnostic(
                            diagnostic_fn=diagnostic_fn,
                            case=case,
                            generator_client=generator_client,
                            beta=beta,
                            ctx=ctx,
                            stage=stage,
                        )
                    record = _build_sample_record(
                        case=case,
                        beta=beta,
                        workflow_name=workflow_name,
                        workflow_result=workflow_result,
                        ctx=ctx,
                        started_at=started_at,
                        stage=stage,
                        sample_index=sample_index,
                        repeats=repeats,
                    )
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                    handle.flush()
                    records.append(record)
                    total_prod += int(record["production_usage"]["total_tokens"])
                    if progress:
                        repeat_text = f" sample={sample_index}/{repeats}" if repeats > 1 else ""
                        print(
                            f"[sample] workflow={workflow_name} stage={stage} beta={beta} "
                            f"case={case.id}{repeat_text} success={record['success']} "
                            f"prod_tokens={record['production_usage']['total_tokens']}",
                            file=sys.stderr,
                            flush=True,
                        )

    summary = {
        "workflow_name": workflow_name,
        "workflow_path": str(workflow_path),
        "workflow_snapshot": str(snapshot_path),
        "stage": stage,
        "betas": betas,
        "case_count": len(cases),
        "repeats": repeats,
        "record_count": len(records),
        "production_tokens": total_prod,
        "by_case_beta": _sample_by_case_beta(records),
        "records_path": str(records_path),
        "artifacts_path": str(out_dir / "artifacts"),
        "note": "Generator-only sample; no judge score is produced.",
    }
    summary_path = out_dir / "summary.json"
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    _write_sample_exports(out_dir=out_dir, records=records)
    return SampleSummary(
        workflow_name=workflow_name,
        stage=stage,
        betas=betas,
        case_count=len(cases),
        repeats=repeats,
        production_tokens=total_prod,
        records_path=str(records_path),
        summary_path=str(summary_path),
    )


def long30_run_workflow_file(
    *,
    workflow_path: str | Path,
    prompts_path: str | Path,
    cases: list[ScriptCase],
    generator_client: BaseLLMClient,
    judge_client: BaseLLMClient,
    rubric: dict[str, Any],
    betas: list[float],
    out_dir: str | Path,
    emergency_token_cap: int = 320_000,
    repeats: int = 1,
    progress: bool = True,
    seed_checkpoint_path: str | Path | None = None,
) -> dict[str, Any]:
    if not cases:
        raise RuntimeError("long30-run requires at least one selected case")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    workflow_name, run_fn, module = load_workflow(workflow_path)
    workflow_snapshot = out_dir / "workflow_snapshot.py"
    prompt_snapshot = out_dir / "prompt_snapshot.jsonl"
    checkpoint_path = out_dir / "llm_checkpoint.jsonl"
    stage_events_path = out_dir / "stage_events.jsonl"
    stage_outputs_dir = out_dir / "stage_outputs"
    records_path = out_dir / "records.jsonl"
    shutil.copyfile(workflow_path, workflow_snapshot)
    workflow_dependencies = _snapshot_workflow_dependencies(
        module=module,
        out_dir=out_dir,
        root_workflow_path=Path(workflow_path),
    )
    _write_prompt_snapshot(prompt_snapshot, cases)
    seed_checkpoint = _seed_long30_checkpoint(
        checkpoint_path=checkpoint_path,
        seed_path=Path(seed_checkpoint_path) if seed_checkpoint_path else None,
        workflow_name=workflow_name,
        cases=cases,
        betas=betas,
        repeats=max(1, int(repeats)),
    )
    checkpoint_path.touch(exist_ok=True)
    stage_events_path.touch(exist_ok=True)
    stage_outputs_dir.mkdir(exist_ok=True)
    _append_stage_event(
        stage_events_path,
        "run_initialized",
        workflow_name=workflow_name,
        workflow_path=str(workflow_path),
        workflow_dependencies=workflow_dependencies,
        case_ids=[case.id for case in cases],
        betas=betas,
        repeats=repeats,
        seed_checkpoint=seed_checkpoint,
    )

    records = _load_records_jsonl(records_path)
    records_by_key = {_long30_record_key_from_record(record): record for record in records}
    rub_hash = rubric_hash(rubric)
    repeats = max(1, int(repeats))

    _write_reflection_files(out_dir=out_dir, records=records, overwrite_template=True)
    _write_long30_outputs(
        out_dir=out_dir,
        records_path=records_path,
        records=records,
        workflow_name=workflow_name,
        workflow_path=Path(workflow_path),
        workflow_snapshot=workflow_snapshot,
        prompts_path=Path(prompts_path),
        prompt_snapshot=prompt_snapshot,
        checkpoint_path=checkpoint_path,
        workflow_dependencies=workflow_dependencies,
        rubric_hash_value=rub_hash,
        betas=betas,
        cases=cases,
        repeats=repeats,
    )

    for beta in betas:
        for case in cases:
            for sample_index in range(1, repeats + 1):
                record_key = _long30_record_key(
                    workflow_name=workflow_name,
                    case_id=case.id,
                    beta=beta,
                    sample_index=sample_index,
                )
                existing = records_by_key.get(record_key)
                if isinstance((existing or {}).get("judge"), dict):
                    _append_stage_event(
                        stage_events_path,
                        "record_resume_skipped",
                        record_key=record_key,
                        case_id=case.id,
                        beta=beta,
                        sample_index=sample_index,
                        reason="judged_record_exists",
                    )
                    if progress:
                        print(
                            f"[long30] workflow={workflow_name} beta={beta} case={case.id} "
                            f"sample={sample_index}/{repeats} resumed judged record",
                            file=sys.stderr,
                            flush=True,
                        )
                    continue

                if progress:
                    print(
                        f"[long30] workflow={workflow_name} beta={beta} case={case.id} "
                        f"sample={sample_index}/{repeats} generating",
                        file=sys.stderr,
                        flush=True,
                    )
                started_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
                ctx = RunContext(
                    case_id=case.id,
                    workflow_name=workflow_name,
                    beta=beta,
                    emergency_token_cap=emergency_token_cap,
                    live_trace_path=stage_events_path,
                    record_key=record_key,
                )
                ctx.record(
                    "long30_iteration",
                    sample_index=sample_index,
                    repeats=repeats,
                    record_key=record_key,
                    checkpoint_path=str(checkpoint_path),
                )
                workflow_result = _run_one_workflow_checkpointed(
                    run_fn=run_fn,
                    case=case,
                    generator_client=generator_client,
                    beta=beta,
                    ctx=ctx,
                    checkpoint_path=checkpoint_path,
                    record_key=record_key,
                )

                if not workflow_result.success or not str(workflow_result.script or "").strip():
                    skip_reason = (
                        "generation_failed"
                        if not workflow_result.success
                        else "empty_script"
                    )
                    record = _build_unjudged_record(
                        case=case,
                        beta=beta,
                        workflow_name=workflow_name,
                        workflow_result=workflow_result,
                        ctx=ctx,
                        rubric_hash_value=rub_hash,
                        started_at=started_at,
                        sample_index=sample_index,
                        repeats=repeats,
                        judge_skip_reason=skip_reason,
                    )
                    record["record_key"] = record_key
                    record["long30_protocol_version"] = "long30_v1_same_dir_checkpoint_judge_reflection"
                    record["judge_protocol_version"] = JUDGE_PROTOCOL_VERSION
                    _append_stage_event(
                        stage_events_path,
                        "judge_skipped",
                        record_key=record_key,
                        case_id=case.id,
                        beta=beta,
                        sample_index=sample_index,
                        skip_reason=skip_reason,
                    )
                    if record_key in records_by_key:
                        records = [
                            old_record
                            for old_record in records
                            if _long30_record_key_from_record(old_record) != record_key
                        ]
                    records.append(record)
                    records_by_key[record_key] = record
                    _write_long30_outputs(
                        out_dir=out_dir,
                        records_path=records_path,
                        records=records,
                        workflow_name=workflow_name,
                        workflow_path=Path(workflow_path),
                        workflow_snapshot=workflow_snapshot,
                        prompts_path=Path(prompts_path),
                        prompt_snapshot=prompt_snapshot,
                        checkpoint_path=checkpoint_path,
                        workflow_dependencies=workflow_dependencies,
                        rubric_hash_value=rub_hash,
                        betas=betas,
                        cases=cases,
                        repeats=repeats,
                    )
                    _append_stage_event(
                        stage_events_path,
                        "record_written",
                        record_key=record_key,
                        case_id=case.id,
                        beta=beta,
                        sample_index=sample_index,
                        judged=False,
                    )
                    if progress:
                        print(
                            f"[long30] workflow={workflow_name} beta={beta} case={case.id} "
                            f"sample={sample_index}/{repeats} skipped_judge={skip_reason} "
                            f"prod_tokens={record['production_usage']['total_tokens']}",
                            file=sys.stderr,
                            flush=True,
                        )
                    continue

                if progress:
                    print(
                        f"[long30] workflow={workflow_name} beta={beta} case={case.id} "
                        f"sample={sample_index}/{repeats} judging",
                        file=sys.stderr,
                        flush=True,
                    )
                _append_stage_event(
                    stage_events_path,
                    "judge_start",
                    record_key=record_key,
                    case_id=case.id,
                    beta=beta,
                    sample_index=sample_index,
                    script_chars=len(workflow_result.script),
                    rubric_hash=rub_hash,
                )
                judge_result = evaluate_script(
                    client=judge_client,
                    rubric=rubric,
                    case=case,
                    script=workflow_result.script,
                )
                _append_stage_event(
                    stage_events_path,
                    "judge_end",
                    record_key=record_key,
                    case_id=case.id,
                    beta=beta,
                    sample_index=sample_index,
                    valid_json=judge_result.valid_json,
                    score=judge_result.payload.get("overall_score"),
                    judge_tokens=judge_result.usage.total_tokens,
                )
                record = _build_record(
                    case=case,
                    beta=beta,
                    workflow_name=workflow_name,
                    workflow_result=workflow_result,
                    judge_result=judge_result,
                    ctx=ctx,
                    rubric_hash_value=rub_hash,
                    started_at=started_at,
                    sample_index=sample_index,
                    repeats=repeats,
                )
                record["record_key"] = record_key
                record["long30_protocol_version"] = "long30_v1_same_dir_checkpoint_judge_reflection"
                record["judge_protocol_version"] = JUDGE_PROTOCOL_VERSION

                if record_key in records_by_key:
                    records = [
                        old_record
                        for old_record in records
                        if _long30_record_key_from_record(old_record) != record_key
                    ]
                records.append(record)
                records_by_key[record_key] = record
                summary = _write_long30_outputs(
                    out_dir=out_dir,
                    records_path=records_path,
                    records=records,
                    workflow_name=workflow_name,
                    workflow_path=Path(workflow_path),
                    workflow_snapshot=workflow_snapshot,
                    prompts_path=Path(prompts_path),
                    prompt_snapshot=prompt_snapshot,
                    checkpoint_path=checkpoint_path,
                    workflow_dependencies=workflow_dependencies,
                    rubric_hash_value=rub_hash,
                    betas=betas,
                    cases=cases,
                    repeats=repeats,
                )
                _append_stage_event(
                    stage_events_path,
                    "record_written",
                    record_key=record_key,
                    case_id=case.id,
                    beta=beta,
                    sample_index=sample_index,
                    judged=True,
                    score=record["judge"].get("overall_score"),
                )
                if progress:
                    print(
                        f"[long30] workflow={workflow_name} beta={beta} case={case.id} "
                        f"sample={sample_index}/{repeats} score={record['judge']['overall_score']} "
                        f"prod_tokens={record['production_usage']['total_tokens']} "
                        f"judge_tokens={record['judge_usage']['total_tokens']}",
                        file=sys.stderr,
                        flush=True,
                    )

    return _write_long30_outputs(
        out_dir=out_dir,
        records_path=records_path,
        records=records,
        workflow_name=workflow_name,
        workflow_path=Path(workflow_path),
        workflow_snapshot=workflow_snapshot,
        prompts_path=Path(prompts_path),
        prompt_snapshot=prompt_snapshot,
        checkpoint_path=checkpoint_path,
        workflow_dependencies=workflow_dependencies,
        rubric_hash_value=rub_hash,
        betas=betas,
        cases=cases,
        repeats=repeats,
    )


def validate_long30_run(out_dir: str | Path) -> dict[str, Any]:
    out_dir = Path(out_dir)
    issues: list[str] = []
    warnings: list[str] = []
    required_files = [
        "workflow_snapshot.py",
        "prompt_snapshot.jsonl",
        "records.jsonl",
        "judge_results.json",
        "llm_checkpoint.jsonl",
        "stage_events.jsonl",
        "live.html",
        "review_index.md",
        "review_index.html",
        "diagnostics.md",
        "diagnostics.html",
        "diagnostics.json",
        "summary.json",
    ]
    checked: dict[str, bool] = {}
    for relative in required_files:
        exists = (out_dir / relative).is_file()
        checked[relative] = exists
        if not exists:
            issues.append(f"missing_file:{relative}")

    scripts_dir = out_dir / "scripts"
    artifacts_dir = out_dir / "artifacts"
    has_readable_export = (
        scripts_dir.is_dir()
        and any(path.suffix == ".md" for path in scripts_dir.iterdir())
    ) or (
        artifacts_dir.is_dir()
        and any(path.suffix == ".md" for path in artifacts_dir.iterdir())
    )
    checked["scripts_or_artifacts"] = has_readable_export
    if not has_readable_export:
        issues.append("missing_readable_scripts_or_artifacts")

    records = _load_records_jsonl(out_dir / "records.jsonl")
    if not records:
        issues.append("records_empty")
    for idx, record in enumerate(records, start=1):
        for key in ["script", "trace", "production_usage", "judge", "judge_usage", "judge_valid_json"]:
            if key not in record:
                issues.append(f"record_{idx}_missing:{key}")
        if not str(record.get("script") or "").strip():
            issues.append(f"record_{idx}_empty_script")
        if not isinstance(record.get("judge"), dict):
            issues.append(f"record_{idx}_missing_judge_payload")

    summary_path = out_dir / "summary.json"
    if summary_path.exists():
        try:
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            issues.append(f"summary_invalid_json:{exc}")
            summary = {}
        if int(summary.get("record_count") or -1) != len(records):
            issues.append("summary_record_count_mismatch")
        if not summary.get("workflow_snapshot"):
            issues.append("summary_missing_workflow_snapshot")
        if not summary.get("prompt_snapshot"):
            issues.append("summary_missing_prompt_snapshot")
        if summary.get("stage_events_path"):
            stage_events_path = Path(str(summary.get("stage_events_path")))
            exists = stage_events_path.is_file()
            checked["stage_events.jsonl"] = exists
            if not exists:
                issues.append("summary_stage_events_missing")
        if summary.get("stage_outputs_path"):
            stage_outputs_path = Path(str(summary.get("stage_outputs_path")))
            exists = stage_outputs_path.is_dir()
            checked["stage_outputs"] = exists
            if not exists:
                issues.append("summary_stage_outputs_missing")

    diagnostics_path = out_dir / "diagnostics.json"
    checked["mechanism_audit"] = False
    if diagnostics_path.exists():
        try:
            diagnostics = json.loads(diagnostics_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            issues.append(f"diagnostics_invalid_json:{exc}")
        else:
            audit = diagnostics.get("mechanism_audit")
            if not isinstance(audit, list) or not audit:
                issues.append("mechanism_audit_missing")
            else:
                checked["mechanism_audit"] = True
                for item in audit:
                    if not isinstance(item, dict):
                        issues.append("mechanism_audit_invalid_item")
                        continue
                    mechanism = str(item.get("mechanism") or item.get("title") or "unknown")
                    status = str(item.get("status") or "").strip().lower()
                    if status == "fail":
                        issues.append(f"mechanism_audit_failed:{mechanism}")
                    elif status == "warn":
                        warnings.append(f"mechanism_audit_warn:{mechanism}")

    reflection_md = out_dir / "reflection.md"
    reflection_json = out_dir / "reflection.json"
    reflection_exists = reflection_md.exists() or reflection_json.exists()
    checked["reflection.md_or_json"] = reflection_exists
    if not reflection_exists:
        issues.append("missing_reflection")
    else:
        reflection_text = ""
        if reflection_md.exists():
            reflection_text = reflection_md.read_text(encoding="utf-8")
        else:
            reflection_text = reflection_json.read_text(encoding="utf-8")
        if _reflection_is_incomplete(reflection_text):
            issues.append("reflection_incomplete")

    return {
        "passed": not issues,
        "architecture_evidence_passed": not any(
            issue.startswith("mechanism_audit_failed:")
            or issue in {"mechanism_audit_missing", "mechanism_audit_invalid_item"}
            or issue.startswith("diagnostics_invalid_json:")
            for issue in issues
        ),
        "out_dir": str(out_dir),
        "issues": issues,
        "warnings": warnings,
        "checked": checked,
        "record_count": len(records),
    }


def _run_one_workflow(
    *,
    run_fn: Any,
    case: ScriptCase,
    generator_client: BaseLLMClient,
    beta: float,
    ctx: RunContext,
) -> WorkflowResult:
    llm = WorkflowLLM(generator_client, ctx)
    ctx.record("start", case_id=case.id, beta=beta)
    try:
        value = run_fn(case, llm, beta, ctx)
        result = normalize_workflow_result(value, ctx=ctx)
        ctx.record("finish", success=bool(result.success), error=result.error)
        return result
    except BudgetExceeded as exc:
        ctx.record("finish", success=False, error=str(exc))
        return WorkflowResult(
            script="",
            trace=list(ctx.trace),
            metadata={"production_usage": ctx.production_usage.as_dict(), "llm_calls": ctx.calls},
            success=False,
            error=str(exc),
        )
    except Exception as exc:
        ctx.record("finish", success=False, error=str(exc))
        return WorkflowResult(
            script="",
            trace=list(ctx.trace),
            metadata={
                "production_usage": ctx.production_usage.as_dict(),
                "llm_calls": ctx.calls,
                "traceback": traceback.format_exc(limit=8),
            },
            success=False,
            error=str(exc),
        )


def _run_one_workflow_checkpointed(
    *,
    run_fn: Any,
    case: ScriptCase,
    generator_client: BaseLLMClient,
    beta: float,
    ctx: RunContext,
    checkpoint_path: Path,
    record_key: str,
) -> WorkflowResult:
    llm = CheckpointWorkflowLLM(
        generator_client,
        ctx,
        checkpoint_path=checkpoint_path,
        record_key=record_key,
    )
    ctx.record("start", case_id=case.id, beta=beta, record_key=record_key)
    try:
        value = run_fn(case, llm, beta, ctx)
        result = normalize_workflow_result(value, ctx=ctx)
        ctx.record("finish", success=bool(result.success), error=result.error, record_key=record_key)
        return result
    except BudgetExceeded as exc:
        ctx.record("finish", success=False, error=str(exc), record_key=record_key)
        return WorkflowResult(
            script="",
            trace=list(ctx.trace),
            metadata={"production_usage": ctx.production_usage.as_dict(), "llm_calls": ctx.calls},
            success=False,
            error=str(exc),
        )
    except Exception as exc:
        ctx.record("finish", success=False, error=str(exc), record_key=record_key)
        return WorkflowResult(
            script="",
            trace=list(ctx.trace),
            metadata={
                "production_usage": ctx.production_usage.as_dict(),
                "llm_calls": ctx.calls,
                "traceback": traceback.format_exc(limit=8),
            },
            success=False,
            error=str(exc),
        )


def _run_one_diagnostic(
    *,
    diagnostic_fn: Any,
    case: ScriptCase,
    generator_client: BaseLLMClient,
    beta: float,
    ctx: RunContext,
    stage: str,
) -> WorkflowResult:
    llm = WorkflowLLM(generator_client, ctx)
    ctx.record("start", case_id=case.id, beta=beta, diagnostic_stage=stage)
    try:
        value = diagnostic_fn(case, llm, beta, ctx, stage=stage)
        result = normalize_workflow_result(value, ctx=ctx)
        ctx.record("finish", success=bool(result.success), error=result.error, diagnostic_stage=stage)
        return result
    except BudgetExceeded as exc:
        ctx.record("finish", success=False, error=str(exc), diagnostic_stage=stage)
        return WorkflowResult(
            script="",
            trace=list(ctx.trace),
            metadata={"production_usage": ctx.production_usage.as_dict(), "llm_calls": ctx.calls},
            success=False,
            error=str(exc),
        )
    except Exception as exc:
        ctx.record("finish", success=False, error=str(exc), diagnostic_stage=stage)
        return WorkflowResult(
            script="",
            trace=list(ctx.trace),
            metadata={
                "production_usage": ctx.production_usage.as_dict(),
                "llm_calls": ctx.calls,
                "traceback": traceback.format_exc(limit=8),
            },
            success=False,
            error=str(exc),
        )


def _build_record(
    *,
    case: ScriptCase,
    beta: float,
    workflow_name: str,
    workflow_result: WorkflowResult,
    judge_result: JudgeResult,
    ctx: RunContext,
    rubric_hash_value: str,
    started_at: str,
    sample_index: int | None = None,
    repeats: int = 1,
) -> dict[str, Any]:
    return {
        "started_at": started_at,
        "case_id": case.id,
        "genre": case.genre,
        "theme": case.theme,
        "workflow_name": workflow_name,
        "beta": beta,
        "sample_index": sample_index,
        "repeats": repeats,
        "rubric_hash": rubric_hash_value,
        "generator_model": ctx.generator_model,
        "judge_model": judge_result.model,
        "success": workflow_result.success,
        "error": workflow_result.error,
        "script": workflow_result.script,
        "workflow_metadata": workflow_result.metadata,
        "trace": workflow_result.trace,
        "production_usage": ctx.production_usage.as_dict(),
        "judge_usage": judge_result.usage.as_dict(),
        "judge": judge_result.payload,
        "judge_valid_json": judge_result.valid_json,
        "judge_raw_text": judge_result.raw_text,
    }


def _build_unjudged_record(
    *,
    case: ScriptCase,
    beta: float,
    workflow_name: str,
    workflow_result: WorkflowResult,
    ctx: RunContext,
    rubric_hash_value: str,
    started_at: str,
    sample_index: int | None = None,
    repeats: int = 1,
    judge_skip_reason: str,
) -> dict[str, Any]:
    return {
        "started_at": started_at,
        "case_id": case.id,
        "genre": case.genre,
        "theme": case.theme,
        "workflow_name": workflow_name,
        "beta": beta,
        "sample_index": sample_index,
        "repeats": repeats,
        "rubric_hash": rubric_hash_value,
        "generator_model": ctx.generator_model,
        "judge_model": None,
        "success": workflow_result.success,
        "error": workflow_result.error,
        "script": workflow_result.script,
        "workflow_metadata": workflow_result.metadata,
        "trace": workflow_result.trace,
        "production_usage": ctx.production_usage.as_dict(),
        "judge_skipped": True,
        "judge_skip_reason": judge_skip_reason,
        "judge_usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        "judge_valid_json": False,
        "judge_raw_text": "",
    }


def _build_sample_record(
    *,
    case: ScriptCase,
    beta: float,
    workflow_name: str,
    workflow_result: WorkflowResult,
    ctx: RunContext,
    started_at: str,
    stage: str,
    sample_index: int,
    repeats: int,
) -> dict[str, Any]:
    return {
        "started_at": started_at,
        "case_id": case.id,
        "genre": case.genre,
        "theme": case.theme,
        "workflow_name": workflow_name,
        "beta": beta,
        "stage": stage,
        "sample_index": sample_index,
        "repeats": repeats,
        "generator_model": ctx.generator_model,
        "success": workflow_result.success,
        "error": workflow_result.error,
        "artifact": workflow_result.script,
        "workflow_metadata": workflow_result.metadata,
        "trace": workflow_result.trace,
        "production_usage": ctx.production_usage.as_dict(),
    }


def _write_prompt_snapshot(path: Path, cases: list[ScriptCase]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for case in cases:
            payload = {
                "id": case.id,
                "genre": case.genre,
                "theme": case.theme,
                "user_prompt": case.user_prompt,
                "constraints": case.constraints,
            }
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


def _snapshot_workflow_dependencies(
    *,
    module: Any,
    out_dir: Path,
    root_workflow_path: Path,
) -> list[dict[str, Any]]:
    dependencies: list[dict[str, Any]] = []
    try:
        root_resolved = root_workflow_path.resolve()
    except OSError:
        root_resolved = root_workflow_path
    dependency_dir = out_dir / "workflow_dependencies"
    seen: set[Path] = set()
    for attr_name, value in vars(module).items():
        if not (
            attr_name in {"contract_engine", "_contract_engine"}
            or attr_name.endswith("_engine")
            or attr_name.endswith("_workflow")
        ):
            continue
        dep_file = getattr(value, "__file__", None)
        if not dep_file:
            continue
        dep_path = Path(dep_file)
        if not dep_path.exists() or dep_path.suffix != ".py":
            continue
        try:
            dep_resolved = dep_path.resolve()
        except OSError:
            dep_resolved = dep_path
        if dep_resolved == root_resolved or dep_resolved in seen:
            continue
        seen.add(dep_resolved)
        dependency_dir.mkdir(exist_ok=True)
        snapshot_path = dependency_dir / f"{attr_name.lstrip('_')}__{dep_path.name}"
        shutil.copyfile(dep_path, snapshot_path)
        dependencies.append(
            {
                "attribute": attr_name,
                "workflow_name": getattr(value, "NAME", ""),
                "source_path": str(dep_path),
                "snapshot_path": str(snapshot_path),
            }
        )
    return dependencies


def _load_records_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Invalid records JSON at line {line_no}: {exc}") from exc
        if isinstance(payload, dict):
            records.append(payload)
    return records


def _append_stage_event(path: Path, event: str, **payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    item = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "event": event,
        **_json_safe(payload),
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(item, ensure_ascii=False) + "\n")


def _json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _write_long30_outputs(
    *,
    out_dir: Path,
    records_path: Path,
    records: list[dict[str, Any]],
    workflow_name: str,
    workflow_path: Path,
    workflow_snapshot: Path,
    prompts_path: Path,
    prompt_snapshot: Path,
    checkpoint_path: Path,
    workflow_dependencies: list[dict[str, Any]],
    rubric_hash_value: str,
    betas: list[float],
    cases: list[ScriptCase],
    repeats: int,
) -> dict[str, Any]:
    with records_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    _write_readable_exports(out_dir=out_dir, records=records)
    _write_reflection_files(out_dir=out_dir, records=records, overwrite_template=True)
    judged_records = [record for record in records if isinstance(record.get("judge"), dict)]
    scores = [
        float(record.get("judge", {}).get("overall_score", 0.0))
        for record in judged_records
    ]
    valid_scores = [
        float(record.get("judge", {}).get("overall_score", 0.0))
        for record in judged_records
        if record.get("judge_valid_json")
    ]
    summary = {
        "workflow_name": workflow_name,
        "workflow_path": str(workflow_path),
        "workflow_snapshot": str(workflow_snapshot),
        "workflow_dependencies": workflow_dependencies,
        "prompts_path": str(prompts_path),
        "prompt_snapshot": str(prompt_snapshot),
        "rubric_hash": rubric_hash_value,
        "betas": betas,
        "case_ids": [case.id for case in cases],
        "case_count": len(cases),
        "repeats": repeats,
        "record_count": len(records),
        "mean_quality": sum(scores) / len(scores) if scores else 0.0,
        "mean_quality_valid_judges": (
            sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
        ),
        "valid_judge_count": len(valid_scores),
        "invalid_judge_count": len(scores) - len(valid_scores),
        "production_tokens": sum(
            int(record.get("production_usage", {}).get("total_tokens", 0))
            for record in records
        ),
        "judge_tokens": sum(
            int(record.get("judge_usage", {}).get("total_tokens", 0))
            for record in records
        ),
        "records_path": str(records_path),
        "judge_results_path": str(out_dir / "judge_results.json"),
        "scripts_path": str(out_dir / "scripts"),
        "llm_checkpoint_path": str(checkpoint_path),
        "stage_events_path": str(out_dir / "stage_events.jsonl"),
        "stage_outputs_path": str(out_dir / "stage_outputs"),
        "live_monitor_path": str(out_dir / "live.html"),
        "review_index_path": str(out_dir / "review_index.html"),
        "review_index_markdown_path": str(out_dir / "review_index.md"),
        "diagnostics_path": str(out_dir / "diagnostics.html"),
        "diagnostics_markdown_path": str(out_dir / "diagnostics.md"),
        "diagnostics_json_path": str(out_dir / "diagnostics.json"),
        "batch_reviews_path": str(out_dir / "batch_reviews"),
        "reflection_path": str(out_dir / "reflection.md"),
        "reflection_template_path": str(out_dir / "reflection_template.md"),
        "long30_protocol_version": "long30_v1_same_dir_checkpoint_judge_reflection",
        "judge_protocol_version": JUDGE_PROTOCOL_VERSION,
        "by_beta": _by_beta(judged_records, direct_baseline_tokens=None) if judged_records else {},
        "best_record": _best_record_digest(judged_records) if judged_records else None,
        "issue_histogram": _issue_histogram(judged_records),
        "note": (
            "30集候选闭环目录；reflection.md 必须由 Codex 阅读脚本、trace、"
            "token 和 judge 反馈后完成，完成前不得设计下一版 workflow。"
        ),
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    _write_long30_visibility_artifacts(out_dir)
    return summary


def _seed_long30_checkpoint(
    *,
    checkpoint_path: Path,
    seed_path: Path | None,
    workflow_name: str,
    cases: list[ScriptCase],
    betas: list[float],
    repeats: int,
) -> dict[str, Any] | None:
    """Copy only matching, contiguous record-key calls into a fresh run."""

    if seed_path is None:
        return None
    source = seed_path.resolve()
    destination = checkpoint_path.resolve()
    if source == destination:
        raise RuntimeError("seed checkpoint must differ from the destination checkpoint")
    if not source.exists() or not source.is_file():
        raise RuntimeError(f"seed checkpoint not found: {source}")
    if checkpoint_path.exists() and checkpoint_path.read_text(encoding="utf-8").strip():
        raise RuntimeError("cannot seed a non-empty destination checkpoint")

    allowed_keys = {
        _long30_record_key(
            workflow_name=workflow_name,
            case_id=case.id,
            beta=beta,
            sample_index=sample_index,
        )
        for beta in betas
        for case in cases
        for sample_index in range(1, max(1, int(repeats)) + 1)
    }
    selected: list[dict[str, Any]] = []
    by_key: dict[str, list[dict[str, Any]]] = {}
    for line_no, line in enumerate(source.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"invalid seed checkpoint JSON at line {line_no}: {exc}") from exc
        record_key = str(item.get("record_key") or "")
        if record_key not in allowed_keys:
            continue
        if not isinstance(item.get("usage"), dict) or not str(item.get("purpose") or ""):
            raise RuntimeError(f"invalid seed checkpoint call at line {line_no}")
        by_key.setdefault(record_key, []).append(item)

    for record_key, calls in sorted(by_key.items()):
        calls.sort(key=lambda item: int(item.get("call_index") or 0))
        indices = [int(item.get("call_index") or 0) for item in calls]
        if indices != list(range(len(calls))):
            raise RuntimeError(f"seed checkpoint calls are not contiguous for {record_key}: {indices}")
        selected.extend(calls)
    if not selected:
        raise RuntimeError("seed checkpoint contains no calls matching this workflow/case/beta/sample selection")

    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    checkpoint_path.write_text(
        "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in selected),
        encoding="utf-8",
    )
    return {
        "source_path": str(source),
        "imported_call_count": len(selected),
        "record_keys": sorted(by_key),
    }


def _write_long30_visibility_artifacts(out_dir: Path) -> None:
    try:
        from .long30_diagnostics import write_long30_inspection

        write_long30_inspection(out_dir)
    except Exception as exc:  # pragma: no cover - diagnostics must not hide run output
        (out_dir / "diagnostics_error.txt").write_text(
            f"Failed to write long30 diagnostics: {exc}\n",
            encoding="utf-8",
        )


def _write_reflection_files(
    *,
    out_dir: Path,
    records: list[dict[str, Any]],
    overwrite_template: bool,
) -> None:
    template = _reflection_template_text(records)
    template_path = out_dir / "reflection_template.md"
    if overwrite_template or not template_path.exists():
        template_path.write_text(template, encoding="utf-8")
    reflection_path = out_dir / "reflection.md"
    if not reflection_path.exists():
        reflection_path.write_text(template, encoding="utf-8")


def _reflection_template_text(records: list[dict[str, Any]]) -> str:
    scores = [
        str(record.get("judge", {}).get("overall_score"))
        for record in records
        if isinstance(record.get("judge"), dict)
    ]
    score_line = "、".join(scores) if scores else "TODO: run has no judged records yet"
    return (
        "# Long30 Reflection\n\n"
        "## Required Evidence To Read First\n"
        "- TODO: open `review_index.html` first and summarize the highest-priority route it gives.\n"
        "- TODO: read `diagnostics.json` / `diagnostics.md`, especially `mechanism_audit`.\n"
        "- TODO: inspect relevant `stage_outputs/` for planning, rollout, verifier, and repair prompts/outputs.\n"
        "- TODO: inspect relevant `batch_reviews/` for skipped verifier, repair, or repeated-action chains.\n"
        "- TODO: use `stage_events.jsonl` and `llm_checkpoint.jsonl` to confirm what actually ran and what prompts were preserved.\n\n"
        "## Mechanism Audit\n"
        "TODO: list each `mechanism_audit` fail/warn/pass that matters. For every failed or warned mechanism, say whether it was missing, not passed forward, not verified, or only decorative. Do not claim the workflow has a ledger, plan, verifier, or repair loop unless this audit proves it.\n\n"
        "## Workflow Mechanism\n"
        "TODO: describe the workflow mechanism, not just prompt wording.\n\n"
        "## Judge Results\n"
        f"TODO: summarize scores, dimension scores, strengths, and issues. Current scores: {score_line}.\n\n"
        "## Workflow Vs Judge/Rubric\n"
        "TODO: separate workflow failures, one-off script accidents, judge protocol issues, and rubric gaps.\n\n"
        "## Stage Visibility And Repair Closure\n"
        "TODO: summarize the visible planning/rollout/verifier/repair sequence. If an LLM checker found a problem and a retry happened, state whether the retry was verified, accepted_unverified with a reason, or rejected.\n\n"
        "## Old Problems Solved / New Problems Introduced\n"
        "TODO: identify which old failure family moved and what new failure appeared.\n\n"
        "## Next Mechanism Layer\n"
        "TODO: choose one layer: state representation, batch scheduling, continuity ledger, verifier, repair, storage, judge protocol, or rubric.\n\n"
        "## Generality Check\n"
        "TODO: explain why the proposed change is general and not topic/character/plot hardcoding.\n\n"
        "## Evidence Boundary\n"
        "TODO: say whether more cases are needed; do not promote from a single case.\n"
    )


def _reflection_is_incomplete(text: str) -> bool:
    stripped = text.strip()
    if len(stripped) < 400:
        return True
    markers = ["TODO", "TBD", "待填写", "待补充", "[ ]"]
    return any(marker in stripped for marker in markers)


def _long30_record_key(
    *,
    workflow_name: str,
    case_id: str,
    beta: float,
    sample_index: int,
) -> str:
    return "|".join(
        [
            workflow_name,
            case_id,
            f"beta={beta}",
            f"sample={sample_index}",
            "stage=full",
        ]
    )


def _long30_record_key_from_record(record: dict[str, Any]) -> str:
    if record.get("record_key"):
        return str(record["record_key"])
    return _long30_record_key(
        workflow_name=str(record.get("workflow_name", "")),
        case_id=str(record.get("case_id", "")),
        beta=float(record.get("beta") or 0.0),
        sample_index=int(record.get("sample_index") or 1),
    )


def _best_record_digest(records: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not records:
        return None
    best = max(records, key=lambda item: float(item["judge"]["overall_score"]))
    script = str(best.get("script", ""))
    return {
        "case_id": best["case_id"],
        "beta": best["beta"],
        "overall_score": best["judge"]["overall_score"],
        "production_tokens": best["production_usage"]["total_tokens"],
        "script_preview": script[:500],
    }


def _by_beta(
    records: list[dict[str, Any]],
    *,
    direct_baseline_tokens: int | None,
) -> dict[str, dict[str, float | int]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        grouped.setdefault(str(record["beta"]), []).append(record)
    output: dict[str, dict[str, float | int]] = {}
    for beta, items in grouped.items():
        scores = [float(item["judge"]["overall_score"]) for item in items]
        valid_scores = [
            float(item["judge"]["overall_score"])
            for item in items
            if item.get("judge_valid_json")
        ]
        prod = sum(int(item["production_usage"]["total_tokens"]) for item in items)
        judge = sum(int(item["judge_usage"]["total_tokens"]) for item in items)
        baseline = direct_baseline_tokens or prod
        output[beta] = {
            "case_count": len(items),
            "mean_quality": sum(scores) / len(scores) if scores else 0.0,
            "mean_quality_valid_judges": (
                sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
            ),
            "valid_judge_count": len(valid_scores),
            "invalid_judge_count": len(items) - len(valid_scores),
            "production_tokens": prod,
            "judge_tokens": judge,
            "utility": quality_cost_utility(
                mean_quality=sum(scores) / len(scores) if scores else 0.0,
                production_tokens=prod,
                direct_baseline_tokens=baseline,
            ),
        }
    return output


def _issue_histogram(records: list[dict[str, Any]]) -> dict[str, int]:
    hist: dict[str, int] = {}
    for record in records:
        for issue in record.get("judge", {}).get("issues", []):
            severity = str(issue.get("severity", "unknown"))
            hist[severity] = hist.get(severity, 0) + 1
    return hist


def _sample_by_case_beta(records: list[dict[str, Any]]) -> dict[str, dict[str, int | float]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        key = f"{record['case_id']}|beta={record['beta']}"
        grouped.setdefault(key, []).append(record)
    output: dict[str, dict[str, int | float]] = {}
    for key, items in grouped.items():
        tokens = [int(item.get("production_usage", {}).get("total_tokens", 0)) for item in items]
        output[key] = {
            "record_count": len(items),
            "success_count": sum(1 for item in items if item.get("success")),
            "production_tokens": sum(tokens),
            "mean_production_tokens": sum(tokens) / len(tokens) if tokens else 0.0,
            "min_production_tokens": min(tokens) if tokens else 0,
            "max_production_tokens": max(tokens) if tokens else 0,
        }
    return output


def _sample_suffix(record: dict[str, Any]) -> str:
    sample_index = record.get("sample_index")
    repeats = int(record.get("repeats") or 1)
    if sample_index is None and repeats <= 1:
        return ""
    return f"_sample_{int(sample_index or 1):02d}"


def _write_readable_exports(*, out_dir: Path, records: list[dict[str, Any]]) -> None:
    judge_results = []
    scripts_dir = out_dir / "scripts"
    scripts_dir.mkdir(exist_ok=True)
    artifacts_dir = out_dir / "artifacts"
    artifacts_dir.mkdir(exist_ok=True)
    generation_failures = []
    for record in records:
        canon_artifacts = _write_canon_artifacts(out_dir=out_dir, record=record)
        if "judge" not in record:
            beta_label = str(record["beta"]).replace(".", "p")
            artifact_name = f"{record['case_id']}_beta_{beta_label}{_sample_suffix(record)}_unjudged.md"
            artifact_path = artifacts_dir / artifact_name
            artifact_text = str(record.get("script", ""))
            if not artifact_text.strip():
                artifact_text = (
                    "# Unjudged Long30 Generation\n\n"
                    f"case_id: {record.get('case_id')}\n\n"
                    f"judge_skip_reason: {record.get('judge_skip_reason')}\n\n"
                    f"error: {record.get('error') or ''}\n"
                )
            artifact_path.write_text(artifact_text, encoding="utf-8")
            generation_failures.append(
                {
                    "case_id": record.get("case_id"),
                    "beta": record.get("beta"),
                    "sample_index": record.get("sample_index"),
                    "workflow_name": record.get("workflow_name"),
                    "artifact_path": str(artifact_path),
                    "judge_skipped": True,
                    "judge_skip_reason": record.get("judge_skip_reason"),
                    "success": record.get("success"),
                    "error": record.get("error"),
                    "production_usage": record.get("production_usage", {}),
                    "canon_artifacts": canon_artifacts,
                }
            )
            continue
        beta_label = str(record["beta"]).replace(".", "p")
        script_name = f"{record['case_id']}_beta_{beta_label}{_sample_suffix(record)}.md"
        script_path = scripts_dir / script_name
        canonical_script = str(record.get("script", ""))
        script_path.write_text(canonical_script, encoding="utf-8")
        scene_only_path = None
        scene_only = _scene_only_script(canonical_script)
        if scene_only and scene_only != canonical_script.strip():
            scene_only_path = scripts_dir / script_name.replace(".md", "_scene_only.md")
            scene_only_path.write_text(scene_only + "\n", encoding="utf-8")
        judge_results.append(
            {
                "case_id": record["case_id"],
                "beta": record["beta"],
                "sample_index": record.get("sample_index"),
                "workflow_name": record["workflow_name"],
                "script_path": str(script_path),
                "scene_only_script_path": str(scene_only_path) if scene_only_path else None,
                "overall_score": record["judge"].get("overall_score"),
                "judge_valid_json": record["judge_valid_json"],
                "judge_usage": record["judge_usage"],
                "judge": record["judge"],
                "judge_raw_text": record.get("judge_raw_text", ""),
                "canon_artifacts": canon_artifacts,
            }
        )
    with (out_dir / "judge_results.json").open("w", encoding="utf-8") as handle:
        json.dump(judge_results, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    if generation_failures:
        with (artifacts_dir / "generation_failures.json").open("w", encoding="utf-8") as handle:
            json.dump(generation_failures, handle, ensure_ascii=False, indent=2)
            handle.write("\n")


def _scene_only_script(script: str) -> str:
    match = re.search(r"(?m)^第\s*1\s*集\s*[:：]", str(script or ""))
    if not match:
        return str(script or "").strip()
    return str(script or "")[match.start():].strip()


def _write_canon_artifacts(*, out_dir: Path, record: dict[str, Any]) -> dict[str, str]:
    metadata = record.get("workflow_metadata") if isinstance(record.get("workflow_metadata"), dict) else {}
    keys = [
        "global_invariants",
        "canon_bible_initial",
        "canon_delta_log",
        "canon_bible_final",
        "fact_assertion_index",
        "immutable_fact_register",
    ]
    if not any(key in metadata for key in keys):
        return {}
    canon_dir = out_dir / "artifacts" / "canon"
    canon_dir.mkdir(parents=True, exist_ok=True)
    beta_label = str(record.get("beta")).replace(".", "p")
    stem = f"{record.get('case_id')}_beta_{beta_label}{_sample_suffix(record)}"
    paths: dict[str, str] = {}
    for key in keys:
        if key not in metadata:
            continue
        path = canon_dir / f"{stem}_{key}.json"
        path.write_text(json.dumps(metadata.get(key), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        paths[key] = str(path)
    return paths


def _write_sample_exports(*, out_dir: Path, records: list[dict[str, Any]]) -> None:
    artifacts_dir = out_dir / "artifacts"
    artifacts_dir.mkdir(exist_ok=True)
    sample_results = []
    for record in records:
        beta_label = str(record["beta"]).replace(".", "p")
        stage = str(record["stage"])
        artifact_name = f"{record['case_id']}_{stage}_beta_{beta_label}{_sample_suffix(record)}.md"
        artifact_path = artifacts_dir / artifact_name
        artifact_path.write_text(str(record.get("artifact", "")), encoding="utf-8")
        sample_results.append(
            {
                "case_id": record["case_id"],
                "stage": stage,
                "beta": record["beta"],
                "sample_index": record.get("sample_index"),
                "repeats": record.get("repeats"),
                "success": record["success"],
                "error": record["error"],
                "production_usage": record["production_usage"],
                "artifact_path": str(artifact_path),
                "artifact_preview": str(record.get("artifact", ""))[:500],
            }
        )
    with (out_dir / "sample_results.json").open("w", encoding="utf-8") as handle:
        json.dump(sample_results, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
