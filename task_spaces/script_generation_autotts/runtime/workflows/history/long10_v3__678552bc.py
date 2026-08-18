from __future__ import annotations

import re

from autotts_script.workflow import WorkflowResult


NAME = "long10_v3"


SYSTEM = (
    "你是中文短剧编剧。这个workflow来自真实judge反馈："
    "常见扣分点是铺垫不足、人物转变过快、技术/道具可信度弱、"
    "固定场景时序矛盾、外部系统或关系误会升级缺少累积。"
    "最新真实反馈显示：冲突方需要当下动机锚点，重要转向需要可见凭证，"
    "外部系统、特殊规则或专业能力需要来源和边界。"
    "本系列面向10集长剧本：必须先做可剪枝的长线故事程序，再写最终稿。输出中文。"
)


REAL_V1_FAILURES = [
    "late_reveal_without_foreshadowing",
    "character_turn_without_visible_trigger",
    "technical_solution_without_plausible_material_or_evidence",
    "single_scene_timeline_contradiction",
    "social_misunderstanding_extreme_without_accumulation",
    "dialogue_only_transmits_information_without_character_voice",
    "risk_mechanism_negative_transfer",
    "length_gate_too_loose_for_open_generation",
    "unanchored_character_motivation",
    "external_rule_or_capability_without_source_or_boundary",
]


def run(case, llm, beta, ctx):
    schedule = _schedule(case, beta)
    ctx.record(
        "search_start",
        schedule=schedule,
        learning_source=(
            "panel5_search_v1_judged + panel5_search_real_v2_judged + "
            "panel2_search_real_v3_judged_039_040 + long10_prompt_panel3"
        ),
        real_v1_failures=REAL_V1_FAILURES,
    )

    raw_programs = llm.complete(
        system=SYSTEM,
        user=_program_prompt(case, schedule),
        temperature=schedule["program_temperature"],
        max_tokens=None,
        purpose="long10_v3_program_candidates",
    )
    programs = _parse_programs(raw_programs)
    if not programs:
        programs = [{"mode": "fallback", "text": raw_programs.strip()}]

    scored = []
    for item in programs[: schedule["max_programs"]]:
        score, reasons = _score_program(item["text"], case, schedule)
        scored.append({"mode": item["mode"], "text": item["text"], "score": score, "reasons": reasons})
        ctx.record(
            "search_candidate",
            stage="story_program",
            mode=item["mode"],
            score=round(score, 3),
            reasons=reasons,
            chars=len(item["text"]),
        )

    selected = max(scored, key=lambda item: item["score"])
    ctx.record(
        "search_select",
        stage="story_program",
        selected_mode=selected["mode"],
        selected_score=round(selected["score"], 3),
        candidates=[
            {"mode": item["mode"], "score": round(item["score"], 3), "reasons": item["reasons"]}
            for item in scored
        ],
    )

    draft = llm.complete(
        system=SYSTEM,
        user=_draft_prompt(case, selected["text"], schedule),
        temperature=schedule["draft_temperature"],
        max_tokens=None,
        purpose="long10_v3_expand_program",
    ).strip()
    draft = _strip_meta_tail(draft)
    ctx.record("draft_done", chars=len(draft), zh_chars=_zh_char_count(draft))

    script = draft
    needs_repair, repair_reasons = _needs_repair(script, case, schedule)
    if needs_repair:
        ctx.record("repair_needed", reasons=repair_reasons)
        repaired = llm.complete(
            system=SYSTEM,
            user=_repair_prompt(case, selected["text"], script, repair_reasons, schedule),
            temperature=0.28,
            max_tokens=None,
            purpose="long10_v3_targeted_repair",
        ).strip()
        repaired = _strip_meta_tail(repaired)
        accepted = _accept_repair(script, repaired, case, schedule)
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

    needs_density_repair, density_reasons = _needs_density_repair(script, case, schedule)
    if needs_density_repair:
        ctx.record("density_repair_needed", reasons=density_reasons)
        expanded = llm.complete(
            system=SYSTEM,
            user=_density_repair_prompt(case, selected["text"], script, density_reasons, schedule),
            temperature=0.24,
            max_tokens=None,
            purpose="long10_v3_density_expansion",
        ).strip()
        expanded = _strip_meta_tail(expanded)
        accepted = _accept_density_repair(script, expanded, case, schedule)
        if accepted:
            script = expanded
        ctx.record(
            "density_repair_done",
            chars=len(script),
            zh_chars=_zh_char_count(script),
            candidate_chars=len(expanded),
            candidate_zh_chars=_zh_char_count(expanded),
            accepted=accepted,
        )

    surface_score, surface_reasons = _score_script_surface(script, case, schedule)
    ctx.record(
        "search_final_verifier",
        score=round(surface_score, 3),
        reasons=surface_reasons,
        zh_chars=_zh_char_count(script),
    )

    return WorkflowResult(
        script=script,
        metadata={
            "strategy": "long10_v3_generic_risk_routing_from_v1",
            "schedule": schedule,
            "selected_program": {
                "mode": selected["mode"],
                "score": selected["score"],
                "reasons": selected["reasons"],
            },
            "program_candidates": [
                {"mode": item["mode"], "score": item["score"], "reasons": item["reasons"]}
                for item in scored
            ],
            "final_surface_score": surface_score,
            "final_surface_reasons": surface_reasons,
        },
    )


def diagnose(case, llm, beta, ctx, stage="blueprint"):
    if stage != "blueprint":
        return run(case, llm, beta, ctx)
    schedule = _schedule(case, beta)
    raw = llm.complete(
        system=SYSTEM,
        user=_program_prompt(case, schedule),
        temperature=schedule["program_temperature"],
        max_tokens=None,
        purpose="long10_v3_diagnose_programs",
    )
    programs = _parse_programs(raw)
    text = programs[0]["text"] if programs else raw.strip()
    mode = programs[0]["mode"] if programs else "fallback"
    score, reasons = _score_program(text, case, schedule)
    ctx.record("diagnose_program", mode=mode, score=round(score, 3), reasons=reasons)
    return WorkflowResult(
        script=text,
        metadata={"stage": "blueprint", "mode": mode, "surface_score": score, "reasons": reasons},
    )


def _schedule(case, beta):
    beta = max(0.25, min(2.0, float(beta)))
    risks = _risk_profile(case)
    episode_count = _episode_count(case)
    episode_bounds = _episode_bounds(case)
    if episode_count and episode_count >= 8 and "long_serial" not in risks:
        risks.append("long_serial")
    modes = ["causal", "character"]
    if any(risk in risks for risk in ["external_evidence", "survival_pressure", "professional_rule"]):
        modes.append("evidence")
    elif "single_scene_subtext" in risks:
        modes.append("subtext")
    elif "social_misunderstanding" in risks:
        modes.append("misunderstanding")
    else:
        modes.append("twist")
    if beta >= 1.2 and "genre" not in modes:
        modes.append("genre")
    return {
        "beta": beta,
        "risks": risks,
        "program_modes": modes,
        "max_programs": min(len(modes), 3 if beta < 1.2 else 4),
        "program_temperature": max(0.45, 0.76 - 0.07 * beta),
        "draft_temperature": max(0.45, 0.70 - 0.06 * beta),
        "repair_policy": "hard_constraints_length_and_negative_transfer_guard",
        "episode_count": episode_count,
        "episode_bounds": episode_bounds,
    }


def _program_prompt(case, schedule):
    lower, upper = _length_bounds(case)
    length_line = (
        f"最终稿中文字符范围：{lower}-{upper}。"
        if lower and upper
        else "最终稿篇幅按用户要求。"
    )
    episode_line = _episode_program_guidance(case)
    route_line = _risk_route_guidance(schedule["risks"])
    return (
        "请输出多个候选故事程序，用于剪枝选择；不要写最终剧本。\n"
        "这些程序必须针对真实v1 judge失败：铺垫不足、转变太快、技术证据弱、"
        "单场景时序矛盾、误会升级无累积、对白缺少个性。\n"
        "同时吸收真实v2退化：不要把技术证据机制迁移到不需要技术的心理/关系题；"
        "不要为了显得复杂而新增外部调查、权限突破或设备记录等高风险证据。\n"
        "每个候选最多9行，每行不超过45个中文字符；不要扩写场面。\n"
        f"候选模式：{schedule['program_modes']}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{route_line}\n"
        f"体裁：{case.genre}\n"
        f"主题线索：{case.theme}\n"
        f"用户要求：{case.user_prompt}\n"
        f"硬约束：{case.constraints}\n"
        f"{length_line}\n"
        f"{episode_line}\n"
        "每个候选格式：\n"
        "[PROGRAM:模式名]\n"
        "命题：主题落点与情绪走向\n"
        "动机锚点：每个冲突方当下压力/欲望/恐惧\n"
        "人物转变：初始防御->触发物->身体反应->新选择\n"
        "伏笔回收：前置线索1->回收1；线索2->回收2\n"
        "证据道具：只用本题自然需要的证据；来源->限制->可信使用->代价\n"
        "规则来源：外部系统/特殊规则/专业能力的依据、边界、失败风险\n"
        "剧集链：按要求集数规划，每集=行动/冲突/信息/后果\n"
        "正文密度契约：每集如何用动作/回应/内在矛盾/后果展开\n"
        "对白声纹：每个主要人物一句有性格的短句\n"
        "风险闸门：本题最可能被扣分处与预防\n"
        "[/PROGRAM]\n"
        "<PROGRAMS>\n"
    )


def _draft_prompt(case, program, schedule):
    lower, upper = _length_bounds(case)
    target = (lower + upper) // 2 if lower and upper else None
    length_line = (
        f"最终稿中文字符必须在{lower}-{upper}之间，目标约{target}，上下限都要守住。"
        if target
        else "最终稿篇幅适中，避免过短。"
    )
    required = "、".join(case.required_elements) or "无额外必备元素"
    route_line = _risk_route_guidance(schedule["risks"])
    budget_line = _section_budget_guidance(case)
    episode_line = _episode_draft_guidance(case)
    density_line = _density_contract_guidance(case, schedule)
    return (
        "请根据已选故事程序写最终中文短剧，只输出最终稿。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{route_line}\n"
        f"{length_line}\n"
        f"{budget_line}\n"
        f"{episode_line}\n"
        f"{density_line}\n"
        "必须按顺序包含：标题、具体主题、人物表、故事大纲、分集剧情。\n"
        f"必备元素要自然进入剧情因果：{required}。\n"
        "严格避免真实v1扣分点：\n"
        "1. 所有后段揭示、道具、企划、锁死、自动回复、救援信号都必须在前文有可见伏笔。\n"
        "2. 冲突开始前给关键冲突方一个当下动机锚点：压力、欲望、误会或恐惧。\n"
        "3. 人物从攻击/拒绝/误解转向合作/理解，必须有触发物、身体反应、犹豫代价和具体补救行动。\n"
        "4. 外部系统、特殊规则、自动动作和专业能力必须有一句自然说明：训练/授权/规则来源、边界或失败风险。\n"
        "5. 只有任务本身要求外部证据、专业工具或生存压力时，才把复杂证据作为核心因果；其他题优先用可见物件、动作、环境声。\n"
        "6. 关系/心理/固定场景题不要新增复杂外部证据或调查捷径；若出现通信工具，只能作为可见提示，不能靠未铺垫的权限突破破案。\n"
        "7. 单一场景题保持动作时序：事件发生顺序必须线性清楚，同一动作不要重复。\n"
        "8. 自动化或社交误会要有累积阶梯：至少两次误读或冷落后才升级，和解要有具体道歉/规则更新。\n"
        "9. 对白要体现人物声纹，不只是传递信息。\n"
        "10. 主要人物要带着内在矛盾行动：外在目标、顾虑代价、当场选择都要可见。\n"
        "11. 外部系统或委托动作不能替角色省略因果：写清授权/边界/越界后果，再写修正。\n"
        "故事大纲只写2-4句长线因果摘要，不复述分集；分集每段都推进新信息或新后果。\n"
        "分集剧情是主体，每段用自然叙事，不要写“行动->冲突”等分析标签。"
        "不要写字数统计、原词清单、任务完成说明。\n"
        "已选故事程序：\n"
        f"{program}\n"
    )


def _repair_prompt(case, program, draft, reasons, schedule):
    lower, upper = _length_bounds(case)
    length_line = (
        f"修复后中文字符保持在{lower}-{upper}之间，目标约{(lower + upper) // 2}。"
        if lower and upper
        else "修复后篇幅适中。"
    )
    episode_line = _episode_draft_guidance(case)
    return (
        "请保守修复下面剧本，只输出修复后的最终稿。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{_risk_route_guidance(schedule['risks'])}\n"
        f"修复原因：{reasons}\n"
        f"{length_line}\n"
        f"{episode_line}\n"
        "只修硬约束、长度、缺失必备元素、明显格式问题。"
        "保留核心人物、真相、事件和情感走向。"
        "如果补写转变，使用触发物、身体反应、具体行动三步。"
        "如果补写动机，只加当下压力/欲望/恐惧，不改剧情方向。"
        "如果补写外部系统、特殊规则或专业能力，只补来源、边界或授权，不新增复杂谜题。"
        "如果补外部证据或专业动作，只在任务本身要求时补来源、限制和安全材料；"
        "关系/心理题不要新增复杂外部证据或调查捷径。"
        "如果分集正文过薄，逐集补当场动作、对白或沉默回应、内在矛盾和新后果；"
        "不要只在大纲里解释。"
        "如果超长，优先压缩大纲复述、重复环境描写和解释性句子。"
        "不要添加元说明。\n"
        "已选故事程序：\n"
        f"{program}\n\n"
        "待修复稿：\n"
        f"{draft}\n"
    )


def _density_repair_prompt(case, program, draft, reasons, schedule):
    lower, upper = _length_bounds(case)
    low, high = _episode_bounds(case)
    length_line = (
        f"修复后中文字符必须回到{lower}-{upper}之间。"
        if lower and upper
        else "修复后篇幅必须足够支撑分集剧情。"
    )
    episode_line = _episode_draft_guidance(case)
    unit_line = (
        f"每集正文尽量不低于{low}个中文字符，且不要超过{high}。"
        if low and high
        else "每集正文都要有可拍的动作和后果。"
    )
    return (
        "请做第二次保守扩写，只输出完整修复稿。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"修复原因：{reasons}\n"
        f"{length_line}\n"
        f"{episode_line}\n"
        f"{unit_line}\n"
        "不要改核心人物、真相、事件顺序或结局。"
        "只在过短的分集里补正文密度：当场动作、一个对白或沉默回应、内在矛盾、具体后果。"
        "外部系统、特殊规则或委托动作若参与因果，只补授权、边界、越界代价和修正规则。"
        "关系误会只补误读累积、当场迟疑和具体道歉/补救，不新增外部调查捷径。"
        "人物表和故事大纲保持简短；扩写重点放在分集剧情。"
        "不要添加字数统计、任务说明或修复说明。\n"
        "已选故事程序：\n"
        f"{program}\n\n"
        "待扩写稿：\n"
        f"{draft}\n"
    )


def _parse_programs(text):
    programs = []
    pattern = re.compile(r"\[PROGRAM:([^\]]+)\]\s*(.*?)\s*\[/PROGRAM\]", flags=re.S)
    for match in pattern.finditer(text):
        mode = match.group(1).strip()
        body = match.group(2).strip()
        if body:
            programs.append({"mode": mode, "text": body})
    if programs:
        return programs
    inner = _extract_tag(text, "PROGRAMS") or text
    chunks = re.split(r"\n\s*(?=命题[:：])", inner)
    for idx, chunk in enumerate(chunks, start=1):
        chunk = chunk.strip()
        if "命题" in chunk:
            programs.append({"mode": f"chunk_{idx}", "text": chunk})
    return programs


def _score_program(text, case, schedule):
    score = 0.0
    reasons = []
    sections = [
        "命题",
        "动机锚点",
        "人物转变",
        "伏笔回收",
        "证据道具",
        "规则来源",
        "剧集链",
        "正文密度契约",
        "对白声纹",
        "风险闸门",
    ]
    for section in sections:
        if section in text:
            score += 3.0
            reasons.append(f"has:{section}")
        else:
            score -= 2.5
            reasons.append(f"missing:{section}")
    for item in case.required_elements:
        if _required_satisfied(text, item):
            score += 1.5
            reasons.append(f"required:{item}")
        else:
            score -= 2.0
            reasons.append(f"missing_required:{item}")
    real_markers = [
        "伏笔", "回收", "触发", "身体反应", "安全", "可信", "时序", "累积", "声纹", "代价",
        "动机", "压力", "欲望", "恐惧", "来源", "依据", "边界", "限制", "授权", "训练",
        "正文", "密度", "内在矛盾", "委托", "越界", "后果",
    ]
    marker_hits = sum(1 for marker in real_markers if marker in text)
    score += min(10.0, marker_hits * 1.2)
    if len(text) > 1000:
        score -= 4.0
        reasons.append("too_long_program")
    if len(text) < 220:
        score -= 4.0
        reasons.append("too_short_program")
    if "single_scene_subtext" in schedule["risks"] and any(word in text for word in ["时序", "物件", "微动作"]):
        score += 3.0
        reasons.append("single_scene_guard")
    if "social_misunderstanding" in schedule["risks"] and any(word in text for word in ["累积", "误读", "道歉", "规则"]):
        score += 3.0
        reasons.append("social_ladder_guard")
    if any(risk in schedule["risks"] for risk in ["external_evidence", "survival_pressure", "professional_rule"]) and any(
        word in text for word in ["来源", "限制", "依据", "安全", "专业"]
    ):
        score += 3.0
        reasons.append("evidence_safety_guard")
    if _has_negative_transfer(text, schedule):
        score -= 6.0
        reasons.append("negative_transfer_risk")
    if _has_special_capability_source_missing(text, schedule):
        score -= 5.0
        reasons.append("special_capability_source_missing")
    return score, reasons[:16]


def _score_script_surface(script, case, schedule):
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
    zh_chars = _zh_char_count(script)
    lower, upper = _length_bounds(case)
    if lower and upper and lower <= zh_chars <= upper:
        score += 8.0
        reasons.append("length_ok")
    elif lower and zh_chars < lower:
        score -= 8.0
        reasons.append(f"too_short:{zh_chars}")
    elif upper and zh_chars > upper:
        score -= 4.0
        reasons.append(f"too_long:{zh_chars}")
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
        density_reasons = _episode_density_reasons(script, case, schedule)
        if density_reasons:
            score -= 6.0
            reasons.extend(density_reasons)
        else:
            score += 4.0
            reasons.append("episode_density_ok")
    return score, reasons


def _needs_repair(script, case, schedule):
    reasons = []
    for heading in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        if heading not in script:
            reasons.append(f"missing_heading:{heading}")
    for item in case.required_elements:
        if not _required_satisfied(script, item):
            reasons.append(f"missing_required:{item}")
    zh_chars = _zh_char_count(script)
    lower, upper = _length_bounds(case)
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
    reasons.extend(_episode_density_reasons(script, case, schedule))
    return bool(reasons), reasons


def _needs_density_repair(script, case, schedule):
    reasons = []
    zh_chars = _zh_char_count(script)
    lower, upper = _length_bounds(case)
    if lower and zh_chars < lower:
        reasons.append(f"too_short_after_repair:{zh_chars}")
    if upper and zh_chars > upper + 60:
        reasons.append(f"too_long_after_repair:{zh_chars}")
    expected_episodes = schedule.get("episode_count")
    if expected_episodes:
        found = _episode_label_count(script)
        if found < expected_episodes:
            reasons.append(f"episode_count_short_after_repair:{found}/{expected_episodes}")
    reasons.extend(_episode_density_reasons(script, case, schedule))
    return bool(reasons), reasons


def _accept_repair(current, candidate, case, schedule):
    if not candidate.strip():
        return False
    return _hard_constraint_badness(candidate, case, schedule) <= _hard_constraint_badness(current, case, schedule)


def _accept_density_repair(current, candidate, case, schedule):
    if not candidate.strip():
        return False
    if _zh_char_count(candidate) < _zh_char_count(current):
        return False
    return _hard_constraint_badness(candidate, case, schedule) <= _hard_constraint_badness(current, case, schedule)


def _hard_constraint_badness(script, case, schedule):
    badness = 0
    for heading in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        if heading not in script:
            badness += 200
    for item in case.required_elements:
        if not _required_satisfied(script, item):
            badness += 160
    zh_chars = _zh_char_count(script)
    lower, upper = _length_bounds(case)
    if lower and zh_chars < lower:
        badness += lower - zh_chars
    if upper and zh_chars > upper + 60:
        badness += zh_chars - upper
    if _has_meta_tail(script):
        badness += 120
    expected_episodes = schedule.get("episode_count")
    if expected_episodes:
        found = _episode_label_count(script)
        badness += max(0, expected_episodes - found) * 180
    badness += len(_episode_density_reasons(script, case, schedule)) * 140
    return badness


def _risk_route_guidance(risks):
    guidance = ["通用质量门：动机锚点、转变凭证、规则来源不能缺席"]
    if "long_serial" in risks:
        guidance.append("长剧本要有集间因果递进：每集带来新压力、新信息或新选择")
    if any(risk in risks for risk in ["external_evidence", "survival_pressure", "professional_rule"]):
        guidance.append("外部证据、专业工具或生存压力可以进入核心因果，但必须前置来源和限制")
    else:
        guidance.append("不需要外部证据的题目，禁止把调查捷径或权限突破当核心解法")
    if "single_scene_subtext" in risks:
        guidance.append("单场景用物件、沉默、视线、声音和动作时序推进，不靠外部调查")
    if "social_misunderstanding" in risks:
        guidance.append("误会按触发-误读-升级-澄清-规则更新推进")
    if "special_rule_payoff" in risks:
        guidance.append("特殊规则要有边界、代价和回收")
    return "；".join(guidance)


def _section_budget_guidance(case):
    lower, upper = _length_bounds(case)
    if not lower or not upper:
        return "篇幅预算：人物表和大纲短，分集剧情为主体。"
    target = (lower + upper) // 2
    episode_count = _episode_count(case)
    episode_bounds = _episode_bounds(case)
    intro_ratio = 0.20 if episode_count and episode_count >= 8 else 0.28
    intro_budget = max(260, int(target * intro_ratio))
    plot_budget = target - intro_budget
    if episode_count:
        per_episode = plot_budget // episode_count
        episode_hint = (
            f"共{episode_count}集，分集剧情合计约{plot_budget}字，平均每集约{per_episode}字"
        )
        if episode_bounds[0] and episode_bounds[1]:
            episode_hint += f"，单集建议{episode_bounds[0]}-{episode_bounds[1]}字"
        return (
            f"篇幅预算：目标约{target}字；标题/主题/人物表/大纲合计约{intro_budget}字以内；"
            f"{episode_hint}，每集推进不同信息，避免复述大纲。"
        )
    return (
        f"篇幅预算：目标约{target}字；标题/主题/人物表/大纲合计约{intro_budget}字以内；"
        f"分集剧情约{plot_budget}字，通常4段左右，每段推进不同信息，避免复述大纲。"
    )


def _density_contract_guidance(case, schedule):
    count = schedule.get("episode_count")
    low, high = schedule.get("episode_bounds", (None, None))
    parts = []
    if count and low and high:
        parts.append(
            f"正文密度契约：分集剧情是主体，共{count}集；每集正文约{low}-{high}个中文字符，"
            "至少包含当场动作、对白或沉默回应、内在矛盾、具体后果。"
        )
    elif count:
        parts.append(
            f"正文密度契约：分集剧情是主体，共{count}集；每集必须有当场动作、回应、内在矛盾和后果。"
        )
    else:
        parts.append("正文密度契约：分集剧情是主体，每段必须推进动作、回应、内在矛盾和后果。")
    if "automation_or_delegation" in schedule["risks"]:
        parts.append("委托边界契约：替人决定的动作必须写出授权来源、边界、越界代价和修正规则。")
    if "social_misunderstanding" in schedule["risks"]:
        parts.append("误会递进契约：误读至少经过触发、累积、升级、澄清和补救。")
    if "single_scene_subtext" in schedule["risks"]:
        parts.append("单场景契约：用物件、视线、声音、停顿和动作次序替代外部捷径。")
    return " ".join(parts)


def _episode_program_guidance(case):
    count = _episode_count(case)
    low, high = _episode_bounds(case)
    if not count:
        return "剧集约束：按用户要求安排分集。"
    length = f"；每集建议{low}-{high}字" if low and high else ""
    return f"剧集约束：最终分集剧情必须清楚标出第1集至第{count}集{length}。"


def _episode_draft_guidance(case):
    count = _episode_count(case)
    low, high = _episode_bounds(case)
    if not count:
        return "分集要求：按用户要求安排分集。"
    length = f"；每集约{low}-{high}个中文字符" if low and high else ""
    return (
        f"分集要求：分集剧情必须包含第1集到第{count}集，共{count}集{length}；"
        "每集用一段自然叙事，不能只写一句梗概。"
    )


def _has_negative_transfer(text, schedule):
    if any(risk in schedule["risks"] for risk in ["external_evidence", "survival_pressure", "professional_rule", "social_misunderstanding"]):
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
        "来源", "依据", "训练", "学习", "历史", "授权", "同意", "规则", "边界", "限制",
        "代价", "记录", "报告", "认证", "同步", "前置", "只能", "不能", "失败风险",
    ]
    capability_risk = any(
        risk in risks for risk in ["external_evidence", "professional_rule", "special_rule_payoff", "automation_or_delegation"]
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


def _length_bounds(case):
    raw = str(case.constraints.get("length_zh_chars", ""))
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


def _episode_bounds(case):
    raw = str(case.constraints.get("episode_zh_chars", "")).strip()
    if "-" not in raw:
        return None, None
    left, right = raw.split("-", 1)
    try:
        return int(left), int(right)
    except ValueError:
        return None, None


def _episode_label_count(text):
    items = _episode_body_zh_counts(text)
    if items:
        return len({number for number, _count in items if isinstance(number, int)})
    labels = set()
    for match in re.finditer(r"第\s*([0-9一二三四五六七八九十]+)\s*集", text):
        labels.add(_normalize_episode_number(match.group(1)))
    return len(labels)


def _episode_density_reasons(script, case, schedule):
    expected = schedule.get("episode_count")
    low, _high = schedule.get("episode_bounds", (None, None))
    if not expected or not low:
        return []
    counts = [
        count
        for number, count in _episode_body_zh_counts(script)
        if isinstance(number, int) and 1 <= number <= expected
    ]
    if not counts:
        return []
    reasons = []
    average = sum(counts) // len(counts)
    hard_floor = max(90, int(low * 0.75))
    hard_thin = [count for count in counts if count < hard_floor]
    soft_thin = [count for count in counts if count < low]
    if average < max(100, int(low * 0.85)):
        reasons.append(f"avg_episode_body_too_short:{average}")
    if len(hard_thin) >= 2:
        reasons.append(f"episode_body_very_thin:{len(hard_thin)}")
    if len(soft_thin) >= max(4, expected // 2) and average < int(low * 0.95):
        reasons.append(f"many_episode_bodies_below_floor:{len(soft_thin)}")
    return reasons


def _episode_body_zh_counts(text):
    segment = text
    marker = text.find("分集剧情")
    if marker >= 0:
        segment = text[marker:]
    pattern = re.compile(
        r"(?:^|\n)\s*(?:#{1,6}\s*)?(?:[-*]\s*)?(?:\*\*)?"
        r"第\s*([0-9一二三四五六七八九十]+)\s*集[^\n]*"
    )
    matches = list(pattern.finditer(segment))
    if not matches:
        return []
    by_number = {}
    order = []
    for idx, match in enumerate(matches):
        number = _normalize_episode_number(match.group(1))
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(segment)
        count = _zh_char_count(segment[start:end])
        if number not in by_number:
            order.append(number)
            by_number[number] = count
        else:
            by_number[number] = max(by_number[number], count)
    return [(number, by_number[number]) for number in order]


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
    return numerals.get(raw, raw)


def _zh_char_count(text):
    return sum(1 for char in text if "\u4e00" <= char <= "\u9fff")


def _has_meta_tail(text):
    markers = ["全文共", "控制在目标区间", "自然包含", "任务要求", "原词", "以上剧本"]
    tail = text[-220:]
    return any(marker in tail for marker in markers)


def _strip_meta_tail(text):
    lines = text.strip().splitlines()
    while lines:
        tail = lines[-1].strip()
        if not tail:
            lines.pop()
            continue
        if _has_meta_tail(tail) or re.fullmatch(r"[（(].*(全文|字|原词|要求|控制在).*[）)]", tail):
            lines.pop()
            continue
        break
    return "\n".join(lines).strip()
