from __future__ import annotations

import json
import re
from typing import Any

from autotts_script.workflow import WorkflowResult


NAME = "long30_v17_planning_contract"


SYSTEM = (
    "你是中文长篇短剧 workflow 执行器。当前任务不是自由发挥一次写完，"
    "而是先锁定可审计的 planning_contract，再按批次写正文。"
    "不得输出元说明、不得解释工作流、不得把检查意见写进剧本。"
)

REPAIR_SYSTEM = (
    "你是中文长篇短剧局部修复器。你只能输出当前批次的剧本正文，"
    "不得输出分析、解释、自检、任务复述、JSON、Markdown 代码块或任何元说明。"
)

EPISODE_HEADING_PATTERN = re.compile(r"^第\s*([0-9一二三四五六七八九十百]+)\s*集\b(.*)$")


def run(case, llm, beta, ctx):
    schedule = _schedule(case, beta)
    ctx.record("long30_v17_start", schedule=schedule)

    raw_contract = llm.complete(
        system=SYSTEM,
        user=_planning_contract_prompt(case, schedule),
        temperature=schedule["planning_temperature"],
        max_tokens=schedule["base_planning_max_tokens"],
        purpose="long30_v17_planning_contract",
    )
    contract = _parse_planning_contract(raw_contract)
    reasons = _validate_base_contract(contract, case, schedule)
    ctx.record(
        "planning_contract_validation",
        attempt=0,
        valid=not reasons,
        reasons=reasons,
        episode_plan_count=len((contract or {}).get("episode_plan") or {}),
    )

    for attempt in range(1, schedule["planning_repair_attempts"] + 1):
        if not reasons:
            break
        raw_contract = llm.complete(
            system=SYSTEM,
            user=_planning_contract_repair_prompt(case, raw_contract, reasons, schedule),
            temperature=schedule["repair_temperature"],
            max_tokens=schedule["base_planning_max_tokens"],
            purpose=f"long30_v17_planning_contract_repair_{attempt}",
        )
        contract = _parse_planning_contract(raw_contract)
        reasons = _validate_base_contract(contract, case, schedule)
        ctx.record(
            "planning_contract_validation",
            attempt=attempt,
            valid=not reasons,
            reasons=reasons,
            episode_plan_count=len((contract or {}).get("episode_plan") or {}),
        )

    if reasons:
        ctx.record("planning_contract_failed", reasons=reasons)
        return WorkflowResult(
            script="",
            success=False,
            error="planning_contract_failed:" + ",".join(reasons),
            metadata={
                "strategy": NAME,
                "planning_contract": contract or {},
                "planning_contract_reasons": reasons,
            },
        )

    if _episode_plan_needs_segments(contract, schedule):
        segment_plan, segment_reasons = _build_episode_plan_segments(
            llm=llm,
            ctx=ctx,
            case=case,
            contract=contract,
            schedule=schedule,
        )
        if segment_reasons:
            ctx.record("planning_contract_failed", reasons=segment_reasons)
            return WorkflowResult(
                script="",
                success=False,
                error="planning_contract_failed:" + ",".join(segment_reasons),
                metadata={
                    "strategy": NAME,
                    "planning_contract": contract or {},
                    "planning_contract_reasons": segment_reasons,
                },
            )
        contract["episode_plan"] = segment_plan

    contract = _reconcile_planning_contract(
        llm=llm,
        ctx=ctx,
        case=case,
        contract=contract,
        schedule=schedule,
    )
    reconciliation_reasons = _string_list(contract.pop("_planning_reconciliation_reasons", []))
    if reconciliation_reasons:
        ctx.record("planning_contract_failed", reasons=reconciliation_reasons)
        return WorkflowResult(
            script="",
            success=False,
            error="planning_reconciliation_failed:" + ",".join(reconciliation_reasons),
            metadata={
                "strategy": NAME,
                "planning_contract": contract or {},
                "planning_contract_reasons": reconciliation_reasons,
            },
        )
    full_reasons = _validate_planning_contract(contract, case, schedule)
    ctx.record(
        "planning_contract_full_validation",
        valid=not full_reasons,
        reasons=full_reasons,
        episode_plan_count=len((contract or {}).get("episode_plan") or {}),
    )
    if full_reasons:
        ctx.record("planning_contract_failed", reasons=full_reasons)
        return WorkflowResult(
            script="",
            success=False,
            error="planning_contract_failed:" + ",".join(full_reasons),
            metadata={
                "strategy": NAME,
                "planning_contract": contract or {},
                "planning_contract_reasons": full_reasons,
            },
        )

    contract = _normalize_contract(contract, case, schedule)
    header = _render_header(contract)
    continuity_state = _initial_continuity_state(contract)
    ctx.record(
        "planning_contract_locked",
        title=contract["title"],
        main_cast_count=len(contract["main_cast"]),
        background_anchor_count=len(contract["background_anchors"]),
        episode_plan_count=len(contract["episode_plan"]),
    )
    ctx.record(
        "continuity_state_initialized",
        fields=list(continuity_state.keys()),
        non_empty_fields=_non_empty_fields(continuity_state),
    )

    episode_texts: list[str] = []
    verification_events: list[dict[str, Any]] = []
    repair_events: list[dict[str, Any]] = []
    expected_episodes = schedule["episode_count"]
    batch_size = schedule["episode_batch_size"]

    for batch_start in range(1, expected_episodes + 1, batch_size):
        batch_indices = list(range(batch_start, min(expected_episodes, batch_start + batch_size - 1) + 1))
        plans = {idx: contract["episode_plan"].get(str(idx), {}) for idx in batch_indices}
        missing_plans = [idx for idx, plan in plans.items() if not _episode_plan_is_complete(plan)]
        if missing_plans:
            ctx.record(
                "episode_batch_blocked_missing_plan",
                batch=_batch_label(batch_indices),
                missing_episodes=missing_plans,
            )
            return WorkflowResult(
                script="",
                success=False,
                error="episode_batch_missing_plan:" + ",".join(str(idx) for idx in missing_plans),
                metadata={
                    "strategy": NAME,
                    "planning_contract": contract,
                    "final_continuity_ledger": continuity_state,
                    "verification_events": verification_events,
                    "repair_events": repair_events,
                },
            )

        batch_anchor_count = sum(len(_plan_anchor_units(plan)) for plan in plans.values())
        ctx.record(
            "episode_batch_context",
            batch=_batch_label(batch_indices),
            episode_indices=batch_indices,
            plan_anchors=batch_anchor_count,
            continuity_state=_continuity_state_text(continuity_state),
            recent_episode_count=len(continuity_state["recent_episode_memory"]),
        )

        raw_batch = llm.complete(
            system=SYSTEM,
            user=_episode_batch_rollout_prompt(
                case=case,
                contract=contract,
                batch_indices=batch_indices,
                continuity_state=continuity_state,
                schedule=schedule,
            ),
            temperature=schedule["draft_temperature"],
            max_tokens=_episode_batch_token_cap(batch_indices, expected_episodes, schedule),
            purpose=f"long30_v17_episode_batch_{batch_indices[0]}_{batch_indices[-1]}",
        )
        batch_text, batch_verdict, batch_repairs = _verify_and_maybe_repair_batch(
            llm=llm,
            ctx=ctx,
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            raw_batch=raw_batch,
            schedule=schedule,
        )
        verification_events.append(batch_verdict)
        repair_events.extend(batch_repairs)
        if batch_verdict.get("hard_failed"):
            ctx.record(
                "episode_batch_hard_failed",
                batch=_batch_label(batch_indices),
                status=batch_verdict.get("status"),
                issues=batch_verdict.get("issues") or [],
                local_reasons=batch_verdict.get("local_reasons") or [],
            )
            return WorkflowResult(
                script="",
                success=False,
                error="batch_integrity_failed:" + _batch_label(batch_indices),
                metadata={
                    "strategy": NAME,
                    "planning_contract": contract,
                    "final_continuity_ledger": continuity_state,
                    "verification_events": verification_events,
                    "repair_events": repair_events,
                    "partial_script": _assemble_script(header, episode_texts),
                    "schedule": schedule,
                },
            )
        batch_episodes = _extract_batch_episode_texts(batch_text, batch_indices)

        for episode_index in batch_indices:
            episode = _ensure_episode_heading(
                episode_index,
                batch_episodes.get(episode_index) or f"第{episode_index}集：",
            )
            episode = _sanitize_batch_text(episode).strip()
            episode_texts.append(episode)
            plan = contract["episode_plan"][str(episode_index)]
            ctx.record(
                "episode_batch_rollout",
                batch=_batch_label(batch_indices),
                episode=episode_index,
                plan_anchors=len(_plan_anchor_units(plan)),
                chars=len(episode),
                zh_chars=_zh_char_count(episode),
                acceptance_status=batch_verdict.get("status"),
            )

        continuity_state = _apply_verifier_updates(
            continuity_state,
            batch_indices=batch_indices,
            batch_text=batch_text,
            verdict=batch_verdict,
            plans=plans,
        )
        ctx.record(
            "continuity_state_update",
            batch=_batch_label(batch_indices),
            non_empty_fields=_non_empty_fields(continuity_state),
            continuity_state=_continuity_state_text(continuity_state),
        )

    draft = _assemble_script(header, episode_texts)
    final_reasons = _final_contract_reasons(draft, contract, schedule)
    ctx.record(
        "search_final_verifier",
        score=max(0, 25 - len(final_reasons) * 3),
        reasons=final_reasons,
        zh_chars=_zh_char_count(draft),
    )
    return WorkflowResult(
        script=draft,
        metadata={
            "strategy": NAME,
            "planning_contract": contract,
            "final_continuity_ledger": continuity_state,
            "verification_events": verification_events,
            "repair_events": repair_events,
            "final_surface_reasons": final_reasons,
            "schedule": schedule,
        },
    )


def _verify_and_maybe_repair_batch(
    *,
    llm,
    ctx,
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    raw_batch: str,
    schedule: dict[str, Any],
) -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
    batch_text = _sanitize_batch_text(raw_batch).strip()
    repair_events: list[dict[str, Any]] = []
    local_reasons = _local_batch_reasons(
        batch_text,
        batch_indices,
        min_zh_chars=schedule["episode_min_zh_chars"],
    )
    verifier = _run_batch_verifier(
        llm=llm,
        case=case,
        contract=contract,
        batch_indices=batch_indices,
        continuity_state=continuity_state,
        batch_text=batch_text,
        local_reasons=local_reasons,
        schedule=schedule,
        purpose_suffix="initial",
    )
    ctx.record(
        "batch_verifier_done",
        batch=_batch_label(batch_indices),
        source="initial",
        status=verifier.get("status"),
        valid_json=verifier.get("valid_json"),
        issue_count=len(verifier.get("issues") or []),
        local_reasons=local_reasons,
    )
    if _verifier_accepts(verifier) and not local_reasons:
        verifier["local_integrity_ok"] = True
        verifier["local_reasons"] = []
        return batch_text, verifier, repair_events

    repair_attempts = int(schedule["batch_repair_attempts"])
    if repair_attempts <= 0:
        verifier["status"] = "accepted_unverified"
        verifier["issues"] = list(verifier.get("issues") or []) + local_reasons
        verifier["local_reasons"] = local_reasons
        verifier["local_integrity_ok"] = not local_reasons
        verifier["hard_failed"] = bool(local_reasons) or not _verifier_strictly_accepts(verifier)
        ctx.record(
            "repair_outcome",
            batch=_batch_label(batch_indices),
            status="accepted_unverified",
            reason="repair_budget_zero",
        )
        return batch_text, verifier, repair_events

    current_text = batch_text
    current_verifier = verifier
    current_local_reasons = local_reasons

    for attempt in range(1, repair_attempts + 1):
        repair_prompt = _episode_batch_repair_prompt(
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=current_text,
            verifier=current_verifier,
            local_reasons=current_local_reasons,
        )
        ctx.record(
            "episode_batch_repair_request",
            batch=_batch_label(batch_indices),
            attempt=attempt,
            reasons=(current_verifier.get("issues") or []) + current_local_reasons,
        )
        repaired = llm.complete(
            system=REPAIR_SYSTEM,
            user=repair_prompt,
            temperature=schedule["repair_temperature"],
            max_tokens=_episode_batch_token_cap(batch_indices, schedule["episode_count"], schedule),
            purpose=f"long30_v17_episode_batch_{batch_indices[0]}_{batch_indices[-1]}_repair_{attempt}",
        )
        repaired_text = _sanitize_batch_text(repaired).strip()
        repaired_local_reasons = _local_batch_reasons(
            repaired_text,
            batch_indices,
            min_zh_chars=schedule["episode_min_zh_chars"],
        )
        purpose_suffix = "post_repair" if attempt == 1 else f"post_repair_{attempt}"
        post_verifier = _run_batch_verifier(
            llm=llm,
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=repaired_text,
            local_reasons=repaired_local_reasons,
            schedule=schedule,
            purpose_suffix=purpose_suffix,
        )

        accepted_text = repaired_text
        accepted_verdict = post_verifier
        if _verifier_strictly_accepts(post_verifier) and not repaired_local_reasons:
            outcome = "verified_accept"
        elif _verifier_can_continue_unverified(post_verifier) and not repaired_local_reasons:
            outcome = "accepted_unverified"
        else:
            outcome = "rejected" if attempt == repair_attempts else "needs_repair_retry"
            accepted_verdict = {
                **post_verifier,
                "status": "rejected" if attempt == repair_attempts else post_verifier.get("status"),
                "hard_failed": attempt == repair_attempts,
            }

        accepted_verdict["local_reasons"] = (
            repaired_local_reasons if outcome != "rejected" else (repaired_local_reasons or current_local_reasons)
        )
        accepted_verdict["local_integrity_ok"] = not accepted_verdict["local_reasons"]
        if accepted_verdict["local_reasons"]:
            accepted_verdict["issues"] = list(accepted_verdict.get("issues") or []) + accepted_verdict["local_reasons"]

        event = {
            "batch": _batch_label(batch_indices),
            "attempt": attempt,
            "status": outcome,
            "post_valid_json": post_verifier.get("valid_json"),
            "post_issue_count": len(post_verifier.get("issues") or []),
            "post_local_reasons": repaired_local_reasons,
        }
        repair_events.append(event)
        ctx.record("repair_outcome", **event)
        ctx.record(
            "batch_verifier_done",
            batch=_batch_label(batch_indices),
            source=purpose_suffix,
            status=accepted_verdict.get("status"),
            valid_json=post_verifier.get("valid_json"),
            issue_count=len(accepted_verdict.get("issues") or []),
            local_reasons=repaired_local_reasons,
        )
        if outcome in {"verified_accept", "accepted_unverified", "rejected"}:
            return accepted_text, accepted_verdict, repair_events

        current_text = repaired_text
        current_verifier = post_verifier
        current_local_reasons = repaired_local_reasons

    return current_text, current_verifier, repair_events


def _run_batch_verifier(
    *,
    llm,
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    batch_text: str,
    local_reasons: list[str],
    schedule: dict[str, Any],
    purpose_suffix: str,
) -> dict[str, Any]:
    raw = llm.complete(
        system=(
            "你是长篇剧本连续性检查器。第一字符必须是 {，最后字符必须是 }。"
            "禁止输出分析过程、解释段落、Markdown 或代码块。判断必须通用，不得依赖题材词表。"
        ),
        user=_batch_verifier_prompt(
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=batch_text,
            local_reasons=local_reasons,
        ),
        temperature=schedule["verifier_temperature"],
        max_tokens=schedule["verifier_max_tokens"],
        purpose=f"long30_v17_batch_verifier_{batch_indices[0]}_{batch_indices[-1]}_{purpose_suffix}",
    )
    payload = _extract_json_object(raw)
    if not isinstance(payload, dict):
        repaired_raw = llm.complete(
            system=(
                "你是 JSON 协议修复器。只输出一个 JSON 对象，第一字符必须是 {，最后字符必须是 }。"
                "不要解释，不要补写剧本。"
            ),
            user=_verifier_json_repair_prompt(
                raw_verifier_output=raw,
                batch_indices=batch_indices,
                local_reasons=local_reasons,
            ),
            temperature=0.0,
            max_tokens=schedule["verifier_retry_max_tokens"],
            purpose=f"long30_v17_batch_verifier_{batch_indices[0]}_{batch_indices[-1]}_{purpose_suffix}_json_repair",
        )
        repaired_payload = _extract_json_object(repaired_raw)
        if not isinstance(repaired_payload, dict):
            return _verifier_protocol_failure(batch_indices, "verifier_invalid_json_unrecovered")
        verdict = _normalize_verifier_payload(repaired_payload)
        verdict["json_repaired"] = True
        verdict["raw_valid_json"] = False
        return _clarify_unverified_verdict(
            llm=llm,
            verdict=verdict,
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=batch_text,
            local_reasons=local_reasons,
            schedule=schedule,
            purpose_suffix=purpose_suffix,
        )
    verdict = _normalize_verifier_payload(payload)
    verdict["raw_valid_json"] = True
    return _clarify_unverified_verdict(
        llm=llm,
        verdict=verdict,
        case=case,
        contract=contract,
        batch_indices=batch_indices,
        continuity_state=continuity_state,
        batch_text=batch_text,
        local_reasons=local_reasons,
        schedule=schedule,
        purpose_suffix=purpose_suffix,
    )


def _normalize_verifier_payload(payload: dict[str, Any]) -> dict[str, Any]:
    status = str(payload.get("status") or "accepted_unverified")
    if status not in {"verified_accept", "needs_repair", "accepted_unverified", "rejected"}:
        status = "accepted_unverified"
    issues = _normalize_verifier_issues(payload.get("issues"))
    updates = payload.get("continuity_updates") if isinstance(payload.get("continuity_updates"), dict) else {}
    summaries = payload.get("episode_summaries") if isinstance(payload.get("episode_summaries"), list) else []
    return {
        "status": status,
        "valid_json": True,
        "issues": issues,
        "continuity_updates": updates,
        "episode_summaries": summaries,
    }


def _normalize_verifier_issues(raw_issues: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_issues, list):
        return []
    issues: list[dict[str, Any]] = []
    for item in raw_issues[:3]:
        if isinstance(item, dict):
            issues.append(
                {
                    "type": str(item.get("type") or "verifier_uncertain")[:40],
                    "episode": item.get("episode"),
                    "description": str(item.get("description") or "")[:120],
                    "repair_instruction": str(item.get("repair_instruction") or "")[:120],
                }
            )
        else:
            issues.append(
                {
                    "type": "verifier_uncertain",
                    "episode": None,
                    "description": str(item)[:120],
                    "repair_instruction": "按锁定计划、已发生状态和连续性局部修复。",
                }
            )
    return issues


def _verifier_protocol_failure(batch_indices: list[int], reason: str) -> dict[str, Any]:
    return {
        "status": "rejected",
        "valid_json": False,
        "issues": [
            {
                "type": "verifier_protocol_error",
                "episode": batch_indices[0] if batch_indices else None,
                "description": reason,
                "repair_instruction": "重新检查或重写当前批次，直到检查器输出有效 JSON。",
            }
        ],
        "continuity_updates": {},
        "episode_summaries": [],
        "hard_failed": True,
    }


def _clarify_unverified_verdict(
    *,
    llm,
    verdict: dict[str, Any],
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    batch_text: str,
    local_reasons: list[str],
    schedule: dict[str, Any],
    purpose_suffix: str,
) -> dict[str, Any]:
    if verdict.get("status") != "accepted_unverified" or verdict.get("issues"):
        return verdict
    raw = llm.complete(
        system=(
            "你是长篇剧本检查结论澄清器。只输出一个 JSON 对象，第一字符必须是 {，最后字符必须是 }。"
            "如果没有具体硬问题，输出 verified_accept；如果有硬问题，输出 needs_repair 和 issue。"
        ),
        user=_verifier_clarification_prompt(
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=batch_text,
            local_reasons=local_reasons,
        ),
        temperature=0.0,
        max_tokens=schedule["verifier_retry_max_tokens"],
        purpose=f"long30_v17_batch_verifier_{batch_indices[0]}_{batch_indices[-1]}_{purpose_suffix}_clarify_unverified",
    )
    payload = _extract_json_object(raw)
    if not isinstance(payload, dict):
        failed = _verifier_protocol_failure(batch_indices, "accepted_unverified_clarification_invalid_json")
        failed["clarification_failed"] = True
        return failed
    clarified = _normalize_verifier_payload(payload)
    clarified["clarified_unverified"] = True
    if clarified.get("status") == "accepted_unverified" and not clarified.get("issues"):
        clarified["status"] = "needs_repair"
        clarified["issues"] = [
            {
                "type": "verifier_uncertain",
                "episode": batch_indices[0] if batch_indices else None,
                "description": "检查器无法给出具体硬问题也未确认通过",
                "repair_instruction": "局部重写本批，使计划兑现、状态承接和后果更明确。",
            }
        ]
    return clarified


def _schedule(case, beta):
    episode_count = _expected_episode_count(case)
    return {
        "episode_count": episode_count,
        "episode_batch_size": 2,
        "episode_batch_size_rationale": (
            "v17 keeps two-episode batches because v16 showed planning/verification failures, "
            "not evidence that larger batches are safer."
        ),
        "planning_temperature": 0.35 + min(0.2, float(beta) * 0.1),
        "draft_temperature": 0.6 + min(0.15, float(beta) * 0.1),
        "repair_temperature": 0.25,
        "verifier_temperature": 0.0,
        "planning_max_tokens": 9000,
        "base_planning_max_tokens": 4200,
        "episode_plan_segment_max_tokens": 4600,
        "episode_plan_segment_size": 10,
        "planning_reconciliation_max_tokens": 3000,
        "planning_reconciliation_retry_max_tokens": 1800,
        "episode_batch_max_tokens": 3600,
        "final_episode_batch_max_tokens": 4400,
        "verifier_max_tokens": 650,
        "verifier_retry_max_tokens": 550,
        "episode_min_zh_chars": 320,
        "planning_repair_attempts": 1,
        "batch_repair_attempts": 2,
        "late_foundation_freeze_episode": max(1, int(episode_count * 0.65)),
    }


def _planning_contract_prompt(case, schedule):
    char_min, char_max = _character_range(case)
    required = case.constraints.get("required_elements", [])
    return (
        "请先输出一个紧凑 JSON planning_contract，不要写剧本正文。\n"
        "本阶段先锁定基础人物、背景轴心、世界和时间线；episode_plan 可省略，后续会按 10 集一段生成。\n"
        "必须只输出一个 JSON 对象，字段如下：\n"
        "{\n"
        '  "title": "标题",\n'
        '  "theme": "具体主题",\n'
        '  "main_cast": [{"name":"", "role":"", "stable_profile":"", "arc":"", "relationships":[]}],\n'
        '  "background_anchors": [{"name":"", "function":"", "fixed_facts":"", "relationships":[]}],\n'
        '  "story_outline": "30集主线概述",\n'
        '  "canon_world": [],\n'
        '  "canon_timeline": [],\n'
        '  "ending_obligations": [],\n'
        '  "pressure_curve": []\n'
        "}\n\n"
        f"用户任务：{case.user_prompt}\n"
        f"类型：{case.genre}\n"
        f"主题：{case.theme}\n"
        f"期望集数：{schedule['episode_count']}\n"
        f"主出场人物数量建议：{char_min}-{char_max}。"
        "重要背景人物、失踪者、逝者、上一代人物、机构或不会直接出场但牵动主线的人，"
        "放入 background_anchors，不要硬塞进 main_cast。\n"
        f"必备元素：{json.dumps(required, ensure_ascii=False)}\n\n"
        "硬要求：\n"
        "- 本阶段不要展开 30 集详细分集计划，避免 JSON 截断。\n"
        "- canon_timeline 固定大背景时间线；越到后期越不鼓励新增基础世界观或背景时间线。\n"
        "- canon_timeline 与后续 episode_plan 必须对齐：同一基础事件不能在 canon 中是一个时间点、在分集计划中又提前或延后发生。\n"
        "- canon_world 只写稳定规则；具体发生顺序优先放入 canon_timeline，并与每集 start/end state 一致。\n"
        "- ending_obligations 必须引用 main_cast 或 background_anchors 中稳定名称。\n"
        "- pressure_curve 写 5-8 条全剧压力递进节点，使用通用的压力、选择、代价、兑现语言，不写题材词表规则。\n"
    )


def _planning_contract_repair_prompt(case, previous_text, reasons, schedule):
    return (
        "上一次基础 planning_contract 未通过硬门槛。请只输出修复后的基础 JSON 对象，不要写剧本正文，不要展开 30 集 episode_plan。\n"
        f"失败原因：{json.dumps(reasons, ensure_ascii=False)}\n"
        f"期望集数：{schedule['episode_count']}\n"
        f"用户任务：{case.user_prompt}\n\n"
        "修复时特别检查：canon_timeline、canon_world 与 episode_plan 的时间/状态不得互相冲突；"
        "pressure_curve 必须是 5-8 条通用压力递进节点。\n"
        "上一版内容摘要：\n"
        f"{_short_text(previous_text, 5000)}\n"
    )


def _episode_batch_rollout_prompt(*, case, contract, batch_indices, continuity_state, schedule):
    plans = {str(idx): contract["episode_plan"][str(idx)] for idx in batch_indices}
    return (
        "请写当前批次的分集剧情，只输出这些集数的正文。\n"
        "不要输出人物表、大纲、解释、检查清单或元说明。\n"
        "格式硬要求：每集标题必须独占一行，严格写成“第N集：”，"
        "不要加 Markdown 标题、加粗、书名号标题、列表符号或代码块。\n\n"
        f"用户原始任务：{case.user_prompt}\n"
        f"当前批次：第{batch_indices[0]}集至第{batch_indices[-1]}集\n"
        f"当前批次锁定分集计划：\n{json.dumps(plans, ensure_ascii=False, indent=2)}\n\n"
        f"压缩 planning_contract：\n{json.dumps(_compact_contract(contract), ensure_ascii=False, indent=2)}\n\n"
        f"当前连续性状态：\n{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False, indent=2)}\n\n"
        "写作要求：\n"
        "- 每集必须承接对应 start_state，并落到对应 end_state。\n"
        "- 每集必须有行动/冲突、信息增量、后果、不可逆选择或代价，不要只写梗概。\n"
        "- 每集都要执行 new_pressure 与 payoff_or_setup，并让 anti_repeat_note 在正文中可见为不同压力形态。\n"
        "- 不得重复执行已在 committed_story_states 中完成的动作。\n"
        "- 不得推翻 world_timeline_canon 或 character_states 中已锁定事实。\n"
        f"- 第{schedule['late_foundation_freeze_episode']}集之后，不新增基础世界观或背景时间线，只允许局部细节。\n"
        f"- 每集正文至少约 {schedule['episode_min_zh_chars']} 个中文字符，优先写场景动作、选择和后果。\n"
        "- 每集末尾必须是完整中文句子。\n"
    )


def _batch_verifier_prompt(*, case, contract, batch_indices, continuity_state, batch_text, local_reasons):
    plans = {str(idx): contract["episode_plan"][str(idx)] for idx in batch_indices}
    return (
        "检查当前批次是否能被接受。只输出紧凑 JSON，第一字符必须是 {，不要先分析。\n"
        '格式：{"status":"verified_accept|needs_repair|accepted_unverified|rejected",'
        '"issues":[{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|closure_problem|plan_miss|verifier_uncertain",'
        '"episode":1,"description":"40字内","repair_instruction":"40字内"}],'
        '"episode_summaries":[{"episode":1,"summary":"40字内"}]}\n'
        "限制：issues 最多 2 条；episode_summaries 只写当前批次每集 1 条；不要输出 continuity_updates。\n"
        "判断边界：只抓硬冲突。新增局部细节若不违反 canon，不触发重写。"
        "不得使用题材词表，只根据计划、已发生状态和当前文本判断。"
        "当前批次锁定计划是本批直接约束；如果正文遵守锁定计划，"
        "不要因为锁定计划与较粗的 canon/outline 优先级不明而要求重写正文，"
        "这类问题应在 planning reconciliation 解决。"
        "如果正文局部完整但你无法确认语义，可用 accepted_unverified，但 issues 必须说明不能确认什么；"
        "如果没有具体 issue，必须用 verified_accept。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 260)}\n"
        f"当前批次：{batch_indices}\n"
        f"当前批次锁定计划：{json.dumps(plans, ensure_ascii=False)}\n"
        f"压缩主线：{json.dumps(_compact_contract(contract), ensure_ascii=False)}\n"
        f"连续性状态：{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False)}\n"
        f"本地格式/闭合问题：{json.dumps(local_reasons, ensure_ascii=False)}\n\n"
        "当前批次正文：\n"
        f"{batch_text}\n"
    )


def _verifier_json_repair_prompt(*, raw_verifier_output: str, batch_indices: list[int], local_reasons: list[str]) -> str:
    return (
        "把上一段检查器输出压缩成严格 JSON。不要重新评价剧情，只抽取其中已经表达的结论。\n"
        '输出格式：{"status":"verified_accept|needs_repair|accepted_unverified|rejected",'
        '"issues":[{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|closure_problem|plan_miss|verifier_uncertain",'
        '"episode":1,"description":"40字内","repair_instruction":"40字内"}],'
        '"episode_summaries":[{"episode":1,"summary":"40字内"}]}\n'
        "规则：如果上一段明确指出计划遗漏、时间线冲突、状态回滚、重复执行或闭合问题，status 必须是 needs_repair。"
        "但如果上一段只是在犹豫“正文遵守当前锁定计划，而锁定计划和较粗 canon 谁优先”，status 用 verified_accept，issues 置空。"
        "如果上一段明确说没有硬问题，status 用 verified_accept。"
        "如果上一段无法判断，status 用 accepted_unverified 且必须给出 verifier_uncertain issue。\n"
        f"当前批次：{batch_indices}\n"
        f"本地格式/闭合问题：{json.dumps(local_reasons, ensure_ascii=False)}\n"
        "上一段检查器输出：\n"
        f"{_short_text(raw_verifier_output, 3000)}\n"
    )


def _verifier_clarification_prompt(*, case, contract, batch_indices, continuity_state, batch_text, local_reasons):
    plans = {str(idx): contract["episode_plan"][str(idx)] for idx in batch_indices}
    return (
        "上一轮检查器输出了 accepted_unverified 但没有给出 issue。请重新给出最终检查 JSON。\n"
        "只能二选一：没有具体硬冲突就 verified_accept；存在计划遗漏、时间线冲突、状态回滚、重复执行或闭合问题就 needs_repair。\n"
        '输出格式：{"status":"verified_accept|needs_repair|rejected",'
        '"issues":[{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|closure_problem|plan_miss",'
        '"episode":1,"description":"40字内","repair_instruction":"40字内"}],'
        '"episode_summaries":[{"episode":1,"summary":"40字内"}]}\n\n'
        f"用户任务摘要：{_short_text(case.user_prompt, 220)}\n"
        f"当前批次：{batch_indices}\n"
        f"当前批次锁定计划：{json.dumps(plans, ensure_ascii=False)}\n"
        f"压缩主线：{json.dumps(_compact_contract(contract), ensure_ascii=False)}\n"
        f"连续性状态：{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False)}\n"
        f"本地格式/闭合问题：{json.dumps(local_reasons, ensure_ascii=False)}\n\n"
        "当前批次正文：\n"
        f"{batch_text}\n"
    )


def _episode_batch_repair_prompt(
    *,
    case,
    contract,
    batch_indices,
    continuity_state,
    batch_text,
    verifier,
    local_reasons,
):
    plans = {str(idx): contract["episode_plan"][str(idx)] for idx in batch_indices}
    return (
        "请只局部重写当前批次，不要重写其他集数，不要输出解释。\n"
        "格式硬要求：每集标题必须独占一行，严格写成“第N集：”，"
        "不要加 Markdown 标题、加粗、书名号标题、列表符号或代码块。\n"
        "输出第一行必须就是当前批次第一集标题；不得在标题前写任何说明。\n"
        "每集必须补足场景动作、选择、信息增量和后果，不能只写摘要。\n"
        f"用户任务：{case.user_prompt}\n"
        f"当前批次：{batch_indices}\n"
        f"当前批次锁定计划：{json.dumps(plans, ensure_ascii=False, indent=2)}\n"
        f"连续性状态：{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False, indent=2)}\n"
        f"verifier issues：{json.dumps(verifier.get('issues') or [], ensure_ascii=False)}\n"
        f"local reasons：{json.dumps(local_reasons, ensure_ascii=False)}\n\n"
        "原批次正文：\n"
        f"{batch_text}\n"
    )


def _parse_planning_contract(text: str) -> dict[str, Any]:
    payload = _extract_json_object(text)
    return payload if isinstance(payload, dict) else {}


def _validate_base_contract(contract: dict[str, Any], case, schedule: dict[str, Any]) -> list[str]:
    reasons: list[str] = []
    if not isinstance(contract, dict) or not contract:
        return ["planning_contract_invalid_json"]
    for key in ["title", "theme", "story_outline"]:
        if not str(contract.get(key) or "").strip():
            reasons.append(f"missing:{key}")
    main_cast = contract.get("main_cast")
    if not isinstance(main_cast, list) or not main_cast:
        reasons.append("missing:main_cast")
    else:
        char_min, char_max = _character_range(case)
        if len(main_cast) < char_min:
            reasons.append("main_cast_below_prompt_range")
        if len(main_cast) > char_max:
            reasons.append("main_cast_above_prompt_range")
        for idx, role in enumerate(main_cast, start=1):
            if not isinstance(role, dict) or not str(role.get("name") or "").strip():
                reasons.append(f"main_cast_{idx}_missing_name")
    background_anchors = contract.get("background_anchors")
    if background_anchors is None:
        reasons.append("missing:background_anchors")
    elif not isinstance(background_anchors, list):
        reasons.append("background_anchors_not_list")
    if not isinstance(contract.get("canon_world"), list):
        reasons.append("missing:canon_world")
    if not isinstance(contract.get("canon_timeline"), list):
        reasons.append("missing:canon_timeline")
    if not isinstance(contract.get("ending_obligations"), list) or not contract.get("ending_obligations"):
        reasons.append("missing:ending_obligations")
    if not isinstance(contract.get("pressure_curve"), list) or not contract.get("pressure_curve"):
        reasons.append("missing:pressure_curve")
    return reasons


def _validate_planning_contract(contract: dict[str, Any], case, schedule: dict[str, Any]) -> list[str]:
    reasons: list[str] = _validate_base_contract(contract, case, schedule)
    episode_plan = contract.get("episode_plan")
    if not isinstance(episode_plan, dict):
        reasons.append("missing:episode_plan")
    else:
        missing = []
        incomplete = []
        for idx in range(1, schedule["episode_count"] + 1):
            plan = episode_plan.get(str(idx)) or episode_plan.get(idx)
            if not isinstance(plan, dict):
                missing.append(idx)
            elif not _episode_plan_is_complete(plan):
                incomplete.append(idx)
        if missing:
            reasons.append("missing_episode_plan:" + ",".join(str(idx) for idx in missing[:12]))
        if incomplete:
            reasons.append("incomplete_episode_plan:" + ",".join(str(idx) for idx in incomplete[:12]))
    if not isinstance(contract.get("canon_world"), list):
        reasons.append("missing:canon_world")
    if not isinstance(contract.get("canon_timeline"), list):
        reasons.append("missing:canon_timeline")
    if not isinstance(contract.get("ending_obligations"), list) or not contract.get("ending_obligations"):
        reasons.append("missing:ending_obligations")
    if not isinstance(contract.get("pressure_curve"), list) or not contract.get("pressure_curve"):
        reasons.append("missing:pressure_curve")
    return reasons


def _episode_plan_needs_segments(contract: dict[str, Any], schedule: dict[str, Any]) -> bool:
    episode_plan = contract.get("episode_plan")
    if not isinstance(episode_plan, dict):
        return True
    for idx in range(1, schedule["episode_count"] + 1):
        plan = episode_plan.get(str(idx)) or episode_plan.get(idx)
        if not isinstance(plan, dict) or not _episode_plan_is_complete(plan):
            return True
    return False


def _build_episode_plan_segments(*, llm, ctx, case, contract, schedule: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    episode_plan: dict[str, Any] = {}
    segment_size = int(schedule["episode_plan_segment_size"])
    for start in range(1, schedule["episode_count"] + 1, segment_size):
        end = min(schedule["episode_count"], start + segment_size - 1)
        raw_segment = llm.complete(
            system=SYSTEM,
            user=_episode_plan_segment_prompt(case, contract, episode_plan, start, end, schedule),
            temperature=schedule["planning_temperature"],
            max_tokens=schedule["episode_plan_segment_max_tokens"],
            purpose=f"long30_v17_episode_plan_{start}_{end}",
        )
        segment = _parse_episode_plan_segment(raw_segment)
        reasons = _validate_episode_plan_segment(segment, start, end)
        ctx.record(
            "episode_plan_segment_validation",
            segment=f"{start}-{end}",
            attempt=0,
            valid=not reasons,
            reasons=reasons,
            episode_plan_count=len(segment),
        )
        for attempt in range(1, schedule["planning_repair_attempts"] + 1):
            if not reasons:
                break
            raw_segment = llm.complete(
                system=SYSTEM,
                user=_episode_plan_segment_repair_prompt(
                    case, contract, episode_plan, raw_segment, reasons, start, end, schedule
                ),
                temperature=schedule["repair_temperature"],
                max_tokens=schedule["episode_plan_segment_max_tokens"],
                purpose=f"long30_v17_episode_plan_{start}_{end}_repair_{attempt}",
            )
            segment = _parse_episode_plan_segment(raw_segment)
            reasons = _validate_episode_plan_segment(segment, start, end)
            ctx.record(
                "episode_plan_segment_validation",
                segment=f"{start}-{end}",
                attempt=attempt,
                valid=not reasons,
                reasons=reasons,
                episode_plan_count=len(segment),
            )
        if reasons:
            return episode_plan, [f"episode_plan_segment_failed:{start}-{end}:{','.join(reasons)}"]
        episode_plan.update({str(idx): segment[str(idx)] for idx in range(start, end + 1)})
    return episode_plan, []


def _reconcile_planning_contract(*, llm, ctx, case, contract: dict[str, Any], schedule: dict[str, Any]) -> dict[str, Any]:
    raw = llm.complete(
        system=SYSTEM,
        user=_planning_reconciliation_prompt(case, contract, schedule),
        temperature=0.0,
        max_tokens=schedule["planning_reconciliation_max_tokens"],
        purpose="long30_v17_planning_reconciliation",
    )
    payload = _extract_json_object(raw)
    if not isinstance(payload, dict):
        ctx.record("planning_reconciliation", valid=False, reason="invalid_json", patch_count=0)
        raw_repair = llm.complete(
            system=SYSTEM,
            user=_planning_reconciliation_json_repair_prompt(raw),
            temperature=0.0,
            max_tokens=schedule["planning_reconciliation_retry_max_tokens"],
            purpose="long30_v17_planning_reconciliation_json_repair",
        )
        payload = _extract_json_object(raw_repair)
        if not isinstance(payload, dict):
            failed_contract = dict(contract)
            failed_contract["_planning_reconciliation_reasons"] = ["planning_reconciliation_invalid_json"]
            ctx.record(
                "planning_reconciliation",
                valid=False,
                reason="invalid_json_unrecovered",
                patch_count=0,
            )
            return failed_contract
        ctx.record("planning_reconciliation_json_repair", valid=True)

    next_contract = dict(contract)
    for key in ["canon_timeline", "canon_world", "pressure_curve", "ending_obligations"]:
        if isinstance(payload.get(key), list) and payload.get(key):
            next_contract[key] = _string_list(payload[key])

    patches = payload.get("episode_plan_patches") if isinstance(payload.get("episode_plan_patches"), dict) else {}
    patch_count = 0
    if patches:
        next_plan = dict(next_contract.get("episode_plan") or {})
        for raw_key, patch in patches.items():
            idx = _episode_number(str(raw_key))
            if idx <= 0 or not isinstance(patch, dict):
                continue
            current = dict(next_plan.get(str(idx)) or {})
            for field in _episode_plan_fields():
                value = str(patch.get(field) or "").strip()
                if value:
                    current[field] = value
            next_plan[str(idx)] = current
            patch_count += 1
        next_contract["episode_plan"] = next_plan

    ctx.record(
        "planning_reconciliation",
        valid=True,
        status=str(payload.get("status") or "ok"),
        patch_count=patch_count,
        reasons=_string_list(payload.get("reasons") or [])[:8],
    )
    return next_contract


def _planning_reconciliation_json_repair_prompt(raw_output: str) -> str:
    return (
        "上一轮 planning reconciliation 没有输出可解析 JSON。"
        "请只把其中的判断整理为严格 JSON，不要解释，不要写剧本。\n"
        '输出格式：{"status":"ok|patched","canon_timeline":[],"canon_world":[],'
        '"pressure_curve":[],"ending_obligations":[],"episode_plan_patches":{},'
        '"reasons":["40字内"]}\n'
        "如果原文没有明确可用 patch，就输出 status=ok，四个数组为空数组，episode_plan_patches 为空对象，"
        "reasons 写明无法安全提取。第一字符必须是 {，最后字符必须是 }。\n\n"
        f"原始输出：\n{_short_text(raw_output, 3500)}\n"
    )


def _planning_reconciliation_prompt(case, contract: dict[str, Any], schedule: dict[str, Any]) -> str:
    return (
        "请检查并协调 planning_contract 内部一致性，只输出 JSON，不写剧本正文。\n"
        "目标：消除 canon_timeline/canon_world/pressure_curve/ending_obligations 与 episode_plan 的硬冲突。"
        "同一基础事件不能在 canon 和 episode_plan 中出现两个互相排斥的时间或状态。"
        "优先做最小修复：如果 episode_plan 已给出清楚的逐集执行顺序，通常修订较粗的 canon_timeline；"
        "如果某一集计划明显破坏终局义务或前后状态，则只 patch 该集计划。"
        "不得引入题材词表规则，不要按具体题材硬编码，只处理通用时间、状态、因果和兑现冲突。\n"
        '输出格式：{"status":"ok|patched","canon_timeline":[],"canon_world":[],'
        '"pressure_curve":[],"ending_obligations":[],"episode_plan_patches":{"2":{"start_state":""}},'
        '"reasons":["40字内"]}\n'
        "如果不需要改，仍输出原 canon_timeline/canon_world/pressure_curve/ending_obligations，episode_plan_patches 为空对象。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 260)}\n"
        f"总集数：{schedule['episode_count']}\n"
        f"基础 contract：{json.dumps(_compact_contract_without_episode_plan(contract), ensure_ascii=False)}\n"
        f"episode_plan 摘要：{json.dumps(_episode_plan_digest(contract.get('episode_plan') or {}), ensure_ascii=False)}\n"
    )


def _episode_plan_digest(plan: dict[str, Any]) -> dict[str, Any]:
    digest: dict[str, Any] = {}
    for idx in range(1, 31):
        item = plan.get(str(idx)) or plan.get(idx)
        if not isinstance(item, dict):
            continue
        digest[str(idx)] = {
            "start_state": str(item.get("start_state") or "")[:80],
            "action_or_conflict": str(item.get("action_or_conflict") or "")[:80],
            "new_information": str(item.get("new_information") or "")[:80],
            "consequence": str(item.get("consequence") or "")[:80],
            "end_state": str(item.get("end_state") or "")[:80],
            "new_pressure": str(item.get("new_pressure") or "")[:80],
            "irreversible_cost_or_choice": str(item.get("irreversible_cost_or_choice") or "")[:80],
            "payoff_or_setup": str(item.get("payoff_or_setup") or "")[:80],
        }
    return digest


def _episode_plan_segment_prompt(case, contract, existing_plan, start: int, end: int, schedule: dict[str, Any]) -> str:
    return (
        f"只输出第{start}-{end}集 episode_plan 的紧凑 JSON，不要写剧本正文。\n"
        "输出格式：{\"episode_plan\":{\"1\":{\"start_state\":\"\",\"action_or_conflict\":\"\","
        "\"new_information\":\"\",\"consequence\":\"\",\"end_state\":\"\","
        "\"new_pressure\":\"\",\"irreversible_cost_or_choice\":\"\","
        "\"payoff_or_setup\":\"\",\"anti_repeat_note\":\"\"}}}\n"
        "要求：每个字段尽量 25 字内；必须承接上一集 end_state；不得和 canon_timeline/canon_world 冲突；"
        "越到后期越不新增基础世界观，只推进后果、选择和兑现。"
        "每集的 new_pressure 和 anti_repeat_note 必须说明本集为什么不是重复上一集压力。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 320)}\n"
        f"集数范围：{start}-{end} / 总集数 {schedule['episode_count']}\n"
        f"基础 contract：{json.dumps(_compact_contract_without_episode_plan(contract), ensure_ascii=False)}\n"
        f"已锁定前序计划尾部：{json.dumps(_episode_plan_tail(existing_plan, 3), ensure_ascii=False)}\n"
    )


def _episode_plan_segment_repair_prompt(
    case,
    contract,
    existing_plan,
    previous_text,
    reasons,
    start: int,
    end: int,
    schedule: dict[str, Any],
) -> str:
    return (
        f"第{start}-{end}集 episode_plan 未通过。请只输出修复后的紧凑 JSON。\n"
        f"失败原因：{json.dumps(reasons, ensure_ascii=False)}\n"
        "每集必须有 start_state/action_or_conflict/new_information/consequence/end_state/"
        "new_pressure/irreversible_cost_or_choice/payoff_or_setup/anti_repeat_note，字段短而具体。\n"
        "不得写剧本正文，不得解释。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 320)}\n"
        f"基础 contract：{json.dumps(_compact_contract_without_episode_plan(contract), ensure_ascii=False)}\n"
        f"已锁定前序计划尾部：{json.dumps(_episode_plan_tail(existing_plan, 3), ensure_ascii=False)}\n"
        f"上一版摘要：{_short_text(previous_text, 2600)}\n"
    )


def _parse_episode_plan_segment(text: str) -> dict[str, Any]:
    payload = _extract_json_object(text)
    if not isinstance(payload, dict):
        return {}
    raw_plan = payload.get("episode_plan") if isinstance(payload.get("episode_plan"), dict) else payload
    result = {}
    if not isinstance(raw_plan, dict):
        return result
    for key, value in raw_plan.items():
        idx = _episode_number(str(key))
        if idx <= 0 or not isinstance(value, dict):
            continue
        result[str(idx)] = {
            "start_state": str(value.get("start_state") or "").strip(),
            "action_or_conflict": str(value.get("action_or_conflict") or "").strip(),
            "new_information": str(value.get("new_information") or "").strip(),
            "consequence": str(value.get("consequence") or "").strip(),
            "end_state": str(value.get("end_state") or "").strip(),
            "new_pressure": str(value.get("new_pressure") or "").strip(),
            "irreversible_cost_or_choice": str(value.get("irreversible_cost_or_choice") or "").strip(),
            "payoff_or_setup": str(value.get("payoff_or_setup") or "").strip(),
            "anti_repeat_note": str(value.get("anti_repeat_note") or "").strip(),
        }
    return result


def _validate_episode_plan_segment(segment: dict[str, Any], start: int, end: int) -> list[str]:
    reasons = []
    if not isinstance(segment, dict) or not segment:
        return ["episode_plan_segment_invalid_json"]
    missing = []
    incomplete = []
    for idx in range(start, end + 1):
        plan = segment.get(str(idx)) or segment.get(idx)
        if not isinstance(plan, dict):
            missing.append(idx)
        elif not _episode_plan_is_complete(plan):
            incomplete.append(idx)
    if missing:
        reasons.append("missing:" + ",".join(str(idx) for idx in missing))
    if incomplete:
        reasons.append("incomplete:" + ",".join(str(idx) for idx in incomplete))
    return reasons


def _normalize_contract(contract: dict[str, Any], case, schedule: dict[str, Any]) -> dict[str, Any]:
    episode_plan = contract.get("episode_plan") or {}
    normalized_plan = {}
    for idx in range(1, schedule["episode_count"] + 1):
        plan = episode_plan.get(str(idx)) or episode_plan.get(idx) or {}
        normalized_plan[str(idx)] = {
            "start_state": str(plan.get("start_state") or "").strip(),
            "action_or_conflict": str(plan.get("action_or_conflict") or "").strip(),
            "new_information": str(plan.get("new_information") or "").strip(),
            "consequence": str(plan.get("consequence") or "").strip(),
            "end_state": str(plan.get("end_state") or "").strip(),
            "new_pressure": str(plan.get("new_pressure") or "").strip(),
            "irreversible_cost_or_choice": str(plan.get("irreversible_cost_or_choice") or "").strip(),
            "payoff_or_setup": str(plan.get("payoff_or_setup") or "").strip(),
            "anti_repeat_note": str(plan.get("anti_repeat_note") or "").strip(),
        }
    return {
        "title": str(contract.get("title") or case.theme or "三十集短剧").strip(),
        "theme": str(contract.get("theme") or case.theme or "").strip(),
        "main_cast": _normalize_people(contract.get("main_cast") or []),
        "background_anchors": _normalize_people(contract.get("background_anchors") or []),
        "story_outline": str(contract.get("story_outline") or "").strip(),
        "episode_plan": normalized_plan,
        "canon_world": _string_list(contract.get("canon_world") or []),
        "canon_timeline": _string_list(contract.get("canon_timeline") or []),
        "ending_obligations": _string_list(contract.get("ending_obligations") or []),
        "pressure_curve": _string_list(contract.get("pressure_curve") or []),
    }


def _render_header(contract: dict[str, Any]) -> str:
    people_lines = []
    for person in contract["main_cast"]:
        people_lines.append(
            f"- {person['name']}：{person.get('role', '')}；{person.get('stable_profile', '')}；"
            f"关系/轨迹：{person.get('arc', '')} {'；'.join(person.get('relationships') or [])}"
        )
    if contract["background_anchors"]:
        people_lines.append("- 背景轴心（未必直接出场，但固定主线关系与过往事实）：")
        for person in contract["background_anchors"]:
            people_lines.append(
                f"  - {person['name']}：{person.get('function') or person.get('role', '')}；"
                f"{person.get('fixed_facts') or person.get('stable_profile', '')}；"
                f"{'；'.join(person.get('relationships') or [])}"
            )
    timeline = "\n".join(f"- {item}" for item in contract["canon_timeline"]) or "- 无额外背景时间线。"
    pressure = "\n".join(f"- {item}" for item in contract["pressure_curve"]) or "- 按分集计划递进。"
    return (
        f"标题：{contract['title']}\n\n"
        f"具体主题：{contract['theme']}\n\n"
        "人物表：\n"
        + "\n".join(people_lines)
        + "\n\n"
        f"故事大纲：{contract['story_outline']}\n\n"
        "固定世界观与时间线：\n"
        + timeline
        + "\n\n"
        "全剧压力曲线：\n"
        + pressure
        + "\n\n"
        "分集剧情："
    )


def _initial_continuity_state(contract: dict[str, Any]) -> dict[str, Any]:
    return {
        "committed_story_states": [],
        "character_states": [
            f"{person['name']}：{person.get('stable_profile') or person.get('role') or '状态待正文推进'}"
            for person in contract["main_cast"]
        ],
        "evidence_and_object_flow": [],
        "world_timeline_canon": [*contract["canon_world"], *contract["canon_timeline"]],
        "unresolved_obligations": list(contract["ending_obligations"]),
        "recent_episode_memory": [],
    }


def _apply_verifier_updates(
    continuity_state: dict[str, Any],
    *,
    batch_indices: list[int],
    batch_text: str,
    verdict: dict[str, Any],
    plans: dict[int, dict[str, Any]],
) -> dict[str, Any]:
    next_state = {key: list(value) for key, value in continuity_state.items()}
    local_integrity_ok = bool(verdict.get("local_integrity_ok", True))
    if not local_integrity_ok:
        next_state["recent_episode_memory"] = next_state["recent_episode_memory"][-6:]
        return next_state

    updates = verdict.get("continuity_updates") if isinstance(verdict.get("continuity_updates"), dict) else {}
    if verdict.get("status") == "verified_accept":
        for key in [
            "committed_story_states",
            "character_states",
            "evidence_and_object_flow",
            "world_timeline_canon",
            "unresolved_obligations",
        ]:
            if isinstance(updates.get(key), list):
                next_state[key] = _dedupe_keep_order([*next_state.get(key, []), *_string_list(updates[key])])[-12:]

    summaries = verdict.get("episode_summaries") if isinstance(verdict.get("episode_summaries"), list) else []
    clean_summaries = []
    for item in summaries:
        if isinstance(item, dict) and item.get("episode") and item.get("summary"):
            clean_summaries.append({"episode": int(item["episode"]), "summary": str(item["summary"])[:220]})
    if not clean_summaries:
        for idx in batch_indices:
            plan = plans[idx]
            clean_summaries.append(
                {
                    "episode": idx,
                    "summary": f"{plan['action_or_conflict']} -> {plan['end_state']}",
                }
            )
    next_state["recent_episode_memory"] = [*next_state["recent_episode_memory"], *clean_summaries][-6:]
    for idx in batch_indices:
        plan = plans[idx]
        next_state["committed_story_states"] = _dedupe_keep_order(
            [
                *next_state["committed_story_states"],
                f"第{idx}集完成：{plan['action_or_conflict']}；结果：{plan['end_state']}",
            ]
        )[-12:]
    return next_state


def _compact_contract(contract: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": contract["title"],
        "theme": contract["theme"],
        "story_outline": contract["story_outline"][:360],
        "main_cast": [
            {"name": item["name"], "role": item.get("role", ""), "arc": item.get("arc", "")}
            for item in contract["main_cast"]
        ],
        "background_anchors": [
            {"name": item["name"], "function": item.get("function") or item.get("role", "")}
            for item in contract["background_anchors"]
        ],
        "canon_world": contract["canon_world"][:8],
        "canon_timeline": contract["canon_timeline"][:8],
        "pressure_curve": contract["pressure_curve"][:8],
        "ending_obligations": contract["ending_obligations"][:10],
    }


def _compact_contract_without_episode_plan(contract: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": str(contract.get("title") or ""),
        "theme": str(contract.get("theme") or ""),
        "story_outline": str(contract.get("story_outline") or "")[:420],
        "main_cast": [
            {
                "name": str(item.get("name") or ""),
                "role": str(item.get("role") or ""),
                "arc": str(item.get("arc") or "")[:90],
            }
            for item in (contract.get("main_cast") or [])[:8]
            if isinstance(item, dict)
        ],
        "background_anchors": [
            {
                "name": str(item.get("name") or ""),
                "function": str(item.get("function") or item.get("role") or "")[:90],
            }
            for item in (contract.get("background_anchors") or [])[:8]
            if isinstance(item, dict)
        ],
        "canon_world": _string_list(contract.get("canon_world") or [])[:8],
        "canon_timeline": _string_list(contract.get("canon_timeline") or [])[:12],
        "pressure_curve": _string_list(contract.get("pressure_curve") or [])[:8],
        "ending_obligations": _string_list(contract.get("ending_obligations") or [])[:10],
    }


def _episode_plan_tail(plan: dict[str, Any], count: int) -> dict[str, Any]:
    if not isinstance(plan, dict) or not plan:
        return {}
    numbered = sorted((_episode_number(str(key)), value) for key, value in plan.items())
    return {str(idx): value for idx, value in numbered[-count:] if idx > 0}


def _compact_continuity_state(state: dict[str, Any]) -> dict[str, Any]:
    compact = {}
    limits = {
        "committed_story_states": 8,
        "character_states": 8,
        "evidence_and_object_flow": 8,
        "world_timeline_canon": 10,
        "unresolved_obligations": 8,
        "recent_episode_memory": 4,
    }
    for key, limit in limits.items():
        value = state.get(key) or []
        if key == "recent_episode_memory":
            compact[key] = value[-limit:]
        else:
            compact[key] = _string_list(value)[-limit:]
    return compact


def _episode_plan_is_complete(plan: dict[str, Any]) -> bool:
    return all(
        str(plan.get(key) or "").strip()
        for key in _episode_plan_fields()
    )


def _plan_anchor_units(plan: dict[str, Any]) -> list[str]:
    if not isinstance(plan, dict):
        return []
    return [
        str(plan.get(key) or "").strip()
        for key in _episode_plan_fields()
        if str(plan.get(key) or "").strip()
    ]


def _episode_plan_fields() -> list[str]:
    return [
        "start_state",
        "action_or_conflict",
        "new_information",
        "consequence",
        "end_state",
        "new_pressure",
        "irreversible_cost_or_choice",
        "payoff_or_setup",
        "anti_repeat_note",
    ]


def _local_batch_reasons(batch_text: str, batch_indices: list[int], *, min_zh_chars: int = 180) -> list[str]:
    reasons: list[str] = []
    extracted = _extract_batch_episode_texts(batch_text, batch_indices)
    for idx in batch_indices:
        episode = extracted.get(idx, "")
        if not episode:
            reasons.append(f"missing_episode:{idx}")
            continue
        body = re.sub(rf"^\s*第{idx}集[：:、.\s-]*", "", episode).strip()
        if _zh_char_count(body) < min_zh_chars:
            reasons.append(f"episode_too_short:{idx}")
        if body and body[-1] not in "。！？!?」』”’）)":
            reasons.append(f"episode_tail_incomplete:{idx}")
    return reasons


def _verifier_accepts(verdict: dict[str, Any]) -> bool:
    return _verifier_strictly_accepts(verdict)


def _verifier_strictly_accepts(verdict: dict[str, Any]) -> bool:
    return verdict.get("status") == "verified_accept" and verdict.get("valid_json") is not False


def _verifier_can_continue_unverified(verdict: dict[str, Any]) -> bool:
    return verdict.get("status") == "accepted_unverified" and verdict.get("valid_json") is not False


def _extract_batch_episode_texts(text: str, indices: list[int]) -> dict[int, str]:
    result: dict[int, str] = {}
    text = _sanitize_batch_text(text)
    if not text:
        return result
    pattern = re.compile(r"(?m)(^\s*第\s*([0-9一二三四五六七八九十百]+)\s*集[：:、.\s-]*)")
    matches = list(pattern.finditer(text))
    wanted = set(indices)
    for pos, match in enumerate(matches):
        idx = _episode_number(match.group(2))
        if idx not in wanted:
            continue
        start = match.start()
        end = matches[pos + 1].start() if pos + 1 < len(matches) else len(text)
        result[idx] = _ensure_episode_heading(idx, text[start:end].strip())
    if not result and len(indices) == 1:
        result[indices[0]] = _ensure_episode_heading(indices[0], text.strip())
    return result


def _ensure_episode_heading(index: int, episode: str) -> str:
    episode = _normalize_episode_heading_lines(str(episode or "")).strip()
    if re.match(rf"^第\s*{index}\s*集[：:、.\s-]*", episode):
        return re.sub(rf"^第\s*{index}\s*集[：:、.\s-]*", f"第{index}集：", episode, count=1)
    if re.match(r"^第\s*[一二三四五六七八九十百]+\s*集", episode):
        return f"第{index}集：" + re.sub(r"^第\s*[一二三四五六七八九十百]+\s*集[：:、.\s-]*", "", episode, count=1)
    return f"第{index}集：{episode}"


def _assemble_script(header: str, episode_texts: list[str]) -> str:
    return header.rstrip() + "\n\n" + "\n\n".join(text.strip() for text in episode_texts if text.strip()) + "\n"


def _final_contract_reasons(draft: str, contract: dict[str, Any], schedule: dict[str, Any]) -> list[str]:
    reasons = []
    for label in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        if label not in draft:
            reasons.append(f"missing:{label}")
        else:
            reasons.append(f"has:{label}")
    episode_numbers = sorted(set(_episode_number(value) for value in re.findall(r"第\s*([0-9一二三四五六七八九十百]+)\s*集", draft)))
    if len(episode_numbers) == schedule["episode_count"]:
        reasons.append(f"episode_count_ok:{schedule['episode_count']}")
    else:
        reasons.append(f"episode_count_mismatch:{len(episode_numbers)}")
    if len(contract.get("episode_plan") or {}) == schedule["episode_count"]:
        reasons.append("planning_contract_episode_plan_ok")
    else:
        reasons.append("planning_contract_episode_plan_missing")
    return reasons


def _continuity_state_text(state: dict[str, Any]) -> str:
    lines = []
    for key in [
        "committed_story_states",
        "character_states",
        "evidence_and_object_flow",
        "world_timeline_canon",
        "unresolved_obligations",
        "recent_episode_memory",
    ]:
        value = state.get(key) or []
        lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    return "\n".join(lines)


def _non_empty_fields(state: dict[str, Any]) -> list[str]:
    return [key for key, value in state.items() if bool(value)]


def _expected_episode_count(case) -> int:
    raw = str(case.constraints.get("episode_count") or "")
    match = re.search(r"\d+", raw)
    return int(match.group(0)) if match else 30


def _character_range(case) -> tuple[int, int]:
    raw = str(case.constraints.get("characters") or "")
    nums = [int(item) for item in re.findall(r"\d+", raw)]
    if len(nums) >= 2:
        return nums[0], nums[1]
    if len(nums) == 1:
        return nums[0], nums[0]
    return 3, 8


def _episode_batch_token_cap(batch_indices: list[int], expected_episodes: int, schedule: dict[str, Any]) -> int:
    if batch_indices and batch_indices[-1] >= expected_episodes:
        return int(schedule["final_episode_batch_max_tokens"])
    return int(schedule["episode_batch_max_tokens"])


def _batch_label(indices: list[int]) -> str:
    return f"{indices[0]}-{indices[-1]}"


def _normalize_people(items: list[Any]) -> list[dict[str, Any]]:
    people = []
    for item in items:
        if isinstance(item, dict):
            people.append(
                {
                    "name": str(item.get("name") or "").strip(),
                    "role": str(item.get("role") or item.get("function") or "").strip(),
                    "function": str(item.get("function") or item.get("role") or "").strip(),
                    "stable_profile": str(item.get("stable_profile") or item.get("fixed_facts") or "").strip(),
                    "fixed_facts": str(item.get("fixed_facts") or item.get("stable_profile") or "").strip(),
                    "arc": str(item.get("arc") or "").strip(),
                    "relationships": _string_list(item.get("relationships") or []),
                }
            )
        elif str(item).strip():
            people.append(
                {
                    "name": str(item).strip(),
                    "role": "",
                    "function": "",
                    "stable_profile": "",
                    "fixed_facts": "",
                    "arc": "",
                    "relationships": [],
                }
            )
    return [item for item in people if item["name"]]


def _string_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _dedupe_keep_order(items: list[str]) -> list[str]:
    seen = set()
    result = []
    for item in items:
        text = str(item).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        result.append(text)
    return result


def _extract_json_object(text: str) -> Any:
    text = str(text or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            payload, _end = decoder.raw_decode(text[index:])
            return payload
        except json.JSONDecodeError:
            continue
    return None


def _strip_meta_tail(text: str) -> str:
    text = str(text or "")
    markers = ["检查说明：", "自检：", "说明：", "JSON：", "```"]
    cut = len(text)
    for marker in markers:
        pos = text.find(marker)
        if pos > 0:
            cut = min(cut, pos)
    return text[:cut].strip()


def _sanitize_batch_text(text: str) -> str:
    text = _strip_meta_tail(text)
    text = _normalize_episode_heading_lines(text)
    text = _strip_preface_before_first_episode(text)
    return text.strip()


def _normalize_episode_heading_lines(text: str) -> str:
    lines = []
    for line in str(text or "").splitlines():
        lines.append(_normalize_possible_episode_heading_line(line))
    return "\n".join(lines)


def _normalize_possible_episode_heading_line(line: str) -> str:
    original = str(line or "")
    stripped = original.strip()
    if not stripped:
        return original

    candidate = re.sub(r"^\s*#{1,6}\s*", "", stripped)
    candidate = re.sub(r"^\s*[-*]\s+", "", candidate)
    if candidate.startswith("**"):
        candidate = candidate[2:].lstrip()
    if candidate.endswith("**"):
        candidate = candidate[:-2].rstrip()
    candidate = candidate.strip()

    match = EPISODE_HEADING_PATTERN.match(candidate)
    if not match:
        return original

    number = match.group(1)
    rest = match.group(2).strip()
    rest = re.sub(r"^[：:、.\-\s]+", "", rest).strip()
    rest = re.sub(r"^《[^》]{1,40}》\s*", "", rest).strip()
    rest = re.sub(r"^[「“\"][^」”\"]{1,40}[」”\"]\s*", "", rest).strip()
    rest = re.sub(r"^\*+\s*", "", rest).strip()
    if rest:
        return f"第{number}集：{rest}"
    return f"第{number}集："


def _strip_preface_before_first_episode(text: str) -> str:
    match = re.search(r"(?m)^\s*第\s*[0-9一二三四五六七八九十百]+\s*集[：:、.\s-]*", str(text or ""))
    if not match:
        return str(text or "")
    return str(text or "")[match.start():]


def _short_text(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(text) <= limit:
        return text
    return text[: max(0, limit - 1)].rstrip() + "…"


def _zh_char_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", str(text or "")))


def _episode_number(raw: str) -> int:
    raw = str(raw or "").strip()
    if raw.isdigit():
        return int(raw)
    digit_match = re.search(r"\d+", raw)
    if digit_match:
        return int(digit_match.group(0))
    numerals = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
    if raw == "十":
        return 10
    if raw.startswith("十"):
        return 10 + numerals.get(raw[-1], 0)
    if "十" in raw:
        left, right = raw.split("十", 1)
        return numerals.get(left, 0) * 10 + numerals.get(right, 0)
    return numerals.get(raw, 0)
