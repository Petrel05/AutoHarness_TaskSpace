from __future__ import annotations

import json
from pathlib import Path
import shutil
import time
from typing import Any

from .cases import ScriptCase, select_smoke_cases
from .clients import BaseLLMClient
from .evaluation import EvaluationSummary, evaluate_workflow_file


def run_discovery(
    *,
    workflow_path: str | Path,
    cases: list[ScriptCase],
    generator_client: BaseLLMClient,
    judge_client: BaseLLMClient,
    rubric: dict[str, Any],
    out_dir: str | Path,
    smoke_rounds: int = 3,
    formal_rounds: int = 5,
    smoke_betas: list[float] | None = None,
    formal_betas: list[float] | None = None,
    emergency_token_cap: int = 120_000,
    progress: bool = True,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    smoke_betas = smoke_betas or [0.5, 1.0]
    formal_betas = formal_betas or [0.5, 1.0, 1.5]
    smoke_cases = select_smoke_cases(cases, 3)

    manifest: dict[str, Any] = {
        "workflow_path": str(workflow_path),
        "smoke_rounds": smoke_rounds,
        "formal_rounds": formal_rounds,
        "rounds": [],
        "note": (
            "This runner evaluates and archives candidate workflows. "
            "Codex should inspect each round and edit the workflow file before the next run "
            "when doing interactive discovery."
        ),
    }

    round_index = 0
    for phase, rounds, phase_cases, betas in [
        ("smoke", smoke_rounds, smoke_cases, smoke_betas),
        ("formal", formal_rounds, cases, formal_betas),
    ]:
        direct_baseline_tokens = _evaluate_phase_direct_baseline(
            phase=phase,
            cases=phase_cases,
            generator_client=generator_client,
            judge_client=judge_client,
            rubric=rubric,
            out_dir=out_dir,
            emergency_token_cap=emergency_token_cap,
            beta_multiplier=len(betas),
            progress=progress,
        )
        for _ in range(rounds):
            round_index += 1
            round_dir = out_dir / f"round_{round_index:02d}_{phase}"
            summary = evaluate_workflow_file(
                workflow_path=workflow_path,
                cases=phase_cases,
                generator_client=generator_client,
                judge_client=judge_client,
                rubric=rubric,
                betas=betas,
                out_dir=round_dir,
                emergency_token_cap=emergency_token_cap,
                direct_baseline_tokens=direct_baseline_tokens,
                progress=progress,
            )
            manifest["rounds"].append(_summary_as_dict(round_index, phase, summary))
            _write_codex_brief(
                out_dir=round_dir,
                phase=phase,
                round_index=round_index,
                summary=summary,
                workflow_path=workflow_path,
            )

    manifest_path = out_dir / "discovery_manifest.json"
    with manifest_path.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    shutil.copyfile(workflow_path, out_dir / "latest_candidate_workflow.py")
    return manifest


def _evaluate_phase_direct_baseline(
    *,
    phase: str,
    cases: list[ScriptCase],
    generator_client: BaseLLMClient,
    judge_client: BaseLLMClient,
    rubric: dict[str, Any],
    out_dir: Path,
    emergency_token_cap: int,
    beta_multiplier: int,
    progress: bool,
) -> int:
    reference_dir = out_dir / f"reference_direct_baseline_{phase}"
    summary_path = reference_dir / "summary.json"
    if summary_path.exists():
        with summary_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        return int(payload["production_tokens"]) * max(1, beta_multiplier)
    summary = evaluate_workflow_file(
        workflow_path="workflows/direct_baseline.py",
        cases=cases,
        generator_client=generator_client,
        judge_client=judge_client,
        rubric=rubric,
        betas=[1.0],
        out_dir=reference_dir,
        emergency_token_cap=emergency_token_cap,
        progress=progress,
    )
    return summary.production_tokens * max(1, beta_multiplier)


def _summary_as_dict(
    round_index: int,
    phase: str,
    summary: EvaluationSummary,
) -> dict[str, Any]:
    return {
        "round": round_index,
        "phase": phase,
        "workflow_name": summary.workflow_name,
        "betas": summary.betas,
        "case_count": summary.case_count,
        "mean_quality": summary.mean_quality,
        "production_tokens": summary.production_tokens,
        "judge_tokens": summary.judge_tokens,
        "utility": summary.utility,
        "records_path": summary.records_path,
        "summary_path": summary.summary_path,
    }


def _write_codex_brief(
    *,
    out_dir: Path,
    phase: str,
    round_index: int,
    summary: EvaluationSummary,
    workflow_path: str | Path,
) -> None:
    brief = (
        f"# Codex Optimizer Brief\n\n"
        f"- Round: {round_index}\n"
        f"- Phase: {phase}\n"
        f"- Workflow file to edit: `{workflow_path}`\n"
        f"- Summary: `{summary.summary_path}`\n"
        f"- Records: `{summary.records_path}`\n"
        f"- Mean quality: {summary.mean_quality:.2f}\n"
        f"- Production tokens: {summary.production_tokens}\n"
        f"- Judge tokens: {summary.judge_tokens}\n"
        f"- Utility: {summary.utility:.2f}\n\n"
        "## Optimizer Instructions\n"
        "Inspect the records and trace. Improve the workflow while keeping the stable "
        "`run(case, llm, beta, ctx)` interface. Do not modify evaluator code, rubric, "
        "prompt data, baseline outputs, or history. Keep `beta` as the only budget knob. "
        "Prefer quality improvements first, then reduce production tokens when quality is similar.\n\n"
        f"Generated at {time.strftime('%Y-%m-%dT%H:%M:%S%z')}.\n"
    )
    with (out_dir / "codex_next_brief.md").open("w", encoding="utf-8") as handle:
        handle.write(brief)
