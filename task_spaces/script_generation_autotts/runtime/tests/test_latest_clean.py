from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from autotts_script.cases import ScriptCase
from autotts_script.evaluation import (
    _scene_only_script,
    _seed_long30_checkpoint,
    _write_readable_exports,
    preflight_long30_checkpoint,
)
from autotts_script.long30_diagnostics import _batch_chains
from tools.audit_secret_leaks import audit_paths
from tools.verify_benchmark_registry import verify_registry
from workflows import long30_v18_invariant_workflow as v18


def _contract() -> dict:
    return {
        "title": "中性长剧",
        "theme": "选择与后果",
        "main_cast": v18._normalize_people(
            [
                {
                    "name": "甲",
                    "role": "主角",
                    "stable_profile": "普通人",
                    "arc": "从逃避到承担",
                    "relationships": [
                        {"target": "乙", "type": "同伴"},
                        "丙（对手）",
                    ],
                }
            ]
        ),
        "background_anchors": [],
        "story_outline": "甲在连续选择中承担后果。",
        "canon_timeline": ["第1集开始，第30集结束"],
        "pressure_curve": ["压力逐步增加"],
        "global_invariants": [],
        "episode_plan": {str(index): {"end_state": "推进"} for index in range(1, 31)},
    }


class LatestCleanTests(unittest.TestCase):
    def test_v18_v20_registry_separates_raw_and_report_only_evidence(self) -> None:
        # The curated AutoHarness handoff keeps immutable evidence beside the
        # executable runtime rather than duplicating large run artifacts under
        # runtime/. Resolve the task-space root accordingly.
        root = Path(__file__).resolve().parents[2]
        result = verify_registry(
            root / "benchmarks" / "v18_v20_evidence_registry.json",
            root=root,
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["raw_verified_entries"], 6)
        self.assertEqual(result["report_only_entries"], 4)
        self.assertEqual(result["strict_raw_pair_count"], 1)
        self.assertFalse(result["formal_five_case_gate_supported"])
        self.assertFalse(result["directional_score_means"]["gate_eligible"])

    def test_secret_audit_reports_location_without_printing_secret(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env_path = root / ".env"
            secret = "fixture-secret-value-12345"
            env_path.write_text(f"GENERATOR_API_KEY={secret}\n", encoding="utf-8")
            (root / "safe.txt").write_text("safe artifact", encoding="utf-8")
            leaked = root / "leaked.txt"
            leaked.write_text(f"Authorization: Bearer {secret}", encoding="utf-8")
            result = audit_paths(env_path=env_path, paths=[root])
            self.assertFalse(result["passed"])
            self.assertEqual(result["matches"][0]["variable"], "GENERATOR_API_KEY")
            self.assertEqual(result["matches"][0]["file"], str(leaked))
            self.assertNotIn(secret, json.dumps(result))

    def test_relationship_dicts_render_as_public_text(self) -> None:
        contract = _contract()
        self.assertEqual(contract["main_cast"][0]["relationships"], ["乙（同伴）", "丙（对手）"])
        header = v18._render_header(contract)
        self.assertIn("乙（同伴）", header)
        self.assertNotIn("{'target'", header)

    def test_canonical_header_satisfies_final_contract(self) -> None:
        contract = _contract()
        episodes = "\n\n".join(f"第{index}集：\n△ 完整场景。" for index in range(1, 31))
        script = v18._render_header(contract) + "\n\n" + episodes
        reasons = v18._final_contract_reasons(script, contract, {"episode_count": 30})
        self.assertIn("canonical_header_ok", reasons)
        self.assertIn("episode_count_ok:30", reasons)
        self.assertFalse(any(reason.startswith("missing:") for reason in reasons))
        self.assertFalse(any(reason.startswith("contract_header_leaked:") for reason in reasons))

    def test_scene_only_export_preserves_canonical_source(self) -> None:
        canonical = v18._render_header(_contract()) + "\n\n第1集：\n△ 开始。\n第2集：\n△ 后果。"
        scene_only = _scene_only_script(canonical)
        self.assertTrue(scene_only.startswith("第1集："))
        self.assertNotIn("人物表：", scene_only)
        self.assertIn("人物表：", canonical)

    def test_readable_exports_write_canonical_and_scene_only_files(self) -> None:
        canonical = v18._render_header(_contract()) + "\n\n第1集：\n△ 开始。\n第2集：\n△ 后果。"
        record = {
            "case_id": "neutral_case",
            "beta": 0.5,
            "sample_index": 1,
            "repeats": 1,
            "workflow_name": "neutral_workflow",
            "script": canonical,
            "workflow_metadata": {},
            "judge": {"overall_score": 80},
            "judge_valid_json": True,
            "judge_usage": {"total_tokens": 10},
            "judge_raw_text": "{}",
        }
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            _write_readable_exports(out_dir=out, records=[record])
            results = json.loads((out / "judge_results.json").read_text(encoding="utf-8"))
            canonical_path = Path(results[0]["script_path"])
            scene_path = Path(results[0]["scene_only_script_path"])
            self.assertIn("人物表：", canonical_path.read_text(encoding="utf-8"))
            self.assertTrue(scene_path.read_text(encoding="utf-8").startswith("第1集："))

    def test_active_v18_assembles_canonical_header(self) -> None:
        source = Path(v18.__file__).read_text(encoding="utf-8")
        self.assertIn("header = _render_header(contract)", source)

    def test_seed_checkpoint_filters_selection_and_requires_contiguous_calls(self) -> None:
        case = ScriptCase(id="neutral_case", genre="neutral", theme="neutral", user_prompt="neutral", constraints={})
        wanted_key = "neutral_workflow|neutral_case|beta=0.5|sample=1|stage=full"
        other_key = "neutral_workflow|other_case|beta=0.5|sample=1|stage=full"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            seed = root / "source.jsonl"
            destination = root / "new" / "llm_checkpoint.jsonl"
            rows = [
                {"record_key": wanted_key, "call_index": 0, "purpose": "plan", "usage": {"total_tokens": 10}, "text": "a"},
                {"record_key": other_key, "call_index": 0, "purpose": "plan", "usage": {"total_tokens": 20}, "text": "b"},
                {"record_key": wanted_key, "call_index": 1, "purpose": "rollout", "usage": {"total_tokens": 30}, "text": "c"},
            ]
            seed.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            result = _seed_long30_checkpoint(
                checkpoint_path=destination,
                seed_path=seed,
                workflow_name="neutral_workflow",
                cases=[case],
                betas=[0.5],
                repeats=1,
            )
            imported = [json.loads(line) for line in destination.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(result["imported_call_count"], 2)
            self.assertEqual([row["call_index"] for row in imported], [0, 1])
            self.assertTrue(all(row["record_key"] == wanted_key for row in imported))

    def test_checkpoint_preflight_stops_before_first_live_call(self) -> None:
        case = ScriptCase(
            id="neutral_case",
            genre="neutral",
            theme="neutral",
            user_prompt="neutral",
            constraints={},
        )
        record_key = "neutral_preflight|neutral_case|beta=0.5|sample=1|stage=full"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflow = root / "workflow.py"
            workflow.write_text(
                "from autotts_script.workflow import WorkflowResult\n"
                "NAME = 'neutral_preflight'\n"
                "def run(case, llm, beta, ctx):\n"
                "    first = llm.complete(system='s', user='u', purpose='plan')\n"
                "    second = llm.complete(system='s', user=first, purpose='repair')\n"
                "    return WorkflowResult(script=second)\n",
                encoding="utf-8",
            )
            seed = root / "seed.jsonl"
            seed.write_text(
                json.dumps(
                    {
                        "record_key": record_key,
                        "call_index": 0,
                        "purpose": "plan",
                        "model": "fixture",
                        "usage": {
                            "prompt_tokens": 1,
                            "completion_tokens": 1,
                            "total_tokens": 2,
                        },
                        "text": "cached plan",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            result = preflight_long30_checkpoint(
                workflow_path=workflow,
                cases=[case],
                seed_checkpoint_path=seed,
                betas=[0.5],
                emergency_token_cap=100,
            )
            self.assertTrue(result["compatible"])
            self.assertEqual(result["network_calls"], 0)
            self.assertEqual(result["results"][0]["replayed_call_count"], 1)
            self.assertEqual(result["results"][0]["next_call_index"], 1)
            self.assertEqual(result["results"][0]["next_purpose"], "repair")

    def test_batch_diagnostics_isolate_same_batch_across_cases(self) -> None:
        key_a = "workflow|case_a|beta=0.5|sample=1|stage=full"
        key_b = "workflow|case_b|beta=0.5|sample=1|stage=full"
        trace = [
            {"record_key": key_a, "case_id": "case_a", "event": "episode_batch_context", "batch": "1-2", "plan_anchors": 8},
            {"record_key": key_a, "case_id": "case_a", "event": "batch_verifier_done", "batch": "1-2", "status": "verified_accept", "valid_json": True},
            {"record_key": key_b, "case_id": "case_b", "event": "episode_batch_context", "batch": "1-2", "plan_anchors": 7},
            {"record_key": key_b, "case_id": "case_b", "event": "batch_verifier_done", "batch": "1-2", "status": "accepted_unverified", "valid_json": False},
        ]
        calls = [
            {"record_key": key_a, "case_id": "case_a", "purpose": "episode_batch_1_2", "stage_category": "rollout", "total_tokens": 10, "prompt_available": True},
            {"record_key": key_b, "case_id": "case_b", "purpose": "episode_batch_1_2", "stage_category": "rollout", "total_tokens": 20, "prompt_available": True},
        ]
        chains = _batch_chains(trace=trace, calls=calls)
        self.assertEqual(len(chains), 2)
        by_case = {item["case_id"]: item for item in chains}
        self.assertEqual(by_case["case_a"]["total_tokens"], 10)
        self.assertEqual(by_case["case_b"]["total_tokens"], 20)
        self.assertEqual(by_case["case_a"]["status"], "ok")
        self.assertEqual(by_case["case_b"]["status"], "fail")
        self.assertIn("case_a__001_002.md", by_case["case_a"]["batch_review_path"])
        self.assertIn("case_b__001_002.md", by_case["case_b"]["batch_review_path"])


if __name__ == "__main__":
    unittest.main()
