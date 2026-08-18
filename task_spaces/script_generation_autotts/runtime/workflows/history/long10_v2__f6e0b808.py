from __future__ import annotations

import re

from autotts_script.workflow import WorkflowResult


NAME = "long10_v2"


SYSTEM = (
    "你是中文短剧编剧。这个workflow来自真实judge反馈："
    "常见扣分点是铺垫不足、人物转变过快、技术/道具可信度弱、"
    "单场景时序矛盾、AI/社交误会升级缺少累积。"
    "最新真实反馈显示：冲突方需要当下动机锚点，重要转向需要可见凭证，"
    "AI/奇幻/专业能力需要来源和边界。"
    "放宽字数后的long10真实重评只支持一个跨case机制："
    "重要转向或后果需要早期可见信号、中段累积和后段兑现。"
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
    "special_capability_without_source_or_boundary",
]


RELAXED_V1_MECHANISM = [
    "foreshadow_payoff_cross_case",
    "important_turn_needs_early_visible_signal",
    "payoff_needs_midpoint_accumulation_not_late_explanation",
]


def run(case, llm, beta, ctx):
    schedule = _schedule(case, beta)
    ctx.record(
        "search_start",
        schedule=schedule,
        learning_source=(
            "panel5_search_v1_judged + panel5_search_real_v2_judged + "
            "panel2_search_real_v3_judged_039_040 + long10_prompt_panel3 + "
            "long10_v1_rejudge_relaxed_length"
        ),
        real_v1_failures=REAL_V1_FAILURES,
        relaxed_v1_mechanism=RELAXED_V1_MECHANISM,
    )

    raw_programs = llm.complete(
        system=SYSTEM,
        user=_program_prompt(case, schedule),
        temperature=schedule["program_temperature"],
        max_tokens=None,
        purpose="long10_v2_program_candidates",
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
        purpose="long10_v2_expand_program",
    ).strip()
    draft = _strip_meta_tail(draft)
    ctx.record("draft_done", chars=len(draft), zh_chars=_zh_char_count(draft))

    script = draft
    needs_repair, repair_reasons = _needs_repair(script, case, schedule)
    if needs_repair:
        ctx.record("repair_needed", reasons=repair_reasons)
        script = llm.complete(
            system=SYSTEM,
            user=_repair_prompt(case, selected["text"], script, repair_reasons, schedule),
            temperature=0.28,
            max_tokens=None,
            purpose="long10_v2_targeted_repair",
        ).strip()
        script = _strip_meta_tail(script)
        ctx.record("repair_done", chars=len(script), zh_chars=_zh_char_count(script))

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
            "strategy": "long10_v2_dynamic_long_serial_with_payoff_lattice_selection",
            "mechanism_update": "relaxed_v1_cross_case_foreshadow_payoff_lattice",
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
        purpose="long10_v2_diagnose_programs",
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
    if any(risk in risks for risk in ["tech_evidence", "survival_safety", "space_pressure"]):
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
        "payoff_lattice": bool(episode_count and episode_count >= 8),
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
        "本轮只根据放宽字数后的真实跨case证据强化一个通用机制："
        "重要转向、误会升级、关系变化、规则后果或救援/失败结果，"
        "必须有早期可见信号、中段累积和后段兑现；不要修具体题材。\n"
        "同时吸收真实v2退化：不要把技术证据机制迁移到不需要技术的心理/关系题；"
        "不要为了显得复杂而新增手机解锁、监控、日志等高风险证据。\n"
        "每个候选最多10行，每行不超过48个中文字符；不要扩写场面。\n"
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
        "铺垫兑现账本：转折A(第x集)->前置信号(第a集)->中段累积(第b集)->兑现行动(第x集)\n"
        "证据道具：只用本题自然需要的证据；来源->限制->可信使用->代价\n"
        "规则来源：AI/奇幻/专业能力的依据、边界、失败风险\n"
        "剧集链：按要求集数规划，每集=行动/冲突/信息/后果\n"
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
    return (
        "请根据已选故事程序写最终中文短剧，只输出最终稿。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{schedule['risks']}\n"
        f"风险路由：{route_line}\n"
        f"{length_line}\n"
        f"{budget_line}\n"
        f"{episode_line}\n"
        "必须按顺序包含：标题、具体主题、人物表、故事大纲、分集剧情。\n"
        f"必备元素要自然进入剧情因果：{required}。\n"
        "严格避免真实v1扣分点：\n"
        "1. 所有后段揭示、道具、企划、锁死、自动回复、救援信号都必须在前文有可见伏笔。\n"
        "1a. 根据long10放宽字数后的真实重评：关键转向不能只在转折集临时解释；"
        "要先给早期微信号，再给中段压力或误读累积，最后兑现为行动、代价或规则更新。\n"
        "2. 冲突开始前给关键冲突方一个当下动机锚点：压力、欲望、误会或恐惧。\n"
        "3. 人物从攻击/拒绝/误解转向合作/理解，必须有触发物、身体反应、犹豫代价和具体补救行动。\n"
        "4. AI/奇幻/专业能力、自动动作和特殊规则必须有一句自然说明：训练/授权/规则来源、边界或失败风险。\n"
        "5. 只有技术/求生/太空题才使用日志、传感器、线路、解锁等技术证据；其他题优先用可见物件、动作、环境声。\n"
        "6. 关系/心理/单场景题不要新增复杂设备证据；若出现手机，只能作为可见震动、来电或屏幕提示，不能靠未铺垫的解锁破案。\n"
        "7. 单一场景题保持动作时序：事件发生顺序必须线性清楚，同一动作不要重复。\n"
        "8. AI/社交误会要有累积阶梯：至少两次误读或冷落后才升级，和解要有具体道歉/规则更新。\n"
        "9. 对白要体现人物声纹，不只是传递信息。\n"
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
        "如果补写长线转向，优先补早期可见信号和中段累积，不只在转折处加解释。"
        "如果补写动机，只加当下压力/欲望/恐惧，不改剧情方向。"
        "如果补写AI/奇幻/专业能力，只补来源、边界或授权，不新增复杂谜题。"
        "如果补技术动作，只在技术/求生/太空题中补来源、限制和安全材料；"
        "关系/心理题不要新增手机解锁、监控、日志等技术解法。"
        "如果超长，优先压缩大纲复述、重复环境描写和解释性句子。"
        "不要添加元说明。\n"
        "已选故事程序：\n"
        f"{program}\n\n"
        "待修复稿：\n"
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
    sections = ["命题", "动机锚点", "人物转变", "证据道具", "规则来源", "剧集链", "对白声纹", "风险闸门"]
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
    if any(risk in schedule["risks"] for risk in ["tech_evidence", "survival_safety", "space_pressure"]) and any(
        word in text for word in ["日志", "传感器", "安全", "限制", "专业"]
    ):
        score += 3.0
        reasons.append("evidence_safety_guard")
    payoff_score, payoff_reasons = _score_payoff_lattice(text, schedule)
    score += payoff_score
    reasons.extend(payoff_reasons)
    if _has_negative_transfer(text, schedule):
        score -= 6.0
        reasons.append("negative_transfer_risk")
    if _has_special_capability_source_missing(text, schedule):
        score -= 5.0
        reasons.append("special_capability_source_missing")
    return score, reasons[:16]


def _score_payoff_lattice(text, schedule):
    if not schedule.get("payoff_lattice"):
        if "伏笔回收" in text or "铺垫兑现" in text:
            return 1.0, ["payoff_lattice_optional"]
        return 0.0, []
    section = _extract_named_section(text, ["铺垫兑现账本", "伏笔回收"])
    if not section:
        return -7.0, ["missing_payoff_lattice"]
    score = 0.0
    reasons = []
    arrow_count = section.count("->") + section.count("→")
    episode_refs = len(re.findall(r"第\s*[0-9一二三四五六七八九十]+\s*集", section))
    if arrow_count >= 2:
        score += 4.0
        reasons.append("payoff_chain_arrows")
    else:
        score -= 3.0
        reasons.append("payoff_chain_too_implicit")
    if episode_refs >= 3:
        score += 4.0
        reasons.append("payoff_episode_anchored")
    else:
        score -= 3.0
        reasons.append("payoff_episode_underanchored")
    early_terms = ["前置", "前文", "早期", "第1集", "第2集", "第3集", "前置信号"]
    mid_terms = ["中段", "累积", "升级", "反复", "加压", "误读"]
    late_terms = ["兑现", "回收", "行动", "代价", "规则更新", "补救"]
    if any(term in section for term in early_terms):
        score += 2.0
        reasons.append("payoff_has_early_signal")
    else:
        score -= 2.0
        reasons.append("payoff_missing_early_signal")
    if any(term in section for term in mid_terms):
        score += 2.0
        reasons.append("payoff_has_mid_accumulation")
    else:
        score -= 2.0
        reasons.append("payoff_missing_mid_accumulation")
    if any(term in section for term in late_terms):
        score += 2.0
        reasons.append("payoff_has_late_action")
    else:
        score -= 2.0
        reasons.append("payoff_missing_late_action")
    if any(term in section for term in ["突然", "临时", "直接解释", "忽然"]):
        score -= 3.0
        reasons.append("payoff_late_explanation_risk")
    return score, reasons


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
    return bool(reasons), reasons


def _risk_route_guidance(risks):
    guidance = ["通用质量门：动机锚点、转变凭证、规则来源不能缺席"]
    if "long_serial" in risks:
        guidance.append("长剧本要有集间因果递进：每集带来新压力、新信息或新选择")
    if any(risk in risks for risk in ["tech_evidence", "survival_safety", "space_pressure"]):
        guidance.append("技术/求生证据允许使用日志、传感器、工具和专业解释，但必须前置来源和限制")
    else:
        guidance.append("非技术题禁止把日志、解锁、监控等复杂证据当核心解法")
    if "single_scene_subtext" in risks:
        guidance.append("单场景用物件、沉默、视线、声音和动作时序推进，不靠外部调查")
    if "social_misunderstanding" in risks:
        guidance.append("误会按触发-误读-升级-澄清-规则更新推进")
    if "fantasy_rule_payoff" in risks:
        guidance.append("奇幻规则要有边界、代价和温柔回收")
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
    if any(risk in schedule["risks"] for risk in ["tech_evidence", "survival_safety", "space_pressure", "social_misunderstanding"]):
        return False
    risky_terms = ["解锁", "密码", "指纹", "监控", "日志", "传感器", "数据记录", "定位"]
    return any(term in text for term in risky_terms)


def _has_special_capability_source_missing(text, schedule):
    risks = schedule["risks"]
    capability_terms = [
        "AI", "智能", "助手", "算法", "自动回复", "自主决策", "系统",
        "奇幻", "平行时空", "循环", "时间", "专业", "医生", "传感器", "日志", "监控",
    ]
    source_terms = [
        "来源", "依据", "训练", "学习", "历史", "授权", "同意", "规则", "边界", "限制",
        "代价", "记录", "报告", "认证", "同步", "前置", "只能", "不能", "失败风险",
    ]
    capability_risk = any(
        risk in risks for risk in ["tech_evidence", "survival_safety", "space_pressure", "social_misunderstanding", "fantasy_rule_payoff"]
    )
    has_capability = capability_risk or any(term in text for term in capability_terms)
    if not has_capability:
        return False
    return not any(term in text for term in source_terms)


def _risk_profile(case):
    text = " ".join([case.genre, case.theme, case.user_prompt, " ".join(case.required_elements)])
    risks = []
    if any(word in text for word in ["单一场景", "极简", "餐桌", "沉默"]):
        risks.append("single_scene_subtext")
    if any(word in text for word in ["求生", "电梯", "灾难", "孕", "老人", "哮喘"]):
        risks.append("survival_safety")
    if any(word in text for word in ["太空", "太空站", "空间站"]):
        risks.append("space_pressure")
    if any(word in text for word in ["AI", "智能", "算法", "科技", "文件", "监控", "氧气", "电梯"]):
        risks.append("tech_evidence")
    if any(word in text for word in ["喜剧", "助手", "误会", "社交", "公关"]):
        risks.append("social_misunderstanding")
    if any(word in text for word in ["奇幻", "平行时空", "照相馆", "温柔反转"]):
        risks.append("fantasy_rule_payoff")
    return risks or ["general_character_causality"]


def _required_satisfied(text, item):
    if not item:
        return True
    if item in text:
        return True
    chunks = _semantic_chunks(item)
    if not chunks:
        return False
    hits = sum(1 for chunk in chunks if _token_hit(text, chunk))
    return hits >= max(1, len(chunks) - 1)


def _token_hit(text, chunk):
    if chunk in text:
        return True
    aliases = {
        "合作": ["协作", "配合", "共同", "一起", "接力", "分工", "互相帮"],
        "脱险": ["逃生", "逃出", "脱困", "获救", "离开", "爬出", "救援"],
        "被困": ["困在", "困住", "卡在", "困于", "困入"],
        "人物": ["角色", "众人", "两人", "三人", "四人", "五人"],
        "冲突": ["争执", "争吵", "对立", "矛盾", "误会", "质问"],
        "智能": ["AI", "算法"],
        "助手": ["助理", "音箱", "Agent", "代理", "小智", "小清"],
        "自主": ["自动", "自行", "擅自", "主动"],
        "决策": ["决定", "处理", "判断", "选择"],
        "轻松": ["幽默", "好笑", "无奈", "喜剧"],
        "反思": ["醒悟", "意识到", "重新约定", "规则", "学会"],
        "细节": ["动作", "物件", "停顿", "眼神", "声音"],
        "暗示": ["透露", "指向", "埋下", "线索", "伏笔"],
        "转折": ["变化", "反转", "转变"],
        "温柔": ["暖", "柔和", "珍惜", "陪伴"],
        "十集": ["10集", "第10集", "十集"],
        "压力": ["危机", "紧张", "倒计时", "困境"],
        "递进": ["升级", "推进", "累积", "层层"],
        "微动作": ["小动作", "动作", "停顿", "眼神", "夹菜"],
        "喜剧": ["幽默", "好笑", "尴尬", "反差"],
        "反差": ["尴尬", "误会", "笑点"],
        "克制": ["含蓄", "留白", "不说教"],
    }
    return any(alias in text for alias in aliases.get(chunk, []))


def _semantic_chunks(item):
    item = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", str(item))
    if len(item) <= 2:
        return [item] if item else []
    known = [
        "电梯", "被困", "人物", "冲突", "合作", "脱险", "智能", "助手", "自主", "决策",
        "连锁", "误会", "轻松", "反思", "单一", "场景", "餐桌", "沉默", "细节", "暗示",
        "关系", "转折", "氧气", "报警", "信任", "危机", "高压", "雨天", "照相馆", "平行", "时空",
        "温柔", "反转", "太空", "站", "十集", "压力", "递进", "微动作", "喜剧", "反差", "克制",
    ]
    chunks = [word for word in known if word in item]
    if chunks:
        return chunks
    return [item[idx : idx + 2] for idx in range(0, len(item), 2)]


def _extract_tag(text, tag):
    match = re.search(rf"<{tag}>\s*(.*?)\s*</{tag}>", text, flags=re.S)
    if match:
        return match.group(1).strip()
    return ""


def _extract_named_section(text, names):
    for name in names:
        pattern = rf"{re.escape(name)}\s*[:：]\s*(.*?)(?=\n\s*[\u4e00-\u9fffA-Za-z0-9/]+[:：]|\Z)"
        match = re.search(pattern, text, flags=re.S)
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
    labels = set()
    for match in re.finditer(r"第\s*([0-9一二三四五六七八九十]+)\s*集", text):
        labels.add(_normalize_episode_number(match.group(1)))
    return len(labels)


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
