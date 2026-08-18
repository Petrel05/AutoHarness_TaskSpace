from __future__ import annotations

import re

from autotts_script.workflow import WorkflowResult


NAME = "search_workflow_v5"


SYSTEM = (
    "你是中文短剧编剧，但本workflow要求你先做可验证的故事搜索，再写最终稿。"
    "你重视人物动机连续、因果账本、关键道具铺垫、转折回收和可拍性。"
    "输出中文，严格遵守用户硬约束。"
)


def run(case, llm, beta, ctx):
    schedule = _schedule(beta)
    ctx.record("search_start", schedule=schedule, learning_source="real_judge_v75_baseline")

    raw_candidates = llm.complete(
        system=SYSTEM,
        user=_capsule_prompt(case, schedule),
        temperature=schedule["plan_temperature"],
        max_tokens=None,
        purpose="search_v5_compact_capsule_candidates",
    )
    candidate_texts = _parse_candidates(raw_candidates)
    if not candidate_texts:
        candidate_texts = [{"mode": "fallback", "text": raw_candidates.strip()}]

    plans = []
    for item in candidate_texts[: schedule["max_candidates"]]:
        text = item["text"]
        score, reasons = _score_blueprint(text, case)
        plan = {"mode": item["mode"], "text": text, "score": score, "reasons": reasons}
        plans.append(plan)
        ctx.record(
            "search_candidate",
            stage="capsule",
            mode=item["mode"],
            score=round(score, 3),
            reasons=reasons,
            chars=len(text),
        )

    selected_plan = max(plans, key=lambda item: item["score"])
    ctx.record(
        "search_select",
        stage="capsule",
        selected_mode=selected_plan["mode"],
        selected_score=round(selected_plan["score"], 3),
        candidates=[
            {"mode": item["mode"], "score": round(item["score"], 3), "reasons": item["reasons"]}
            for item in plans
        ],
    )

    draft_prompt = _draft_prompt(case, selected_plan["text"], schedule)
    draft = llm.complete(
        system=SYSTEM,
        user=draft_prompt,
        temperature=schedule["draft_temperature"],
        max_tokens=None,
            purpose="search_v5_expand_selected_capsule",
    ).strip()
    draft = _strip_meta_tail(draft)
    ctx.record("draft_done", chars=len(draft), zh_chars=_zh_char_count(draft))

    needs_repair, repair_reasons = _needs_repair(draft, case)
    script = draft
    if needs_repair:
        ctx.record("repair_needed", reasons=repair_reasons)
        script = llm.complete(
            system=SYSTEM,
            user=_repair_prompt(case, selected_plan["text"], draft, repair_reasons),
            temperature=0.35,
            max_tokens=None,
            purpose="search_v5_targeted_repair",
        ).strip()
        script = _strip_meta_tail(script)
        ctx.record("repair_done", chars=len(script), zh_chars=_zh_char_count(script))

    final_score, final_reasons = _score_script_surface(script, case)
    ctx.record(
        "search_final_verifier",
        score=round(final_score, 3),
        reasons=final_reasons,
        zh_chars=_zh_char_count(script),
    )

    return WorkflowResult(
        script=script,
        metadata={
            "strategy": "short_capsule_search_with_soft_semantic_required_matching",
            "schedule": schedule,
            "selected_plan": {
                "mode": selected_plan["mode"],
                "score": selected_plan["score"],
                "reasons": selected_plan["reasons"],
            },
            "plan_candidates": [
                {"mode": item["mode"], "score": item["score"], "reasons": item["reasons"]}
                for item in plans
            ],
            "final_surface_score": final_score,
            "final_surface_reasons": final_reasons,
        },
    )


def diagnose(case, llm, beta, ctx, stage="blueprint"):
    if stage != "blueprint":
        return run(case, llm, beta, ctx)
    schedule = _schedule(beta)
    raw = llm.complete(
        system=SYSTEM,
        user=_capsule_prompt(case, schedule),
        temperature=schedule["plan_temperature"],
        max_tokens=None,
        purpose="search_v5_diagnose_capsules",
    )
    parsed = _parse_candidates(raw)
    text = parsed[0]["text"] if parsed else raw.strip()
    mode = parsed[0]["mode"] if parsed else "fallback"
    score, reasons = _score_blueprint(text, case)
    ctx.record("diagnose_capsule", mode=mode, score=round(score, 3), reasons=reasons)
    return WorkflowResult(
        script=text,
        metadata={"stage": "blueprint", "mode": mode, "surface_score": score, "reasons": reasons},
    )


def _schedule(beta):
    beta = max(0.25, min(2.0, float(beta)))
    if beta < 0.8:
        modes = ["continuity", "character"]
    elif beta < 1.25:
        modes = ["continuity", "character", "twist"]
    else:
        modes = ["continuity", "character", "twist", "plausibility"]
    return {
        "beta": beta,
        "plan_modes": modes,
        "max_candidates": min(len(modes), 2 if beta < 0.8 else 3),
        "plan_temperature": max(0.45, 0.78 - 0.08 * beta),
        "draft_temperature": max(0.45, 0.72 - 0.07 * beta),
        "target_scene_hint": "4-5个短情节段为默认参考，单一场景题可写4个心理/动作节点",
        "repair": "top_up_missing_or_short_only; synonym_required_matching; compress only when extreme",
    }


def _capsule_prompt(case, schedule):
    lower, upper = _length_bounds(case)
    length_line = (
        f"最终稿中文字符范围：{lower}-{upper}。"
        if lower and upper
        else "最终稿篇幅按用户要求控制。"
    )
    risk_profile = _risk_profile(case)
    required = "、".join(case.required_elements) or "无额外必备元素"
    return (
        "请一次性输出短候选capsule，供workflow剪枝选择；不要写最终剧本。\n"
        "强制短输出：只写2个候选；每个候选正好6行；每行不超过32个中文字符。"
        "不得解释，不得扩写场面。\n"
        f"候选模式：{schedule['plan_modes']}\n"
        f"题型风险：{risk_profile}\n"
        f"体裁：{case.genre}\n"
        f"主题线索：{case.theme}\n"
        f"用户要求：{case.user_prompt}\n"
        f"必备元素（最终稿要自然出现这些原词）：{required}\n"
        f"{length_line}\n"
        "每个候选格式：\n"
        "[CANDIDATE:模式名]\n"
        "命题：...\n"
        "人物：欲望/压力/触发/选择\n"
        "因果：道具或证据的铺垫->回收\n"
        "转折：线索A->回收A；线索B->回收B\n"
        "场次：4节点，每节点=行动/冲突/信息/后果\n"
        "风险：矛盾；情绪跳；证据弱\n"
        "[/CANDIDATE]\n"
        "不要输出候选之外的解释。\n"
        "<CANDIDATES>\n"
    )


def _draft_prompt(case, plan, schedule):
    lower, upper = _length_bounds(case)
    target = (lower + upper) // 2 if lower and upper else None
    exact_required = "、".join(case.required_elements) or "无额外必备元素"
    risk_profile = _risk_profile(case)
    safety_line = _safety_evidence_guidance(case)
    length_guidance = (
        f"最终稿中文字符必须在{lower}-{upper}之间，目标约{target}；宁可接近上限也不要低于下限。"
        if target
        else "最终稿篇幅适中，避免过短或散漫。"
    )
    return (
        "请根据已选蓝图写最终中文短剧。不要输出蓝图分析，只输出最终稿。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"题型风险：{risk_profile}\n"
        f"安全与证据约束：{safety_line}\n"
        f"{length_guidance}\n"
        "必须包含并按顺序呈现：标题、具体主题、人物表、故事大纲、分集剧情。\n"
        f"必备元素原词要自然出现：{exact_required}。\n"
        "分集剧情是主体，每个情节段必须包含行动、冲突变化、新信息或选择、后果。"
        "人物表中的设定必须在分集剧情中保持一致；关键道具、规则、技术动作、医学/安全细节必须先铺垫再使用。"
        "结尾反转只能回收蓝图中的前置线索，不能新增核心规则或新身份。\n"
        "如果是单一场景或极简心理题，不要为了凑情节换场景；用餐具、呼吸、停顿、视线、环境声和微动作增加密度。\n"
        "每次人物情绪转变都用三拍完成：外部刺激 -> 身体/动作反应 -> 新选择；避免一句话突然转变。"
        "主要人物的内在矛盾必须在剧情行动中出现，不能只写在人物表。"
        "若角色从愤怒/拒绝转向接受，必须给一个可见触发物：消息、回忆、证据、动作或代价。"
        "相邻情节段不要重复同一种抽象描写，优先用不同动作和物件承载关系变化。"
        "不要写字数统计、原词清单、任务完成说明或任何括号里的元说明。\n"
        "已选capsule如下：\n"
        f"{plan}\n"
    )


def _repair_prompt(case, plan, draft, reasons):
    lower, upper = _length_bounds(case)
    length_guidance = (
        f"修复后中文字符保持在{lower}-{upper}之间，目标靠近{(lower + upper) // 2}，不要低于下限。"
        if lower and upper
        else "修复后篇幅适中。"
    )
    if any(str(reason).startswith("too_short") for reason in reasons):
        mode_line = (
            "本次主要做长度补写：保留原有结构，在分集剧情中增加微动作、因果解释、人物反应、环境细节。"
            "不要删减已有内容。"
        )
    elif any(str(reason).startswith("too_long") for reason in reasons):
        mode_line = (
            "本次只做轻度压缩：删重复解释，不要压缩关键场次、人物反应或分集剧情主体。"
            "压缩后仍必须高于长度下限。"
        )
    else:
        mode_line = "本次只补齐缺失标题、必备原词或明显格式问题。"
    return (
        "下面的剧本需要保守修复。只输出修复后的最终稿，不要解释。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"修复原因：{reasons}\n"
        f"{length_guidance}\n"
        f"{mode_line}\n"
        "保留原稿核心人物、事件、真相和情感走向；只补齐格式、长度、必备元素、前后矛盾或缺铺垫处。"
        "禁止新增改变真相的新机制、新身份、新责任方。\n"
        "不得添加字数统计、原词清单、任务完成说明或括号里的元说明。"
        "若补写人物变化，使用外部刺激、身体反应、新选择三拍，不要突然顿悟。\n"
        "已选capsule：\n"
        f"{plan}\n\n"
        "待修复稿：\n"
        f"{draft}\n"
    )


def _score_blueprint(text, case):
    score = 0.0
    reasons = []
    required_sections = ["命题", "人物", "因果", "转折", "场次", "风险"]
    for section in required_sections:
        if section in text:
            score += 4.0
            reasons.append(f"has:{section}")
        else:
            score -= 3.0
            reasons.append(f"missing:{section}")
    for item in case.required_elements:
        if item and _required_satisfied(text, item):
            score += 2.0
            reasons.append(f"required:{item}")
        elif item:
            score -= 2.5
            reasons.append(f"missing_required:{item}")
    payoff_markers = _count_any(text, ["回收", "铺垫", "前置线索", "后果", "代价"])
    score += min(10.0, payoff_markers * 1.2)
    transition_markers = _count_any(text, ["转变", "选择", "压力", "恐惧", "欲望", "动机"])
    score += min(8.0, transition_markers * 1.0)
    scene_count = len(re.findall(r"(?:场次|第[一二三四五六七八九十]+[段集幕场])", text))
    if scene_count >= 4 or re.search(r"[四4五5]个(?:左右)?节点", text):
        score += 5.0
        reasons.append(f"scene_count:{scene_count}")
    else:
        score -= 4.0
        reasons.append(f"low_scene_count:{scene_count}")
    if len(text) < 350:
        score -= 6.0
        reasons.append("too_short_blueprint")
    if any(word in text for word in ["情绪跳", "重复表达", "前后矛盾", "证据弱", "可信度"]):
        score += 3.0
        reasons.append("has_real_feedback_risk_checks")
    return score, reasons[:14]


def _score_script_surface(script, case):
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
        if item and _required_satisfied(script, item):
            score += 2.0
            reasons.append(f"required:{item}")
        elif item:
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
    elif upper and zh_chars > int(upper * 1.15):
        score -= 4.0
        reasons.append(f"too_long:{zh_chars}")
    if _count_episode_units(script) >= 4:
        score += 4.0
        reasons.append("episode_units_ok")
    else:
        score -= 3.0
        reasons.append("few_episode_units")
    if _has_meta_tail(script):
        score -= 5.0
        reasons.append("has_meta_tail")
    return score, reasons


def _needs_repair(script, case):
    reasons = []
    for heading in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        if heading not in script:
            reasons.append(f"missing_heading:{heading}")
    for item in case.required_elements:
        if item and not _required_satisfied(script, item):
            reasons.append(f"missing_required:{item}")
    zh_chars = _zh_char_count(script)
    lower, upper = _length_bounds(case)
    if lower and zh_chars < lower:
        reasons.append(f"too_short:{zh_chars}")
    if upper and zh_chars > int(upper * 1.35):
        reasons.append(f"too_long:{zh_chars}")
    if _count_episode_units(script) < 4 and not _is_single_scene_case(case):
        reasons.append("few_episode_units")
    if _has_meta_tail(script):
        reasons.append("meta_tail")
    return bool(reasons), reasons


def _parse_candidates(text):
    candidates = []
    pattern = re.compile(
        r"\[CANDIDATE:([^\]]+)\]\s*(.*?)\s*\[/CANDIDATE\]",
        flags=re.S,
    )
    for match in pattern.finditer(text):
        mode = match.group(1).strip()
        body = match.group(2).strip()
        if body:
            candidates.append({"mode": mode, "text": body})
    if candidates:
        return candidates
    inner = _extract_tag(text, "CANDIDATES") or text
    chunks = re.split(r"\n\s*(?=核心命题[:：])", inner)
    for idx, chunk in enumerate(chunks, start=1):
        chunk = chunk.strip()
        if "核心命题" in chunk:
            candidates.append({"mode": f"chunk_{idx}", "text": chunk})
    return candidates


def _risk_profile(case):
    text = " ".join([case.genre, case.theme, case.user_prompt, " ".join(case.required_elements)])
    risks = []
    if _is_single_scene_case(case):
        risks.append("single_scene_subtext_density")
    if any(word in text for word in ["求生", "太空", "氧气", "法律", "医学", "算法", "科技", "灾难"]):
        risks.append("plausibility_and_evidence_chain")
    if any(word in text for word in ["心理", "家庭", "老人", "关系", "沉默", "陪伴"]):
        risks.append("character_transition_continuity")
    if any(word in text for word in ["悬疑", "警告", "消失", "谜", "监控", "报警", "反转"]):
        risks.append("twist_setup_payoff")
    return risks or ["general_causality_character_theme"]


def _safety_evidence_guidance(case):
    text = " ".join([case.genre, case.theme, case.user_prompt, " ".join(case.required_elements)])
    guidance = []
    if any(word in text for word in ["孕", "老人", "儿童", "病人", "医疗", "疲劳", "求生", "电梯"]):
        guidance.append("弱势或受困角色行动要写保护步骤、节奏和风险控制")
    if any(word in text for word in ["AI", "智能", "算法", "科技", "太空", "氧气", "监控", "文件", "电梯"]):
        guidance.append("技术推理优先来自日志、传感器、屏幕记录、既有规则，不靠突然出现的神奇读数")
    if any(word in text for word in ["喜剧", "误会", "公关", "助手", "社交"]):
        guidance.append("连锁误会要按触发-误读-升级-澄清阶梯推进，结尾保留轻松反思")
    return "；".join(guidance) if guidance else "关键解决手段必须提前铺垫并说明限制"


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
        "合作": ["协作", "配合", "共同", "一起", "接力", "分工"],
        "脱险": ["逃生", "逃出", "脱困", "获救", "离开", "爬出", "救援"],
        "被困": ["困在", "困住", "卡在", "困于"],
        "人物": ["角色", "众人", "两人", "三人", "四人", "五人"],
        "冲突": ["争执", "争吵", "对立", "矛盾", "误会"],
        "智能": ["AI", "算法"],
        "助手": ["助理", "音箱", "Agent", "代理"],
        "自主": ["自动", "自行", "擅自"],
        "决策": ["决定", "处理", "判断"],
        "轻松": ["幽默", "好笑", "无奈", "喜剧"],
        "反思": ["醒悟", "意识到", "重新约定", "规则"],
        "细节": ["动作", "物件", "停顿", "眼神"],
        "暗示": ["透露", "指向", "埋下", "线索"],
        "转折": ["变化", "反转", "转变"],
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
    ]
    chunks = [word for word in known if word in item]
    if chunks:
        return chunks
    return [item[idx : idx + 2] for idx in range(0, len(item), 2)]


def _is_single_scene_case(case):
    text = " ".join([case.genre, case.user_prompt, " ".join(case.required_elements)])
    return any(word in text for word in ["单一场景", "极简", "餐桌", "沉默"])


def _has_meta_tail(text):
    markers = ["全文共", "控制在目标区间", "自然包含", "任务要求", "原词"]
    tail = text[-180:]
    return any(marker in tail for marker in markers)


def _strip_meta_tail(text):
    stripped = text.strip()
    lines = stripped.splitlines()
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


def _zh_char_count(text):
    return sum(1 for char in text if "\u4e00" <= char <= "\u9fff")


def _count_any(text, needles):
    return sum(text.count(needle) for needle in needles)


def _count_episode_units(text):
    tail = text.split("分集剧情", 1)[-1] if "分集剧情" in text else text
    patterns = [
        r"第[一二三四五六七八九十]+[集段幕场]",
        r"情节[一二三四五六七八九十]+",
        r"场次[一二三四五六七八九十]+",
        r"\n[一二三四五六七八九十][、.．]",
        r"\n\d+[、.．]",
    ]
    return sum(len(re.findall(pattern, tail)) for pattern in patterns)
