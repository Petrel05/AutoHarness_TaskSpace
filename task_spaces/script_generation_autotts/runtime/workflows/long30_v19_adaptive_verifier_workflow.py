from __future__ import annotations

import json
from typing import Any

from workflows import long30_v18_invariant_workflow as _v18_workflow


NAME = "long30_v19_adaptive_verifier"

SYSTEM = (
    "你是中文长篇短剧 workflow 执行器。先锁定可审计规划，再按两集一批生成正文。"
    "当前版本使用压缩状态包和风险调度校验；不得输出元说明或把检查意见写入剧本。"
)


def run(case, llm, beta, ctx):
    """Run the proven v18 contract engine with a bounded verifier scheduler.

    v18 remains an explicit dependency so formal long30 runs snapshot the full
    engine. Patches are installed only for this call and restored afterwards.
    """

    original_schedule = _v18_workflow._schedule
    original_verify = _v18_workflow._verify_and_maybe_repair_batch
    original_system = _v18_workflow.SYSTEM
    original_name = _v18_workflow.NAME

    def scheduled(case_arg, beta_arg):
        schedule = original_schedule(case_arg, beta_arg)
        schedule.update(
            {
                "verifier_policy": "adaptive_compact_v1",
                "full_verifier_interval_batches": 4,
                "light_verifier_max_tokens": 760,
                "verifier_max_tokens": 1050,
                "verifier_retry_max_tokens": 650,
                "batch_repair_attempts": 2,
                "total_repair_attempt_budget": 6,
            }
        )
        return schedule

    def adaptive_verify(**kwargs):
        return _verify_and_maybe_repair_batch_adaptive(
            original_verify=original_verify,
            **kwargs,
        )

    _v18_workflow._schedule = scheduled
    _v18_workflow._verify_and_maybe_repair_batch = adaptive_verify
    _v18_workflow.SYSTEM = SYSTEM
    _v18_workflow.NAME = NAME
    try:
        result = _v18_workflow.run(case, llm, beta, ctx)
        if hasattr(result, "metadata"):
            result.metadata["strategy"] = NAME
            result.metadata["verifier_policy"] = "adaptive_compact_v1"
            result.metadata["full_verifier_batches"] = list(getattr(ctx, "_v19_full_verifier_batches", []))
            result.metadata["light_verifier_batches"] = list(getattr(ctx, "_v19_light_verifier_batches", []))
            result.metadata["repair_attempts_used"] = int(getattr(ctx, "_v19_repairs_used", 0))
            result.metadata["repair_attempt_budget"] = int(
                result.metadata.get("schedule", {}).get("total_repair_attempt_budget", 6)
            )
        return result
    finally:
        _v18_workflow._schedule = original_schedule
        _v18_workflow._verify_and_maybe_repair_batch = original_verify
        _v18_workflow.SYSTEM = original_system
        _v18_workflow.NAME = original_name


def _verify_and_maybe_repair_batch_adaptive(
    *,
    original_verify,
    llm,
    ctx,
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    raw_batch: str,
    schedule: dict[str, Any],
):
    batch_text = _v18_workflow._sanitize_batch_text(raw_batch).strip()
    local_reasons = _v18_workflow._local_batch_reasons(
        batch_text,
        batch_indices,
        min_zh_chars=schedule["episode_min_zh_chars"],
    )
    mode, reasons = _select_verifier_mode(
        batch_indices=batch_indices,
        episode_count=int(schedule["episode_count"]),
        local_reasons=local_reasons,
        schedule=schedule,
        previous_status=str(getattr(ctx, "_v19_last_verifier_status", "")),
    )
    label = _v18_workflow._batch_label(batch_indices)
    ctx.record("adaptive_verifier_route", batch=label, mode=mode, reasons=reasons)

    if mode == "light":
        verdict = _run_light_batch_verifier(
            llm=llm,
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=batch_text,
            schedule=schedule,
        )
        verdict["verifier_mode"] = "light"
        verdict["local_reasons"] = local_reasons
        verdict["local_integrity_ok"] = not local_reasons
        ctx.record(
            "batch_verifier_done",
            batch=label,
            source="adaptive_light",
            mode="light",
            status=verdict.get("status"),
            valid_json=verdict.get("valid_json"),
            issue_count=len(verdict.get("issues") or []),
            local_reasons=local_reasons,
        )
        _append_ctx_list(ctx, "_v19_light_verifier_batches", label)
        if _v18_workflow._verifier_accepts(verdict) and not local_reasons:
            ctx._v19_last_verifier_status = verdict.get("status")
            return batch_text, verdict, []

        # A light verifier may escalate, but never repairs by itself. This keeps
        # semantic repair decisions on the proven full verifier path.
        ctx.record(
            "adaptive_verifier_escalation",
            batch=label,
            from_mode="light",
            reason="hard_issue_or_local_integrity",
        )

    _append_ctx_list(ctx, "_v19_full_verifier_batches", label)
    bounded_schedule = dict(schedule)
    used = int(getattr(ctx, "_v19_repairs_used", 0))
    total_budget = int(schedule.get("total_repair_attempt_budget", 6))
    remaining = max(0, total_budget - used)
    bounded_schedule["batch_repair_attempts"] = min(
        int(schedule.get("batch_repair_attempts", 2)),
        remaining,
    )
    ctx.record(
        "repair_budget_status",
        batch=label,
        used=used,
        remaining=remaining,
        per_batch_attempts=bounded_schedule["batch_repair_attempts"],
    )
    text, verdict, repair_events = original_verify(
        llm=llm,
        ctx=ctx,
        case=case,
        contract=contract,
        batch_indices=batch_indices,
        continuity_state=continuity_state,
        raw_batch=batch_text,
        schedule=bounded_schedule,
    )
    ctx._v19_repairs_used = used + len(repair_events)
    ctx._v19_last_verifier_status = verdict.get("status")
    verdict["verifier_mode"] = "full"
    verdict["repair_budget_remaining"] = max(0, total_budget - ctx._v19_repairs_used)
    return text, verdict, repair_events


def _select_verifier_mode(
    *,
    batch_indices: list[int],
    episode_count: int,
    local_reasons: list[str],
    schedule: dict[str, Any],
    previous_status: str = "",
) -> tuple[str, list[str]]:
    reasons: list[str] = []
    if local_reasons:
        reasons.append("local_integrity_risk")
    if batch_indices and batch_indices[0] == 1:
        reasons.append("initial_state_anchor")
    if batch_indices and batch_indices[-1] >= max(1, episode_count - 1):
        reasons.append("terminal_landing")
    interval = max(1, int(schedule.get("full_verifier_interval_batches", 4)))
    batch_size = max(1, int(schedule.get("episode_batch_size", 2)))
    ordinal = ((batch_indices[0] - 1) // batch_size) + 1 if batch_indices else 1
    if ordinal % interval == 0:
        reasons.append("scheduled_checkpoint")
    if previous_status == "accepted_unverified":
        reasons.append("previous_unverified_risk")
    return ("full", reasons) if reasons else ("light", ["low_risk_compact_check"])


def _compact_verifier_packet(
    *,
    contract: dict[str, Any],
    continuity_state: dict[str, Any],
    batch_indices: list[int],
) -> dict[str, Any]:
    plans = {
        str(idx): contract.get("episode_plan", {}).get(str(idx), {})
        for idx in batch_indices
    }
    return {
        "batch_plan": plans,
        "theme": str(contract.get("theme") or "")[:160],
        "canon_world": _v18_workflow._string_list(contract.get("canon_world") or [])[:5],
        "canon_timeline": _v18_workflow._string_list(contract.get("canon_timeline") or [])[:6],
        "global_invariants": list(contract.get("global_invariants") or [])[:10],
        "ending_obligations": _v18_workflow._string_list(contract.get("ending_obligations") or [])[:6],
        "recent_episode_memory": list(continuity_state.get("recent_episode_memory") or [])[-4:],
        "character_states": _v18_workflow._string_list(continuity_state.get("character_states") or [])[-6:],
        "relationship_phases": _v18_workflow._string_list(continuity_state.get("relationship_phases") or [])[-6:],
        "fact_assertion_index": _v18_workflow._string_list(continuity_state.get("fact_assertion_index") or [])[-12:],
        "immutable_fact_register": _v18_workflow._string_list(
            continuity_state.get("immutable_fact_register") or []
        )[-20:],
        "unresolved_obligations": _v18_workflow._string_list(
            continuity_state.get("unresolved_obligations") or []
        )[-6:],
    }


def _run_light_batch_verifier(
    *,
    llm,
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    batch_text: str,
    schedule: dict[str, Any],
) -> dict[str, Any]:
    packet = _compact_verifier_packet(
        contract=contract,
        continuity_state=continuity_state,
        batch_indices=batch_indices,
    )
    raw = llm.complete(
        system=(
            "你是长篇剧本轻量状态检查器。只输出严格 JSON，不写分析、Markdown 或剧本。"
            "只根据输入的结构化状态判断，不使用题材词表。"
        ),
        user=(
            "检查当前两集是否出现明确硬冲突，并抽取后续需要的最小状态。"
            "只有时间/身份/关系阶段/不可逆选择/角色状态/地点队伍/终局义务与已锁定事实冲突时才 needs_repair；"
            "普通细节新增、等价计划兑现或风格差异均 verified_accept。\n"
            '输出：{"status":"verified_accept|needs_repair|accepted_unverified",'
            '"issues":[{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|invariant_conflict|relationship_regression|event_target_conflict|closure_problem|verifier_uncertain",'
            '"episode":1,"description":"40字内","repair_instruction":"40字内"}],'
            '"fact_assertions":[{"kind":"first_encounter|deadline_or_window|relationship_phase|identity_reveal|major_reveal|irreversible_choice|final_state|location_time_anchor|location_or_group_state|group_membership|status_transition|obligation_payoff",'
            '"episode":1,"subject":"对象","predicate":"关系或事件","object":"对象或值","claim":"60字内","time_anchor":"","evidence_span":"24字内","stability":"hard|soft"}],'
            '"assertion_conflicts":[],"canon_deltas":[],'
            '"episode_summaries":[{"episode":1,"summary":"36字内"}]}\n'
            "issues 最多1条；每集一条 summary；fact_assertions 最多6条。\n"
            f"用户任务摘要：{_v18_workflow._short_text(case.user_prompt, 160)}\n"
            f"compact_verifier_packet：{json.dumps(packet, ensure_ascii=False, separators=(',', ':'))}\n"
            f"当前批次正文：\n{batch_text}\n"
        ),
        temperature=0.0,
        max_tokens=int(schedule.get("light_verifier_max_tokens", 760)),
        purpose=f"long30_v19_light_verifier_{batch_indices[0]}_{batch_indices[-1]}",
    )
    payload = _v18_workflow._extract_json_object(raw)
    if not isinstance(payload, dict):
        failed = _v18_workflow._verifier_protocol_failure(
            batch_indices,
            "light_verifier_invalid_json",
        )
        failed["verifier_mode"] = "light"
        return failed
    verdict = _v18_workflow._normalize_verifier_payload(payload)
    verdict["raw_valid_json"] = True
    return verdict


def _append_ctx_list(ctx, attribute: str, value: str) -> None:
    current = list(getattr(ctx, attribute, []))
    current.append(value)
    setattr(ctx, attribute, current)

