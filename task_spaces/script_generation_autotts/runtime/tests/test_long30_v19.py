from __future__ import annotations

import json
from types import SimpleNamespace
import unittest

from autotts_script.workflow import WorkflowResult
from workflows import long30_v19_adaptive_verifier_workflow as v19


class RecordingContext(SimpleNamespace):
    def __init__(self) -> None:
        super().__init__()
        self.events: list[tuple[str, dict]] = []

    def record(self, event: str, **payload) -> None:
        self.events.append((event, payload))


class StaticLLM:
    def __init__(self, payload: dict) -> None:
        self.payload = payload
        self.calls: list[dict] = []

    def complete(self, **kwargs) -> str:
        self.calls.append(kwargs)
        return json.dumps(self.payload, ensure_ascii=False)


def _schedule() -> dict:
    return {
        "episode_count": 30,
        "episode_batch_size": 2,
        "episode_min_zh_chars": 10,
        "full_verifier_interval_batches": 4,
        "light_verifier_max_tokens": 760,
        "batch_repair_attempts": 2,
        "total_repair_attempt_budget": 6,
    }


def _contract() -> dict:
    return {
        "theme": "选择产生不可逆后果",
        "episode_plan": {
            str(index): {"start_state": "前态", "action_or_conflict": "行动", "end_state": "后态"}
            for index in range(1, 31)
        },
        "canon_world": [f"世界事实{index}" for index in range(10)],
        "canon_timeline": [f"时间事实{index}" for index in range(10)],
        "global_invariants": [{"id": f"inv_{index}", "claim": "固定事实"} for index in range(12)],
        "ending_obligations": [f"结局义务{index}" for index in range(9)],
    }


def _state() -> dict:
    return {
        "recent_episode_memory": [{"episode": index, "summary": "摘要"} for index in range(1, 9)],
        "character_states": [f"人物状态{index}" for index in range(10)],
        "relationship_phases": [f"关系阶段{index}" for index in range(10)],
        "fact_assertion_index": [f"事实断言{index}" for index in range(30)],
        "immutable_fact_register": [f"硬事实{index}" for index in range(50)],
        "unresolved_obligations": [f"未解义务{index}" for index in range(10)],
    }


class Long30V19Tests(unittest.TestCase):
    def test_adaptive_route_uses_full_only_for_explicit_risk_or_checkpoint(self) -> None:
        self.assertEqual(
            v19._select_verifier_mode(
                batch_indices=[1, 2], episode_count=30, local_reasons=[], schedule=_schedule()
            )[0],
            "full",
        )
        self.assertEqual(
            v19._select_verifier_mode(
                batch_indices=[3, 4], episode_count=30, local_reasons=[], schedule=_schedule()
            )[0],
            "light",
        )
        self.assertEqual(
            v19._select_verifier_mode(
                batch_indices=[7, 8], episode_count=30, local_reasons=[], schedule=_schedule()
            )[0],
            "full",
        )
        self.assertEqual(
            v19._select_verifier_mode(
                batch_indices=[27, 28], episode_count=30, local_reasons=[], schedule=_schedule()
            )[0],
            "light",
        )
        self.assertEqual(
            v19._select_verifier_mode(
                batch_indices=[29, 30], episode_count=30, local_reasons=[], schedule=_schedule()
            )[0],
            "full",
        )
        self.assertEqual(
            v19._select_verifier_mode(
                batch_indices=[3, 4],
                episode_count=30,
                local_reasons=[],
                schedule=_schedule(),
                previous_status="accepted_unverified",
            )[0],
            "full",
        )

    def test_compact_packet_has_hard_caps(self) -> None:
        packet = v19._compact_verifier_packet(
            contract=_contract(), continuity_state=_state(), batch_indices=[17, 18]
        )
        self.assertEqual(len(packet["recent_episode_memory"]), 4)
        self.assertEqual(len(packet["fact_assertion_index"]), 12)
        self.assertEqual(len(packet["immutable_fact_register"]), 20)
        self.assertEqual(len(packet["global_invariants"]), 10)
        self.assertEqual(sorted(packet["batch_plan"]), ["17", "18"])

    def test_light_verifier_extracts_state_without_full_prompt(self) -> None:
        llm = StaticLLM(
            {
                "status": "verified_accept",
                "issues": [],
                "canon_deltas": [],
                "assertion_conflicts": [],
                "fact_assertions": [
                    {
                        "kind": "status_transition",
                        "episode": 3,
                        "subject": "甲",
                        "predicate": "状态",
                        "object": "离开",
                        "claim": "甲离开当前地点",
                        "stability": "hard",
                    }
                ],
                "episode_summaries": [
                    {"episode": 3, "summary": "甲作出选择并离开"},
                    {"episode": 4, "summary": "乙承担选择后果"},
                ],
            }
        )
        case = SimpleNamespace(user_prompt="写一部不依赖具体题材的连续剧")
        verdict = v19._run_light_batch_verifier(
            llm=llm,
            case=case,
            contract=_contract(),
            batch_indices=[3, 4],
            continuity_state=_state(),
            batch_text="第3集：\n△ 甲离开。\n第4集：\n△ 乙承担后果。",
            schedule=_schedule(),
        )
        self.assertEqual(verdict["status"], "verified_accept")
        self.assertEqual(len(verdict["fact_assertions"]), 1)
        self.assertEqual(llm.calls[0]["purpose"], "long30_v19_light_verifier_3_4")
        self.assertNotIn("世界事实9", llm.calls[0]["user"])

    def test_global_repair_budget_is_passed_to_full_verifier(self) -> None:
        seen_attempts: list[int] = []

        def original_verify(**kwargs):
            seen_attempts.append(kwargs["schedule"]["batch_repair_attempts"])
            events = [{"status": "verified_accept"}] * kwargs["schedule"]["batch_repair_attempts"]
            return kwargs["raw_batch"], {"status": "verified_accept", "valid_json": True}, events

        ctx = RecordingContext()
        case = SimpleNamespace(user_prompt="中性题材连续剧")
        for batch in ([1, 2], [7, 8], [15, 16], [23, 24]):
            v19._verify_and_maybe_repair_batch_adaptive(
                original_verify=original_verify,
                llm=StaticLLM({}),
                ctx=ctx,
                case=case,
                contract=_contract(),
                batch_indices=list(batch),
                continuity_state=_state(),
                raw_batch=f"第{batch[0]}集：\n△ 完整动作。\n第{batch[1]}集：\n△ 完整后果。",
                schedule=_schedule(),
            )
        self.assertEqual(seen_attempts, [2, 2, 2, 0])
        self.assertEqual(ctx._v19_repairs_used, 6)

    def test_wrapper_restores_v18_module_after_run(self) -> None:
        original_run = v19._v18_workflow.run
        original_schedule = v19._v18_workflow._schedule
        original_verify = v19._v18_workflow._verify_and_maybe_repair_batch
        observed: dict = {}

        def fake_run(case, llm, beta, ctx):
            observed["name"] = v19._v18_workflow.NAME
            observed["schedule"] = v19._v18_workflow._schedule(case, beta)
            observed["verify_patched"] = v19._v18_workflow._verify_and_maybe_repair_batch is not original_verify
            return WorkflowResult(script="第1集：\n△ 完成。", metadata={"schedule": observed["schedule"]})

        v19._v18_workflow.run = fake_run
        try:
            result = v19.run(
                SimpleNamespace(constraints={"episode_count": "30"}),
                None,
                0.5,
                RecordingContext(),
            )
        finally:
            v19._v18_workflow.run = original_run

        self.assertEqual(observed["name"], v19.NAME)
        self.assertTrue(observed["verify_patched"])
        self.assertEqual(observed["schedule"]["verifier_policy"], "adaptive_compact_v1")
        self.assertEqual(result.metadata["strategy"], v19.NAME)
        self.assertIs(v19._v18_workflow._schedule, original_schedule)
        self.assertIs(v19._v18_workflow._verify_and_maybe_repair_batch, original_verify)


if __name__ == "__main__":
    unittest.main()
