from __future__ import annotations

import json
from typing import Any

from workflows import long30_v18_invariant_workflow as _v18_workflow
from workflows import long30_v19_adaptive_verifier_workflow as _v19_workflow


NAME = "long30_v20_contract_complete_adaptive"


def run(case, llm, beta, ctx):
    """Run v19 scheduling with a canonical header and strict compact deltas."""

    original_name = _v19_workflow.NAME
    original_v18_name = _v18_workflow.NAME
    original_title_renderer = _v18_workflow._render_script_title
    original_light = _v19_workflow._run_light_batch_verifier
    original_adaptive = _v19_workflow._verify_and_maybe_repair_batch_adaptive

    def strict_adaptive(**kwargs):
        return _verify_with_contract_complete_recovery(
            original_adaptive=original_adaptive,
            **kwargs,
        )

    _v19_workflow.NAME = NAME
    _v18_workflow.NAME = NAME
    _v18_workflow._render_script_title = _v18_workflow._render_header
    _v19_workflow._run_light_batch_verifier = _run_compact_state_verifier
    _v19_workflow._verify_and_maybe_repair_batch_adaptive = strict_adaptive
    try:
        result = _v19_workflow.run(case, llm, beta, ctx)
        if hasattr(result, "metadata"):
            result.metadata["strategy"] = NAME
            result.metadata["canonical_output_contract"] = "title_theme_cast_outline_and_episodes"
            result.metadata["compact_state_protocol"] = "v20_minimal_delta_with_bounded_recovery"
        return result
    finally:
        _v19_workflow.NAME = original_name
        _v18_workflow.NAME = original_v18_name
        _v18_workflow._render_script_title = original_title_renderer
        _v19_workflow._run_light_batch_verifier = original_light
        _v19_workflow._verify_and_maybe_repair_batch_adaptive = original_adaptive


def _verify_with_contract_complete_recovery(*, original_adaptive, **kwargs):
    """Complete compact state, then bridge concrete late issues into repair."""

    text, verdict, events = original_adaptive(**kwargs)
    batch_indices = kwargs["batch_indices"]
    if _state_delta_complete(verdict, batch_indices):
        verdict["state_delta_complete"] = True
        return text, verdict, events
    recovered = _run_compact_state_recovery(
        llm=kwargs["llm"],
        case=kwargs["case"],
        contract=kwargs["contract"],
        batch_indices=batch_indices,
        continuity_state=kwargs["continuity_state"],
        batch_text=text,
        schedule=kwargs["schedule"],
        previous=verdict,
    )
    recovery_complete = _state_delta_complete(recovered, batch_indices)
    kwargs["ctx"].record(
        "compact_state_recovery",
        batch=_v18_workflow._batch_label(batch_indices),
        source_mode=verdict.get("verifier_mode"),
        status=recovered.get("status"),
        valid_json=recovered.get("valid_json"),
        complete=recovery_complete,
    )
    if recovery_complete:
        recovered["verifier_mode"] = verdict.get("verifier_mode") or "recovery"
        recovered["state_recovered"] = True
        recovered["state_delta_complete"] = True
        recovered["local_integrity_ok"] = verdict.get("local_integrity_ok", True)
        recovered["local_reasons"] = list(verdict.get("local_reasons") or [])
        if recovered.get("status") == "needs_repair":
            used = int(getattr(kwargs["ctx"], "_v19_repairs_used", 0))
            total_budget = int(kwargs["schedule"].get("total_repair_attempt_budget", 6))
            bridge_schedule = dict(kwargs["schedule"])
            bridge_schedule["late_recovery_repair_attempts"] = 1 if used < total_budget else 0
            repaired_text, repaired_verdict, repair_events = _v18_workflow._repair_batch_after_late_verdict(
                llm=kwargs["llm"],
                ctx=kwargs["ctx"],
                case=kwargs["case"],
                contract=kwargs["contract"],
                batch_indices=batch_indices,
                continuity_state=kwargs["continuity_state"],
                batch_text=text,
                verdict=recovered,
                schedule=bridge_schedule,
                source="late_state_recovery",
            )
            kwargs["ctx"]._v19_repairs_used = used + len(repair_events)
            repaired_verdict["verifier_mode"] = "full_post_recovery_repair"
            repaired_verdict["state_recovered"] = True
            repaired_verdict["state_delta_complete"] = _state_delta_complete(repaired_verdict, batch_indices)
            repaired_verdict["repair_budget_remaining"] = max(
                0,
                total_budget - int(getattr(kwargs["ctx"], "_v19_repairs_used", 0)),
            )
            kwargs["ctx"]._v19_last_verifier_status = repaired_verdict.get("status")
            return repaired_text, repaired_verdict, events + repair_events
        kwargs["ctx"]._v19_last_verifier_status = recovered.get("status")
        return text, recovered, events
    verdict["state_delta_complete"] = False
    verdict["state_recovery_failed"] = True
    if verdict.get("status") == "verified_accept":
        verdict["status"] = "accepted_unverified"
    kwargs["ctx"]._v19_last_verifier_status = verdict.get("status")
    return text, verdict, events


def _run_compact_state_verifier(
    *,
    llm,
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    batch_text: str,
    schedule: dict[str, Any],
) -> dict[str, Any]:
    packet = _v19_workflow._compact_verifier_packet(
        contract=contract,
        continuity_state=continuity_state,
        batch_indices=batch_indices,
    )
    raw = llm.complete(
        system=(
            "你是长篇剧本轻量状态检查器。只输出单个紧凑 JSON，不解释、不写 Markdown。"
            "不得使用题材词表，只比较结构化状态、当前正文和当前计划。"
        ),
        user=_compact_delta_prompt(
            case=case,
            packet=packet,
            batch_indices=batch_indices,
            batch_text=batch_text,
            recovery=False,
        ),
        temperature=0.0,
        max_tokens=int(schedule.get("light_verifier_max_tokens", 760)),
        purpose=f"long30_v20_compact_verifier_{batch_indices[0]}_{batch_indices[-1]}",
    )
    return _parse_compact_delta(raw, batch_indices)


def _run_compact_state_recovery(
    *,
    llm,
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    batch_text: str,
    schedule: dict[str, Any],
    previous: dict[str, Any],
) -> dict[str, Any]:
    packet = _v19_workflow._compact_verifier_packet(
        contract=contract,
        continuity_state=continuity_state,
        batch_indices=batch_indices,
    )
    raw = llm.complete(
        system=(
            "你是严格 JSON 状态增量恢复器。只输出单个紧凑 JSON。"
            "不得重写剧本，不得解释，不得省略每集摘要和关键状态增量。"
        ),
        user=_compact_delta_prompt(
            case=case,
            packet=packet,
            batch_indices=batch_indices,
            batch_text=batch_text,
            recovery=True,
            previous=previous,
        ),
        temperature=0.0,
        max_tokens=int(schedule.get("verifier_retry_max_tokens", 650)),
        purpose=f"long30_v20_state_recovery_{batch_indices[0]}_{batch_indices[-1]}",
    )
    verdict = _parse_compact_delta(raw, batch_indices)
    verdict["state_recovery"] = True
    return verdict


def _compact_delta_prompt(
    *,
    case,
    packet: dict[str, Any],
    batch_indices: list[int],
    batch_text: str,
    recovery: bool,
    previous: dict[str, Any] | None = None,
) -> str:
    mode = "上一检查未给出完整状态；只恢复状态增量" if recovery else "检查硬冲突并抽取最小状态增量"
    return (
        f"任务：{mode}。\n"
        '输出：{"status":"verified_accept|needs_repair|accepted_unverified",'
        '"issue":{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|invariant_conflict|relationship_regression|event_target_conflict|event_role_conflict|outcome_conflict|world_rule_conflict|verifier_uncertain",'
        '"episode":0,"description":"40字内","repair_instruction":"40字内"},'
        '"summaries":{"1":"36字内","2":"36字内"},'
        '"states":[{"episode":1,"kind":"deadline_or_window|relationship_phase|identity_reveal|major_reveal|irreversible_choice|final_state|location_time_anchor|location_or_group_state|group_membership|status_transition|obligation_payoff",'
        '"subject":"对象","claim":"60字内","stability":"hard|soft"}]}\n'
        "硬规则：summaries 必须恰好覆盖当前每一集；states 只留1-4条跨集有用状态。"
        "正文出现停止活动、失去能力、离开、死亡、失踪、销毁、关机或其他疑似不可逆状态时，"
        "必须抽取 status_transition/final_state，即使正文表达含糊；若与 packet 硬事实冲突则 needs_repair。"
        "没有具体冲突必须 verified_accept；不得输出空对象或大段分析。\n"
        f"当前集：{batch_indices}\n"
        f"用户摘要：{_v18_workflow._short_text(case.user_prompt, 120)}\n"
        f"packet：{json.dumps(packet, ensure_ascii=False, separators=(',', ':'))}\n"
        + (
            f"上一结果摘要：{json.dumps(_compact_previous(previous or {}), ensure_ascii=False, separators=(',', ':'))}\n"
            if recovery
            else ""
        )
        + f"正文：\n{batch_text}\n"
    )


def _parse_compact_delta(raw: str, batch_indices: list[int]) -> dict[str, Any]:
    payload = _v18_workflow._extract_json_object(raw)
    if not isinstance(payload, dict):
        failed = _v18_workflow._verifier_protocol_failure(batch_indices, "compact_state_invalid_json")
        failed["compact_state_protocol"] = True
        return failed

    status = str(payload.get("status") or "accepted_unverified")
    if status not in {"verified_accept", "needs_repair", "accepted_unverified"}:
        status = "accepted_unverified"
    issue = payload.get("issue") if isinstance(payload.get("issue"), dict) else {}
    issues = []
    if str(issue.get("description") or "").strip():
        issue_type = str(issue.get("type") or "").strip()
        allowed_issue_types = set(_v18_workflow.SEMANTIC_HARD_ISSUE_TYPES) | {"verifier_uncertain"}
        if issue_type not in allowed_issue_types:
            issue_type = "canon_conflict" if status == "needs_repair" else "verifier_uncertain"
        issues = [
            {
                "type": issue_type,
                "episode": int(issue.get("episode") or batch_indices[0]),
                "description": str(issue.get("description") or "")[:120],
                "repair_instruction": str(issue.get("repair_instruction") or "")[:120],
            }
        ]
    summaries_payload = payload.get("summaries") if isinstance(payload.get("summaries"), dict) else {}
    summaries = []
    for idx in batch_indices:
        value = summaries_payload.get(str(idx), summaries_payload.get(idx, ""))
        if str(value or "").strip():
            summaries.append({"episode": idx, "summary": str(value).strip()[:160]})

    assertions = []
    for item in payload.get("states") if isinstance(payload.get("states"), list) else []:
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind") or "")
        subject = str(item.get("subject") or "").strip()
        claim = str(item.get("claim") or "").strip()
        if kind not in _v18_workflow.FACT_ASSERTION_KINDS or not subject or not claim:
            continue
        assertions.append(
            {
                "kind": kind,
                "episode": int(item.get("episode") or batch_indices[0]),
                "subject": subject[:80],
                "predicate": "状态为",
                "object": claim[:80],
                "claim": claim[:160],
                "time_anchor": "",
                "evidence_span": "",
                "stability": "hard" if str(item.get("stability") or "") == "hard" else "soft",
            }
        )
    verdict = _v18_workflow._normalize_verifier_payload(
        {
            "status": status,
            "issues": issues,
            "episode_summaries": summaries,
            "fact_assertions": assertions[:4],
            "canon_deltas": [],
            "assertion_conflicts": [],
        }
    )
    verdict["raw_valid_json"] = True
    verdict["compact_state_protocol"] = True
    if not _state_delta_complete(verdict, batch_indices) and verdict.get("status") == "verified_accept":
        verdict["status"] = "accepted_unverified"
        verdict["state_delta_incomplete"] = True
    return verdict


def _state_delta_complete(verdict: dict[str, Any], batch_indices: list[int]) -> bool:
    if verdict.get("valid_json") is False or verdict.get("status") not in {"verified_accept", "needs_repair"}:
        return False
    summaries = verdict.get("episode_summaries") if isinstance(verdict.get("episode_summaries"), list) else []
    covered = {int(item.get("episode") or 0) for item in summaries if isinstance(item, dict)}
    assertions = _v18_workflow._normalize_fact_assertions(verdict.get("fact_assertions"))
    return all(idx in covered for idx in batch_indices) and bool(assertions)


def _compact_previous(previous: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": previous.get("status"),
        "valid_json": previous.get("valid_json"),
        "issues": list(previous.get("issues") or [])[:1],
        "summary_count": len(previous.get("episode_summaries") or []),
        "state_count": len(previous.get("fact_assertions") or []),
    }
