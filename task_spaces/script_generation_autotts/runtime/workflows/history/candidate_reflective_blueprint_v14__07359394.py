from __future__ import annotations

from autotts_script.workflow import BudgetExceeded, WorkflowResult


NAME = "candidate_reflective_blueprint_v14"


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
        f"目标篇幅为{lower}-{upper}个中文字符左右，优先靠近{midpoint}字。"
        "不要低于下限；优先保证完整故事，但要用短场景、短对白、短段落控制长度。"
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
    source = " ".join(
        [
            str(getattr(case, "genre", "")),
            str(getattr(case, "theme", "")),
            str(getattr(case, "user_prompt", "")),
            " ".join(getattr(case, "required_elements", []) or []),
        ]
    ).lower()
    checks: list[str] = []
    light_tone = any(key in source for key in ["comedy", "satire", "喜剧", "讽刺"])

    if any(key in source for key in ["historical", "古代", "驿站"]):
        checks.append(
            "历史信件要指定信息载体：正信、附件、驿簿或代读者；所有文字必须在寄出或藏信前已经存在。"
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
            "寓言可含蓄，但奇异设定要有一句可信触发或象征边界；保留至少一处有情绪的直接对白。"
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


def _story_unit_guidance(case) -> str:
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
    return (
        f"分集剧情应服务完整故事，{target}可作为参考但不是硬规则。"
        "例如：引子/谜团出现、调查与误导、冲突升级、真相反转、余韵收束。"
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
    if not schedule.get("use_model_blueprint", False):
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
                    f"{required_guidance}"
                    f"{'修复时同时检查蓝图中的高风险因果点。' if risk_guidance else ''}"
                    "包含场景行动、冲突推进、误导线索和合理解释。"
                    "如果过短，优先扩展分集剧情里的动作、对白和转折过程。"
                    "修复后必须尽量满足用户要求字数。\n\n"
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
            f"{story_guidance}\n{length_guidance}\n{required_guidance}\n\n"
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
