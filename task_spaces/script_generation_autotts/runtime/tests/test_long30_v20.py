from __future__ import annotations

import json
from types import SimpleNamespace
import unittest

from autotts_script.workflow import WorkflowResult
from workflows import long30_v18_invariant_workflow as v18
from workflows import long30_v20_contract_complete_workflow as v20


class Context(SimpleNamespace):
    def __init__(self) -> None:
        super().__init__()
        self.events = []

    def record(self, event, **payload) -> None:
        self.events.append((event, payload))


class StaticLLM:
    def __init__(self, payload) -> None:
        self.payload = payload
        self.calls = []

    def complete(self, **kwargs):
        self.calls.append(kwargs)
        return json.dumps(self.payload, ensure_ascii=False)


class SequenceLLM:
    def __init__(self, outputs) -> None:
        self.outputs = list(outputs)
        self.calls = []

    def complete(self, **kwargs):
        self.calls.append(kwargs)
        if not self.outputs:
            raise AssertionError("unexpected LLM call")
        output = self.outputs.pop(0)
        return json.dumps(output, ensure_ascii=False) if isinstance(output, dict) else output


def _contract() -> dict:
    return {
        "title": "中性长剧",
        "theme": "选择与后果",
        "main_cast": [
            {
                "name": "甲",
                "role": "主角",
                "stable_profile": "普通人",
                "arc": "从逃避到承担",
                "relationships": ["乙：同伴"],
            }
        ],
        "background_anchors": [],
        "story_outline": "甲在连续选择中承担后果。",
        "canon_world": ["既有选择不可无解释撤销"],
        "canon_timeline": ["第1集开始，第30集结束"],
        "pressure_curve": ["压力逐步增加"],
        "global_invariants": [],
        "ending_obligations": ["甲必须完成最终选择"],
        "episode_plan": {
            str(index): {"start_state": "前态", "action_or_conflict": "选择", "end_state": "后态"}
            for index in range(1, 31)
        },
    }


def _state() -> dict:
    return {
        "recent_episode_memory": [],
        "character_states": ["甲：正在行动"],
        "relationship_phases": [],
        "fact_assertion_index": [],
        "immutable_fact_register": ["甲的既有选择不可撤销"],
        "unresolved_obligations": ["甲必须完成最终选择"],
    }


def _schedule() -> dict:
    return {"light_verifier_max_tokens": 760, "verifier_retry_max_tokens": 650}


def _full_schedule() -> dict:
    schedule = v18._schedule(SimpleNamespace(constraints={"episode_count": "30"}), 0.5)
    schedule.update(
        {
            "light_verifier_max_tokens": 760,
            "verifier_retry_max_tokens": 650,
            "total_repair_attempt_budget": 6,
            "late_recovery_repair_attempts": 1,
            "episode_min_zh_chars": 8,
        }
    )
    return schedule


class Long30V20Tests(unittest.TestCase):
    def test_compact_delta_is_complete_only_with_each_summary_and_state(self) -> None:
        payload = {
            "status": "verified_accept",
            "issue": {},
            "summaries": {"27": "甲进入低功耗休息", "28": "乙守候并等待"},
            "states": [
                {
                    "episode": 28,
                    "kind": "status_transition",
                    "subject": "甲",
                    "claim": "进入可恢复的低功耗休息，并非终止",
                    "stability": "hard",
                }
            ],
        }
        verdict = v20._parse_compact_delta(json.dumps(payload, ensure_ascii=False), [27, 28])
        self.assertTrue(v20._state_delta_complete(verdict, [27, 28]))
        self.assertEqual(verdict["status"], "verified_accept")

        payload["summaries"].pop("28")
        incomplete = v20._parse_compact_delta(json.dumps(payload, ensure_ascii=False), [27, 28])
        self.assertFalse(v20._state_delta_complete(incomplete, [27, 28]))
        self.assertEqual(incomplete["status"], "accepted_unverified")

    def test_compact_prompt_requires_generic_irreversible_state_extraction(self) -> None:
        prompt = v20._compact_delta_prompt(
            case=SimpleNamespace(user_prompt="中性连续剧"),
            packet={"batch_plan": {}},
            batch_indices=[27, 28],
            batch_text="第27集：甲失去行动能力。第28集：乙守候。",
            recovery=False,
        )
        self.assertIn("疑似不可逆状态", prompt)
        self.assertIn("status_transition/final_state", prompt)
        for topic_literal in ("仿生", "电量", "林星", "暴雪", "电竞", "餐桌"):
            self.assertNotIn(topic_literal, prompt)

    def test_missing_state_uses_one_bounded_recovery(self) -> None:
        recovered_payload = {
            "status": "verified_accept",
            "issue": {},
            "summaries": {"3": "甲作出选择", "4": "乙承担后果"},
            "states": [
                {
                    "episode": 4,
                    "kind": "irreversible_choice",
                    "subject": "乙",
                    "claim": "乙承担后果",
                    "stability": "hard",
                }
            ],
        }
        llm = StaticLLM(recovered_payload)
        ctx = Context()

        def original_adaptive(**kwargs):
            return kwargs["raw_batch"], {
                "status": "accepted_unverified",
                "valid_json": True,
                "issues": [],
                "episode_summaries": [],
                "fact_assertions": [],
                "verifier_mode": "light",
                "local_integrity_ok": True,
            }, []

        original = v20._v19_workflow._verify_and_maybe_repair_batch_adaptive
        v20._v19_workflow._verify_and_maybe_repair_batch_adaptive = original_adaptive
        try:
            # Reproduce the closure installed by run without invoking the full engine.
            def strict(**kwargs):
                text, verdict, events = original_adaptive(**kwargs)
                recovered = v20._run_compact_state_recovery(
                    llm=kwargs["llm"], case=kwargs["case"], contract=kwargs["contract"],
                    batch_indices=kwargs["batch_indices"], continuity_state=kwargs["continuity_state"],
                    batch_text=text, schedule=kwargs["schedule"], previous=verdict,
                )
                return text, recovered, events

            _, verdict, _ = strict(
                original_verify=lambda **_kwargs: None,
                llm=llm,
                ctx=ctx,
                case=SimpleNamespace(user_prompt="中性连续剧"),
                contract=_contract(),
                batch_indices=[3, 4],
                continuity_state=_state(),
                raw_batch="第3集：甲选择。\n第4集：乙承担。",
                schedule=_schedule(),
            )
        finally:
            v20._v19_workflow._verify_and_maybe_repair_batch_adaptive = original
        self.assertTrue(v20._state_delta_complete(verdict, [3, 4]))
        self.assertEqual(len(llm.calls), 1)
        self.assertEqual(llm.calls[0]["purpose"], "long30_v20_state_recovery_3_4")

    def test_late_recovery_conflict_gets_local_repair_and_full_post_check(self) -> None:
        recovery = {
            "status": "needs_repair",
            "issue": {
                "type": "event_role_conflict",
                "episode": 10,
                "description": "已锁定事件责任主体被改写",
                "repair_instruction": "恢复既有责任主体",
            },
            "summaries": {"9": "甲承担值守责任", "10": "乙保护同伴受伤"},
            "states": [
                {
                    "episode": 10,
                    "kind": "status_transition",
                    "subject": "乙",
                    "claim": "乙保护同伴后受伤",
                    "stability": "hard",
                }
            ],
        }
        repaired_text = (
            "第9集：甲公开承担值守责任，并获得团队接纳。\n"
            "第10集：旧对手造成既有伤害，乙保护同伴后受伤。"
        )
        post_check = {
            "status": "verified_accept",
            "issues": [],
            "canon_deltas": [],
            "assertion_conflicts": [],
            "fact_assertions": [
                {
                    "kind": "status_transition",
                    "episode": 10,
                    "subject": "乙",
                    "predicate": "状态",
                    "object": "受伤",
                    "claim": "乙保护同伴后受伤",
                    "stability": "hard",
                }
            ],
            "episode_summaries": [
                {"episode": 9, "summary": "甲承担值守责任"},
                {"episode": 10, "summary": "乙保护同伴受伤"},
            ],
        }
        llm = SequenceLLM([recovery, repaired_text, post_check])
        ctx = Context()

        def original_adaptive(**kwargs):
            return kwargs["raw_batch"], {
                "status": "accepted_unverified",
                "valid_json": True,
                "issues": [],
                "episode_summaries": [],
                "fact_assertions": [],
                "verifier_mode": "full",
                "local_integrity_ok": True,
            }, []

        text, verdict, repair_events = v20._verify_with_contract_complete_recovery(
            original_adaptive=original_adaptive,
            original_verify=lambda **_kwargs: None,
            llm=llm,
            ctx=ctx,
            case=SimpleNamespace(user_prompt="中性连续剧", constraints={"episode_count": "30"}),
            contract=_contract(),
            batch_indices=[9, 10],
            continuity_state=_state(),
            raw_batch="第9集：甲承担责任。\n第10集：乙错误改写既有事件责任。",
            schedule=_full_schedule(),
        )
        self.assertIn("旧对手造成既有伤害", text)
        self.assertEqual(verdict["status"], "verified_accept")
        self.assertFalse(verdict["hard_failed"])
        self.assertEqual(len(repair_events), 1)
        purposes = [call["purpose"] for call in llm.calls]
        self.assertEqual(
            purposes,
            [
                "long30_v20_state_recovery_9_10",
                "long30_v18_late_state_recovery_9_10_repair_1",
                "long30_v17_batch_verifier_9_10_post_late_state_recovery_repair",
            ],
        )
        event_names = [name for name, _payload in ctx.events]
        self.assertIn("late_recovery_repair_attempt", event_names)
        self.assertIn("late_recovery_repair_success", event_names)

    def test_real_blizzard_recovery_payload_routes_to_repair_instead_of_hard_fail(self) -> None:
        """Regression for call 22 in long30_v20_capacity_remaining4.

        The provider used an out-of-schema ``plan_conflict`` label, but supplied
        a concrete repair target. The parser must conservatively normalize the
        label and the wrapper must still execute the bounded repair contract.
        """

        real_recovery = {
            "status": "needs_repair",
            "issue": {
                "type": "plan_conflict",
                "episode": 10,
                "description": "正文赵虎称王磊父亲是王自己害死，与计划赵虎导致冲突",
                "repair_instruction": "修改正文或计划使王磊父死因一致，或明确模糊化",
            },
            "summaries": {
                "9": "李想私藏药品被发现，解释恐惧来源，道歉并承担值夜。",
                "10": "赵虎夜袭公寓，王磊保护团队并受伤。",
            },
            "states": [
                {
                    "episode": 10,
                    "kind": "status_transition",
                    "subject": "王磊",
                    "claim": "为保护团队受伤，防守战力下降",
                    "stability": "hard",
                }
            ],
        }
        repaired_text = (
            "第9集：李想公开承担值夜责任，团队接纳他的变化。\n"
            "第10集：赵虎承认自己当年直接导致王磊父亲遇害；王磊保护团队后受伤。"
        )
        post_check = {
            "status": "verified_accept",
            "issues": [],
            "canon_deltas": [],
            "assertion_conflicts": [],
            "fact_assertions": [
                {
                    "kind": "event_role",
                    "episode": 10,
                    "subject": "赵虎",
                    "predicate": "导致",
                    "object": "王磊父亲遇害",
                    "claim": "赵虎导致王磊父亲遇害",
                    "stability": "hard",
                }
            ],
            "episode_summaries": [
                {"episode": 9, "summary": "李想承担责任"},
                {"episode": 10, "summary": "赵虎承认责任，王磊保护团队受伤"},
            ],
        }
        llm = SequenceLLM([real_recovery, repaired_text, post_check])
        ctx = Context()

        def original_adaptive(**kwargs):
            return kwargs["raw_batch"], {
                "status": "accepted_unverified",
                "valid_json": True,
                "issues": [],
                "episode_summaries": [],
                "fact_assertions": [],
                "verifier_mode": "full",
                "local_integrity_ok": True,
            }, []

        text, verdict, repair_events = v20._verify_with_contract_complete_recovery(
            original_adaptive=original_adaptive,
            llm=llm,
            ctx=ctx,
            case=SimpleNamespace(user_prompt="中性长篇连续剧", constraints={"episode_count": "30"}),
            contract=_contract(),
            batch_indices=[9, 10],
            continuity_state=_state(),
            raw_batch=(
                "第9集：李想承担值夜责任。\n"
                "第10集：赵虎声称王磊自己导致父亲死亡，王磊随后保护团队受伤。"
            ),
            schedule=_full_schedule(),
        )

        self.assertIn("赵虎承认自己当年直接导致", text)
        self.assertEqual(verdict["status"], "verified_accept")
        self.assertFalse(verdict["hard_failed"])
        self.assertEqual(repair_events[0]["status"], "verified_accept")
        self.assertIn("与计划赵虎导致冲突", llm.calls[1]["user"])
        self.assertEqual(
            [name for name, _payload in ctx.events].count("late_recovery_repair_attempt"),
            1,
        )

    def test_late_recovery_conflict_hard_fails_only_after_failed_repair(self) -> None:
        recovery = {
            "status": "needs_repair",
            "issue": {
                "type": "canon_conflict",
                "episode": 4,
                "description": "既有状态仍被改写",
                "repair_instruction": "恢复已锁定状态",
            },
            "summaries": {"3": "甲作出选择", "4": "乙承担后果"},
            "states": [
                {
                    "episode": 4,
                    "kind": "status_transition",
                    "subject": "乙",
                    "claim": "乙承担后果",
                    "stability": "hard",
                }
            ],
        }
        post_check = {
            "status": "needs_repair",
            "issues": [
                {
                    "type": "canon_conflict",
                    "episode": 4,
                    "description": "同一既有状态仍被改写",
                    "repair_instruction": "恢复已锁定状态",
                }
            ],
            "canon_deltas": [],
            "assertion_conflicts": [],
            "fact_assertions": [],
            "episode_summaries": [
                {"episode": 3, "summary": "甲作出选择"},
                {"episode": 4, "summary": "乙仍改写状态"},
            ],
        }
        llm = SequenceLLM(
            [
                recovery,
                "第3集：甲作出不可逆选择。\n第4集：乙仍然改写已经锁定的状态。",
                post_check,
            ]
        )
        ctx = Context()

        def original_adaptive(**kwargs):
            return kwargs["raw_batch"], {
                "status": "accepted_unverified",
                "valid_json": True,
                "issues": [],
                "episode_summaries": [],
                "fact_assertions": [],
                "verifier_mode": "light",
                "local_integrity_ok": True,
            }, []

        _text, verdict, repair_events = v20._verify_with_contract_complete_recovery(
            original_adaptive=original_adaptive,
            original_verify=lambda **_kwargs: None,
            llm=llm,
            ctx=ctx,
            case=SimpleNamespace(user_prompt="中性连续剧", constraints={"episode_count": "30"}),
            contract=_contract(),
            batch_indices=[3, 4],
            continuity_state=_state(),
            raw_batch="第3集：甲作出选择。\n第4集：乙改写既有状态。",
            schedule=_full_schedule(),
        )
        self.assertTrue(verdict["hard_failed"])
        self.assertEqual(verdict["hard_fail_reason"], "explicit_conflict_after_late_recovery_repair")
        self.assertEqual(repair_events[0]["status"], "rejected")
        self.assertIn("late_recovery_repair_failed", [name for name, _payload in ctx.events])

    def test_wrapper_restores_canonical_header_renderer(self) -> None:
        original_run = v20._v19_workflow.run
        original_renderer = v18._render_script_title
        observed = {}

        def fake_run(case, llm, beta, ctx):
            observed["header"] = v18._render_script_title(_contract())
            return WorkflowResult(script=observed["header"] + "\n\n第1集：\n△ 开始。", metadata={})

        v20._v19_workflow.run = fake_run
        try:
            result = v20.run(SimpleNamespace(), None, 0.5, Context())
        finally:
            v20._v19_workflow.run = original_run
        self.assertIn("具体主题：", result.script)
        self.assertIn("人物表：", result.script)
        self.assertIn("故事大纲：", result.script)
        self.assertEqual(result.metadata["strategy"], v20.NAME)
        self.assertIs(v18._render_script_title, original_renderer)


if __name__ == "__main__":
    unittest.main()
