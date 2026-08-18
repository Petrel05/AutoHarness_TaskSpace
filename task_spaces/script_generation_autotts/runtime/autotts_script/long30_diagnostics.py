from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from html import escape
import json
from pathlib import Path
import re
from typing import Any


@dataclass
class Long30Inspection:
    payload: dict[str, Any]
    markdown: str
    html: str


def inspect_long30_run(out_dir: str | Path) -> Long30Inspection:
    """Build a visibility-first diagnostic report for one long30 run directory."""

    out = Path(out_dir)
    summary = _read_json(out / "summary.json", default={})
    records = _read_jsonl(out / "records.jsonl")
    checkpoints = _read_jsonl(out / "llm_checkpoint.jsonl")
    stage_events = _read_jsonl(out / "stage_events.jsonl")
    record = records[0] if records else {}
    case_ids = [str(item.get("case_id") or "") for item in records if str(item.get("case_id") or "")]
    record_trace = record.get("trace") if isinstance(record.get("trace"), list) else []
    trace = stage_events or record_trace
    workflow_metadata = record.get("workflow_metadata") or {}
    final_ledger: dict[str, Any] = {}
    empty_ledger_fields: list[str] = []
    for item in records:
        case_id = str(item.get("case_id") or "unknown")
        metadata = item.get("workflow_metadata") if isinstance(item.get("workflow_metadata"), dict) else {}
        ledger = metadata.get("final_continuity_ledger") if isinstance(metadata.get("final_continuity_ledger"), dict) else {}
        for key, value in ledger.items():
            final_ledger[f"{case_id}:{key}"] = value
            if _is_empty_ledger_value(value):
                empty_ledger_fields.append(f"{case_id}:{key}")

    final_surface_reasons = _final_surface_reasons(record, trace)
    plan_anchor_rows = [
        {
            "episode": item.get("episode"),
            "plan_anchors": int(item.get("plan_anchors") or 0),
            "zh_chars": int(item.get("zh_chars") or 0),
        }
        for item in trace
        if item.get("event") == "episode_batch_rollout"
    ]
    zero_plan_episodes = [
        row["episode"] for row in plan_anchor_rows if row["plan_anchors"] <= 0
    ]
    retry_done = [item for item in trace if item.get("event") == "episode_batch_integrity_retry_done"]
    retry_skips = [
        item for item in trace if item.get("event") == "semantic_ledger_delta_skipped" and item.get("source") == "retry"
    ]
    semantic_skips = [item for item in trace if item.get("event") == "semantic_ledger_delta_skipped"]
    invalid_json = [item for item in trace if "invalid_json" in str(item.get("event") or "")]
    rejected_repairs = [
        item
        for item in trace
        if str(item.get("event") or "").endswith("_done") and item.get("accepted") is False
    ]
    final_verifier = _last_event(trace, "search_final_verifier")
    repair_triage = _last_event(trace, "repair_triage") or _last_event(trace, "pre_targeted_repair_triage")
    judge = record.get("judge") or {}
    judge_issues = []
    for item in records:
        payload_judge = item.get("judge") if isinstance(item.get("judge"), dict) else {}
        for issue in payload_judge.get("issues") if isinstance(payload_judge.get("issues"), list) else []:
            if isinstance(issue, dict):
                judge_issues.append({**issue, "case_id": item.get("case_id")})
    calls_by_purpose = _checkpoint_call_table(checkpoints, stage_outputs_dir=out / "stage_outputs")
    prompt_visibility = _prompt_visibility_summary(calls_by_purpose)
    event_counts = Counter(str(item.get("event") or "unknown") for item in trace)
    stage_timeline = _stage_timeline(trace)
    active_llm_calls = _active_llm_calls(trace)
    empty_ledger_fields = sorted(set(empty_ledger_fields))

    flags = _diagnostic_flags(
        summary=summary,
        final_surface_reasons=final_surface_reasons,
        plan_anchor_rows=plan_anchor_rows,
        zero_plan_episodes=zero_plan_episodes,
        semantic_skips=semantic_skips,
        retry_done=retry_done,
        retry_skips=retry_skips,
        invalid_json=invalid_json,
        rejected_repairs=rejected_repairs,
        empty_ledger_fields=empty_ledger_fields,
        prompt_visibility=prompt_visibility,
    )
    recommendations = _recommendations(flags)
    stage_cards = _stage_cards(
        trace=trace,
        calls=calls_by_purpose,
        flags=flags,
        judge=judge,
        judge_issues=judge_issues,
    )
    batch_chains = _batch_chains(trace=trace, calls=calls_by_purpose)
    mechanism_audit = _mechanism_audit(
        flags=flags,
        plan_anchor_rows=plan_anchor_rows,
        zero_plan_episodes=zero_plan_episodes,
        prompt_visibility=prompt_visibility,
        calls=calls_by_purpose,
        final_ledger=final_ledger,
        empty_ledger_fields=empty_ledger_fields,
        semantic_skips=semantic_skips,
        retry_done=retry_done,
        retry_skips=retry_skips,
        invalid_json=invalid_json,
        rejected_repairs=rejected_repairs,
        stage_cards=stage_cards,
        batch_chains=batch_chains,
        production_tokens=int(summary.get("production_tokens") or 0),
    )

    payload: dict[str, Any] = {
        "out_dir": str(out),
        "workflow_name": summary.get("workflow_name") or record.get("workflow_name"),
        "case_id": (
            case_ids[0]
            if len(case_ids) == 1
            else f"{len(case_ids)} cases"
            if case_ids
            else (summary.get("case_ids") or [None])[0]
        ),
        "case_ids": case_ids or list(summary.get("case_ids") or []),
        "score": judge.get("overall_score") or summary.get("mean_quality"),
        "valid_judge_count": summary.get("valid_judge_count"),
        "invalid_judge_count": summary.get("invalid_judge_count"),
        "production_tokens": summary.get("production_tokens") or _usage_total(record, "production_usage"),
        "judge_tokens": summary.get("judge_tokens") or _usage_total(record, "judge_usage"),
        "llm_call_count": len(checkpoints),
        "stage_event_count": len(stage_events),
        "record_count": len(records),
        "flags": flags,
        "recommendations": recommendations,
        "judge_issues": judge_issues,
        "final_surface_reasons": final_surface_reasons,
        "repair_triage": repair_triage,
        "plan_anchor_summary": {
            "episode_count": len(plan_anchor_rows),
            "zero_plan_anchor_count": len(zero_plan_episodes),
            "zero_plan_anchor_episodes": zero_plan_episodes,
        },
        "semantic_ledger": {
            "skip_count": len(semantic_skips),
            "retry_skip_count": len(retry_skips),
            "invalid_json_count": len(invalid_json),
            "rejected_repair_count": len(rejected_repairs),
        },
        "prompt_visibility": prompt_visibility,
        "empty_ledger_fields": empty_ledger_fields,
        "event_counts": dict(event_counts),
        "mechanism_audit": mechanism_audit,
        "stage_cards": stage_cards,
        "batch_chains": batch_chains,
        "stage_timeline": stage_timeline,
        "active_llm_calls": active_llm_calls,
        "llm_calls": calls_by_purpose,
        "final_verifier": final_verifier,
    }
    markdown = render_long30_inspection_markdown(payload)
    html = render_long30_inspection_html(payload, markdown)
    return Long30Inspection(payload=payload, markdown=markdown, html=html)


def write_long30_inspection(
    out_dir: str | Path,
    *,
    markdown_path: str | Path | None = None,
    html_path: str | Path | None = None,
    json_path: str | Path | None = None,
) -> Long30Inspection:
    out = Path(out_dir)
    _write_stage_output_exports_from_checkpoints(out)
    inspection = inspect_long30_run(out)
    _write_batch_review_exports(out, inspection.payload)
    _write_review_index_exports(out, inspection.payload)
    _write_live_monitor_export(out)
    md = Path(markdown_path) if markdown_path else out / "diagnostics.md"
    html = Path(html_path) if html_path else out / "diagnostics.html"
    js = Path(json_path) if json_path else out / "diagnostics.json"
    md.write_text(inspection.markdown, encoding="utf-8")
    html.write_text(inspection.html, encoding="utf-8")
    js.write_text(json.dumps(inspection.payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return inspection


def render_long30_batch_review_markdown(out_dir: str | Path, filename: str) -> str:
    inspection = inspect_long30_run(out_dir)
    wanted = Path(filename).name
    for chain in inspection.payload.get("batch_chains") or []:
        if Path(str(chain.get("batch_review_path") or "")).name == wanted:
            return _render_batch_review_markdown(inspection.payload, chain)
    raise FileNotFoundError(wanted)


def render_long30_review_index_markdown(payload: dict[str, Any]) -> str:
    flags = payload.get("flags") or []
    recommendations = payload.get("recommendations") or []
    prompt_visibility = payload.get("prompt_visibility") or {}
    stage_cards = payload.get("stage_cards") or []
    batch_chains = payload.get("batch_chains") or []
    mechanism_audit = payload.get("mechanism_audit") or []
    calls = payload.get("llm_calls") or []
    first_steps = _review_first_steps(payload)

    lines = [
        "# Long30 Review Index",
        "",
        f"- Run: `{payload.get('out_dir')}`",
        f"- Workflow: `{payload.get('workflow_name')}`",
        f"- Case: `{payload.get('case_id')}`",
        f"- Score: `{payload.get('score')}`",
        f"- Production tokens: `{payload.get('production_tokens')}`",
        f"- Judge tokens: `{payload.get('judge_tokens')}`",
        f"- LLM calls: `{payload.get('llm_call_count')}`",
        "",
        "## Open",
        "- [Live Monitor](live.html)",
        "- [Dashboard](diagnostics.html)",
        "- [Diagnostics Markdown](diagnostics.md)",
        "- [Diagnostics JSON](diagnostics.json)",
        "- [Stage Events](stage_events.jsonl)",
        "- [LLM Checkpoints](llm_checkpoint.jsonl)",
        "- [Stage Outputs](stage_outputs/)",
        "- [Batch Reviews](batch_reviews/)",
        "",
        "## Where To Look First",
    ]
    if first_steps:
        lines.extend(f"- {item}" for item in first_steps)
    else:
        lines.append("- No priority review route was inferred from current flags.")

    lines.extend(["", "## High Signal Flags"])
    if flags:
        lines.extend(f"- `{flag}`" for flag in flags)
    else:
        lines.append("- No high-signal diagnostic flags.")

    lines.extend(["", "## Mechanism Audit"])
    lines.extend(_mechanism_audit_markdown(mechanism_audit))

    lines.extend(["", "## Prompt Visibility"])
    lines.append(
        f"- Saved prompts: `{prompt_visibility.get('saved_prompt_count', 0)}` / "
        f"`{prompt_visibility.get('call_count', 0)}`"
    )
    lines.append(f"- Missing prompt calls: `{prompt_visibility.get('missing_prompt_calls', [])}`")

    lines.extend(["", "## Stage Cards"])
    if stage_cards:
        lines.append("| Stage | Status | Calls | Tokens | Prompt | Flags |")
        lines.append("|---|---|---:|---:|---|---|")
        for card in stage_cards:
            prompt = f"{card.get('prompt_saved_count', 0)}/{card.get('llm_call_count', 0)}"
            flags_text = ", ".join(str(item) for item in (card.get("flags") or []))
            lines.append(
                f"| {card.get('title')} | `{card.get('status')}` | "
                f"{card.get('llm_call_count', 0)} | {card.get('total_tokens', 0)} | "
                f"`{prompt}` | `{flags_text}` |"
            )
    else:
        lines.append("- No stage cards available yet.")

    lines.extend(["", "## Batch Chains"])
    if batch_chains:
        lines.append("| Case | Batch | Status | Review | Calls | Prompt | Plan anchors | Warnings |")
        lines.append("|---|---|---|---|---:|---|---:|---|")
        for chain in batch_chains:
            review_path = str(chain.get("batch_review_path") or "")
            review_link = f"[{Path(review_path).name}]({review_path})" if review_path else ""
            prompt = f"{chain.get('prompt_saved_count', 0)}/{chain.get('llm_call_count', 0)}"
            warnings = ", ".join(str(item) for item in (chain.get("warnings") or []))
            plan_anchor = chain.get("plan_anchor_max")
            lines.append(
                f"| {chain.get('case_id')} | {chain.get('batch')} | `{chain.get('status')}` | {review_link} | "
                f"{chain.get('llm_call_count', 0)} | `{prompt}` | "
                f"{'' if plan_anchor is None else plan_anchor} | `{warnings}` |"
            )
    else:
        lines.append("- No batch chains detected yet.")

    lines.extend(["", "## Stage Outputs"])
    output_links = [
        (
            Path(str(call.get("stage_output_path"))).name,
            str(call.get("stage_output_path") or ""),
            call,
        )
        for call in calls
        if call.get("stage_output_path")
    ]
    if output_links:
        for filename, path, call in output_links[:60]:
            href = f"stage_outputs/{filename}"
            lines.append(
                f"- [#{call.get('call_index')} {call.get('stage_category')} "
                f"{call.get('purpose')}]({href})"
            )
    else:
        lines.append("- No stage output exports detected yet.")

    lines.extend(["", "## Recommendations"])
    if recommendations:
        lines.extend(f"- {item}" for item in recommendations)
    else:
        lines.append("- No automatic recommendation.")
    lines.append("")
    return "\n".join(lines)


def render_long30_review_index_html(payload: dict[str, Any], markdown: str | None = None) -> str:
    flags = payload.get("flags") or []
    stage_cards = payload.get("stage_cards") or []
    batch_chains = payload.get("batch_chains") or []
    mechanism_audit = payload.get("mechanism_audit") or []
    calls = payload.get("llm_calls") or []
    first_steps = _review_first_steps(payload)
    prompt_visibility = payload.get("prompt_visibility") or {}
    markdown = markdown if markdown is not None else render_long30_review_index_markdown(payload)
    first_step_items = "\n".join(f"<li>{escape(str(item))}</li>" for item in first_steps) or "<li>No priority review route was inferred.</li>"
    flag_items = "\n".join(f"<li><code>{escape(str(flag))}</code></li>" for flag in flags) or "<li>No high-signal flags.</li>"
    stage_rows = _review_stage_rows_html(stage_cards)
    batch_rows = _review_batch_rows_html(batch_chains)
    mechanism_rows = _mechanism_audit_html(mechanism_audit)
    output_items = _review_stage_output_items_html(calls)
    saved_prompts = int(prompt_visibility.get("saved_prompt_count") or 0)
    call_count = int(prompt_visibility.get("call_count") or 0)
    prompt_percent = int(round((saved_prompts / call_count) * 100)) if call_count else 0
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>Long30 Review Index</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 0; line-height: 1.55; color: #202124; background: #f8fafc; }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 28px; }}
    header {{ background: #ffffff; border-bottom: 1px solid #d8dee4; padding: 28px; }}
    section.panel {{ background: #ffffff; border: 1px solid #d8dee4; border-radius: 8px; padding: 18px; margin: 16px 0; }}
    h1, h2 {{ margin: 0 0 12px; }}
    code {{ background: #eef2f7; padding: 1px 4px; border-radius: 4px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ border-bottom: 1px solid #e5e7eb; padding: 8px; text-align: left; vertical-align: top; }}
    th {{ color: #57606a; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 18px 0; }}
    .card {{ border: 1px solid #d8dee4; border-radius: 8px; padding: 12px; background: #ffffff; }}
    .card span {{ display: block; color: #57606a; font-size: 13px; }}
    .card strong {{ display: block; font-size: 22px; margin-top: 4px; }}
    .progress {{ height: 12px; background: #e5e7eb; border-radius: 999px; overflow: hidden; }}
    .bar {{ height: 100%; background: #2563eb; width: {prompt_percent}%; }}
    .status-fail {{ color: #9f1239; font-weight: 700; }}
    .status-warn {{ color: #a16207; font-weight: 700; }}
    .status-active {{ color: #1d4ed8; font-weight: 700; }}
    .status-ok {{ color: #166534; font-weight: 700; }}
    .ok {{ color: #166534; font-weight: 700; }}
    .bad {{ color: #9f1239; font-weight: 700; }}
    .warn {{ color: #a16207; font-weight: 700; }}
    .link-grid {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .link-grid a {{ border: 1px solid #d8dee4; border-radius: 8px; padding: 8px 10px; background: #ffffff; text-decoration: none; color: #1f2937; }}
    pre {{ white-space: pre-wrap; border: 1px solid #d8dee4; border-radius: 8px; padding: 16px; overflow: auto; background: #fbfbfb; max-height: 520px; }}
  </style>
</head>
<body>
  <header>
    <h1>Long30 Review Index</h1>
    <p><strong>Run:</strong> <code>{escape(str(payload.get("out_dir")))}</code></p>
    <p><strong>Workflow:</strong> <code>{escape(str(payload.get("workflow_name")))}</code></p>
    <p><strong>Case:</strong> <code>{escape(str(payload.get("case_id")))}</code></p>
  </header>
  <main>
    <div class="cards">
      <section class="card"><span>Score</span><strong>{escape(str(payload.get("score")))}</strong></section>
      <section class="card"><span>Production tokens</span><strong>{escape(str(payload.get("production_tokens")))}</strong></section>
      <section class="card"><span>Judge tokens</span><strong>{escape(str(payload.get("judge_tokens")))}</strong></section>
      <section class="card"><span>LLM calls</span><strong>{escape(str(payload.get("llm_call_count")))}</strong></section>
    </div>
    <section class="panel">
      <h2>Open</h2>
      <div class="link-grid">
        <a href="live.html">Live Monitor</a>
        <a href="diagnostics.html">Dashboard</a>
        <a href="diagnostics.md">Diagnostics Markdown</a>
        <a href="diagnostics.json">Diagnostics JSON</a>
        <a href="stage_events.jsonl">Stage Events</a>
        <a href="llm_checkpoint.jsonl">LLM Checkpoints</a>
        <a href="stage_outputs/">Stage Outputs</a>
        <a href="batch_reviews/">Batch Reviews</a>
      </div>
    </section>
    <section class="panel">
      <h2>Where To Look First</h2>
      <ul>{first_step_items}</ul>
    </section>
    <section class="panel">
      <h2>High Signal Flags</h2>
      <ul>{flag_items}</ul>
    </section>
    <section class="panel">
      <h2>Mechanism Audit</h2>
      <p>Each mechanism must be populated, passed forward, and verified before it can be treated as active.</p>
      {mechanism_rows}
    </section>
    <section class="panel">
      <h2>Prompt Visibility</h2>
      <p>{saved_prompts} / {call_count} completed LLM calls have saved prompts.</p>
      <div class="progress"><div class="bar"></div></div>
      <p>Missing prompt calls: <code>{escape(str(prompt_visibility.get("missing_prompt_calls", [])))}</code></p>
    </section>
    <section class="panel">
      <h2>Stage Cards</h2>
      <table><thead><tr><th>Stage</th><th>Status</th><th>Calls</th><th>Tokens</th><th>Prompt</th><th>Flags</th></tr></thead><tbody>{stage_rows}</tbody></table>
    </section>
    <section class="panel">
      <h2>Batch Chains</h2>
      <table><thead><tr><th>Case</th><th>Batch</th><th>Status</th><th>Review</th><th>Calls</th><th>Prompt</th><th>Plan anchors</th><th>Warnings</th></tr></thead><tbody>{batch_rows}</tbody></table>
    </section>
    <section class="panel">
      <h2>Stage Outputs</h2>
      <ul>{output_items}</ul>
    </section>
    <section class="panel">
      <h2>Markdown Copy</h2>
      <pre>{escape(markdown)}</pre>
    </section>
  </main>
</body>
</html>
"""


def render_long30_inspection_markdown(payload: dict[str, Any]) -> str:
    flags = payload.get("flags") or []
    recommendations = payload.get("recommendations") or []
    judge_issues = payload.get("judge_issues") or []
    final_reasons = payload.get("final_surface_reasons") or []
    calls = payload.get("llm_calls") or []
    active_calls = payload.get("active_llm_calls") or []
    stage_timeline = payload.get("stage_timeline") or []
    empty_ledger_fields = payload.get("empty_ledger_fields") or []
    semantic = payload.get("semantic_ledger") or {}
    plan = payload.get("plan_anchor_summary") or {}
    prompt_visibility = payload.get("prompt_visibility") or {}
    stage_cards = payload.get("stage_cards") or []
    batch_chains = payload.get("batch_chains") or []
    mechanism_audit = payload.get("mechanism_audit") or []

    lines = [
        "# Long30 Run Diagnostics",
        "",
        f"- Run: `{payload.get('out_dir')}`",
        f"- Workflow: `{payload.get('workflow_name')}`",
        f"- Case: `{payload.get('case_id')}`",
        f"- Score: `{payload.get('score')}`",
        f"- Production tokens: `{payload.get('production_tokens')}`",
        f"- Judge tokens: `{payload.get('judge_tokens')}`",
        f"- LLM calls: `{payload.get('llm_call_count')}`",
        f"- Stage events: `{payload.get('stage_event_count')}`",
        "",
        "## High Signal Flags",
    ]
    if flags:
        lines.extend(f"- `{flag}`" for flag in flags)
    else:
        lines.append("- No high-signal diagnostic flags.")
    lines.extend(["", "## Recommendations"])
    if recommendations:
        lines.extend(f"- {item}" for item in recommendations)
    else:
        lines.append("- No automatic recommendation.")
    lines.extend(["", "## Mechanism Audit"])
    lines.extend(_mechanism_audit_markdown(mechanism_audit))
    lines.extend(["", "## Stage Cards"])
    if stage_cards:
        lines.append("| Stage | Status | Calls | Tokens | Prompt | Latest | Flags |")
        lines.append("|---|---|---:|---:|---|---|---|")
        for card in stage_cards:
            prompt = f"{card.get('prompt_saved_count', 0)}/{card.get('llm_call_count', 0)}"
            flags_text = ", ".join(str(item) for item in (card.get("flags") or []))
            latest = card.get("latest_event") or {}
            latest_text = str(latest.get("event") or "")
            lines.append(
                f"| {card.get('title')} | `{card.get('status')}` | "
                f"{card.get('llm_call_count', 0)} | {card.get('total_tokens', 0)} | "
                f"`{prompt}` | `{latest_text}` | `{flags_text}` |"
            )
    else:
        lines.append("- No stage cards available yet.")
    lines.extend(["", "## Batch Chains"])
    if batch_chains:
        lines.append("| Case | Batch | Status | Calls | Tokens | Prompt | Plan anchors | Verifier | Repair | Warnings |")
        lines.append("|---|---|---|---:|---:|---|---:|---|---|---|")
        for chain in batch_chains:
            prompt = f"{chain.get('prompt_saved_count', 0)}/{chain.get('llm_call_count', 0)}"
            warnings = ", ".join(str(item) for item in (chain.get("warnings") or []))
            verifier = ", ".join(str(item) for item in (chain.get("verifier_statuses") or []))
            repair = ", ".join(str(item) for item in (chain.get("repair_statuses") or []))
            plan_anchor = chain.get("plan_anchor_max")
            lines.append(
                f"| {chain.get('case_id')} | {chain.get('batch')} | `{chain.get('status')}` | "
                f"{chain.get('llm_call_count', 0)} | {chain.get('total_tokens', 0)} | "
                f"`{prompt}` | {'' if plan_anchor is None else plan_anchor} | "
                f"`{verifier}` | `{repair}` | `{warnings}` |"
            )
    else:
        lines.append("- No batch chains detected yet.")
    lines.extend(
        [
            "",
            "## Planning Visibility",
            f"- Episodes with plan anchors: `{plan.get('episode_count', 0) - plan.get('zero_plan_anchor_count', 0)}` / `{plan.get('episode_count', 0)}`",
            f"- Zero-anchor episodes: `{plan.get('zero_plan_anchor_episodes', [])}`",
            "",
            "## Prompt Visibility",
            f"- Calls with saved prompts: `{prompt_visibility.get('saved_prompt_count', 0)}` / `{prompt_visibility.get('call_count', 0)}`",
            f"- Calls missing prompts: `{prompt_visibility.get('missing_prompt_count', 0)}`",
            f"- Missing prompt calls: `{prompt_visibility.get('missing_prompt_calls', [])}`",
            "",
            "## Semantic Ledger And Repair",
            f"- Semantic skip count: `{semantic.get('skip_count', 0)}`",
            f"- Retry semantic skip count: `{semantic.get('retry_skip_count', 0)}`",
            f"- Invalid JSON count: `{semantic.get('invalid_json_count', 0)}`",
            f"- Rejected repair count: `{semantic.get('rejected_repair_count', 0)}`",
            f"- Active LLM calls: `{len(active_calls)}`",
            "",
            "## Empty Or Unmaintained Ledger Fields",
        ]
    )
    if empty_ledger_fields:
        lines.extend(f"- `{field}`" for field in empty_ledger_fields)
    else:
        lines.append("- None detected from final ledger.")
    lines.extend(["", "## Judge Issues"])
    if judge_issues:
        for issue in judge_issues:
            lines.append(
                "- "
                f"`{issue.get('severity', 'unknown')}` "
                f"{issue.get('location', '')}: {issue.get('description', '')}"
            )
    else:
        lines.append("- No judge issues found.")
    lines.extend(["", "## Active LLM Calls"])
    if active_calls:
        for call in active_calls:
            lines.append(
                "- "
                f"`#{call.get('call_index')}` `{call.get('purpose')}` "
                f"started `{call.get('timestamp')}`"
            )
    else:
        lines.append("- No active LLM calls detected.")
    lines.extend(["", "## Recent Stage Events"])
    if stage_timeline:
        lines.append("| Time | Event | Detail |")
        lines.append("|---|---|---|")
        for event in stage_timeline[-40:]:
            lines.append(
                f"| `{event.get('timestamp', '')}` | `{event.get('event')}` | "
                f"{_markdown_event_detail(event)} |"
            )
    else:
        lines.append("- No stage events found.")
    lines.extend(["", "## Final Surface Reasons"])
    if final_reasons:
        lines.extend(f"- `{reason}`" for reason in final_reasons)
    else:
        lines.append("- No final verifier reasons found.")
    lines.extend(["", "## LLM Calls"])
    if calls:
        lines.append("| # | Stage | Purpose | Tokens | Completion chars |")
        lines.append("|---:|---|---|---:|---:|")
        for call in calls:
            lines.append(
                f"| {call.get('call_index')} | `{call.get('stage_category')}` | `{call.get('purpose')}` | "
                f"{call.get('total_tokens')} | {call.get('completion_chars')} |"
            )
    else:
        lines.append("- No checkpoint calls found.")
    lines.extend(["", "## Stage Output Previews"])
    if calls:
        for call in calls[:40]:
            preview = str(call.get("text_preview") or "").strip()
            if not preview:
                continue
            lines.append("")
            lines.append(
                f"### #{call.get('call_index')} {call.get('stage_category')} `{call.get('purpose')}`"
            )
            lines.append("")
            lines.append("```text")
            lines.append(preview)
            lines.append("```")
    else:
        lines.append("- No checkpoint output previews found.")
    lines.append("")
    return "\n".join(lines)


def render_long30_inspection_html(payload: dict[str, Any], markdown: str) -> str:
    flags = payload.get("flags") or []
    recommendations = payload.get("recommendations") or []
    judge_issues = payload.get("judge_issues") or []
    semantic = payload.get("semantic_ledger") or {}
    plan = payload.get("plan_anchor_summary") or {}
    prompt_visibility = payload.get("prompt_visibility") or {}
    stage_cards = payload.get("stage_cards") or []
    batch_chains = payload.get("batch_chains") or []
    mechanism_audit = payload.get("mechanism_audit") or []
    event_counts = payload.get("event_counts") or {}
    calls = payload.get("llm_calls") or []
    active_calls = payload.get("active_llm_calls") or []
    stage_timeline = payload.get("stage_timeline") or []
    empty_fields = payload.get("empty_ledger_fields") or []
    flag_items = "\n".join(
        f"<li class='flag'><code>{escape(str(flag))}</code></li>" for flag in flags
    ) or "<li>No flags</li>"
    recommendation_items = "\n".join(
        f"<li>{escape(str(item))}</li>" for item in recommendations
    ) or "<li>No automatic recommendation.</li>"
    cards = [
        ("Score", payload.get("score")),
        ("Production tokens", payload.get("production_tokens")),
        ("Judge tokens", payload.get("judge_tokens")),
        ("LLM calls", payload.get("llm_call_count")),
        ("Stage events", payload.get("stage_event_count")),
    ]
    cards_html = "\n".join(
        f"<section class='card'><span>{escape(label)}</span><strong>{escape(str(value))}</strong></section>"
        for label, value in cards
    )
    episode_count = int(plan.get("episode_count") or 0)
    zero_count = int(plan.get("zero_plan_anchor_count") or 0)
    planned_count = max(0, episode_count - zero_count)
    plan_percent = int(round((planned_count / episode_count) * 100)) if episode_count else 0
    prompt_call_count = int(prompt_visibility.get("call_count") or 0)
    saved_prompt_count = int(prompt_visibility.get("saved_prompt_count") or 0)
    prompt_percent = int(round((saved_prompt_count / prompt_call_count) * 100)) if prompt_call_count else 0
    contract_rows = _contract_rows_html(flags)
    mechanism_rows = _mechanism_audit_html(mechanism_audit)
    semantic_cards = _metric_cards_html(
        [
            ("Semantic skips", semantic.get("skip_count", 0)),
            ("Retry skips", semantic.get("retry_skip_count", 0)),
            ("Invalid checker JSON", semantic.get("invalid_json_count", 0)),
            ("Rejected repairs", semantic.get("rejected_repair_count", 0)),
        ]
    )
    judge_issue_items = _judge_issues_html(judge_issues)
    empty_field_items = "\n".join(
        f"<li><code>{escape(str(field))}</code></li>" for field in empty_fields
    ) or "<li>No empty final ledger fields detected.</li>"
    event_rows = _event_counts_html(event_counts)
    stage_cards_html = _stage_cards_html(stage_cards)
    batch_chains_html = _batch_chains_html(batch_chains)
    call_rows = _llm_calls_html(calls)
    output_preview_html = _stage_output_previews_html(calls)
    active_call_rows = _active_llm_calls_html(active_calls)
    stage_timeline_rows = _stage_timeline_html(stage_timeline)
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>Long30 Diagnostics</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 0; line-height: 1.55; color: #202124; background: #f8fafc; }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 28px; }}
    header {{ background: #ffffff; border-bottom: 1px solid #d8dee4; padding: 28px; }}
    h1, h2, h3 {{ margin: 0 0 12px; }}
    section.panel {{ background: #ffffff; border: 1px solid #d8dee4; border-radius: 8px; padding: 18px; margin: 16px 0; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin: 18px 0; }}
    .card {{ border: 1px solid #d8dee4; border-radius: 8px; padding: 12px; background: #f6f8fa; }}
    .card span {{ display: block; color: #57606a; font-size: 13px; }}
    .card strong {{ display: block; font-size: 22px; margin-top: 4px; }}
    .grid2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; }}
    .stage-cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }}
    .stage-card {{ border: 1px solid #d8dee4; border-radius: 8px; padding: 14px; background: #ffffff; }}
    .stage-card h3 {{ font-size: 16px; }}
    .stage-card ul {{ margin: 8px 0 0; padding-left: 18px; }}
    .stage-card.ok {{ border-left: 5px solid #16a34a; }}
    .stage-card.warn {{ border-left: 5px solid #ca8a04; }}
    .stage-card.fail {{ border-left: 5px solid #dc2626; }}
    .stage-card.active {{ border-left: 5px solid #2563eb; }}
    .stage-card.unknown {{ border-left: 5px solid #64748b; }}
    .batch-chain {{ border: 1px solid #d8dee4; border-radius: 8px; margin: 10px 0; background: #ffffff; }}
    .batch-chain summary {{ cursor: pointer; padding: 10px 12px; font-weight: 700; }}
    .batch-chain .chain-body {{ padding: 0 12px 12px; }}
    .chain-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px; margin: 8px 0; }}
    .flag code {{ background: #fff1f2; color: #9f1239; }}
    .ok {{ color: #166534; font-weight: 700; }}
    .bad {{ color: #9f1239; font-weight: 700; }}
    .warn {{ color: #a16207; font-weight: 700; }}
    code {{ background: #eef2f7; padding: 1px 4px; border-radius: 4px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ border-bottom: 1px solid #e5e7eb; padding: 8px; text-align: left; vertical-align: top; }}
    th {{ color: #57606a; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }}
    .progress {{ height: 12px; background: #e5e7eb; border-radius: 999px; overflow: hidden; }}
    .bar {{ height: 100%; background: #2563eb; width: {plan_percent}%; }}
    .badge {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 12px; font-weight: 700; background: #e5e7eb; }}
    .critical, .major {{ background: #fee2e2; color: #991b1b; }}
    .minor {{ background: #fef3c7; color: #92400e; }}
    details.stage-output {{ border: 1px solid #d8dee4; border-radius: 8px; margin: 10px 0; background: #ffffff; }}
    details.stage-output summary {{ cursor: pointer; padding: 10px 12px; font-weight: 700; }}
    details.stage-output pre {{ margin: 0; border-left: 0; border-right: 0; border-bottom: 0; border-radius: 0 0 8px 8px; max-height: 360px; }}
    pre {{ white-space: pre-wrap; border: 1px solid #d8dee4; border-radius: 8px; padding: 16px; overflow: auto; background: #fbfbfb; }}
  </style>
</head>
<body>
  <header>
    <h1>Long30 Run Dashboard</h1>
    <p><strong>Run:</strong> <code>{escape(str(payload.get("out_dir")))}</code></p>
    <p><strong>Workflow:</strong> <code>{escape(str(payload.get("workflow_name")))}</code></p>
    <p><strong>Case:</strong> <code>{escape(str(payload.get("case_id")))}</code></p>
    <p><a href="live.html">Open live monitor</a> · <a href="review_index.html">Open review index</a></p>
  </header>
  <main>
    <div class="cards">{cards_html}</div>
    <section class="panel">
      <h2>Architecture Contract</h2>
      <table><tbody>{contract_rows}</tbody></table>
    </section>
    <section class="panel">
      <h2>Mechanism Audit</h2>
      <p>Each mechanism is audited for three conditions: populated, passed forward, and verified.</p>
      {mechanism_rows}
    </section>
    <section class="panel">
      <h2>Stage Cards</h2>
      <div class="stage-cards">{stage_cards_html}</div>
    </section>
    <section class="panel">
      <h2>Batch Chains</h2>
      <p>Each chain links batch context, rollout calls, verifier results, repair outcomes, prompt visibility, and stage output files.</p>
      {batch_chains_html}
    </section>
    <div class="grid2">
      <section class="panel">
        <h2>Planning Coverage</h2>
        <p>{planned_count} / {episode_count} episodes have nonzero plan anchors.</p>
        <div class="progress"><div class="bar"></div></div>
        <p>Zero-anchor episodes: <code>{escape(str(plan.get("zero_plan_anchor_episodes", [])))}</code></p>
      </section>
      <section class="panel">
        <h2>Semantic And Repair</h2>
        <div class="cards">{semantic_cards}</div>
      </section>
    </div>
    <section class="panel">
      <h2>Prompt Visibility</h2>
      <p>{saved_prompt_count} / {prompt_call_count} completed LLM calls have saved system/user prompts.</p>
      <div class="progress"><div class="bar" style="width: {prompt_percent}%;"></div></div>
      <p>Missing prompt calls: <code>{escape(str(prompt_visibility.get("missing_prompt_calls", [])))}</code></p>
    </section>
    <section class="panel">
      <h2>Active LLM Calls</h2>
      <table><thead><tr><th>#</th><th>Purpose</th><th>Started</th><th>Prompt chars</th><th>Max tokens</th></tr></thead><tbody>{active_call_rows}</tbody></table>
    </section>
    <section class="panel">
      <h2>High Signal Flags</h2>
      <ul>{flag_items}</ul>
    </section>
    <section class="panel">
      <h2>Recommendations</h2>
      <ul>{recommendation_items}</ul>
    </section>
    <section class="panel">
      <h2>Judge Issues</h2>
      {judge_issue_items}
    </section>
    <section class="panel">
      <h2>Empty Or Unmaintained Ledger Fields</h2>
      <ul>{empty_field_items}</ul>
    </section>
    <section class="panel">
      <h2>LLM Call Timeline</h2>
      <table><thead><tr><th>#</th><th>Stage</th><th>Purpose</th><th>Prompt</th><th>Tokens</th><th>Completion chars</th></tr></thead><tbody>{call_rows}</tbody></table>
    </section>
    <section class="panel">
      <h2>Stage Output Previews</h2>
      <p>Checkpoint output previews are truncated for readability. Raw output remains available at <code>/llm_checkpoint.jsonl</code> when served through <code>long30-dashboard</code>.</p>
      {output_preview_html}
    </section>
    <section class="panel">
      <h2>Recent Stage Events</h2>
      <table><thead><tr><th>Time</th><th>Event</th><th>Detail</th></tr></thead><tbody>{stage_timeline_rows}</tbody></table>
    </section>
    <section class="panel">
      <h2>Event Counts</h2>
      <table><thead><tr><th>Event</th><th>Count</th></tr></thead><tbody>{event_rows}</tbody></table>
    </section>
    <section class="panel">
      <h2>Full Markdown Report</h2>
      <pre>{escape(markdown)}</pre>
    </section>
  </main>
</body>
</html>
"""


def _metric_cards_html(items: list[tuple[str, Any]]) -> str:
    return "\n".join(
        f"<section class='card'><span>{escape(str(label))}</span><strong>{escape(str(value))}</strong></section>"
        for label, value in items
    )


def _stage_cards_html(cards: list[dict[str, Any]]) -> str:
    if not cards:
        return "<p>No stage cards available yet.</p>"
    html_cards = []
    for card in cards:
        status = str(card.get("status") or "unknown")
        flags = card.get("flags") or []
        latest = card.get("latest_event") or {}
        details = card.get("details") or []
        output_links = []
        for call in card.get("recent_calls") or []:
            if not call.get("stage_output_path"):
                continue
            output_links.append(
                f"<li><a href='{escape(_stage_output_href(call))}'>"
                f"#{escape(str(call.get('call_index')))} {escape(str(call.get('purpose')))}</a></li>"
            )
        flag_items = "".join(f"<li><code>{escape(str(flag))}</code></li>" for flag in flags)
        detail_items = "".join(f"<li>{escape(str(item))}</li>" for item in details)
        latest_text = ""
        if latest:
            latest_text = (
                f"<p>Latest: <code>{escape(str(latest.get('event') or ''))}</code> "
                f"{escape(_plain_event_detail(latest))}</p>"
            )
        outputs = ""
        if output_links:
            outputs = "<p>Stage outputs:</p><ul>" + "".join(output_links[-4:]) + "</ul>"
        html_cards.append(
            f"<article class='stage-card {escape(status)}'>"
            f"<h3>{escape(str(card.get('title') or card.get('stage')))}</h3>"
            f"<p><span class='badge'>{escape(status)}</span> "
            f"{escape(str(card.get('llm_call_count', 0)))} calls, "
            f"{escape(str(card.get('event_count', 0)))} events, "
            f"{escape(str(card.get('total_tokens', 0)))} tokens</p>"
            f"<p>Prompts saved: {escape(str(card.get('prompt_saved_count', 0)))} / "
            f"{escape(str(card.get('llm_call_count', 0)))}</p>"
            f"{latest_text}"
            f"{'<p>Flags:</p><ul>' + flag_items + '</ul>' if flag_items else ''}"
            f"{'<p>Evidence:</p><ul>' + detail_items + '</ul>' if detail_items else ''}"
            f"{outputs}"
            "</article>"
        )
    return "\n".join(html_cards)


def _batch_chains_html(chains: list[dict[str, Any]]) -> str:
    if not chains:
        return "<p>No batch chains detected yet.</p>"
    details = []
    for chain in chains[:80]:
        status = str(chain.get("status") or "unknown")
        warnings = chain.get("warnings") or []
        warning_items = "".join(f"<li><code>{escape(str(item))}</code></li>" for item in warnings)
        event_items = "".join(
            "<li>"
            f"<code>{escape(str(event.get('event') or ''))}</code> "
            f"{escape(_plain_event_detail(event))}"
            "</li>"
            for event in (chain.get("recent_events") or [])[-6:]
        )
        call_items = []
        for call in chain.get("recent_calls") or []:
            link = escape(str(call.get("purpose") or ""))
            if call.get("stage_output_path"):
                link = (
                    f"<a href='{escape(_stage_output_href(call))}'>"
                    f"{escape(str(call.get('purpose') or 'stage output'))}</a>"
                )
            call_items.append(
                "<li>"
                f"#{escape(str(call.get('call_index')))} "
                f"<span class='badge'>{escape(str(call.get('stage_category') or 'other'))}</span> "
                f"{link} "
                f"tokens={escape(str(call.get('total_tokens') or 0))} "
                f"prompt={'saved' if call.get('prompt_available') else 'missing'}"
                "</li>"
            )
        plan_anchor = chain.get("plan_anchor_max")
        verifier_statuses = ", ".join(str(item) for item in (chain.get("verifier_statuses") or [])) or "none"
        repair_statuses = ", ".join(str(item) for item in (chain.get("repair_statuses") or [])) or "none"
        stage_counts = ", ".join(
            f"{name}:{count}" for name, count in sorted((chain.get("call_stage_counts") or {}).items())
        ) or "none"
        review_link = ""
        if chain.get("batch_review_path"):
            review_link = (
                f"<p><a href='{escape(_batch_review_href(chain))}'>Open batch review</a></p>"
            )
        details.append(
            f"<details class='batch-chain {escape(status)}'>"
            f"<summary>{escape(str(chain.get('case_id') or ''))} · Batch {escape(str(chain.get('batch')))} "
            f"<span class='badge'>{escape(status)}</span> "
            f"{escape(str(chain.get('llm_call_count', 0)))} calls, "
            f"{escape(str(chain.get('total_tokens', 0)))} tokens</summary>"
            "<div class='chain-body'>"
            "<div class='chain-grid'>"
            f"<div><strong>Prompt</strong><br>{escape(str(chain.get('prompt_saved_count', 0)))} / {escape(str(chain.get('llm_call_count', 0)))} saved</div>"
            f"<div><strong>Plan anchors</strong><br>{escape(str(plan_anchor if plan_anchor is not None else 'unknown'))}</div>"
            f"<div><strong>Verifier</strong><br>{escape(verifier_statuses)}</div>"
            f"<div><strong>Repair</strong><br>{escape(repair_statuses)}</div>"
            f"<div><strong>Call stages</strong><br>{escape(stage_counts)}</div>"
            "</div>"
            f"{review_link}"
            f"{'<p>Warnings:</p><ul>' + warning_items + '</ul>' if warning_items else ''}"
            f"{'<p>Recent events:</p><ul>' + event_items + '</ul>' if event_items else ''}"
            f"{'<p>Recent calls:</p><ul>' + ''.join(call_items) + '</ul>' if call_items else ''}"
            "</div>"
            "</details>"
        )
    return "\n".join(details)


def _contract_rows_html(flags: list[str]) -> str:
    checks = [
        ("Story outline exported", "header_contract_failed:missing_story_outline"),
        ("Required progression visible", "required_element_progression_failed"),
        ("Per-episode plan active", "per_episode_plan_missing:all_plan_anchors_zero"),
        ("Retry semantically verified", "semantic_retry_unverified"),
        ("Checker JSON valid", "llm_checker_json_invalid"),
        ("Repairs accepted or resolved", "repair_attempt_rejected"),
        ("Ledger fields maintained", "ledger_fields_unmaintained"),
        ("Checkpoint prompts captured", "checkpoint_prompts_missing:all"),
    ]
    rows = []
    flag_set = set(flags)
    for label, flag in checks:
        failed = flag in flag_set
        if flag == "checkpoint_prompts_missing:all":
            failed = flag in flag_set or "checkpoint_prompts_missing:partial" in flag_set
        status = "<span class='bad'>FAIL</span>" if failed else "<span class='ok'>OK</span>"
        detail = f"<code>{escape(flag)}</code>" if failed else ""
        rows.append(f"<tr><td>{escape(label)}</td><td>{status}</td><td>{detail}</td></tr>")
    return "\n".join(rows)


def _mechanism_audit(
    *,
    flags: list[str],
    plan_anchor_rows: list[dict[str, Any]],
    zero_plan_episodes: list[Any],
    prompt_visibility: dict[str, Any],
    calls: list[dict[str, Any]],
    final_ledger: dict[str, Any],
    empty_ledger_fields: list[str],
    semantic_skips: list[dict[str, Any]],
    retry_done: list[dict[str, Any]],
    retry_skips: list[dict[str, Any]],
    invalid_json: list[dict[str, Any]],
    rejected_repairs: list[dict[str, Any]],
    stage_cards: list[dict[str, Any]],
    batch_chains: list[dict[str, Any]],
    production_tokens: int,
) -> list[dict[str, Any]]:
    """Audit whether a claimed mechanism was populated, passed forward, and verified."""

    flag_set = set(flags)
    stage_by_name = {str(card.get("stage")): card for card in stage_cards}
    call_count = int(prompt_visibility.get("call_count") or 0)
    saved_prompt_count = int(prompt_visibility.get("saved_prompt_count") or 0)
    output_count = sum(1 for call in calls if call.get("stage_output_path"))
    plan_total = len(plan_anchor_rows)
    zero_plan_count = len(zero_plan_episodes)
    nonzero_plan_count = max(0, plan_total - zero_plan_count)
    verifier_call_count = sum(1 for call in calls if call.get("stage_category") == "verifier")
    repair_call_count = sum(1 for call in calls if call.get("stage_category") == "repair")
    ledger_field_count = len(final_ledger) if isinstance(final_ledger, dict) else 0
    batch_fail_count = sum(1 for chain in batch_chains if chain.get("status") == "fail")
    batch_warn_count = sum(1 for chain in batch_chains if chain.get("status") == "warn")
    hard_failed_batches = [
        chain for chain in batch_chains if "batch_hard_failed" in set(chain.get("warnings") or [])
    ]

    def item(
        *,
        mechanism: str,
        title: str,
        populated: str,
        passed_forward: str,
        verified: str,
        evidence: list[str],
        next_action: str,
    ) -> dict[str, Any]:
        return {
            "mechanism": mechanism,
            "title": title,
            "status": _audit_overall_status(populated, passed_forward, verified),
            "populated": populated,
            "passed_forward": passed_forward,
            "verified": verified,
            "evidence": [value for value in evidence if value],
            "next_action": next_action,
        }

    if plan_total and zero_plan_count == plan_total:
        plan_status = "fail"
    elif zero_plan_count:
        plan_status = "warn"
    elif plan_total:
        plan_status = "pass"
    else:
        plan_status = "warn"

    prompt_status = "pass"
    if call_count and saved_prompt_count == 0:
        prompt_status = "fail"
    elif call_count and saved_prompt_count < call_count:
        prompt_status = "warn"
    elif not call_count:
        prompt_status = "warn"

    output_status = "pass"
    if call_count and output_count == 0:
        output_status = "fail"
    elif call_count and output_count < call_count:
        output_status = "warn"
    elif not call_count:
        output_status = "warn"

    ledger_populated = "pass"
    if not ledger_field_count:
        ledger_populated = "warn"
    elif empty_ledger_fields:
        ledger_populated = "warn"
    ledger_passed = "pass"
    if prompt_status == "fail":
        ledger_passed = "fail"
    elif prompt_status == "warn" or empty_ledger_fields:
        ledger_passed = "warn"
    ledger_verified = "warn" if empty_ledger_fields else "pass"

    verifier_populated = "pass" if verifier_call_count or retry_done or semantic_skips else "warn"
    verifier_passed = "pass"
    verifier_verified = "pass"
    if invalid_json or retry_skips or rejected_repairs:
        verifier_passed = "fail"
        verifier_verified = "fail"
    elif hard_failed_batches:
        verifier_passed = "fail"
        verifier_verified = "fail"
    elif semantic_skips:
        verifier_passed = "warn"
        verifier_verified = "warn"
    elif verifier_populated == "warn":
        verifier_passed = "warn"
        verifier_verified = "warn"

    cost_status = "pass"
    if production_tokens >= 300_000:
        cost_status = "warn"
    if production_tokens >= 300_000 and any(
        flag in flag_set
        for flag in {
            "per_episode_plan_missing:all_plan_anchors_zero",
            "semantic_retry_unverified",
            "ledger_fields_unmaintained",
            "checkpoint_prompts_missing:all",
        }
    ):
        cost_status = "fail"

    return [
        item(
            mechanism="planning_contract",
            title="Planning Contract",
            populated="fail"
            if "header_contract_failed:missing_story_outline" in flag_set
            else ("warn" if not stage_by_name.get("planning") else "pass"),
            passed_forward=plan_status,
            verified="fail"
            if {
                "header_contract_failed:missing_story_outline",
                "per_episode_plan_missing:all_plan_anchors_zero",
            }
            & flag_set
            else ("warn" if "per_episode_plan_partial" in flag_set else "pass"),
            evidence=[
                f"planning stage status={stage_by_name.get('planning', {}).get('status', 'missing')}",
                f"plan anchors={nonzero_plan_count}/{plan_total}",
                _flag_evidence(flags, "header_contract_failed:missing_story_outline"),
                _flag_evidence(flags, "per_episode_plan_missing:all_plan_anchors_zero"),
            ],
            next_action="Require a structured planning contract before rollout; stop the run when required fields or episode plans are absent.",
        ),
        item(
            mechanism="episode_plan",
            title="Per-Episode Plan",
            populated=plan_status,
            passed_forward=plan_status,
            verified=plan_status,
            evidence=[
                f"episode plan anchors={nonzero_plan_count}/{plan_total}",
                f"zero-anchor episodes={zero_plan_episodes[:12]}{'...' if len(zero_plan_episodes) > 12 else ''}",
            ],
            next_action="Validate and export one locked plan item per episode before the first batch call.",
        ),
        item(
            mechanism="prompt_visibility",
            title="Prompt Visibility",
            populated=prompt_status,
            passed_forward=prompt_status,
            verified=prompt_status,
            evidence=[
                f"saved prompts={saved_prompt_count}/{call_count}",
                _flag_evidence(flags, "checkpoint_prompts_missing:all"),
                _flag_evidence(flags, "checkpoint_prompts_missing:partial"),
            ],
            next_action="Save system and user prompts for every completed generator/checker call before making architecture claims.",
        ),
        item(
            mechanism="stage_output_visibility",
            title="Stage Output Visibility",
            populated=output_status,
            passed_forward=output_status,
            verified=output_status,
            evidence=[
                f"stage output exports={output_count}/{call_count}",
                "stage_outputs directory is used for human-readable call outputs",
            ],
            next_action="Keep exporting each LLM call to stage_outputs so planning, verifier, and repair steps are inspectable.",
        ),
        item(
            mechanism="continuity_state",
            title="Continuity State",
            populated=ledger_populated,
            passed_forward=ledger_passed,
            verified=ledger_verified,
            evidence=[
                f"final ledger fields={ledger_field_count}",
                f"empty fields={empty_ledger_fields[:12]}{'...' if len(empty_ledger_fields) > 12 else ''}",
                _flag_evidence(flags, "ledger_fields_unmaintained"),
            ],
            next_action="Keep only state fields that are updated, passed into later prompts, and inspected by verifier output.",
        ),
        item(
            mechanism="verifier_repair_closure",
            title="Verifier And Repair Closure",
            populated=verifier_populated,
            passed_forward=verifier_passed,
            verified=verifier_verified,
            evidence=[
                f"verifier calls={verifier_call_count}",
                f"repair calls={repair_call_count}",
                f"retry semantic skips={len(retry_skips)}",
                f"invalid checker JSON={len(invalid_json)}",
                f"rejected repairs={len(rejected_repairs)}",
                f"hard-failed batches={len(hard_failed_batches)}",
                _flag_evidence(flags, "semantic_retry_unverified"),
                _flag_evidence(flags, "llm_checker_json_invalid"),
                _flag_evidence(flags, "repair_attempt_rejected"),
            ],
            next_action="Every repair path must end in verified_accept, accepted_unverified with explicit reason, or rejected; retry outputs need their own confirmation.",
        ),
        item(
            mechanism="batch_chain_observability",
            title="Batch Chain Observability",
            populated="pass" if batch_chains else "warn",
            passed_forward="fail" if batch_fail_count else ("warn" if batch_warn_count else "pass"),
            verified="fail" if batch_fail_count else ("warn" if batch_warn_count else "pass"),
            evidence=[
                f"batch chains={len(batch_chains)}",
                f"failing batches={batch_fail_count}",
                f"warning batches={batch_warn_count}",
            ],
            next_action="Use batch_reviews as the first local debugging surface before reading the full script or judge summary.",
        ),
        item(
            mechanism="cost_focus",
            title="Cost Focus",
            populated="pass" if production_tokens else "warn",
            passed_forward=cost_status,
            verified=cost_status,
            evidence=[
                f"production tokens={production_tokens}",
                _flag_evidence(flags, "high_generation_cost"),
            ],
            next_action="Spend model budget first on plan contract, compact state, and verifier closure; remove decorative state fields before adding more checks.",
        ),
    ]


def _audit_overall_status(*statuses: str) -> str:
    if any(status == "fail" for status in statuses):
        return "fail"
    if any(status == "warn" for status in statuses):
        return "warn"
    if all(status == "pass" for status in statuses):
        return "pass"
    return "warn"


def _flag_evidence(flags: list[str], flag: str) -> str:
    return f"flag={flag}" if flag in flags else ""


def _mechanism_audit_markdown(audit: list[dict[str, Any]]) -> list[str]:
    if not audit:
        return ["- No mechanism audit available."]
    lines = [
        "| Mechanism | Status | Populated | Passed Forward | Verified | Evidence | Next |",
        "|---|---|---|---|---|---|---|",
    ]
    for item in audit:
        evidence = "; ".join(str(value) for value in (item.get("evidence") or []))
        lines.append(
            "| "
            f"{_md_cell(item.get('title') or item.get('mechanism'))} | "
            f"`{_md_cell(item.get('status'))}` | "
            f"`{_md_cell(item.get('populated'))}` | "
            f"`{_md_cell(item.get('passed_forward'))}` | "
            f"`{_md_cell(item.get('verified'))}` | "
            f"{_md_cell(evidence)} | "
            f"{_md_cell(item.get('next_action'))} |"
        )
    return lines


def _md_cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def _mechanism_audit_html(audit: list[dict[str, Any]]) -> str:
    if not audit:
        return "<p>No mechanism audit available.</p>"
    rows = []
    for item in audit:
        status = str(item.get("status") or "warn")
        status_class = _audit_status_class(status)
        evidence = "; ".join(str(value) for value in (item.get("evidence") or []))
        rows.append(
            "<tr>"
            f"<td><code>{escape(str(item.get('mechanism') or ''))}</code><br>{escape(str(item.get('title') or ''))}</td>"
            f"<td><span class='{status_class}'>{escape(status)}</span></td>"
            f"<td><code>{escape(str(item.get('populated') or ''))}</code></td>"
            f"<td><code>{escape(str(item.get('passed_forward') or ''))}</code></td>"
            f"<td><code>{escape(str(item.get('verified') or ''))}</code></td>"
            f"<td>{escape(evidence)}</td>"
            f"<td>{escape(str(item.get('next_action') or ''))}</td>"
            "</tr>"
        )
    return (
        "<table><thead><tr><th>Mechanism</th><th>Status</th><th>Populated</th>"
        "<th>Passed Forward</th><th>Verified</th><th>Evidence</th><th>Next</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
    )


def _audit_status_class(status: str) -> str:
    if status == "pass":
        return "ok"
    if status == "fail":
        return "bad"
    return "warn"


def _judge_issues_html(issues: list[dict[str, Any]]) -> str:
    if not issues:
        return "<p>No judge issues found.</p>"
    rows = []
    for issue in issues:
        severity = str(issue.get("severity") or "unknown")
        rows.append(
            "<tr>"
            f"<td><span class='badge {escape(severity)}'>{escape(severity)}</span></td>"
            f"<td>{escape(str(issue.get('location') or ''))}</td>"
            f"<td>{escape(str(issue.get('description') or ''))}</td>"
            "</tr>"
        )
    return (
        "<table><thead><tr><th>Severity</th><th>Location</th><th>Description</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
    )


def _llm_calls_html(calls: list[dict[str, Any]]) -> str:
    if not calls:
        return "<tr><td colspan='6'>No checkpoint calls found.</td></tr>"
    rows = []
    for call in calls[:80]:
        prompt_status = "saved" if call.get("prompt_available") else "missing"
        prompt_class = "ok" if call.get("prompt_available") else "bad"
        rows.append(
            "<tr>"
            f"<td>{escape(str(call.get('call_index')))}</td>"
            f"<td><span class='badge'>{escape(str(call.get('stage_category') or 'other'))}</span></td>"
            f"<td>{_stage_output_link_html(call)}</td>"
            f"<td><span class='{prompt_class}'>{prompt_status}</span></td>"
            f"<td>{escape(str(call.get('total_tokens')))}</td>"
            f"<td>{escape(str(call.get('completion_chars')))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _stage_output_previews_html(calls: list[dict[str, Any]]) -> str:
    previews = []
    for call in calls[:80]:
        preview = str(call.get("text_preview") or "").strip()
        if not preview:
            continue
        title = (
            f"#{call.get('call_index')} "
            f"[{call.get('stage_category') or 'other'}] "
            f"{call.get('purpose')}"
        )
        link = ""
        if call.get("stage_output_path"):
            link = f"<p><a href='{escape(_stage_output_href(call))}'>Open full stage output</a></p>"
        previews.append(
            "<details class='stage-output'>"
            f"<summary>{escape(title)}</summary>"
            f"{link}"
            f"<pre>{escape(preview)}</pre>"
            "</details>"
        )
    return "\n".join(previews) or "<p>No checkpoint output previews found yet.</p>"


def _stage_output_link_html(call: dict[str, Any]) -> str:
    purpose = f"<code>{escape(str(call.get('purpose')))}</code>"
    if not call.get("stage_output_path"):
        return purpose
    return f"{purpose}<br><a href='{escape(_stage_output_href(call))}'>stage output</a>"


def _stage_output_href(call: dict[str, Any]) -> str:
    path = str(call.get("stage_output_path") or "")
    name = Path(path).name
    return f"stage_outputs/{name}"


def _batch_review_href(chain: dict[str, Any]) -> str:
    path = str(chain.get("batch_review_path") or "")
    name = Path(path).name
    return f"batch_reviews/{name}"


def _write_review_index_exports(out_dir: Path, payload: dict[str, Any]) -> None:
    markdown = render_long30_review_index_markdown(payload)
    html = render_long30_review_index_html(payload, markdown)
    (out_dir / "review_index.md").write_text(markdown, encoding="utf-8")
    (out_dir / "review_index.html").write_text(html, encoding="utf-8")


def _write_live_monitor_export(out_dir: Path) -> None:
    from .long30_dashboard import render_long30_live_monitor_html

    (out_dir / "live.html").write_text(
        render_long30_live_monitor_html(out_dir),
        encoding="utf-8",
    )


def _review_first_steps(payload: dict[str, Any]) -> list[str]:
    flags = set(str(flag) for flag in (payload.get("flags") or []))
    batch_chains = payload.get("batch_chains") or []
    steps: list[str] = []
    if "per_episode_plan_missing:all_plan_anchors_zero" in flags:
        steps.append(
            "Start with Batch Chains: every rollout appears to have zero plan anchors, so verify the planning contract before reading later repairs."
        )
    elif "per_episode_plan_partial" in flags:
        steps.append(
            "Start with Batch Chains and identify which batches lost plan anchors before checking script quality."
        )
    if "header_contract_failed:missing_story_outline" in flags:
        steps.append(
            "Open the planning/header stage outputs first; the exported script header is missing a required story outline."
        )
    if "checkpoint_prompts_missing:all" in flags:
        steps.append(
            "Treat this as weaker architecture evidence: checkpoint prompts are missing, so inspect outputs and traces without claiming what the model saw."
        )
    elif "checkpoint_prompts_missing:partial" in flags:
        steps.append(
            "Check Prompt Visibility before making workflow claims; some completed calls did not preserve prompts."
        )
    if "semantic_retry_unverified" in flags:
        affected = _chains_with_warning(batch_chains, "retry_semantic_check_skipped")
        suffix = f" Affected batches: {', '.join(affected)}." if affected else ""
        steps.append(
            "Open affected batch reviews where retry outputs were accepted without semantic recheck." + suffix
        )
    if "llm_checker_json_invalid" in flags:
        steps.append(
            "Inspect verifier logic and final reconciliation outputs; invalid checker JSON means the verifier state is unresolved, not clean."
        )
    if "repair_attempt_rejected" in flags:
        steps.append(
            "Inspect Repair Closure before judge score interpretation; at least one repair was attempted and rejected."
        )
    if "ledger_fields_unmaintained" in flags:
        steps.append(
            "Review Continuity State after the batch chain: empty final ledger fields may be decorative rather than operational."
        )
    if not steps and any(str(chain.get("status")) in {"fail", "warn", "active"} for chain in batch_chains):
        steps.append("Start with the first non-ok batch review in Batch Chains.")
    return steps


def _chains_with_warning(chains: list[dict[str, Any]], warning: str) -> list[str]:
    labels = []
    for chain in chains:
        if warning in (chain.get("warnings") or []):
            labels.append(str(chain.get("batch")))
    return labels[:12]


def _review_stage_rows_html(cards: list[dict[str, Any]]) -> str:
    if not cards:
        return "<tr><td colspan='6'>No stage cards available yet.</td></tr>"
    rows = []
    for card in cards:
        status = str(card.get("status") or "unknown")
        prompt = f"{card.get('prompt_saved_count', 0)}/{card.get('llm_call_count', 0)}"
        flags = ", ".join(str(item) for item in (card.get("flags") or []))
        rows.append(
            "<tr>"
            f"<td>{escape(str(card.get('title') or card.get('stage')))}</td>"
            f"<td><span class='status-{escape(status)}'>{escape(status)}</span></td>"
            f"<td>{escape(str(card.get('llm_call_count', 0)))}</td>"
            f"<td>{escape(str(card.get('total_tokens', 0)))}</td>"
            f"<td><code>{escape(prompt)}</code></td>"
            f"<td><code>{escape(flags)}</code></td>"
            "</tr>"
        )
    return "\n".join(rows)


def _review_batch_rows_html(chains: list[dict[str, Any]]) -> str:
    if not chains:
        return "<tr><td colspan='8'>No batch chains detected yet.</td></tr>"
    rows = []
    for chain in chains[:120]:
        status = str(chain.get("status") or "unknown")
        review_path = str(chain.get("batch_review_path") or "")
        review_link = ""
        if review_path:
            review_link = f"<a href='{escape(_batch_review_href(chain))}'>{escape(Path(review_path).name)}</a>"
        prompt = f"{chain.get('prompt_saved_count', 0)}/{chain.get('llm_call_count', 0)}"
        warnings = ", ".join(str(item) for item in (chain.get("warnings") or []))
        plan_anchor = chain.get("plan_anchor_max")
        rows.append(
            "<tr>"
            f"<td>{escape(str(chain.get('case_id') or ''))}</td>"
            f"<td>{escape(str(chain.get('batch')))}</td>"
            f"<td><span class='status-{escape(status)}'>{escape(status)}</span></td>"
            f"<td>{review_link}</td>"
            f"<td>{escape(str(chain.get('llm_call_count', 0)))}</td>"
            f"<td><code>{escape(prompt)}</code></td>"
            f"<td>{escape(str(plan_anchor if plan_anchor is not None else ''))}</td>"
            f"<td><code>{escape(warnings)}</code></td>"
            "</tr>"
        )
    return "\n".join(rows)


def _review_stage_output_items_html(calls: list[dict[str, Any]]) -> str:
    items = []
    for call in calls[:80]:
        if not call.get("stage_output_path"):
            continue
        items.append(
            "<li>"
            f"<a href='{escape(_stage_output_href(call))}'>"
            f"#{escape(str(call.get('call_index')))} "
            f"{escape(str(call.get('stage_category') or 'other'))} "
            f"{escape(str(call.get('purpose') or 'stage output'))}</a>"
            "</li>"
        )
    return "\n".join(items) or "<li>No stage output exports detected yet.</li>"


def _write_batch_review_exports(out_dir: Path, payload: dict[str, Any]) -> None:
    chains = payload.get("batch_chains") if isinstance(payload.get("batch_chains"), list) else []
    review_dir = out_dir / "batch_reviews"
    review_dir.mkdir(exist_ok=True)
    for stale in review_dir.glob("*.md"):
        stale.unlink()
    if not chains:
        return
    for chain in chains:
        path = review_dir / Path(str(chain.get("batch_review_path") or "batch.md")).name
        path.write_text(_render_batch_review_markdown(payload, chain), encoding="utf-8")


def _render_batch_review_markdown(payload: dict[str, Any], chain: dict[str, Any]) -> str:
    lines = [
        f"# Batch Review {chain.get('batch')}",
        "",
        f"- Run: `{payload.get('out_dir')}`",
        f"- Workflow: `{payload.get('workflow_name')}`",
        f"- Case: `{chain.get('case_id') or payload.get('case_id')}`",
        f"- Status: `{chain.get('status')}`",
        f"- Warnings: `{chain.get('warnings') or []}`",
        f"- LLM calls: `{chain.get('llm_call_count', 0)}`",
        f"- Total tokens: `{chain.get('total_tokens', 0)}`",
        f"- Prompts saved: `{chain.get('prompt_saved_count', 0)}` / `{chain.get('llm_call_count', 0)}`",
        f"- Plan anchors max: `{chain.get('plan_anchor_max')}`",
        f"- Verifier statuses: `{chain.get('verifier_statuses') or []}`",
        f"- Repair statuses: `{chain.get('repair_statuses') or []}`",
        "",
        "## Recent Events",
    ]
    events = chain.get("recent_events") if isinstance(chain.get("recent_events"), list) else []
    if events:
        lines.append("| Event | Detail |")
        lines.append("|---|---|")
        for event in events:
            lines.append(f"| `{event.get('event', '')}` | `{_plain_event_detail(event)}` |")
    else:
        lines.append("- No recent events captured for this batch.")

    calls = chain.get("recent_calls") if isinstance(chain.get("recent_calls"), list) else []
    lines.extend(["", "## LLM Calls"])
    if not calls:
        lines.append("- No completed LLM calls captured for this batch.")
    for call in calls:
        stage_output = ""
        if call.get("stage_output_path"):
            stage_output = f"../stage_outputs/{Path(str(call.get('stage_output_path'))).name}"
        lines.extend(
            [
                "",
                f"### #{call.get('call_index')} {call.get('stage_category')} `{call.get('purpose')}`",
                "",
                f"- Total tokens: `{call.get('total_tokens', 0)}`",
                f"- Completion chars: `{call.get('completion_chars', 0)}`",
                f"- Prompt saved: `{bool(call.get('prompt_available'))}`",
                f"- Prompt chars: `{call.get('prompt_chars', 0)}`",
                f"- Stage output: `{stage_output or 'unavailable'}`",
                "",
                "```text",
                str(call.get("text_preview") or "").strip(),
                "```",
            ]
        )
    lines.append("")
    return "\n".join(lines)


def _batch_review_filename(label: str, *, case_id: str | None = None) -> str:
    start, end = _batch_bounds(label)
    prefix = f"{_safe_filename(case_id)}__" if case_id else ""
    if start is not None and end is not None:
        return f"{prefix}{start:03d}_{end:03d}.md"
    return f"{prefix}{_safe_filename(label)}.md"


def _event_counts_html(event_counts: dict[str, Any]) -> str:
    if not event_counts:
        return "<tr><td colspan='2'>No events found.</td></tr>"
    rows = []
    for event, count in sorted(event_counts.items(), key=lambda item: (-int(item[1]), item[0])):
        rows.append(
            "<tr>"
            f"<td><code>{escape(str(event))}</code></td>"
            f"<td>{escape(str(count))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _active_llm_calls_html(calls: list[dict[str, Any]]) -> str:
    if not calls:
        return "<tr><td colspan='5'>No active LLM calls detected.</td></tr>"
    rows = []
    for call in calls:
        rows.append(
            "<tr>"
            f"<td>{escape(str(call.get('call_index')))}</td>"
            f"<td><code>{escape(str(call.get('purpose')))}</code></td>"
            f"<td>{escape(str(call.get('timestamp') or ''))}</td>"
            f"<td>{escape(str(call.get('prompt_chars') or ''))}</td>"
            f"<td>{escape(str(call.get('max_tokens') or ''))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _stage_timeline_html(events: list[dict[str, Any]]) -> str:
    if not events:
        return "<tr><td colspan='3'>No stage events found.</td></tr>"
    rows = []
    for item in events[-80:]:
        rows.append(
            "<tr>"
            f"<td>{escape(str(item.get('timestamp') or ''))}</td>"
            f"<td><code>{escape(str(item.get('event') or ''))}</code></td>"
            f"<td>{escape(_plain_event_detail(item))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _stage_timeline(trace: list[dict[str, Any]], *, limit: int = 160) -> list[dict[str, Any]]:
    keys = [
        "timestamp",
        "event",
        "record_key",
        "call_index",
        "purpose",
        "batch",
        "episode",
        "phase",
        "source",
        "accepted",
        "reason",
        "score",
        "valid_json",
        "skip_reason",
        "prompt_chars",
        "completion_chars",
        "max_tokens",
    ]
    rows: list[dict[str, Any]] = []
    for item in trace[-limit:]:
        row = {key: item.get(key) for key in keys if key in item}
        usage = item.get("usage")
        if isinstance(usage, dict) and "total_tokens" in usage:
            row["total_tokens"] = usage.get("total_tokens")
        rows.append(row)
    return rows


def _active_llm_calls(trace: list[dict[str, Any]]) -> list[dict[str, Any]]:
    starts: dict[tuple[str, str, str], dict[str, Any]] = {}
    closed: set[tuple[str, str, str]] = set()
    for item in trace:
        event = str(item.get("event") or "")
        if event == "llm_call_start":
            key = _llm_call_key(item)
            starts[key] = item
        elif event in {"llm_call_end", "llm_checkpoint_replay"}:
            closed.add(_llm_call_key(item))
    active = []
    for key, item in starts.items():
        if key in closed:
            continue
        active.append(
            {
                "timestamp": item.get("timestamp"),
                "record_key": item.get("record_key"),
                "call_index": item.get("call_index"),
                "purpose": item.get("purpose"),
                "prompt_chars": item.get("prompt_chars"),
                "max_tokens": item.get("max_tokens"),
                "temperature": item.get("temperature"),
            }
        )
    return active


def _llm_call_key(item: dict[str, Any]) -> tuple[str, str, str]:
    call_index = item.get("call_index")
    return (
        str(item.get("record_key") or ""),
        str(call_index if call_index is not None else ""),
        str(item.get("purpose") or ""),
    )


def _markdown_event_detail(item: dict[str, Any]) -> str:
    return "`" + _plain_event_detail(item).replace("`", "\\`") + "`"


def _plain_event_detail(item: dict[str, Any]) -> str:
    parts = []
    for key in [
        "purpose",
        "batch",
        "episode",
        "phase",
        "source",
        "accepted",
        "reason",
        "score",
        "valid_json",
        "skip_reason",
        "total_tokens",
        "completion_chars",
    ]:
        if key in item and item.get(key) not in (None, ""):
            parts.append(f"{key}={item.get(key)}")
    return ", ".join(parts)


_STAGE_ORDER = ["planning", "header", "rollout", "verifier", "repair", "judge", "storage", "state", "other"]
_STAGE_TITLES = {
    "planning": "Planning Contract",
    "header": "Header Export",
    "rollout": "Batch Rollout",
    "verifier": "Verifier Logic",
    "repair": "Repair Closure",
    "judge": "Judge",
    "storage": "Storage",
    "state": "Continuity State",
    "other": "Other",
}
_STAGE_FLAG_MAP = {
    "planning": {
        "per_episode_plan_missing:all_plan_anchors_zero",
        "per_episode_plan_partial",
    },
    "header": {
        "header_contract_failed:missing_story_outline",
        "required_element_progression_failed",
    },
    "rollout": {
        "per_episode_plan_missing:all_plan_anchors_zero",
        "per_episode_plan_partial",
    },
    "verifier": {
        "semantic_retry_unverified",
        "semantic_ledger_partial_coverage",
        "llm_checker_json_invalid",
    },
    "repair": {
        "repair_attempt_rejected",
    },
    "storage": {
        "checkpoint_prompts_missing:all",
        "checkpoint_prompts_missing:partial",
    },
    "state": {
        "ledger_fields_unmaintained",
    },
}
_FAIL_FLAGS = {
    "header_contract_failed:missing_story_outline",
    "per_episode_plan_missing:all_plan_anchors_zero",
    "llm_checker_json_invalid",
    "repair_attempt_rejected",
    "checkpoint_prompts_missing:all",
}


def _stage_cards(
    *,
    trace: list[dict[str, Any]],
    calls: list[dict[str, Any]],
    flags: list[str],
    judge: dict[str, Any],
    judge_issues: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Any]] = {}
    for stage in _STAGE_ORDER:
        grouped[stage] = {"events": [], "calls": []}

    for call in calls:
        stage = str(call.get("stage_category") or "other")
        grouped.setdefault(stage, {"events": [], "calls": []})["calls"].append(call)

    for event in trace:
        stage = _event_stage_category(event)
        grouped.setdefault(stage, {"events": [], "calls": []})["events"].append(event)

    for stage, stage_flags in _STAGE_FLAG_MAP.items():
        if any(flag in flags for flag in stage_flags):
            grouped.setdefault(stage, {"events": [], "calls": []})

    if judge or judge_issues:
        grouped.setdefault("judge", {"events": [], "calls": []})

    cards = []
    for stage in _STAGE_ORDER:
        data = grouped.get(stage) or {"events": [], "calls": []}
        events = data.get("events") or []
        stage_calls = data.get("calls") or []
        stage_flags = [flag for flag in flags if flag in _STAGE_FLAG_MAP.get(stage, set())]
        if not events and not stage_calls and not stage_flags and stage != "judge":
            continue
        call_count = len(stage_calls)
        prompt_saved = sum(1 for call in stage_calls if call.get("prompt_available"))
        total_tokens = sum(int(call.get("total_tokens") or 0) for call in stage_calls)
        latest = events[-1] if events else {}
        status = _stage_status(
            stage=stage,
            events=events,
            flags=stage_flags,
            judge=judge,
            judge_issues=judge_issues,
        )
        cards.append(
            {
                "stage": stage,
                "title": _STAGE_TITLES.get(stage, stage.title()),
                "status": status,
                "event_count": len(events),
                "llm_call_count": call_count,
                "total_tokens": total_tokens,
                "prompt_saved_count": prompt_saved,
                "prompt_missing_count": max(0, call_count - prompt_saved),
                "flags": stage_flags,
                "latest_event": _compact_event(latest) if latest else {},
                "details": _stage_details(
                    stage=stage,
                    events=events,
                    calls=stage_calls,
                    flags=stage_flags,
                    judge=judge,
                    judge_issues=judge_issues,
                ),
                "recent_calls": stage_calls[-4:],
            }
        )
    return cards


def _event_stage_category(event: dict[str, Any]) -> str:
    purpose = str(event.get("purpose") or "")
    if purpose:
        return _stage_category(purpose)
    name = str(event.get("event") or "").lower()
    if name in {"judge_start", "judge_end", "judge_skipped"}:
        return "judge"
    if name in {"record_written", "record_resume_skipped", "run_initialized"}:
        return "storage"
    if "planning_contract" in name:
        return "planning"
    if "header" in name:
        return "header"
    if "repair" in name or "retry" in name:
        return "repair"
    if "verifier" in name or "semantic" in name or "reconciliation" in name or "checker" in name:
        return "verifier"
    if "episode_batch_context" in name or "episode_batch_rollout" in name:
        return "rollout"
    if "continuity" in name or "ledger" in name:
        return "state"
    return "other"


def _stage_status(
    *,
    stage: str,
    events: list[dict[str, Any]],
    flags: list[str],
    judge: dict[str, Any],
    judge_issues: list[dict[str, Any]],
) -> str:
    if any(event.get("event") == "llm_call_start" for event in events) and not any(
        event.get("event") in {"llm_call_end", "llm_checkpoint_replay"} for event in events
    ):
        return "active"
    if any(flag in _FAIL_FLAGS for flag in flags):
        return "fail"
    if any(_event_is_failure(event) for event in events):
        return "fail"
    if stage == "judge":
        if judge and not judge.get("overall_score") and judge_issues:
            return "warn"
        if judge:
            return "ok"
    if any(_event_is_warning(event) for event in events) or flags:
        return "warn"
    if events or stage != "judge":
        return "ok"
    return "unknown"


def _event_is_failure(event: dict[str, Any]) -> bool:
    name = str(event.get("event") or "").lower()
    status = str(event.get("status") or "").lower()
    if event.get("accepted") is False or event.get("valid") is False:
        return True
    if "failed" in name or "invalid_json" in name:
        return True
    return status == "rejected"


def _event_is_warning(event: dict[str, Any]) -> bool:
    name = str(event.get("event") or "").lower()
    status = str(event.get("status") or "").lower()
    if "skipped" in name or "skip" in str(event.get("reason") or "").lower():
        return True
    return status in {"accepted_unverified", "needs_repair"}


def _stage_details(
    *,
    stage: str,
    events: list[dict[str, Any]],
    calls: list[dict[str, Any]],
    flags: list[str],
    judge: dict[str, Any],
    judge_issues: list[dict[str, Any]],
) -> list[str]:
    details = []
    if calls:
        details.append(f"{len(calls)} completed LLM calls, {sum(int(call.get('total_tokens') or 0) for call in calls)} tokens.")
    if events:
        counts = Counter(str(event.get("event") or "unknown") for event in events)
        common = ", ".join(f"{name} x{count}" for name, count in counts.most_common(4))
        details.append(f"Observed events: {common}.")
    if flags:
        details.append("Flags: " + ", ".join(flags) + ".")
    if stage == "judge":
        if judge.get("overall_score") is not None:
            details.append(f"Judge score: {judge.get('overall_score')}.")
        if judge_issues:
            severities = Counter(str(issue.get("severity") or "unknown") for issue in judge_issues)
            details.append("Judge issues: " + ", ".join(f"{name} x{count}" for name, count in severities.items()) + ".")
    return details[:6]


def _compact_event(event: dict[str, Any]) -> dict[str, Any]:
    if not event:
        return {}
    keys = [
        "timestamp",
        "event",
        "purpose",
        "batch",
        "episode",
        "source",
        "status",
        "accepted",
        "valid",
        "valid_json",
        "reason",
        "score",
    ]
    row = {key: event.get(key) for key in keys if key in event}
    usage = event.get("usage")
    if isinstance(usage, dict) and "total_tokens" in usage:
        row["total_tokens"] = usage.get("total_tokens")
    return row


def _batch_chains(*, trace: list[dict[str, Any]], calls: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], dict[str, Any]] = {}
    known_labels_by_record: dict[str, set[str]] = {}
    for call in calls:
        identity = _diagnostic_record_identity(call)
        label = _purpose_batch_label(str(call.get("purpose") or ""))
        if label:
            known_labels_by_record.setdefault(identity, set()).add(label)
    for event in trace:
        identity = _diagnostic_record_identity(event)
        label = _event_batch_label(event)
        if label:
            known_labels_by_record.setdefault(identity, set()).add(label)
    for event in trace:
        identity = _diagnostic_record_identity(event)
        label = _event_batch_label(event)
        if not label:
            label = _batch_label_for_episode(event.get("episode"), known_labels_by_record.get(identity, set()))
        if not label:
            continue
        grouped.setdefault((identity, label), {"events": [], "calls": []})["events"].append(event)
    for call in calls:
        identity = _diagnostic_record_identity(call)
        label = _purpose_batch_label(str(call.get("purpose") or ""))
        if not label:
            continue
        grouped.setdefault((identity, label), {"events": [], "calls": []})["calls"].append(call)

    chains = []
    identities = {identity for identity, _label in grouped}
    multi_record = len(identities) > 1
    for (identity, label), data in sorted(
        grouped.items(),
        key=lambda item: (_diagnostic_case_id(item[0][0]), _batch_sort_key(item[0][1])),
    ):
        events = data.get("events") or []
        batch_calls = data.get("calls") or []
        case_id = _diagnostic_case_id(identity)
        plan_values = [
            int(event.get("plan_anchors") or 0)
            for event in events
            if "plan_anchors" in event
        ]
        verifier_events = [
            event
            for event in events
            if _event_stage_category(event) == "verifier"
            or str(event.get("event") or "") in {"batch_verifier_done"}
        ]
        repair_events = [
            event
            for event in events
            if _event_stage_category(event) == "repair"
            or str(event.get("event") or "") in {"repair_outcome", "episode_batch_repair_request"}
        ]
        rollout_events = [
            event
            for event in events
            if str(event.get("event") or "") in {"episode_batch_context", "episode_batch_rollout"}
        ]
        warnings = _batch_chain_warnings(
            label=label,
            events=events,
            calls=batch_calls,
            plan_values=plan_values,
            verifier_events=verifier_events,
            repair_events=repair_events,
            rollout_events=rollout_events,
        )
        status = _batch_chain_status(warnings)
        call_stage_counts = Counter(str(call.get("stage_category") or "other") for call in batch_calls)
        start_episode, end_episode = _batch_bounds(label)
        chains.append(
            {
                "batch": label,
                "case_id": case_id,
                "record_key": identity if "|" in identity else "",
                "start_episode": start_episode,
                "end_episode": end_episode,
                "batch_review_path": str(
                    Path("batch_reviews")
                    / _batch_review_filename(label, case_id=case_id if multi_record else None)
                ),
                "status": status,
                "warnings": warnings,
                "event_count": len(events),
                "llm_call_count": len(batch_calls),
                "call_stage_counts": dict(call_stage_counts),
                "total_tokens": sum(int(call.get("total_tokens") or 0) for call in batch_calls),
                "prompt_saved_count": sum(1 for call in batch_calls if call.get("prompt_available")),
                "prompt_missing_count": sum(1 for call in batch_calls if not call.get("prompt_available")),
                "plan_anchor_max": max(plan_values) if plan_values else None,
                "plan_anchor_min": min(plan_values) if plan_values else None,
                "rollout_event_count": len(rollout_events),
                "verifier_event_count": len(verifier_events),
                "repair_event_count": len(repair_events),
                "verifier_statuses": _event_statuses(verifier_events),
                "repair_statuses": _event_statuses(repair_events),
                "latest_event": _compact_event(events[-1]) if events else {},
                "recent_events": [_compact_event(event) for event in events[-6:]],
                "recent_calls": batch_calls[-6:],
            }
        )
    return chains


def _diagnostic_record_identity(item: dict[str, Any]) -> str:
    record_key = str(item.get("record_key") or "").strip()
    if record_key:
        return record_key
    case_id = str(item.get("case_id") or "").strip()
    return case_id or "unknown"


def _diagnostic_case_id(identity: str) -> str:
    text = str(identity or "")
    parts = text.split("|")
    if len(parts) >= 2 and parts[1]:
        return parts[1]
    return text or "unknown"


def _batch_chain_warnings(
    *,
    label: str,
    events: list[dict[str, Any]],
    calls: list[dict[str, Any]],
    plan_values: list[int],
    verifier_events: list[dict[str, Any]],
    repair_events: list[dict[str, Any]],
    rollout_events: list[dict[str, Any]],
) -> list[str]:
    warnings: list[str] = []
    if plan_values and max(plan_values) <= 0:
        warnings.append("missing_or_zero_plan_anchors")
    if any(str(event.get("event") or "") == "semantic_ledger_delta_skipped" and event.get("source") == "retry" for event in events):
        warnings.append("retry_semantic_check_skipped")
    if any("invalid_json" in str(event.get("event") or "") or event.get("valid_json") is False for event in events):
        warnings.append("verifier_invalid_json")
    if any(event.get("accepted") is False for event in repair_events):
        warnings.append("repair_rejected")
    if any(str(event.get("status") or "") == "rejected" for event in events):
        warnings.append("repair_or_verifier_rejected")
    if any(
        str(event.get("event") or "") == "episode_batch_hard_failed"
        or event.get("hard_failed") is True
        for event in events
    ):
        warnings.append("batch_hard_failed")
    if any(str(event.get("status") or "") == "accepted_unverified" for event in events):
        warnings.append("accepted_unverified")
    if _batch_has_active_call(label, events):
        warnings.append("active_llm_call")
    if rollout_events and not verifier_events and not any(str(call.get("stage_category") or "") == "verifier" for call in calls):
        warnings.append("no_verifier_observed")
    return warnings


def _batch_chain_status(warnings: list[str]) -> str:
    if "active_llm_call" in warnings:
        return "active"
    hard = {
        "missing_or_zero_plan_anchors",
        "verifier_invalid_json",
        "repair_rejected",
        "repair_or_verifier_rejected",
        "batch_hard_failed",
    }
    if any(item in hard for item in warnings):
        return "fail"
    if warnings:
        return "warn"
    return "ok"


def _event_statuses(events: list[dict[str, Any]]) -> list[str]:
    statuses = []
    for event in events:
        status = event.get("status")
        if status not in (None, ""):
            statuses.append(str(status))
            continue
        if event.get("accepted") is False:
            statuses.append("rejected")
        elif event.get("accepted") is True:
            statuses.append("accepted")
        elif event.get("valid_json") is False:
            statuses.append("invalid_json")
    return statuses


def _batch_has_active_call(label: str, events: list[dict[str, Any]]) -> bool:
    starts = [
        _llm_call_key(event)
        for event in events
        if event.get("event") == "llm_call_start" and _event_batch_label(event) == label
    ]
    if not starts:
        return False
    closed = {
        _llm_call_key(event)
        for event in events
        if event.get("event") in {"llm_call_end", "llm_checkpoint_replay"} and _event_batch_label(event) == label
    }
    return any(key not in closed for key in starts)


def _event_batch_label(event: dict[str, Any]) -> str:
    batch = event.get("batch")
    if batch not in (None, ""):
        return _normalize_batch_label(batch)
    purpose = str(event.get("purpose") or "")
    return _purpose_batch_label(purpose)


def _purpose_batch_label(purpose: str) -> str:
    value = str(purpose or "")
    patterns = [
        r"batch[_-](\d+)[_-](\d+)",
        r"delta[_-](\d+)[_-](\d+)",
        r"verifier[_-](\d+)[_-](\d+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, value)
        if match:
            return f"{int(match.group(1))}-{int(match.group(2))}"
    return ""


def _normalize_batch_label(value: Any) -> str:
    text = str(value or "").strip()
    match = re.search(r"(\d+)\D+(\d+)", text)
    if match:
        return f"{int(match.group(1))}-{int(match.group(2))}"
    match = re.search(r"(\d+)", text)
    if match:
        index = int(match.group(1))
        return f"{index}-{index}"
    return text


def _batch_bounds(label: str) -> tuple[int | None, int | None]:
    match = re.match(r"^(\d+)-(\d+)$", str(label or ""))
    if not match:
        return None, None
    return int(match.group(1)), int(match.group(2))


def _batch_sort_key(label: str) -> tuple[int, int, str]:
    start, end = _batch_bounds(label)
    return (start if start is not None else 10_000, end if end is not None else 10_000, str(label))


def _batch_label_for_episode(episode: Any, labels: set[str]) -> str:
    try:
        value = int(episode)
    except (TypeError, ValueError):
        return ""
    matches = []
    for label in labels:
        start, end = _batch_bounds(label)
        if start is None or end is None:
            continue
        if start <= value <= end:
            matches.append((end - start, start, label))
    if not matches:
        return f"{value}-{value}"
    return sorted(matches)[0][2]


def _diagnostic_flags(
    *,
    summary: dict[str, Any],
    final_surface_reasons: list[str],
    plan_anchor_rows: list[dict[str, Any]],
    zero_plan_episodes: list[Any],
    semantic_skips: list[dict[str, Any]],
    retry_done: list[dict[str, Any]],
    retry_skips: list[dict[str, Any]],
    invalid_json: list[dict[str, Any]],
    rejected_repairs: list[dict[str, Any]],
    empty_ledger_fields: list[str],
    prompt_visibility: dict[str, Any],
) -> list[str]:
    flags: list[str] = []
    if any(reason.startswith("missing:故事大纲") or reason == "missing_heading:故事大纲" for reason in final_surface_reasons):
        flags.append("header_contract_failed:missing_story_outline")
    if any(reason.startswith("missing_required:") for reason in final_surface_reasons):
        flags.append("required_element_progression_failed")
    if plan_anchor_rows and len(zero_plan_episodes) == len(plan_anchor_rows):
        flags.append("per_episode_plan_missing:all_plan_anchors_zero")
    elif zero_plan_episodes:
        flags.append("per_episode_plan_partial")
    if retry_done and retry_skips:
        flags.append("semantic_retry_unverified")
    if semantic_skips:
        flags.append("semantic_ledger_partial_coverage")
    if invalid_json:
        flags.append("llm_checker_json_invalid")
    if rejected_repairs:
        flags.append("repair_attempt_rejected")
    if empty_ledger_fields:
        flags.append("ledger_fields_unmaintained")
    if prompt_visibility.get("call_count") and prompt_visibility.get("missing_prompt_count"):
        if prompt_visibility.get("missing_prompt_count") == prompt_visibility.get("call_count"):
            flags.append("checkpoint_prompts_missing:all")
        else:
            flags.append("checkpoint_prompts_missing:partial")
    production_tokens = int(summary.get("production_tokens") or 0)
    if production_tokens >= 300_000:
        flags.append("high_generation_cost")
    return flags


def _recommendations(flags: list[str]) -> list[str]:
    advice = []
    if "per_episode_plan_missing:all_plan_anchors_zero" in flags:
        advice.append("Stop rollout when `分集信息量计划` is missing; repair or deterministically extract per-episode plans before generating episodes.")
    if "header_contract_failed:missing_story_outline" in flags:
        advice.append("Move title/theme/roles/outline/episode plan into structured export fields and run header-only repair before rollout.")
    if "semantic_retry_unverified" in flags:
        advice.append("After a retry caused by semantic conflict, run a cheap semantic confirmation on the rewritten batch before accepting it.")
    if "semantic_ledger_partial_coverage" in flags:
        advice.append("Use semantic checks selectively on hard transition points, not broad interval skips that leave known-risk batches unchecked.")
    if "llm_checker_json_invalid" in flags:
        advice.append("Harden checker protocol with JSON-only extraction retries or downgrade invalid checker output to unresolved, visible state.")
    if "ledger_fields_unmaintained" in flags:
        advice.append("Remove or demote ledger fields that are not actively maintained; keep the state surface small and auditable.")
    if "high_generation_cost" in flags:
        advice.append("Spend tokens on per-episode plan, local closure, and retry verification before adding more ledger categories.")
    if "checkpoint_prompts_missing:all" in flags:
        advice.append("This run cannot fully prove what completed LLM stages saw; use it for diagnosis, but require prompt-saved checkpoints for future architecture claims.")
    if "checkpoint_prompts_missing:partial" in flags:
        advice.append("Treat missing checkpoint prompts as a visibility regression; every completed generator LLM call should save system/user prompts.")
    return advice


def _checkpoint_call_table(
    checkpoints: list[dict[str, Any]],
    *,
    stage_outputs_dir: Path | None = None,
) -> list[dict[str, Any]]:
    rows = []
    for item in checkpoints:
        usage = item.get("usage") or {}
        purpose = str(item.get("purpose") or "")
        text = str(item.get("text") or "")
        stage = _stage_category(purpose)
        call_index = int(item.get("call_index") or 0)
        system = item.get("system")
        user = item.get("user")
        prompt_available = bool(str(system or "").strip() or str(user or "").strip())
        prompt_chars = int(item.get("prompt_chars") or (len(str(system or "")) + len(str(user or ""))))
        stage_output_path = None
        if stage_outputs_dir is not None:
            record_key = str(item.get("record_key") or "")
            candidate = stage_outputs_dir / _stage_output_filename(call_index, stage, purpose, record_key=record_key)
            legacy_candidate = stage_outputs_dir / _stage_output_filename(call_index, stage, purpose)
            if candidate.exists():
                stage_output_path = str(candidate)
            elif legacy_candidate.exists():
                stage_output_path = str(legacy_candidate)
        rows.append(
            {
                "record_key": str(item.get("record_key") or ""),
                "case_id": _diagnostic_case_id(str(item.get("record_key") or "")),
                "call_index": item.get("call_index"),
                "purpose": purpose,
                "stage_category": stage,
                "total_tokens": int(usage.get("total_tokens") or 0),
                "completion_chars": int(item.get("completion_chars") or 0),
                "text_chars": len(text),
                "text_preview": _preview_text(text),
                "prompt_available": prompt_available,
                "prompt_chars": prompt_chars,
                "stage_output_path": stage_output_path,
            }
        )
    return rows


def _prompt_visibility_summary(calls: list[dict[str, Any]]) -> dict[str, Any]:
    missing = [
        {
            "call_index": call.get("call_index"),
            "purpose": call.get("purpose"),
            "stage_category": call.get("stage_category"),
        }
        for call in calls
        if not call.get("prompt_available")
    ]
    call_count = len(calls)
    missing_count = len(missing)
    return {
        "call_count": call_count,
        "saved_prompt_count": max(0, call_count - missing_count),
        "missing_prompt_count": missing_count,
        "missing_prompt_calls": missing[:20],
    }


def _write_stage_output_exports_from_checkpoints(out_dir: Path) -> None:
    checkpoints = _read_jsonl(out_dir / "llm_checkpoint.jsonl")
    if not checkpoints:
        return
    stage_outputs = out_dir / "stage_outputs"
    stage_outputs.mkdir(exist_ok=True)
    for item in checkpoints:
        purpose = str(item.get("purpose") or "stage")
        stage = _stage_category(purpose)
        call_index = int(item.get("call_index") or 0)
        usage = item.get("usage") if isinstance(item.get("usage"), dict) else {}
        system_prompt = str(item.get("system") or "[prompt unavailable in this checkpoint]")
        user_prompt = str(item.get("user") or "[prompt unavailable in this checkpoint]")
        path = stage_outputs / _stage_output_filename(
            call_index,
            stage,
            purpose,
            record_key=str(item.get("record_key") or ""),
        )
        body = (
            f"# LLM Stage Output {call_index}\n\n"
            f"- Record key: `{item.get('record_key', '')}`\n"
            f"- Stage: `{stage}`\n"
            f"- Purpose: `{purpose}`\n"
            f"- Model: `{item.get('model', '')}`\n"
            "- Exported from checkpoint: `true`\n"
            f"- Prompt chars: `{item.get('prompt_chars', '')}`\n"
            f"- Completion chars: `{item.get('completion_chars', '')}`\n"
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
            f"{str(item.get('text') or '').rstrip()}\n"
            "```\n"
        )
        path.write_text(body, encoding="utf-8")


def _stage_category(purpose: str) -> str:
    value = purpose.lower()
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


def _stage_output_filename(call_index: int, stage: str, purpose: str, *, record_key: str = "") -> str:
    prefix = f"{_safe_filename(record_key, limit=80)}__" if str(record_key or "").strip() else ""
    return f"{prefix}{call_index:03d}_{stage}_{_safe_filename(purpose)}.md"


def _safe_filename(value: str, *, limit: int = 96) -> str:
    safe = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in str(value or "stage"))
    safe = "_".join(part for part in safe.split("_") if part)
    return (safe or "stage")[:limit]


def _preview_text(text: str, *, limit: int = 2400) -> str:
    text = str(text or "").strip()
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "\n...[truncated]"


def _final_surface_reasons(record: dict[str, Any], trace: list[dict[str, Any]]) -> list[str]:
    metadata = record.get("workflow_metadata") or {}
    reasons = metadata.get("final_surface_reasons")
    if isinstance(reasons, list):
        return [str(reason) for reason in reasons]
    final = _last_event(trace, "search_final_verifier")
    if final and isinstance(final.get("reasons"), list):
        return [str(reason) for reason in final["reasons"]]
    return []


def _last_event(trace: list[dict[str, Any]], event: str) -> dict[str, Any]:
    for item in reversed(trace):
        if item.get("event") == event:
            return item
    return {}


def _read_json(path: Path, *, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            rows.append(payload)
    return rows


def _usage_total(record: dict[str, Any], key: str) -> int:
    usage = record.get(key) or {}
    return int(usage.get("total_tokens") or 0)


def _is_empty_ledger_value(value: Any) -> bool:
    if value is None:
        return True
    if value == "":
        return True
    if value == [] or value == {}:
        return True
    return False
