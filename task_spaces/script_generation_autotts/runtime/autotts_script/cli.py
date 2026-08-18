from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys

from .archive import archive_workflow, list_archived_workflows
from .cases import load_cases, select_smoke_cases
from .clients import OpenAICompatibleClient, build_clients
from .creator_web import serve_creator_web
from .discovery import run_discovery
from .evidence import (
    evidence_gate,
    evidence_review,
    load_summary,
    write_evidence_review,
    write_gate_decision,
)
from .evaluation import (
    _write_readable_exports,
    evaluate_workflow_file,
    long30_run_workflow_file,
    preflight_long30_checkpoint,
    sample_workflow_file,
    validate_long30_run,
)
from .judge import JUDGE_PROTOCOL_VERSION, evaluate_script
from .long30_dashboard import serve_long30_dashboard
from .long30_diagnostics import inspect_long30_run, write_long30_inspection
from .rubric import rubric_hash
from .rubric import ensure_rubric, generate_rubric_with_judge, save_rubric


DEFAULT_PROMPTS = "prompts.jsonl"
DEFAULT_RUBRIC = "script_rubric_v1.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Script AutoTTS MVP")
    parser.add_argument("--mock", action="store_true", help="Use deterministic mock models")
    parser.add_argument("--env-file", help="Load KEY=VALUE lines before building clients")
    parser.add_argument("--no-progress", action="store_true", help="Disable per-case progress logs")
    sub = parser.add_subparsers(dest="command", required=True)

    p_rubric = sub.add_parser("init-rubric", help="Create frozen script rubric")
    p_rubric.add_argument("--output", default=DEFAULT_RUBRIC)
    p_rubric.add_argument("--from-judge", action="store_true")

    p_eval = sub.add_parser("eval-workflow", help="Evaluate one workflow")
    p_eval.add_argument("--workflow", required=True)
    p_eval.add_argument("--prompts", default=DEFAULT_PROMPTS)
    p_eval.add_argument("--rubric", default=DEFAULT_RUBRIC)
    p_eval.add_argument("--out", required=True)
    p_eval.add_argument("--betas", nargs="+", type=float, default=[1.0])
    p_eval.add_argument("--repeats", type=int, default=1)
    p_eval.add_argument("--limit", type=int)
    p_eval.add_argument("--case-ids", nargs="+")
    p_eval.add_argument("--smoke", action="store_true")
    p_eval.add_argument("--emergency-token-cap", type=int, default=120_000)
    p_eval.add_argument("--direct-baseline-tokens", type=int)

    p_sample = sub.add_parser(
        "sample-workflow",
        help="Run generator-only workflow samples without calling the judge",
    )
    p_sample.add_argument("--workflow", required=True)
    p_sample.add_argument("--prompts", default=DEFAULT_PROMPTS)
    p_sample.add_argument("--out", required=True)
    p_sample.add_argument("--betas", nargs="+", type=float, default=[0.5])
    p_sample.add_argument("--stage", default="blueprint", choices=["blueprint", "full"])
    p_sample.add_argument("--repeats", type=int, default=1)
    p_sample.add_argument("--limit", type=int)
    p_sample.add_argument("--case-ids", nargs="+")
    p_sample.add_argument("--smoke", action="store_true")
    p_sample.add_argument("--emergency-token-cap", type=int, default=120_000)

    p_doc = sub.add_parser("doctor", help="Check model environment and optionally ping APIs")
    p_doc.add_argument("--ping", action="store_true", help="Send one tiny request to each real API")
    p_doc.add_argument("--max-tokens", type=int, default=24)

    p_gate = sub.add_parser("evidence-gate", help="Decide whether a candidate beats a real baseline")
    p_gate.add_argument("--baseline-summary", required=True)
    p_gate.add_argument("--candidate-summary", required=True)
    p_gate.add_argument("--out")
    p_gate.add_argument("--min-valid-count", type=int, default=5)
    p_gate.add_argument("--max-invalid-count", type=int, default=0)
    p_gate.add_argument("--min-quality-delta", type=float, default=0.0)
    p_gate.add_argument("--max-token-ratio", type=float, default=1.05)

    p_review = sub.add_parser("evidence-review", help="Summarize judge issues into reusable failure families")
    p_review.add_argument("--records", required=True)
    p_review.add_argument("--out")
    p_review.add_argument("--min-case-support", type=int, default=2)
    p_review.add_argument("--include-invalid", action="store_true")

    p_promote = sub.add_parser(
        "promote-workflow",
        help="Promote a candidate workflow only if real evidence gate passes",
    )
    p_promote.add_argument("--baseline-summary", required=True)
    p_promote.add_argument("--candidate-summary", required=True)
    p_promote.add_argument("--candidate-workflow")
    p_promote.add_argument("--active-workflow", default="workflows/search_workflow.py")
    p_promote.add_argument("--history-dir", default="workflows/history")
    p_promote.add_argument("--gate-out")
    p_promote.add_argument("--promotion-out")
    p_promote.add_argument("--dry-run", action="store_true")
    p_promote.add_argument("--min-valid-count", type=int, default=5)
    p_promote.add_argument("--max-invalid-count", type=int, default=0)
    p_promote.add_argument("--min-quality-delta", type=float, default=0.0)
    p_promote.add_argument("--max-token-ratio", type=float, default=1.05)

    p_base = sub.add_parser("run-baselines", help="Evaluate direct and staged baselines")
    p_base.add_argument("--prompts", default=DEFAULT_PROMPTS)
    p_base.add_argument("--rubric", default=DEFAULT_RUBRIC)
    p_base.add_argument("--out", required=True)
    p_base.add_argument("--limit", type=int)
    p_base.add_argument("--emergency-token-cap", type=int, default=120_000)

    p_rejudge = sub.add_parser("rejudge-records", help="Re-evaluate existing generated scripts")
    p_rejudge.add_argument("--records", required=True)
    p_rejudge.add_argument("--prompts", default=DEFAULT_PROMPTS)
    p_rejudge.add_argument("--rubric", default=DEFAULT_RUBRIC)
    p_rejudge.add_argument("--out", required=True)
    p_rejudge.add_argument("--only-invalid", action="store_true")
    p_rejudge.add_argument("--case-ids", nargs="+")
    p_rejudge.add_argument(
        "--force",
        action="store_true",
        help="Ignore existing output checkpoints and rejudge selected records",
    )

    p_long30 = sub.add_parser(
        "long30-run",
        help="Run a 30-episode candidate workflow with same-directory generation, judge, checkpoint, and reflection files",
    )
    p_long30.add_argument("--workflow", required=True)
    p_long30.add_argument("--prompts", required=True)
    p_long30.add_argument("--rubric", default=DEFAULT_RUBRIC)
    p_long30.add_argument("--out", required=True)
    p_long30.add_argument("--betas", nargs="+", type=float, default=[0.5])
    p_long30.add_argument("--repeats", type=int, default=1)
    p_long30.add_argument("--case-ids", nargs="+")
    p_long30.add_argument("--limit", type=int)
    p_long30.add_argument("--emergency-token-cap", type=int, default=320_000)
    p_long30.add_argument(
        "--seed-checkpoint",
        help=(
            "Import matching call checkpoints into a new run. Cached purpose order is validated at replay, "
            "so the first changed workflow call becomes the first real model call."
        ),
    )

    p_long30_preflight = sub.add_parser(
        "long30-checkpoint-preflight",
        help="Replay a seed checkpoint offline and report the first call that would require a live model",
    )
    p_long30_preflight.add_argument("--workflow", required=True)
    p_long30_preflight.add_argument("--prompts", required=True)
    p_long30_preflight.add_argument("--seed-checkpoint", required=True)
    p_long30_preflight.add_argument("--betas", nargs="+", type=float, default=[0.5])
    p_long30_preflight.add_argument("--repeats", type=int, default=1)
    p_long30_preflight.add_argument("--case-ids", nargs="+")
    p_long30_preflight.add_argument("--limit", type=int)
    p_long30_preflight.add_argument("--emergency-token-cap", type=int, default=320_000)

    p_long30_validate = sub.add_parser(
        "long30-validate-run",
        help="Validate that a long30 run directory has generation, judge, checkpoint, and completed reflection artifacts",
    )
    p_long30_validate.add_argument("--out", required=True)

    p_long30_inspect = sub.add_parser(
        "long30-inspect-run",
        help="Inspect a long30 run and write human-readable diagnostics without calling models",
    )
    p_long30_inspect.add_argument("--out", required=True)
    p_long30_inspect.add_argument("--write", action="store_true", help="Write diagnostics.md/html/json into the run directory")
    p_long30_inspect.add_argument("--markdown-out")
    p_long30_inspect.add_argument("--html-out")
    p_long30_inspect.add_argument("--json-out")

    p_long30_dashboard = sub.add_parser(
        "long30-dashboard",
        help="Serve a read-only auto-refreshing dashboard for a long30 run directory",
    )
    p_long30_dashboard.add_argument("--out", required=True)
    p_long30_dashboard.add_argument("--host", default="127.0.0.1")
    p_long30_dashboard.add_argument("--port", type=int, default=8765)
    p_long30_dashboard.add_argument("--refresh-seconds", type=int, default=3)

    p_creator_web = sub.add_parser(
        "creator-web",
        help="Serve the human-facing local ScriptTTS creation studio",
    )
    p_creator_web.add_argument("--host", default="127.0.0.1")
    p_creator_web.add_argument("--port", type=int, default=8787)
    p_creator_web.add_argument(
        "--api-token-env",
        default="SCRIPTTTS_API_TOKEN",
        help="Environment variable containing the HTTP Bearer token; required for non-loopback binding",
    )
    p_creator_web.add_argument("--rate-limit-per-minute", type=int, default=120)
    p_creator_web.add_argument(
        "--runs-root",
        default="runs/creator_web",
        help="Directory for local creator jobs and their normal long30 artifacts",
    )

    p_disc = sub.add_parser("discovery", help="Run discovery archive/evaluation loop")
    p_disc.add_argument("--workflow", default="workflows/candidate_workflow.py")
    p_disc.add_argument("--prompts", default=DEFAULT_PROMPTS)
    p_disc.add_argument("--rubric", default=DEFAULT_RUBRIC)
    p_disc.add_argument("--out", required=True)
    p_disc.add_argument("--smoke-rounds", type=int, default=3)
    p_disc.add_argument("--formal-rounds", type=int, default=5)
    p_disc.add_argument("--emergency-token-cap", type=int, default=120_000)

    p_archive = sub.add_parser("archive-workflow", help="Archive a workflow version")
    p_archive.add_argument("--workflow", default="workflows/candidate_workflow.py")
    p_archive.add_argument("--history-dir", default="workflows/history")
    p_archive.add_argument("--note", default="")
    p_archive.add_argument("--source", default="")

    p_list = sub.add_parser("list-workflows", help="List archived workflow versions")
    p_list.add_argument("--history-dir", default="workflows/history")

    args = parser.parse_args(argv)
    if args.env_file:
        load_env_file(args.env_file)
    progress = not args.no_progress

    if args.command == "doctor":
        return run_doctor(args)

    if args.command == "evidence-gate":
        decision = evidence_gate(
            baseline_summary_path=args.baseline_summary,
            candidate_summary_path=args.candidate_summary,
            min_valid_count=args.min_valid_count,
            max_invalid_count=args.max_invalid_count,
            min_quality_delta=args.min_quality_delta,
            max_token_ratio=args.max_token_ratio,
        )
        if args.out:
            write_gate_decision(decision, args.out)
        print(json.dumps(decision.as_dict(), ensure_ascii=False, indent=2))
        return 0 if decision.passed else 1

    if args.command == "evidence-review":
        review = evidence_review(
            records_path=args.records,
            min_case_support=args.min_case_support,
            include_invalid=args.include_invalid,
        )
        if args.out:
            write_evidence_review(review, args.out)
        print(json.dumps(review, ensure_ascii=False, indent=2))
        return 0

    if args.command == "promote-workflow":
        return run_promote_workflow(args)

    if args.command == "archive-workflow":
        entry = archive_workflow(
            workflow_path=args.workflow,
            history_dir=args.history_dir,
            note=args.note,
            source=args.source,
        )
        print(json.dumps(entry, ensure_ascii=False, indent=2))
        return 0

    if args.command == "list-workflows":
        entries = list_archived_workflows(history_dir=args.history_dir)
        print(json.dumps(entries, ensure_ascii=False, indent=2))
        return 0

    if args.command == "long30-validate-run":
        result = validate_long30_run(args.out)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["passed"] else 1

    if args.command == "long30-inspect-run":
        if args.write or args.markdown_out or args.html_out or args.json_out:
            inspection = write_long30_inspection(
                args.out,
                markdown_path=args.markdown_out,
                html_path=args.html_out,
                json_path=args.json_out,
            )
        else:
            inspection = inspect_long30_run(args.out)
        print(json.dumps(_compact_long30_inspection_payload(inspection.payload), ensure_ascii=False, indent=2))
        return 0

    if args.command == "long30-dashboard":
        serve_long30_dashboard(
            args.out,
            host=args.host,
            port=args.port,
            refresh_seconds=args.refresh_seconds,
        )
        return 0

    if args.command == "creator-web":
        serve_creator_web(
            host=args.host,
            port=args.port,
            runs_root=args.runs_root,
            api_token=os.environ.get(args.api_token_env),
            rate_limit_per_minute=args.rate_limit_per_minute,
        )
        return 0

    if args.command == "long30-checkpoint-preflight":
        cases = load_cases(args.prompts, limit=args.limit)
        if args.case_ids:
            wanted = set(args.case_ids)
            cases = [case for case in cases if case.id in wanted]
        result = preflight_long30_checkpoint(
            workflow_path=args.workflow,
            cases=cases,
            seed_checkpoint_path=args.seed_checkpoint,
            betas=args.betas,
            repeats=args.repeats,
            emergency_token_cap=args.emergency_token_cap,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["compatible"] else 2

    generator, judge = build_clients(mock=args.mock)

    if args.command == "init-rubric":
        if args.from_judge:
            rubric = generate_rubric_with_judge(judge)
            save_rubric(rubric, args.output)
        else:
            rubric = ensure_rubric(args.output)
        print(json.dumps({"rubric": args.output, "dimensions": len(rubric["dimensions"])}, ensure_ascii=False))
        return 0

    if args.command == "eval-workflow":
        rubric = ensure_rubric(args.rubric)
        cases = load_cases(args.prompts, limit=args.limit)
        if args.case_ids:
            wanted = set(args.case_ids)
            cases = [case for case in cases if case.id in wanted]
        if args.smoke:
            cases = select_smoke_cases(cases, 3)
        summary = evaluate_workflow_file(
            workflow_path=args.workflow,
            cases=cases,
            generator_client=generator,
            judge_client=judge,
            rubric=rubric,
            betas=args.betas,
            out_dir=args.out,
            emergency_token_cap=args.emergency_token_cap,
            direct_baseline_tokens=args.direct_baseline_tokens,
            repeats=args.repeats,
            progress=progress,
        )
        print(json.dumps(summary.__dict__, ensure_ascii=False, indent=2))
        return 0

    if args.command == "sample-workflow":
        cases = load_cases(args.prompts, limit=args.limit)
        if args.case_ids:
            wanted = set(args.case_ids)
            cases = [case for case in cases if case.id in wanted]
        if args.smoke:
            cases = select_smoke_cases(cases, 3)
        summary = sample_workflow_file(
            workflow_path=args.workflow,
            cases=cases,
            generator_client=generator,
            betas=args.betas,
            out_dir=args.out,
            stage=args.stage,
            repeats=args.repeats,
            emergency_token_cap=args.emergency_token_cap,
            progress=progress,
        )
        print(json.dumps(summary.__dict__, ensure_ascii=False, indent=2))
        return 0

    if args.command == "run-baselines":
        rubric = ensure_rubric(args.rubric)
        cases = load_cases(args.prompts, limit=args.limit)
        out = Path(args.out)
        direct = evaluate_workflow_file(
            workflow_path="workflows/direct_baseline.py",
            cases=cases,
            generator_client=generator,
            judge_client=judge,
            rubric=rubric,
            betas=[1.0],
            out_dir=out / "direct_baseline",
            emergency_token_cap=args.emergency_token_cap,
            progress=progress,
        )
        staged = evaluate_workflow_file(
            workflow_path="workflows/staged_baseline.py",
            cases=cases,
            generator_client=generator,
            judge_client=judge,
            rubric=rubric,
            betas=[1.0],
            out_dir=out / "staged_baseline",
            emergency_token_cap=args.emergency_token_cap,
            direct_baseline_tokens=direct.production_tokens,
            progress=progress,
        )
        print(
            json.dumps(
                {"direct": direct.__dict__, "staged": staged.__dict__},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if args.command == "rejudge-records":
        rubric = ensure_rubric(args.rubric)
        cases = {case.id: case for case in load_cases(args.prompts)}
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        records = []
        records_path = out / "records.jsonl"
        checkpoint_by_key = {} if args.force else _load_judged_checkpoint(records_path)
        resumed_judge_count = 0
        new_judge_count = 0
        wanted_rejudge = set(args.case_ids or [])
        for line in Path(args.records).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            old = json.loads(line)
            if wanted_rejudge and old.get("case_id") not in wanted_rejudge:
                records.append(old)
                _write_rejudge_outputs(
                    out=out,
                    records_path=records_path,
                    records=records,
                    source_records=args.records,
                    resumed_judge_count=resumed_judge_count,
                    new_judge_count=new_judge_count,
                )
                continue
            if args.only_invalid and old.get("judge_valid_json"):
                records.append(old)
                _write_rejudge_outputs(
                    out=out,
                    records_path=records_path,
                    records=records,
                    source_records=args.records,
                    resumed_judge_count=resumed_judge_count,
                    new_judge_count=new_judge_count,
                )
                continue
            checkpoint = checkpoint_by_key.get(_record_key(old))
            if checkpoint is not None:
                checkpoint["judge_protocol_version"] = JUDGE_PROTOCOL_VERSION
                records.append(checkpoint)
                resumed_judge_count += 1
                _write_rejudge_outputs(
                    out=out,
                    records_path=records_path,
                    records=records,
                    source_records=args.records,
                    resumed_judge_count=resumed_judge_count,
                    new_judge_count=new_judge_count,
                )
                if progress:
                    score = checkpoint.get("judge", {}).get("overall_score")
                    print(
                        f"[rejudge] case={old['case_id']} beta={old.get('beta')} "
                        f"resumed score={score}",
                        file=sys.stderr,
                        flush=True,
                    )
                continue
            case = cases[old["case_id"]]
            if progress:
                print(
                    f"[rejudge] case={old['case_id']} beta={old.get('beta')} judging",
                    file=sys.stderr,
                    flush=True,
                )
            script_text = str(old.get("script") or old.get("artifact") or "")
            judge_result = evaluate_script(
                client=judge,
                rubric=rubric,
                case=case,
                script=script_text,
            )
            new = dict(old)
            new["script"] = script_text
            new["rubric_hash"] = rubric_hash(rubric)
            new["judge_model"] = judge_result.model
            new["judge_usage"] = judge_result.usage.as_dict()
            new["judge"] = judge_result.payload
            new["judge_valid_json"] = judge_result.valid_json
            new["judge_raw_text"] = judge_result.raw_text
            new["judge_protocol_version"] = JUDGE_PROTOCOL_VERSION
            records.append(new)
            new_judge_count += 1
            _write_rejudge_outputs(
                out=out,
                records_path=records_path,
                records=records,
                source_records=args.records,
                resumed_judge_count=resumed_judge_count,
                new_judge_count=new_judge_count,
            )
            if progress:
                print(
                    f"[rejudge] case={old['case_id']} beta={old.get('beta')} "
                    f"score={judge_result.overall_score} valid={judge_result.valid_json} "
                    f"judge_tokens={judge_result.usage.total_tokens}",
                    file=sys.stderr,
                    flush=True,
                )
        summary = _write_rejudge_outputs(
            out=out,
            records_path=records_path,
            records=records,
            source_records=args.records,
            resumed_judge_count=resumed_judge_count,
            new_judge_count=new_judge_count,
        )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    if args.command == "long30-run":
        rubric = ensure_rubric(args.rubric)
        cases = load_cases(args.prompts, limit=args.limit)
        if args.case_ids:
            wanted = set(args.case_ids)
            cases = [case for case in cases if case.id in wanted]
        summary = long30_run_workflow_file(
            workflow_path=args.workflow,
            prompts_path=args.prompts,
            cases=cases,
            generator_client=generator,
            judge_client=judge,
            rubric=rubric,
            betas=args.betas,
            out_dir=args.out,
            emergency_token_cap=args.emergency_token_cap,
            repeats=args.repeats,
            progress=progress,
            seed_checkpoint_path=args.seed_checkpoint,
        )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    if args.command == "discovery":
        rubric = ensure_rubric(args.rubric)
        cases = load_cases(args.prompts)
        manifest = run_discovery(
            workflow_path=args.workflow,
            cases=cases,
            generator_client=generator,
            judge_client=judge,
            rubric=rubric,
            out_dir=args.out,
            smoke_rounds=args.smoke_rounds,
            formal_rounds=args.formal_rounds,
            emergency_token_cap=args.emergency_token_cap,
            progress=progress,
        )
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0

    return 2


def load_env_file(path: str | Path) -> None:
    """Load explicit env-file values into this process.

    Passing --env-file should make that file the source of truth for this run,
    even if the parent shell still has older exported values.
    """
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ[key] = value


def run_promote_workflow(args: argparse.Namespace) -> int:
    decision = evidence_gate(
        baseline_summary_path=args.baseline_summary,
        candidate_summary_path=args.candidate_summary,
        min_valid_count=args.min_valid_count,
        max_invalid_count=args.max_invalid_count,
        min_quality_delta=args.min_quality_delta,
        max_token_ratio=args.max_token_ratio,
    )
    if args.gate_out:
        write_gate_decision(decision, args.gate_out)

    candidate_workflow = (
        Path(args.candidate_workflow)
        if args.candidate_workflow
        else _candidate_workflow_from_summary(args.candidate_summary)
    )
    active_workflow = Path(args.active_workflow)
    result: dict[str, object] = {
        "promoted": False,
        "dry_run": bool(args.dry_run),
        "active_workflow": str(active_workflow),
        "candidate_workflow_path": str(candidate_workflow),
        "gate": decision.as_dict(),
    }

    if not decision.passed:
        result["reason"] = "evidence_gate_failed"
        _write_promotion_result(result, args.promotion_out)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    if not candidate_workflow.exists():
        result["reason"] = "candidate_workflow_missing"
        _write_promotion_result(result, args.promotion_out)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2

    if args.dry_run:
        result["reason"] = "dry_run"
        _write_promotion_result(result, args.promotion_out)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    before_entry = archive_workflow(
        workflow_path=active_workflow,
        history_dir=args.history_dir,
        source="pre_evidence_promotion_backup",
        note=(
            "active workflow before gated promotion; "
            f"candidate_summary={args.candidate_summary}"
        ),
    )
    active_workflow.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(candidate_workflow, active_workflow)
    after_entry = archive_workflow(
        workflow_path=active_workflow,
        history_dir=args.history_dir,
        source="evidence_gate_promoted",
        note=(
            "promoted only after evidence gate passed; "
            f"baseline_summary={args.baseline_summary}; "
            f"candidate_summary={args.candidate_summary}"
        ),
    )
    result.update(
        {
            "promoted": True,
            "reason": "evidence_gate_passed",
            "archived_before": before_entry,
            "archived_after": after_entry,
        }
    )
    _write_promotion_result(result, args.promotion_out)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def _candidate_workflow_from_summary(summary_path: str | Path) -> Path:
    summary = load_summary(summary_path)
    value = summary.get("workflow_snapshot") or summary.get("workflow_path")
    if not value:
        raise RuntimeError(
            "Candidate workflow path not provided and summary has no workflow_snapshot/workflow_path"
        )
    return Path(str(value))


def _write_promotion_result(result: dict[str, object], path: str | None) -> None:
    if not path:
        return
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _write_rejudge_outputs(
    *,
    out: Path,
    records_path: Path,
    records: list[dict],
    source_records: str,
    resumed_judge_count: int = 0,
    new_judge_count: int = 0,
) -> dict:
    with records_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    _write_readable_exports(out_dir=out, records=records)
    summary = _rejudge_summary(
        records=records,
        source_records=source_records,
        records_path=records_path,
        judge_results_path=out / "judge_results.json",
        resumed_judge_count=resumed_judge_count,
        new_judge_count=new_judge_count,
    )
    (out / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return summary


def _rejudge_summary(
    *,
    records: list[dict],
    source_records: str,
    records_path: Path,
    judge_results_path: Path,
    resumed_judge_count: int = 0,
    new_judge_count: int = 0,
) -> dict:
    judged_records = [record for record in records if isinstance(record.get("judge"), dict)]
    scores = [float(record["judge"]["overall_score"]) for record in judged_records]
    valid_scores = [
        float(record["judge"]["overall_score"])
        for record in judged_records
        if record.get("judge_valid_json")
    ]
    return {
        "source_records": source_records,
        "record_count": len(records),
        "judged_record_count": len(judged_records),
        "new_judge_count": new_judge_count,
        "resumed_judge_count": resumed_judge_count,
        "mean_quality": sum(scores) / len(scores) if scores else 0.0,
        "mean_quality_valid_judges": (
            sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
        ),
        "valid_judge_count": len(valid_scores),
        "invalid_judge_count": len(judged_records) - len(valid_scores),
        "judge_protocol_version": JUDGE_PROTOCOL_VERSION,
        "production_tokens": sum(
            int(record.get("production_usage", {}).get("total_tokens", 0))
            for record in records
        ),
        "judge_tokens": sum(
            int(record.get("judge_usage", {}).get("total_tokens", 0))
            for record in records
        ),
        "records_path": str(records_path),
        "judge_results_path": str(judge_results_path),
    }


def _compact_long30_inspection_payload(payload: dict) -> dict:
    calls = payload.get("llm_calls") if isinstance(payload.get("llm_calls"), list) else []
    keys = [
        "out_dir",
        "workflow_name",
        "case_id",
        "score",
        "production_tokens",
        "judge_tokens",
        "llm_call_count",
        "stage_event_count",
        "record_count",
        "flags",
        "recommendations",
        "plan_anchor_summary",
        "semantic_ledger",
        "prompt_visibility",
        "stage_cards",
        "batch_chains",
        "empty_ledger_fields",
    ]
    compact = {key: payload.get(key) for key in keys}
    if isinstance(compact.get("stage_cards"), list):
        compact["stage_cards"] = [
            {
                "stage": item.get("stage"),
                "title": item.get("title"),
                "status": item.get("status"),
                "event_count": item.get("event_count"),
                "llm_call_count": item.get("llm_call_count"),
                "total_tokens": item.get("total_tokens"),
                "prompt_saved_count": item.get("prompt_saved_count"),
                "prompt_missing_count": item.get("prompt_missing_count"),
                "flags": item.get("flags"),
                "latest_event": item.get("latest_event"),
                "details": item.get("details"),
            }
            for item in compact["stage_cards"]
        ]
    if isinstance(compact.get("batch_chains"), list):
        compact["batch_chains"] = [
            {
                "batch": item.get("batch"),
                "batch_review_path": item.get("batch_review_path"),
                "status": item.get("status"),
                "warnings": item.get("warnings"),
                "llm_call_count": item.get("llm_call_count"),
                "total_tokens": item.get("total_tokens"),
                "prompt_saved_count": item.get("prompt_saved_count"),
                "prompt_missing_count": item.get("prompt_missing_count"),
                "plan_anchor_max": item.get("plan_anchor_max"),
                "verifier_statuses": item.get("verifier_statuses"),
                "repair_statuses": item.get("repair_statuses"),
                "latest_event": item.get("latest_event"),
            }
            for item in compact["batch_chains"][:40]
        ]
    compact["llm_calls"] = [
        {
            "call_index": item.get("call_index"),
            "stage_category": item.get("stage_category"),
            "purpose": item.get("purpose"),
            "total_tokens": item.get("total_tokens"),
            "completion_chars": item.get("completion_chars"),
            "text_chars": item.get("text_chars"),
            "prompt_available": item.get("prompt_available"),
            "prompt_chars": item.get("prompt_chars"),
            "stage_output_path": item.get("stage_output_path"),
        }
        for item in calls
    ]
    return compact


def _load_judged_checkpoint(records_path: Path) -> dict[str, dict]:
    if not records_path.exists():
        return {}
    output: dict[str, dict] = {}
    for line in records_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if isinstance(record.get("judge"), dict):
            output[_record_key(record)] = record
    return output


def _record_key(record: dict) -> str:
    parts = [
        record.get("workflow_name", ""),
        record.get("case_id", ""),
        record.get("beta", ""),
        record.get("sample_index", ""),
        record.get("stage", ""),
    ]
    return "|".join(str(part) for part in parts)


def run_doctor(args: argparse.Namespace) -> int:
    prefixes = ["GEN", "JUDGE"]
    report: dict[str, object] = {"env": {}, "ping": {}}
    missing: list[str] = []
    for prefix in prefixes:
        prefix_report = {}
        for suffix in ["BASE_URL", "API_KEY", "MODEL"]:
            key = f"{prefix}_{suffix}"
            value = os.environ.get(key)
            prefix_report[suffix.lower()] = {
                "present": bool(value),
                "length": len(value or ""),
            }
            if not value:
                missing.append(key)
        report["env"][prefix] = prefix_report

    if missing:
        report["status"] = "missing_env"
        report["missing"] = missing
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1

    clients = {
        "GEN": OpenAICompatibleClient.from_env("GEN"),
        "JUDGE": OpenAICompatibleClient.from_env("JUDGE"),
    }
    report["client_config"] = {
        name: client.safe_config() for name, client in clients.items()
    }
    if args.ping:
        for name, client in clients.items():
            try:
                response = client.complete(
                    [
                        {"role": "system", "content": "只回答OK。"},
                        {"role": "user", "content": "连通性测试。"},
                    ],
                    temperature=0,
                    max_tokens=args.max_tokens,
                )
                report["ping"][name] = {
                    "ok": True,
                    "model": response.model,
                    "usage": response.usage.as_dict(),
                    "text_preview": response.text[:80],
                }
            except Exception as exc:
                report["ping"][name] = {"ok": False, "error": str(exc)}
    report["status"] = "ok"
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
