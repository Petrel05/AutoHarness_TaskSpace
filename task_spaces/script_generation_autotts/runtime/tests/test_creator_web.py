from __future__ import annotations

import http.client
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from autotts_script.creator_web import (
    CreatorJobManager,
    JobControl,
    JobInputError,
    build_stage_progress,
    human_gate_spec,
    make_creator_web_server,
    split_script_episodes,
    validate_job_input,
)
from autotts_script.clients import BaseLLMClient, LLMResponse
from autotts_script.evaluation import CheckpointWorkflowLLM
from autotts_script.usage import TokenUsage
from autotts_script.workflow import RunContext


def _valid_payload() -> dict:
    return {
        "provider": {
            "base_url": "https://example.com/v1",
            "model": "writer-model",
            "judge_model": "judge-model",
            "api_key": "secret-value-that-must-not-be-persisted",
        },
        "story": {
            "title": "长桌尽头",
            "genre": "家庭心理剧",
            "theme": "沉默的代价",
            "prompt": "写一个三十集家庭心理短剧，让同一张餐桌见证三代人的秘密、选择、离散与重新理解。",
            "characters": "4-7",
            "required_elements": "餐桌，三十年，代际误解",
        },
        "settings": {"token_cap": 700000, "timeout_seconds": 180, "max_retries": 1, "manual_control": True},
    }


class _NeverCalledClient(BaseLLMClient):
    model = "unused-model"

    def complete(self, messages, *, temperature=0.7, max_tokens=1600, response_format=None):
        raise AssertionError("client should not be called")


class _SequenceClient(BaseLLMClient):
    model = "writer-model"

    def __init__(self, outputs: list[str]) -> None:
        self.outputs = list(outputs)
        self.last_messages = []

    def complete(self, messages, *, temperature=0.7, max_tokens=1600, response_format=None):
        del temperature, max_tokens, response_format
        self.last_messages = [dict(message) for message in messages]
        text = self.outputs.pop(0)
        return LLMResponse(text=text, usage=TokenUsage.from_text("prompt", text), model=self.model)


def _make_waiting_control(tmp: str) -> tuple[CreatorJobManager, JobControl, str, Path]:
    manager = CreatorJobManager(runs_root=tmp)
    job_id = "job_human_gate"
    job_dir = Path(tmp) / job_id
    job_dir.mkdir()
    manager._write_metadata(
        job_dir,
        {
            "id": job_id,
            "status": "running",
            "story": {},
            "provider": {},
            "settings": {"manual_control": True},
            "control": {"manual": True, "state": "running", "gate": None, "feedback_history": []},
        },
    )
    cancel_event = threading.Event()
    control = JobControl(manager=manager, job_id=job_id, cancel_event=cancel_event, manual=True)
    manager._controls[job_id] = control
    manager._cancel_events[job_id] = cancel_event
    return manager, control, job_id, job_dir


def _wait_for_gate(
    manager: CreatorJobManager,
    job_dir: Path,
    *,
    previous_id: str | None = None,
) -> dict:
    deadline = time.time() + 2
    while time.time() < deadline:
        metadata = manager._read_metadata(job_dir) or {}
        gate = (metadata.get("control") or {}).get("gate")
        if gate and gate.get("id") != previous_id:
            return gate
        time.sleep(0.01)
    raise AssertionError("human gate did not open")


class CreatorWebTests(unittest.TestCase):
    def test_validated_safe_payload_excludes_api_key(self) -> None:
        validated = validate_job_input(_valid_payload())
        self.assertEqual(validated.api_key, "secret-value-that-must-not-be-persisted")
        serialized = json.dumps(validated.safe, ensure_ascii=False)
        self.assertNotIn("secret-value", serialized)
        self.assertTrue(validated.safe["provider"]["api_key_present"])
        self.assertEqual(validated.safe["provider"]["judge_model"], "judge-model")
        self.assertTrue(validated.safe["settings"]["manual_control"])
        self.assertEqual(validated.case.constraints["episode_count"], "30")

    def test_manual_control_defaults_on(self) -> None:
        payload = _valid_payload()
        payload["settings"].pop("manual_control")
        validated = validate_job_input(payload)
        self.assertTrue(validated.safe["settings"]["manual_control"])

    def test_gate_policy_exposes_ai_and_human_review_boundaries(self) -> None:
        plan = human_gate_spec("long30_v17_episode_plan_6_10")
        verifier = human_gate_spec("long30_v17_batch_verifier_3_4_initial")
        repair = human_gate_spec("long30_v17_episode_batch_3_4_repair_1")
        internal_json_repair = human_gate_spec("long30_v17_batch_verifier_3_4_initial_json_repair")
        self.assertTrue(plan.allow_feedback)
        self.assertIn("第6–10集规划已生成", plan.title)
        self.assertEqual(plan.mode, "review_current")
        self.assertTrue(verifier.allow_feedback)
        self.assertIn("AI Review", verifier.title)
        self.assertEqual(verifier.mode, "route_next")
        self.assertTrue(repair.allow_feedback)
        self.assertEqual(repair.mode, "review_current")
        self.assertIsNone(internal_json_repair)

    def test_ai_review_feedback_routes_to_next_story_call_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manager = CreatorJobManager(runs_root=tmp)
            job_id = "job_human_gate"
            job_dir = Path(tmp) / job_id
            job_dir.mkdir()
            manager._write_metadata(
                job_dir,
                {
                    "id": job_id,
                    "status": "running",
                    "story": {},
                    "provider": {},
                    "settings": {"manual_control": True},
                    "control": {"manual": True, "state": "running", "gate": None, "feedback_history": []},
                },
            )
            cancel_event = threading.Event()
            control = JobControl(
                manager=manager,
                job_id=job_id,
                cancel_event=cancel_event,
                manual=True,
            )
            manager._controls[job_id] = control
            manager._cancel_events[job_id] = cancel_event
            captured = {}

            def wait_for_feedback() -> None:
                captured["response"] = control.review_completion(
                    purpose="long30_v17_batch_verifier_1_2_initial",
                    messages=[
                        {"role": "system", "content": "review"},
                        {"role": "user", "content": "检查第1-2集"},
                    ],
                    response=LLMResponse(
                        text='{"status":"accepted"}',
                        usage=TokenUsage.from_text("review", "accepted"),
                        model="review-model",
                    ),
                    client=_NeverCalledClient(),
                    temperature=0.0,
                    max_tokens=800,
                )

            thread = threading.Thread(target=wait_for_feedback)
            thread.start()
            deadline = time.time() + 2
            gate = None
            while time.time() < deadline:
                metadata = manager._read_metadata(job_dir) or {}
                gate = (metadata.get("control") or {}).get("gate")
                if gate:
                    break
                time.sleep(0.01)
            self.assertIsNotNone(gate)
            manager.continue_job(
                job_id,
                {
                    "gate_id": gate["id"],
                    "action": "continue_with_feedback",
                    "feedback": "父亲先用行动补偿，但不要直接道歉。",
                },
            )
            thread.join(timeout=2)
            self.assertFalse(thread.is_alive())
            internal = control.prepare_call(
                purpose="long30_v17_batch_verifier_1_2_initial_json_repair",
                messages=[{"role": "user", "content": "repair json"}],
            )
            self.assertNotIn("人工 Review 意见", internal[-1]["content"])
            messages = control.prepare_call(
                purpose="long30_v17_episode_batch_3_4",
                messages=[{"role": "user", "content": "写第3-4集"}],
            )
            user_prompt = messages[-1]["content"]
            self.assertIn("人工 Review 意见", user_prompt)
            self.assertIn("不要直接道歉", user_prompt)
            self.assertEqual(user_prompt.count("人工 Review 意见"), 1)
            next_messages = control.prepare_call(
                purpose="long30_v17_episode_batch_5_6",
                messages=[{"role": "user", "content": "写第5-6集"}],
            )
            self.assertNotIn("人工 Review 意见", next_messages[-1]["content"])
            metadata = manager._read_metadata(job_dir)
            self.assertIsNone(metadata["control"]["gate"])
            self.assertEqual(metadata["control"]["feedback_history"][-1]["feedback"], "父亲先用行动补偿，但不要直接道歉。")

    def test_human_feedback_can_replace_current_stage_before_workflow_receives_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manager, control, job_id, job_dir = _make_waiting_control(tmp)
            revision_client = _SequenceClient(["修改后的第1–5集规划"])
            captured = {}

            def review_stage() -> None:
                captured["response"] = control.review_completion(
                    purpose="long30_v17_episode_plan_1_5",
                    messages=[
                        {"role": "system", "content": "输出规划 JSON"},
                        {"role": "user", "content": "规划第1-5集"},
                    ],
                    response=LLMResponse(
                        text="原始第1–5集规划",
                        usage=TokenUsage.from_text("prompt", "original"),
                        model="writer-model",
                    ),
                    client=revision_client,
                    temperature=0.4,
                    max_tokens=4200,
                )

            thread = threading.Thread(target=review_stage)
            thread.start()
            first_gate = _wait_for_gate(manager, job_dir)
            self.assertEqual(first_gate["mode"], "review_current")
            self.assertIn("原始第1–5集规划", first_gate["output_text"])
            manager.continue_job(
                job_id,
                {
                    "gate_id": first_gate["id"],
                    "action": "revise_current",
                    "feedback": "第3集不要揭晓真相，先让误解升级。",
                },
            )
            second_gate = _wait_for_gate(manager, job_dir, previous_id=first_gate["id"])
            self.assertIn("修改后的第1–5集规划", second_gate["output_text"])
            manager.continue_job(job_id, {"gate_id": second_gate["id"], "action": "continue"})
            thread.join(timeout=2)
            self.assertFalse(thread.is_alive())
            self.assertEqual(captured["response"].text, "修改后的第1–5集规划")
            self.assertIn("修改当前阶段", revision_client.last_messages[-1]["content"])
            self.assertIn("第3集不要揭晓真相", revision_client.last_messages[-1]["content"])

    def test_checkpoint_runner_applies_optional_product_hook(self) -> None:
        class HookClient(BaseLLMClient):
            model = "hook-model"

            def prepare_workflow_call(self, *, purpose, messages, context=None):
                del context
                prepared = [dict(message) for message in messages]
                prepared[-1]["content"] += f"\nHUMAN:{purpose}"
                return prepared

            def complete(self, messages, *, temperature=0.7, max_tokens=1600, response_format=None):
                del temperature, max_tokens, response_format
                self.last_messages = messages
                return LLMResponse(text="ok", usage=TokenUsage.from_text("prompt", "ok"), model=self.model)

        with tempfile.TemporaryDirectory() as tmp:
            checkpoint = Path(tmp) / "llm_checkpoint.jsonl"
            ctx = RunContext(
                case_id="case",
                workflow_name="workflow",
                beta=0.5,
                emergency_token_cap=10000,
            )
            client = HookClient()
            llm = CheckpointWorkflowLLM(client, ctx, checkpoint_path=checkpoint, record_key="record")
            self.assertEqual(llm.complete(system="s", user="u", purpose="stage_one"), "ok")
            item = json.loads(checkpoint.read_text(encoding="utf-8"))
            self.assertIn("HUMAN:stage_one", item["user"])
            self.assertIn("HUMAN:stage_one", client.last_messages[-1]["content"])

    def test_checkpoint_runner_commits_post_review_replacement(self) -> None:
        class ReviewHookClient(BaseLLMClient):
            model = "hook-model"

            def complete(self, messages, *, temperature=0.7, max_tokens=1600, response_format=None):
                del messages, temperature, max_tokens, response_format
                return LLMResponse(text="draft", usage=TokenUsage.from_text("p", "draft"), model=self.model)

            def review_workflow_completion(self, *, purpose, messages, response, **kwargs):
                del messages, kwargs
                self.reviewed_purpose = purpose
                return LLMResponse(
                    text=response.text + "-human-reviewed",
                    usage=response.usage,
                    model=response.model,
                )

        with tempfile.TemporaryDirectory() as tmp:
            checkpoint = Path(tmp) / "llm_checkpoint.jsonl"
            ctx = RunContext(case_id="case", workflow_name="workflow", beta=0.5, emergency_token_cap=10000)
            client = ReviewHookClient()
            llm = CheckpointWorkflowLLM(client, ctx, checkpoint_path=checkpoint, record_key="record")
            self.assertEqual(llm.complete(system="s", user="u", purpose="plan_stage"), "draft-human-reviewed")
            item = json.loads(checkpoint.read_text(encoding="utf-8"))
            self.assertEqual(item["text"], "draft-human-reviewed")
            self.assertEqual(client.reviewed_purpose, "plan_stage")

    def test_checkpoint_runner_can_review_and_replace_one_replayed_stage(self) -> None:
        class ReplayHookClient(BaseLLMClient):
            model = "hook-model"

            def complete(self, *args, **kwargs):
                raise AssertionError("checkpoint replay must not make the ordinary live call")

            def review_replayed_workflow_completion(self, *, purpose, response, **kwargs):
                del kwargs
                self.reviewed_purpose = purpose
                return LLMResponse(
                    text="revised cached plan",
                    usage=response.usage,
                    model=response.model,
                )

        with tempfile.TemporaryDirectory() as tmp:
            checkpoint = Path(tmp) / "llm_checkpoint.jsonl"
            checkpoint.write_text(
                json.dumps(
                    {
                        "record_key": "record",
                        "call_index": 0,
                        "purpose": "long30_v17_episode_plan_1_5",
                        "model": "hook-model",
                        "usage": {"prompt_tokens": 2, "completion_tokens": 3, "total_tokens": 5},
                        "prompt_chars": 2,
                        "completion_chars": 11,
                        "system": "s",
                        "user": "u",
                        "text": "cached plan",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            ctx = RunContext(case_id="case", workflow_name="workflow", beta=0.5, emergency_token_cap=10000)
            client = ReplayHookClient()
            llm = CheckpointWorkflowLLM(client, ctx, checkpoint_path=checkpoint, record_key="record")
            result = llm.complete(system="s", user="u", purpose="long30_v17_episode_plan_1_5")
            self.assertEqual(result, "revised cached plan")
            saved = json.loads(checkpoint.read_text(encoding="utf-8"))
            self.assertEqual(saved["text"], "revised cached plan")
            self.assertEqual(client.reviewed_purpose, "long30_v17_episode_plan_1_5")

    def test_judge_model_defaults_to_generator_model(self) -> None:
        payload = _valid_payload()
        payload["provider"].pop("judge_model")
        validated = validate_job_input(payload)
        self.assertEqual(validated.safe["provider"]["judge_model"], "writer-model")

    def test_worker_builds_independent_generator_and_judge_clients(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manager = CreatorJobManager(runs_root=tmp)
            validated = validate_job_input(_valid_payload())
            job_id = "job_independent_models"
            job_dir = Path(tmp) / job_id
            job_dir.mkdir()
            manager._write_metadata(
                job_dir,
                {
                    "id": job_id,
                    "status": "queued",
                    "provider": validated.safe["provider"],
                    "story": validated.safe["story"],
                    "settings": validated.safe["settings"],
                },
            )
            built_models = []

            class FakeClient:
                def __init__(self, **kwargs):
                    self.model = kwargs["model"]
                    built_models.append(self.model)

            with (
                patch("autotts_script.creator_web.OpenAICompatibleClient", FakeClient),
                patch("autotts_script.creator_web.ensure_rubric", return_value={}),
                patch(
                    "autotts_script.creator_web.long30_run_workflow_file",
                    return_value={"mean_quality": 80, "production_tokens": 10, "judge_tokens": 2},
                ),
                patch("autotts_script.creator_web.build_public_job", return_value={"script": "第1集：完整。"}),
            ):
                manager._run_job(job_id, validated, threading.Event())

            self.assertEqual(built_models, ["writer-model", "judge-model"])
            metadata = manager._read_metadata(job_dir)
            self.assertEqual(metadata["status"], "completed")

    def test_invalid_provider_url_is_rejected(self) -> None:
        payload = _valid_payload()
        payload["provider"]["base_url"] = "not-a-url"
        with self.assertRaises(JobInputError):
            validate_job_input(payload)

    def test_job_files_never_persist_api_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manager = CreatorJobManager(runs_root=tmp)
            manager._run_job = lambda *_args: None  # type: ignore[method-assign]
            job = manager.create_job(_valid_payload())
            thread = manager._threads[job["id"]]
            thread.join(timeout=2)
            job_dir = Path(tmp) / job["id"]
            stored = "\n".join(
                path.read_text(encoding="utf-8")
                for path in job_dir.rglob("*")
                if path.is_file()
            )
            self.assertNotIn("secret-value-that-must-not-be-persisted", stored)
            self.assertIn("同一张餐桌", stored)

    def test_failed_job_can_resume_same_case_without_persisting_new_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manager = CreatorJobManager(runs_root=tmp)
            manager._run_job = lambda *_args: None  # type: ignore[method-assign]
            created = manager.create_job(_valid_payload())
            manager._threads[created["id"]].join(timeout=2)
            job_dir = Path(tmp) / created["id"]
            metadata = manager._read_metadata(job_dir)
            original_case = json.loads((job_dir / "creator_input.jsonl").read_text(encoding="utf-8"))
            metadata["status"] = "failed"
            metadata["error"] = "temporary provider failure"
            manager._write_metadata(job_dir, metadata)

            captured = {}

            def capture_resume(job_id, validated, _cancel_event):
                captured["job_id"] = job_id
                captured["case_id"] = validated.case.id
                captured["api_key"] = validated.api_key

            manager._run_job = capture_resume  # type: ignore[method-assign]
            resumed = manager.resume_job(
                created["id"],
                {
                    "provider": {
                        "base_url": "https://example.com/v1",
                        "model": "writer-model-v2",
                        "judge_model": "judge-model-v2",
                        "api_key": "new-memory-only-key",
                    },
                    "settings": {"timeout_seconds": 240},
                },
            )
            manager._threads[created["id"]].join(timeout=2)
            self.assertEqual(captured["case_id"], original_case["id"])
            self.assertEqual(captured["api_key"], "new-memory-only-key")
            self.assertEqual(resumed["resume_count"], 1)
            self.assertEqual(resumed["provider"]["model"], "writer-model-v2")
            self.assertEqual(resumed["provider"]["judge_model"], "judge-model-v2")
            self.assertEqual(resumed["settings"]["timeout_seconds"], 240)
            stored = "\n".join(
                path.read_text(encoding="utf-8")
                for path in job_dir.rglob("*")
                if path.is_file()
            )
            self.assertNotIn("new-memory-only-key", stored)

    def test_interrupted_legacy_gate_reviews_last_checkpoint_on_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manager = CreatorJobManager(runs_root=tmp)
            manager._run_job = lambda *_args: None  # type: ignore[method-assign]
            created = manager.create_job(_valid_payload())
            manager._threads[created["id"]].join(timeout=2)
            job_dir = Path(tmp) / created["id"]
            (job_dir / "llm_checkpoint.jsonl").write_text(
                json.dumps(
                    {
                        "record_key": "record",
                        "call_index": 3,
                        "purpose": "long30_v17_episode_plan_1_5",
                        "model": "writer-model",
                        "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
                        "text": "cached plan",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            metadata = manager._read_metadata(job_dir)
            metadata["status"] = "interrupted"
            metadata["control"]["gate"] = {
                "id": "gate_legacy",
                "purpose": "long30_v17_episode_plan_6_10",
                "stage": "plan",
            }
            manager._write_metadata(job_dir, metadata)

            manager.resume_job(
                created["id"],
                {
                    "provider": {
                        "base_url": "https://example.com/v1",
                        "model": "writer-model",
                        "judge_model": "judge-model",
                        "api_key": "new-memory-only-key",
                    }
                },
            )
            manager._threads[created["id"]].join(timeout=2)
            control = manager._controls[created["id"]]
            self.assertEqual(control._review_replay_purpose, "long30_v17_episode_plan_1_5")

    def test_episode_splitter_builds_reader_sections(self) -> None:
        script = "标题：《测试》\n第1集：开始\n△ 动作。\n第2集：继续\n△ 后果。"
        episodes = split_script_episodes(script)
        self.assertEqual([item["number"] for item in episodes], [1, 2])
        self.assertIn("△ 后果", episodes[1]["text"])

    def test_stage_progress_translates_workflow_calls(self) -> None:
        calls = [
            {"purpose": "long30_v17_planning_contract"},
            *[{"purpose": f"long30_v17_episode_plan_{start}_{start + 4}"} for start in range(1, 31, 5)],
            {"purpose": "long30_v17_planning_reconciliation"},
            {"purpose": "long30_v18_global_invariants"},
            {"purpose": "long30_v17_episode_batch_1_2"},
            {"purpose": "long30_v17_batch_verifier_1_2_initial"},
        ]
        stages, progress, label = build_stage_progress([], calls, "running")
        by_id = {stage["id"]: stage for stage in stages}
        self.assertEqual(by_id["contract"]["status"], "done")
        self.assertEqual(by_id["plan"]["status"], "done")
        self.assertEqual(by_id["rollout"]["fraction"], 1 / 15)
        self.assertGreater(progress, 30)
        self.assertEqual(label, "正在创作")

    def test_server_serves_product_page_and_safe_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            server = make_creator_web_server(host="127.0.0.1", port=0, runs_root=tmp)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                host, port = server.server_address
                connection = http.client.HTTPConnection(host, port, timeout=3)
                connection.request("GET", "/")
                response = connection.getresponse()
                page = response.read().decode("utf-8")
                self.assertEqual(response.status, 200)
                self.assertIn("ScriptTTS 创作台", page)
                self.assertIn('id="resume-job"', page)
                self.assertIn('id="resume-dialog"', page)
                self.assertIn('id="human-review"', page)
                self.assertIn('name="control-mode"', page)
                self.assertIn("全自动生成", page)
                self.assertIn("每阶段人工 Review", page)
                self.assertIn("Content-Security-Policy", response.headers)

                connection.request("GET", "/api/config")
                response = connection.getresponse()
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["workflow_version"], "v18")
                self.assertEqual(payload["episode_count"], 30)
                self.assertFalse(payload["auth_required"])
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)

    def test_non_loopback_binding_requires_access_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "访问令牌"):
                make_creator_web_server(host="0.0.0.0", port=0, runs_root=tmp)

    def test_bearer_auth_protects_api_but_not_openapi(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            server = make_creator_web_server(
                host="127.0.0.1",
                port=0,
                runs_root=tmp,
                api_token="deployment-secret",
            )
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                host, port = server.server_address
                connection = http.client.HTTPConnection(host, port, timeout=3)
                connection.request("GET", "/openapi.json")
                response = connection.getresponse()
                spec = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(spec["openapi"], "3.1.0")
                self.assertIn("bearerAuth", spec["components"]["securitySchemes"])
                self.assertTrue(spec["components"]["schemas"]["Provider"]["properties"]["api_key"]["writeOnly"])
                self.assertIn("judge_model", spec["components"]["schemas"]["Provider"]["properties"])
                self.assertEqual(spec["components"]["schemas"]["Story"]["properties"]["prompt"]["minLength"], 20)
                self.assertIn("/api/jobs/{job_id}/outputs/{call_index}", spec["paths"])
                self.assertIn("/api/jobs/{job_id}/resume", spec["paths"])
                self.assertIn("provider", spec["components"]["schemas"]["ResumeJobRequest"]["required"])
                self.assertEqual(
                    spec["paths"]["/api/jobs/{job_id}/download"]["get"]["parameters"][0]["name"],
                    "job_id",
                )

                connection.request("GET", "/api/jobs")
                response = connection.getresponse()
                response.read()
                self.assertEqual(response.status, 401)

                connection.request(
                    "GET",
                    "/api/jobs",
                    headers={"Authorization": "Bearer deployment-secret"},
                )
                response = connection.getresponse()
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["jobs"], [])
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)

    def test_api_rate_limit_returns_429_and_retry_after(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            server = make_creator_web_server(
                host="127.0.0.1",
                port=0,
                runs_root=tmp,
                rate_limit_per_minute=1,
            )
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                host, port = server.server_address
                connection = http.client.HTTPConnection(host, port, timeout=3)
                connection.request("GET", "/api/config")
                first = connection.getresponse()
                first.read()
                self.assertEqual(first.status, 200)

                connection.request("GET", "/api/jobs")
                second = connection.getresponse()
                second.read()
                self.assertEqual(second.status, 429)
                self.assertEqual(second.headers["Retry-After"], "60")
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)

    def test_resume_endpoint_requeues_failed_job(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            original_run = CreatorJobManager._run_job
            CreatorJobManager._run_job = lambda *_args: None  # type: ignore[method-assign]
            server = None
            thread = None
            try:
                bootstrap = CreatorJobManager(runs_root=tmp)
                created = bootstrap.create_job(_valid_payload())
                bootstrap._threads[created["id"]].join(timeout=2)
                job_dir = Path(tmp) / created["id"]
                metadata = bootstrap._read_metadata(job_dir)
                metadata["status"] = "failed"
                metadata["error"] = "temporary failure"
                bootstrap._write_metadata(job_dir, metadata)

                server = make_creator_web_server(host="127.0.0.1", port=0, runs_root=tmp)
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                host, port = server.server_address
                connection = http.client.HTTPConnection(host, port, timeout=3)
                payload = {
                    "provider": {
                        "base_url": "https://example.com/v1",
                        "model": "writer-model",
                        "api_key": "resume-secret",
                    }
                }
                connection.request(
                    "POST",
                    f"/api/jobs/{created['id']}/resume",
                    body=json.dumps(payload),
                    headers={"Content-Type": "application/json"},
                )
                response = connection.getresponse()
                resumed = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(resumed["status"], "queued")
                self.assertEqual(resumed["resume_count"], 1)
            finally:
                if server is not None:
                    server.shutdown()
                    server.server_close()
                if thread is not None:
                    thread.join(timeout=3)
                CreatorJobManager._run_job = original_run

    def test_authenticated_cancel_and_canonical_download_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            original_run = CreatorJobManager._run_job
            worker_started = threading.Event()
            worker_finished = threading.Event()

            def cancellable_worker(manager, job_id, _validated, cancel_event):
                worker_started.set()
                cancel_event.wait(timeout=3)
                metadata = manager._read_metadata(manager._job_dir(job_id))
                metadata["status"] = "cancelled"
                metadata["error"] = "任务已由用户取消"
                manager._write_metadata(manager._job_dir(job_id), metadata)
                worker_finished.set()

            CreatorJobManager._run_job = cancellable_worker  # type: ignore[method-assign]
            server = None
            thread = None
            try:
                server = make_creator_web_server(
                    host="127.0.0.1",
                    port=0,
                    runs_root=tmp,
                    api_token="deployment-secret",
                )
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                host, port = server.server_address
                connection = http.client.HTTPConnection(host, port, timeout=3)
                auth = {
                    "Authorization": "Bearer deployment-secret",
                    "Content-Type": "application/json",
                }
                connection.request("POST", "/api/jobs", body=json.dumps(_valid_payload()), headers=auth)
                response = connection.getresponse()
                created = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 201)
                self.assertTrue(worker_started.wait(timeout=2))

                connection.request(
                    "POST",
                    f"/api/jobs/{created['id']}/cancel",
                    body="{}",
                    headers=auth,
                )
                response = connection.getresponse()
                cancelling = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(cancelling["status"], "cancelling")
                self.assertTrue(worker_finished.wait(timeout=2))

                job_dir = Path(tmp) / created["id"]
                final_metadata = json.loads((job_dir / "creator_job.json").read_text(encoding="utf-8"))
                self.assertEqual(final_metadata["status"], "cancelled")
                canonical = (
                    "标题：《交付测试》\n具体主题：选择与后果\n人物表：甲——主角\n"
                    "故事大纲：甲完成一次不可逆选择。\n\n第1集：\n△ 甲开始行动。"
                )
                (job_dir / "records.jsonl").write_text(
                    json.dumps({"script": canonical}, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
                download_path = f"/api/jobs/{created['id']}/download"
                self.assertNotIn("deployment-secret", download_path)
                connection.request(
                    "GET",
                    download_path,
                    headers={"Authorization": "Bearer deployment-secret"},
                )
                response = connection.getresponse()
                downloaded = response.read().decode("utf-8")
                self.assertEqual(response.status, 200)
                self.assertEqual(downloaded, canonical + "\n")
                self.assertIn("attachment", response.headers["Content-Disposition"])
                self.assertEqual(response.headers["Cache-Control"], "no-store")
            finally:
                if server is not None:
                    server.shutdown()
                    server.server_close()
                if thread is not None:
                    thread.join(timeout=3)
                CreatorJobManager._run_job = original_run


if __name__ == "__main__":
    unittest.main()
