from __future__ import annotations

import re

from autotts_script.workflow import WorkflowResult


NAME = "search_workflow_v1"


SYSTEM = (
    "你是中文短剧编剧，但本workflow要求你先做可验证的故事搜索，再写最终稿。"
    "你重视人物动机连续、因果账本、关键道具铺垫、转折回收和可拍性。"
    "输出中文，严格遵守用户硬约束。"
)


def run(case, llm, beta, ctx):
    schedule = _schedule(beta)
    ctx.record("search_start", schedule=schedule, learning_source="real_judge_v75_baseline")

    plans = []
    for mode in schedule["plan_modes"]:
        prompt = _blueprint_prompt(case, mode, schedule)
        raw = llm.complete(
            system=SYSTEM,
            user=prompt,
            temperature=schedule["plan_temperature"],
            max_tokens=None,
            purpose=f"search_v1_blueprint_{mode}",
        )
        text = _extract_tag(raw, "BLUEPRINT") or raw.strip()
        score, reasons = _score_blueprint(text, case)
        plan = {"mode": mode, "text": text, "score": score, "reasons": reasons}
        plans.append(plan)
        ctx.record(
            "search_candidate",
            stage="blueprint",
            mode=mode,
            score=round(score, 3),
            reasons=reasons,
            chars=len(text),
        )

    selected_plan = max(plans, key=lambda item: item["score"])
    ctx.record(
        "search_select",
        stage="blueprint",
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
        purpose="search_v1_expand_selected_blueprint",
    ).strip()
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
            purpose="search_v1_conservative_repair",
        ).strip()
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
            "strategy": "ledger_blueprint_search_then_expand",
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
    mode = schedule["plan_modes"][0]
    raw = llm.complete(
        system=SYSTEM,
        user=_blueprint_prompt(case, mode, schedule),
        temperature=schedule["plan_temperature"],
        max_tokens=None,
        purpose=f"search_v1_diagnose_blueprint_{mode}",
    )
    text = _extract_tag(raw, "BLUEPRINT") or raw.strip()
    score, reasons = _score_blueprint(text, case)
    ctx.record("diagnose_blueprint", mode=mode, score=round(score, 3), reasons=reasons)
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
        "plan_temperature": max(0.45, 0.78 - 0.08 * beta),
        "draft_temperature": max(0.45, 0.72 - 0.07 * beta),
        "target_scene_hint": "4-5个短情节段为默认参考，若任务更适合可调整",
        "repair": "hard_constraints_and_ledger_consistency",
    }


def _blueprint_prompt(case, mode, schedule):
    lower, upper = _length_bounds(case)
    length_line = (
        f"最终稿中文字符范围：{lower}-{upper}。"
        if lower and upper
        else "最终稿篇幅按用户要求控制。"
    )
    mode_focus = {
        "continuity": "优先消除前后矛盾：人物设定、恐惧/欲望、道具能力、解决方案必须前后一致。",
        "character": "优先强化人物变化：每个关键转变都要由压力、选择、代价或补救行动触发。",
        "twist": "优先设计转折悬念：反转必须有至少两个前置线索，结尾不能突然新增规则。",
        "plausibility": "优先检查可拍性和现实/类型合理性：工具、医学、安全、技术动作都要有可信来源。",
    }.get(mode, "综合优化故事完整性。")
    return (
        "请只输出一个创作蓝图，放在<BLUEPRINT>和</BLUEPRINT>之间，不写最终剧本。\n"
        f"搜索模式：{mode}。{mode_focus}\n"
        f"体裁：{case.genre}\n"
        f"主题线索：{case.theme}\n"
        f"用户要求：{case.user_prompt}\n"
        f"硬约束：{case.constraints}\n"
        f"{length_line}\n"
        "请在蓝图中包含这些小标题：\n"
        "1. 核心命题：一句话说明主题与情绪落点。\n"
        "2. 人物状态账本：每个主要人物写初始欲望/恐惧、外部压力、转变触发、最终选择；避免后文改变设定。\n"
        "3. 因果与道具账本：列出关键证据、道具、技能、规则、资源的首次出现、限制、回收方式；禁止无铺垫救场。\n"
        "4. 转折铺垫账本：至少三组“前置线索 -> 后文回收”。\n"
        f"5. 场次链：{schedule['target_scene_hint']}；每段写场景行动、冲突变化、新信息、人物选择、后果。\n"
        "6. 风险自检：列出最可能被专家扣分的三类风险和预防方式。\n"
        "必备元素必须进入情节因果，不要只点名。\n"
        "<BLUEPRINT>\n"
    )


def _draft_prompt(case, plan, schedule):
    lower, upper = _length_bounds(case)
    target = (lower + upper) // 2 if lower and upper else None
    length_guidance = (
        f"最终稿中文字符必须在{lower}-{upper}之间，目标约{target}。"
        if target
        else "最终稿篇幅适中，避免过短或散漫。"
    )
    return (
        "请根据已选蓝图写最终中文短剧。不要输出蓝图分析，只输出最终稿。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"{length_guidance}\n"
        "必须包含并按顺序呈现：标题、具体主题、人物表、故事大纲、分集剧情。\n"
        "分集剧情是主体，每个情节段必须包含行动、冲突变化、新信息或选择、后果。"
        "人物表中的设定必须在分集剧情中保持一致；关键道具、规则、技术动作、医学/安全细节必须先铺垫再使用。"
        "结尾反转只能回收蓝图中的前置线索，不能新增核心规则或新身份。\n"
        "已选蓝图如下：\n"
        f"{plan}\n"
    )


def _repair_prompt(case, plan, draft, reasons):
    lower, upper = _length_bounds(case)
    length_guidance = (
        f"修复后中文字符保持在{lower}-{upper}之间。"
        if lower and upper
        else "修复后篇幅适中。"
    )
    return (
        "下面的剧本需要保守修复。只输出修复后的最终稿，不要解释。\n"
        f"用户任务：{case.to_prompt_block()}\n"
        f"修复原因：{reasons}\n"
        f"{length_guidance}\n"
        "保留原稿核心人物、事件、真相和情感走向；只补齐格式、长度、必备元素、前后矛盾或缺铺垫处。"
        "禁止新增改变真相的新机制、新身份、新责任方。\n"
        "已选蓝图：\n"
        f"{plan}\n\n"
        "待修复稿：\n"
        f"{draft}\n"
    )


def _score_blueprint(text, case):
    score = 0.0
    reasons = []
    required_sections = [
        "核心命题",
        "人物状态账本",
        "因果与道具账本",
        "转折铺垫账本",
        "场次链",
        "风险自检",
    ]
    for section in required_sections:
        if section in text:
            score += 4.0
            reasons.append(f"has:{section}")
        else:
            score -= 3.0
            reasons.append(f"missing:{section}")
    for item in case.required_elements:
        if item and item in text:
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
    if scene_count >= 4:
        score += 5.0
        reasons.append(f"scene_count:{scene_count}")
    else:
        score -= 4.0
        reasons.append(f"low_scene_count:{scene_count}")
    if len(text) < 350:
        score -= 6.0
        reasons.append("too_short_blueprint")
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
        if item and item in script:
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
    return score, reasons


def _needs_repair(script, case):
    reasons = []
    for heading in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        if heading not in script:
            reasons.append(f"missing_heading:{heading}")
    for item in case.required_elements:
        if item and item not in script:
            reasons.append(f"missing_required:{item}")
    zh_chars = _zh_char_count(script)
    lower, upper = _length_bounds(case)
    if lower and zh_chars < lower:
        reasons.append(f"too_short:{zh_chars}")
    if upper and zh_chars > int(upper * 1.18):
        reasons.append(f"too_long:{zh_chars}")
    if _count_episode_units(script) < 4:
        reasons.append("few_episode_units")
    return bool(reasons), reasons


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
        r"\n[一二三四五六七八九十][、.．]",
        r"\n\d+[、.．]",
    ]
    return sum(len(re.findall(pattern, tail)) for pattern in patterns)
