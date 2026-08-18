from __future__ import annotations

import json
import re
from typing import Any

from autotts_script.workflow import WorkflowResult


NAME = "long30_v18_invariant_fact_assertion"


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

FACT_ASSERTION_KINDS = {
    "first_encounter",
    "deadline_or_window",
    "relationship_phase",
    "identity_reveal",
    "major_reveal",
    "irreversible_choice",
    "final_state",
    "location_time_anchor",
    "location_or_group_state",
    "group_membership",
    "status_transition",
    "obligation_payoff",
}

SEMANTIC_HARD_ISSUE_TYPES = {
    "timeline_conflict",
    "repeated_action",
    "state_rollback",
    "canon_conflict",
    "invariant_conflict",
    "relationship_regression",
    "event_target_conflict",
    "event_role_conflict",
    "narrative_scale_conflict",
    "outcome_conflict",
    "world_rule_conflict",
    "fact_assertion_conflict",
}

PLANNING_CONTRACT_REQUIRED_KEYS = {
    "title",
    "theme",
    "main_cast",
    "background_anchors",
    "story_outline",
    "canon_world",
    "canon_timeline",
    "ending_obligations",
    "pressure_curve",
}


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
    raw_contract, contract = _repair_planning_contract_json_if_needed(
        llm=llm,
        ctx=ctx,
        case=case,
        raw_contract=raw_contract,
        schedule=schedule,
        attempt_label="initial",
    )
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
        raw_contract, contract = _repair_planning_contract_json_if_needed(
            llm=llm,
            ctx=ctx,
            case=case,
            raw_contract=raw_contract,
            schedule=schedule,
            attempt_label=f"repair_{attempt}",
        )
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
    invariant_result = _build_global_invariant_register(
        llm=llm,
        ctx=ctx,
        case=case,
        contract=contract,
        schedule=schedule,
    )
    if invariant_result.get("reasons"):
        ctx.record("global_invariant_failed", reasons=invariant_result["reasons"])
        return WorkflowResult(
            script="",
            success=False,
            error="global_invariant_failed:" + ",".join(invariant_result["reasons"]),
            metadata={
                "strategy": NAME,
                "planning_contract": contract,
                "global_invariant_result": invariant_result,
            },
        )
    contract["global_invariants"] = invariant_result["global_invariants"]
    # The canonical artifact must satisfy the declared output contract. A
    # scene-only convenience view is exported separately by the harness.
    header = _render_header(contract)
    continuity_state = _initial_continuity_state(contract)
    ctx.record(
        "planning_contract_locked",
        title=contract["title"],
        main_cast_count=len(contract["main_cast"]),
        background_anchor_count=len(contract["background_anchors"]),
        episode_plan_count=len(contract["episode_plan"]),
        global_invariant_count=len(contract.get("global_invariants") or []),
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
                hard_fail_reason=batch_verdict.get("hard_fail_reason") or "batch_integrity_failed",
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

    draft = _normalize_final_scene_surface(_assemble_script(header, episode_texts))
    final_reasons = _final_contract_reasons(draft, contract, schedule)
    ctx.record(
        "search_final_verifier",
        score=max(0, 25 - len(final_reasons) * 3),
        reasons=final_reasons,
        zh_chars=_zh_char_count(draft),
    )
    canon_bible = _build_canon_bible(contract, continuity_state)
    return WorkflowResult(
        script=draft,
        metadata={
            "strategy": NAME,
            "planning_contract": contract,
            "global_invariants": contract.get("global_invariants") or [],
            "canon_bible_initial": canon_bible["initial"],
            "canon_delta_log": canon_bible["delta_log"],
            "canon_bible_final": canon_bible["final"],
            "fact_assertion_index": continuity_state.get("fact_assertion_index") or [],
            "immutable_fact_register": continuity_state.get("immutable_fact_register") or [],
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
        if verifier["hard_failed"]:
            verifier["hard_fail_reason"] = (
                "local_integrity_with_no_repair_budget"
                if local_reasons
                else "explicit_conflict_with_no_repair_budget"
            )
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
        repair_contract = _build_repair_contract(current_verifier, current_local_reasons, batch_indices)
        repair_prompt = _episode_batch_repair_prompt(
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=current_text,
            verifier=current_verifier,
            local_reasons=current_local_reasons,
            repair_contract=repair_contract,
            schedule=schedule,
        )
        ctx.record(
            "episode_batch_repair_request",
            batch=_batch_label(batch_indices),
            attempt=attempt,
            reasons=(current_verifier.get("issues") or []) + current_local_reasons,
            repair_contract=repair_contract,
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
        post_verifier = _guard_post_repair_verdict(
            previous=current_verifier,
            post=post_verifier,
            batch_indices=batch_indices,
        )
        if post_verifier.get("guarded_post_repair"):
            extraction_verifier = _run_post_repair_extraction_verifier(
                llm=llm,
                case=case,
                contract=contract,
                batch_indices=batch_indices,
                continuity_state=continuity_state,
                batch_text=repaired_text,
                previous=current_verifier,
                schedule=schedule,
                purpose_suffix=purpose_suffix,
            )
            ctx.record(
                "post_repair_extraction_done",
                batch=_batch_label(batch_indices),
                attempt=attempt,
                status=extraction_verifier.get("status"),
                valid_json=extraction_verifier.get("valid_json"),
                issue_count=len(extraction_verifier.get("issues") or []),
                fact_assertion_count=len(extraction_verifier.get("fact_assertions") or []),
                summary_count=len(extraction_verifier.get("episode_summaries") or []),
            )
            if _post_repair_extraction_accepts(extraction_verifier):
                post_verifier = {
                    **extraction_verifier,
                    "post_repair_extracted": True,
                }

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
            if attempt == repair_attempts:
                accepted_verdict["hard_fail_reason"] = (
                    "local_integrity_after_repair"
                    if repaired_local_reasons
                    else "explicit_conflict_after_repair"
                )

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


def _repair_batch_after_late_verdict(
    *,
    llm,
    ctx,
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    batch_text: str,
    verdict: dict[str, Any],
    schedule: dict[str, Any],
    source: str = "late_recovery",
) -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
    """Give a concrete issue discovered after normal verification one local repair.

    Late semantic extraction must not bypass the repair loop merely because it
    ran after the original repair decision. This helper deliberately performs
    one batch-local rewrite followed by the full verifier. It never accepts a
    surviving explicit conflict and never rewrites surrounding batches.
    """

    label = _batch_label(batch_indices)
    current_text = _sanitize_batch_text(batch_text).strip()
    local_reasons = _local_batch_reasons(
        current_text,
        batch_indices,
        min_zh_chars=int(schedule["episode_min_zh_chars"]),
    )
    issues = _normalize_verifier_issues(verdict.get("issues"))
    remaining = max(0, int(schedule.get("late_recovery_repair_attempts", 1)))
    if verdict.get("status") != "needs_repair" or not issues:
        unchanged = {**verdict}
        unchanged["hard_failed"] = True
        unchanged["hard_fail_reason"] = "late_verdict_without_concrete_repair_target"
        ctx.record(
            "late_recovery_repair_failed",
            batch=label,
            source=source,
            hard_fail_reason=unchanged["hard_fail_reason"],
        )
        return current_text, unchanged, []
    if remaining <= 0:
        exhausted = {**verdict}
        exhausted["hard_failed"] = True
        exhausted["hard_fail_reason"] = "late_recovery_repair_budget_exhausted"
        ctx.record(
            "late_recovery_repair_failed",
            batch=label,
            source=source,
            hard_fail_reason=exhausted["hard_fail_reason"],
        )
        return current_text, exhausted, []

    repair_contract = _build_repair_contract(verdict, local_reasons, batch_indices)
    ctx.record(
        "late_recovery_repair_attempt",
        batch=label,
        source=source,
        attempt=1,
        issues=issues,
        local_reasons=local_reasons,
        repair_contract=repair_contract,
    )
    repaired = llm.complete(
        system=REPAIR_SYSTEM,
        user=_episode_batch_repair_prompt(
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=current_text,
            verifier=verdict,
            local_reasons=local_reasons,
            repair_contract=repair_contract,
            schedule=schedule,
        ),
        temperature=schedule["repair_temperature"],
        max_tokens=_episode_batch_token_cap(batch_indices, schedule["episode_count"], schedule),
        purpose=f"long30_v18_{source}_{batch_indices[0]}_{batch_indices[-1]}_repair_1",
    )
    repaired_text = _sanitize_batch_text(repaired).strip()
    repaired_local_reasons = _local_batch_reasons(
        repaired_text,
        batch_indices,
        min_zh_chars=int(schedule["episode_min_zh_chars"]),
    )
    suffix = f"post_{source}_repair"
    post = _run_batch_verifier(
        llm=llm,
        case=case,
        contract=contract,
        batch_indices=batch_indices,
        continuity_state=continuity_state,
        batch_text=repaired_text,
        local_reasons=repaired_local_reasons,
        schedule=schedule,
        purpose_suffix=suffix,
    )
    post = _guard_post_repair_verdict(previous=verdict, post=post, batch_indices=batch_indices)
    if post.get("guarded_post_repair"):
        extracted = _run_post_repair_extraction_verifier(
            llm=llm,
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=repaired_text,
            previous=verdict,
            schedule=schedule,
            purpose_suffix=suffix,
        )
        ctx.record(
            "post_repair_extraction_done",
            batch=label,
            attempt=1,
            source=source,
            status=extracted.get("status"),
            valid_json=extracted.get("valid_json"),
            issue_count=len(extracted.get("issues") or []),
            fact_assertion_count=len(extracted.get("fact_assertions") or []),
            summary_count=len(extracted.get("episode_summaries") or []),
        )
        if _post_repair_extraction_accepts(extracted):
            post = {**extracted, "post_repair_extracted": True}

    if _verifier_strictly_accepts(post) and not repaired_local_reasons:
        outcome = "verified_accept"
        accepted = {**post, "hard_failed": False}
    elif (
        _verifier_can_continue_unverified(post)
        and not repaired_local_reasons
        and not _verdict_has_semantic_hard_issue(post)
    ):
        outcome = "accepted_unverified"
        accepted = {**post, "hard_failed": False, "late_repair_protocol_uncertainty": True}
    else:
        outcome = "rejected"
        accepted = {
            **post,
            "status": "rejected",
            "hard_failed": True,
            "hard_fail_reason": (
                "local_integrity_after_late_recovery_repair"
                if repaired_local_reasons
                else "explicit_conflict_after_late_recovery_repair"
            ),
        }

    accepted["local_reasons"] = repaired_local_reasons
    accepted["local_integrity_ok"] = not repaired_local_reasons
    if repaired_local_reasons:
        accepted["issues"] = list(accepted.get("issues") or []) + repaired_local_reasons
    event = {
        "batch": label,
        "attempt": 1,
        "source": source,
        "status": outcome,
        "post_valid_json": post.get("valid_json"),
        "post_issue_count": len(post.get("issues") or []),
        "post_local_reasons": repaired_local_reasons,
    }
    ctx.record("repair_outcome", **event)
    ctx.record(
        "batch_verifier_done",
        batch=label,
        source=suffix,
        status=accepted.get("status"),
        valid_json=post.get("valid_json"),
        issue_count=len(accepted.get("issues") or []),
        local_reasons=repaired_local_reasons,
    )
    ctx.record(
        "late_recovery_repair_success" if not accepted.get("hard_failed") else "late_recovery_repair_failed",
        batch=label,
        source=source,
        status=outcome,
        hard_fail_reason=accepted.get("hard_fail_reason"),
    )
    return repaired_text, accepted, [event]


def _guard_post_repair_verdict(
    *,
    previous: dict[str, Any],
    post: dict[str, Any],
    batch_indices: list[int],
) -> dict[str, Any]:
    if not _verdict_has_semantic_hard_issue(previous):
        return post
    if post.get("status") != "verified_accept" or post.get("valid_json") is False:
        return post
    fact_assertions = _normalize_fact_assertions(post.get("fact_assertions"))
    canon_deltas = _normalize_canon_deltas(post.get("canon_deltas"))
    summaries = post.get("episode_summaries") if isinstance(post.get("episode_summaries"), list) else []
    if fact_assertions and summaries:
        return post
    guarded = {
        **post,
        "status": "needs_repair",
        "guarded_post_repair": True,
        "issues": list(post.get("issues") or [])
        + [
            {
                "type": "verifier_uncertain",
                "episode": batch_indices[0] if batch_indices else None,
                "description": "硬冲突修复后缺少事实断言或分集摘要",
                "repair_instruction": "重写本批并让检查器抽取新事实承接。",
            }
        ],
    }
    if not fact_assertions:
        guarded["fact_assertions"] = []
    if not canon_deltas:
        guarded["canon_deltas"] = []
    if not summaries:
        guarded["episode_summaries"] = []
    return guarded


def _post_repair_extraction_accepts(verdict: dict[str, Any]) -> bool:
    if verdict.get("status") != "verified_accept":
        return False
    if _verdict_has_semantic_hard_issue(verdict):
        return False
    summaries = verdict.get("episode_summaries") if isinstance(verdict.get("episode_summaries"), list) else []
    facts = _normalize_fact_assertions(verdict.get("fact_assertions"))
    return bool(summaries and facts)


def _run_post_repair_extraction_verifier(
    *,
    llm,
    case,
    contract: dict[str, Any],
    batch_indices: list[int],
    continuity_state: dict[str, Any],
    batch_text: str,
    previous: dict[str, Any],
    schedule: dict[str, Any],
    purpose_suffix: str,
) -> dict[str, Any]:
    raw = llm.complete(
        system=(
            "你是修复后事实抽取确认器。只输出一个 JSON 对象。"
            "不要重写剧本，不要解释。若上一轮硬问题仍存在，输出 needs_repair；"
            "若已消失，输出 verified_accept，并必须抽取 fact_assertions 与 episode_summaries。"
        ),
        user=_post_repair_extraction_prompt(
            case=case,
            contract=contract,
            batch_indices=batch_indices,
            continuity_state=continuity_state,
            batch_text=batch_text,
            previous=previous,
        ),
        temperature=0.0,
        max_tokens=schedule["verifier_retry_max_tokens"],
        purpose=f"long30_v18_post_repair_extract_{batch_indices[0]}_{batch_indices[-1]}_{purpose_suffix}",
    )
    payload = _extract_json_object(raw)
    if not isinstance(payload, dict):
        failed = _verifier_protocol_failure(batch_indices, "post_repair_extraction_invalid_json")
        failed["post_repair_extraction_failed"] = True
        return failed
    verdict = _normalize_verifier_payload(payload)
    verdict["post_repair_extraction"] = True
    return verdict


def _verdict_has_semantic_hard_issue(verdict: dict[str, Any]) -> bool:
    if any(_canon_delta_is_conflict(item) for item in _normalize_canon_deltas(verdict.get("canon_deltas"))):
        return True
    if any(_assertion_conflict_is_hard(item) for item in _normalize_assertion_conflicts(verdict.get("assertion_conflicts"))):
        return True
    for issue in verdict.get("issues") or []:
        if not isinstance(issue, dict):
            continue
        if str(issue.get("type") or "") in SEMANTIC_HARD_ISSUE_TYPES:
            return True
    return False


def _only_soft_plan_miss_issues(issues: list[dict[str, Any]]) -> bool:
    if not issues:
        return False
    return all(str(item.get("type") or "") == "plan_miss" for item in issues if isinstance(item, dict))


def _verdict_has_hard_repair_target(verdict: dict[str, Any]) -> bool:
    if any(_canon_delta_is_conflict(item) for item in _normalize_canon_deltas(verdict.get("canon_deltas"))):
        return True
    if any(_assertion_conflict_is_hard(item) for item in _normalize_assertion_conflicts(verdict.get("assertion_conflicts"))):
        return True
    for issue in _normalize_verifier_issues(verdict.get("issues")):
        if str(issue.get("type") or "") in SEMANTIC_HARD_ISSUE_TYPES:
            return True
    return False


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
    canon_deltas = _normalize_canon_deltas(payload.get("canon_deltas"))
    fact_assertions = _normalize_fact_assertions(payload.get("fact_assertions"))
    assertion_conflicts = _normalize_assertion_conflicts(payload.get("assertion_conflicts"))
    conflict_deltas = [item for item in canon_deltas if _canon_delta_is_conflict(item)]
    hard_assertion_conflicts = [item for item in assertion_conflicts if _assertion_conflict_is_hard(item)]
    if conflict_deltas and status == "verified_accept":
        status = "needs_repair"
    if hard_assertion_conflicts and status == "verified_accept":
        status = "needs_repair"
    if conflict_deltas and not issues:
        issues = [
            {
                "type": str(conflict_deltas[0].get("kind") or "invariant_conflict")[:40],
                "episode": conflict_deltas[0].get("episode"),
                "description": str(conflict_deltas[0].get("claim") or "")[:120],
                "repair_instruction": "按全局不变量局部修复本批，不要改写其他集。",
            }
        ]
    if hard_assertion_conflicts and not issues:
        issues = [
            {
                "type": "fact_assertion_conflict",
                "episode": hard_assertion_conflicts[0].get("episode"),
                "description": str(hard_assertion_conflicts[0].get("claim") or "")[:120],
                "repair_instruction": str(
                    hard_assertion_conflicts[0].get("repair_instruction")
                    or "按既有事实断言局部修复本批，不要重置前文事实。"
                )[:120],
            }
        ]
    if _only_soft_plan_miss_issues(issues) and not conflict_deltas and not hard_assertion_conflicts:
        status = "accepted_unverified"
    return {
        "status": status,
        "valid_json": True,
        "issues": issues,
        "continuity_updates": updates,
        "episode_summaries": summaries,
        "canon_deltas": canon_deltas,
        "fact_assertions": fact_assertions,
        "assertion_conflicts": assertion_conflicts,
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


def _normalize_canon_deltas(raw_deltas: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_deltas, list):
        return []
    allowed = {
        "state_change",
        "canon_reveal",
        "local_detail",
        "foundation_change_risk",
        "timeline_conflict",
        "relationship_phase",
        "relationship_regression",
        "event_target_conflict",
        "event_role_conflict",
        "narrative_scale_conflict",
        "outcome_conflict",
        "world_rule_conflict",
    }
    output: list[dict[str, Any]] = []
    for item in raw_deltas[:8]:
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind") or "local_detail").strip()
        if kind not in allowed:
            kind = "local_detail"
        output.append(
            {
                "kind": kind,
                "episode": item.get("episode"),
                "subject": str(item.get("subject") or "全剧")[:80],
                "claim": str(item.get("claim") or item.get("new_state") or "")[:180],
                "against_invariant_id": str(item.get("against_invariant_id") or "")[:40],
                "evidence_span": str(item.get("evidence_span") or "")[:120],
                "severity": str(item.get("severity") or "info")[:20],
            }
        )
    return [item for item in output if item["claim"]]


def _normalize_fact_assertions(raw_assertions: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_assertions, list):
        return []
    output: list[dict[str, Any]] = []
    for item in raw_assertions[:8]:
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind") or "major_reveal").strip()
        if kind not in FACT_ASSERTION_KINDS:
            kind = "major_reveal"
        stability = str(item.get("stability") or "soft").strip()
        if stability not in {"hard", "soft"}:
            stability = "soft"
        assertion = {
            "kind": kind,
            "episode": item.get("episode"),
            "subject": str(item.get("subject") or "全剧")[:80],
            "predicate": str(item.get("predicate") or "")[:60],
            "object": str(item.get("object") or "")[:80],
            "claim": str(item.get("claim") or "")[:180],
            "time_anchor": str(item.get("time_anchor") or "")[:80],
            "evidence_span": str(item.get("evidence_span") or "")[:120],
            "stability": stability,
        }
        if assertion["claim"] or assertion["predicate"] or assertion["object"]:
            output.append(assertion)
    return output


def _normalize_assertion_conflicts(raw_conflicts: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_conflicts, list):
        return []
    output: list[dict[str, Any]] = []
    for item in raw_conflicts[:3]:
        if not isinstance(item, dict):
            continue
        comparison = str(item.get("comparison") or "soft_drift").strip()
        if comparison not in {"consistent_extension", "clarification", "soft_drift", "hard_conflict"}:
            comparison = "soft_drift"
        severity = str(item.get("severity") or ("major" if comparison == "hard_conflict" else "minor")).strip()
        if severity not in {"info", "minor", "major", "critical"}:
            severity = "minor"
        output.append(
            {
                "comparison": comparison,
                "episode": item.get("episode"),
                "against": str(item.get("against") or "")[:160],
                "claim": str(item.get("claim") or "")[:160],
                "evidence_span": str(item.get("evidence_span") or "")[:100],
                "severity": severity,
                "repair_instruction": str(item.get("repair_instruction") or "")[:120],
            }
        )
    return [item for item in output if item["claim"] or item["against"]]


def _canon_delta_is_conflict(item: dict[str, Any]) -> bool:
    return str(item.get("kind")) in {
        "foundation_change_risk",
        "timeline_conflict",
        "relationship_regression",
        "event_target_conflict",
        "event_role_conflict",
        "narrative_scale_conflict",
        "outcome_conflict",
        "world_rule_conflict",
    } and str(item.get("severity") or "major") != "info"


def _assertion_conflict_is_hard(item: dict[str, Any]) -> bool:
    return str(item.get("comparison")) == "hard_conflict" or str(item.get("severity")) in {"major", "critical"}


def _fact_assertion_to_string(item: dict[str, Any]) -> str:
    parts = [
        f"第{item.get('episode') or '?'}集",
        str(item.get("kind") or "major_reveal"),
        str(item.get("subject") or "全剧")[:60],
        str(item.get("predicate") or "")[:50],
        str(item.get("object") or "")[:60],
        str(item.get("claim") or "")[:140],
    ]
    if item.get("time_anchor"):
        parts.append(f"time={str(item.get('time_anchor'))[:60]}")
    if item.get("stability"):
        parts.append(f"stability={item.get('stability')}")
    return "|".join(part for part in parts if part)


def _verifier_protocol_failure(batch_indices: list[int], reason: str) -> dict[str, Any]:
    return {
        "status": "accepted_unverified",
        "valid_json": False,
        "verifier_protocol_failure": True,
        "issues": [
            {
                "type": "verifier_protocol_error",
                "episode": batch_indices[0] if batch_indices else None,
                "description": reason,
                "repair_instruction": "记录检查器协议风险；若本地结构完整，不因检查器 JSON 失败重写正文。",
            }
        ],
        "continuity_updates": {},
        "canon_deltas": [],
        "fact_assertions": [],
        "assertion_conflicts": [],
        "episode_summaries": [],
        "hard_failed": False,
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
    if not local_reasons and not _verdict_has_hard_repair_target(verdict):
        verdict["clarification_skipped"] = True
        verdict["clarification_skip_reason"] = "accepted_unverified_without_hard_target"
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
        clarified["clarification_uncertain"] = True
    return clarified


def _schedule(case, beta):
    episode_count = _expected_episode_count(case)
    return {
        "episode_count": episode_count,
        "episode_batch_size": 2,
        "episode_batch_size_rationale": (
            "v18 keeps two-episode batches because current evidence points to cross-batch canon drift; "
            "this version changes the state and verifier mechanism before increasing rollout width."
        ),
        "planning_temperature": 0.35 + min(0.2, float(beta) * 0.1),
        "draft_temperature": 0.6 + min(0.15, float(beta) * 0.1),
        "repair_temperature": 0.25,
        "verifier_temperature": 0.0,
        "planning_max_tokens": 9000,
        "base_planning_max_tokens": 2600,
        "episode_plan_segment_max_tokens": 4200,
        "episode_plan_segment_size": 5,
        "planning_reconciliation_max_tokens": 3000,
        "planning_reconciliation_retry_max_tokens": 1800,
        "planning_reconciliation_patch_max_tokens": 3200,
        "global_invariant_max_tokens": 2600,
        "global_invariant_retry_max_tokens": 1200,
        "episode_batch_max_tokens": 3600,
        "final_episode_batch_max_tokens": 4400,
        "verifier_max_tokens": 1300,
        "verifier_retry_max_tokens": 900,
        "episode_min_zh_chars": 320,
        "episode_target_zh_chars": 460,
        "planning_repair_attempts": 1,
        "planning_json_repair_attempts": 1,
        "batch_repair_attempts": 3,
        "late_foundation_freeze_episode": max(1, int(episode_count * 0.65)),
    }


def _build_global_invariant_register(*, llm, ctx, case, contract: dict[str, Any], schedule: dict[str, Any]) -> dict[str, Any]:
    raw = llm.complete(
        system=(
            "你是长篇剧本全局不变量提取器。只输出 JSON，第一字符必须是 {，最后字符必须是 }。"
            "不变量必须是通用叙事结构，不得写题材词表或当前案例专用规则。"
        ),
        user=_global_invariant_prompt(case, contract, schedule),
        temperature=0.0,
        max_tokens=schedule["global_invariant_max_tokens"],
        purpose="long30_v18_global_invariants",
    )
    payload = _extract_json_object(raw)
    if not isinstance(payload, dict):
        repaired = llm.complete(
            system=(
                "你是 JSON 协议修复器。只输出一个 JSON 对象，第一字符必须是 {，最后字符必须是 }。"
                "不要解释，不要补写剧本。"
            ),
            user=_global_invariant_json_repair_prompt(raw),
            temperature=0.0,
            max_tokens=schedule["global_invariant_retry_max_tokens"],
            purpose="long30_v18_global_invariants_json_repair",
        )
        payload = _extract_json_object(repaired)
        if not isinstance(payload, dict):
            fallback = _augment_global_invariants(
                [],
                case=case,
                contract=contract,
                schedule=schedule,
            )
            if fallback:
                ctx.record(
                    "global_invariant_fallback_used",
                    reason="invalid_json_after_repair",
                    count=len(fallback),
                    kinds=[item.get("kind") for item in fallback],
                )
                return {
                    "global_invariants": fallback,
                    "reasons": [],
                    "warnings": ["global_invariants_invalid_json_fallback_used"],
                }
            return {"global_invariants": [], "reasons": ["global_invariants_invalid_json"]}
        ctx.record("global_invariant_json_repair", valid=True)
    invariants = _augment_global_invariants(
        _normalize_global_invariants(payload.get("global_invariants")),
        case=case,
        contract=contract,
        schedule=schedule,
    )
    reasons = []
    if not invariants:
        reasons.append("global_invariants_empty")
    ctx.record(
        "global_invariants_locked",
        count=len(invariants),
        kinds=[item.get("kind") for item in invariants],
        reasons=reasons,
    )
    return {"global_invariants": invariants, "reasons": reasons}


def _global_invariant_prompt(case, contract: dict[str, Any], schedule: dict[str, Any]) -> str:
    return (
        "请从用户任务、planning_contract 和 episode_plan 中提取全局不变量。"
        "这些不变量用于后续每批正文的通用一致性检查，不是题材词表。\n"
        "只输出 JSON：\n"
        "{\n"
        '  "global_invariants": [\n'
        '    {"id":"inv_1","kind":"narrative_scale|event_role|major_target|relationship_phase|identity_state|outcome_obligation|world_rule",'
        '"subject":"抽象主体或稳定名称","claim":"不可被正文改写的承诺","source":"user_task|theme|outline|timeline|character|episode_plan|ending_obligation",'
        '"lock_level":"hard|soft","evidence":"来自任务/contract的短证据"}\n'
        "  ]\n"
        "}\n\n"
        "通用提取要求：\n"
        "- narrative_scale：任务或主题承诺的叙事时间尺度、人生阶段跨度、空间/世界范围等。\n"
        "- event_role：关键过去事件或主线事件的参与者、对象、因果角色。\n"
        "- major_target：重大牺牲、证据、承诺、债务、责任、救赎或代价的目标。\n"
        "- relationship_phase：已承诺的关系推进阶段，尤其是怀疑、信任、同盟、背叛、和解、决裂等不可逆阶段。\n"
        "- identity_state：身份秘密、公开、伪装、误认、承认等状态前进方向。\n"
        "- outcome_obligation：结尾必须兑现的角色/群体/主线落点。\n"
        "- world_rule：不能被后文随意改写的世界规则。\n"
        "- 每条 claim 必须能跨题材复用；不要写成检测某个具体物品、职业、灾难、病症、技术、亲属事件的规则。\n"
        "- 如果 contract 或 episode_plan 已经与用户任务发生叙事尺度矛盾，也要把用户任务承诺提取成 hard invariant。\n\n"
        f"用户任务：{case.user_prompt}\n"
        f"总集数：{schedule['episode_count']}\n"
        f"contract 摘要：{json.dumps(_compact_contract_without_episode_plan(contract), ensure_ascii=False)}\n"
        f"episode_plan 摘要：{json.dumps(_episode_plan_digest(contract.get('episode_plan') or {}), ensure_ascii=False)}\n"
    )


def _global_invariant_json_repair_prompt(raw_output: str) -> str:
    return (
        "把上一段全局不变量提取结果整理成严格 JSON。不要增加案例专用规则。\n"
        "禁止复述原文，禁止解释，禁止写分析步骤；第一字符必须是 {，最后字符必须是 }。\n"
        "如果原文只有分析没有完整条目，也要从其中已明确说出的叙事尺度、身份状态、关系阶段、终局义务或世界规则中提取 4-8 条。\n"
        '{"global_invariants":[{"id":"inv_1","kind":"narrative_scale|event_role|major_target|relationship_phase|identity_state|outcome_obligation|world_rule",'
        '"subject":"","claim":"","source":"user_task|theme|outline|timeline|character|episode_plan|ending_obligation","lock_level":"hard|soft","evidence":""}]}\n'
        f"原始输出：\n{_short_text(raw_output, 3000)}\n"
    )


def _normalize_global_invariants(raw: Any) -> list[dict[str, str]]:
    if not isinstance(raw, list):
        return []
    allowed = {
        "narrative_scale",
        "event_role",
        "major_target",
        "relationship_phase",
        "identity_state",
        "outcome_obligation",
        "world_rule",
    }
    normalized: list[dict[str, str]] = []
    for idx, item in enumerate(raw[:14], start=1):
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind") or "").strip()
        if kind not in allowed:
            kind = "event_role"
        claim = str(item.get("claim") or "").strip()
        if not claim:
            continue
        lock_level = str(item.get("lock_level") or "hard").strip()
        if lock_level not in {"hard", "soft"}:
            lock_level = "hard"
        normalized.append(
            {
                "id": str(item.get("id") or f"inv_{idx}")[:40],
                "kind": kind,
                "subject": str(item.get("subject") or "全剧")[:80],
                "claim": claim[:220],
                "source": str(item.get("source") or "contract")[:40],
                "lock_level": lock_level,
                "evidence": str(item.get("evidence") or "")[:160],
            }
        )
    return normalized


def _augment_global_invariants(
    invariants: list[dict[str, str]],
    *,
    case,
    contract: dict[str, Any],
    schedule: dict[str, Any],
) -> list[dict[str, str]]:
    output = list(invariants)
    kinds = {item.get("kind") for item in output}

    def add(kind: str, subject: str, claim: str, source: str, evidence: str) -> None:
        if not claim.strip():
            return
        if any(item.get("kind") == kind and item.get("claim") == claim[:220] for item in output):
            return
        output.append(
            {
                "id": f"fallback_{len(output) + 1}",
                "kind": kind,
                "subject": subject[:80],
                "claim": claim[:220],
                "source": source[:40],
                "lock_level": "hard",
                "evidence": evidence[:160],
            }
        )

    if "narrative_scale" not in kinds:
        add(
            "narrative_scale",
            "全剧叙事尺度",
            f"全剧必须兑现用户任务和 {schedule['episode_count']} 集承诺的叙事跨度，不得在正文中缩短或换成另一种主线尺度。",
            "user_task",
            _short_text(str(getattr(case, "user_prompt", "")), 120),
        )
    if "world_rule" not in kinds and (contract.get("canon_timeline") or contract.get("canon_world")):
        canon_preview = "；".join(_string_list([*(contract.get("canon_world") or []), *(contract.get("canon_timeline") or [])])[:4])
        add(
            "world_rule",
            "固定世界观与时间线",
            "固定世界观与时间线中的基础事实不得在正文中被提前、延后、取消或改写；新增信息只能补充局部细节。",
            "timeline",
            canon_preview,
        )
    if "outcome_obligation" not in kinds and contract.get("ending_obligations"):
        add(
            "outcome_obligation",
            "终局义务",
            "结尾必须兑现已锁定的角色、群体、承诺、关系或主线落点，不得临时更换兑现对象。",
            "ending_obligation",
            "；".join(_string_list(contract.get("ending_obligations") or [])[:4]),
        )
    if "identity_state" not in kinds and (contract.get("main_cast") or contract.get("background_anchors")):
        names = [
            str(item.get("name") or "")
            for item in [*(contract.get("main_cast") or []), *(contract.get("background_anchors") or [])]
            if isinstance(item, dict) and str(item.get("name") or "").strip()
        ][:8]
        add(
            "identity_state",
            "人物与背景轴心",
            "人物、背景轴心和重要机构的稳定身份、经历、关系功能不得无因改写；缺席人物也按 canon 参与主线约束。",
            "character",
            "；".join(names),
        )
    if "relationship_phase" not in kinds and contract.get("pressure_curve"):
        add(
            "relationship_phase",
            "关系和压力阶段",
            "关系阶段和压力曲线必须递进；已完成的发现、信任、破裂、和解、承担等阶段不得后续重置为首次发生。",
            "outline",
            "；".join(_string_list(contract.get("pressure_curve") or [])[:4]),
        )
    return output[:14]


def _planning_contract_prompt(case, schedule):
    char_min, char_max = _character_range(case)
    required = case.constraints.get("required_elements", [])
    return (
        "请先输出一个极简 JSON planning_contract，不要写剧本正文。\n"
        "本阶段只锁定基础人物、背景轴心、世界和时间线；严禁输出 episode_plan，后续会按 5 集一段生成。\n"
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
        '  "pressure_curve": [],\n'
        '  "global_invariants": []\n'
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
        "- 严禁出现 episode_plan、episodes、分集数组、分集键名或 1-30 集内容；本阶段只写全局合同，避免 JSON 截断。\n"
        "- main_cast 只写主出场人物，数量必须在建议范围内；每个 stable_profile/arc 不超过 45 个中文字符。\n"
        "- background_anchors 只写 2-5 个重要背景轴心；每个 fixed_facts 不超过 55 个中文字符。\n"
        "- canon_world 4-6 条，每条不超过 45 个中文字符；canon_timeline 4-7 条，每条不超过 55 个中文字符。\n"
        "- story_outline 不超过 120 个中文字符；ending_obligations 3-6 条，每条不超过 45 个中文字符。\n"
        "- canon_timeline 固定大背景时间线；越到后期越不鼓励新增基础世界观或背景时间线。\n"
        "- canon_timeline 与后续 episode_plan 必须对齐：同一基础事件不能在 canon 中是一个时间点、在分集计划中又提前或延后发生。\n"
        "- canon_world 只写稳定规则；具体发生顺序优先放入 canon_timeline，并与每集 start/end state 一致。\n"
        "- ending_obligations 必须引用 main_cast 或 background_anchors 中稳定名称。\n"
        "- pressure_curve 写 5-8 条全剧压力递进节点，使用通用的压力、选择、代价、兑现语言，不写题材词表规则。\n"
        "- global_invariants 可先给少量抽象不变量：主题叙事尺度、关键事件参与者/对象/因果角色、重大承诺目标、关系阶段、终局义务对象；不要写题材规则。\n"
    )


def _planning_contract_repair_prompt(case, previous_text, reasons, schedule):
    return (
        "上一次基础 planning_contract 未通过硬门槛。请只输出修复后的极简基础 JSON 对象，不要写剧本正文，不要展开 30 集 episode_plan。\n"
        f"失败原因：{json.dumps(reasons, ensure_ascii=False)}\n"
        f"期望集数：{schedule['episode_count']}\n"
        f"用户任务：{case.user_prompt}\n\n"
        "修复硬要求：严禁出现 episode_plan、episodes、分集数组、分集键名或 1-30 集内容；"
        "只保留 title/theme/main_cast/background_anchors/story_outline/canon_world/canon_timeline/ending_obligations/pressure_curve/global_invariants。"
        "数组都要短：main_cast 按建议数量，background_anchors 2-5 条，canon_world 4-6 条，canon_timeline 4-7 条，pressure_curve 5-8 条。\n"
        "上一版内容摘要：\n"
        f"{_short_text(previous_text, 2600)}\n"
    )


def _planning_contract_json_repair_prompt(raw_contract: str) -> str:
    return (
        "下面内容本来应该是一个 planning_contract JSON 对象，但可能因为字符串内部引号、代码围栏、"
        "尾随解释或格式错误导致无法解析。\n"
        "请只做 JSON 协议修复：保留原有设定含义，不新增剧情，删除 episode_plan/episodes/分集数组/分集键名，"
        "把内部引用、队名、书名号等文本改成合法 JSON 字符串。\n"
        "必须保留这些顶层字段："
        f"{json.dumps(sorted(PLANNING_CONTRACT_REQUIRED_KEYS), ensure_ascii=False)}。\n"
        "只输出一个 JSON 对象，第一字符必须是 {，最后字符必须是 }。\n\n"
        "待修复内容：\n"
        f"{_short_text(raw_contract, 5000)}\n"
    )


def _script_scene_format_contract() -> str:
    return (
        "参考剧本格式协议（只学习格式，不学习题材、人物、设定或剧情）：\n"
        "- 每集先写独占一行的集标题：第N集：\n"
        "- 每集正文拆成若干场次，场次行独占一行，格式为“N-1 场域·具体地点，时间，内/外”，"
        "例如“3-2 城市边缘·维修间，夜，内”；场次编号必须与当前集号一致。\n"
        "- 场次行下面交替写镜头/动作行与对白行；不要写成分集梗概、散文总结或项目符号。\n"
        "- 镜头/动作/环境/转场行统一以“△ ”开头，写可拍摄的画面、动作、表情、道具、声音、字幕或镜头运动。\n"
        "- 对白行格式为“角色：（语气/动作/状态）台词”；括号可写画外音、内心OS、机械音、沉默动作等表演提示。\n"
        "- 一个场次内用多行短动作和短对白推进，不把整场压成一段长叙述；场次之间留空行。\n"
        "- 不输出 Markdown 标题、粗体符号、表格、清单、代码块、检查说明、创作说明或“本集完”尾注。\n"
    )


def _episode_batch_rollout_prompt(*, case, contract, batch_indices, continuity_state, schedule):
    plans = {str(idx): contract["episode_plan"][str(idx)] for idx in batch_indices}
    return (
        "请写当前批次的分集剧情，只输出这些集数的正文。\n"
        "不要输出人物表、大纲、解释、检查清单或元说明。\n"
        "格式硬要求：每集标题必须独占一行，严格写成“第N集：”，"
        "不要加 Markdown 标题、加粗、书名号标题、列表符号或代码块。\n\n"
        f"{_script_scene_format_contract()}\n"
        f"用户原始任务：{case.user_prompt}\n"
        f"当前批次：第{batch_indices[0]}集至第{batch_indices[-1]}集\n"
        f"当前批次锁定分集计划：\n{json.dumps(plans, ensure_ascii=False, indent=2)}\n\n"
        f"压缩 planning_contract：\n{json.dumps(_compact_contract(contract), ensure_ascii=False, indent=2)}\n\n"
        f"全局主线不变量：\n{json.dumps(contract.get('global_invariants') or [], ensure_ascii=False, indent=2)}\n\n"
        f"当前连续性状态：\n{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False, indent=2)}\n\n"
        f"受保护硬事实寄存器：\n{json.dumps(_string_list(continuity_state.get('immutable_fact_register') or [])[-80:], ensure_ascii=False, indent=2)}\n\n"
        "写作要求：\n"
        "- 每集必须承接对应 start_state，并落到对应 end_state。\n"
        "- 每集必须有行动/冲突、信息增量、后果、不可逆选择或代价，不要只写梗概。\n"
        "- 每集都要执行 new_pressure 与 payoff_or_setup，并让 anti_repeat_note 在正文中可见为不同压力形态。\n"
        "- 不得重复执行已在 committed_story_states 中完成的动作。\n"
        "- 受保护硬事实优先级高于当前批次锁定计划；若计划要求复用已死亡、已毁、已耗尽、已永久离开或已完成终局状态的对象，必须改写当前批次，不得把硬事实解释成没发生。\n"
        "- 普通硬状态可以被后续正文明确转移，但必须在本批写出可见桥接过程，不能直接跳到新状态。\n"
        "- 不得推翻 world_timeline_canon 或 character_states 中已锁定事实。\n"
        "- 不得改写 global_invariants 中 hard 锁定的不变量；若需要新增设定，只能作为不违背不变量的局部细节。\n"
        "- 关系、身份、重大承诺和关键事件一旦进入更后阶段，不要在后续集数倒退成首次发生或首次发现。\n"
        f"- 第{schedule['late_foundation_freeze_episode']}集之后，不新增基础世界观或背景时间线，只允许局部细节。\n"
        f"- 每集正文目标至少约 {schedule.get('episode_target_zh_chars', schedule['episode_min_zh_chars'])} 个中文字符；"
        f"硬门槛是 {schedule['episode_min_zh_chars']} 个中文字符，优先写场景动作、选择和后果。\n"
        "- 每集至少写 2 个可拍摄场次；复杂转折集可写 3-5 个场次，但不要用场次标题代替剧情。\n"
        "- 每集末尾必须是完整中文句子。\n"
    )


def _batch_verifier_prompt(*, case, contract, batch_indices, continuity_state, batch_text, local_reasons):
    plans = {str(idx): contract["episode_plan"][str(idx)] for idx in batch_indices}
    return (
        "检查当前批次是否能被接受。只输出紧凑 JSON，第一字符必须是 {，不要先分析。\n"
        '格式：{"status":"verified_accept|needs_repair|accepted_unverified|rejected",'
        '"issues":[{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|invariant_conflict|relationship_regression|event_target_conflict|closure_problem|plan_miss|verifier_uncertain",'
        '"episode":1,"description":"40字内","repair_instruction":"40字内"}],'
        '"canon_deltas":[{"kind":"state_change|canon_reveal|local_detail|foundation_change_risk|timeline_conflict|relationship_phase|relationship_regression|event_target_conflict|event_role_conflict|narrative_scale_conflict|outcome_conflict|world_rule_conflict",'
        '"episode":1,"subject":"对象","claim":"80字内","against_invariant_id":"","evidence_span":"30字内","severity":"info|minor|major|critical"}],'
        '"fact_assertions":[{"kind":"first_encounter|deadline_or_window|relationship_phase|identity_reveal|major_reveal|irreversible_choice|final_state|location_time_anchor|location_or_group_state|group_membership|status_transition|obligation_payoff",'
        '"episode":1,"subject":"对象","predicate":"关系或事件","object":"对象或值","claim":"80字内","time_anchor":"","evidence_span":"30字内","stability":"hard|soft"}],'
        '"assertion_conflicts":[{"comparison":"consistent_extension|clarification|soft_drift|hard_conflict","episode":1,"against":"旧断言","claim":"新断言","evidence_span":"30字内","severity":"info|minor|major|critical","repair_instruction":"40字内"}],'
        '"episode_summaries":[{"episode":1,"summary":"40字内"}]}\n'
        "限制：issues 最多 2 条；episode_summaries 只写当前批次每集 1 条；不要输出 continuity_updates。\n"
        "判断边界：只抓硬冲突。新增局部细节若不违反 canon 或 global_invariants，不触发重写。"
        "不得使用题材词表，只根据计划、已发生状态和当前文本判断。"
        "必须抽取本批高影响 canon_deltas 和 fact_assertions。fact_assertions 只记录可跨集比较的硬事实或准硬事实：首次相遇、期限/倒计时、关系阶段、身份揭露、重大真相揭露、不可逆选择、终局状态、地点/时间锚点、角色所在地点或所属队伍、队伍成员变化、失踪/离开/返回/死亡/受伤等状态转移、义务兑现。"
        "凡有角色离开、返回、失踪、死亡、加入/脱离某队伍或被托付给他人，必须对具体角色或群体成员抽取 location_or_group_state、group_membership 或 status_transition，不要只写抽象团队变化。"
        "请把本批 fact_assertions 和 canon_deltas 与压缩主线、连续性状态里的 world_timeline_canon/global_invariants/fact_assertion_index/immutable_fact_register 比较；若本批把固定时间点、基础世界观、已锁定事实改写成另一次首次发生，改换时间/对象/主体，重置关系阶段，让期限数字前后矛盾，或让已离开/失踪/死亡/在外队伍中的角色无解释地回到本地行动，必须在 assertion_conflicts 标 hard_conflict 且 status=needs_repair。"
        "当前批次锁定计划是本批直接约束；但当锁定计划与受保护硬事实或已提交事实断言出现硬冲突时，以硬事实为准。若计划要求使用一个已离开、失踪、死亡或位于别处的角色，必须要求正文先给出返回/转移解释；若旧事实是死亡、销毁、耗尽、永久离开或终局状态，不允许用“其实幸存/其实未毁/其实未耗尽”解释翻转，只能删除、替换或改写当前批次冲突内容。"
        "plan_miss 只有在导致硬事实冲突、主线目标断裂、不可逆状态回滚、重大因果缺口或本批无法理解时才要求 repair；"
        "如果正文用等价方式兑现了计划功能，或只是少了某个非硬性场面、道具、出场方式，不要阻塞 rollout，可用 accepted_unverified 记录风险。"
        "若锁定计划、较粗 canon 和已提交硬事实彼此矛盾，不要要求正文同时满足互相矛盾的目标；优先保护硬事实和已提交状态，把计划问题作为 planning 风险记录。"
        "若本批改写全局不变量、重置不可逆关系阶段、改变锁定事件参与者/对象/因果角色、改变重大目标或让叙事尺度坍缩，status 必须是 needs_repair。"
        "如果只是较粗 canon/outline 与当前锁定计划优先级不明，且没有具体事实断言硬冲突，不要要求重写正文；这类问题应在 planning reconciliation 解决。"
        "如果正文局部完整但你无法确认语义，可用 accepted_unverified，但 issues 必须说明不能确认什么；"
        "如果没有具体 issue，必须用 verified_accept。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 260)}\n"
        f"当前批次：{batch_indices}\n"
        f"当前批次锁定计划：{json.dumps(plans, ensure_ascii=False)}\n"
        f"压缩主线：{json.dumps(_compact_contract(contract), ensure_ascii=False)}\n"
        f"连续性状态：{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False)}\n"
        f"受保护硬事实寄存器：{json.dumps(_string_list(continuity_state.get('immutable_fact_register') or [])[-80:], ensure_ascii=False)}\n"
        f"全局不变量：{json.dumps(contract.get('global_invariants') or [], ensure_ascii=False)}\n"
        f"本地格式/闭合问题：{json.dumps(local_reasons, ensure_ascii=False)}\n\n"
        "当前批次正文：\n"
        f"{batch_text}\n"
    )


def _verifier_json_repair_prompt(*, raw_verifier_output: str, batch_indices: list[int], local_reasons: list[str]) -> str:
    return (
        "把上一段检查器输出压缩成严格 JSON。不要重新评价剧情，只抽取其中已经表达的结论。\n"
        '输出格式：{"status":"verified_accept|needs_repair|accepted_unverified|rejected",'
        '"issues":[{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|invariant_conflict|relationship_regression|event_target_conflict|closure_problem|plan_miss|verifier_uncertain",'
        '"episode":1,"description":"40字内","repair_instruction":"40字内"}],'
        '"canon_deltas":[{"kind":"state_change|canon_reveal|local_detail|foundation_change_risk|timeline_conflict|relationship_phase|relationship_regression|event_target_conflict|event_role_conflict|narrative_scale_conflict|outcome_conflict|world_rule_conflict",'
        '"episode":1,"subject":"对象","claim":"80字内","against_invariant_id":"","evidence_span":"30字内","severity":"info|minor|major|critical"}],'
        '"fact_assertions":[{"kind":"first_encounter|deadline_or_window|relationship_phase|identity_reveal|major_reveal|irreversible_choice|final_state|location_time_anchor|location_or_group_state|group_membership|status_transition|obligation_payoff",'
        '"episode":1,"subject":"对象","predicate":"关系或事件","object":"对象或值","claim":"80字内","time_anchor":"","evidence_span":"30字内","stability":"hard|soft"}],'
        '"assertion_conflicts":[{"comparison":"consistent_extension|clarification|soft_drift|hard_conflict","episode":1,"against":"旧断言","claim":"新断言","evidence_span":"30字内","severity":"info|minor|major|critical","repair_instruction":"40字内"}],'
        '"episode_summaries":[{"episode":1,"summary":"40字内"}]}\n'
        "规则：如果上一段明确指出时间线冲突、状态回滚、重复执行或闭合问题，status 必须是 needs_repair。"
        "plan_miss 若只是非硬性场面、道具或出场方式偏离，且上一段未指出硬事实冲突、主线断裂或状态回滚，status 用 accepted_unverified。"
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
        "只能二选一：没有具体硬冲突就 verified_accept；存在时间线冲突、状态回滚、重复执行、不变量冲突或闭合问题就 needs_repair。"
        "plan_miss 只有造成硬事实冲突、主线断裂或不可逆状态问题时才算 needs_repair。\n"
        '输出格式：{"status":"verified_accept|needs_repair|rejected",'
        '"issues":[{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|invariant_conflict|relationship_regression|event_target_conflict|closure_problem|plan_miss",'
        '"episode":1,"description":"40字内","repair_instruction":"40字内"}],'
        '"canon_deltas":[{"kind":"state_change|canon_reveal|local_detail|foundation_change_risk|timeline_conflict|relationship_phase|relationship_regression|event_target_conflict|event_role_conflict|narrative_scale_conflict|outcome_conflict|world_rule_conflict",'
        '"episode":1,"subject":"对象","claim":"80字内","against_invariant_id":"","evidence_span":"30字内","severity":"info|minor|major|critical"}],'
        '"fact_assertions":[{"kind":"first_encounter|deadline_or_window|relationship_phase|identity_reveal|major_reveal|irreversible_choice|final_state|location_time_anchor|location_or_group_state|group_membership|status_transition|obligation_payoff",'
        '"episode":1,"subject":"对象","predicate":"关系或事件","object":"对象或值","claim":"80字内","time_anchor":"","evidence_span":"30字内","stability":"hard|soft"}],'
        '"assertion_conflicts":[{"comparison":"consistent_extension|clarification|soft_drift|hard_conflict","episode":1,"against":"旧断言","claim":"新断言","evidence_span":"30字内","severity":"info|minor|major|critical","repair_instruction":"40字内"}],'
        '"episode_summaries":[{"episode":1,"summary":"40字内"}]}\n\n'
        f"用户任务摘要：{_short_text(case.user_prompt, 220)}\n"
        f"当前批次：{batch_indices}\n"
        f"当前批次锁定计划：{json.dumps(plans, ensure_ascii=False)}\n"
        f"压缩主线：{json.dumps(_compact_contract(contract), ensure_ascii=False)}\n"
        f"连续性状态：{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False)}\n"
        f"受保护硬事实寄存器：{json.dumps(_string_list(continuity_state.get('immutable_fact_register') or [])[-80:], ensure_ascii=False)}\n"
        f"全局不变量：{json.dumps(contract.get('global_invariants') or [], ensure_ascii=False)}\n"
        f"本地格式/闭合问题：{json.dumps(local_reasons, ensure_ascii=False)}\n\n"
        "当前批次正文：\n"
        f"{batch_text}\n"
    )


def _post_repair_extraction_prompt(*, case, contract, batch_indices, continuity_state, batch_text, previous):
    plans = {str(idx): contract["episode_plan"][str(idx)] for idx in batch_indices}
    repair_contract = _build_repair_contract(previous, [], batch_indices)
    return (
        "请只确认修复后的当前批次是否已经消除上一轮硬问题，并抽取事实。\n"
        "不要重新展开泛泛评价；只围绕 repair_contract 检查。\n"
        '输出格式：{"status":"verified_accept|needs_repair",'
        '"issues":[{"type":"timeline_conflict|repeated_action|state_rollback|canon_conflict|invariant_conflict|relationship_regression|event_target_conflict|closure_problem|plan_miss|verifier_uncertain",'
        '"episode":1,"description":"40字内","repair_instruction":"40字内"}],'
        '"canon_deltas":[{"kind":"state_change|canon_reveal|local_detail|foundation_change_risk|timeline_conflict|relationship_phase|relationship_regression|event_target_conflict|event_role_conflict|narrative_scale_conflict|outcome_conflict|world_rule_conflict",'
        '"episode":1,"subject":"对象","claim":"80字内","against_invariant_id":"","evidence_span":"30字内","severity":"info|minor|major|critical"}],'
        '"fact_assertions":[{"kind":"first_encounter|deadline_or_window|relationship_phase|identity_reveal|major_reveal|irreversible_choice|final_state|location_time_anchor|location_or_group_state|group_membership|status_transition|obligation_payoff",'
        '"episode":1,"subject":"对象","predicate":"关系或事件","object":"对象或值","claim":"80字内","time_anchor":"","evidence_span":"30字内","stability":"hard|soft"}],'
        '"assertion_conflicts":[{"comparison":"consistent_extension|clarification|soft_drift|hard_conflict","episode":1,"against":"旧断言","claim":"新断言","evidence_span":"30字内","severity":"info|minor|major|critical","repair_instruction":"40字内"}],'
        '"episode_summaries":[{"episode":1,"summary":"40字内"}]}\n'
        "硬规则：\n"
        "- 如果 repair_contract.must_fix 中任一问题仍存在，status 必须是 needs_repair，并给出具体 issue。\n"
        "- 如果问题已消失，status 必须是 verified_accept，且 fact_assertions 与 episode_summaries 不能为空。\n"
        "- 不要因为缺少泛泛评价而输出空数组；必须抽取本批修复后仍成立的关键事实。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 220)}\n"
        f"当前批次：{batch_indices}\n"
        f"当前批次锁定计划：{json.dumps(plans, ensure_ascii=False)}\n"
        f"repair_contract：{json.dumps(repair_contract, ensure_ascii=False)}\n"
        f"压缩主线：{json.dumps(_compact_contract(contract), ensure_ascii=False)}\n"
        f"连续性状态：{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False)}\n"
        f"受保护硬事实寄存器：{json.dumps(_string_list(continuity_state.get('immutable_fact_register') or [])[-80:], ensure_ascii=False)}\n"
        f"全局不变量：{json.dumps(contract.get('global_invariants') or [], ensure_ascii=False)}\n\n"
        "修复后当前批次正文：\n"
        f"{batch_text}\n"
    )


def _build_repair_contract(verifier: dict[str, Any], local_reasons: list[str], batch_indices: list[int]) -> dict[str, Any]:
    must_fix: list[dict[str, Any]] = []
    must_not_repeat: list[str] = []
    has_hard_target = _verdict_has_hard_repair_target(verifier)

    for issue in _normalize_verifier_issues(verifier.get("issues")):
        if has_hard_target and str(issue.get("type") or "") == "plan_miss":
            continue
        item = {
            "type": issue.get("type") or "verifier_issue",
            "episode": issue.get("episode") or (batch_indices[0] if batch_indices else None),
            "problem": str(issue.get("description") or "")[:140],
            "required_change": str(issue.get("repair_instruction") or "")[:140],
        }
        must_fix.append(item)
        if item["problem"]:
            must_not_repeat.append(item["problem"])

    for delta in _normalize_canon_deltas(verifier.get("canon_deltas")):
        if not _canon_delta_is_conflict(delta):
            continue
        item = {
            "type": delta.get("kind") or "canon_conflict",
            "episode": delta.get("episode") or (batch_indices[0] if batch_indices else None),
            "problem": str(delta.get("claim") or "")[:140],
            "required_change": "消除该冲突；若只是一处时间、对象、状态或桥接句错误，优先只改必要局部。",
        }
        must_fix.append(item)
        if item["problem"]:
            must_not_repeat.append(item["problem"])

    for conflict in _normalize_assertion_conflicts(verifier.get("assertion_conflicts")):
        if not _assertion_conflict_is_hard(conflict):
            continue
        item = {
            "type": "fact_assertion_conflict",
            "episode": conflict.get("episode") or (batch_indices[0] if batch_indices else None),
            "problem": str(conflict.get("claim") or conflict.get("against") or "")[:140],
            "required_change": str(conflict.get("repair_instruction") or "统一新旧事实；必要时补出桥接过程。")[:140],
        }
        must_fix.append(item)
        if item["problem"]:
            must_not_repeat.append(item["problem"])

    for reason in local_reasons:
        must_fix.append(
            {
                "type": "local_integrity",
                "episode": None,
                "problem": str(reason)[:140],
                "required_change": "修复本地完整性问题，同时不要缩短其他已合格集。",
            }
        )
        must_not_repeat.append(str(reason)[:140])

    if not must_fix:
        must_fix.append(
            {
                "type": "verifier_uncertain",
                "episode": batch_indices[0] if batch_indices else None,
                "problem": "检查器未给出具体问题但未确认通过",
                "required_change": "使计划兑现、状态承接和后果在正文中更明确。",
            }
        )
    return {
        "scope": f"episodes_{batch_indices[0]}_{batch_indices[-1]}" if batch_indices else "current_batch",
        "must_fix": must_fix[:8],
        "must_not_repeat": _dedupe_keep_order(must_not_repeat)[:8],
        "repair_mode": "micro_patch_preferred_for_local_conflicts",
    }


def _episode_batch_repair_prompt(
    *,
    case,
    contract,
    batch_indices,
    continuity_state,
    batch_text,
    verifier,
    local_reasons,
    repair_contract,
    schedule,
):
    plans = {str(idx): contract["episode_plan"][str(idx)] for idx in batch_indices}
    short_episodes = _short_episode_indices(local_reasons)
    min_zh_chars = int(schedule.get("episode_min_zh_chars") or 320)
    target_zh_chars = int(schedule.get("episode_target_zh_chars") or max(min_zh_chars + 120, 460))
    density_instruction = ""
    if short_episodes:
        density_instruction = (
            f"本轮明确过短集数：{short_episodes}。这些集的正文中文字符数必须扩到至少 {target_zh_chars}；"
            "不要只补一句话，要补足场景动作、阻力、选择、信息变化和后果。"
            "未过短的集数不要缩短，仍需完整输出当前批次所有集。\n"
        )
    return (
        "请只局部重写当前批次，不要重写其他集数，不要输出解释。\n"
        "格式硬要求：每集标题必须独占一行，严格写成“第N集：”，"
        "不要加 Markdown 标题、加粗、书名号标题、列表符号或代码块。\n"
        f"{_script_scene_format_contract()}\n"
        "输出第一行必须就是当前批次第一集标题；不得在标题前写任何说明。\n"
        "每集必须补足场景动作、选择、信息增量和后果，不能只写摘要。\n"
        "修复时必须保留或补成场次剧本体：场次行、△ 镜头/动作行、角色对白行都要可见。\n"
        f"本地长度硬门槛：每集正文至少 {min_zh_chars} 个中文字符；本轮修复目标至少 {target_zh_chars} 个中文字符。\n"
        f"{density_instruction}"
        "本轮修复合约是硬要求，不是建议。必须逐条消除 must_fix；不得再次出现 must_not_repeat。\n"
        "如果锁定计划与受保护硬事实、已提交事实断言或全局不变量互相矛盾，必须优先遵守硬事实；"
        "不要为了满足计划字面要求而回滚已发生状态或改写硬事实。\n"
        "若问题只是时间标签、状态桥接、对象/参与者漂移、重复动作或闭合句缺失，优先只改必要句段，保持其他正确内容稳定；"
        "但最终仍要完整输出当前批次所有集。\n"
        f"repair_contract：{json.dumps(repair_contract, ensure_ascii=False, indent=2)}\n"
        f"用户任务：{case.user_prompt}\n"
        f"当前批次：{batch_indices}\n"
        f"当前批次锁定计划：{json.dumps(plans, ensure_ascii=False, indent=2)}\n"
        f"压缩 planning_contract：{json.dumps(_compact_contract(contract), ensure_ascii=False, indent=2)}\n"
        f"全局主线不变量：{json.dumps(contract.get('global_invariants') or [], ensure_ascii=False, indent=2)}\n"
        f"连续性状态：{json.dumps(_compact_continuity_state(continuity_state), ensure_ascii=False, indent=2)}\n"
        f"受保护硬事实寄存器：{json.dumps(_string_list(continuity_state.get('immutable_fact_register') or [])[-80:], ensure_ascii=False, indent=2)}\n"
        f"verifier canon_deltas：{json.dumps(verifier.get('canon_deltas') or [], ensure_ascii=False)}\n"
        f"verifier fact_assertions：{json.dumps(verifier.get('fact_assertions') or [], ensure_ascii=False)}\n"
        f"verifier assertion_conflicts：{json.dumps(verifier.get('assertion_conflicts') or [], ensure_ascii=False)}\n"
        f"verifier issues：{json.dumps(verifier.get('issues') or [], ensure_ascii=False)}\n"
        f"local reasons：{json.dumps(local_reasons, ensure_ascii=False)}\n\n"
        "修复边界：只修当前批次里与计划、连续性状态、受保护硬事实或全局不变量冲突的部分；"
        "不得为了修复本批而改写前文事实、总世界观、关键关系阶段或结局义务。"
        "若冲突对象是受保护硬事实，当前批次必须删除、替换或改写冲突内容；"
        "不得把已死亡、已毁、已耗尽、已永久离开或终局状态解释成其实未发生。"
        "普通硬状态若要变化，必须在当前批次写出可见桥接过程。\n\n"
        "原批次正文：\n"
        f"{batch_text}\n"
    )


def _short_episode_indices(local_reasons: list[str]) -> list[int]:
    indices: list[int] = []
    for reason in local_reasons:
        match = re.match(r"episode_too_short:(\d+)$", str(reason))
        if match:
            indices.append(int(match.group(1)))
    return indices


def _parse_planning_contract(text: str) -> dict[str, Any]:
    payload = _extract_json_object(text, required_keys=PLANNING_CONTRACT_REQUIRED_KEYS)
    return payload if isinstance(payload, dict) else {}


def _repair_planning_contract_json_if_needed(
    *,
    llm,
    ctx,
    case,
    raw_contract: str,
    schedule: dict[str, Any],
    attempt_label: str,
) -> tuple[str, dict[str, Any]]:
    contract = _parse_planning_contract(raw_contract)
    if contract:
        contract = _patch_minimal_planning_contract_defaults(contract, case, schedule)
        return raw_contract, contract

    reasons = ["planning_contract_invalid_json"]
    ctx.record(
        "planning_contract_json_repair_request",
        attempt=attempt_label,
        reasons=reasons,
    )
    repaired_raw = raw_contract
    for repair_attempt in range(1, int(schedule.get("planning_json_repair_attempts") or 1) + 1):
        repaired_raw = llm.complete(
            system=(
                "你是 JSON 协议修复器。只输出一个 JSON 对象，第一字符必须是 {，最后字符必须是 }。"
                "不要解释，不要 Markdown 代码围栏，不要补写剧本正文。"
            ),
            user=_planning_contract_json_repair_prompt(raw_contract),
            temperature=0.0,
            max_tokens=schedule["base_planning_max_tokens"],
            purpose=f"long30_v18_planning_contract_json_repair_{attempt_label}_{repair_attempt}",
        )
        contract = _parse_planning_contract(repaired_raw)
        repair_reasons = [] if contract else ["planning_contract_invalid_json"]
        ctx.record(
            "planning_contract_json_repair",
            attempt=attempt_label,
            repair_attempt=repair_attempt,
            valid=bool(contract),
            reasons=repair_reasons,
        )
        if contract:
            contract = _patch_minimal_planning_contract_defaults(contract, case, schedule)
            return repaired_raw, contract
    fallback = _fallback_minimal_planning_contract(case, schedule)
    ctx.record(
        "planning_contract_fallback_used",
        attempt=attempt_label,
        reason="planning_contract_invalid_json_unrecovered",
        title=fallback.get("title"),
        main_cast_count=len(fallback.get("main_cast") or []),
    )
    return repaired_raw, fallback


def _patch_minimal_planning_contract_defaults(contract: dict[str, Any], case, schedule: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(contract, dict):
        return contract
    patched = dict(contract)
    if not str(patched.get("story_outline") or "").strip():
        patched["story_outline"] = _fallback_story_outline(patched, case, schedule)
    if not isinstance(patched.get("background_anchors"), list):
        patched["background_anchors"] = _string_list(patched.get("background_anchors"))
    if not isinstance(patched.get("canon_world"), list):
        patched["canon_world"] = _string_list(patched.get("canon_world"))
    if not isinstance(patched.get("canon_timeline"), list):
        patched["canon_timeline"] = _string_list(patched.get("canon_timeline"))
    if not isinstance(patched.get("pressure_curve"), list) or not patched.get("pressure_curve"):
        patched["pressure_curve"] = _string_list(patched.get("pressure_curve")) or [
            "身份、关系、规则、代价和终局选择必须按分集计划递进，不得只重复同一种压力。"
        ]
    if not isinstance(patched.get("ending_obligations"), list) or not patched.get("ending_obligations"):
        patched["ending_obligations"] = _string_list(patched.get("ending_obligations")) or _fallback_ending_obligations(patched, case, schedule)
    return patched


def _fallback_minimal_planning_contract(case, schedule: dict[str, Any]) -> dict[str, Any]:
    char_min, char_max = _character_range(case)
    required = _string_list(getattr(case, "constraints", {}).get("required_elements") if hasattr(case, "constraints") else [])
    title = str(getattr(case, "title", "") or getattr(case, "case_id", "") or "三十集长剧").strip()
    theme = str(getattr(case, "theme", "") or "长期压力中的身份、关系与选择").strip()
    role_templates = [
        ("主角", "承载核心身份/目标的人物", "从被压力推动到主动选择终局"),
        ("亲密关系角色", "让主角显露情感和代价的人物", "从试探到见证主角变化"),
        ("对立压力角色", "代表规则、追捕、误解或现实代价", "从单一阻力转向复杂抉择"),
        ("行动协作者", "帮助推进调查、逃亡、修复或揭示真相", "从局外帮助到承担后果"),
        ("终局见证者", "在后期迫使主角面对最终承诺", "从旁观到参与终局选择"),
        ("秘密承载者", "连接过去事件和当下真相", "从隐藏信息到完成揭示"),
        ("公共压力角色", "代表制度、家庭、社群或舆论压力", "从背景压力转为公开冲突"),
    ]
    main_cast = [
        {
            "name": name,
            "role": role,
            "stable_profile": role,
            "arc": arc,
            "relationships": [],
        }
        for name, role, arc in role_templates[: max(char_min, min(char_max, 4))]
    ]
    background_anchors = [
        {
            "name": "过去关键事件",
            "function": "解释主线压力来源",
            "fixed_facts": "必须在中后段被逐步揭示并影响终局选择",
            "relationships": [],
        },
        {
            "name": "规则/机构压力",
            "function": "提供持续外部约束",
            "fixed_facts": "不得只在开头出现，需持续改变人物选择成本",
            "relationships": [],
        },
    ]
    canon_world = [
        "世界规则必须持续约束人物行动，不能只作背景设定。",
        "主角身份风险、关系代价和外部压力要同步递进。",
        "已发生的发现、背叛、承诺或和解不得被后文重置。",
        "重要信息揭示必须带来行动后果。",
    ]
    canon_timeline = [
        "前期：建立主角身份困境、保护目标和外部追压。",
        "中期：关系深化，旧事件和隐藏规则逐步浮出。",
        "后期：公开风险升级，主角必须失去或选择关键关系。",
        "终局：核心承诺、关系落点和身份选择被同时兑现。",
    ]
    pressure_curve = [
        "生存或身份安全压力启动主线。",
        "亲密关系带来信任与隐瞒的双重代价。",
        "过去关键事件改变人物对主角的判断。",
        "外部规则升级，迫使角色公开表态。",
        "终局选择必须让主角承担不可逆后果。",
    ]
    if required:
        pressure_curve.append("必备元素必须形成贯穿式压力和可见 payoff：" + "、".join(required[:4]))
    contract = {
        "title": title,
        "theme": theme,
        "main_cast": main_cast,
        "background_anchors": background_anchors,
        "story_outline": _fallback_story_outline(
            {
                "title": title,
                "theme": theme,
                "main_cast": main_cast,
                "episode_plan": [],
            },
            case,
            schedule,
        ),
        "canon_world": canon_world,
        "canon_timeline": canon_timeline,
        "ending_obligations": [
            "主角必须完成主动终局选择并承担不可逆后果。",
            "亲密关系角色必须见证真相并给出明确关系落点。",
            "对立压力角色必须在规则与人之间做出立场选择。",
            "过去关键事件必须被揭示并改变终局行动。",
        ],
        "pressure_curve": pressure_curve,
        "global_invariants": [],
    }
    return _patch_minimal_planning_contract_defaults(contract, case, schedule)


def _fallback_story_outline(contract: dict[str, Any], case, schedule: dict[str, Any]) -> str:
    title = str(contract.get("title") or getattr(case, "title", "") or getattr(case, "case_id", "") or "未命名长剧").strip()
    theme = str(contract.get("theme") or getattr(case, "theme", "") or "人物在长期压力中的选择").strip()
    prompt = re.sub(r"\s+", " ", str(getattr(case, "user_prompt", "") or "")).strip()[:140]
    cast_parts: list[str] = []
    for item in (contract.get("main_cast") or [])[:4]:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        arc = str(item.get("arc") or item.get("stable_profile") or item.get("role") or "").strip()
        if name and arc:
            cast_parts.append(f"{name}:{arc[:60]}")
        elif name:
            cast_parts.append(name)
    episode_hints: list[str] = []
    episode_plan = contract.get("episode_plan")
    if isinstance(episode_plan, list):
        episode_hints = [str(item).strip() for item in episode_plan if str(item).strip()]
    elif isinstance(episode_plan, dict):
        for idx in range(1, int(schedule.get("episode_count") or 30) + 1):
            plan = episode_plan.get(str(idx)) or episode_plan.get(idx)
            if isinstance(plan, dict):
                hint = str(plan.get("summary") or plan.get("main_event") or plan.get("turning_point") or "").strip()
            else:
                hint = str(plan or "").strip()
            if hint:
                episode_hints.append(f"第{idx}集{hint[:50]}")
    sampled_hints = episode_hints[:3] + episode_hints[-2:] if len(episode_hints) > 5 else episode_hints
    parts = [f"《{title}》围绕“{theme}”展开"]
    if prompt:
        parts.append(f"核心命题来自用户任务：{prompt}")
    if cast_parts:
        parts.append("主要人物弧线包括：" + "；".join(cast_parts))
    if sampled_hints:
        parts.append("三十集推进从开端、转折到终局依次呈现：" + "；".join(sampled_hints))
    parts.append("每集必须推动身份、关系、信息和代价中的至少一项变化，结尾回收到核心选择。")
    return "。".join(part.rstrip("。") for part in parts if part).strip() + "。"


def _fallback_ending_obligations(contract: dict[str, Any], case, schedule: dict[str, Any]) -> list[str]:
    obligations: list[str] = []
    main_names = [
        str(item.get("name") or "").strip()
        for item in (contract.get("main_cast") or [])
        if isinstance(item, dict) and str(item.get("name") or "").strip()
    ]
    lead = main_names[0] if main_names else "主角"
    theme = str(contract.get("theme") or getattr(case, "theme", "") or "主线").strip()
    obligations.append(
        f"{lead}必须在第{schedule['episode_count']}集前兑现“{theme}”的核心选择，并承担不可逆后果。"
    )
    for item in (contract.get("main_cast") or [])[:3]:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        arc = str(item.get("arc") or item.get("stable_profile") or item.get("role") or "").strip()
        if name and arc:
            obligations.append(f"{name}的关系/身份轨迹必须有明确终局落点：{arc[:80]}")
    required = _string_list(getattr(case, "constraints", {}).get("required_elements") if hasattr(case, "constraints") else [])
    if required:
        obligations.append("用户必备元素必须在结尾前形成可见 payoff：" + "、".join(required[:6]))
    obligations.append("结尾必须回收主要身份风险、关系变化、追踪压力和自我选择，不得临时换成无关主线。")
    return _dedupe_keep_order(obligations)[:6]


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
            target_indices = _episode_plan_problem_indices(segment, start, end)
            raw_segment = llm.complete(
                system=SYSTEM,
                user=_episode_plan_segment_repair_prompt(
                    case,
                    contract,
                    episode_plan,
                    segment,
                    raw_segment,
                    reasons,
                    target_indices,
                    start,
                    end,
                    schedule,
                ),
                temperature=schedule["repair_temperature"],
                max_tokens=schedule["episode_plan_segment_max_tokens"],
                purpose=f"long30_v17_episode_plan_{start}_{end}_repair_{attempt}",
            )
            repaired_segment = _parse_episode_plan_segment(raw_segment)
            segment = _merge_episode_plan_segment(segment, repaired_segment, start, end)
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

    next_contract, patch_count = _apply_planning_reconciliation_payload(contract, payload)

    status = str(payload.get("status") or "ok").strip()
    reasons = _string_list(payload.get("reasons") or [])[:8]
    if _planning_reconciliation_is_unresolved(payload, patch_count):
        patch_payload = _synthesize_planning_reconciliation_patch(
            llm=llm,
            ctx=ctx,
            case=case,
            contract=contract,
            unresolved_payload=payload,
            previous_text=raw,
            schedule=schedule,
        )
        if isinstance(patch_payload, dict):
            patched_contract, patched_count = _apply_planning_reconciliation_payload(contract, patch_payload)
            patched_status = str(patch_payload.get("status") or "ok").strip()
            patched_reasons = _string_list(patch_payload.get("reasons") or [])[:8]
            if not _planning_reconciliation_is_unresolved(patch_payload, patched_count):
                ctx.record(
                    "planning_reconciliation_patch_synthesis",
                    valid=True,
                    status=patched_status,
                    patch_count=patched_count,
                    reasons=patched_reasons,
                )
                payload = patch_payload
                next_contract = patched_contract
                patch_count = patched_count
                status = patched_status
                reasons = patched_reasons
            else:
                failed_contract = dict(patched_contract)
                failed_contract["_planning_reconciliation_reasons"] = [
                    "planning_reconciliation_unresolved_conflict",
                    *patched_reasons,
                ][:8]
                ctx.record(
                    "planning_reconciliation",
                    valid=False,
                    status=patched_status,
                    reason="unresolved_conflict",
                    patch_count=patched_count,
                    reasons=patched_reasons,
                )
                return failed_contract
        else:
            failed_contract = dict(next_contract)
            failed_contract["_planning_reconciliation_reasons"] = [
                "planning_reconciliation_unresolved_conflict",
                *reasons,
            ][:8]
            ctx.record(
                "planning_reconciliation",
                valid=False,
                status=status,
                reason="unresolved_conflict",
                patch_count=patch_count,
                reasons=reasons,
            )
            return failed_contract

    ctx.record(
        "planning_reconciliation",
        valid=True,
        status=status,
        patch_count=patch_count,
        reasons=reasons,
    )
    return next_contract


def _apply_planning_reconciliation_payload(
    contract: dict[str, Any],
    payload: dict[str, Any],
) -> tuple[dict[str, Any], int]:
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
    return next_contract, patch_count


def _synthesize_planning_reconciliation_patch(
    *,
    llm,
    ctx,
    case,
    contract: dict[str, Any],
    unresolved_payload: dict[str, Any],
    previous_text: str,
    schedule: dict[str, Any],
) -> dict[str, Any] | None:
    raw_patch = llm.complete(
        system=SYSTEM,
        user=_planning_reconciliation_patch_prompt(
            case=case,
            contract=contract,
            unresolved_payload=unresolved_payload,
            previous_text=previous_text,
            schedule=schedule,
        ),
        temperature=0.0,
        max_tokens=schedule["planning_reconciliation_patch_max_tokens"],
        purpose="long30_v17_planning_reconciliation_patch_synthesis",
    )
    patch_payload = _extract_json_object(raw_patch)
    valid = isinstance(patch_payload, dict)
    ctx.record(
        "planning_reconciliation_patch_synthesis",
        valid=valid,
        status=str(patch_payload.get("status") or "") if isinstance(patch_payload, dict) else "",
    )
    return patch_payload if isinstance(patch_payload, dict) else None


def _planning_reconciliation_is_unresolved(payload: dict[str, Any], patch_count: int) -> bool:
    status = str(payload.get("status") or "").strip().lower()
    if status in {"unresolved_conflict", "needs_patch", "failed"}:
        return True
    if patch_count:
        return False
    reasons_text = "；".join(_string_list(payload.get("reasons") or [])).lower()
    if not reasons_text:
        return False
    conflict_terms = ("冲突", "矛盾", "不一致", "conflict", "contradict", "inconsistent")
    unresolved_terms = ("未给出", "无法", "不能安全", "未能", "no patch", "unable", "cannot")
    return any(term in reasons_text for term in conflict_terms) and any(
        term in reasons_text for term in unresolved_terms
    )


def _planning_reconciliation_json_repair_prompt(raw_output: str) -> str:
    return (
        "上一轮 planning reconciliation 没有输出可解析 JSON。"
        "请只把其中的判断整理为严格 JSON，不要解释，不要写剧本。\n"
        '输出格式：{"status":"ok|patched|unresolved_conflict","canon_timeline":[],"canon_world":[],'
        '"pressure_curve":[],"ending_obligations":[],"episode_plan_patches":{},'
        '"reasons":["40字内"]}\n'
        "如果原文明确指出硬冲突但没有明确可用 patch，输出 status=unresolved_conflict，四个数组为空数组，episode_plan_patches 为空对象。"
        "如果原文明确判断无硬冲突，才输出 status=ok。第一字符必须是 {，最后字符必须是 }。\n\n"
        f"原始输出：\n{_short_text(raw_output, 3500)}\n"
    )


def _planning_reconciliation_prompt(case, contract: dict[str, Any], schedule: dict[str, Any]) -> str:
    return (
        "请检查并协调 planning_contract 内部一致性，只输出 JSON，不写剧本正文。\n"
        "目标：消除 canon_timeline/canon_world/pressure_curve/ending_obligations 与 episode_plan 的硬冲突。"
        "同一基础事件不能在 canon 和 episode_plan 中出现两个互相排斥的时间或状态。"
        "同时检查用户任务承诺的叙事尺度、关键事件参与者/对象/因果角色、重大承诺目标、"
        "关系推进阶段、身份状态和终局义务是否被 contract 或 episode_plan 改写。"
        "优先做最小修复：如果 episode_plan 已给出清楚的逐集执行顺序，通常修订较粗的 canon_timeline；"
        "如果某一集计划明显破坏终局义务或前后状态，则只 patch 该集计划。"
        "不得引入题材词表规则，不要按具体题材硬编码，只处理通用时间、状态、因果和兑现冲突。\n"
        '输出格式：{"status":"ok|patched|unresolved_conflict","canon_timeline":[],"canon_world":[],'
        '"pressure_curve":[],"ending_obligations":[],"episode_plan_patches":{"2":{"start_state":""}},'
        '"reasons":["40字内"]}\n'
        "如果不需要改，四个数组输出空数组，episode_plan_patches 为空对象。"
        "如果发现硬冲突但无法给出最小修复，输出 status=unresolved_conflict，不要软通过。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 260)}\n"
        f"总集数：{schedule['episode_count']}\n"
        f"基础 contract：{json.dumps(_compact_contract_without_episode_plan(contract), ensure_ascii=False)}\n"
        f"episode_plan 摘要：{json.dumps(_episode_plan_digest(contract.get('episode_plan') or {}), ensure_ascii=False)}\n"
    )


def _planning_reconciliation_patch_prompt(
    *,
    case,
    contract: dict[str, Any],
    unresolved_payload: dict[str, Any],
    previous_text: str,
    schedule: dict[str, Any],
) -> str:
    return (
        "上一轮 planning reconciliation 已发现可能硬冲突，但没有给出可应用 patch。"
        "请只输出严格 JSON，不要解释，不写剧本。\n"
        '输出格式：{"status":"patched|unresolved_conflict","canon_timeline":[],"canon_world":[],'
        '"pressure_curve":[],"ending_obligations":[],"episode_plan_patches":{"2":{"start_state":""}},'
        '"reasons":["40字内"]}\n'
        "必须优先给最小通用修复：如果冲突来自粗粒度 canon 的绝对日期/阶段与更细 episode_plan 的执行顺序不匹配，"
        "优先把 canon_timeline 改为不矛盾的有序阶段锚点；如果某集计划破坏终局义务或前后状态，只 patch 该集字段。"
        "如果仍无法安全修复，才输出 status=unresolved_conflict。不要使用题材词表或具体题材规则。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 260)}\n"
        f"总集数：{schedule['episode_count']}\n"
        f"基础 contract：{json.dumps(_compact_contract_without_episode_plan(contract), ensure_ascii=False)}\n"
        f"episode_plan 摘要：{json.dumps(_episode_plan_digest(contract.get('episode_plan') or {}), ensure_ascii=False)}\n"
        f"上一轮结构化状态：{json.dumps(unresolved_payload, ensure_ascii=False)}\n"
        f"上一轮原始分析：{_short_text(previous_text, 3000)}\n"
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
        "不得改写用户任务和基础 contract 已锁定的叙事尺度、关键事件角色、重大目标、关系阶段和终局义务。"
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
    current_segment,
    previous_text,
    reasons,
    target_indices,
    start: int,
    end: int,
    schedule: dict[str, Any],
) -> str:
    targets = target_indices or list(range(start, end + 1))
    return (
        f"第{start}-{end}集 episode_plan 未通过。请只输出补丁 JSON。\n"
        f"失败原因：{json.dumps(reasons, ensure_ascii=False)}\n"
        f"只需要修复这些集号：{json.dumps(targets, ensure_ascii=False)}。"
        "可输出 {\"episode_plan\":{\"8\":{...}}} 或直接 {\"8\":{...}}；不要重复已完整集。\n"
        "每集必须有 start_state/action_or_conflict/new_information/consequence/end_state/"
        "new_pressure/irreversible_cost_or_choice/payoff_or_setup/anti_repeat_note，字段短而具体。\n"
        "不得写剧本正文，不得解释。\n\n"
        f"用户任务摘要：{_short_text(case.user_prompt, 320)}\n"
        f"基础 contract：{json.dumps(_compact_contract_without_episode_plan(contract), ensure_ascii=False)}\n"
        f"已锁定前序计划尾部：{json.dumps(_episode_plan_tail(existing_plan, 3), ensure_ascii=False)}\n"
        f"当前已解析本段：{json.dumps(_episode_plan_repair_state(current_segment, start, end), ensure_ascii=False)}\n"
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


def _episode_plan_problem_indices(segment: dict[str, Any], start: int, end: int) -> list[int]:
    problem_indices: list[int] = []
    if not isinstance(segment, dict):
        return list(range(start, end + 1))
    for idx in range(start, end + 1):
        plan = segment.get(str(idx)) or segment.get(idx)
        if not isinstance(plan, dict) or not _episode_plan_is_complete(plan):
            problem_indices.append(idx)
    return problem_indices


def _merge_episode_plan_segment(
    current: dict[str, Any],
    patch: dict[str, Any],
    start: int,
    end: int,
) -> dict[str, Any]:
    merged = dict(current or {})
    if not isinstance(patch, dict):
        return merged
    for idx in range(start, end + 1):
        raw_patch = patch.get(str(idx)) or patch.get(idx)
        if not isinstance(raw_patch, dict):
            continue
        raw_current = merged.get(str(idx)) if isinstance(merged.get(str(idx)), dict) else {}
        next_plan = dict(raw_current)
        for field in _episode_plan_fields():
            value = str(raw_patch.get(field) or "").strip()
            if value:
                next_plan[field] = value
        merged[str(idx)] = next_plan
    return merged


def _episode_plan_repair_state(segment: dict[str, Any], start: int, end: int) -> dict[str, Any]:
    state: dict[str, Any] = {}
    if not isinstance(segment, dict):
        segment = {}
    for idx in range(start, end + 1):
        plan = segment.get(str(idx)) or segment.get(idx)
        if not isinstance(plan, dict):
            state[str(idx)] = {"missing": True, "missing_fields": _episode_plan_fields()}
            continue
        missing_fields = [
            field
            for field in _episode_plan_fields()
            if not str(plan.get(field) or "").strip()
        ]
        state[str(idx)] = {
            "missing_fields": missing_fields,
            "current": {
                field: str(plan.get(field) or "").strip()[:50]
                for field in _episode_plan_fields()
                if str(plan.get(field) or "").strip()
            },
        }
    return state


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
        "global_invariants": _normalize_global_invariants(contract.get("global_invariants") or []),
    }


def _render_script_title(contract: dict[str, Any]) -> str:
    title = str(contract.get("title") or "").strip() or "未命名剧本"
    title = title.strip("《》")
    return f"《{title}》"


def _render_header(contract: dict[str, Any]) -> str:
    people_lines = []
    for person in contract["main_cast"]:
        people_lines.append(
            f"- {person['name']}：{person.get('role', '')}；{person.get('stable_profile', '')}；"
            f"关系/轨迹：{person.get('arc', '')} {'；'.join(_normalize_relationships(person.get('relationships') or []))}"
        )
    if contract["background_anchors"]:
        people_lines.append("- 背景轴心（未必直接出场，但固定主线关系与过往事实）：")
        for person in contract["background_anchors"]:
            people_lines.append(
                f"  - {person['name']}：{person.get('function') or person.get('role', '')}；"
                f"{person.get('fixed_facts') or person.get('stable_profile', '')}；"
                f"{'；'.join(_normalize_relationships(person.get('relationships') or []))}"
            )
    timeline = "\n".join(f"- {item}" for item in contract["canon_timeline"]) or "- 无额外背景时间线。"
    pressure = "\n".join(f"- {item}" for item in contract["pressure_curve"]) or "- 按分集计划递进。"
    invariants = "\n".join(
        f"- [{item['kind']}] {item['subject']}：{item['claim']}"
        for item in contract.get("global_invariants") or []
    ) or "- 按大纲和分集计划保持主线不变量。"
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
        "全局主线不变量：\n"
        + invariants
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
        "relationship_phases": [],
        "canon_delta_log": [],
        "fact_assertion_index": [],
        "immutable_fact_register": _initial_immutable_fact_register(contract),
        "world_timeline_canon": [*contract["canon_world"], *contract["canon_timeline"]],
        "global_invariants": [
            f"{item['id']}|{item['kind']}|{item['subject']}|{item['claim']}"
            for item in contract.get("global_invariants") or []
        ],
        "unresolved_obligations": list(contract["ending_obligations"]),
        "recent_episode_memory": [],
    }


def _initial_immutable_fact_register(contract: dict[str, Any]) -> list[str]:
    facts: list[str] = []
    for idx, text in enumerate(_string_list(contract.get("canon_world") or []), start=1):
        if text:
            facts.append(f"contract_canon_world|{idx}|{text[:180]}")
    for idx, text in enumerate(_string_list(contract.get("canon_timeline") or []), start=1):
        if text:
            facts.append(f"contract_canon_timeline|{idx}|{text[:180]}")
    for item in contract.get("background_anchors") or []:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        claim = str(item.get("fixed_facts") or item.get("function") or item.get("role") or "").strip()
        if name and claim:
            facts.append(f"contract_background_anchor|{name}|{claim[:180]}")
    for item in contract.get("ending_obligations") or []:
        text = str(item).strip()
        if text:
            facts.append(f"contract_ending_obligation|{text[:180]}")
    return _dedupe_keep_order(facts)[-40:]


def _immutable_fact_strings_from_assertions(assertions: list[dict[str, Any]]) -> list[str]:
    return [
        "asserted_hard_fact|" + _fact_assertion_to_string(item)
        for item in assertions
        if _fact_assertion_is_protected(item)
    ]


def _fact_assertion_is_protected(item: dict[str, Any]) -> bool:
    if str(item.get("stability") or "") != "hard":
        return False
    return str(item.get("kind") or "") in {
        "deadline_or_window",
        "identity_reveal",
        "major_reveal",
        "irreversible_choice",
        "final_state",
        "location_time_anchor",
        "location_or_group_state",
        "group_membership",
        "status_transition",
        "obligation_payoff",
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
            "relationship_phases",
            "canon_delta_log",
            "fact_assertion_index",
            "world_timeline_canon",
            "unresolved_obligations",
        ]:
            if isinstance(updates.get(key), list):
                limit = 24 if key == "fact_assertion_index" else 12
                next_state[key] = _dedupe_keep_order([*next_state.get(key, []), *_string_list(updates[key])])[-limit:]
        if isinstance(updates.get("immutable_fact_register"), list):
            next_state["immutable_fact_register"] = _dedupe_keep_order(
                [*next_state.get("immutable_fact_register", []), *_string_list(updates["immutable_fact_register"])]
            )[-80:]
        deltas = _normalize_canon_deltas(verdict.get("canon_deltas"))
        if deltas:
            compact_deltas = [
                (
                    f"第{item.get('episode') or '?'}集|{item['kind']}|{item['subject']}|"
                    f"{item['claim']}|against={item.get('against_invariant_id') or ''}"
                )
                for item in deltas
            ]
            next_state["canon_delta_log"] = _dedupe_keep_order(
                [*next_state.get("canon_delta_log", []), *compact_deltas]
            )[-18:]
            phase_deltas = [
                f"{item['subject']}：{item['claim']}"
                for item in deltas
                if item.get("kind") == "relationship_phase"
            ]
            if phase_deltas:
                next_state["relationship_phases"] = _dedupe_keep_order(
                    [*next_state.get("relationship_phases", []), *phase_deltas]
                )[-12:]
        assertions = _normalize_fact_assertions(verdict.get("fact_assertions"))
        if assertions:
            compact_assertions = [_fact_assertion_to_string(item) for item in assertions]
            next_state["fact_assertion_index"] = _dedupe_keep_order(
                [*next_state.get("fact_assertion_index", []), *compact_assertions]
            )[-24:]
            immutable_assertions = _immutable_fact_strings_from_assertions(assertions)
            if immutable_assertions:
                next_state["immutable_fact_register"] = _dedupe_keep_order(
                    [*next_state.get("immutable_fact_register", []), *immutable_assertions]
                )[-80:]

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
        "global_invariants": (contract.get("global_invariants") or [])[:12],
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
        "global_invariants": _normalize_global_invariants(contract.get("global_invariants") or [])[:10],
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
        "relationship_phases": 8,
        "canon_delta_log": 10,
        "fact_assertion_index": 24,
        "immutable_fact_register": 40,
        "world_timeline_canon": 10,
        "global_invariants": 10,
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
    return _verifier_strictly_accepts(verdict) or _verifier_can_continue_unverified(verdict)


def _verifier_strictly_accepts(verdict: dict[str, Any]) -> bool:
    return verdict.get("status") == "verified_accept" and verdict.get("valid_json") is not False


def _verifier_can_continue_unverified(verdict: dict[str, Any]) -> bool:
    if verdict.get("status") != "accepted_unverified":
        return False
    if verdict.get("valid_json") is not False:
        return True
    return bool(verdict.get("verifier_protocol_failure")) and not verdict.get("hard_failed")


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


def _normalize_final_scene_surface(text: str) -> str:
    lines: list[str] = []
    inside_episode = False
    for raw_line in str(text or "").splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped:
            lines.append("")
            continue
        if re.match(r"^《[^》]+》$", stripped):
            inside_episode = False
            lines.append(stripped)
            continue
        if re.match(r"^第\s*[0-9一二三四五六七八九十百]+\s*集[：:、.\s-]*", stripped):
            inside_episode = True
            lines.append(_normalize_episode_heading_lines(stripped))
            continue
        if not inside_episode:
            lines.append(stripped)
            continue
        if (
            re.match(r"^[0-9]+-[0-9]+\s+", stripped)
            or stripped.startswith("△ ")
            or re.match(r"^[\u4e00-\u9fffA-Za-z0-9·（）()《》]+[：:]", stripped)
        ):
            lines.append(stripped)
        else:
            lines.append(f"△ {stripped}")
    return "\n".join(lines).strip() + "\n"


def _build_canon_bible(contract: dict[str, Any], continuity_state: dict[str, Any]) -> dict[str, Any]:
    shared_contract = {
        "title": str(contract.get("title") or ""),
        "theme": str(contract.get("theme") or ""),
        "main_cast": [
            {
                "name": str(item.get("name") or ""),
                "role": str(item.get("role") or ""),
                "stable_profile": str(item.get("stable_profile") or ""),
                "arc": str(item.get("arc") or ""),
                "relationships": _string_list(item.get("relationships") or []),
            }
            for item in contract.get("main_cast") or []
            if isinstance(item, dict)
        ],
        "background_anchors": [
            {
                "name": str(item.get("name") or ""),
                "function": str(item.get("function") or item.get("role") or ""),
                "fixed_facts": str(item.get("fixed_facts") or item.get("stable_profile") or ""),
                "relationships": _string_list(item.get("relationships") or []),
            }
            for item in contract.get("background_anchors") or []
            if isinstance(item, dict)
        ],
        "canon_world": _string_list(contract.get("canon_world") or []),
        "canon_timeline": _string_list(contract.get("canon_timeline") or []),
        "pressure_curve": _string_list(contract.get("pressure_curve") or []),
        "global_invariants": _normalize_global_invariants(contract.get("global_invariants") or []),
        "ending_obligations": _string_list(contract.get("ending_obligations") or []),
    }
    initial = {
        **shared_contract,
        "committed_story_states": [],
        "character_states": [
            f"{person.get('name', '')}：{person.get('stable_profile') or person.get('role') or '状态待正文推进'}"
            for person in contract.get("main_cast") or []
            if isinstance(person, dict)
        ],
        "relationship_phases": [],
        "fact_assertion_index": [],
        "immutable_fact_register": _initial_immutable_fact_register(contract),
        "world_timeline_canon": [
            *_string_list(contract.get("canon_world") or []),
            *_string_list(contract.get("canon_timeline") or []),
        ],
        "unresolved_obligations": _string_list(contract.get("ending_obligations") or []),
        "recent_episode_memory": [],
    }
    final = {
        **shared_contract,
        "committed_story_states": _string_list(continuity_state.get("committed_story_states") or []),
        "character_states": _string_list(continuity_state.get("character_states") or []),
        "relationship_phases": _string_list(continuity_state.get("relationship_phases") or []),
        "fact_assertion_index": _string_list(continuity_state.get("fact_assertion_index") or []),
        "immutable_fact_register": _string_list(continuity_state.get("immutable_fact_register") or []),
        "world_timeline_canon": _string_list(continuity_state.get("world_timeline_canon") or []),
        "unresolved_obligations": _string_list(continuity_state.get("unresolved_obligations") or []),
        "recent_episode_memory": continuity_state.get("recent_episode_memory") or [],
    }
    return {
        "initial": initial,
        "final": final,
        "delta_log": _string_list(continuity_state.get("canon_delta_log") or []),
    }


def _final_contract_reasons(draft: str, contract: dict[str, Any], schedule: dict[str, Any]) -> list[str]:
    reasons = []
    title = str(contract.get("title") or "").strip().strip("《》")
    if title and f"《{title}》" not in draft and f"标题：{title}" not in draft:
        reasons.append("missing:script_title")
    required_labels = ["具体主题", "人物表", "故事大纲", "分集剧情"]
    missing_labels = [label for label in required_labels if label not in draft]
    if missing_labels:
        reasons.extend(f"missing:{label}" for label in missing_labels)
    else:
        reasons.append("canonical_header_ok")
    episode_numbers = sorted(set(_episode_number(value) for value in re.findall(r"第\s*([0-9一二三四五六七八九十百]+)\s*集", draft)))
    if len(episode_numbers) == schedule["episode_count"]:
        reasons.append(f"episode_count_ok:{schedule['episode_count']}")
    else:
        reasons.append(f"episode_count_mismatch:{len(episode_numbers)}")
    bare_scene_lines = _final_bare_scene_lines(draft)
    if bare_scene_lines:
        reasons.append(f"bare_scene_lines:{len(bare_scene_lines)}")
    if len(contract.get("episode_plan") or {}) == schedule["episode_count"]:
        reasons.append("planning_contract_episode_plan_ok")
    else:
        reasons.append("planning_contract_episode_plan_missing")
    if contract.get("global_invariants"):
        reasons.append(f"global_invariant_count:{len(contract.get('global_invariants') or [])}")
    else:
        reasons.append("global_invariant_missing")
    reasons.append("fact_assertion_index_enabled")
    reasons.append("immutable_fact_register_enabled")
    return reasons


def _final_bare_scene_lines(draft: str) -> list[str]:
    bare: list[str] = []
    inside_episode = False
    for raw_line in str(draft or "").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if re.match(r"^第\s*[0-9一二三四五六七八九十百]+\s*集", line):
            inside_episode = True
            continue
        if not inside_episode:
            continue
        if (
            re.match(r"^[0-9]+-[0-9]+\s+", line)
            or line.startswith("△ ")
            or re.match(r"^[\u4e00-\u9fffA-Za-z0-9·（）()《》]+[：:]", line)
        ):
            continue
        bare.append(line)
    return bare


def _continuity_state_text(state: dict[str, Any]) -> str:
    lines = []
    for key in [
        "committed_story_states",
        "character_states",
        "relationship_phases",
        "canon_delta_log",
        "fact_assertion_index",
        "immutable_fact_register",
        "world_timeline_canon",
        "global_invariants",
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
                    "relationships": _normalize_relationships(item.get("relationships") or []),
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


def _normalize_relationships(value: Any) -> list[str]:
    items = value if isinstance(value, list) else [value]
    relationships: list[str] = []
    for item in items:
        if isinstance(item, dict):
            target = str(item.get("target") or item.get("name") or item.get("subject") or "").strip()
            relation = str(item.get("type") or item.get("relation") or item.get("relationship") or "").strip()
            if target and relation:
                relationships.append(f"{target}（{relation}）")
            elif target or relation:
                relationships.append(target or relation)
        elif str(item or "").strip():
            relationships.append(str(item).strip())
    return _dedupe_keep_order(relationships)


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


def _extract_json_object(text: str, *, required_keys: set[str] | None = None) -> Any:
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
        except json.JSONDecodeError:
            continue
        if required_keys:
            if isinstance(payload, dict) and required_keys.intersection(payload.keys()):
                return payload
            continue
        return payload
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
