from __future__ import annotations

from autotts_script.workflow import BudgetExceeded, WorkflowResult


NAME = "candidate_reflective_blueprint_v12"


SYSTEM = (
    "你是中文短剧/微电影编剧。你重视任务遵循、因果逻辑、人物动机、"
    "悬念铺垫和可拍性。输出中文。"
)


def _schedule(beta: float) -> dict:
    beta = max(0.25, min(2.0, float(beta)))
    return {
        "beta": beta,
        "generation_max_tokens": None,
        "blueprint_max_tokens": 900,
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


def _make_blueprint(case, llm, schedule: dict, guidance: dict[str, str]) -> str:
    return llm.complete(
        system=SYSTEM,
        user=(
            "请先为剧本设计一个极简创作蓝图，不写完整剧本。"
            "蓝图必须控制在350-500个中文字符，禁止写分集剧情正文，禁止写完整对白。"
            "只按以下6行输出：主题一句；人物与动机；因果链；关键机制/信息来源；"
            "转折/悬念；硬约束与最高风险。"
            f"{guidance['story_guidance']}"
            f"{guidance['length_guidance']}"
            f"{guidance['required_guidance']}"
            f"{guidance['risk_guidance']}"
            "每行只写决策，不展开场面。不要写分集标题，不要写正文。\n\n"
            f"{case.to_prompt_block()}"
        ),
        temperature=schedule["temperature"],
        max_tokens=schedule["blueprint_max_tokens"],
        purpose="candidate_blueprint",
    )


def diagnose(case, llm, beta, ctx, stage: str = "blueprint"):
    if stage != "blueprint":
        raise ValueError(f"unsupported diagnostic stage: {stage}")
    schedule = _schedule(beta)
    guidance = _guidance_bundle(case)
    ctx.record("diagnostic_start", stage=stage, schedule=schedule, **guidance)
    blueprint = _make_blueprint(case, llm, schedule, guidance)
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

    blueprint = _make_blueprint(case, llm, schedule, guidance)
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
