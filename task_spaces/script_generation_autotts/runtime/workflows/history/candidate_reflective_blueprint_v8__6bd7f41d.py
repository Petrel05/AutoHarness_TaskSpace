from __future__ import annotations

from autotts_script.workflow import WorkflowResult


NAME = "candidate_reflective_blueprint_v8"


SYSTEM = (
    "你是中文短剧/微电影编剧。你重视任务遵循、因果逻辑、人物动机、"
    "悬念铺垫和可拍性。输出中文。"
)


def _schedule(beta: float) -> dict:
    beta = max(0.25, min(2.0, float(beta)))
    return {
        "beta": beta,
        "generation_max_tokens": None,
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
    return (
        f"目标篇幅为{lower}-{upper}个中文字符左右。"
        "优先保证完整故事，但要用短场景、短对白、短段落控制长度。"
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


def _core_quality_guidance() -> str:
    return (
        "质量底线：每个关键事件都要回答“谁知道什么、为什么这样做、造成什么后果”；"
        "反转不能只靠突然自白，至少埋一个可回看的前置线索；"
        "人物转变要有可见触发行动或心理过渡；分集剧情要写出具体动作和少量关键对白。"
    )


def _adaptive_guardrails(case) -> str:
    source = " ".join(
        [
            str(getattr(case, "genre", "")),
            str(getattr(case, "theme", "")),
            str(getattr(case, "user_prompt", "")),
            " ".join(getattr(case, "required_elements", []) or []),
        ]
    ).lower()
    guardrails: list[str] = []

    if any(key in source for key in ["historical", "古代", "驿站"]):
        guardrails.append(
            "历史/古代：注意时代信息差；不识字、失联、信件滞留等设定不能自相矛盾，"
            "必要时用印章、旁人代读、驿规或路引解释信息来源。"
        )
    if any(
        key in source
        for key in [
            "suspense",
            "mystery",
            "psychological",
            "悬疑",
            "谜题",
            "警告",
            "误导线索",
        ]
    ):
        guardrails.append(
            "悬疑/谜题：每个警告、误导线索和反转都要有可回看的现实或心理机制，"
            "结尾解释不要依赖巧合或未铺垫的新规则。"
        )
    if any(
        key in source
        for key in [
            "sci-fi",
            "algorithm",
            "ai",
            "robot",
            "memory",
            "科幻",
            "算法",
            "机器人",
            "记忆",
            "情绪数据",
            "配速器",
        ]
    ):
        guardrails.append(
            "科幻/技术：用一句话限定技术边界、错误来源或代价；"
            "技术元素在转折后仍要参与因果解决，不能只做开端道具。"
        )
    if any(
        key in source
        for key in [
            "realism",
            "workplace",
            "medical",
            "courtroom",
            "rural",
            "现实",
            "乡村",
            "职场",
            "医疗",
            "法庭",
            "公司危机",
        ]
    ):
        guardrails.append(
            "现实议题：把冲突落到可见后果，如损失、责任、名誉、关系裂痕或业务影响；"
            "和解或选择需要一次具体行动推动。"
        )
    if any(key in source for key in ["comedy", "喜剧"]):
        guardrails.append(
            "喜剧：误会要逐步升级，包袱回收来自前面铺垫；至少给核心人物一句有性格的对白。"
        )
    if any(key in source for key in ["family", "老人", "代际", "温情", "情感"]):
        guardrails.append(
            "情感关系：不要让和解瞬间完成，要让角色先误解、受触动，再用一个行动表达改变。"
        )

    if not guardrails:
        return "专项护栏：优先保证任务遵循、因果闭环、人物动机和结尾余韵。"
    return "专项护栏：" + "".join(guardrails[:3])


def _needs_format_repair(script: str, case) -> tuple[bool, list[str]]:
    reasons = []
    missing = _missing_required_headings(script)
    if missing:
        reasons.append("missing_headings=" + ",".join(missing))
    zh_chars = _zh_char_count(script)
    lower, upper = _length_bounds(case)
    min_ok = int((lower or 900) * 0.85)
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


def run(case, llm, beta, ctx):
    schedule = _schedule(beta)
    story_guidance = _story_unit_guidance(case)
    length_guidance = _length_guidance(case)
    required_guidance = _required_element_guidance(case)
    quality_guidance = _core_quality_guidance()
    guardrails = _adaptive_guardrails(case)
    ctx.record(
        "candidate_start",
        schedule=schedule,
        story_guidance=story_guidance,
        length_guidance=length_guidance,
        required_guidance=required_guidance,
        quality_guidance=quality_guidance,
        guardrails=guardrails,
    )

    blueprint = llm.complete(
        system=SYSTEM,
        user=(
            "请先为剧本设计一个创作蓝图，不写完整剧本。"
            "蓝图必须精简，控制在450字以内，包含：具体主题、人物表（介绍/关系/动机）、"
            "故事因果链、关键机制解释、悬念或转折设计、硬约束检查清单、最高风险修复点。"
            f"{story_guidance}"
            f"{length_guidance}"
            f"{required_guidance}"
            f"{quality_guidance}"
            f"{guardrails}"
            "不要写完整剧本，不要展开分集正文。\n\n"
            f"{case.to_prompt_block()}"
        ),
        temperature=schedule["temperature"],
        max_tokens=schedule["generation_max_tokens"],
        purpose="candidate_blueprint",
    )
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
            f"{length_guidance}"
            f"{required_guidance}"
            f"{quality_guidance}"
            f"{guardrails}"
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
        draft = llm.complete(
            system=SYSTEM,
            user=(
                "下面草稿没有满足硬格式或长度要求。请做一次必要修复，输出完整最终剧本，"
                "不要解释修改过程。必须包含且只能按顺序使用这些一级标题："
                "标题、具体主题、人物表、故事大纲、分集剧情。"
                "重点补齐缺失栏目，尤其是分集剧情。"
                f"{story_guidance}"
                f"{length_guidance}"
                f"{required_guidance}"
                f"{quality_guidance}"
                f"{guardrails}"
                "包含场景行动、冲突推进、误导线索和合理解释。"
                "修复后尽量满足用户要求字数。\n\n"
                f"修复原因：{repair_reasons}\n\n任务：\n{case.to_prompt_block()}\n\n"
                f"原草稿：\n{draft}"
            ),
            temperature=0.45,
            max_tokens=schedule["generation_max_tokens"],
            purpose="candidate_format_repair",
        )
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
                f"{quality_guidance}"
                f"{guardrails}"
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
