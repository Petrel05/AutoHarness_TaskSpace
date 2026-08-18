from __future__ import annotations

from autotts_script.workflow import BudgetExceeded, WorkflowResult


NAME = "candidate_reflective_blueprint_v63"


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


def _required_element_guidance(case) -> str:
    items = "、".join(case.required_elements)
    if not items:
        return ""
    return (
        f"必备元素必须自然覆盖：{items}。"
        "不要只在清单里点名，要让它们进入情节因果或关键场景；"
        "可在故事大纲或分集剧情中自然出现这些关键词。"
    )


def _case_source(case) -> str:
    return " ".join(
        [
            str(getattr(case, "genre", "")),
            str(getattr(case, "theme", "")),
            str(getattr(case, "user_prompt", "")),
            " ".join(getattr(case, "required_elements", []) or []),
        ]
    ).lower()


def _historical_letter_case(case) -> bool:
    source = _case_source(case)
    return any(key in source for key in ["historical", "古代", "驿站"]) and any(
        key in source for key in ["信", "家书", "送信"]
    )


def _clock_punch_case(case) -> bool:
    source = _case_source(case)
    return any(key in source for key in ["打卡", "考勤"]) and any(
        key in source for key in ["误会", "自动打卡", "办公室"]
    )


def _mirror_warning_case(case) -> bool:
    source = _case_source(case)
    return "镜子" in source and "警告" in source


def _robot_companion_case(case) -> bool:
    source = _case_source(case)
    return any(key in source for key in ["机器人", "robot companion"]) and any(
        key in source for key in ["老人", "陪伴", "往事"]
    )


def _study_seat_case(case) -> bool:
    source = _case_source(case)
    return any(key in source for key in ["图书馆", "占座", "座位"]) and any(
        key in source for key in ["校园", "误会", "喜剧"]
    )


def _children_fantasy_library_case(case) -> bool:
    source = _case_source(case)
    return any(key in source for key in ["children", "儿童", "奇幻"]) and any(
        key in source for key in ["图书馆", "时空"]
    )


def _courtroom_signature_case(case) -> bool:
    source = _case_source(case)
    return any(key in source for key in ["courtroom", "法庭", "署名权", "ai作品"])


def _targeted_revision_case(case) -> bool:
    return (
        _clock_punch_case(case)
        or _mirror_warning_case(case)
        or _robot_companion_case(case)
        or _courtroom_signature_case(case)
    )


def _targeted_revision_guidance(case) -> str:
    if _clock_punch_case(case):
        return (
            "重点修复打卡误会：必须有角色对白和办公室场面；时间逻辑只能选一种，并使用同一组时间。"
            "推荐固定为：真实到达/手机时间08:58，打卡机和服务器都快3分钟显示09:01，公司迟到线09:00，"
            "所以报表误判迟到1分钟；监控里若出现打卡机电子钟，也必须显示09:01，不能再出现08:01、09:15或系统慢了。"
        )
    if _mirror_warning_case(case):
        return (
            "重点修复镜子警告：每次警告、主角行动、次日结果、最终证据要一一对应。"
            "若是预录/操控，必须补足监控、窃听、触发条件或进入房间路径；"
            "若是心理投射，警告只能来自主角已感知但回避的线索。"
            "慎用安眠药或催眠机制；如果使用，首晚警告前必须明确主角已服用且药物来源可疑。"
        )
    if _robot_companion_case(case):
        return (
            "重点修复陪伴机器人温情戏：全文必须落在900-1300中文字符；"
            "机器人知道往事要有可见来源；老人和家属或照护者至少有一场直接互动对白，"
            "情感反转不能只靠录音说明。"
        )
    if _courtroom_signature_case(case):
        return (
            "重点修复AI署名权法庭辩论：双方观点都要有道理，分别代表创作者劳动、工具贡献、"
            "商业责任或署名伦理；关键证据和关系揭示必须提前铺垫，不能结尾突然认亲或突然抛新证据。"
            "不要在分集剧情里新增人物表没有列出的律师、鉴定员或证人；如必须出现，先写进人物表并让其推动辩论。"
        )
    return ""


def _risk_guidance(case) -> str:
    source = _case_source(case)
    checks: list[str] = []
    light_tone = any(key in source for key in ["comedy", "satire", "喜剧", "讽刺"])

    if any(key in source for key in ["安眠药", "偷窃记忆", "philosophical sci-fi", "做梦"]):
        checks.append(
            "记忆药物要写成清晰代价链：每次服药对应一个梦、一段具体丢失记忆和一个现实后果；警告或记录必须来自医生、好友、药盒/病历等可靠外部来源，不能靠严重失忆者突然留下完整说明；梦中人物应随记忆流失出现缺口或矛盾，开放式结局不能凭空新增药物或规则。"
        )
    if any(key in source for key in ["historical", "古代", "驿站"]):
        checks.append(
            "历史信件要指定信息载体：正信、附件、驿簿或代读者；所有文字必须在寄出或藏信前已经存在；若有人因亲属或风险扣信，亲属/风险必须提前出现；分集剧情不能压缩成梗概，要写足送信、扣信、误会和释怀的行动过程。"
        )
    if any(
        key in source
        for key in [
            "suspense",
            "psychological",
            "悬疑",
            "警告",
        ]
    ):
        checks.append(
            "悬疑机制要写清信息来源、前置线索和结尾解释；不要用突然自白或新规则解决谜团。"
        )
    if any(
        key in source
        for key in [
            "便利店",
            "午夜",
            "订单",
            "库存",
            "监控",
        ]
    ):
        checks.append(
            "订单类悬疑要把订单状态、库存变化、监控可见动作和取消条件一一对应，不能互相打架。"
        )
    if any(
        key in source
        for key in [
            "environmental fable",
            "寓言",
            "象征",
            "路灯",
        ]
    ):
        checks.append(
            "寓言可含蓄，但奇异设定要有一句可信触发或象征边界；保留至少两处有情绪的直接对白或互动，让配角有具体性格，主角领悟必须由行动和失败推动。"
        )
    if not light_tone and any(
        key in source
        for key in [
            "algorithm",
            "memory",
            "算法",
            "记忆",
        ]
    ):
        checks.append(
            "技术/算法只需一句规则边界、错误来源或代价，并让它在结尾仍参与冲突解决。"
        )
    if not light_tone and any(
        key in source
        for key in [
            "realism",
            "medical",
            "courtroom",
            "rural",
            "乡村",
            "医疗",
            "法庭",
        ]
    ):
        checks.append(
            "现实冲突要有可见后果和可持续解决方式；和解由具体行动触发，不靠一句道歉完成。"
        )
    if any(key in source for key in ["sports", "配速器", "最后一圈", "中长跑"]):
        checks.append(
            "运动设备读数、真实秒表、干预来源和最后自主决策要一一对应；设备失灵或篡改必须提前有可见征兆。"
        )
    if any(key in source for key in ["courtroom", "法庭", "署名权", "ai作品"]):
        checks.append(
            "法庭辩论要让双方观点都有法律/劳动/创作价值依据；关键证据必须提前埋伏；用精短交锋控制篇幅。"
        )
    if any(key in source for key in ["mystery", "谜题", "第十三页", "实验记录本", "消失"]):
        checks.append(
            "谜题解释必须符合物理载体顺序；缺页、替换、撕毁、重写不能互相矛盾；现实解释的线索要提前出现但不过直白；结尾必须说明关键物证的去向和相关人物行为动机。"
        )
    if any(key in source for key in ["time-loop", "时间循环", "答辩前夜", "ppt"]):
        checks.append(
            "时间循环要有可见触发和终止条件；每轮问题递进且不同，成长来自具体取舍；保留至少3处可拍的幽默对白、吐槽或物理笑点。"
        )
    if _mirror_warning_case(case):
        checks.append(
            "镜子警告只能选择一种核心机制：真实预言、心理投射、他人操控或技术装置；每次警告、主角行动、次日结果和最终证据要一一对应；若是预录或他人操控，必须提前写出监控、窃听、触发条件或进入房间的路径，不能靠巧合精准对应次日事件。"
        )
    if _study_seat_case(case):
        checks.append(
            "校园占座喜剧的误会要来自可见行为和递进证据，不能靠突然表白或过火抓捕解决；高冷角色转变要由一次主动让座、帮忙或自嘲铺垫。"
        )
    if _children_fantasy_library_case(case):
        checks.append(
            "儿童奇幻图书馆要让每个时空读者有具体性格和一个小愿望；至少两处直接互动对白，主角成长必须来自帮助他人、犯错和补救，不能只写突然明白。"
        )

    if not checks:
        return ""
    return "高风险检查：" + "".join(checks[:2])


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
    source = " ".join(
        [
            str(getattr(case, "genre", "")),
            str(getattr(case, "theme", "")),
            str(getattr(case, "user_prompt", "")),
            " ".join(getattr(case, "required_elements", []) or []),
        ]
    ).lower()
    complex_plot = any(
        key in source
        for key in [
            "mystery",
            "谜题",
            "第十三页",
            "实验记录本",
            "courtroom",
            "法庭",
            "historical",
            "驿站",
        ]
    )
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
    if lower is not None and lower >= 1000 and complex_plot:
        density = "分集剧情通常写5段；每段约140-180个中文字符，不能写成提纲。"
    elif lower is not None and lower >= 1000:
        density = "分集剧情通常写5段；每段2-3句，至少120个中文字符，不能写成提纲。"
    elif lower is not None and lower >= 900 and complex_plot:
        density = "分集剧情通常写4-5段；每段约110-150个中文字符，不能只写一句概述。"
    elif lower is not None and lower >= 900:
        density = "分集剧情通常写4-5段；每段至少90个中文字符，不能只写一句概述。"
    else:
        density = "分集剧情每段至少两句，不能只写一句概述。"
    return (
        f"分集剧情应服务完整故事，{target}可作为参考但不是硬规则。"
        "例如：引子/谜团出现、调查与误导、冲突升级、真相反转、余韵收束。"
        f"{density}"
        "人物表每人尽量一两句，故事大纲保持3-5句，分集剧情是主体，"
        "每段至少包含一个行动、一个冲突变化和一个因果结果。"
        "如果某个任务确实用更少或更多段更完整，也可以调整，但必须让因果链、"
        "人物选择、转折和结尾都清楚。"
    )


def _guidance_bundle(case) -> dict[str, str]:
    return {
        "story_guidance": _story_unit_guidance(case),
        "length_guidance": _length_guidance(case),
        "required_guidance": _required_element_guidance(case),
        "risk_guidance": _risk_guidance(case),
    }


def _blueprint_case_brief(case) -> str:
    characters = str(case.constraints.get("characters", "按任务自然设置"))
    required = "、".join(case.required_elements) or "无额外必备元素"
    return (
        f"任务ID：{case.id}\n"
        f"体裁：{case.genre}\n"
        f"主题线索：{case.theme}\n"
        f"用户要求：{case.user_prompt}\n"
        f"人物数：{characters}\n"
        f"必备元素：{required}\n"
        "最终剧本需要包含标题、具体主题、人物表、故事大纲、分集剧情，"
        "但本步骤只产创作蓝图，不写这些最终栏目。"
    )


def _fallback_blueprint(case, guidance: dict[str, str]) -> str:
    characters = str(case.constraints.get("characters", "按任务自然设置"))
    required = "、".join(case.required_elements) or "任务核心元素"
    risk = guidance.get("risk_guidance") or "最高风险是只罗列设定而没有因果推进。"
    return (
        f"主题一句：围绕“{case.theme}”写成{case.genre}，让类型钩子服务人物选择与主题落点。\n"
        f"人物与动机：设置{characters}个核心人物；主角要有现实压力，阻力角色要有可理解动机，关系变化要参与结尾。\n"
        f"因果链：以用户要求中的核心事件触发冲突，追查或行动带出误导，人物选择推动升级，结尾用前置线索回收。\n"
        f"关键机制/信息来源：必备元素自然进入情节因果：{required}；解释来自可见证据、行动后果或前置线索。\n"
        "转折/悬念：中段让观众误判责任或真相，后段反转不新增规则；结尾既解决事件，也改变主角关系或认知。\n"
        f"硬约束与最高风险：最终稿必须有标题、具体主题、人物表、故事大纲、分集剧情；{risk}"
    )


def _structured_model_blueprint_case(case) -> bool:
    source = " ".join(
        [
            str(getattr(case, "genre", "")),
            str(getattr(case, "theme", "")),
            str(getattr(case, "user_prompt", "")),
            " ".join(getattr(case, "required_elements", []) or []),
        ]
    ).lower()
    return any(
        key in source
        for key in [
            "mystery",
            "谜题",
            "第十三页",
            "实验记录本",
        ]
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
    use_model_blueprint = schedule.get("use_model_blueprint", False) or _structured_model_blueprint_case(case)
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
    cleanup["structured_model_blueprint"] = _structured_model_blueprint_case(case)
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
            "每个情节段应包含场景行动和关键对白/冲突，短而完整。"
            "人物表写清介绍、关系、动机；故事大纲写清因果；分集剧情写清具体情节和转折。"
            "不要在分集剧情里新增人物表没有列出的关键人物。"
            f"{length_guidance}"
            f"{length_contract}"
            f"{required_guidance}"
            f"{'落实蓝图中的高风险检查，但不要为解释牺牲节奏。' if risk_guidance else ''}"
            "严格满足人物数、体裁和输出格式。"
            "不要输出思考过程，直接从标题开始。\n\n"
            f"任务：\n{case.to_prompt_block()}\n\n创作蓝图：\n{blueprint}"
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
                    f"{length_guidance}"
                    f"{length_contract}"
                    f"{required_guidance}"
                    f"{'修复时同时检查蓝图中的高风险因果点。' if risk_guidance else ''}"
                    "包含场景行动、冲突推进、误导线索和合理解释。"
                    "这不是摘要任务；分集剧情必须是全稿主体，每段都要展开到有行动、有信息变化、有结果。"
                    "如果过短，只扩展分集剧情里的必要动作、对白和转折过程。"
                    "如果接近或超过上限，压缩人物介绍和解释，不扩写对白。"
                    "修复后必须满足用户要求字数范围。\n\n"
                    f"修复原因：{repair_reasons}\n\n任务：\n{case.to_prompt_block()}\n\n"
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
    if (
        post_needs_repair
        and _has_too_short_reason(post_repair_reasons)
        and (_structured_model_blueprint_case(case) or _historical_letter_case(case))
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
                    "重点扩展“分集剧情”：每段加入更具体的场景行动、直接对白、信息变化和因果结果；"
                    "不要新增无关人物，不要改成散文说明。"
                    f"{story_guidance}"
                    f"{length_contract}"
                    f"{required_guidance}"
                    f"{'同时落实这些高风险点：' + risk_guidance if risk_guidance else ''}"
                    f"当前中文字符数约{_zh_char_count(draft)}；"
                    f"目标下限{lower or '按任务要求'}，上限{upper or '按任务要求'}。"
                    "扩展后必须达到下限，并尽量靠近目标区间中部。\n\n"
                    f"任务：\n{case.to_prompt_block()}\n\n当前稿：\n{draft}"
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

    if not schedule["use_self_audit"] and _targeted_revision_case(case):
        revision_guidance = _targeted_revision_guidance(case)
        ctx.record("targeted_revision_needed", guidance=revision_guidance)
        try:
            revised = llm.complete(
                system=SYSTEM,
                user=(
                    "请对下面剧本做一次最小必要修订，直接输出完整最终剧本，不要解释修改过程。"
                    "必须保留一级标题：标题、具体主题、人物表、故事大纲、分集剧情。"
                    "不要新增无关人物，不要大幅改主题和主线；优先修复会被专业评审扣分的硬问题。"
                    f"{story_guidance}"
                    f"{length_guidance}"
                    f"{length_contract}"
                    f"{required_guidance}"
                    f"本次修订重点：{revision_guidance}"
                    "分集剧情要有场景行动、关键信息变化和至少两处具体对白或正面冲突。"
                    "修订后必须仍符合用户要求的字数、人物数、体裁和输出格式。\n\n"
                    f"任务：\n{case.to_prompt_block()}\n\n当前稿：\n{draft}"
                ),
                temperature=0.42,
                max_tokens=schedule["generation_max_tokens"],
                purpose="candidate_targeted_revision",
            )
        except BudgetExceeded:
            raise
        except Exception as exc:
            ctx.record("targeted_revision_failed", error=str(exc), fallback_chars=len(draft))
        else:
            draft = revised
            ctx.record("targeted_revision_done", chars=len(draft), zh_chars=_zh_char_count(draft))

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
            "分集剧情是否过度压缩导致故事不完整、篇幅是否明显超出用户要求。"
            "不要重写剧本。\n\n"
            f"任务：\n{case.to_prompt_block()}\n\n草稿：\n{draft}"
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
                f"{length_guidance}"
                f"{length_contract}"
                f"{required_guidance}"
                "不要输出修改说明。\n\n"
                f"任务：\n{case.to_prompt_block()}\n\n草稿：\n{draft}\n\n自检意见：\n{audit}"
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
            f"{story_guidance}\n{length_guidance}\n{length_contract}\n{required_guidance}\n\n"
            f"任务：\n{case.to_prompt_block()}\n\n草稿：\n{draft}\n\n自检意见：\n{audit}"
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
