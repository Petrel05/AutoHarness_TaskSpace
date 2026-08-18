from __future__ import annotations

import json

from autotts_script.workflow import BudgetExceeded, WorkflowResult


NAME = "candidate_reflective_blueprint_v69"


SYSTEM = (
    "你是中文短剧/微电影编剧。你重视任务遵循、因果逻辑、人物动机、"
    "悬念铺垫和可拍性。输出中文。"
)


def _schedule(beta: float) -> dict:
    beta = max(0.25, min(2.0, float(beta)))
    return {
        "beta": beta,
        "generation_max_tokens": None,
        "blueprint_max_tokens": 1000,
        "use_model_blueprint": beta >= 1.05,
        "use_self_audit": beta >= 1.35,
        "use_revision": beta >= 1.65,
        "temperature": max(0.50, 0.76 - 0.07 * beta),
    }


def _missing_required_headings(text: str) -> list[str]:
    required = ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]
    return [heading for heading in required if heading not in text]


def _zh_char_count(text: str) -> int:
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def _length_bounds(case) -> tuple[int | None, int | None]:
    raw = str(case.constraints.get("length_zh_chars", ""))
    if "-" not in raw:
        return None, None
    left, right = raw.split("-", 1)
    try:
        return int(left), int(right)
    except ValueError:
        return None, None


def _length_guidance(case) -> str:
    lower, upper = _length_bounds(case)
    if lower is None or upper is None:
        return "按用户要求控制篇幅，避免过短或过度展开。"
    midpoint = (lower + upper) // 2
    return (
        f"最终稿中文字符必须控制在{lower}-{upper}之间，优先靠近{midpoint}字。"
        "不要低于下限，也不要超过上限；优先保证完整故事，但用短场景、短对白、短段落控制长度。"
    )


def _length_contract(case) -> str:
    lower, upper = _length_bounds(case)
    if lower is None or upper is None:
        return "修复时保持篇幅适中，不要为补内容而冗长。"
    target = (lower + upper) // 2
    return (
        f"修复后的最终稿必须落在{lower}-{upper}个中文字符之间，目标约{target}字。"
        "若过短，只扩展关键行动、冲突和转折；若过长，优先压缩人物表、故事大纲和解释性句子。"
        "不要为了补字数新增无关人物或旁枝。"
    )


def _draft_budget_guidance(case) -> str:
    lower, upper = _length_bounds(case)
    if lower is None or upper is None:
        return (
            "一次成稿时先在内部分配篇幅：人物表和故事大纲保持短，"
            "把主要篇幅留给分集剧情，避免后续靠补写修复。"
        )
    target = (lower + upper) // 2
    scene_count = 4 if upper <= 1100 else 5
    episode_floor = max(int(target * 0.58), lower - 260)
    return (
        f"一次成稿篇幅计划：目标约{target}个中文字符，不要先写短稿再等待修复。"
        f"人物表和故事大纲合计尽量控制在{max(260, int(target * 0.30))}字以内；"
        f"分集剧情通常写{scene_count}段左右，合计至少约{episode_floor}字，作为全稿主体。"
        "每段用2-4句完成一个行动节点，避免空泛解释。"
    )


def _continuity_guidance() -> str:
    return (
        "事实守恒：先在内部固定核心事实台账，包括触发事件、人物动机、关键信息来源、"
        "资源或证据如何流动、反转依据和结尾回收。后文不得推翻前文事实；"
        "不能在结尾突然新增核心机制、责任归属、身份关系、规则或证据来源。"
    )


def _repair_conservation_guidance() -> str:
    return (
        "修复必须保守：保留原稿的标题、核心事件、主要人物、责任归属、情感走向和反转解释。"
        "只补齐缺失栏目、扩展已有行动节点、澄清已有信息来源和因果关系；"
        "不要为了补字数新增会改变真相的新机制、新身份、新责任方或新规则。"
    )


def _required_element_guidance(case) -> str:
    items = "、".join(case.required_elements)
    if not items:
        return ""
    return (
        f"必备元素必须自然覆盖：{items}。"
        "不要只在清单里点名，要让它们进入情节因果或关键场景；"
        "可在故事大纲或分集剧情中自然出现这些关键词。"
    )


def _risk_guidance(case) -> str:
    return (
        "通用高风险检查：必备元素必须进入情节因果，不能只在清单中点名；"
        "关键信息、反转依据和解决方案必须来自前置线索、可见行动或明确后果，不能结尾新增规则；"
        "人物转变要由压力、选择、代价或补救行动触发，不靠一句顿悟或道歉完成；"
        "分集剧情是主体，每段都要有场景行动、冲突变化、信息变化和因果结果。"
    )


def _needs_format_repair(script: str, case) -> tuple[bool, list[str]]:
    reasons = []
    missing = _missing_required_headings(script)
    if missing:
        reasons.append("missing_headings=" + ",".join(missing))
    zh_chars = _zh_char_count(script)
    lower, upper = _length_bounds(case)
    min_ok = lower or 900
    if zh_chars < min_ok:
        reasons.append(f"too_short_zh_chars={zh_chars}")
    if upper is not None and zh_chars > int(upper * 1.20):
        reasons.append(f"too_long_zh_chars={zh_chars}")
    return bool(reasons), reasons


def _has_too_short_reason(reasons: list[str]) -> bool:
    return any(reason.startswith("too_short_zh_chars=") for reason in reasons)


def _short_zh_count(reasons: list[str]) -> int | None:
    for reason in reasons:
        if not reason.startswith("too_short_zh_chars="):
            continue
        try:
            return int(reason.split("=", 1)[1])
        except ValueError:
            return None
    return None


def _near_lower_short_reason(reasons: list[str], case, tolerance: float = 0.90) -> bool:
    if len(reasons) != 1:
        return False
    zh_chars = _short_zh_count(reasons)
    lower, _upper = _length_bounds(case)
    if zh_chars is None or lower is None:
        return False
    return zh_chars >= int(lower * tolerance)


def _clean_topup(text: str) -> str:
    cleaned = text.strip()
    if "<TOPUP>" in cleaned and "</TOPUP>" in cleaned:
        cleaned = cleaned.split("<TOPUP>", 1)[1].split("</TOPUP>", 1)[0].strip()
    elif any(
        marker in cleaned
        for marker in [
            "我们要求",
            "当前第五段",
            "需要延续",
            "注意不要",
            "建议写",
            "更好的思路",
            "考虑到必须",
            "我决定",
            "原稿",
            "只输出",
        ]
    ):
        return ""
    for marker in ["<TOPUP>", "</TOPUP>", "补充段落：", "补充镜头："]:
        cleaned = cleaned.replace(marker, "")
    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    cleaned = "".join(lines).strip()
    for heading in ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"]:
        cleaned = cleaned.replace(heading, "")
    cleaned = cleaned.strip("：: \n")
    if _zh_char_count(cleaned) < 20:
        return ""
    if _zh_char_count(cleaned) <= 220:
        return cleaned
    kept: list[str] = []
    zh_seen = 0
    for ch in cleaned:
        kept.append(ch)
        if "\u4e00" <= ch <= "\u9fff":
            zh_seen += 1
        if zh_seen >= 220:
            break
    return "".join(kept).rstrip("，,；;、")


def _append_topup_to_episode(script: str, topup: str) -> str:
    cleaned = _clean_topup(topup)
    if not cleaned:
        return script
    return script.rstrip() + "\n\n" + cleaned


def _only_missing_title_reason(reasons: list[str]) -> bool:
    return reasons == ["missing_headings=标题"]


def _repair_missing_title_heading(script: str, case) -> tuple[str, bool]:
    text = script.strip()
    if not text:
        return script, False
    if "标题" in text:
        return script, False
    required_after_title = ["具体主题", "人物表", "故事大纲", "分集剧情"]
    if not all(heading in text for heading in required_after_title):
        return script, False

    heading_positions = [
        (text.find(heading), heading) for heading in required_after_title if text.find(heading) >= 0
    ]
    first_pos, first_heading = min(heading_positions)
    if first_heading == "具体主题" and first_pos > 0:
        title_text = text[:first_pos].strip()
        rest = text[first_pos:].lstrip()
        if title_text:
            return f"标题\n{title_text}\n\n{rest}", True

    fallback_title = str(getattr(case, "theme", "")).strip() or "未命名剧本"
    return f"标题\n{fallback_title}\n\n{text}", True


def _story_unit_guidance(case) -> str:
    lower, upper = _length_bounds(case)
    length = str(case.constraints.get("length_zh_chars", ""))
    upper = None
    if "-" in length:
        try:
            upper = int(length.split("-", 1)[1])
        except ValueError:
            upper = None
    if upper is not None and upper <= 1100:
        target = "通常可拆为4个短情节段/场次"
    else:
        target = "通常可拆为4-5个短情节段/场次"
    if lower is not None and lower >= 1000:
        density = "分集剧情通常写5段；每段2-3句，至少120个中文字符，不能写成提纲。"
    elif lower is not None and lower >= 900:
        density = "分集剧情通常写4-5段；每段至少90个中文字符，不能只写一句概述。"
    else:
        density = "分集剧情每段至少两句，不能只写一句概述。"
    return (
        f"分集剧情应服务完整故事，{target}可作为参考但不是硬规则。"
        "例如：引子/谜团出现、调查与误导、冲突升级、真相反转、余韵收束。"
        f"{density}"
        "分集剧情必须显式分段，使用“第一段/第二段”或“第一集/第二集”等清晰标记；"
        "如果采用一镜到底，也要用情节节点标明推进阶段。"
        "人物表每人尽量一两句，故事大纲保持3-5句，分集剧情是主体，"
        "每段至少包含一个行动、一个冲突变化和一个因果结果。"
        "如果某个任务确实用更少或更多段更完整，也可以调整，但必须让因果链、"
        "人物选择、转折和结尾都清楚。"
    )


def _guidance_bundle(case) -> dict[str, str]:
    return {
        "story_guidance": _story_unit_guidance(case),
        "length_guidance": _length_guidance(case),
        "draft_budget_guidance": _draft_budget_guidance(case),
        "continuity_guidance": _continuity_guidance(),
        "repair_conservation_guidance": _repair_conservation_guidance(),
        "required_guidance": _required_element_guidance(case),
        "risk_guidance": _risk_guidance(case),
    }


def _blueprint_case_brief(case) -> str:
    characters = str(case.constraints.get("characters", "按任务自然设置"))
    required = "、".join(case.required_elements) or "无额外必备元素"
    return (
        f"体裁：{case.genre}\n"
        f"主题线索：{case.theme}\n"
        f"用户要求：{case.user_prompt}\n"
        f"人物数：{characters}\n"
        f"必备元素：{required}\n"
        "最终剧本需要包含标题、具体主题、人物表、故事大纲、分集剧情，"
        "但本步骤只产创作蓝图，不写这些最终栏目。"
    )


def _generation_task_block(case) -> str:
    return (
        f"体裁: {case.genre}\n"
        f"主题线索: {case.theme}\n"
        f"用户要求: {case.user_prompt}\n"
        f"硬约束: {json.dumps(case.constraints, ensure_ascii=False)}"
    )


def _fallback_blueprint(case, guidance: dict[str, str]) -> str:
    characters = str(case.constraints.get("characters", "按任务自然设置"))
    required = "、".join(case.required_elements) or "任务核心元素"
    risk = guidance.get("risk_guidance") or "最高风险是只罗列设定而没有因果推进。"
    return (
        f"主题一句：围绕“{case.theme}”写成{case.genre}，让类型钩子服务人物选择与主题落点。\n"
        f"人物与动机：设置{characters}个核心人物；主角要有现实压力，阻力角色要有可理解动机，关系变化要参与结尾。\n"
        f"因果链：以用户要求中的核心事件触发冲突，追查或行动带出误导，人物选择推动升级，结尾用前置线索回收；不要中途更换责任归属或核心机制。\n"
        f"关键机制/信息来源：必备元素自然进入情节因果：{required}；解释来自可见证据、行动后果或前置线索，并标清信息从哪里来。\n"
        "转折/悬念：中段让观众误判责任或真相，后段反转不新增规则；结尾既解决事件，也改变主角关系或认知。\n"
        f"硬约束与最高风险：最终稿必须有标题、具体主题、人物表、故事大纲、分集剧情；{risk}"
    )


def _clean_blueprint(raw: str, case, guidance: dict[str, str]) -> tuple[str, dict[str, object]]:
    text = raw.strip()
    if "<BLUEPRINT>" in text and "</BLUEPRINT>" in text:
        text = text.split("<BLUEPRINT>", 1)[1].split("</BLUEPRINT>", 1)[0].strip()

    labels = [
        "主题一句",
        "人物与动机",
        "因果链",
        "关键机制/信息来源",
        "转折/悬念",
        "硬约束与最高风险",
    ]
    first_label_positions = [text.find(label) for label in labels if text.find(label) >= 0]
    if first_label_positions:
        text = text[min(first_label_positions) :].strip()

    meta_markers = [
        "用户要求",
        "仔细读",
        "矛盾",
        "为了保险",
        "我认为",
        "我决定",
        "我会",
        "我们需要",
        "我们任务",
        "输出格式",
        "重新解读",
        "根据指令",
    ]
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    cleaned_lines: list[str] = []
    for line in lines:
        if any(marker in line for marker in meta_markers) and not any(label in line for label in labels):
            continue
        cleaned_lines.append(line)

    label_lines = [line for line in cleaned_lines if any(line.startswith(label) for label in labels)]
    if len(label_lines) >= 4:
        cleaned_lines = label_lines[:6]
    else:
        cleaned_lines = cleaned_lines[:6]

    cleaned = "\n".join(cleaned_lines).strip()
    leaked = any(marker in cleaned for marker in meta_markers)
    too_short = _zh_char_count(cleaned) < 160
    missing_labels = [label for label in labels if label not in cleaned]
    used_fallback = leaked or too_short or len(missing_labels) >= 3
    if used_fallback:
        cleaned = _fallback_blueprint(case, guidance)

    return cleaned, {
        "raw_chars": len(raw),
        "cleaned_chars": len(cleaned),
        "missing_labels": missing_labels,
        "analysis_leakage_detected": leaked,
        "used_fallback": used_fallback,
    }


def _make_blueprint(case, llm, schedule: dict, guidance: dict[str, str], ctx=None) -> str:
    use_model_blueprint = schedule.get("use_model_blueprint", False)
    if not use_model_blueprint:
        blueprint = _fallback_blueprint(case, guidance)
        if ctx is not None:
            ctx.record(
                "blueprint_cleaned",
                raw_chars=0,
                cleaned_chars=len(blueprint),
                missing_labels=[],
                analysis_leakage_detected=False,
                used_fallback=False,
                blueprint_mode="deterministic",
            )
        return blueprint

    raw = llm.complete(
        system=SYSTEM,
        user=(
            "这是内部创作规划步骤。只输出最终蓝图，不输出分析、解释、取舍过程或提示词冲突讨论。"
            "如果需要思考，请只在内部完成，回复中不得出现“我/我们/用户要求/矛盾/为了保险/仔细读”等元话语。"
            "蓝图必须控制在350-500个中文字符，禁止写分集剧情正文，禁止写完整对白。"
            "必须使用且只使用下面6行，每行以指定标签开头：\n"
            "主题一句：\n"
            "人物与动机：\n"
            "因果链：\n"
            "关键机制/信息来源：\n"
            "转折/悬念：\n"
            "硬约束与最高风险：\n"
            "以下长度和分集要求是最终稿约束，不是蓝图字数；蓝图只写决策摘要："
            f"{guidance['story_guidance']}"
            f"{guidance['length_guidance']}"
            f"{guidance['draft_budget_guidance']}"
            f"{guidance['continuity_guidance']}"
            f"{guidance['required_guidance']}"
            f"{guidance['risk_guidance']}"
            "只输出<BLUEPRINT>标签包裹的6行蓝图。\n\n"
            f"<TASK>\n{_blueprint_case_brief(case)}\n</TASK>"
        ),
        temperature=min(0.45, schedule["temperature"]),
        max_tokens=schedule["blueprint_max_tokens"],
        purpose="candidate_blueprint",
    )
    cleaned, cleanup = _clean_blueprint(raw, case, guidance)
    cleanup["blueprint_mode"] = "model"
    if ctx is not None:
        ctx.record("blueprint_cleaned", **cleanup)
    return cleaned


def diagnose(case, llm, beta, ctx, stage: str = "blueprint"):
    if stage != "blueprint":
        raise ValueError(f"unsupported diagnostic stage: {stage}")
    schedule = _schedule(beta)
    guidance = _guidance_bundle(case)
    ctx.record("diagnostic_start", stage=stage, schedule=schedule, **guidance)
    blueprint = _make_blueprint(case, llm, schedule, guidance, ctx)
    ctx.record("diagnostic_finish", stage=stage, chars=len(blueprint))
    return WorkflowResult(
        script=blueprint,
        metadata={
            "diagnostic_stage": stage,
            "strategy": "blueprint_only_diagnostic",
            "schedule": schedule,
        },
    )


def run(case, llm, beta, ctx):
    schedule = _schedule(beta)
    guidance = _guidance_bundle(case)
    story_guidance = guidance["story_guidance"]
    length_guidance = guidance["length_guidance"]
    length_contract = _length_contract(case)
    draft_budget_guidance = guidance["draft_budget_guidance"]
    continuity_guidance = guidance["continuity_guidance"]
    repair_conservation_guidance = guidance["repair_conservation_guidance"]
    required_guidance = guidance["required_guidance"]
    risk_guidance = guidance["risk_guidance"]
    ctx.record(
        "candidate_start",
        schedule=schedule,
        **guidance,
    )

    blueprint = _make_blueprint(case, llm, schedule, guidance, ctx)
    ctx.record("blueprint_done", chars=len(blueprint))

    draft = llm.complete(
        system=SYSTEM,
        user=(
            "请根据任务和创作蓝图写最终剧本。不要输出创作说明。"
            "必须包含一级标题：标题、具体主题、人物表、故事大纲、分集剧情。"
            "绝不能省略“分集剧情”。"
            f"{story_guidance}"
            f"{draft_budget_guidance}"
            f"{continuity_guidance}"
            "每个情节段应包含场景行动和关键对白/冲突，短而完整。"
            "人物表写清介绍、关系、动机；故事大纲写清因果；分集剧情写清具体情节和转折。"
            "不要在分集剧情里新增人物表没有列出的关键人物。"
            f"{length_guidance}"
            f"{length_contract}"
            f"{required_guidance}"
            f"{'落实蓝图中的高风险检查，但不要为解释牺牲节奏。' if risk_guidance else ''}"
            "严格满足人物数、体裁和输出格式。"
            "不要输出思考过程，直接从标题开始。\n\n"
            f"任务：\n{_generation_task_block(case)}\n\n创作蓝图：\n{blueprint}"
        ),
        temperature=schedule["temperature"],
        max_tokens=schedule["generation_max_tokens"],
        purpose="candidate_draft",
    )
    ctx.record("draft_done", chars=len(draft))

    needs_repair, repair_reasons = _needs_format_repair(draft, case)
    if needs_repair:
        ctx.record("format_repair_needed", reasons=repair_reasons)
        if _only_missing_title_reason(repair_reasons):
            title_repaired, title_repaired_ok = _repair_missing_title_heading(draft, case)
            if title_repaired_ok:
                draft = title_repaired
                ctx.record("deterministic_title_repair_done", chars=len(draft))
                needs_repair, repair_reasons = _needs_format_repair(draft, case)
            else:
                ctx.record("deterministic_title_repair_skipped", chars=len(draft))

    if needs_repair and _near_lower_short_reason(repair_reasons, case):
        lower, upper = _length_bounds(case)
        ctx.record(
            "micro_length_topup_needed",
            reasons=repair_reasons,
            zh_chars=_zh_char_count(draft),
        )
        try:
            topup = llm.complete(
                system=SYSTEM,
                user=(
                    "下面剧本只略低于用户篇幅下限。不要重写全文，只输出一小段可直接接在"
                    "“分集剧情”末尾的补充镜头，控制在80-160个中文字符。"
                    "补充镜头必须延续原稿已有事实，深化人物动机、主题余韵或关键因果，"
                    "不能新增核心机制、责任方、身份关系、规则或无关人物。"
                    "必须且只能输出<TOPUP>补充镜头正文</TOPUP>，不要输出标题、说明、列表、markdown或修改解释。"
                    f"{continuity_guidance}"
                    f"{required_guidance}"
                    f"当前中文字符数约{_zh_char_count(draft)}；"
                    f"目标下限{lower or '按任务要求'}，上限{upper or '按任务要求'}。\n\n"
                    f"任务：\n{_generation_task_block(case)}\n\n当前稿：\n{draft}"
                ),
                temperature=0.28,
                max_tokens=320,
                purpose="candidate_micro_length_topup",
            )
        except BudgetExceeded:
            raise
        except Exception as exc:
            ctx.record("micro_length_topup_failed", error=str(exc), fallback_chars=len(draft))
        else:
            cleaned_topup = _clean_topup(topup)
            if cleaned_topup:
                draft = _append_topup_to_episode(draft, cleaned_topup)
                ctx.record("micro_length_topup_done", chars=len(draft), zh_chars=_zh_char_count(draft))
            else:
                ctx.record("micro_length_topup_discarded", raw_chars=len(topup))
            needs_repair, repair_reasons = _needs_format_repair(draft, case)

    if needs_repair:
        try:
            repaired = llm.complete(
                system=SYSTEM,
                user=(
                    "下面草稿没有满足硬格式或长度要求。请做一次必要修复，输出完整最终剧本，"
                    "不要解释修改过程。必须包含且只能按顺序使用这些一级标题："
                    "标题、具体主题、人物表、故事大纲、分集剧情。"
                    "重点补齐缺失栏目，尤其是分集剧情。"
                    f"{story_guidance}"
                    f"{draft_budget_guidance}"
                    f"{continuity_guidance}"
                    f"{repair_conservation_guidance}"
                    f"{length_guidance}"
                    f"{length_contract}"
                    f"{required_guidance}"
                    f"{'修复时同时检查蓝图中的高风险因果点。' if risk_guidance else ''}"
                    "包含场景行动、冲突推进、误导线索和合理解释。"
                    "这不是摘要任务；分集剧情必须是全稿主体，每段都要展开到有行动、有信息变化、有结果。"
                    "如果过短，只扩展分集剧情里的必要动作、对白和转折过程。"
                    "如果接近或超过上限，压缩人物介绍和解释，不扩写对白。"
                    "修复后必须满足用户要求字数范围。\n\n"
                    f"修复原因：{repair_reasons}\n\n任务：\n{_generation_task_block(case)}\n\n"
                    f"原草稿：\n{draft}"
                ),
                temperature=0.45,
                max_tokens=schedule["generation_max_tokens"],
                purpose="candidate_format_repair",
            )
        except BudgetExceeded:
            raise
        except Exception as exc:
            ctx.record("format_repair_failed", error=str(exc), fallback_chars=len(draft))
        else:
            draft = repaired
            ctx.record("format_repair_done", chars=len(draft))

    post_needs_repair, post_repair_reasons = _needs_format_repair(draft, case)
    if post_needs_repair and _near_lower_short_reason(post_repair_reasons, case):
        lower, upper = _length_bounds(case)
        ctx.record(
            "post_repair_micro_length_topup_needed",
            reasons=post_repair_reasons,
            zh_chars=_zh_char_count(draft),
        )
        try:
            topup = llm.complete(
                system=SYSTEM,
                user=(
                    "下面剧本经过格式修复后只略低于篇幅下限。不要重写全文，只输出一小段"
                    "可直接接在“分集剧情”末尾的补充镜头，控制在80-180个中文字符。"
                    "补充镜头必须延续原稿已有事实，深化人物动机、主题余韵或关键因果，"
                    "不能新增核心机制、责任方、身份关系、规则或无关人物。"
                    "如果原稿使用分段编号，延续该编号；否则用一句自然场景动作承接结尾。"
                    "必须且只能输出<TOPUP>补充镜头正文</TOPUP>，不要输出标题、说明、列表、markdown或修改解释。"
                    f"{continuity_guidance}"
                    f"{required_guidance}"
                    f"当前中文字符数约{_zh_char_count(draft)}；"
                    f"目标下限{lower or '按任务要求'}，上限{upper or '按任务要求'}。\n\n"
                    f"任务：\n{_generation_task_block(case)}\n\n当前稿：\n{draft}"
                ),
                temperature=0.25,
                max_tokens=360,
                purpose="candidate_post_repair_micro_length_topup",
            )
        except BudgetExceeded:
            raise
        except Exception as exc:
            ctx.record(
                "post_repair_micro_length_topup_failed",
                error=str(exc),
                fallback_chars=len(draft),
            )
        else:
            cleaned_topup = _clean_topup(topup)
            if cleaned_topup:
                draft = _append_topup_to_episode(draft, cleaned_topup)
                ctx.record(
                    "post_repair_micro_length_topup_done",
                    chars=len(draft),
                    zh_chars=_zh_char_count(draft),
                )
            else:
                ctx.record("post_repair_micro_length_topup_discarded", raw_chars=len(topup))
            post_needs_repair, post_repair_reasons = _needs_format_repair(draft, case)

    if (
        post_needs_repair
        and _has_too_short_reason(post_repair_reasons)
    ):
        lower, upper = _length_bounds(case)
        ctx.record(
            "length_expansion_needed",
            reasons=post_repair_reasons,
            zh_chars=_zh_char_count(draft),
        )
        try:
            expanded = llm.complete(
                system=SYSTEM,
                user=(
                    "下面最终稿仍低于用户篇幅下限。请只做长度补偿，输出完整最终剧本，"
                    "不要解释修改过程。保持已有标题、主题、人物和主线不变。"
                    f"{repair_conservation_guidance}"
                    "重点扩展“分集剧情”：每段加入更具体的场景行动、直接对白、信息变化和因果结果；"
                    "不要新增无关人物，不要改成散文说明。"
                    f"{story_guidance}"
                    f"{continuity_guidance}"
                    f"{length_contract}"
                    f"{required_guidance}"
                    f"{'同时落实这些高风险点：' + risk_guidance if risk_guidance else ''}"
                    f"当前中文字符数约{_zh_char_count(draft)}；"
                    f"目标下限{lower or '按任务要求'}，上限{upper or '按任务要求'}。"
                    "扩展后必须达到下限，并尽量靠近目标区间中部。\n\n"
                    f"任务：\n{_generation_task_block(case)}\n\n当前稿：\n{draft}"
                ),
                temperature=0.42,
                max_tokens=schedule["generation_max_tokens"],
                purpose="candidate_length_expansion",
            )
        except BudgetExceeded:
            raise
        except Exception as exc:
            ctx.record("length_expansion_failed", error=str(exc), fallback_chars=len(draft))
        else:
            draft = expanded
            ctx.record("length_expansion_done", chars=len(draft), zh_chars=_zh_char_count(draft))

    if not schedule["use_self_audit"]:
        ctx.record("candidate_finish", mode="draft_only")
        return WorkflowResult(
            script=draft,
            metadata={"strategy": "blueprint_then_draft", "schedule": schedule},
        )

    audit = llm.complete(
        system=SYSTEM,
        user=(
            "请作为剧本自检员，只列出这个草稿相对任务的3个以内最高风险问题。"
            "重点检查：硬约束、因果断裂、人物动机、反转是否合理、主题是否空泛、"
            "分集剧情是否过度压缩导致故事不完整、篇幅是否明显超出用户要求、"
            "是否在后段新增了没有前置来源的核心事实。"
            "不要重写剧本。\n\n"
            f"任务：\n{_generation_task_block(case)}\n\n草稿：\n{draft}"
        ),
        temperature=0.25,
        max_tokens=schedule["generation_max_tokens"],
        purpose="candidate_self_audit",
    )
    ctx.record("audit_done", chars=len(audit))

    if not schedule["use_revision"]:
        final = llm.complete(
            system=SYSTEM,
            user=(
                "请根据自检意见，对草稿做最小必要修改，输出完整最终剧本。"
                "必须保留一级标题：标题、具体主题、人物表、故事大纲、分集剧情。"
                f"{story_guidance}"
                f"{continuity_guidance}"
                f"{repair_conservation_guidance}"
                f"{length_guidance}"
                f"{length_contract}"
                f"{required_guidance}"
                "不要输出修改说明。\n\n"
                f"任务：\n{_generation_task_block(case)}\n\n草稿：\n{draft}\n\n自检意见：\n{audit}"
            ),
            temperature=0.55,
            max_tokens=schedule["generation_max_tokens"],
            purpose="candidate_light_revision",
        )
        ctx.record("candidate_finish", mode="light_revision", chars=len(final))
        return WorkflowResult(
            script=final,
            metadata={"strategy": "blueprint_draft_audit_light_revision", "schedule": schedule},
        )

    final = llm.complete(
        system=SYSTEM,
        user=(
            "请基于草稿和自检意见进行质量优先的完整润色。"
            "只能输出最终剧本，不能输出解释。"
            "修复硬约束、人物动机、因果链、悬念铺垫和结尾合理性。"
            "必须保留一级标题：标题、具体主题、人物表、故事大纲、分集剧情。\n\n"
            f"{story_guidance}\n{continuity_guidance}\n{repair_conservation_guidance}"
            f"{length_guidance}\n{length_contract}\n{required_guidance}\n\n"
            f"任务：\n{_generation_task_block(case)}\n\n草稿：\n{draft}\n\n自检意见：\n{audit}"
        ),
        temperature=0.52,
        max_tokens=schedule["generation_max_tokens"],
        purpose="candidate_full_revision",
    )
    ctx.record("candidate_finish", mode="full_revision", chars=len(final))
    return WorkflowResult(
        script=final,
        metadata={"strategy": "blueprint_draft_audit_full_revision", "schedule": schedule},
    )
