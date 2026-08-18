from __future__ import annotations

import re

from autotts_script.workflow import WorkflowResult


NAME = "long30_v14_terminal_progression"


SYSTEM = (
    "你是中文短剧编剧。这个workflow来自真实judge反馈与30集v1/v2/v3反思："
    "常见扣分点是铺垫不足、人物转变过快、规则或道具可信度弱、"
    "固定空间时序矛盾、外部系统或关系误会升级缺少累积、对白缺少人物声纹。"
    "最新10题panel反馈显示：人物缺少立体动机时，中后段坦白、揭示、规则修正、"
    "责任承担和结尾收束都会显得突然。"
    "本候选不把人物表和故事大纲留到最终稿阶段临时生成；"
    "必须先搜索可剪枝的故事大纲，再迭代人物表与大纲，锁定故事状态后才写正文。"
    "30集阶段必须显式维护结构化义务账本：硬约束显式回收、证据/道具因果前置、"
    "尾声角色归宿都要作为可传递状态约束每批分集生成。"
    "v4额外要求人物别名匹配、禁用30集整稿repair、repair失败时保留已生成draft。"
    "v5根据30集v4跨题材真实结果加入两层机制："
    "一是只把严格行首分集标题当作episode边界，避免人物表/大纲中的第N集引用污染局部repair；"
    "二是把未实际出场但驱动主线的关键人物、机构、旧事、时间线事实锁进幕后轴心账本和世界前史账本。"
    "v6根据30集v5真实结果修复分批基础设施：batch正文提取必须容忍同一行标题正文，"
    "空集/极短集必须当场重试，局部repair必须拒绝分析前言。"
    "v7根据30集v6真实judge反馈加入语义收句检查：每集不只要有长度和标题，"
    "还必须在局部动作、选择、规则条款或后果上完整闭合，不能停在半句、半条款或人物刚出场处。"
    "v8根据30集v7真实judge反馈加入尾句微修复：长集只在末尾几个字截断时，不整批重写，"
    "只补最后一到三句并保留原正文密度。"
    "v9根据30集v8真实judge反馈收窄修复最终分句误放行：即使尾窗早些位置出现闭合词，"
    "最后一个逗号/句号后的短分句若停在动作、地点或物件补语上，仍视为尾句未闭合。"
    "v11根据用户人工读稿反馈加入正典账本：背景信息、时间线、世界观、人物事实和关系必须滚动统一，"
    "后期只能显影已锁定事实或增加局部行动细节，越往后越不允许新增改写世界观/背景时间线/人物关系的地基事实。"
    "v12根据v11真实judge反馈把正典账本从上下文提示升级为批次验收机制："
    "每批新增事实必须被归类为正典显影、局部细节或地基变更风险；后期地基变更风险触发重试/局部保守化，"
    "同时用非破坏式导出清理去除元说明和会被judge误读为额外集数的独立提示行。输出中文。"
    "v13根据v12真实样本和用户人工读稿反馈加入角色最终状态一致性："
    "若头部/锁定状态承诺某角色死亡、牺牲、幸存、离开或未解，必须进入最终状态账本，"
    "尾段和第30集不得出现相反行动语境；发现矛盾时优先局部修复结局，不整稿重写。输出中文。"
    "v14根据v13真实judge和trace反馈加入终端卫生与必备元素递进账本："
    "禁止输出第N集完、第N集完整闭合、全剧终后的说明等元审计行；"
    "长篇必备元素必须跨早中晚分段递进兑现，尤其世界规则、基础设施、资源、秩序和压力链，"
    "不能只在头部表面出现或前期集中出现。最终导出前会确定性清理终端元说明并检查递进覆盖。输出中文。"
)


REAL_EVIDENCE_SOURCES = [
    "runs/long10_v4_real_panel10_relaxed/records.jsonl",
    "runs/long10_v4_panel10_relaxed_evidence_review.json",
    "runs/long30_v1_script042_ledger_checkpoint/records.jsonl",
    "runs/long30_v1_script042_ledger_checkpoint/judge_results.json",
    "runs/long30_v1_script042_ledger_checkpoint/reflection.md",
    "runs/long30_v2_script042_obligation_ledger/records.jsonl",
    "runs/long30_v2_script042_obligation_ledger/reflection.md",
    "runs/long30_v3_script042_controlled_verifier/records.jsonl",
    "runs/long30_v3_script042_controlled_verifier/reflection.md",
    "runs/long30_v4_script042_resilient/records.jsonl",
    "runs/long30_v4_script042_resilient/reflection.md",
    "runs/long30_v4_panel_cross_type/records.jsonl",
    "runs/long30_v4_panel_cross_type/reflection.md",
    "runs/long30_v5_script039b_table_anchor_timeline/records.jsonl",
    "runs/long30_v5_script039b_table_anchor_timeline/reflection.md",
    "runs/long30_v5_script028b_blizzard_anchor_timeline/records.jsonl",
    "runs/long30_v5_script028b_blizzard_anchor_timeline/reflection.md",
    "runs/long30_v6_script028b_blizzard_batch_gate/records.jsonl",
    "runs/long30_v6_script028b_blizzard_batch_gate/reflection.md",
    "runs/long30_v7_script028b_blizzard_semantic_closure/records.jsonl",
    "runs/long30_v7_script028b_blizzard_semantic_closure/reflection.md",
    "runs/long30_v8_script028b_blizzard_tail_micro_repair/records.jsonl",
    "runs/long30_v8_script028b_blizzard_tail_micro_repair/reflection.md",
    "runs/long30_v9_script028b_blizzard_final_clause_gate/records.jsonl",
    "runs/long30_v9_script028b_blizzard_final_clause_gate/reflection.md",
    "runs/long30_v10_script028b_blizzard_terminal_hygiene/records.jsonl",
    "runs/long30_v10_script028b_blizzard_terminal_hygiene/reflection.md",
    "runs/long30_v11_script028b_blizzard_canon_ledger/records.jsonl",
    "runs/long30_v11_script028b_blizzard_canon_ledger/reflection.md",
    "runs/long30_v12_script028b_blizzard_operational_canon/records.jsonl",
    "runs/long30_v12_script028b_blizzard_operational_canon/judge_results.json",
    "runs/long30_v12_script028b_blizzard_operational_canon/reflection.md",
    "runs/long30_v13_script028b_blizzard_final_state/records.jsonl",
    "runs/long30_v13_script028b_blizzard_final_state/judge_results.json",
    "runs/long30_v13_script028b_blizzard_final_state/reflection.md",
]


REAL_FAILURE_FAMILIES = [
    "late_reveal_without_foreshadowing",
    "character_turn_without_visible_trigger",
    "unanchored_character_motivation",
    "rule_or_prop_without_source_or_boundary",
    "single_space_timeline_contradiction",
    "social_misunderstanding_without_accumulation",
    "dialogue_without_character_voice",
    "thin_episode_event_density",
    "ending_resolution_too_fast",
    "required_element_surface_undercommitment",
    "evidence_damage_or_reversal_without_precursor",
    "tail_role_closure_too_brief",
    "state_refinement_regression",
    "repair_false_positive_token_blowup",
    "empty_record_after_token_cap",
    "whole_draft_repair_failure_loses_valid_draft",
    "character_alias_false_drift",
    "episode_boundary_parser_corruption",
    "offstage_pivotal_anchor_drift",
    "prestory_timeline_drift",
    "batch_extractor_drops_inline_episode_body",
    "batch_stub_output_missing_episode",
    "repair_priority_misses_empty_episode",
    "repair_meta_preface_contamination",
    "overstrict_truncation_false_positive",
    "semantic_tail_closure_false_negative",
    "batch_closure_gate_missing",
    "whole_batch_retry_thins_dense_content",
    "tail_word_cutoff_after_dense_episode",
    "final_clause_cutoff_after_earlier_closure_marker",
    "canon_timeline_world_fact_drift",
    "late_foundation_fact_pileup",
    "background_info_changes_after_rollout",
    "canon_warning_not_enforced",
    "judge_ambiguous_episode_like_lines",
    "literal_final_tail_cutoff_false_negative",
    "role_final_state_contradiction",
    "judge_misses_promised_role_outcome",
    "final_state_ledger_missing",
    "terminal_episode_meta_pollution",
    "judge_episode_count_false_positive",
    "required_element_progression_underdistributed",
    "role_final_state_name_noise",
]


def run(case, llm, beta, ctx):
    schedule = _schedule(case, beta)
    ctx.record(
        "search_start",
        schedule=schedule,
        learning_source=REAL_EVIDENCE_SOURCES,
        real_failure_families=REAL_FAILURE_FAMILIES,
    )
    raw_outlines = llm.complete(
        system=SYSTEM,
        user=_outline_prompt(case, schedule),
        temperature=schedule["outline_temperature"],
        max_tokens=schedule["outline_max_tokens"],
        purpose="long30_v14_outline_candidates",
    )
    outlines = _parse_tagged_items(raw_outlines, "OUTLINE")
    if not outlines:
        outlines = [{"id": "fallback", "text": raw_outlines.strip()}]

    scored_outlines = []
    for item in outlines[: schedule["outline_count"]]:
        score, reasons = _score_outline(item["text"], case, schedule)
        scored_outlines.append(
            {
                "id": item["id"],
                "text": item["text"],
                "score": score,
                "reasons": reasons,
            }
        )
    scored_outlines.sort(key=lambda item: item["score"], reverse=True)
    ctx.record(
        "outline_candidates",
        count=len(scored_outlines),
        candidates=[
            {
                "id": item["id"],
                "score": round(item["score"], 3),
                "reasons": item["reasons"],
                "chars": len(item["text"]),
            }
            for item in scored_outlines
        ],
    )

    kept_outlines = scored_outlines[: schedule["keep_outlines"]]
    ctx.record(
        "outline_prune_1",
        kept=[{"id": item["id"], "score": round(item["score"], 3)} for item in kept_outlines],
        pruned=[
            {"id": item["id"], "score": round(item["score"], 3)}
            for item in scored_outlines[schedule["keep_outlines"] :]
        ],
    )

    story_states = []
    for outline in kept_outlines:
        raw_state = llm.complete(
            system=SYSTEM,
            user=_state_seed_prompt(case, outline["text"], schedule),
            temperature=schedule["state_temperature"],
            max_tokens=schedule["state_max_tokens"],
            purpose="long30_v14_character_outline_seed",
        )
        current_state = _parse_single_tag(raw_state, "STATE") or raw_state.strip()
        state_score, state_reasons = _score_story_state(current_state, case, schedule)
        best_state_text = current_state
        best_state_score = state_score
        best_state_reasons = state_reasons
        best_state_round = 0
        rounds = [
            {
                "round": 0,
                "score": state_score,
                "reasons": state_reasons,
                "chars": len(current_state),
            }
        ]
        ctx.record(
            "character_outline_state",
            outline_id=outline["id"],
            round=0,
            score=round(state_score, 3),
            reasons=state_reasons,
            chars=len(current_state),
        )

        for round_index in range(1, schedule["refinement_rounds"] + 1):
            raw_refined = llm.complete(
                system=SYSTEM,
                user=_state_refine_prompt(case, current_state, round_index, schedule),
                temperature=schedule["state_temperature"],
                max_tokens=schedule["state_max_tokens"],
                purpose=f"long30_v14_state_refine_round_{round_index}",
            )
            refined = _parse_single_tag(raw_refined, "STATE") or raw_refined.strip()
            refined_score, refined_reasons = _score_story_state(refined, case, schedule)
            current_state = refined
            if refined_score > best_state_score:
                best_state_text = refined
                best_state_score = refined_score
                best_state_reasons = refined_reasons
                best_state_round = round_index
            rounds.append(
                {
                    "round": round_index,
                    "score": refined_score,
                    "reasons": refined_reasons,
                    "chars": len(current_state),
                }
            )
            ctx.record(
                "state_refinement_round",
                outline_id=outline["id"],
                round=round_index,
                score=round(refined_score, 3),
                reasons=refined_reasons,
                chars=len(current_state),
            )

        final_score, final_reasons = best_state_score, best_state_reasons
        story_states.append(
            {
                "outline_id": outline["id"],
                "source_outline": outline["text"],
                "text": best_state_text,
                "score": final_score,
                "reasons": final_reasons,
                "selected_round": best_state_round,
                "rounds": rounds,
            }
        )

    selected_state = max(story_states, key=lambda item: item["score"])
    ctx.record(
        "state_prune_2",
        selected_outline_id=selected_state["outline_id"],
        selected_score=round(selected_state["score"], 3),
        states=[
            {
                "outline_id": item["outline_id"],
                "score": round(item["score"], 3),
                "selected_round": item.get("selected_round"),
                "reasons": item["reasons"],
                "rounds": [
                    {"round": round_item["round"], "score": round(round_item["score"], 3)}
                    for round_item in item["rounds"]
                ],
            }
            for item in story_states
        ],
    )

    header = llm.complete(
        system=SYSTEM,
        user=_header_prompt(case, selected_state["text"], schedule),
        temperature=schedule["draft_temperature"],
        max_tokens=schedule["header_max_tokens"],
        purpose="long30_v14_header_from_locked_state",
    ).strip()
    header = _strip_episode_section(_strip_meta_tail(header))
    header, header_cleanup_reasons = _sanitize_long30_header(header)
    if header_cleanup_reasons:
        ctx.record("deterministic_export_cleanup", stage="header", reasons=header_cleanup_reasons)
    header_surface_reasons = _required_header_visibility_reasons(header, case)
    if header_surface_reasons:
        ctx.record("required_header_surface_repair", reasons=header_surface_reasons)
        try:
            repaired_header = llm.complete(
                system=SYSTEM,
                user=_header_required_surface_repair_prompt(
                    case,
                    selected_state["text"],
                    header,
                    header_surface_reasons,
                    schedule,
                ),
                temperature=0.22,
                max_tokens=schedule["header_repair_max_tokens"],
                purpose="long30_v14_required_header_surface_repair",
            ).strip()
            repaired_header = _strip_episode_section(_strip_meta_tail(repaired_header))
            repaired_header, repaired_header_cleanup_reasons = _sanitize_long30_header(repaired_header)
            accepted = _accept_header_surface_repair(header, repaired_header, case)
            if accepted:
                header = repaired_header
                header_surface_reasons = _required_header_visibility_reasons(header, case)
            ctx.record(
                "required_header_surface_repair_done",
                accepted=accepted,
                remaining_reasons=header_surface_reasons,
                cleanup_reasons=repaired_header_cleanup_reasons,
                candidate_chars=len(repaired_header),
                candidate_zh_chars=_zh_char_count(repaired_header),
            )
        except Exception as exc:
            ctx.record(
                "required_header_surface_repair_failed_fallback",
                error=str(exc),
                remaining_reasons=header_surface_reasons,
            )
    ctx.record(
        "header_from_locked_state",
        outline_id=selected_state["outline_id"],
        chars=len(header),
        zh_chars=_zh_char_count(header),
        required_header_surface_reasons=header_surface_reasons,
    )

    episode_texts = []
    continuity_ledger = _initial_continuity_ledger(case, selected_state["text"], header, schedule)
    plan_by_index = {idx: body for idx, body in _episode_plan_bodies_from_state(selected_state["text"])}
    expected_episodes = schedule.get("episode_count") or 10
    batch_size = max(1, int(schedule.get("episode_batch_size") or 5))
    ctx.record(
        "continuity_ledger_initialized",
        fields=list(continuity_ledger.keys()),
        batch_size=batch_size,
    )
    for batch_start in range(1, expected_episodes + 1, batch_size):
        batch_end = min(expected_episodes, batch_start + batch_size - 1)
        batch_indices = list(range(batch_start, batch_end + 1))
        ctx.record(
            "episode_batch_context",
            batch=f"{batch_indices[0]}-{batch_indices[-1]}",
            continuity_ledger=_continuity_ledger_text(continuity_ledger),
        )
        raw_batch = llm.complete(
            system=SYSTEM,
            user=_episode_batch_rollout_prompt(
                case,
                selected_state["text"],
                batch_indices,
                plan_by_index,
                continuity_ledger,
                schedule,
            ),
            temperature=schedule["draft_temperature"],
            max_tokens=_episode_batch_token_cap(batch_indices, expected_episodes, schedule),
            purpose=f"long30_v14_episode_batch_{batch_indices[0]}_{batch_indices[-1]}",
        ).strip()
        batch_episodes, batch_reasons, batch_source = _extract_and_gate_batch(
            raw_batch,
            batch_indices,
            case,
            schedule,
        )
        batch_episodes, batch_reasons = _micro_repair_batch_tails(
            llm=llm,
            ctx=ctx,
            case=case,
            locked_state=selected_state["text"],
            batch_indices=batch_indices,
            plan_by_index=plan_by_index,
            continuity_ledger=continuity_ledger,
            schedule=schedule,
            episodes=batch_episodes,
            reasons=batch_reasons,
        )
        canon_gate_reasons = _batch_canon_gate_reasons(
            batch_episodes,
            batch_indices,
            continuity_ledger,
            schedule,
        )
        if canon_gate_reasons:
            ctx.record(
                "episode_batch_canon_gate",
                batch=f"{batch_indices[0]}-{batch_indices[-1]}",
                reasons=canon_gate_reasons,
            )
            batch_reasons = _merge_reasons(batch_reasons, canon_gate_reasons)
        retry_count = int(schedule.get("episode_batch_retry_count") or 0)
        if batch_reasons and retry_count > 0 and _batch_reasons_require_full_retry(batch_reasons):
            ctx.record(
                "episode_batch_integrity_retry",
                batch=f"{batch_indices[0]}-{batch_indices[-1]}",
                reasons=batch_reasons,
                original_chars=len(raw_batch),
                original_zh_chars=_zh_char_count(raw_batch),
            )
            retry_batch = llm.complete(
                system=SYSTEM,
                user=_episode_batch_retry_prompt(
                    case,
                    selected_state["text"],
                    batch_indices,
                    plan_by_index,
                    continuity_ledger,
                    schedule,
                    batch_reasons,
                ),
                temperature=max(0.25, schedule["draft_temperature"] - 0.08),
                max_tokens=_episode_batch_token_cap(batch_indices, expected_episodes, schedule),
                purpose=f"long30_v14_episode_batch_{batch_indices[0]}_{batch_indices[-1]}_retry",
            ).strip()
            retry_episodes, retry_reasons, retry_source = _extract_and_gate_batch(
                retry_batch,
                batch_indices,
                case,
                schedule,
            )
            retry_episodes, retry_reasons = _micro_repair_batch_tails(
                llm=llm,
                ctx=ctx,
                case=case,
                locked_state=selected_state["text"],
                batch_indices=batch_indices,
                plan_by_index=plan_by_index,
                continuity_ledger=continuity_ledger,
                schedule=schedule,
                episodes=retry_episodes,
                reasons=retry_reasons,
                source="retry",
            )
            retry_canon_gate_reasons = _batch_canon_gate_reasons(
                retry_episodes,
                batch_indices,
                continuity_ledger,
                schedule,
            )
            if retry_canon_gate_reasons:
                retry_reasons = _merge_reasons(retry_reasons, retry_canon_gate_reasons)
            retry_accepted = _batch_candidate_better(
                retry_episodes,
                retry_reasons,
                batch_episodes,
                batch_reasons,
                batch_indices,
            )
            if retry_accepted:
                batch_episodes = retry_episodes
                batch_reasons = retry_reasons
                batch_source = retry_source
            ctx.record(
                "episode_batch_integrity_retry_done",
                batch=f"{batch_indices[0]}-{batch_indices[-1]}",
                accepted=retry_accepted,
                remaining_reasons=batch_reasons,
                retry_reasons=retry_reasons,
                retry_canon_gate_reasons=retry_canon_gate_reasons,
                candidate_chars=len(retry_batch),
                candidate_zh_chars=_zh_char_count(retry_batch),
            )
        if batch_reasons:
            ctx.record(
                "episode_batch_integrity_unresolved",
                batch=f"{batch_indices[0]}-{batch_indices[-1]}",
                reasons=batch_reasons,
                source=batch_source,
            )
        else:
            ctx.record(
                "episode_batch_integrity_ok",
                batch=f"{batch_indices[0]}-{batch_indices[-1]}",
                source=batch_source,
            )
        for episode_index in batch_indices:
            plan_body = plan_by_index.get(episode_index, "")
            episode = batch_episodes.get(episode_index) or f"第{episode_index}集："
            episode = _ensure_episode_heading(episode_index, episode)
            episode = _clean_episode_artifacts(episode)
            episode_texts.append(episode)
            continuity_ledger = _update_continuity_ledger(
                continuity_ledger,
                case=case,
                locked_state=selected_state["text"],
                schedule=schedule,
                episode_index=episode_index,
                episode=episode,
                plan_body=plan_body,
            )
            ctx.record(
                "episode_batch_rollout",
                batch=f"{batch_indices[0]}-{batch_indices[-1]}",
                episode=episode_index,
                plan_anchors=len(_alignment_anchor_units(plan_body)),
                chars=len(episode),
                zh_chars=_zh_char_count(episode),
            )
            ctx.record(
                "continuity_ledger_update",
                episode=episode_index,
                continuity_ledger=_continuity_ledger_text(continuity_ledger),
            )

    draft = _assemble_episode_rollout_script(header, episode_texts)
    draft, title_repaired = _ensure_title_heading(draft)
    if title_repaired:
        ctx.record("deterministic_title_heading_repair", stage="draft")
    draft, draft_cleanup_reasons = _sanitize_long30_export(draft, schedule)
    if draft_cleanup_reasons:
        ctx.record("deterministic_export_cleanup", stage="draft", reasons=draft_cleanup_reasons)
    script = draft
    script = _micro_repair_script_tails(
        llm=llm,
        ctx=ctx,
        case=case,
        locked_state=selected_state["text"],
        script=script,
        schedule=schedule,
    )
    targeted_episode_reasons = _targeted_episode_repair_reasons(script, case, schedule)
    capped_targeted_episode_reasons = _prioritize_targeted_episode_repairs(targeted_episode_reasons, schedule)
    if len(capped_targeted_episode_reasons) < len(targeted_episode_reasons):
        skipped_repairs = [
            item for item in targeted_episode_reasons if item not in capped_targeted_episode_reasons
        ]
        ctx.record(
            "targeted_episode_repair_capped",
            original_count=len(targeted_episode_reasons),
            kept_count=len(capped_targeted_episode_reasons),
            skipped=skipped_repairs,
            policy=schedule.get("targeted_repair_policy"),
        )
    targeted_episode_reasons = capped_targeted_episode_reasons
    if targeted_episode_reasons:
        ctx.record("targeted_episode_repair", reasons=targeted_episode_reasons)
    for episode_index, reasons in targeted_episode_reasons:
        try:
            repaired_episode = llm.complete(
                system=SYSTEM,
                user=_targeted_episode_repair_prompt(
                    case,
                    selected_state["text"],
                    script,
                    episode_index,
                    reasons,
                    schedule,
                ),
                temperature=0.3,
                max_tokens=schedule["ending_repair_max_tokens"],
                purpose=f"long30_v14_episode_{episode_index}_targeted_repair",
            ).strip()
        except Exception as exc:
            ctx.record(
                "targeted_episode_repair_failed_fallback",
                episode=episode_index,
                reasons=reasons,
                error=str(exc),
            )
            continue
        repaired_episode = _clean_episode_artifacts(
            _strip_meta_preface_to_episode(_strip_meta_tail(repaired_episode), episode_index)
        )
        merged = _replace_episode(script, episode_index, repaired_episode)
        accepted = _accept_targeted_episode_repair(
            script,
            merged,
            episode_index,
            case,
            schedule,
        )
        if accepted:
            script = merged
        ctx.record(
            "targeted_episode_repair_done",
            episode=episode_index,
            reasons=reasons,
            accepted=accepted,
            candidate_chars=len(repaired_episode),
            candidate_zh_chars=_zh_char_count(repaired_episode),
        )
    ctx.record(
        "draft_from_locked_episode_batches",
        outline_id=selected_state["outline_id"],
        episode_count=len(episode_texts),
        chars=len(script),
        zh_chars=_zh_char_count(script),
    )
    repair_decision = _repair_decision(script, case, schedule, selected_state["text"])
    ctx.record(
        "repair_triage",
        repair=repair_decision["repair"],
        hard_reasons=repair_decision["hard_reasons"],
        soft_reasons=repair_decision["soft_reasons"],
    )
    if "ending_maybe_truncated" in repair_decision["hard_reasons"]:
        ctx.record("ending_tail_repair", reasons=repair_decision["hard_reasons"])
        try:
            repaired_final = llm.complete(
                system=SYSTEM,
                user=_ending_tail_repair_prompt(case, selected_state["text"], script, schedule),
                temperature=0.24,
                max_tokens=schedule["ending_repair_max_tokens"],
                purpose="long30_v14_ending_tail_repair",
            ).strip()
        except Exception as exc:
            repaired_final = ""
            ctx.record("ending_tail_repair_failed_fallback", error=str(exc))
        repaired_final = _strip_meta_tail(repaired_final)
        merged = _replace_final_episode(script, repaired_final, schedule)
        accepted = _accept_ending_tail_repair(script, merged, case, schedule, selected_state["text"])
        if accepted:
            script = merged
        ctx.record(
            "ending_tail_repair_done",
            candidate_chars=len(repaired_final),
            merged_chars=len(merged),
            accepted=accepted,
        )
        repair_decision = _repair_decision(script, case, schedule, selected_state["text"])

    final_state_repair_reasons = [
        reason
        for reason in repair_decision["hard_reasons"]
        if reason.startswith("role_final_state_mismatch:")
    ]
    if final_state_repair_reasons:
        ctx.record("final_state_tail_repair", reasons=final_state_repair_reasons)
        try:
            repaired_final = llm.complete(
                system=SYSTEM,
                user=_final_state_tail_repair_prompt(
                    case,
                    selected_state["text"],
                    script,
                    final_state_repair_reasons,
                    schedule,
                ),
                temperature=0.22,
                max_tokens=schedule["ending_repair_max_tokens"],
                purpose="long30_v14_final_state_tail_repair",
            ).strip()
        except Exception as exc:
            repaired_final = ""
            ctx.record("final_state_tail_repair_failed_fallback", error=str(exc))
        repaired_final = _strip_meta_tail(repaired_final)
        merged = _replace_final_episode(script, repaired_final, schedule)
        accepted = _accept_final_state_tail_repair(script, merged, case, schedule, selected_state["text"])
        if accepted:
            script = merged
        ctx.record(
            "final_state_tail_repair_done",
            candidate_chars=len(repaired_final),
            merged_chars=len(merged),
            accepted=accepted,
            remaining_reasons=_role_final_state_mismatch_reasons(merged, selected_state["text"], schedule),
        )
        repair_decision = _repair_decision(script, case, schedule, selected_state["text"])

    if repair_decision["repair"] and (schedule.get("episode_count") or 0) > 10:
        ctx.record(
            "whole_draft_repair_skipped_long30",
            hard_reasons=repair_decision["hard_reasons"],
            soft_reasons=repair_decision["soft_reasons"],
            policy="long30_prefers_local_repair_and_preserves_current_draft",
        )
    elif repair_decision["repair"]:
        repair_reasons = repair_decision["hard_reasons"] + repair_decision["soft_reasons"]
        ctx.record("density_or_consistency_repair", reasons=repair_reasons)
        try:
            repaired = llm.complete(
                system=SYSTEM,
                user=_repair_prompt(case, selected_state["text"], script, repair_reasons, schedule),
                temperature=0.28,
                max_tokens=schedule["repair_max_tokens"],
                purpose="long30_v14_locked_state_repair",
            ).strip()
        except Exception as exc:
            repaired = ""
            ctx.record("whole_draft_repair_failed_fallback", error=str(exc), reasons=repair_reasons)
        repaired = _strip_meta_tail(repaired)
        repaired, repaired_title = _ensure_title_heading(repaired)
        if repaired_title:
            ctx.record("deterministic_title_heading_repair", stage="repair")
        accepted = _accept_repair(script, repaired, case, schedule, selected_state["text"])
        if accepted:
            script = repaired
        ctx.record(
            "repair_done",
            chars=len(script),
            zh_chars=_zh_char_count(script),
            candidate_chars=len(repaired),
            candidate_zh_chars=_zh_char_count(repaired),
            accepted=accepted,
        )
    elif repair_decision["soft_reasons"]:
        ctx.record("repair_skipped_soft_only", reasons=repair_decision["soft_reasons"])

    script, final_cleanup_reasons = _sanitize_long30_export(script, schedule)
    if final_cleanup_reasons:
        ctx.record("deterministic_export_cleanup", stage="final", reasons=final_cleanup_reasons)

    surface_score, surface_reasons = _score_script_surface(script, case, schedule, selected_state["text"])
    ctx.record(
        "search_final_verifier",
        score=round(surface_score, 3),
        reasons=surface_reasons,
        zh_chars=_zh_char_count(script),
    )

    return WorkflowResult(
        script=script,
        metadata={
            "strategy": "long30_v14_two_episode_batches_with_terminal_meta_strip_and_required_progression_ledger",
            "candidate_iteration": "long30_v14_terminal_progression",
            "evidence_sources": REAL_EVIDENCE_SOURCES,
            "schedule": schedule,
            "final_continuity_ledger": continuity_ledger,
            "outline_candidates": [
                {"id": item["id"], "score": item["score"], "reasons": item["reasons"]}
                for item in scored_outlines
            ],
            "kept_outlines": [
                {"id": item["id"], "score": item["score"], "reasons": item["reasons"]}
                for item in kept_outlines
            ],
            "story_states": [
                {
                    "outline_id": item["outline_id"],
                    "score": item["score"],
                    "selected_round": item.get("selected_round"),
                    "reasons": item["reasons"],
                    "rounds": item["rounds"],
                    "text_preview": _preview(item["text"]),
                }
                for item in story_states
            ],
            "selected_state": {
                "outline_id": selected_state["outline_id"],
                "score": selected_state["score"],
                "selected_round": selected_state.get("selected_round"),
                "reasons": selected_state["reasons"],
                "text": selected_state["text"],
            },
            "final_surface_score": surface_score,
            "final_surface_reasons": surface_reasons,
        },
    )


def diagnose(case, llm, beta, ctx, stage="blueprint"):
    schedule = _schedule(case, beta)
    if stage == "outline":
        raw = llm.complete(
            system=SYSTEM,
            user=_outline_prompt(case, schedule),
            temperature=schedule["outline_temperature"],
            max_tokens=schedule["outline_max_tokens"],
            purpose="long30_v14_diagnose_outlines",
        )
        outlines = _parse_tagged_items(raw, "OUTLINE")
        text = outlines[0]["text"] if outlines else raw.strip()
        score, reasons = _score_outline(text, case, schedule)
        ctx.record("diagnose_outline", score=round(score, 3), reasons=reasons)
        return WorkflowResult(
            script=text,
            metadata={"stage": "outline", "surface_score": score, "reasons": reasons},
        )
    if stage == "blueprint":
        raw = llm.complete(
            system=SYSTEM,
            user=_outline_prompt(case, schedule),
            temperature=schedule["outline_temperature"],
            max_tokens=schedule["outline_max_tokens"],
            purpose="long30_v14_diagnose_outlines",
        )
        outlines = _parse_tagged_items(raw, "OUTLINE")
        first = outlines[0]["text"] if outlines else raw.strip()
        raw_state = llm.complete(
            system=SYSTEM,
            user=_state_seed_prompt(case, first, schedule),
            temperature=schedule["state_temperature"],
            max_tokens=schedule["state_max_tokens"],
            purpose="long30_v14_diagnose_state",
        )
        state = _parse_single_tag(raw_state, "STATE") or raw_state.strip()
        score, reasons = _score_story_state(state, case, schedule)
        ctx.record("diagnose_state", score=round(score, 3), reasons=reasons)
        return WorkflowResult(
            script=state,
            metadata={"stage": "blueprint", "surface_score": score, "reasons": reasons},
        )
    return run(case, llm, beta, ctx)


def _schedule(case, beta):
    beta = max(0.25, min(2.0, float(beta)))
    risks = _risk_profile(case)
    episode_count = _episode_count(case)
    if episode_count and episode_count >= 8 and "long_serial" not in risks:
        risks.append("long_serial")
    extended_serial = bool(episode_count and episode_count > 10)
    return {
        "beta": beta,
        "risks": risks,
        "outline_count": 4,
        "keep_outlines": 2,
        "refinement_rounds": 2,
        "outline_temperature": max(0.48, 0.78 - 0.06 * beta),
        "state_temperature": max(0.42, 0.68 - 0.04 * beta),
        "draft_temperature": max(0.42, 0.66 - 0.05 * beta),
        "outline_max_tokens": 2600,
        "state_max_tokens": 5000,
        "header_max_tokens": 3600,
        "header_repair_max_tokens": 3400,
        "episode_batch_size": 2 if extended_serial else 5,
        "episode_batch_size_rationale": (
            "30集/extended serial uses 2 episodes per batch so each call can carry "
            "locked state, current plan, and structured obligation ledger without a large "
            "single-call truncation risk."
            if extended_serial
            else "Shorter long-form prompts keep the v18 five-episode batch default."
        ),
        "episode_batch_max_tokens": 3200 if extended_serial else 5200,
        "final_episode_batch_max_tokens": 4200 if extended_serial else 6800,
        "episode_batch_retry_count": 1 if extended_serial else 0,
        "batch_min_episode_zh_chars": 420 if extended_serial else 180,
        "semantic_closure_min_zh_chars": 800 if extended_serial else 320,
        "tail_micro_repair_max_tokens": 850 if extended_serial else 500,
        "max_tail_micro_repairs": 8 if extended_serial else 4,
        "batch_integrity_policy": "retry_missing_ultrashort_or_meta_preface_but_micro_repair_dense_tail_cutoffs",
        "draft_max_tokens": 11000,
        "ending_repair_max_tokens": 2600,
        "max_targeted_episode_repairs": 6 if extended_serial else 4,
        "targeted_repair_policy": "prioritize_missing_ultrashort_semantic_tail_then_foreign_token_and_reject_meta_preface",
        "repair_max_tokens": 9000,
        "repair_policy": "locked_state_format_density_consistency_repair",
        "episode_count": episode_count,
    }


def _outline_prompt(case, schedule):
    required = "、".join(case.required_elements) or "无额外必备元素"
    route_line = _risk_route_guidance(schedule["risks"])
    episode_count = schedule.get("episode_count") or 10
    return (
        f"请生成4条可剪枝的{episode_count}集故事大纲候选，不要写最终剧本，也不要写人物表。\n"
        "每条候选只写结构承诺，不写场面正文、对白或长段描写。\n"
        "这是第一道剪枝：目标是先比较长线故事是否能承载人物、规则、道具和结尾。\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{route_line}\n"
        f"体裁：{case.genre}\n"
        f"主题线索：{case.theme}\n"
        f"用户要求：{case.user_prompt}\n"
        f"硬约束：{case.constraints}\n"
        f"必备元素：{required}\n"
        f"{_episode_outline_guidance(case)}\n"
        "每条候选必须使用以下格式：\n"
        "[OUTLINE:候选编号]\n"
        "主冲突：一句话说明核心压力与双方/多方不可兼得的目标\n"
        "人物需求：这个故事至少需要哪些功能性角色，不写姓名，只写作用和冲突位置\n"
        "分集因果链：按集列出每集的新压力/新信息/新选择/后果，每集一句\n"
        "关键转折：至少3个中后段转折，并说明需要前置什么信号\n"
        "必备元素嵌入：说明必备元素如何进入因果，而不是只被点名\n"
        "规则道具承诺：自然需要的规则、道具或外部能力；来源、边界、失败风险\n"
        "结局承诺：最后要兑现的情感、规则或责任变化\n"
        "风险点：本候选最容易被judge扣分的抽象风险\n"
        "[/OUTLINE]\n"
        "<OUTLINES>\n"
    )


def _state_seed_prompt(case, outline, schedule):
    required = "、".join(case.required_elements) or "无额外必备元素"
    episode_count = schedule.get("episode_count") or 10
    return (
        "请基于下面已保留的大纲候选，生成可继续迭代的人物表+故事大纲状态。不要写最终剧本。\n"
        "状态要紧凑但信息完整：人物每人一条，分集计划每集一句，不写场面正文或完整对白。\n"
        "这一步的目标不是扩写正文，而是让人物身份、关系、动机、性格矛盾和转变轨迹能反过来检验大纲。\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"必备元素：{required}\n"
        "允许新增、合并或删除功能性角色，但必须写清楚功能原因；不要针对具体题材套模板。\n"
        "输出格式：\n"
        "[STATE:候选编号]\n"
        "人物表：每个主要人物=身份/与他人关系/外在目标/内在欲望或恐惧/性格矛盾/隐瞒或误解/预期转变；标明实际出场、只被提及、已故、失踪、远程影响等出场状态\n"
        "正典世界观账本：列出全剧不可漂移的世界规则、制度、灾难/技术/家庭/社会运行边界；每项=固定事实/影响范围/可新增的局部细节边界/不可改写边界\n"
        "正典时间线账本：列出剧中当下、前史、关键截止时间、阶段长度、过去事件顺序；每项=时间或阶段/固定事实/已知版本/可显影版本/不可改写边界\n"
        "正典人物事实账本：列出每个核心人物不可漂移的身份、年龄段、亲属/旧关系、旧伤/病史/前科、核心动机；每项=人物/固定事实/可显影窗口/不可改写边界\n"
        "正典关系账本：列出核心关系和机构关系；每项=关系双方/固定关系/误解或旧账/允许变化方式/不可改写边界\n"
        "幕后轴心人物账本：列出未实际出场但驱动主线的人物/机构/群体；每项=出场状态/固定事实/与主要人物关系/影响通道/可揭示窗口/不可改写边界/最终回收\n"
        "世界前史时间线账本：列出剧中当下之前已发生或长期持续的关键事件；每项=发生时间或阶段/涉及对象/已知事实/误解版本/真相版本/将在哪些集逐步显影\n"
        "关系动机表：列出主要关系对，每对的利益冲突、情感旧账、误读来源、可见缓和动作\n"
        "修订大纲：用人物动机重写长线因果，说明哪些情节因人物而改变\n"
        "转折账本：关键坦白/揭示/规则修正/责任承担->前置信号->犹豫代价->行动后果\n"
        "证据规则道具账本：只写本题自然需要的证据、规则、道具或能力；来源->边界->失败风险->回收\n"
        "硬约束义务账本：逐项写出每个必备元素会在哪个头部字段和哪些分集自然显性出现；必须能被读者直接看见\n"
        "证据因果义务账本：关键证据、道具、误会或反转的损毁/掉包/揭示必须写前置信号->触发动作->后果\n"
        "尾声角色归宿义务：核心人物在后5集的最终选择、代价、关系落点或责任落点\n"
        f"分集信息量计划：第1集至第{episode_count}集，每集=行动场面/冲突选择/新信息/后果/下一集推进，每集一句；"
        "每集至少写3个具体锚点（人物/物件/规则/选择/后果），避免只写抽象结果\n"
        "缺口修复记录：指出原大纲的动机缺口、逻辑缺口、角色重复或缺失角色，以及如何修复\n"
        "[/STATE]\n"
        "已保留大纲候选：\n"
        f"{outline}\n"
    )


def _state_refine_prompt(case, state, round_index, schedule):
    return (
        f"请执行第{round_index}轮人物表+故事大纲互相校正。不要写最终剧本。\n"
        "输出紧凑完整状态：人物每人一条，分集计划每集一句，不写场面正文或完整对白。\n"
        "先用人物表检查大纲：哪些转折缺动机、哪些行为不符合性格、哪些关系没有代价、"
        "哪些规则/道具没有来源或回收，是否需要新增、合并或删除功能性角色。\n"
        "再用修订后的大纲反查人物表：人物是否有足够身份、关系、外在目标、内在欲望、恐惧、性格矛盾和转变触发。\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"用户任务：{case.to_prompt_block()}\n"
        "请输出完整替换后的状态，不要只写修改说明；格式仍为：\n"
        "[STATE:候选编号]\n"
        "人物表：...\n"
        "正典世界观账本：...\n"
        "正典时间线账本：...\n"
        "正典人物事实账本：...\n"
        "正典关系账本：...\n"
        "幕后轴心人物账本：...\n"
        "世界前史时间线账本：...\n"
        "关系动机表：...\n"
        "修订大纲：...\n"
        "转折账本：...\n"
        "证据规则道具账本：...\n"
        "硬约束义务账本：...\n"
        "证据因果义务账本：...\n"
        "尾声角色归宿义务：...\n"
        "分集信息量计划：...\n"
        "缺口修复记录：...\n"
        "[/STATE]\n"
        "上一轮状态：\n"
        f"{state}\n"
    )


def _draft_prompt(case, locked_state, schedule):
    required = "、".join(case.required_elements) or "无额外必备元素"
    episode_count = schedule.get("episode_count") or 10
    return (
        f"请根据已锁定的故事状态写最终中文{episode_count}集短剧，只输出最终稿。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"{_state_draft_guidance(case)}\n"
        f"{_episode_draft_guidance(case)}\n"
        "必须按顺序包含：标题、具体主题、人物表、故事大纲、分集剧情。\n"
        "最终人物表必须继承锁定状态：身份、关系、动机、性格矛盾和转变轨迹都要清楚，不能只写一句身份介绍。\n"
        "最终故事大纲必须继承锁定状态：写长线因果和人物变化，不要临时换主线。\n"
        "分集剧情是主体，每集用自然叙事，必须逐集承接锁定状态里的“分集信息量计划”："
        "第N集对应第N集，不合并、不换序、不把后段锚点提前解决。"
        "每集必须有行动场面、冲突或选择、新信息、后果和下一集推进；"
        "不要写“行动->冲突”等分析标签。\n"
        f"必备元素要自然进入剧情因果：{required}。\n"
        "不得新增新的主要人物来替代锁定人物；如需临时人物，只能服务于已锁定冲突。\n"
        "不要写字数统计、原词清单、任务完成说明。\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n"
    )


def _header_prompt(case, locked_state, schedule):
    required = "、".join(case.required_elements) or "无额外必备元素"
    episode_count = schedule.get("episode_count") or 10
    return (
        f"请根据已锁定的故事状态写最终中文{episode_count}集短剧的头部信息，不要写分集剧情正文。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"{_state_draft_guidance(case)}\n"
        "只输出以下四个部分：标题、具体主题、人物表、故事大纲。\n"
        "人物表必须继承锁定状态：身份、关系、动机、性格矛盾、转变轨迹和出场状态都要清楚，不能只写一句身份介绍。\n"
        "人物表要包含未实际出场但驱动主线的人物或机构；标明已故、失踪、只通过信件/电话/记录影响剧情等状态。\n"
        "故事大纲必须继承锁定状态：写长线因果、人物变化、幕后轴心、前史时间线、关键转折和规则/道具回收，不要临时换主线。\n"
        f"必备元素要自然进入剧情因果：{required}。\n"
        "每个必备元素的原词必须至少在具体主题、人物表或故事大纲中自然出现一次；"
        "不要集中写成任务清单，要写成故事承诺、人物冲突或大纲因果。\n"
        "不要写分集剧情，不要写字数统计、原词清单、任务完成说明。\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n"
    )


def _episode_rollout_prompt(case, locked_state, episode_index, episode_plan, previous_summaries, schedule):
    required = "、".join(case.required_elements) or "无额外必备元素"
    previous = "\n".join(previous_summaries[-3:]) or "无"
    plan = episode_plan or "锁定状态未给出单集计划；请从修订大纲和转折账本中提取本集应推进的信息。"
    return (
        f"请只写最终剧本的第{episode_index}集正文，不要写其他集，不要写人物表或故事大纲。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"{_episode_draft_guidance(case)}\n"
        "本集必须继承已锁定人物、幕后轴心、前史时间线、关系、动机、性格矛盾和转变轨迹，不得新增主要人物替代锁定人物。\n"
        "本集必须兑现对应的分集计划：行动场面、冲突或选择、新信息、后果、下一集推进都要自然出现。\n"
        "只允许使用临时人物服务于已锁定冲突；不得临时改主线、改写未出场关键人物事实、提前解决后段转折或跳过人物犹豫代价。\n"
        f"必备元素需要按本集因果自然使用：{required}。\n"
        f"前情摘要：\n{previous}\n"
        f"本集锁定计划：第{episode_index}集：{plan}\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n"
        f"输出格式：\n第{episode_index}集：...\n"
    )


def _episode_batch_rollout_prompt(case, locked_state, batch_indices, plan_by_index, continuity_ledger, schedule):
    required = "、".join(case.required_elements) or "无额外必备元素"
    ledger_text = _continuity_ledger_text(continuity_ledger)
    progression_guidance = _required_progression_guidance(batch_indices, continuity_ledger, schedule)
    batch_plan = "\n".join(
        f"第{idx}集：{plan_by_index.get(idx) or '从修订大纲和转折账本中提取本集应推进的信息。'}"
        for idx in batch_indices
    )
    start = batch_indices[0]
    end = batch_indices[-1]
    ending_contract = ""
    tail_start = max(1, (schedule.get("episode_count") or 0) - 5) if schedule.get("episode_count") else 0
    late_foundation_start = max(1, int((schedule.get("episode_count") or 0) * 0.55)) if schedule.get("episode_count") else 0
    tail_role_contract = ""
    if tail_start and start < tail_start:
        tail_role_contract = f"尾声角色归宿义务在第{tail_start}集后才收束；本批只做必要铺垫，不提前结案。\n"
    elif tail_start and start >= tail_start:
        tail_role_contract = "本批已进入尾声区间；核心人物必须逐步获得最终选择、代价、关系落点或责任落点。\n"
    canon_contract = (
        "正典账本约束：本批必须继承已锁定的世界规则、背景时间线、人物事实和关系事实。"
        "新增信息必须先判断：已锁定事实的显影、局部行动细节、还是会改写地基事实。"
        "只能写前两类；第三类禁止临时新增。\n"
    )
    if late_foundation_start and start >= late_foundation_start:
        canon_contract += (
            f"本批已进入后期冻结区间（第{late_foundation_start}集后）：不要新增新的世界观规则、灾难/技术原理、"
            "幕后机构、亲属关系、旧案原因、过去重大事件或时间长度；只能回收或显影正典账本已有事实。\n"
        )
    if schedule.get("episode_count") and end >= schedule["episode_count"]:
        ending_contract = (
            "这是最终批次；最后一集必须写完最终行动后的结果、人物情感落点、"
            "责任或关系或规则变化，不得停在未完成动作、未完成对白或半句话上。\n"
        )
    return (
        f"请只写最终剧本的第{start}集至第{end}集正文，不要写其他集，不要写人物表或故事大纲。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"{_episode_draft_guidance(case)}\n"
        "每一集都必须继承已锁定人物、幕后轴心、前史时间线、关系、动机、性格矛盾和转变轨迹，不得新增主要人物替代锁定人物。\n"
        "每一集都必须兑现对应的分集计划：行动场面、冲突或选择、新信息、后果、下一集推进都要自然出现。\n"
        "按第N集逐条输出，不合并、不换序；不得临时改主线、改写未出场关键人物事实、提前解决后段转折或跳过人物犹豫代价。\n"
        "禁止输出第N集完、第N集收束、第N集完整闭合、全剧终、账本承诺一致、完成说明等元审计行；只写剧中发生的正文。\n"
        "结构化义务账本里仍为未完成的硬约束、证据因果、角色归宿，必须在本批次合适位置推进；"
        "关键证据/道具/误会的损毁、掉包、揭示或反转，必须先有物理位置、人物意图或情绪压力铺垫，再触发后果。\n"
        "幕后轴心和前史时间线只能逐步显影，不能临时新增能改变主线的关键人、关键旧事或万能解释；"
        "如本批提到旧案、死者、失踪者、机构、制造者、救援者或不在场亲属，必须沿用账本中的固定事实、影响通道和揭示窗口。\n"
        f"{canon_contract}"
        f"{tail_role_contract}"
        f"{ending_contract}"
        f"必备元素需要按本批次因果自然使用：{required}。\n"
        f"{progression_guidance}"
        "结构化连续性义务账本（必须继承，不要在输出中单独写账本）：\n"
        f"{ledger_text}\n"
        f"本批次锁定计划：\n{batch_plan}\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n"
        f"输出格式：\n第{start}集：...\n...\n第{end}集：...\n"
    )


def _episode_batch_retry_prompt(
    case,
    locked_state,
    batch_indices,
    plan_by_index,
    continuity_ledger,
    schedule,
    reasons,
):
    start = batch_indices[0]
    end = batch_indices[-1]
    required = "、".join(case.required_elements) or "无额外必备元素"
    batch_plan = "\n".join(
        f"第{idx}集：{plan_by_index.get(idx) or '从修订大纲和连续性账本中提取本集应推进的信息。'}"
        for idx in batch_indices
    )
    min_zh = _minimum_batch_episode_zh_chars(case, schedule)
    return (
        f"上一轮第{start}集至第{end}集输出未通过完整性检查：{reasons}。\n"
        f"请重新输出且只输出第{start}集至第{end}集正文。\n"
        "禁止解释、禁止分析、禁止写计划、禁止写人物表/故事大纲/连续性账本。"
        f"第一行必须是第{start}集：...；随后按顺序输出到第{end}集。\n"
        "禁止输出第N集完、第N集收束、第N集完整闭合、全剧终、账本承诺一致、完成说明等元审计行。\n"
        "每一集都必须有完整场景、对白或动作、冲突/选择、新信息和后果；不得只写标题或摘要。"
        f"每集中文正文至少约{min_zh}字，优先完整自然，不要用提纲凑字。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"必备元素需要按本批次因果自然使用：{required}。\n"
        "正典约束：只能继承或显影连续性账本中的世界规则、背景时间线、人物事实和关系事实；"
        "不要为了补完整性临时新增会改写世界观、过去事件、亲属关系、机构规则或灾难原理的地基信息。\n"
        "如果失败原因包含 late_foundation_fact_risk，请保留本批动作目标，但把新增地基事实改成账本已有事实的显影或局部行动细节。\n"
        "结构化连续性义务账本（只继承，不要原样输出）：\n"
        f"{_continuity_ledger_text(continuity_ledger)}\n"
        f"本批次锁定计划：\n{batch_plan}\n"
        "已锁定故事状态（只继承，不要原样输出）：\n"
        f"{locked_state}\n"
        f"输出格式：\n第{start}集：...\n...\n第{end}集：...\n"
    )


def _initial_continuity_ledger(case, locked_state="", header="", schedule=None):
    header_text = _header_segment(header)
    required_entries = []
    for item in case.required_elements:
        required_entries.append(
            {
                "element": item,
                "header_visible": _required_visible_semantic(header_text, item, schedule),
                "state_visible": _required_visible_semantic(locked_state, item, schedule),
                "episode_payoffs": [],
            }
        )
    roles = [
        name
        for name in _stable_character_names_from_material(locked_state, header_text)
        if name not in {"身份与关系", "转变触发"}
    ][:8]
    final_state_entries = _role_final_state_entries_from_locked_material(
        locked_state,
        header_text,
        roles,
    )
    return {
        "required_element_ledger": required_entries,
        "canon_world_ledger": _canon_world_entries_from_state(locked_state),
        "canon_timeline_ledger": _canon_timeline_entries_from_state(locked_state),
        "canon_character_ledger": _canon_character_entries_from_state(locked_state),
        "canon_relationship_ledger": _canon_relationship_entries_from_state(locked_state),
        "canon_local_additions": [],
        "canon_conflict_warnings": [],
        "required_progression_ledger": _required_progression_entries(case, schedule),
        "offstage_anchor_ledger": _offstage_anchor_entries_from_state(locked_state),
        "world_timeline_ledger": _world_timeline_entries_from_state(locked_state),
        "evidence_causality_ledger": [],
        "ending_role_ledger": [
            {
                "role": role,
                "last_seen_episode": 0,
                "tail_landing": False,
            }
            for role in roles
        ],
        "role_final_state_ledger": final_state_entries,
        "unpaid_foreshadowing": [],
        "evidence_flow": [],
        "character_state": [],
        "mainline_goal": [],
        "backstage_pressure": [],
        "resolved_questions": [],
        "unresolved_questions": [],
        "recent_episode_summaries": [],
    }


def _continuity_ledger_text(ledger):
    lines = []

    required_entries = ledger.get("required_element_ledger") or []
    if required_entries:
        rendered = []
        for entry in required_entries:
            episodes = entry.get("episode_payoffs") or []
            payoff = ",".join(str(idx) for idx in episodes[-4:]) if episodes else "待分集兑现"
            header = "头部已显性" if entry.get("header_visible") else "头部待显性"
            state = "状态已承诺" if entry.get("state_visible") else "状态待承诺"
            rendered.append(f"{entry.get('element')}({header}/{state}/集:{payoff})")
        lines.append("- 硬约束显式回收：" + "；".join(rendered))
    else:
        lines.append("- 硬约束显式回收：无")

    progression_entries = ledger.get("required_progression_ledger") or []
    if progression_entries:
        rendered = []
        for entry in progression_entries:
            stages = entry.get("stage_hits") or []
            stages_text = ",".join(stages[-5:]) if stages else "待递进"
            last_episode = entry.get("last_episode") or "未入分集"
            rendered.append(
                f"{entry.get('element')}({entry.get('category')}/阶段:{stages_text}/最近:{last_episode})"
            )
        lines.append("- 必备元素递进账本：" + "；".join(rendered))
    else:
        lines.append("- 必备元素递进账本：无")

    canon_groups = [
        ("canon_world_ledger", "正典世界观/规则"),
        ("canon_timeline_ledger", "正典时间线"),
        ("canon_character_ledger", "正典人物事实"),
        ("canon_relationship_ledger", "正典关系"),
    ]
    for key, label in canon_groups:
        entries = ledger.get(key) or []
        if not entries:
            lines.append(f"- {label}：无")
            continue
        rendered = []
        for entry in entries[:5]:
            status = entry.get("status") or "已锁定"
            rendered.append(f"{entry.get('key')}({status}/边界:{entry.get('boundary')})")
        lines.append(f"- {label}：" + "；".join(rendered))

    local_additions = ledger.get("canon_local_additions") or []
    if local_additions:
        lines.append("- 正典局部新增：" + "；".join(str(value) for value in local_additions[-3:]))
    else:
        lines.append("- 正典局部新增：无；新信息只能是局部行动细节，不能改写地基事实")
    conflict_warnings = ledger.get("canon_conflict_warnings") or []
    if conflict_warnings:
        lines.append("- 正典冲突警报：" + "；".join(str(value) for value in conflict_warnings[-3:]))
    else:
        lines.append("- 正典冲突警报：无")

    evidence_events = ledger.get("evidence_causality_ledger") or []
    if evidence_events:
        rendered = []
        for event in evidence_events[-6:]:
            precursor = "有前置" if event.get("has_precursor") else "需补前置"
            rendered.append(
                f"第{event.get('episode')}集{event.get('kind')}:{event.get('event')}({precursor})"
            )
        lines.append("- 证据/道具因果义务：" + "；".join(rendered))
    else:
        lines.append("- 证据/道具因果义务：暂无已触发事件；如本批要损毁/掉包/揭示证据，先写前置信号")

    role_entries = ledger.get("ending_role_ledger") or []
    if role_entries:
        rendered = []
        for entry in role_entries:
            landing = "已落点" if entry.get("tail_landing") else "待落点"
            last_seen = entry.get("last_seen_episode") or "未入尾声"
            rendered.append(f"{entry.get('role')}({landing}/最近:{last_seen})")
        lines.append("- 尾声角色归宿义务：" + "；".join(rendered))
    else:
        lines.append("- 尾声角色归宿义务：无")

    final_state_entries = ledger.get("role_final_state_ledger") or []
    if final_state_entries:
        rendered = []
        for entry in final_state_entries[:8]:
            rendered.append(
                f"{entry.get('role')}({entry.get('promised_state')}/来源:{entry.get('source')}/证据:{entry.get('evidence')})"
            )
        lines.append("- 角色最终状态承诺：" + "；".join(rendered))
    else:
        lines.append("- 角色最终状态承诺：无；如头部或锁定状态承诺死亡/牺牲/幸存/离开/未解，后续不得改写")

    anchor_entries = ledger.get("offstage_anchor_ledger") or []
    if anchor_entries:
        rendered = []
        for entry in anchor_entries[:6]:
            status = entry.get("status") or "待显影"
            rendered.append(
                f"{entry.get('anchor')}({status}/事实:{entry.get('fixed_fact')}/通道:{entry.get('channel')}/回收:{entry.get('payoff')})"
            )
        lines.append("- 幕后轴心人物/机构：" + "；".join(rendered))
    else:
        lines.append("- 幕后轴心人物/机构：无；若本题自然需要死者、失踪者、制造者、救援者、机构或旧识，须先在状态中锁定")

    timeline_entries = ledger.get("world_timeline_ledger") or []
    if timeline_entries:
        rendered = []
        for entry in timeline_entries[:6]:
            status = entry.get("status") or "待显影"
            rendered.append(
                f"{entry.get('event')}({status}/误解:{entry.get('misread')}/真相:{entry.get('truth')})"
            )
        lines.append("- 世界前史时间线：" + "；".join(rendered))
    else:
        lines.append("- 世界前史时间线：无")

    labels = [
        ("unpaid_foreshadowing", "未兑现伏笔"),
        ("evidence_flow", "证据流向"),
        ("character_state", "人物状态"),
        ("mainline_goal", "主线目标"),
        ("backstage_pressure", "幕后压力"),
        ("resolved_questions", "已解决问题"),
        ("unresolved_questions", "未解决问题"),
        ("recent_episode_summaries", "最近分集摘要"),
    ]
    for key, label in labels:
        values = ledger.get(key) or []
        if not values:
            lines.append(f"- {label}：无")
            continue
        limit = 2 if key == "recent_episode_summaries" else 3
        lines.append(f"- {label}：" + "；".join(str(value) for value in values[-limit:]))
    return "\n".join(lines)


def _canon_world_entries_from_state(state):
    section = _section_between(state, "正典世界观账本", "正典时间线账本")
    return _canon_entries_from_section(section, default_status="世界规则已锁定")


def _canon_timeline_entries_from_state(state):
    section = _section_between(state, "正典时间线账本", "正典人物事实账本")
    return _canon_entries_from_section(section, default_status="时间线已锁定")


def _canon_character_entries_from_state(state):
    section = _section_between(state, "正典人物事实账本", "正典关系账本")
    return _canon_entries_from_section(section, default_status="人物事实已锁定")


def _canon_relationship_entries_from_state(state):
    section = _section_between(state, "正典关系账本", "幕后轴心人物账本")
    return _canon_entries_from_section(section, default_status="关系事实已锁定")


def _canon_entries_from_section(section, default_status="已锁定"):
    entries = []
    for line in _ledger_candidate_lines(section)[:10]:
        key = _entry_key(line)
        if not key:
            continue
        entries.append(
            {
                "key": key,
                "status": default_status,
                "fact": _clip_ledger_item(_field_or_line(line, ["固定事实", "事实", "时间", "关系"]), 58),
                "boundary": _clip_ledger_item(_field_or_line(line, ["不可改写边界", "边界", "不可改写"]), 46),
            }
        )
    return entries


def _canon_terms_from_ledger(ledger):
    terms = set()
    for key in [
        "canon_world_ledger",
        "canon_timeline_ledger",
        "canon_character_ledger",
        "canon_relationship_ledger",
        "offstage_anchor_ledger",
        "world_timeline_ledger",
    ]:
        for entry in ledger.get(key) or []:
            for value in entry.values():
                if not isinstance(value, str):
                    continue
                for term in re.findall(r"[\u4e00-\u9fff]{2,6}|[A-Za-z0-9]{3,}", value):
                    if len(term) >= 2 and term not in {"固定事实", "不可改写", "待显影"}:
                        terms.add(term)
    return terms


def _stable_character_names_from_material(locked_state="", header=""):
    material = f"{_header_segment(header)}\n{locked_state}"
    candidates = []
    for section in [
        _character_table_section(material),
        _section_between(material, "人物表", "故事大纲"),
        _section_between(material, "人物表", "修订大纲"),
    ]:
        for line in str(section or "").splitlines():
            name = _character_name_from_line(line)
            if name and name not in candidates and not _role_final_state_name_is_noise(name):
                candidates.append(name)
    if candidates:
        return candidates[:10]
    return _character_names_from_state(material)


def _required_progression_entries(case, schedule=None):
    return [
        {
            "element": item,
            "category": _required_progression_category(item),
            "episode_payoffs": [],
            "stage_hits": [],
            "last_episode": 0,
        }
        for item in case.required_elements
    ]


def _required_progression_category(item):
    text = str(item or "")
    if any(term in text for term in ["基础设施", "供电", "通信", "交通", "供暖", "水", "电", "道路"]):
        return "infrastructure"
    if any(term in text for term in ["物资", "资源", "粮", "水", "药", "燃料", "短缺"]):
        return "resource"
    if any(term in text for term in ["秩序", "规则", "制度", "社区", "组织"]):
        return "order"
    if any(term in text for term in ["压力", "递进", "升级", "连续", "三十集"]):
        return "pressure"
    if any(term in text for term in ["生死", "死亡", "牺牲", "选择"]):
        return "stakes"
    return "general"


_REQUIRED_CATEGORY_TERMS = {
    "infrastructure": [
        "基础设施",
        "供电",
        "断电",
        "停电",
        "电网",
        "通信",
        "信号",
        "网络",
        "交通",
        "道路",
        "供暖",
        "暖气",
        "锅炉",
        "水管",
        "水压",
        "燃气",
        "管道",
        "桥",
        "地铁",
        "系统失效",
        "瘫痪",
        "崩溃",
    ],
    "resource": [
        "物资",
        "短缺",
        "耗尽",
        "口粮",
        "食物",
        "水",
        "药",
        "药品",
        "燃料",
        "柴油",
        "煤油",
        "蜡烛",
        "火柴",
        "分配",
        "库存",
    ],
    "order": ["社区秩序", "秩序", "规则", "分配", "巡逻", "审判", "隔离", "小组", "投票", "管理", "执行"],
    "pressure": ["压力", "升级", "递进", "更冷", "更少", "崩溃", "恶化", "失效", "耗尽", "封死", "断裂", "冲突", "后果"],
    "stakes": ["生死", "死亡", "牺牲", "冻伤", "垂危", "遗体", "尸体", "放弃", "救", "活", "死"],
}


def _required_visible_semantic(text, item, schedule=None):
    if _required_satisfied(text, item):
        return True
    category = _required_progression_category(item)
    terms = _REQUIRED_CATEGORY_TERMS.get(category) or []
    if category != "general" and any(term in str(text or "") for term in terms):
        return True
    return _semantic_required_hit(text, item)


def _semantic_required_hit(text, item):
    haystack = str(text or "")
    chunks = [chunk for chunk in _semantic_chunks(item) if len(chunk) >= 2]
    if not chunks:
        return False
    hits = sum(1 for chunk in chunks if chunk in haystack)
    needed = max(1, min(3, (len(chunks) + 3) // 4))
    return hits >= needed


def _episode_stage(episode_index, expected):
    if not expected:
        return "unknown"
    if episode_index <= max(1, expected // 3):
        return "early"
    if episode_index <= max(1, expected * 2 // 3):
        return "middle"
    return "late"


def _required_progression_guidance(batch_indices, ledger, schedule):
    expected = int((schedule or {}).get("episode_count") or 0)
    if not expected or not batch_indices:
        return ""
    current_stage = _episode_stage(batch_indices[0], expected)
    entries = ledger.get("required_progression_ledger") or []
    underfed = []
    for entry in entries:
        element = entry.get("element") or ""
        category = entry.get("category") or "general"
        stage_hits = entry.get("stage_hits") or []
        if not element:
            continue
        if any(str(hit).startswith(current_stage + ":") for hit in stage_hits):
            continue
        if category in {"infrastructure", "resource", "order", "pressure", "stakes"}:
            underfed.append(f"{element}({category})")
    if not underfed:
        return ""
    return (
        "本批必备元素递进重点："
        + "、".join(underfed[:4])
        + "。请用具体状态变化、资源变化、规则变化或不可逆选择推进，不要只点名。\n"
    )


def _required_progression_reasons(script, case, schedule):
    expected = int((schedule or {}).get("episode_count") or 0)
    if not expected or expected < 12:
        return []
    bodies = _episode_bodies(_episode_segment(script))
    if not bodies:
        return []
    reasons = []
    for item in case.required_elements:
        category = _required_progression_category(item)
        if category == "general":
            continue
        hit_stages = set()
        hit_episodes = []
        for idx, body in bodies:
            if _required_visible_semantic(body, item, schedule):
                hit_stages.add(_episode_stage(idx, expected))
                hit_episodes.append(idx)
        needed = {"early", "middle", "late"}
        if category in {"stakes", "order"}:
            needed = {"early", "late"}
        missing = sorted(needed - hit_stages)
        if missing:
            reasons.append(
                f"required_progression_underdistributed:{item}:missing={','.join(missing)}:hits={','.join(str(i) for i in hit_episodes[-6:]) or 'none'}"
            )
    return reasons[:6]


_ROLE_FINAL_STATE_TERMS = [
    (
        "death",
        [
            "死亡",
            "去世",
            "病逝",
            "死去",
            "死了",
            "牺牲",
            "阵亡",
            "遇难",
            "身亡",
            "殒命",
            "丧生",
            "冻死",
            "砸死",
            "烧死",
            "坠亡",
            "断气",
            "呼吸停止",
        ],
    ),
    ("survival", ["幸存", "活下来", "活着", "获救", "救回", "生还", "保住命", "逃出生天"]),
    ("departure", ["离开", "撤离", "出逃", "远走", "走出", "离城", "搬走", "登车"]),
    ("reconciliation", ["和解", "原谅", "放下", "释怀", "重归于好", "冰释"]),
    ("leadership", ["成为", "接任", "领导", "守住", "留下来", "建立", "负责"]),
    ("unresolved", ["失踪", "下落不明", "未解", "未找到", "不知去向", "开放结局"]),
]


def _role_final_state_entries_from_locked_material(locked_state="", header="", roles=None):
    material = f"{_header_segment(header)}\n{locked_state}"
    candidates = []
    for role in roles or []:
        _append_role_candidate(candidates, role)
    stable_names = _stable_character_names_from_material(locked_state, header)
    for name in stable_names:
        _append_role_candidate(candidates, name)
    for line in _ledger_candidate_lines(_section_between(material, "幕后轴心人物账本", "世界前史时间线账本")):
        _append_role_candidate(candidates, _entry_key(line))
    if not candidates:
        for name in _character_names_from_state(material):
            _append_role_candidate(candidates, name)
        for name in _role_names_near_final_state_terms(material):
            _append_role_candidate(candidates, name)

    entries = []
    seen = set()
    for role in candidates:
        if role in seen:
            continue
        seen.add(role)
        context = _role_context_window(material, role)
        promised_state = _promised_role_state_from_context(context)
        if not promised_state:
            continue
        entries.append(
            {
                "role": role,
                "promised_state": promised_state,
                "source": "header" if role in _header_segment(header) else "locked_state",
                "evidence": _clip_ledger_item(context, 64),
            }
        )
    return entries[:8]


def _append_role_candidate(candidates, role):
    normalized = _normalize_final_state_role_name(role)
    if not normalized:
        return
    if _role_final_state_name_is_noise(normalized):
        return
    if normalized not in candidates:
        candidates.append(normalized)


def _normalize_final_state_role_name(raw):
    text = str(raw or "").strip()
    text = re.sub(r"^第\s*[0-9一二三四五六七八九十]+\s*集\s*", "", text)
    text = re.sub(r"^(.{2,10}?)(?:被|把|将|让|在|因|为了|为|最终|最后|已经|已|会).*$", r"\1", text)
    return _normalize_character_name(text)


def _role_final_state_name_is_noise(name):
    noise = {
        "人物表",
        "故事大纲",
        "分集剧情",
        "正典世界观账本",
        "正典时间线账本",
        "正典人物事实账本",
        "正典关系账本",
        "幕后轴心人物账本",
        "世界前史时间线账本",
        "身份与关系",
        "转变触发",
        "出场状态",
        "转变轨迹",
        "性格矛盾",
        "外在目标",
        "内在恐惧",
        "内在欲望",
    }
    return str(name or "").strip() in noise


def _role_names_near_final_state_terms(text):
    terms = "|".join(re.escape(term) for _state, items in _ROLE_FINAL_STATE_TERMS for term in items)
    names = []
    pattern = re.compile(
        rf"([\u4e00-\u9fffA-Za-z][\u4e00-\u9fffA-Za-z0-9·]{{1,10}})"
        rf"[^。！？!?\n]{{0,36}}(?:{terms})"
    )
    for match in pattern.finditer(str(text or "")):
        name = _normalize_final_state_role_name(match.group(1))
        if name and name not in names and not _role_final_state_name_is_noise(name):
            names.append(name)
    return names[:12]


def _role_context_window(text, role, radius_before=60, radius_after=100):
    material = str(text or "")
    windows = []
    for alias in _character_name_aliases(role):
        if not alias:
            continue
        for match in re.finditer(re.escape(alias), material):
            start = max(0, match.start() - radius_before)
            end = min(len(material), match.end() + radius_after)
            windows.append(material[start:end])
            if len(windows) >= 6:
                break
        if len(windows) >= 6:
            break
    return "\n".join(windows)


def _promised_role_state_from_context(context):
    text = str(context or "")
    if not text:
        return ""
    for state, terms in _ROLE_FINAL_STATE_TERMS:
        if not any(term in text for term in terms):
            continue
        if state == "death" and _death_context_is_negated(text):
            continue
        return state
    return ""


def _death_context_is_negated(text):
    negations = [
        "假死",
        "未死",
        "没死",
        "没有死",
        "不是死亡",
        "以为死",
        "误以为",
        "误传",
        "谣传",
        "差点死",
        "险些死",
    ]
    return any(term in str(text or "") for term in negations)


def _role_final_state_mismatch_reasons(script, locked_state="", schedule=None):
    entries = _role_final_state_entries_from_locked_material(
        locked_state,
        _header_segment(script),
        _stable_character_names_from_material(locked_state, _header_segment(script)),
    )
    if not entries:
        return []
    episode_text = _episode_segment(script)
    tail_text = _final_state_tail_text(script, schedule or {})
    reasons = []
    for entry in entries:
        role = entry.get("role") or ""
        promised_state = entry.get("promised_state") or ""
        if not role or not promised_state:
            continue
        if promised_state == "death":
            if _role_alive_action_visible(tail_text, role):
                reasons.append(f"role_final_state_mismatch:{role}:promised_death_but_alive_in_ending")
            elif not _role_death_context_visible(episode_text, role):
                reasons.append(f"role_final_state_mismatch:{role}:promised_death_without_payoff")
        elif promised_state in {"survival", "departure"}:
            if _role_death_context_visible(tail_text, role):
                reasons.append(
                    f"role_final_state_mismatch:{role}:promised_{promised_state}_but_death_in_ending"
                )
    return reasons[:5]


def _final_state_tail_text(script, schedule):
    bodies = _episode_bodies(_episode_segment(script))
    if not bodies:
        return str(script)[-2200:]
    expected = int((schedule or {}).get("episode_count") or 0)
    if expected:
        tail_start = max(1, expected - 4)
        selected = [body for idx, body in bodies if idx >= tail_start]
        if selected:
            return "\n".join(selected)
    return "\n".join(body for _idx, body in bodies[-5:])


def _role_alive_action_visible(text, role):
    strong_alive_terms = [
        "拉着",
        "牵着",
        "扶着",
        "抱住",
        "递给",
        "接过",
        "推开",
        "打开",
        "举起",
        "醒来",
        "撤离",
        "离开",
    ]
    alive_terms = strong_alive_terms + [
        "站",
        "站起",
        "走",
        "跑",
        "冲",
        "喊",
        "说",
        "问",
        "回答",
        "看着",
        "点头",
        "摇头",
        "带着",
        "坐",
        "活着",
        "幸存",
    ]
    for window in _role_windows(text, role, before=36, after=72):
        if _role_subject_alive_action(window, role, strong_alive_terms):
            return True
        if _nonliving_reference_context(window):
            continue
        if any(term in window for term in alive_terms):
            return True
    return False


def _role_death_context_visible(text, role):
    death_terms = [term for state, terms in _ROLE_FINAL_STATE_TERMS if state == "death" for term in terms]
    for window in _role_windows(text, role, before=60, after=100):
        if any(term in window for term in death_terms) and not _death_context_is_negated(window):
            return True
    return False


def _role_windows(text, role, before=40, after=80):
    material = str(text or "")
    windows = []
    for alias in _character_name_aliases(role):
        if not alias:
            continue
        for match in re.finditer(re.escape(alias), material):
            windows.append(material[max(0, match.start() - before) : min(len(material), match.end() + after)])
    return windows


def _nonliving_reference_context(window):
    reference_terms = [
        "遗体",
        "尸体",
        "尸身",
        "墓",
        "坟",
        "牌位",
        "遗像",
        "骨灰",
        "遗书",
        "名字",
        "名单",
        "牺牲者",
        "死者",
        "回忆",
        "想起",
        "梦见",
        "照片",
        "录音",
        "视频",
        "声音",
        "日记",
        "信",
        "生前",
        "悼念",
        "纪念",
        "安葬",
    ]
    return any(term in str(window or "") for term in reference_terms)


def _role_subject_alive_action(window, role, action_terms):
    term_pattern = "|".join(re.escape(term) for term in action_terms)
    for alias in _character_name_aliases(role):
        if not alias:
            continue
        pattern = re.compile(
            re.escape(alias)
            + r"(?!\s*(?:的|留下|遗体|尸体|名字|名单|生前|遗书|遗像))"
            + rf"[^。！？!?\n]{{0,24}}(?:{term_pattern})"
        )
        if pattern.search(str(window or "")):
            return True
    return False


def _offstage_anchor_entries_from_state(state):
    section = _section_between(state, "幕后轴心人物账本", "世界前史时间线账本")
    entries = []
    for line in _ledger_candidate_lines(section)[:8]:
        anchor = _entry_key(line)
        if not anchor:
            continue
        entries.append(
            {
                "anchor": anchor,
                "status": _anchor_status(line),
                "fixed_fact": _clip_ledger_item(_field_or_line(line, ["固定事实", "事实", "身份"]), 52),
                "channel": _clip_ledger_item(_field_or_line(line, ["影响通道", "通道", "通过"]), 42),
                "payoff": _clip_ledger_item(_field_or_line(line, ["回收", "揭示", "窗口"]), 42),
            }
        )
    return entries


def _world_timeline_entries_from_state(state):
    section = _section_between(state, "世界前史时间线账本", "关系动机表")
    entries = []
    for line in _ledger_candidate_lines(section)[:8]:
        event = _entry_key(line)
        if not event:
            continue
        entries.append(
            {
                "event": event,
                "status": "待显影",
                "misread": _clip_ledger_item(_field_or_line(line, ["误解版本", "误解", "已知事实"]), 46),
                "truth": _clip_ledger_item(_field_or_line(line, ["真相版本", "真相", "事实"]), 46),
                "reveal": _clip_ledger_item(_field_or_line(line, ["显影", "揭示", "第"]), 42),
            }
        )
    return entries


def _ledger_candidate_lines(section):
    lines = []
    for raw in str(section or "").splitlines():
        line = raw.strip().strip("-*+• \t")
        if not line:
            continue
        if len(line) < 8:
            continue
        if line in {"无", "暂无", "不需要"}:
            continue
        lines.append(line)
    return lines


def _entry_key(line):
    clean = re.sub(r"^\s*(?:[0-9]+|[一二三四五六七八九十]+)[\.、)）]\s*", "", str(line)).strip()
    key = re.split(r"[：:=\-—]", clean, maxsplit=1)[0].strip("*` []【】")
    key = re.sub(r"^(?:人物|角色|机构|事件|前史)\s*[0-9一二三四五六七八九十]*\s*", "", key).strip()
    if len(key) > 24:
        key = key[:24]
    return key if _zh_char_count(key) >= 2 or len(key) >= 3 else ""


def _anchor_status(line):
    status_terms = ["已故", "失踪", "不出现实体", "只被提及", "远程", "电话", "信件", "记录", "机构", "群体"]
    hits = [term for term in status_terms if term in line]
    return "、".join(hits[:3]) if hits else "待显影"


def _field_or_line(line, field_names):
    text = str(line)
    for field in field_names:
        match = re.search(rf"{re.escape(field)}[：:=]\s*([^；;。。\n]+)", text)
        if match:
            return match.group(1).strip()
    return text


def _update_anchor_reveal_status(entries, episode_index, episode):
    reveal_terms = ["揭示", "真相", "证明", "公开", "承认", "来信", "电话", "记录", "遗书", "证词"]
    for entry in entries:
        anchor = entry.get("anchor") or ""
        fixed = entry.get("fixed_fact") or ""
        terms = [anchor] + [term for term in re.findall(r"[\u4e00-\u9fff]{2,4}", fixed)[:3]]
        if not any(term and term in episode for term in terms):
            continue
        if any(term in episode for term in reveal_terms):
            entry["status"] = f"已显影至第{episode_index}集"
        else:
            entry["status"] = f"第{episode_index}集被提及"


def _update_timeline_reveal_status(entries, episode_index, episode):
    reveal_terms = ["揭示", "真相", "证明", "公开", "承认", "回忆", "记录", "信", "照片", "档案"]
    for entry in entries:
        event = entry.get("event") or ""
        truth = entry.get("truth") or ""
        terms = [event] + [term for term in re.findall(r"[\u4e00-\u9fff]{2,4}", truth)[:3]]
        if not any(term and term in episode for term in terms):
            continue
        if any(term in episode for term in reveal_terms):
            entry["status"] = f"已显影至第{episode_index}集"
        else:
            entry["status"] = f"第{episode_index}集被提及"


def _update_continuity_ledger(
    ledger,
    *,
    case,
    locked_state,
    schedule,
    episode_index,
    episode,
    plan_body,
):
    updated = {key: _copy_ledger_value(value) for key, value in ledger.items()}
    summary = _episode_memory(episode_index, episode)
    updated.setdefault("recent_episode_summaries", []).append(summary)
    if plan_body:
        updated.setdefault("mainline_goal", []).append(f"第{episode_index}集计划推进：{_clip_ledger_item(plan_body)}")

    combined = f"{plan_body}\n{episode}"
    for entry in updated.get("required_element_ledger") or []:
        item = entry.get("element") or ""
        if item and _required_visible_semantic(combined, item, schedule):
            payoffs = entry.setdefault("episode_payoffs", [])
            if episode_index not in payoffs:
                payoffs.append(episode_index)
                entry["episode_payoffs"] = payoffs[-6:]

    expected = schedule.get("episode_count") or 0
    stage = _episode_stage(episode_index, expected)
    for entry in updated.get("required_progression_ledger") or []:
        item = entry.get("element") or ""
        if not item or not _required_visible_semantic(combined, item, schedule):
            continue
        payoffs = entry.setdefault("episode_payoffs", [])
        if episode_index not in payoffs:
            payoffs.append(episode_index)
            entry["episode_payoffs"] = payoffs[-8:]
        stage_hits = entry.setdefault("stage_hits", [])
        stage_mark = f"{stage}:{episode_index}"
        if stage_mark not in stage_hits:
            stage_hits.append(stage_mark)
            entry["stage_hits"] = stage_hits[-8:]
        entry["last_episode"] = episode_index

    canon_events = _canon_update_events(updated, episode_index, episode, schedule)
    for event in canon_events:
        if event["kind"] == "local_addition":
            updated.setdefault("canon_local_additions", []).append(event["text"])
        elif event["kind"] == "conflict_warning":
            updated.setdefault("canon_conflict_warnings", []).append(event["text"])

    evidence_events = _evidence_causality_events(updated, episode_index, episode, plan_body)
    if evidence_events:
        updated.setdefault("evidence_causality_ledger", []).extend(evidence_events)

    if any(term in episode for term in ["发现", "证据", "线索", "信", "印鉴", "箱", "文书", "账册"]):
        updated.setdefault("evidence_flow", []).append(f"第{episode_index}集：{_clip_ledger_item(episode)}")
    if any(term in episode for term in ["伏笔", "暗示", "未说", "隐瞒", "误会", "疑点"]):
        updated.setdefault("unpaid_foreshadowing", []).append(f"第{episode_index}集：{_clip_ledger_item(episode)}")
    if any(term in episode for term in ["选择", "决定", "承认", "背叛", "保护", "离开", "合作"]):
        updated.setdefault("character_state", []).append(f"第{episode_index}集：{_clip_ledger_item(episode)}")
    if any(term in episode for term in ["追杀", "幕后", "官", "压力", "风雪", "封路", "危险", "灭口"]):
        updated.setdefault("backstage_pressure", []).append(f"第{episode_index}集：{_clip_ledger_item(episode)}")
    if any(term in episode for term in ["真相", "摊牌", "公开", "证明", "解开", "恢复记忆"]):
        updated.setdefault("resolved_questions", []).append(f"第{episode_index}集：{_clip_ledger_item(episode)}")
    if any(term in episode for term in ["怀疑", "不知", "尚未", "谁", "为何", "仍然", "还没"]):
        updated.setdefault("unresolved_questions", []).append(f"第{episode_index}集：{_clip_ledger_item(episode)}")

    _update_anchor_reveal_status(updated.get("offstage_anchor_ledger") or [], episode_index, episode)
    _update_timeline_reveal_status(updated.get("world_timeline_ledger") or [], episode_index, episode)

    tail_start = max(1, expected - 5) if expected else 0
    if episode_index >= tail_start:
        for entry in updated.get("ending_role_ledger") or []:
            role = entry.get("role") or ""
            if role and role in episode:
                entry["last_seen_episode"] = episode_index
                if _role_landing_visible(episode, role):
                    entry["tail_landing"] = True

    caps = {
        "evidence_causality_ledger": 10,
        "unpaid_foreshadowing": 8,
        "evidence_flow": 5,
        "character_state": 5,
        "mainline_goal": 5,
        "backstage_pressure": 5,
        "resolved_questions": 5,
        "unresolved_questions": 5,
        "recent_episode_summaries": 4,
        "canon_local_additions": 6,
        "canon_conflict_warnings": 8,
        "required_progression_ledger": 12,
        "offstage_anchor_ledger": 8,
        "world_timeline_ledger": 8,
    }
    for key, cap in caps.items():
        if key in updated:
            updated[key] = updated[key][-cap:]
    return updated


def _canon_update_events(ledger, episode_index, episode, schedule):
    text = str(episode or "")
    if not text:
        return []
    expected = int((schedule or {}).get("episode_count") or 0)
    late_start = max(1, int(expected * 0.55)) if expected else 18
    tail_start = max(1, expected - 5) if expected else 25
    events = []
    foundation_markers = [
        "原来",
        "其实",
        "真正原因",
        "真实原因",
        "多年前",
        "十年前",
        "二十年前",
        "三十年前",
        "早在",
        "一直以来",
        "档案显示",
        "记录显示",
        "政府预案",
        "机构",
        "公司",
        "制造商",
        "父亲",
        "母亲",
        "女儿",
        "儿子",
        "妻子",
        "前妻",
        "旧案",
        "事故原因",
        "时间线",
    ]
    if not any(marker in text for marker in foundation_markers):
        return events
    canon_terms = _canon_terms_from_ledger(ledger)
    canon_supported = any(term and term in text for term in canon_terms)
    snippet = _clip_ledger_item(text, 90)
    if episode_index >= late_start and _has_unlocked_identity_or_kinship_change(text, canon_terms):
        events.append(
            {
                "kind": "conflict_warning",
                "text": f"第{episode_index}集后期新增疑似身份/亲属/机构地基事实：{snippet}",
            }
        )
        return events
    if episode_index >= tail_start and not canon_supported:
        events.append(
            {
                "kind": "conflict_warning",
                "text": f"第{episode_index}集尾声新增疑似地基事实，未见正典支撑：{snippet}",
            }
        )
    elif episode_index >= late_start and not canon_supported:
        events.append(
            {
                "kind": "conflict_warning",
                "text": f"第{episode_index}集后期新增疑似背景/时间线/关系事实：{snippet}",
            }
        )
    else:
        events.append(
            {
                "kind": "local_addition",
                "text": f"第{episode_index}集新增/显影事实：{snippet}",
            }
        )
    return events


def _has_unlocked_identity_or_kinship_change(text, canon_terms):
    text = str(text or "")
    kinship_patterns = [
        r"(原来|其实).{0,18}(是|曾是|一直是).{0,18}(父亲|母亲|儿子|女儿|妻子|丈夫|亲属|总指挥|负责人|制造者|创始人)",
        r"(父亲|母亲|儿子|女儿|妻子|丈夫).{0,18}(秘密|其实|原来|真正|一直)",
    ]
    if any(re.search(pattern, text) for pattern in kinship_patterns):
        kinship_terms = {"父亲", "母亲", "儿子", "女儿", "妻子", "丈夫", "亲属"}
        role_terms = {"总指挥", "负责人", "制造者", "创始人"}
        has_kinship = any(term in text for term in kinship_terms)
        needed = kinship_terms if has_kinship else role_terms
        return not any(term in canon_terms for term in needed)
    institution_patterns = [
        r"(政府预案|秘密预案|救援中心|制造商|公司|机构).{0,24}(秘密|真正|一直|多年前|掌控|设计)",
    ]
    if not any(re.search(pattern, text) for pattern in institution_patterns):
        return False
    support_terms = {"政府预案", "秘密预案", "制造商", "公司", "机构"}
    return not any(term in canon_terms for term in support_terms)


def _batch_canon_gate_reasons(episodes, batch_indices, ledger, schedule):
    reasons = []
    probe = {key: _copy_ledger_value(value) for key, value in (ledger or {}).items()}
    for episode_index in batch_indices:
        episode = _clean_episode_artifacts(_ensure_episode_heading(episode_index, episodes.get(episode_index, "")))
        events = _canon_update_events(probe, episode_index, episode, schedule)
        for event in events:
            if event.get("kind") == "conflict_warning":
                reasons.append(
                    f"batch_late_foundation_fact_risk:{episode_index}:{_clip_ledger_item(event.get('text'), 54)}"
                )
        for event in events:
            if event.get("kind") == "local_addition":
                probe.setdefault("canon_local_additions", []).append(event.get("text"))
    return reasons[:4]


def _merge_reasons(current, additions):
    merged = list(current or [])
    for reason in additions or []:
        if reason not in merged:
            merged.append(reason)
    return merged


def _copy_ledger_value(value):
    if isinstance(value, list):
        copied = []
        for item in value:
            if isinstance(item, dict):
                copied.append({key: _copy_ledger_value(inner) for key, inner in item.items()})
            elif isinstance(item, list):
                copied.append(list(item))
            else:
                copied.append(item)
        return copied
    if isinstance(value, dict):
        return {key: _copy_ledger_value(inner) for key, inner in value.items()}
    return value


def _evidence_causality_events(ledger, episode_index, episode, plan_body):
    text = f"{plan_body}\n{episode}"
    evidence_terms = ["证据", "线索", "信", "书信", "密信", "文书", "账册", "印鉴", "钥匙", "血迹", "痕迹"]
    if not any(term in text for term in evidence_terms):
        return []
    damage_terms = ["污染", "墨", "烧", "毁", "损", "湿", "丢", "遗失", "打翻", "撕", "碎", "掉包", "伪造"]
    reveal_terms = ["揭开", "揭示", "证明", "指认", "反转", "真相", "摊牌", "公开"]
    has_damage = any(term in text for term in damage_terms)
    has_reveal = any(term in text for term in reveal_terms)
    if not has_damage and not has_reveal:
        return []
    prior_flow = ledger.get("evidence_flow") or []
    prior_events = [event for event in ledger.get("evidence_causality_ledger") or [] if event.get("episode", 0) < episode_index]
    local_precursor = any(term in plan_body for term in ["前置", "铺垫", "已埋", "暗示", "伏笔", "来源", "位置"])
    event = {
        "episode": episode_index,
        "kind": "损毁/掉包" if has_damage else "揭示/反转",
        "event": _clip_ledger_item(_sentence_with_terms(text, evidence_terms + damage_terms + reveal_terms), 68),
        "has_precursor": bool(prior_flow or prior_events or local_precursor),
    }
    return [event]


def _sentence_with_terms(text, terms):
    for sentence in re.split(r"[。！？!?；;\n]", str(text)):
        if any(term in sentence for term in terms):
            return sentence.strip()
    return str(text).strip()


def _role_landing_visible(episode, role):
    closure_terms = [
        "选择",
        "决定",
        "承担",
        "代价",
        "告别",
        "留下",
        "离开",
        "放下",
        "道歉",
        "原谅",
        "偿还",
        "赎",
        "守",
        "归",
        "判",
        "葬",
        "笑",
        "哭",
    ]
    for match in re.finditer(re.escape(role), episode):
        window = episode[max(0, match.start() - 80) : match.end() + 120]
        if any(term in window for term in closure_terms):
            return True
    return False


def _clip_ledger_item(text, limit=38):
    clean = re.sub(r"\s+", "", str(text))
    if len(clean) <= limit:
        return clean
    return clean[:limit] + "..."


def _episode_batch_token_cap(batch_indices, expected_episodes, schedule):
    if batch_indices and batch_indices[-1] >= expected_episodes:
        return schedule.get("final_episode_batch_max_tokens") or schedule["episode_batch_max_tokens"]
    return schedule["episode_batch_max_tokens"]


def _header_required_surface_repair_prompt(case, locked_state, header, reasons, schedule):
    required = "、".join(case.required_elements) or "无额外必备元素"
    episode_count = schedule.get("episode_count") or 10
    return (
        f"请只保守重写这个{episode_count}集短剧的头部信息，不要写分集剧情正文。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"修复原因：{reasons}\n"
        f"必备元素：{required}\n"
        "只输出四个部分：标题、具体主题、人物表、故事大纲。\n"
        "保留原来的主线、人物和结局承诺，只把遗漏或不够显性的必备元素自然嵌入具体主题、人物表或故事大纲。"
        "每个必备元素的原词至少出现一次；不要写任务清单、原词清单或完成说明。\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n\n"
        "当前头部信息：\n"
        f"{header}\n"
    )


def _accept_header_surface_repair(current, candidate, case):
    if not candidate.strip():
        return False
    if "分集剧情" in candidate:
        return False
    for heading in ["标题", "具体主题", "人物表", "故事大纲"]:
        if heading not in candidate:
            return False
    if _required_header_visibility_reasons(candidate, case):
        return False
    current_zh = _zh_char_count(current)
    candidate_zh = _zh_char_count(candidate)
    return candidate_zh >= max(120, int(current_zh * 0.65))


def _repair_prompt(case, locked_state, draft, reasons, schedule):
    return (
        "请保守修复下面剧本，只输出修复后的最终稿。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"修复原因：{reasons}\n"
        f"{_episode_draft_guidance(case)}\n"
        "只修硬约束、缺失必备元素、明显格式问题、过薄分集或偏离锁定状态的问题。"
        "若修复原因包含 episode_plan_drift，按锁定状态的第N集锚点修正对应分集，不合并、不换序。"
        "若修复原因包含 ending_maybe_truncated，只补全最后一集的结果、人物落点和责任/关系/规则收束，不重写前文。"
        "保留锁定人物、主线因果、关键转折、规则/道具来源和结局承诺。"
        "如果补写人物转变，只补触发物、犹豫代价和具体行动，不改剧情方向。"
        "如果补写规则、道具或外部能力，只补来源、边界、失败风险和回收，不新增复杂谜题。"
        "不要添加元说明。\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n\n"
        "待修复稿：\n"
        f"{draft}\n"
    )


def _ending_tail_repair_prompt(case, locked_state, draft, schedule):
    expected = schedule.get("episode_count") or 10
    final_episode = _extract_episode_text(_episode_segment(draft), expected) or _episode_bodies(_episode_segment(draft))[-1][1]
    return (
        f"请只补全并输出完整的第{expected}集正文，不要输出标题、人物表、故事大纲或其他集。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"第{expected}集必须承接原文已有动作，不重启剧情，不新增主线，不改人物动机。"
        "只把未完成的最后动作、人物情感落点、责任/关系/规则变化补完整。"
        "必须以完整句末标点结束。\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n\n"
        "当前最后一集文本：\n"
        f"{final_episode}\n"
        f"输出格式：\n第{expected}集：...\n"
    )


def _final_state_tail_repair_prompt(case, locked_state, draft, reasons, schedule):
    expected = schedule.get("episode_count") or 10
    final_episode = _extract_episode_text(_episode_segment(draft), expected) or _episode_bodies(_episode_segment(draft))[-1][1]
    final_state_entries = _role_final_state_entries_from_locked_material(
        locked_state,
        _header_segment(draft),
        _stable_character_names_from_material(locked_state, _header_segment(draft)),
    )
    return (
        f"请只保守重写第{expected}集正文，不要输出标题、人物表、故事大纲、其他集或解释。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"修复原因：{reasons}\n"
        "目标是对齐头部/锁定状态已经承诺的角色最终状态，不新增主线，不改变前文已发生事件。"
        "如果某角色已承诺死亡/牺牲，结尾只能以遗体、名单、悼念、责任承担、继承其选择等方式回收，"
        "不得让该角色在第30集活着行动、说话、拉人、撤离或重新参与冲突。"
        "如果某角色已承诺幸存/离开，结尾不得临时写死；只能补足撤离、告别、承担后果或关系落点。"
        "必须保留第30集原有终局目标、人物选择和收束方向，并以完整句末标点结束。\n"
        "角色最终状态承诺：\n"
        f"{final_state_entries}\n\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n\n"
        f"当前第{expected}集文本：\n"
        f"{final_episode}\n"
        f"输出格式：\n第{expected}集：...\n"
    )


def _targeted_episode_repair_prompt(case, locked_state, draft, episode_index, reasons, schedule):
    current_episode = _extract_episode_text(_episode_segment(draft), episode_index)
    prev_episode = _extract_episode_text(_episode_segment(draft), episode_index - 1) if episode_index > 1 else ""
    next_episode = _extract_episode_text(_episode_segment(draft), episode_index + 1)
    prev_summary = _episode_memory(episode_index - 1, prev_episode) if prev_episode else "无"
    next_summary = _episode_memory(episode_index + 1, next_episode) if next_episode else "无"
    lower, upper = _episode_length_bounds(case)
    length_line = ""
    if lower or upper:
        length_line = f"本集正文目标中文字符约{lower or '不限'}-{upper or '不限'}，优先完整，不要写成提纲。\n"
    return (
        f"请只保守重写最终剧本的第{episode_index}集正文，不要输出其他集、人物表、故事大纲、锁定状态或解释。\n"
        f"第一行必须就是“第{episode_index}集：...”，在分集标题前不能有任何字。"
        "禁止输出“好的、首先、需要、用户要求、分析、思路、计划、下面是”等说明性前言。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"修复原因：{reasons}\n"
        f"{length_line}"
        "行首只能出现一个分集标题：第N集：标题或正文；正文中如需提到其他集，只能在句中提，不得另起行写成标题。"
        "必须保留本集原有核心事件、线索、人物选择和后果，只补全被截断的对白/动作，"
        "删除“本集选择、下一集推进、后续推进、[第N集完]”等元说明。"
        "正文要自然承接前一集，并为后一集留下剧情推进，但不要写分析标签。"
        "必须以完整中文句子结束。\n"
        f"前一集摘要：{prev_summary}\n"
        f"后一集摘要：{next_summary}\n"
        "已锁定故事状态：\n"
        f"{locked_state}\n\n"
        f"当前第{episode_index}集：\n"
        f"{current_episode}\n"
        f"输出格式：\n第{episode_index}集：...\n"
    )


def _tail_micro_repair_prompt(case, locked_state, episode_index, episode, schedule, plan_body=""):
    tail = re.sub(r"\s+", " ", str(episode or "")).strip()[-900:]
    plan_line = f"本集原计划：{plan_body}\n" if plan_body else ""
    return (
        f"请只补全第{episode_index}集末尾被截断的最后1-3句。\n"
        "不要重写本集，不要输出分集标题，不要输出解释、分析、计划、人物表或故事大纲。"
        "输出必须能直接接在当前结尾之后；如果当前结尾停在半个词或半句话，"
        "请从缺失的后半句直接续上。最终必须以完整中文句末标点结束。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"{plan_line}"
        "已锁定故事状态（只继承，不要原样输出）：\n"
        f"{locked_state}\n\n"
        f"当前第{episode_index}集末尾片段：\n{tail}\n"
        "只输出补全文字："
    )


def _parse_tagged_items(text, tag):
    items = []
    pattern = re.compile(rf"\[{tag}:([^\]]+)\]\s*(.*?)\s*\[/{tag}\]", flags=re.S)
    for match in pattern.finditer(text):
        item_id = match.group(1).strip()
        body = match.group(2).strip()
        if body:
            items.append({"id": item_id, "text": body})
    if items:
        return items

    inner = _extract_tag(text, f"{tag}S") or text
    anchor = "主冲突" if tag == "OUTLINE" else "人物表"
    chunks = re.split(rf"\n\s*(?={anchor}[:：])", inner)
    for idx, chunk in enumerate(chunks, start=1):
        chunk = chunk.strip()
        if anchor in chunk:
            items.append({"id": f"chunk_{idx}", "text": chunk})
    return items


def _parse_single_tag(text, tag):
    items = _parse_tagged_items(text, tag)
    if items:
        return items[0]["text"]
    return _extract_tag(text, tag)


def _score_outline(text, case, schedule):
    score = 0.0
    reasons = []
    sections = [
        ("主冲突",),
        ("人物需求",),
        ("分集因果链", "十集因果链"),
        ("关键转折",),
        ("必备元素嵌入",),
        ("规则道具承诺",),
        ("结局承诺",),
        ("风险点",),
    ]
    for section_options in sections:
        section = section_options[0]
        if any(option in text for option in section_options):
            score += 3.0
            reasons.append(f"has:{section}")
        else:
            score -= 3.0
            reasons.append(f"missing:{section}")

    for item in case.required_elements:
        if _required_satisfied(text, item):
            score += 1.5
            reasons.append(f"required:{item}")
        else:
            score -= 1.5
            reasons.append(f"missing_required:{item}")

    episode_hits = _episode_index_hits(text)
    if schedule.get("episode_count") and episode_hits >= min(6, schedule["episode_count"]):
        score += 5.0
        reasons.append("outline_has_serial_chain")
    else:
        score -= 4.0
        reasons.append("outline_serial_chain_thin")

    causal_terms = ["压力", "选择", "后果", "升级", "反转", "承担", "误读", "边界", "代价", "修复"]
    causal_hits = sum(1 for term in causal_terms if term in text)
    score += min(8.0, causal_hits * 0.9)

    if any(term in text for term in ["突然", "巧合", "直接解决", "万能", "一切都是"]):
        score -= 5.0
        reasons.append("outline_abrupt_or_convenient")
    if len(text) < 260:
        score -= 5.0
        reasons.append("outline_too_thin_for_pruning")
    if len(text) > 1800:
        score -= 3.0
        reasons.append("outline_too_expansive_for_pruning")

    risk_score, risk_reasons = _score_risk_fit(text, schedule)
    score += risk_score
    reasons.extend(risk_reasons)
    return score, reasons[:18]


def _score_story_state(text, case, schedule):
    score = 0.0
    reasons = []
    sections = [
        "人物表",
        "正典世界观账本",
        "正典时间线账本",
        "正典人物事实账本",
        "正典关系账本",
        "幕后轴心人物账本",
        "世界前史时间线账本",
        "关系动机表",
        "修订大纲",
        "转折账本",
        "证据规则道具账本",
        "硬约束义务账本",
        "证据因果义务账本",
        "尾声角色归宿义务",
        "分集信息量计划",
        "缺口修复记录",
    ]
    for section in sections:
        if section in text:
            score += 4.0
            reasons.append(f"has:{section}")
        else:
            score -= 4.0
            reasons.append(f"missing:{section}")

    character_score, character_reasons = _score_character_table(text)
    score += character_score
    reasons.extend(character_reasons)

    anchor_score, anchor_reasons = _score_offstage_anchor_state(text)
    score += anchor_score
    reasons.extend(anchor_reasons)

    canon_score, canon_reasons = _score_canon_state(text)
    score += canon_score
    reasons.extend(canon_reasons)

    turn_score, turn_reasons = _score_turn_commitment_ledger(text, schedule)
    score += turn_score
    reasons.extend(turn_reasons)

    episode_score, episode_reasons = _score_episode_information_plan(text, schedule)
    score += episode_score
    reasons.extend(episode_reasons)

    for item in case.required_elements:
        if _required_satisfied(text, item):
            score += 1.0
            reasons.append(f"required:{item}")
        else:
            score -= 2.0
            reasons.append(f"missing_required:{item}")

    if any(term in text for term in ["新增", "合并", "删除", "缺失角色", "角色重复", "动机缺口", "逻辑缺口"]):
        score += 4.0
        reasons.append("state_iterates_roles_and_outline")
    else:
        score -= 2.0
        reasons.append("state_iteration_trace_thin")

    risk_score, risk_reasons = _score_risk_fit(text, schedule)
    score += risk_score
    reasons.extend(risk_reasons)
    return score, reasons[:24]


def _score_character_table(text):
    score = 0.0
    reasons = []
    terms = [
        "身份",
        "关系",
        "外在目标",
        "内在",
        "欲望",
        "恐惧",
        "秘密",
        "误解",
        "性格",
        "矛盾",
        "转变",
        "触发",
        "代价",
        "选择",
    ]
    hits = sum(1 for term in terms if term in text)
    score += min(14.0, hits * 1.1)
    if hits >= 9:
        reasons.append("character_table_multidimensional")
    else:
        reasons.append("character_table_thin")
        score -= 5.0

    role_markers = len(re.findall(r"(?:^|\n)\s*(?:[-*]\s*)?[\u4e00-\u9fffA-Za-z0-9]{1,8}\s*[：:]", text))
    if role_markers >= 3:
        score += 4.0
        reasons.append("character_table_has_multiple_roles")
    elif role_markers:
        score -= 2.0
        reasons.append("character_table_too_few_roles")

    if any(term in text for term in ["一句", "普通人", "配角", "工具人"]):
        score -= 3.0
        reasons.append("character_table_flat_role_risk")
    return score, reasons


def _score_offstage_anchor_state(text):
    score = 0.0
    reasons = []
    anchor_section = _section_between(text, "幕后轴心人物账本", "世界前史时间线账本")
    timeline_section = _section_between(text, "世界前史时间线账本", "关系动机表")

    if anchor_section:
        anchor_terms = ["出场状态", "固定事实", "关系", "影响通道", "揭示", "边界", "回收"]
        hits = sum(1 for term in anchor_terms if term in anchor_section)
        score += min(10.0, hits * 1.4)
        if hits >= 5:
            reasons.append("offstage_anchor_has_status_fact_channel")
        else:
            score -= 4.0
            reasons.append("offstage_anchor_understructured")
    else:
        score -= 7.0
        reasons.append("offstage_anchor_missing")

    if timeline_section:
        timeline_terms = ["时间", "阶段", "已知事实", "误解", "真相", "显影", "第"]
        hits = sum(1 for term in timeline_terms if term in timeline_section)
        score += min(10.0, hits * 1.4)
        if hits >= 5:
            reasons.append("world_timeline_has_fact_misread_reveal")
        else:
            score -= 4.0
            reasons.append("world_timeline_understructured")
    else:
        score -= 7.0
        reasons.append("world_timeline_missing")

    if any(term in f"{anchor_section}\n{timeline_section}" for term in ["随剧情需要", "临时", "待定", "后续再定"]):
        score -= 6.0
        reasons.append("anchor_or_timeline_allows_drift")
    return score, reasons


def _score_canon_state(text):
    score = 0.0
    reasons = []
    sections = [
        ("正典世界观账本", "正典时间线账本", ["固定事实", "边界", "规则", "范围"]),
        ("正典时间线账本", "正典人物事实账本", ["时间", "阶段", "固定事实", "不可改写"]),
        ("正典人物事实账本", "正典关系账本", ["人物", "固定事实", "动机", "不可改写"]),
        ("正典关系账本", "幕后轴心人物账本", ["关系", "双方", "旧账", "不可改写"]),
    ]
    for start, end, terms in sections:
        section = _section_between(text, start, end)
        if not section:
            score -= 6.0
            reasons.append(f"canon_section_missing:{start}")
            continue
        hits = sum(1 for term in terms if term in section)
        score += min(8.0, hits * 1.8)
        if hits >= 3:
            reasons.append(f"canon_section_structured:{start}")
        else:
            score -= 3.0
            reasons.append(f"canon_section_understructured:{start}")
        if any(term in section for term in ["随剧情需要", "临时", "待定", "后续再定", "可随时调整"]):
            score -= 6.0
            reasons.append(f"canon_section_allows_drift:{start}")
    return score, reasons


def _score_turn_commitment_ledger(text, schedule):
    score = 0.0
    reasons = []
    if "转折账本" not in text:
        return -5.0, ["turn_ledger_missing"]
    anchor_terms = ["前置", "信号", "伏笔", "观察", "犹豫", "代价", "后果", "行动"]
    hits = sum(1 for term in anchor_terms if term in text)
    score += min(9.0, hits * 1.2)
    if hits >= 5:
        reasons.append("turn_ledger_has_commitments")
    else:
        score -= 4.0
        reasons.append("turn_ledger_thin")
    transition_terms = ["坦白", "揭示", "转向", "选择", "修正", "和解", "承担"]
    if any(term in text for term in transition_terms):
        score += 2.0
        reasons.append("turn_ledger_targets_late_turns")
    if any(risk in schedule["risks"] for risk in ["professional_rule", "special_rule_payoff", "automation_or_delegation", "external_evidence"]):
        rule_terms = ["规则", "边界", "例外", "限制", "授权", "流程", "制度"]
        if sum(1 for term in rule_terms if term in text) >= 2:
            score += 3.0
            reasons.append("turn_ledger_rule_boundary")
        else:
            score -= 2.0
            reasons.append("turn_ledger_rule_boundary_thin")
    if any(term in text for term in ["突然", "直接", "立刻坦白", "忽然理解"]):
        score -= 3.0
        reasons.append("turn_ledger_abrupt_risk")
    return score, reasons


def _score_episode_information_plan(text, schedule):
    expected = schedule.get("episode_count")
    if not expected:
        return 0.0, []
    reasons = []
    hits = _episode_index_hits(text)
    score = 0.0
    if hits >= expected:
        score += 8.0
        reasons.append("episode_plan_all_episodes")
    elif hits >= max(1, expected // 2):
        score += 2.0
        reasons.append("episode_plan_partial")
    else:
        score -= 6.0
        reasons.append("episode_plan_too_sparse")

    density_terms = ["行动", "场面", "冲突", "选择", "新信息", "后果", "推进", "钩子"]
    density_hits = sum(1 for term in density_terms if term in text)
    if density_hits >= 5:
        score += 5.0
        reasons.append("episode_plan_has_event_density_contract")
    else:
        score -= 3.0
        reasons.append("episode_plan_density_thin")

    plan_section = _section_between(text, "分集信息量计划", "缺口修复记录")
    plan_bodies = _episode_bodies(plan_section)
    if plan_bodies:
        checkable = sum(1 for _idx, body in plan_bodies[:expected] if len(_alignment_anchor_units(body)) >= 3)
        if checkable >= max(1, int(expected * 0.7)):
            score += 4.0
            reasons.append("episode_plan_has_checkable_anchors")
        else:
            score -= 5.0
            reasons.append("episode_plan_anchors_too_abstract")
    return score, reasons


def _score_risk_fit(text, schedule):
    score = 0.0
    reasons = []
    risks = schedule["risks"]
    if "long_serial" in risks and all(term in text for term in ["后果", "推进"]):
        score += 2.0
        reasons.append("risk_fit_long_serial")
    if "single_scene_subtext" in risks:
        if any(term in text for term in ["时序", "动作", "沉默", "视线", "声音"]):
            score += 3.0
            reasons.append("risk_fit_single_space")
        if _has_negative_transfer(text, schedule):
            score -= 6.0
            reasons.append("negative_transfer_risk")
    if "social_misunderstanding" in risks and any(term in text for term in ["误读", "升级", "澄清", "道歉", "修复"]):
        score += 3.0
        reasons.append("risk_fit_social_ladder")
    if any(risk in risks for risk in ["external_evidence", "survival_pressure", "professional_rule", "special_rule_payoff", "automation_or_delegation"]):
        if any(term in text for term in ["来源", "边界", "限制", "失败风险", "授权", "代价"]):
            score += 3.0
            reasons.append("risk_fit_rule_or_evidence_boundary")
        else:
            score -= 3.0
            reasons.append("risk_fit_boundary_thin")
    return score, reasons


def _required_header_visibility_reasons(script_or_header, case):
    header = _header_segment(script_or_header)
    reasons = []
    for item in case.required_elements:
        if not _required_surface_visible(header, item):
            reasons.append(f"required_header_surface_missing:{item}")
    return reasons


def _required_surface_visible(text, item):
    item = str(item or "").strip()
    if not item:
        return True
    return item in str(text)


def _header_segment(text):
    marker = str(text).find("分集剧情")
    if marker >= 0:
        return str(text)[:marker]
    return str(text)


def _score_script_surface(script, case, schedule, locked_state=""):
    score = 0.0
    reasons = []
    for heading in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        if heading in script:
            score += 4.0
            reasons.append(f"has:{heading}")
        else:
            score -= 8.0
            reasons.append(f"missing:{heading}")
    for item in case.required_elements:
        if _required_satisfied(script, item):
            score += 2.0
            reasons.append(f"required:{item}")
        else:
            score -= 5.0
            reasons.append(f"missing_required:{item}")
    header_required_reasons = _required_header_visibility_reasons(script, case)
    if header_required_reasons:
        score -= 3.0 * len(header_required_reasons)
        reasons.extend(header_required_reasons)
    else:
        score += 3.0
        reasons.append("required_header_surface_ok")
    if _has_meta_tail(script):
        score -= 5.0
        reasons.append("has_meta_tail")
    if _has_negative_transfer(script, schedule):
        score -= 6.0
        reasons.append("negative_transfer_risk")
    if _has_special_capability_source_missing(script, schedule):
        score -= 4.0
        reasons.append("special_capability_source_missing")
    expected_episodes = schedule.get("episode_count")
    if expected_episodes:
        found = _episode_label_count(script)
        if found >= expected_episodes:
            score += 6.0
            reasons.append(f"episode_count_ok:{found}")
        else:
            score -= 10.0
            reasons.append(f"episode_count_short:{found}/{expected_episodes}")
        structure_reasons = _episode_structure_reasons(script, schedule)
        if structure_reasons:
            score -= 12.0 * len(structure_reasons)
            reasons.extend(structure_reasons)
        else:
            score += 5.0
            reasons.append("episode_structure_strict_ok")
    density_reasons = _episode_density_reasons(script, schedule)
    if density_reasons:
        score -= 5.0 * len(density_reasons)
        reasons.extend(density_reasons)
    else:
        score += 4.0
        reasons.append("episode_density_surface_ok")
    truncation_reasons = _episode_truncation_reasons(script, schedule)
    if truncation_reasons:
        score -= 12.0 * len(truncation_reasons)
        reasons.extend(truncation_reasons)
    elif expected_episodes:
        score += 5.0
        reasons.append("episode_tail_integrity_ok")
    plan_alignment_reasons = _episode_plan_alignment_reasons(script, locked_state, schedule)
    if plan_alignment_reasons:
        score -= 6.0 * len(plan_alignment_reasons)
        reasons.extend(plan_alignment_reasons)
    elif _has_episode_plan(locked_state):
        score += 4.0
        reasons.append("episode_plan_alignment_ok")
    alignment_reasons = _state_alignment_reasons(script, locked_state)
    if alignment_reasons:
        score -= 4.0 * len(alignment_reasons)
        reasons.extend(alignment_reasons)
    else:
        score += 3.0
        reasons.append("locked_state_alignment_ok")
    ending_reasons = _ending_closure_reasons(script, schedule)
    if ending_reasons:
        score -= 7.0 * len(ending_reasons)
        reasons.extend(ending_reasons)
    elif expected_episodes:
        score += 2.0
        reasons.append("ending_closure_surface_ok")
    final_state_reasons = _role_final_state_mismatch_reasons(script, locked_state, schedule)
    if final_state_reasons:
        score -= 10.0 * len(final_state_reasons)
        reasons.extend(final_state_reasons)
    elif _role_final_state_entries_from_locked_material(locked_state, _header_segment(script)):
        score += 3.0
        reasons.append("role_final_state_consistency_ok")
    progression_reasons = _required_progression_reasons(script, case, schedule)
    if progression_reasons:
        score -= 5.0 * len(progression_reasons)
        reasons.extend(progression_reasons)
    elif schedule.get("episode_count"):
        score += 3.0
        reasons.append("required_progression_surface_ok")
    return score, reasons


def _needs_repair(script, case, schedule, locked_state=""):
    reasons = []
    for heading in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        if heading not in script:
            reasons.append(f"missing_heading:{heading}")
    for item in case.required_elements:
        if not _required_satisfied(script, item):
            reasons.append(f"missing_required:{item}")
    reasons.extend(_required_header_visibility_reasons(script, case))
    lower, upper = _length_bounds(case)
    zh_chars = _zh_char_count(script)
    if lower and zh_chars < lower:
        reasons.append(f"too_short:{zh_chars}")
    if upper and zh_chars > upper + 60:
        reasons.append(f"too_long:{zh_chars}")
    if _has_meta_tail(script):
        reasons.append("meta_tail")
    if _has_negative_transfer(script, schedule):
        reasons.append("negative_transfer_risk")
    if _has_special_capability_source_missing(script, schedule):
        reasons.append("special_capability_source_missing")
    expected_episodes = schedule.get("episode_count")
    if expected_episodes:
        found = _episode_label_count(script)
        if found < expected_episodes:
            reasons.append(f"episode_count_short:{found}/{expected_episodes}")
        reasons.extend(_episode_structure_reasons(script, schedule))
    reasons.extend(_episode_density_reasons(script, schedule))
    reasons.extend(_episode_truncation_reasons(script, schedule))
    reasons.extend(_episode_plan_alignment_reasons(script, locked_state, schedule))
    reasons.extend(_state_alignment_reasons(script, locked_state))
    reasons.extend(_ending_closure_reasons(script, schedule))
    reasons.extend(_role_final_state_mismatch_reasons(script, locked_state, schedule))
    reasons.extend(_required_progression_reasons(script, case, schedule))
    return bool(reasons), reasons


def _repair_decision(script, case, schedule, locked_state=""):
    _needs, reasons = _needs_repair(script, case, schedule, locked_state)
    hard_reasons = []
    soft_reasons = []
    for reason in reasons:
        if (
            reason.startswith("missing_required:")
            or reason.startswith("required_header_surface_missing:")
            or reason.startswith("episode_density_thin:")
            or reason.startswith("required_progression_underdistributed:")
        ):
            soft_reasons.append(reason)
        else:
            hard_reasons.append(reason)
    return {
        "repair": bool(hard_reasons),
        "hard_reasons": hard_reasons,
        "soft_reasons": soft_reasons,
    }


def _accept_repair(current, candidate, case, schedule, locked_state=""):
    if not candidate.strip():
        return False
    return _hard_constraint_badness(candidate, case, schedule, locked_state) <= _hard_constraint_badness(
        current,
        case,
        schedule,
        locked_state,
    )


def _accept_ending_tail_repair(current, candidate, case, schedule, locked_state=""):
    if not candidate.strip():
        return False
    if _ending_closure_reasons(candidate, schedule):
        return False
    expected = schedule.get("episode_count")
    if expected and _episode_label_count(candidate) < expected:
        return False
    return _hard_constraint_badness(candidate, case, schedule, locked_state) <= _hard_constraint_badness(
        current,
        case,
        schedule,
        locked_state,
    )


def _accept_final_state_tail_repair(current, candidate, case, schedule, locked_state=""):
    if not candidate.strip():
        return False
    if _role_final_state_mismatch_reasons(candidate, locked_state, schedule):
        return False
    if _ending_closure_reasons(candidate, schedule):
        return False
    expected = schedule.get("episode_count")
    if expected and _episode_label_count(candidate) < expected:
        return False
    return _hard_constraint_badness(candidate, case, schedule, locked_state) <= _hard_constraint_badness(
        current,
        case,
        schedule,
        locked_state,
    )


def _hard_constraint_badness(script, case, schedule, locked_state=""):
    badness = 0
    for heading in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        if heading not in script:
            badness += 200
    lower, upper = _length_bounds(case)
    zh_chars = _zh_char_count(script)
    if lower and zh_chars < lower:
        badness += lower - zh_chars
    if upper and zh_chars > upper + 60:
        badness += zh_chars - upper
    if _has_meta_tail(script):
        badness += 120
    if _has_negative_transfer(script, schedule):
        badness += 160
    if _has_special_capability_source_missing(script, schedule):
        badness += 160
    expected_episodes = schedule.get("episode_count")
    if expected_episodes:
        found = _episode_label_count(script)
        badness += max(0, expected_episodes - found) * 180
    badness += len(_episode_structure_reasons(script, schedule)) * 260
    badness += len(_episode_density_reasons(script, schedule)) * 80
    badness += len(_episode_truncation_reasons(script, schedule)) * 260
    badness += len(_episode_plan_alignment_reasons(script, locked_state, schedule)) * 100
    badness += len(_state_alignment_reasons(script, locked_state)) * 80
    badness += len(_ending_closure_reasons(script, schedule)) * 160
    badness += len(_role_final_state_mismatch_reasons(script, locked_state, schedule)) * 260
    badness += len(_required_progression_reasons(script, case, schedule)) * 90
    return badness


def _episode_density_reasons(script, schedule):
    expected = schedule.get("episode_count")
    if not expected:
        return []
    segment = _episode_segment(script)
    bodies = _episode_bodies(segment)
    if len(bodies) < expected:
        return []
    thin = []
    density_terms = ["但", "却", "发现", "选择", "决定", "承认", "质疑", "后果", "因此", "只好", "转而"]
    for idx, body in bodies[:expected]:
        zh_chars = _zh_char_count(body)
        density_hits = sum(1 for term in density_terms if term in body)
        if zh_chars < 45 or density_hits < 1:
            thin.append(idx)
    if thin:
        return [f"episode_density_thin:{','.join(str(idx) for idx in thin[:5])}"]
    return []


def _episode_truncation_reasons(script, schedule):
    expected = schedule.get("episode_count")
    if not expected:
        return []
    bodies = _episode_bodies(_episode_segment(script))
    if len(bodies) < expected:
        return []
    truncated = []
    for idx, body in bodies[:expected]:
        cleaned = _clean_episode_artifacts(_ensure_episode_heading(idx, body))
        if _episode_tail_incomplete(cleaned, schedule):
            truncated.append(idx)
    if truncated:
        return [f"episode_maybe_truncated:{','.join(str(idx) for idx in truncated[:6])}"]
    return []


def _ending_closure_reasons(script, schedule):
    expected = schedule.get("episode_count")
    if not expected:
        return []
    bodies = dict(_episode_bodies(_episode_segment(script)))
    final_body = bodies.get(expected, "").strip()
    if not final_body:
        return []
    tail = re.sub(r"[\s`*_#>]+$", "", final_body)
    if not tail:
        return []
    if _episode_tail_incomplete(final_body, schedule):
        return ["ending_maybe_truncated"]
    return []


def _episode_structure_reasons(script, schedule):
    expected = schedule.get("episode_count")
    if not expected:
        return []
    labels = [idx for idx, _body in _episode_bodies(_episode_segment(script))]
    if not labels:
        return [f"episode_structure_missing_all:{expected}"]
    wanted = list(range(1, expected + 1))
    reasons = []
    if labels[:expected] != wanted:
        missing = [idx for idx in wanted if idx not in labels]
        duplicates = sorted({idx for idx in labels if labels.count(idx) > 1})
        if missing:
            reasons.append(f"episode_structure_missing:{','.join(str(idx) for idx in missing[:6])}")
        if duplicates:
            reasons.append(f"episode_structure_duplicate:{','.join(str(idx) for idx in duplicates[:6])}")
        if not missing and not duplicates:
            reasons.append("episode_structure_out_of_order")
    extras = [idx for idx in labels if idx < 1 or idx > expected]
    if extras:
        reasons.append(f"episode_structure_extra:{','.join(str(idx) for idx in extras[:6])}")
    return reasons[:3]


def _has_complete_episode_tail(tail):
    return bool(re.search(r"[。！？!?…）」』”’）】\]\}]$", str(tail).strip()))


def _episode_tail_incomplete(episode, schedule=None):
    cleaned = str(episode or "").strip()
    if not cleaned:
        return False
    tail = _episode_completion_tail(cleaned)
    if not tail:
        return False
    if _has_complete_episode_tail(tail):
        return False
    if _literal_tail_cutoff(tail):
        return True
    zh_chars = _zh_char_count(cleaned)
    min_zh = int((schedule or {}).get("batch_min_episode_zh_chars") or 260)
    semantic_min = int((schedule or {}).get("semantic_closure_min_zh_chars") or min_zh)
    hard_unfinished = (
        "（",
        "(",
        "《",
        "“",
        "‘",
        "「",
        "『",
        "【",
        "[",
        "：",
        ":",
        "，",
        ",",
        "、",
        "——",
        "-",
    )
    if tail.endswith(hard_unfinished):
        return True
    if _tail_final_clause_incomplete(tail):
        return True
    if _tail_has_open_clause(tail):
        return True
    if _tail_has_scene_setup_without_outcome(tail):
        return True
    if _tail_has_bare_cutoff(tail):
        return True
    if re.search(r"(他|她|它|我|你|他们|她们|我们|但|却|把|被|向|对|在|从|将|说|问|看|拿|走|推|把)$", tail):
        return True
    if zh_chars < max(240, semantic_min) and not _tail_has_closure_marker(tail):
        return True
    return False


def _tail_has_open_clause(tail):
    tail = str(tail or "").strip()
    if not tail:
        return False
    if re.search(r"[：:][^。！？!?…）」』”’）】\]\}]{0,90}$", tail):
        return True
    if re.search(r"[“「『][^”」』]{0,90}$", tail):
        return True
    if _tail_has_closure_marker(tail):
        return False
    if re.search(r"(第[一二三四五六七八九十0-9]+[条款]|条款|名单|规则|契约|公约|表决|投票|宣读|读到)[^。！？!?…]{0,40}$", tail):
        return True
    if re.search(r"(平均|按照|由于|如果|除非|否则|但是|因为|所以|并且|以及|包括|不能即时满足)$", tail):
        return True
    return False


def _tail_final_clause_incomplete(tail):
    tail = str(tail or "").strip()
    if not tail or _has_complete_episode_tail(tail):
        return False
    final_clause = _tail_final_clause_fragment(tail)
    if not final_clause:
        return False
    if _final_clause_has_complete_predicate(final_clause):
        return False
    if re.search(r"[：:][^。！？!?…）」』”’）】\]\}]{0,90}$", final_clause):
        return True
    if re.search(r"[“「『][^”」』]{0,90}$", final_clause):
        return True
    if re.search(r"(他|她|它|我|你|他们|她们|我们|但|却|把|被|向|对|在|从|将|说|问|看|拿|走|推|拖|撞|摔|倒|砸)$", final_clause):
        return True
    if _final_clause_hangs_on_object_or_place(final_clause):
        return True
    return False


def _tail_final_clause_fragment(tail):
    tail = str(tail or "").strip()
    parts = re.split(r"[。！？!?…；;，,\n]+[”’」』）】\]\}]*\s*", tail)
    for part in reversed(parts):
        cleaned = part.strip().strip("“”‘’「」『』（）()[]【】 ")
        if cleaned:
            return cleaned
    return ""


def _final_clause_has_complete_predicate(fragment):
    fragment = str(fragment or "").strip()
    if not fragment:
        return False
    complete_endings = [
        "开始了",
        "结束了",
        "生效了",
        "完成了",
        "停下了",
        "离开了",
        "留下了",
        "回去了",
        "回来了",
        "沉默了",
        "天亮了",
        "雪停了",
        "继续了",
        "获救了",
        "活下来了",
        "变化开始了",
    ]
    if any(fragment.endswith(ending) for ending in complete_endings):
        return True
    return bool(re.search(r"(决定|答应|记下|写下|收起|放下|关上|合上|贴上|带回|撤回|报告|确认|宣布|通过)(?:了)?$", fragment))


def _final_clause_hangs_on_object_or_place(fragment):
    fragment = str(fragment or "").strip()
    if not fragment:
        return False
    if _zh_char_count(fragment) > 28:
        return False
    place_or_object_tail = (
        r"(墙壁|墙面|地面|雪地|门口|门边|楼道|走廊|管道|管沟|井口|洞口|坑里|坑底|"
        r"车库|大堂|楼梯|通道|角落|缝隙|窗边|桌上|纸上|名单|合同|条款|记录|屏幕|"
        r"黑暗|风雪|冰面|水里|火光|手里|怀里|墙上|门上|地上|楼下|楼上)$"
    )
    action_or_perception = (
        r"(撞在|倒在|摔在|落在|掉进|冲进|跑进|走进|拖进|钻进|困在|卡在|停在|留在|"
        r"藏在|堵在|放在|贴在|写在|压在|砸在|甩到|拖到|送到|带到|递到|塞进|照进|"
        r"指向|看向|听见|发现|看到|望着|盯着|靠在|抵住|抱住|抓住|推开|拉开|拿起|举起)"
    )
    if re.search(action_or_perception, fragment) and re.search(place_or_object_tail, fragment):
        return True
    if re.search(r"(直接|突然|终于).{0,16}" + place_or_object_tail, fragment):
        return True
    return False


def _tail_has_scene_setup_without_outcome(tail):
    tail = str(tail or "").strip()
    if not tail:
        return False
    setup_patterns = [
        r"被.{0,16}叫出来[^。！？!?…]{0,24}$",
        r"(站在|坐在|蹲在|走到|来到|推开|拉开|拿起|举起|抬头看|回头看|转身看|盯着)[^。！？!?…]{0,24}$",
        r"(问|说|开口|喊|低声说|大声说)[^。！？!?…]{0,20}$",
    ]
    return any(re.search(pattern, tail) for pattern in setup_patterns)


def _tail_has_bare_cutoff(tail):
    tail = str(tail or "").strip()
    if not tail:
        return False
    if _literal_tail_cutoff(tail):
        return True
    if _tail_has_closure_marker(tail):
        return False
    fragments = re.split(r"[。！？!?；;，,\n]", tail)
    last = fragments[-1].strip().strip("”’」』）】]")
    if not last:
        return False
    if len(last) == 1 and last in "的了着过用向把被在从到将给对和与及并而或但却就都也还更再":
        return True
    if 1 < _zh_char_count(last) <= 4 and not re.search(r"(开始|结束|生效|完成|停下|离开|留下|回去|回来|沉默|天亮|雪停|继续)$", last):
        return True
    return False


def _literal_tail_cutoff(tail):
    tail = str(tail or "").strip().strip("`*_#> ")
    if not tail or _has_complete_episode_tail(tail):
        return False
    fragments = re.split(r"[。！？!?；;，,\n]+", tail)
    last = fragments[-1].strip().strip("“”‘’「」『』（）()[]【】 ")
    if not last:
        return False
    hard_suffixes = (
        "只有",
        "没有",
        "用",
        "把",
        "被",
        "向",
        "从",
        "在",
        "给",
        "对",
        "和",
        "与",
        "及",
        "并",
        "但",
        "却",
        "而",
        "或",
        "的",
        "了",
        "着",
        "过",
        "一床",
        "一张",
        "一个",
        "一道",
        "一只",
        "一封",
    )
    if last.endswith(hard_suffixes):
        return True
    zh = _zh_char_count(last)
    if 1 <= zh <= 4 and not re.search(r"(开始|结束|生效|完成|停下|离开|留下|回去|回来|沉默|天亮|雪停|继续|获救|活下)$", last):
        return True
    return False


def _tail_has_closure_marker(tail):
    tail = str(tail or "")
    closure_terms = [
        "决定",
        "答应",
        "签下",
        "写下",
        "贴上",
        "放下",
        "离开",
        "回到",
        "合上",
        "收起",
        "结束",
        "生效",
        "留下",
        "第二天",
        "当晚",
        "从此",
        "终于",
        "没有再",
        "继续",
    ]
    return any(term in tail for term in closure_terms)


def _episode_plan_alignment_reasons(script, locked_state, schedule):
    expected = schedule.get("episode_count")
    if not expected or not locked_state:
        return []
    plan_bodies = _episode_plan_bodies_from_state(locked_state)
    script_bodies = _episode_bodies(_episode_segment(script))
    if len(plan_bodies) < expected or len(script_bodies) < expected:
        return []

    script_by_index = {idx: body for idx, body in script_bodies}
    drift = []
    for idx, plan_body in plan_bodies[:expected]:
        script_body = script_by_index.get(idx, "")
        if not script_body:
            continue
        anchor_units = _alignment_anchor_units(plan_body)
        if len(anchor_units) < 3:
            continue
        anchor_terms = _alignment_terms(plan_body)
        if len(anchor_terms) < 3:
            continue
        script_terms = _alignment_terms(script_body)
        hits = anchor_terms & script_terms
        needed = 2 if len(anchor_terms) >= 8 else 1
        if len(hits) < needed:
            drift.append(idx)
    if drift:
        return [f"episode_plan_drift:{','.join(str(idx) for idx in drift[:5])}"]
    return []


def _has_episode_plan(locked_state):
    return bool(_episode_plan_bodies_from_state(locked_state))


def _episode_plan_bodies_from_state(locked_state):
    section = _section_between(locked_state, "分集信息量计划", "缺口修复记录")
    if not section:
        return []
    bodies = _episode_bodies(section)
    if bodies:
        return bodies
    return _numbered_plan_bodies(section)


def _numbered_plan_bodies(section):
    bodies = []
    for line in str(section).splitlines():
        match = re.match(
            r"\s*(?:[-*]\s*)?([0-9一二三四五六七八九十]+)[\.、)）]\s*(.+)$",
            line,
        )
        if not match:
            continue
        idx = _normalize_episode_number(match.group(1))
        body = match.group(2).strip()
        if idx > 0 and body:
            bodies.append((idx, body))
    return bodies


def _alignment_anchor_units(text):
    units = []
    for raw in re.split(r"[；;，,。.\n/、：:>\-=\(\)（）]+", text):
        unit = raw.strip()
        unit = re.sub(r"^第\s*[0-9一二三四五六七八九十]+\s*集", "", unit).strip()
        if not unit:
            continue
        if unit in _GENERIC_ALIGNMENT_TERMS:
            continue
        if _zh_char_count(unit) < 3 and len(unit) < 4:
            continue
        if not re.search(r"[\u4e00-\u9fffA-Za-z0-9]", unit):
            continue
        units.append(unit)
    return units


def _alignment_terms(text):
    terms = set()
    for segment in re.findall(r"[\u4e00-\u9fffA-Za-z0-9]+", text):
        if segment.isdigit():
            continue
        if re.fullmatch(r"第?[0-9一二三四五六七八九十]+集?", segment):
            continue
        if re.search(r"[\u4e00-\u9fff]", segment):
            for size in (2, 3, 4):
                for idx in range(0, max(0, len(segment) - size + 1)):
                    term = segment[idx : idx + size]
                    if term not in _GENERIC_ALIGNMENT_TERMS:
                        terms.add(term)
        elif len(segment) >= 2 and segment not in _GENERIC_ALIGNMENT_TERMS:
            terms.add(segment)
    return terms


_GENERIC_ALIGNMENT_TERMS = {
    "人物",
    "关系",
    "动机",
    "行动",
    "场面",
    "冲突",
    "选择",
    "新信",
    "信息",
    "新信息",
    "后果",
    "推进",
    "下一",
    "下集",
    "下一集",
    "钩子",
    "转折",
    "前置",
    "信号",
    "犹豫",
    "代价",
    "修正",
    "承接",
    "具体",
    "主要",
    "角色",
}


def _state_alignment_reasons(script, locked_state):
    if not locked_state:
        return []
    names = _character_names_from_state(locked_state)
    if len(names) < 3:
        return []
    hits = sum(1 for name in names if any(alias in script for alias in _character_name_aliases(name)))
    if hits < max(2, len(names) // 2):
        return [f"locked_state_character_drift:{hits}/{len(names)}"]
    return []


def _character_name_aliases(name):
    aliases = []
    raw = str(name or "").strip()
    normalized = _normalize_character_name(raw)
    for candidate in [raw, normalized, _strip_role_prefix_from_name(raw)]:
        candidate = str(candidate or "").strip()
        if candidate and candidate not in aliases:
            aliases.append(candidate)
    return aliases


def _character_names_from_state(state):
    section = _character_table_section(state) or _section_between(state, "人物表", "关系动机表") or state
    names = []
    for line in section.splitlines():
        name = _character_name_from_line(line)
        if name:
            names.append(name)
    deduped = []
    for name in names:
        if name not in deduped:
            deduped.append(name)
    return deduped[:8]


def _character_table_section(state):
    pattern = re.compile(
        r"(?:^|\n)\s*(?:#{1,6}\s*)?(?:\*\*)?人物表(?:\*\*)?[：:]?\s*"
        r"(.*?)"
        r"(?=(?:^|\n)\s*(?:#{1,6}\s*)?(?:\*\*)?"
        r"(?:关系动机表|修订大纲|故事大纲|转折账本|证据规则道具账本|分集信息量计划|缺口修复记录)"
        r"(?:\*\*)?[：:]?|$)",
        flags=re.S,
    )
    match = pattern.search(state)
    return match.group(1).strip() if match else ""


def _character_name_from_line(line):
    line = str(line).strip()
    if not line:
        return ""
    line = re.sub(r"^\s*#{1,6}\s*", "", line).strip()
    line = re.sub(r"^\s*(?:[-*+]\s+)", "", line).strip()
    line = re.sub(r"^\s*(?:[0-9]+|[一二三四五六七八九十]+)[\.、)）]\s*", "", line).strip()

    labeled = re.match(r"^(?:人物|角色)\s*[0-9一二三四五六七八九十]+[：:]\s*(.+)$", line)
    if labeled:
        return _normalize_character_name(labeled.group(1))

    bold = re.match(r"^\*\*\s*([^*\n：:]{1,30})\s*\*\*", line)
    if bold:
        return _normalize_character_name(bold.group(1))

    colon = re.match(r"^([^：:\n]{1,30})[：:]", line)
    if colon:
        return _normalize_character_name(colon.group(1))

    bare = re.match(
        r"^([\u4e00-\u9fffA-Za-z][\u4e00-\u9fffA-Za-z0-9·]{1,12}"
        r"(?:[（(][^）)]{1,20}[）)])?)$",
        line,
    )
    if bare:
        return _normalize_character_name(bare.group(1))
    return ""


def _normalize_character_name(raw):
    name = str(raw).strip().strip("*`[] ")
    name = re.sub(r"^(?:[0-9]+|[一二三四五六七八九十]+)[\.、)）]\s*", "", name).strip()
    name = re.sub(r"[（(].*?[）)]", "", name).strip()
    name = re.split(r"[=＝/；;，,\s]", name, maxsplit=1)[0].strip("：:-—")
    name = name.strip("*`[] ：:-—")
    name = _strip_role_prefix_from_name(name)
    if not _is_character_name_candidate(name):
        return ""
    return name


def _strip_role_prefix_from_name(name):
    raw = str(name).strip()
    if "·" in raw:
        parts = [part.strip() for part in raw.split("·") if part.strip()]
        if len(parts) >= 2 and _looks_like_role_prefix(parts[0]) and len(parts[-1]) >= 2:
            return parts[-1]
    for separator in ["-", "—"]:
        if separator in raw:
            left, right = [part.strip() for part in raw.split(separator, 1)]
            if _looks_like_role_prefix(left) and len(right) >= 2:
                return right
    return raw


def _looks_like_role_prefix(text):
    role_terms = [
        "捕头",
        "捕快",
        "文书",
        "富商",
        "老板",
        "老板娘",
        "掌柜",
        "巡铺",
        "驿丞",
        "护卫",
        "第三方",
        "信使",
        "客人",
        "住客",
        "官",
        "商",
        "徒",
        "女",
        "男",
    ]
    return any(term in str(text) for term in role_terms)


def _is_character_name_candidate(name):
    if not name:
        return False
    if name in _CHARACTER_FIELD_LABELS:
        return False
    if re.fullmatch(r"第?[0-9一二三四五六七八九十]+集?", name):
        return False
    if len(name) < 2 or len(name) > 12:
        return False
    if not re.search(r"[\u4e00-\u9fffA-Za-z]", name):
        return False
    return True


_CHARACTER_FIELD_LABELS = {
    "人物",
    "角色",
    "人物表",
    "主要人物",
    "身份",
    "职业",
    "关系",
    "与他人关系",
    "身份与关系",
    "目标",
    "外在目标",
    "动机",
    "内在",
    "内在欲望",
    "内在恐惧",
    "内在欲望或恐惧",
    "欲望",
    "恐惧",
    "秘密",
    "误解",
    "隐瞒",
    "隐瞒或误解",
    "性格",
    "性格矛盾",
    "预期转变",
    "转变",
    "转变触发",
    "触发",
    "代价",
    "选择",
    "功能",
    "功能原因",
    "姓名",
    "关系动机表",
    "修订大纲",
    "故事大纲",
    "转折账本",
    "证据规则道具账本",
    "分集信息量计划",
    "缺口修复记录",
}


def _risk_route_guidance(risks):
    guidance = ["通用质量门：人物动机、关系代价、转变凭证、规则来源不能缺席"]
    if "long_serial" in risks:
        guidance.append("长剧本要有集间因果递进：每集带来新压力、新信息或新选择")
    if any(risk in risks for risk in ["external_evidence", "survival_pressure", "professional_rule"]):
        guidance.append("外部证据、专业流程或生存压力可以进入核心因果，但必须前置来源和限制")
    else:
        guidance.append("不需要外部证据的题目，禁止把调查捷径或权限突破当核心解法")
    if "single_scene_subtext" in risks:
        guidance.append("固定空间用物件、沉默、视线、声音和动作时序推进，不靠外部调查")
    if "social_misunderstanding" in risks:
        guidance.append("误会按触发-误读-升级-澄清-规则更新推进")
    if "special_rule_payoff" in risks:
        guidance.append("特殊规则要有边界、代价和回收")
    if "automation_or_delegation" in risks:
        guidance.append("外部代理或委托动作要有授权边界、误读链条和最终责任归属")
    return "；".join(guidance)


def _state_draft_guidance(case):
    count = _episode_count(case)
    if count and count >= 8:
        return "结构要求：人物表和故事大纲要足以支撑长线剧情，分集剧情承接锁定状态并持续推进。"
    return "结构要求：人物表、故事大纲和正文必须互相一致，避免临时改主线。"


def _episode_outline_guidance(case):
    count = _episode_count(case)
    if not count:
        return "剧集约束：按用户要求安排分集。"
    return f"剧集约束：大纲候选必须规划第1集至第{count}集的因果推进。"


def _episode_draft_guidance(case):
    count = _episode_count(case)
    if not count:
        return "分集要求：按用户要求安排分集。"
    return f"分集要求：分集剧情必须包含第1集到第{count}集，共{count}集；每集不能只写一句梗概。"


def _has_negative_transfer(text, schedule):
    if any(
        risk in schedule["risks"]
        for risk in ["external_evidence", "survival_pressure", "professional_rule", "social_misunderstanding"]
    ):
        return False
    risky_patterns = [
        "权限突破",
        "外部调查",
        "设备记录",
        "数据凭证",
        "定位记录",
        "影像记录",
    ]
    return any(term in text for term in risky_patterns)


def _has_special_capability_source_missing(text, schedule):
    risks = schedule["risks"]
    source_terms = [
        "来源",
        "依据",
        "训练",
        "学习",
        "历史",
        "授权",
        "同意",
        "规则",
        "边界",
        "限制",
        "代价",
        "报告",
        "认证",
        "同步",
        "前置",
        "只能",
        "不能",
        "失败风险",
    ]
    capability_risk = any(
        risk in risks
        for risk in ["external_evidence", "professional_rule", "special_rule_payoff", "automation_or_delegation"]
    )
    if not capability_risk:
        return False
    return not any(term in text for term in source_terms)


def _risk_profile(case):
    text = " ".join([case.genre, case.theme, case.user_prompt, " ".join(case.required_elements)])
    risks = []
    if _has_any(text, ["单一场景", "同一场景", "固定场景", "场景限制", "始终限制", "限制在"]):
        risks.append("single_scene_subtext")
    if _has_any(text, ["求生", "生存", "脱险", "脱困", "救援", "被困", "有限资源", "身体压力"]):
        risks.append("survival_pressure")
    if _has_any(text, ["外部证据", "专业", "工具", "设备", "系统", "数据", "自动", "权限", "记录"]):
        risks.append("external_evidence")
    if _has_any(text, ["专业规则", "事实规则", "安全规则", "物理限制", "职业流程"]):
        risks.append("professional_rule")
    if _has_any(text, ["误会", "误读", "冷落", "沟通", "社交", "连续制造", "关系升级"]):
        risks.append("social_misunderstanding")
    if _has_any(text, ["特殊规则", "超现实", "规则反转", "能力边界", "代价回收"]):
        risks.append("special_rule_payoff")
    if _has_any(text, ["仿生", "机器人", "制造机构", "身体限制", "身份伪装", "追踪压力"]):
        risks.append("special_rule_payoff")
        risks.append("external_evidence")
    if _has_any(text, ["自动", "自主", "代办", "代理", "委托", "替人决定"]):
        risks.append("automation_or_delegation")
    return risks or ["general_character_causality"]


def _has_any(text, terms):
    return any(term in text for term in terms)


def _required_satisfied(text, item):
    if not item:
        return True
    if item in text:
        return True
    chunks = _semantic_chunks(item)
    if not chunks:
        return False
    hits = sum(1 for chunk in chunks if _token_hit(text, chunk))
    needed = max(1, min(4, (len(chunks) + 2) // 3))
    return hits >= needed


def _token_hit(text, chunk):
    return chunk in text


def _semantic_chunks(item):
    item = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", str(item))
    if len(item) <= 2:
        return [item] if item else []
    if len(item) <= 4:
        return [item[:2], item[-2:]]
    grams = {item[idx : idx + 2] for idx in range(0, len(item) - 1)}
    grams.update(item[idx : idx + 3] for idx in range(0, len(item) - 2))
    return sorted(gram for gram in grams if gram)


def _extract_tag(text, tag):
    match = re.search(rf"<{tag}>\s*(.*?)\s*</{tag}>", text, flags=re.S)
    if match:
        return match.group(1).strip()
    return ""


def _section_between(text, start, end):
    pattern = re.compile(rf"{re.escape(start)}[：:]?\s*(.*?)(?:\n\s*{re.escape(end)}[：:]|$)", flags=re.S)
    match = pattern.search(text)
    if match:
        return match.group(1).strip()
    return ""


def _length_bounds(case):
    raw = str(case.constraints.get("length_zh_chars", ""))
    if "-" not in raw:
        return None, None
    left, right = raw.split("-", 1)
    try:
        return int(left), int(right)
    except ValueError:
        return None, None


def _episode_length_bounds(case):
    raw = str(case.constraints.get("episode_zh_chars", ""))
    if "-" not in raw:
        return None, None
    left, right = raw.split("-", 1)
    try:
        return int(left), int(right)
    except ValueError:
        return None, None


def _episode_count(case):
    raw = str(case.constraints.get("episode_count", "")).strip()
    if not raw:
        return None
    try:
        count = int(raw)
    except ValueError:
        return None
    return count if count > 0 else None


def _episode_index_hits(text):
    labels = set()
    for match in re.finditer(r"第\s*([0-9一二三四五六七八九十]+)\s*集", text):
        labels.add(_normalize_episode_number(match.group(1)))
    return len(labels)


def _episode_label_count(text):
    segment = _episode_segment(text)
    labels = _line_episode_labels(segment)
    return len(labels)


def _episode_segment(text):
    marker = text.find("分集剧情")
    if marker >= 0:
        return text[marker:]
    return text


def _line_episode_labels(text):
    labels = set()
    for match in _episode_heading_matches(text):
        labels.add(_normalize_episode_number(match.group(1)))
    return labels


def _episode_bodies(text):
    matches = list(_episode_heading_matches(text))
    bodies = []
    for idx, match in enumerate(matches):
        inline_body = _episode_heading_inline_body(match.group("rest") or "")
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if inline_body:
            body = f"{inline_body}\n{body}".strip()
        bodies.append((_normalize_episode_number(match.group(1)), body))
    return bodies


def _episode_heading_matches(text):
    pattern = re.compile(
        r"(?m)^\s*(?:#{1,6}\s*)?(?:[-*]\s*)?(?:\*\*)?"
        r"第\s*([0-9一二三四五六七八九十]+)\s*集(?P<rest>[^\n]*)$"
    )
    for match in pattern.finditer(str(text)):
        rest = match.group("rest") or ""
        if _is_episode_heading_rest(rest):
            yield match


def _is_episode_heading_rest(rest):
    clean = str(rest).strip().strip("*` ")
    if not clean:
        return True
    if len(clean) > 48:
        return False
    if clean.startswith((":", "：")):
        return True
    # No-colon heading content is too easy to confuse with character arcs such as
    # "第26集交出假证明、第27集取出绝笔信"; accept only a bare heading.
    return False


def _episode_heading_inline_body(rest):
    clean = str(rest or "").strip().strip("*` ")
    if clean.startswith((":", "：")):
        return clean[1:].strip()
    return ""


def _normalize_episode_number(raw):
    raw = str(raw).strip()
    if raw.isdigit():
        return int(raw)
    numerals = {
        "一": 1,
        "二": 2,
        "三": 3,
        "四": 4,
        "五": 5,
        "六": 6,
        "七": 7,
        "八": 8,
        "九": 9,
        "十": 10,
    }
    if raw == "十":
        return 10
    if raw.startswith("十") and len(raw) == 2:
        return 10 + numerals.get(raw[1], 0)
    if raw.endswith("十") and len(raw) == 2:
        return numerals.get(raw[0], 0) * 10
    if "十" in raw:
        left, right = raw.split("十", 1)
        return numerals.get(left, 1) * 10 + numerals.get(right, 0)
    return numerals.get(raw, -1)


def _ensure_title_heading(text):
    stripped = text.strip()
    if _has_title_heading(stripped):
        return stripped, False
    first_line = stripped.splitlines()[0].strip() if stripped else ""
    title = ""
    match = re.search(r"《[^》]{1,60}》", first_line)
    if match:
        title = match.group(0)
    elif first_line:
        title = re.sub(r"^[#\s]*", "", first_line)
        title = re.sub(r"^(?:最终稿|剧本|短剧)\s*[：:]\s*", "", title).strip()
        title = title[:60]
    if not title:
        title = "未命名"
    return f"## 标题\n{title}\n\n{stripped}", True


def _has_title_heading(text):
    return bool(re.search(r"(?:^|\n)\s*(?:#{1,6}\s*)?标题\s*(?:\n|[:：])", text))


def _strip_meta_tail(text):
    patterns = [
        r"\n\s*字数统计[:：].*$",
        r"\n\s*完成说明[:：].*$",
        r"\n\s*原词清单[:：].*$",
        r"\n\s*(?:[0-9]+[\.、]\s*)?剧本终[。．].*$",
        r"\n\s*.*全部\s*[0-9一二三四五六七八九十]+\s*集完成.*$",
        r"\n\s*.*不再续写.*$",
        r"\n\s*以上.*$",
    ]
    stripped = text.strip()
    for pattern in patterns:
        stripped = re.sub(pattern, "", stripped, flags=re.S)
    return stripped.strip()


def _strip_episode_section(text):
    return re.sub(r"\n\s*(?:#{1,6}\s*)?分集剧情.*$", "", text.strip(), flags=re.S).strip()


def _sanitize_long30_header(text):
    cleaned, reasons = _strip_export_meta_preface(text)
    cleaned, line_reasons = _strip_judge_ambiguous_episode_lines(cleaned)
    return cleaned.strip(), reasons + line_reasons


def _sanitize_long30_export(text, schedule=None):
    cleaned, reasons = _strip_export_meta_preface(text)
    cleaned, line_reasons = _strip_judge_ambiguous_episode_lines(cleaned)
    cleaned, terminal_reasons = _strip_terminal_episode_meta_lines(cleaned)
    return cleaned.strip(), reasons + line_reasons + terminal_reasons


def _strip_export_meta_preface(text):
    raw = str(text or "").strip()
    if not raw:
        return raw, []
    lines = raw.splitlines()
    heading_index = None
    heading_pattern = re.compile(
        r"^\s*(?:#{1,6}\s*)?(?:\*\*)?(标题|具体主题|人物表|故事大纲|分集剧情)"
        r"\s*(?:\*\*)?\s*(?:[:：]|\s*$)"
    )
    for idx, line in enumerate(lines[:12]):
        if heading_pattern.search(line):
            heading_index = idx
            break
    if heading_index is None or heading_index == 0:
        return raw, []
    prefix = "\n".join(lines[:heading_index])
    if not _looks_like_meta_preface(prefix):
        return raw, []
    cleaned_lines = lines[heading_index:]
    while cleaned_lines and cleaned_lines[0].strip() in {"---", "——"}:
        cleaned_lines.pop(0)
    return "\n".join(cleaned_lines).strip(), ["meta_preface_stripped"]


def _strip_judge_ambiguous_episode_lines(text):
    lines = str(text or "").splitlines()
    kept = []
    removed = 0
    ambiguous = re.compile(
        r"^\s*第\s*[0-9一二三四五六七八九十百]+\s*集\s*(?:结尾|前奏|的前奏)(?:[。！？!?．.]|[^：:\n]{0,80})?\s*$"
    )
    for line in lines:
        if ambiguous.match(line) and not _is_episode_heading_rest(line.split("集", 1)[-1]):
            removed += 1
            continue
        kept.append(line)
    reasons = [f"judge_ambiguous_episode_like_lines_removed:{removed}"] if removed else []
    return "\n".join(kept).strip(), reasons


def _strip_terminal_episode_meta_lines(text):
    lines = str(text or "").splitlines()
    kept = []
    removed = 0
    terminal_episode_meta = re.compile(
        r"^\s*(?:[-*]\s*)?(?:\*\*)?第\s*[0-9一二三四五六七八九十百]+\s*集\s*"
        r"(?:完|收束|完整闭合|闭合|完成|已完成|结尾说明|回收说明)"
        r"(?:[：:。．.!！?？].*)?(?:\*\*)?\s*$"
    )
    final_audit_meta = re.compile(
        r"^\s*(?:[（(]\s*)?(?:全剧终|剧终|终)(?:\s*[）)])?\s*$"
    )
    audit_terms = ["账本承诺一致", "无需再说明", "完整收束全剧", "以上为最终稿"]
    for line in lines:
        stripped = line.strip()
        if terminal_episode_meta.match(stripped) or final_audit_meta.match(stripped):
            removed += 1
            continue
        if any(term in stripped for term in audit_terms):
            removed += 1
            continue
        kept.append(line)
    reasons = [f"terminal_episode_meta_lines_removed:{removed}"] if removed else []
    return "\n".join(kept).strip(), reasons


def _assemble_episode_rollout_script(header, episode_texts):
    clean_header = _strip_episode_section(header).strip()
    episodes = [episode.strip() for episode in episode_texts if episode.strip()]
    return f"{clean_header}\n\n## 分集剧情\n" + "\n\n".join(episodes)


def _ensure_episode_heading(episode_index, text):
    text = text.strip()
    extracted = _extract_episode_text(text, episode_index)
    if extracted:
        text = extracted
    if re.match(
        rf"^\s*(?:#{{1,6}}\s*)?(?:[-*]\s*)?(?:\*\*)?第\s*{episode_index}\s*集",
        text,
    ):
        return text.strip()
    return f"第{episode_index}集：{text}".strip()


def _extract_episode_text(text, episode_index):
    matches = list(_episode_heading_matches(text))
    for idx, match in enumerate(matches):
        if _normalize_episode_number(match.group(1)) != episode_index:
            continue
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        return text[match.start() : end].strip()
    return ""


def _replace_final_episode(script, replacement, schedule):
    expected = schedule.get("episode_count") or 10
    clean_replacement = _ensure_episode_heading(expected, replacement)
    search_start = _episode_search_start(script)
    matches = [match for match in _episode_heading_matches(script) if match.start() >= search_start]
    for idx, match in enumerate(matches):
        if _normalize_episode_number(match.group(1)) != expected:
            continue
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(script)
        prefix = script[: match.start()].rstrip()
        suffix = script[end:].strip()
        merged = f"{prefix}\n\n{clean_replacement.strip()}"
        if suffix:
            merged = f"{merged}\n\n{suffix}"
        return merged
    return script.rstrip() + "\n\n" + clean_replacement.strip()


def _replace_episode(script, episode_index, replacement):
    clean_replacement = _ensure_episode_heading(episode_index, replacement)
    search_start = _episode_search_start(script)
    matches = [match for match in _episode_heading_matches(script) if match.start() >= search_start]
    for idx, match in enumerate(matches):
        if _normalize_episode_number(match.group(1)) != episode_index:
            continue
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(script)
        prefix = script[: match.start()].rstrip()
        suffix = script[end:].strip()
        merged = f"{prefix}\n\n{clean_replacement.strip()}"
        if suffix:
            merged = f"{merged}\n\n{suffix}"
        return merged
    return script.rstrip() + "\n\n" + clean_replacement.strip()


def _episode_search_start(script):
    marker = str(script).find("分集剧情")
    return marker if marker >= 0 else 0


def _clean_episode_artifacts(text):
    text = _strip_episode_meta_tail(text)
    text = re.sub(r"\n\s*---\s*$", "", text.strip())
    text = re.sub(r"\n\s*\*\*\[?第\s*[0-9一二三四五六七八九十]+\s*集完\]?\*\*\s*$", "", text)
    text = re.sub(r"\n\s*[（(]\s*第\s*[0-9一二三四五六七八九十]+\s*集完\s*[）)]\s*$", "", text)
    return text.strip()


def _strip_episode_meta_tail(text):
    lines = str(text).strip().splitlines()
    if not lines:
        return ""
    meta_start = None
    meta_pattern = re.compile(
        r"^\s*(?:[-*]\s*)?(?:\*\*)?(?:"
        r"本集|本集选择|本集后果|本集代价|人物选择|后续推进|推进下一集|"
        r"下一集推进|下一集压力|下一集推进点|本集核心|本集信息|本集线索|"
        r"新信息|关键信息|新线索|选择与后果|后果|信息变化|字数约|完整版本|"
        r"第\s*[0-9一二三四五六七八九十百]+\s*集\s*(?:完|收束|完整闭合|闭合|完成|已完成)"
        r")"
    )
    bracket_meta_pattern = re.compile(
        r"^\s*【\s*(?:下一集推进|后续推进|信息变化|本集信息|字数|完整版本|选择与后果)"
    )
    for idx, line in enumerate(lines[1:], start=1):
        if meta_pattern.search(line) or bracket_meta_pattern.search(line):
            meta_start = idx
            break
    if meta_start is not None:
        lines = lines[:meta_start]
    cleaned = "\n".join(lines).strip()
    cleaned = re.sub(r"\n\s*---\s*$", "", cleaned)
    return cleaned.strip()


def _prioritize_targeted_episode_repairs(repairs, schedule):
    if not repairs:
        return []
    cap = max(0, int(schedule.get("max_targeted_episode_repairs") or len(repairs)))
    if not cap:
        return []
    expected = schedule.get("episode_count") or 0

    def priority(item):
        episode_index, reasons = item
        reason_text = " ".join(reasons)
        missing = 0 if "episode_missing" in reason_text else 1
        ultra_short = 0 if "episode_ultra_short" in reason_text else 1
        semantic = 0 if "episode_semantic_tail_incomplete" in reason_text else 1
        short = 0 if "episode_too_short" in reason_text else 1
        final = 0 if expected and episode_index >= expected - 1 else 1
        tail = 0 if expected and episode_index >= max(1, expected - 5) else 1
        return (missing, ultra_short, semantic, short, final, tail, episode_index)

    return sorted(repairs, key=priority)[:cap]


def _targeted_episode_repair_reasons(script, case, schedule):
    expected = schedule.get("episode_count")
    if not expected:
        return []
    bodies = _episode_bodies(_episode_segment(script))
    if len(bodies) < expected:
        return []
    lower, _upper = _episode_length_bounds(case)
    min_zh = _minimum_batch_episode_zh_chars(case, schedule)
    repairs = []
    for idx, body in bodies[:expected]:
        reasons = []
        cleaned = _clean_episode_artifacts(_ensure_episode_heading(idx, body))
        body_zh = _zh_char_count(cleaned)
        if body_zh <= 8:
            reasons.append("episode_missing")
        elif body_zh < min_zh:
            reasons.append(f"episode_ultra_short:{body_zh}")
        if _episode_tail_incomplete(cleaned, schedule):
            reasons.append("episode_semantic_tail_incomplete")
        if lower and body_zh < lower:
            reasons.append(f"episode_too_short:{body_zh}")
        foreign_terms = _foreign_word_terms(cleaned)
        if foreign_terms:
            reasons.append(f"foreign_token:{','.join(foreign_terms[:3])}")
        if reasons:
            repairs.append((idx, reasons))
    return repairs


def _episode_completion_tail(text):
    tail = re.sub(r"[\s`*_#>\-]+$", "", str(text).strip())
    return tail[-80:]


def _foreign_word_terms(text):
    terms = []
    for term in re.findall(r"(?<![A-Za-z])[A-Za-z]{3,}(?![A-Za-z])", text):
        if term.lower() in {"ai", "api"}:
            continue
        if term not in terms:
            terms.append(term)
    return terms


def _accept_targeted_episode_repair(current, candidate, episode_index, case, schedule):
    current_episode = _extract_episode_text(_episode_segment(current), episode_index)
    candidate_episode = _extract_episode_text(_episode_segment(candidate), episode_index)
    if not candidate_episode.strip():
        return False
    if _has_meta_preface(candidate_episode, episode_index):
        return False
    if _episode_structure_reasons(candidate, schedule):
        return False
    if _episode_label_count(candidate) != _episode_label_count(current):
        return False
    if _targeted_single_episode_reasons(candidate_episode, case, schedule):
        return False
    current_zh = _zh_char_count(current_episode)
    candidate_zh = _zh_char_count(candidate_episode)
    lower, _upper = _episode_length_bounds(case)
    if lower and candidate_zh < min(lower, max(240, current_zh)):
        return False
    return candidate_zh >= max(240, min(current_zh, lower or current_zh))


def _targeted_single_episode_reasons(episode, case, schedule=None):
    reasons = []
    if _has_meta_preface(episode):
        reasons.append("meta_preface")
    if _episode_tail_incomplete(_clean_episode_artifacts(episode), schedule or {}):
        reasons.append("episode_semantic_tail_incomplete")
    foreign_terms = _foreign_word_terms(episode)
    if foreign_terms:
        reasons.append("foreign_token")
    lower, _upper = _episode_length_bounds(case)
    min_zh = _minimum_batch_episode_zh_chars(case, schedule or {})
    if _zh_char_count(episode) < min_zh:
        reasons.append("episode_ultra_short")
    if lower and _zh_char_count(episode) < min(lower, 240):
        reasons.append("episode_too_short")
    return reasons


def _micro_repair_batch_tails(
    *,
    llm,
    ctx,
    case,
    locked_state,
    batch_indices,
    plan_by_index,
    continuity_ledger,
    schedule,
    episodes,
    reasons,
    source="initial",
):
    if not reasons or _batch_reasons_require_full_retry(reasons):
        return episodes, reasons
    affected = _semantic_tail_indices_from_reasons(reasons)
    if not affected:
        return episodes, reasons
    updated = dict(episodes)
    for episode_index in affected:
        episode = updated.get(episode_index, "")
        if not episode.strip():
            continue
        plan_body = plan_by_index.get(episode_index, "")
        try:
            completion = llm.complete(
                system=SYSTEM,
                user=_tail_micro_repair_prompt(
                    case,
                    locked_state,
                    episode_index,
                    episode,
                    schedule,
                    plan_body=plan_body,
                ),
                temperature=0.22,
                max_tokens=schedule["tail_micro_repair_max_tokens"],
                purpose=(
                    f"long30_v14_episode_{episode_index}_tail_micro_repair_"
                    f"batch_{batch_indices[0]}_{batch_indices[-1]}_{source}"
                ),
            ).strip()
        except Exception as exc:
            ctx.record(
                "tail_micro_repair_failed_fallback",
                scope="batch",
                batch=f"{batch_indices[0]}-{batch_indices[-1]}",
                episode=episode_index,
                error=str(exc),
            )
            continue
        merged = _merge_tail_completion(episode, completion)
        accepted = _accept_tail_micro_repair(episode, completion, merged, case, schedule)
        if accepted:
            updated[episode_index] = merged
        ctx.record(
            "tail_micro_repair_done",
            scope="batch",
            batch=f"{batch_indices[0]}-{batch_indices[-1]}",
            episode=episode_index,
            source=source,
            accepted=accepted,
            completion_chars=len(completion),
            completion_zh_chars=_zh_char_count(completion),
            merged_zh_chars=_zh_char_count(merged),
        )
    updated_reasons = _batch_episode_integrity_reasons(
        "\n\n".join(updated.get(idx, "") for idx in batch_indices),
        updated,
        batch_indices,
        case,
        schedule,
    )
    return updated, updated_reasons


def _micro_repair_script_tails(*, llm, ctx, case, locked_state, script, schedule):
    repairs = _tail_micro_repair_reasons(script, case, schedule)
    cap = max(0, int(schedule.get("max_tail_micro_repairs") or len(repairs)))
    repairs = repairs[:cap]
    if repairs:
        ctx.record("tail_micro_repair", reasons=repairs)
    for episode_index, reasons in repairs:
        current_episode = _extract_episode_text(_episode_segment(script), episode_index)
        if not current_episode.strip():
            continue
        try:
            completion = llm.complete(
                system=SYSTEM,
                user=_tail_micro_repair_prompt(
                    case,
                    locked_state,
                    episode_index,
                    current_episode,
                    schedule,
                ),
                temperature=0.2,
                max_tokens=schedule["tail_micro_repair_max_tokens"],
                purpose=f"long30_v14_episode_{episode_index}_tail_micro_repair_final_scan",
            ).strip()
        except Exception as exc:
            ctx.record(
                "tail_micro_repair_failed_fallback",
                scope="final_scan",
                episode=episode_index,
                reasons=reasons,
                error=str(exc),
            )
            continue
        merged_episode = _merge_tail_completion(current_episode, completion)
        accepted = _accept_tail_micro_repair(
            current_episode,
            completion,
            merged_episode,
            case,
            schedule,
        )
        if accepted:
            script = _replace_episode(script, episode_index, merged_episode)
        ctx.record(
            "tail_micro_repair_done",
            scope="final_scan",
            episode=episode_index,
            reasons=reasons,
            accepted=accepted,
            completion_chars=len(completion),
            completion_zh_chars=_zh_char_count(completion),
            merged_zh_chars=_zh_char_count(merged_episode),
        )
    return script


def _tail_micro_repair_reasons(script, case, schedule):
    expected = schedule.get("episode_count")
    if not expected:
        return []
    repairs = []
    min_zh = _minimum_batch_episode_zh_chars(case, schedule)
    for idx, body in _episode_bodies(_episode_segment(script))[:expected]:
        episode = _clean_episode_artifacts(_ensure_episode_heading(idx, body))
        if _zh_char_count(episode) < min_zh:
            continue
        if _episode_tail_incomplete(episode, schedule):
            repairs.append((idx, ["episode_tail_micro_incomplete"]))
    return repairs


def _merge_tail_completion(episode, completion):
    completion = _clean_tail_completion(completion)
    if not completion:
        return episode
    return f"{str(episode).rstrip()}{completion.lstrip()}".strip()


def _clean_tail_completion(completion):
    text = _strip_meta_tail(str(completion or "").strip())
    text = re.sub(r"^\s*(?:只输出补全文字[:：]\s*)", "", text)
    text = re.sub(r"\n\s*---\s*$", "", text.strip())
    return text.strip()


def _accept_tail_micro_repair(current_episode, completion, merged_episode, case, schedule):
    completion = _clean_tail_completion(completion)
    if not completion.strip():
        return False
    if _has_meta_preface(completion):
        return False
    if list(_episode_heading_matches(completion)):
        return False
    completion_zh = _zh_char_count(completion)
    current_zh = _zh_char_count(current_episode)
    dynamic_max = min(360, max(160, int(current_zh * 0.16)))
    if completion_zh < 4 or completion_zh > dynamic_max:
        return False
    if _zh_char_count(merged_episode) < current_zh:
        return False
    if _episode_tail_incomplete(merged_episode, schedule):
        return False
    return True


def _batch_reasons_require_full_retry(reasons):
    reason_text = " ".join(reasons)
    return any(
        marker in reason_text
        for marker in [
            "batch_missing_episode",
            "batch_episode_ultra_short",
            "batch_meta_preface",
            "batch_unexpected_episode",
            "batch_late_foundation_fact_risk",
        ]
    )


def _semantic_tail_indices_from_reasons(reasons):
    indices = []
    for reason in reasons:
        if not reason.startswith("batch_episode_semantic_tail_incomplete:"):
            continue
        _, raw = reason.split(":", 1)
        for part in raw.split(","):
            try:
                indices.append(int(part))
            except ValueError:
                continue
    return sorted(set(indices))


def _extract_and_gate_batch(raw_batch, batch_indices, case, schedule):
    prepared = _strip_meta_preface_to_episode(_strip_meta_tail(raw_batch), batch_indices[0])
    episodes = _extract_batch_episode_texts(prepared, batch_indices)
    reasons = _batch_episode_integrity_reasons(prepared, episodes, batch_indices, case, schedule)
    return episodes, reasons, "relaxed_batch_extractor"


def _batch_candidate_better(candidate_episodes, candidate_reasons, current_episodes, current_reasons, batch_indices):
    if not candidate_reasons and current_reasons:
        return True
    if candidate_reasons and not current_reasons:
        return False
    candidate_penalty = _batch_episode_penalty(candidate_episodes, candidate_reasons, batch_indices)
    current_penalty = _batch_episode_penalty(current_episodes, current_reasons, batch_indices)
    return candidate_penalty < current_penalty


def _batch_episode_penalty(episodes, reasons, batch_indices):
    penalty = len(reasons) * 20
    for idx in batch_indices:
        body = episodes.get(idx, "")
        zh_chars = _zh_char_count(body)
        if not body:
            penalty += 100
        elif zh_chars <= 8:
            penalty += 80
        elif zh_chars < 240:
            penalty += 35
    return penalty


def _batch_episode_integrity_reasons(text, episodes, batch_indices, case, schedule):
    reasons = []
    if _has_meta_preface(text, batch_indices[0]):
        reasons.append("batch_meta_preface")
    missing = [idx for idx in batch_indices if idx not in episodes or not episodes.get(idx, "").strip()]
    if missing:
        reasons.append(f"batch_missing_episode:{','.join(str(idx) for idx in missing)}")
    min_zh = _minimum_batch_episode_zh_chars(case, schedule)
    short = []
    incomplete = []
    for idx in batch_indices:
        episode = _clean_episode_artifacts(_ensure_episode_heading(idx, episodes.get(idx, "")))
        zh_chars = _zh_char_count(episode)
        if zh_chars < min_zh:
            short.append(f"{idx}:{zh_chars}")
        if _episode_tail_incomplete(episode, schedule):
            incomplete.append(str(idx))
    if short:
        reasons.append(f"batch_episode_ultra_short:{','.join(short)}")
    if incomplete:
        reasons.append(f"batch_episode_semantic_tail_incomplete:{','.join(incomplete)}")
    wrong = [idx for idx in episodes if idx not in batch_indices]
    if wrong:
        reasons.append(f"batch_unexpected_episode:{','.join(str(idx) for idx in wrong[:4])}")
    return reasons


def _minimum_batch_episode_zh_chars(case, schedule):
    configured = int((schedule or {}).get("batch_min_episode_zh_chars") or 0)
    lower, _upper = _episode_length_bounds(case)
    if lower:
        return max(180, min(lower, configured or lower))
    return configured or 240


def _extract_batch_episode_texts(text, batch_indices):
    prepared = _strip_meta_preface_to_episode(text, batch_indices[0] if batch_indices else None)
    episodes = {}
    spans = _batch_episode_heading_spans(prepared, batch_indices)
    for pos, (episode_index, start) in enumerate(spans):
        end = spans[pos + 1][1] if pos + 1 < len(spans) else len(prepared)
        episode = prepared[start:end].strip()
        if episode and episode_index not in episodes:
            episodes[episode_index] = episode
    for episode_index in batch_indices:
        if episode_index in episodes:
            continue
        extracted = _extract_episode_text(prepared, episode_index)
        if extracted:
            episodes[episode_index] = extracted
    return episodes


def _batch_episode_heading_spans(text, batch_indices):
    wanted = set(batch_indices)
    spans = []
    pattern = re.compile(r"第\s*([0-9一二三四五六七八九十]+)\s*集\s*[:：]")
    for match in pattern.finditer(str(text)):
        idx = _normalize_episode_number(match.group(1))
        if idx not in wanted:
            continue
        if match.start() > 0:
            previous = str(text)[match.start() - 1]
            if previous not in "\n\r\t 　。！？!?；;":
                continue
        spans.append((idx, match.start()))
    return spans


def _strip_meta_preface_to_episode(text, expected_index=None):
    text = str(text or "").strip()
    if not text:
        return ""
    first = _first_relaxed_episode_heading(text, expected_index)
    if not first:
        return text
    idx, start = first
    prefix = text[:start].strip()
    if not prefix:
        return text[start:].strip()
    if _looks_like_meta_preface(prefix) or len(prefix) <= 120:
        return text[start:].strip()
    return text


def _first_relaxed_episode_heading(text, expected_index=None):
    pattern = re.compile(r"第\s*([0-9一二三四五六七八九十]+)\s*集\s*[:：]")
    for match in pattern.finditer(str(text)):
        idx = _normalize_episode_number(match.group(1))
        if expected_index is not None and idx != expected_index:
            continue
        if match.start() > 0:
            previous = str(text)[match.start() - 1]
            if previous not in "\n\r\t 　。！？!?；;":
                continue
        return idx, match.start()
    return None


def _has_meta_preface(text, expected_index=None):
    text = str(text or "").strip()
    if not text:
        return False
    first = _first_relaxed_episode_heading(text, expected_index)
    if first:
        _idx, start = first
        prefix = text[:start].strip()
        if not prefix:
            inline = re.match(
                r"\s*第\s*[0-9一二三四五六七八九十]+\s*集\s*[:：]\s*(.{0,220})",
                text,
                flags=re.S,
            )
            return bool(inline and _looks_like_meta_preface(inline.group(1)))
        return _looks_like_meta_preface(prefix)
    first_lines = "\n".join(line.strip() for line in text.splitlines()[:4]).strip()
    return _looks_like_meta_preface(first_lines[:360])


def _looks_like_meta_preface(prefix):
    prefix = str(prefix or "").strip()
    if not prefix:
        return False
    meta_terms = [
        "用户要求",
        "不能输出",
        "只保守重写",
        "用户提供",
        "分析",
        "思路",
        "计划",
        "下面",
        "以下",
        "我将",
        "可以这样",
    ]
    head = prefix[:220]
    if re.match(r"^好的[，,。！!]", head):
        return True
    if re.match(r"^(首先|根据用户|根据上下文|应该先|需要先|需要专注|需要补全|需要确保)", head):
        return True
    if any(term in head for term in meta_terms):
        return True
    return bool(re.search(r"(输出|重写|补全|修复).{0,16}(第\s*[0-9一二三四五六七八九十]+\s*集|正文)", head))


def _episode_memory(episode_index, episode):
    compact = re.sub(r"\s+", " ", episode).strip()
    if len(compact) > 72:
        compact = compact[:72] + "..."
    return f"第{episode_index}集摘要：{compact}"


def _has_meta_tail(text):
    tail = text[-240:]
    if re.search(r"全部\s*[0-9一二三四五六七八九十]+\s*集完成", tail):
        return True
    if re.search(r"第\s*[0-9一二三四五六七八九十百]+\s*集\s*(?:完|收束|完整闭合|闭合|完成|已完成)", tail):
        return True
    return any(
        term in tail
        for term in [
            "字数统计",
            "完成说明",
            "原词清单",
            "以上就是",
            "希望这个",
            "不再续写",
            "人物状态、关系变化",
            "账本承诺一致",
            "完整收束全剧",
        ]
    )


def _zh_char_count(text):
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def _preview(text, limit=420):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[:limit] + "..."
