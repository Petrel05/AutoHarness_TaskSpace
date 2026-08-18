from __future__ import annotations

from dataclasses import dataclass
import json
import os
import re
from typing import Any

from .cases import ScriptCase
from .clients import BaseLLMClient
from .usage import TokenUsage


@dataclass
class JudgeResult:
    payload: dict[str, Any]
    usage: TokenUsage
    raw_text: str
    model: str
    valid_json: bool = True

    @property
    def overall_score(self) -> float:
        return float(self.payload.get("overall_score", 0.0))


JUDGE_DIMENSION_KEYS = [
    "task_following",
    "logic_causality",
    "theme_depth",
    "character_depth",
    "twist_suspense",
    "structure_completeness",
    "dialogue_scene",
    "originality",
]

JUDGE_PROTOCOL_VERSION = "script_rubric_v1_with_longform_consistency_audit_v2"


def extract_json_object(text: str) -> dict[str, Any]:
    stripped = text.strip()
    search_spaces = []
    fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", stripped, flags=re.S)
    if fenced:
        search_spaces.append(fenced.group(1).strip())
    search_spaces.append(stripped)

    fallback: dict[str, Any] | None = None
    for candidate_text in search_spaces:
        for payload in _iter_json_objects(candidate_text):
            if "overall_score" in payload:
                return payload
            fallback = payload
    if fallback is not None:
        return fallback
    raise ValueError("No JSON object found")


def _iter_json_objects(text: str):
    stripped = text.strip()
    for start in [idx for idx, char in enumerate(stripped) if char == "{"]:
        depth = 0
        in_string = False
        escape = False
        for idx in range(start, len(stripped)):
            char = stripped[idx]
            if in_string:
                if escape:
                    escape = False
                elif char == "\\":
                    escape = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    try:
                        payload = json.loads(stripped[start : idx + 1])
                    except json.JSONDecodeError:
                        break
                    if isinstance(payload, dict):
                        yield payload
                    break

    if "{" in stripped:
        raise ValueError("Unbalanced JSON object")
    raise ValueError("No JSON object found")


def normalize_judge_payload(payload: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(payload)
    try:
        score = float(normalized.get("overall_score", 0))
    except (TypeError, ValueError):
        score = 0.0
    normalized["overall_score"] = max(0.0, min(100.0, score))
    normalized.setdefault("dimension_scores", {})
    normalized.setdefault("constraint_check", {})
    normalized.setdefault("strengths", [])
    normalized.setdefault("issues", [])
    normalized.setdefault("revision_advice", [])
    normalized.setdefault("scoring_rationale", "")
    normalized.setdefault(
        "longform_consistency_audit",
        {
            "contract_body_consistency": "unknown",
            "narrative_scale_consistency": "unknown",
            "event_role_consistency": "unknown",
            "relationship_phase_consistency": "unknown",
            "notes": "",
        },
    )
    return normalized


def evaluate_script(
    *,
    client: BaseLLMClient,
    rubric: dict[str, Any],
    case: ScriptCase,
    script: str,
) -> JudgeResult:
    max_tokens = int(os.environ.get("JUDGE_MAX_TOKENS") or 8000)
    local_stats = _local_eval_stats(case, script)
    system = (
        "你是严格、专业、稳定的中文剧本评价模型。必须使用给定rubric，"
        "评分标准对所有workflow保持一致。只输出一个合法JSON对象："
        "第一字符必须是{，最后字符必须是}。禁止输出markdown、思考过程、解释前缀。"
        "控制JSON总长度，issues最多3条，strengths最多3条，revision_advice最多3条。"
        "若输入提供本地统计，直接使用它辅助判断，不要输出逐字计数过程。"
    )
    user = (
        "请评价下面的剧本生成结果。\n\n"
        f"【Rubric】\n{json.dumps(rubric, ensure_ascii=False)}\n\n"
        f"【用户任务】\n{case.to_prompt_block()}\n\n"
        f"【本地统计供参考】\n{local_stats}\n"
        "请基于固定rubric和上述统计直接给分；不要展示检查过程。\n\n"
        "人物数量约束只约束主要人物。若剧本把背景轴心、缺席人物、机构、群体、压力源或已故/失踪/只被提及人物单独标明，"
        "这些条目用于稳定世界观和时间线，不应按主要人物数量超限扣分。\n\n"
        "必备元素评价要求：constraints.required_elements 来自用户任务，是需要语义进入故事因果的核心元素。"
        "本地统计中的“表面命中/未命中”只是字面提示，不是扣分规则。"
        "不要要求每个必备元素都成为独立重大转折、量化指标或逐字标签，除非用户明确这样要求；"
        "持续背景压力、反复出现的世界状态、人物选择中的隐含条件，也可以构成有效覆盖。"
        "只有当某个必备元素基本没有进入正文因果、被明显矛盾处理，或只在头部清单中空喊而正文没有兑现时，才据此扣分。\n\n"
        "完整性/大纲化判断要求：30集长篇可以使用场景化压缩叙事，不要求每集都有同等密度对白。"
        "只要每集有明确时间/场域、人物行动或选择、关系/信息/后果变化，就应视为正文剧情而非自动判为大纲。"
        "只有大量集数主要由抽象梗概、计划列表、总结性承诺构成，缺少具体行动和可见后果时，才判定为大纲化未完成；"
        "若只是后段密度下降或对白减少，应按程度轻重扣分，不要把整篇压到极低分。\n\n"
        "长篇一致性审计要求（不改变rubric维度）：请将剧本头部契约信息与正文逐项对照。"
        "重点检查：用户任务承诺的叙事尺度是否被正文缩短或换题；固定世界观/时间线是否与正文事实冲突；"
        "关键事件的主体、对象、因果角色是否漂移；重大承诺、牺牲、证据、债务、责任或救赎目标是否临时更换；"
        "人物身份、关系阶段、终局落点是否倒退或互相矛盾。"
        "这些是通用长篇问题，不要依赖题材词表或某个具体剧情例子；若发现矛盾，反映到 task_following、logic_causality、"
        "structure_completeness、character_depth 等既有维度和 issues 中。\n\n"
        "【待评价剧本】\n"
        f"{script}\n\n"
        "输出必须严格匹配这个JSON形状，数值分数为0-100：\n"
        "{\n"
        '  "overall_score": 0,\n'
        '  "dimension_scores": {"task_following":0,"logic_causality":0,'
        '"theme_depth":0,"character_depth":0,"twist_suspense":0,'
        '"structure_completeness":0,"dialogue_scene":0,"originality":0},\n'
        '  "constraint_check": {"format_complete": true, "length_ok": true, '
        '"required_elements_ok": true, "notes": "80字以内"},\n'
        '  "longform_consistency_audit": {"contract_body_consistency":"pass|minor|major|critical",'
        '"narrative_scale_consistency":"pass|minor|major|critical",'
        '"event_role_consistency":"pass|minor|major|critical",'
        '"relationship_phase_consistency":"pass|minor|major|critical","notes":"80字以内"},\n'
        '  "strengths": ["每条60字以内"],\n'
        '  "issues": [{"severity":"minor|major|critical","location":"具体位置",'
        '"description":"80字以内","suggestion":"80字以内"}],\n'
        '  "revision_advice": ["每条60字以内"],\n'
        '  "scoring_rationale": "120字以内"\n'
        "}\n"
        "不要引用大段原文，不要输出schema之外的字段。"
    )
    result = _complete_and_parse_judge(
        client=client,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        max_tokens=max_tokens,
    )
    return result


def _local_eval_stats(case: ScriptCase, script: str) -> str:
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", script))
    episode_text = script.split("分集剧情", 1)[1] if "分集剧情" in script else ""
    episode_zh_chars = len(re.findall(r"[\u4e00-\u9fff]", episode_text))
    episode_bodies = _episode_bodies_for_stats(script)
    expected_episode_count = _int_constraint(case.constraints.get("episode_count"))
    episode_lower = _episode_lower_bound(case)
    short_episodes = [
        {"episode": idx, "zh_chars": count}
        for idx, body in episode_bodies
        for count in [len(re.findall(r"[\u4e00-\u9fff]", body))]
        if episode_lower and count < episode_lower
    ][:12]
    truncation_risks = [
        idx
        for idx, body in episode_bodies
        if body.strip() and not re.search(r"[。！？!?…）」』”’）]$", body.strip())
    ][:12]
    final_episode_closed = _final_episode_closed(episode_bodies, expected_episode_count)
    required = case.required_elements
    present_required = [item for item in required if item and item in script]
    missing_required = [item for item in required if item and item not in script]
    final_state_flags = _final_state_consistency_flags(script)
    character_counts = _character_count_hints(script)
    section_status = {
        section: (section in script)
        for section in (case.output_format or ["标题", "具体主题", "人物表", "故事大纲", "分集剧情"])
    }
    length_requirement = case.constraints.get("length_zh_chars") or case.constraints.get("length")
    people_requirement = case.constraints.get("characters") or case.constraints.get("character_count")
    return (
        f"中文字符数={zh_chars}; 分集剧情中文字符数={episode_zh_chars}; "
        f"期望集数={expected_episode_count}; 检测集数={len(episode_bodies)}; "
        f"单集最低中文字符目标={episode_lower}; 短集列表={short_episodes}; "
        f"疑似截断集={truncation_risks}; 最后一集闭合={final_episode_closed}; "
        f"长度要求={length_requirement}; 人物数要求={people_requirement}; "
        "人物数解释=只统计主要人物；明确标为背景轴心/缺席人物/压力源/机构/群体/已故/失踪/只被提及的条目不计入主要人物数量； "
        f"人物数提示={json.dumps(character_counts, ensure_ascii=False)}; "
        f"输出段落存在={json.dumps(section_status, ensure_ascii=False)}; "
        f"必备元素表面命中={present_required}; "
        f"必备元素表面未命中={missing_required}; "
        f"角色终局承诺矛盾线索={json.dumps(final_state_flags, ensure_ascii=False)}。"
    )


def _episode_bodies_for_stats(script: str) -> list[tuple[int, str]]:
    segment = script.split("分集剧情", 1)[1] if "分集剧情" in script else script
    pattern = re.compile(
        r"(?m)^\s*(?:#{1,6}\s*)?(?:[-*]\s*)?(?:\*\*)?"
        r"第\s*([0-9一二三四五六七八九十]+)\s*集(?P<rest>[^\n]*)$"
    )
    matches = [match for match in pattern.finditer(segment) if _is_episode_heading_rest_for_stats(match.group("rest") or "")]
    output: list[tuple[int, str]] = []
    for idx, match in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(segment)
        episode_index = _episode_number_to_int(match.group(1))
        if episode_index is None:
            continue
        inline = _episode_heading_inline_body_for_stats(match.group("rest") or "")
        body = segment[match.end() : end].strip()
        if inline:
            body = f"{inline}\n{body}".strip()
        output.append((episode_index, body))
    return output


def _is_episode_heading_rest_for_stats(rest: str) -> bool:
    clean = str(rest).strip().strip("*` ")
    if not clean:
        return True
    if len(clean) > 48:
        return False
    if clean.startswith((":", "：")):
        return True
    if re.fullmatch(r"[（(][^）)]{1,18}[）)]", clean):
        return True
    if re.fullmatch(r"[一二三四五六七八九十0-9]+[、.．]\s*[^：:\n]{1,24}", clean):
        return True
    if re.fullmatch(r"[-—]\s*[^：:\n]{1,24}", clean):
        return True
    if re.fullmatch(r"[\u4e00-\u9fffA-Za-z0-9·《》“”\"'！？!?，,、\s]{1,24}", clean):
        meta_terms = ["完", "收束", "完整闭合", "完成", "结尾说明", "账本"]
        return not any(term in clean for term in meta_terms)
    return False


def _episode_heading_inline_body_for_stats(rest: str) -> str:
    clean = str(rest or "").strip().strip("*` ")
    if clean.startswith((":", "：")):
        return clean[1:].strip()
    return ""


def _episode_number_to_int(value: str) -> int | None:
    value = value.strip()
    if value.isdigit():
        return int(value)
    digits = {
        "一": 1,
        "二": 2,
        "三": 3,
        "四": 4,
        "五": 5,
        "六": 6,
        "七": 7,
        "八": 8,
        "九": 9,
    }
    if value == "十":
        return 10
    if value.startswith("十") and len(value) == 2:
        return 10 + digits.get(value[1], 0)
    if value.endswith("十") and len(value) == 2:
        return digits.get(value[0], 0) * 10
    if "十" in value and len(value) == 3:
        return digits.get(value[0], 0) * 10 + digits.get(value[2], 0)
    return digits.get(value)


def _int_constraint(value: Any) -> int | None:
    if value is None:
        return None
    match = re.search(r"\d+", str(value))
    return int(match.group(0)) if match else None


def _episode_lower_bound(case: ScriptCase) -> int | None:
    raw = (
        case.constraints.get("episode_zh_chars")
        or case.constraints.get("episode_length_zh_chars")
        or case.constraints.get("episode_length")
    )
    return _int_constraint(raw)


def _final_episode_closed(
    episode_bodies: list[tuple[int, str]],
    expected_episode_count: int | None,
) -> bool | None:
    if not episode_bodies:
        return None
    target = expected_episode_count or episode_bodies[-1][0]
    final_bodies = [body for idx, body in episode_bodies if idx == target]
    if not final_bodies:
        return False
    final = final_bodies[-1].strip()
    if not re.search(r"[。！？!?…）」』”’）]$", final):
        return False
    closure_terms = ["结束", "承担", "离开", "留下", "真相", "原谅", "道歉", "决定", "走向", "停下"]
    return any(term in final for term in closure_terms)


def _character_count_hints(script: str) -> dict[str, Any]:
    header = script.split("分集剧情", 1)[0] if "分集剧情" in script else script[:3500]
    character_section = _section_between_for_stats(header, "人物表", "故事大纲")
    if not character_section:
        return {"main_count_hint": None, "background_count_hint": None, "policy": "main_cast_only"}
    parts = re.split(
        r"(?:^|\n)\s*(?:#{1,6}\s*)?(?:\*\*)?(?:【)?"
        r"(?:背景轴心|缺席人物|压力源|背景轴心/缺席人物/压力源)"
        r"(?:[^】\n]*)?(?:】)?(?:\*\*)?[：:]?",
        character_section,
        maxsplit=1,
    )
    main_section = parts[0]
    background_section = parts[1] if len(parts) > 1 else ""
    return {
        "main_count_hint": _count_character_like_entries(main_section),
        "background_count_hint": _count_character_like_entries(background_section) if background_section else 0,
        "policy": "main_cast_only",
    }


def _section_between_for_stats(text: str, start: str, end: str) -> str:
    pattern = re.compile(rf"{re.escape(start)}[：:]?\s*(.*?)(?:\n\s*{re.escape(end)}[：:]|$)", flags=re.S)
    match = pattern.search(str(text or ""))
    return match.group(1).strip() if match else ""


def _count_character_like_entries(section: str) -> int:
    count = 0
    for raw in str(section or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^\s*(?:[-*+]\s*)?(?:[0-9]+|[一二三四五六七八九十]+)[\.、)）]\s*", line):
            count += 1
            continue
        if re.match(r"^\s*(?:[-*+]\s*)?(?:\*\*)?[\u4e00-\u9fffA-Za-z][\u4e00-\u9fffA-Za-z0-9·]{1,12}(?:[（(][^）)]{1,18}[）)])?(?:\*\*)?\s*[：:]", line):
            count += 1
    return count


def _final_state_consistency_flags(script: str) -> list[str]:
    header = script.split("分集剧情", 1)[0] if "分集剧情" in script else script[:2500]
    promises = _final_state_promises_from_header(header)
    if not promises:
        return []
    episode_text = script.split("分集剧情", 1)[1] if "分集剧情" in script else script
    tail_text = _tail_episode_text_for_stats(script)
    flags: list[str] = []
    for role, state in promises:
        if state == "death":
            if _role_alive_action_in_text(tail_text, role):
                flags.append(f"{role}:承诺死亡但尾段像活着行动")
            elif not _role_death_context_in_text(episode_text, role):
                flags.append(f"{role}:承诺死亡但分集未见兑现")
        elif state in {"survival", "departure"} and _role_death_context_in_text(tail_text, role):
            flags.append(f"{role}:承诺{state}但尾段出现死亡语境")
    return flags[:5]


def _final_state_promises_from_header(header: str) -> list[tuple[str, str]]:
    promises: list[tuple[str, str]] = []
    for raw_line in str(header or "").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        line = re.sub(
            r"^\s*(?:#{1,6}\s*)?(?:\*\*)?(?:标题|具体主题|人物表|故事大纲|关系动机表)"
            r"(?:\*\*)?\s*[：:]\s*",
            "",
            line,
        )
        state = _state_from_final_state_line(line)
        if not state:
            continue
        match = re.match(r"^\s*(?:[-*+]\s*)?([A-Za-z\u4e00-\u9fff][A-Za-z0-9·\u4e00-\u9fff]{1,10})", line)
        if not match:
            continue
        role = _normalize_role_name_for_stats(match.group(1))
        if role and role not in {"故事大纲", "人物表", "具体主题"}:
            promises.append((role, state))
    return promises[:8]


def _state_from_final_state_line(line: str) -> str:
    if any(term in line for term in ["假死", "未死", "没死", "没有死", "误以为", "误传"]):
        return ""
    if any(term in line for term in ["死亡", "去世", "病逝", "死了", "牺牲", "阵亡", "遇难", "身亡", "丧生", "冻死", "砸死"]):
        return "death"
    if any(term in line for term in ["幸存", "活下来", "活着", "获救", "生还"]):
        return "survival"
    if any(term in line for term in ["离开", "撤离", "远走", "走出", "搬走"]):
        return "departure"
    return ""


def _normalize_role_name_for_stats(raw: str) -> str:
    name = re.sub(r"^\s*(?:[0-9]+|[一二三四五六七八九十]+)[\.、)）]\s*", "", str(raw)).strip()
    name = re.sub(r"^第\s*[0-9一二三四五六七八九十]+\s*集\s*", "", name)
    name = re.sub(r"^(.{2,10}?)(?:被|把|将|让|在|因|为了|为|最终|最后|已经|已|会).*$", r"\1", name)
    name = re.sub(r"[（(].*?[）)]", "", name).strip()
    name = re.split(r"[=＝/；;，,\s：:]", name, maxsplit=1)[0].strip("*`[] ：:-—")
    if len(name) < 2 or len(name) > 12:
        return ""
    if not re.search(r"[\u4e00-\u9fffA-Za-z]", name):
        return ""
    return name


def _tail_episode_text_for_stats(script: str) -> str:
    bodies = _episode_bodies_for_stats(script)
    if not bodies:
        return script[-2200:]
    return "\n".join(body for _idx, body in bodies[-5:])


def _role_alive_action_in_text(text: str, role: str) -> bool:
    strong_alive_terms = ["拉着", "牵着", "扶着", "抱住", "递给", "接过", "醒来", "撤离", "离开"]
    alive_terms = strong_alive_terms + ["站", "走", "跑", "喊", "说", "问", "看着", "点头", "活着", "幸存"]
    for window in _role_windows_for_stats(text, role):
        if _role_subject_alive_action_for_stats(window, role, strong_alive_terms):
            return True
        if _nonliving_reference_for_stats(window):
            continue
        if any(term in window for term in alive_terms):
            return True
    return False


def _role_death_context_in_text(text: str, role: str) -> bool:
    death_terms = ["死亡", "去世", "病逝", "死了", "牺牲", "阵亡", "遇难", "身亡", "丧生", "冻死", "砸死"]
    for window in _role_windows_for_stats(text, role, before=60, after=100):
        if any(term in window for term in death_terms) and not any(term in window for term in ["假死", "未死", "没死", "误以为", "误传"]):
            return True
    return False


def _role_windows_for_stats(text: str, role: str, before: int = 36, after: int = 72) -> list[str]:
    windows: list[str] = []
    for match in re.finditer(re.escape(role), str(text or "")):
        windows.append(str(text)[max(0, match.start() - before) : min(len(str(text)), match.end() + after)])
    return windows


def _nonliving_reference_for_stats(window: str) -> bool:
    terms = ["遗体", "尸体", "墓", "坟", "牌位", "遗像", "骨灰", "遗书", "名字", "名单", "牺牲者", "死者", "回忆", "照片", "录音", "日记", "信", "生前", "悼念", "纪念", "安葬"]
    return any(term in str(window or "") for term in terms)


def _role_subject_alive_action_for_stats(window: str, role: str, action_terms: list[str]) -> bool:
    term_pattern = "|".join(re.escape(term) for term in action_terms)
    pattern = re.compile(
        re.escape(role)
        + r"(?!\s*(?:的|留下|遗体|尸体|名字|名单|生前|遗书|遗像))"
        + rf"[^。！？!?\n]{{0,24}}(?:{term_pattern})"
    )
    return bool(pattern.search(str(window or "")))


def _complete_and_parse_judge(
    *,
    client: BaseLLMClient,
    messages: list[dict[str, str]],
    max_tokens: int,
) -> JudgeResult:
    attempts = [
        {
            "messages": messages,
            "max_tokens": max_tokens,
            "response_format": {"type": "json_object"},
            "label": "full_json",
        },
        {
            "messages": _compact_messages(messages),
            "max_tokens": max(2000, max_tokens),
            "response_format": None,
            "label": "compact_plain_json",
        },
    ]
    errors: list[str] = []
    last_usage = TokenUsage()
    last_text = ""
    last_model = getattr(client, "model", "unknown")
    for attempt in attempts:
        try:
            response = client.complete(
                attempt["messages"],
                temperature=0.1,
                max_tokens=int(attempt["max_tokens"]),
                response_format=attempt["response_format"],
            )
            last_usage = response.usage
            last_text = response.text
            last_model = response.model
            raw_payload = extract_json_object(response.text)
            if "overall_score" not in raw_payload:
                raise ValueError("JSON object missing overall_score")
            payload = normalize_judge_payload(raw_payload)
            payload = _ensure_dimension_keys(payload)
            return JudgeResult(
                payload=payload,
                usage=response.usage,
                raw_text=response.text,
                model=response.model,
                valid_json=True,
            )
        except Exception as exc:
            errors.append(f"{attempt['label']}: {exc}")
    return JudgeResult(
        payload=_judge_failure_payload("Judge did not return valid JSON: " + " | ".join(errors)),
        usage=last_usage,
        raw_text=last_text,
        model=last_model,
        valid_json=False,
    )


def _compact_messages(messages: list[dict[str, str]]) -> list[dict[str, str]]:
    system = (
        "你是严格的中文剧本评价模型。只输出合法JSON，禁止markdown和思考过程。"
        "输出必须以{开头，以}结尾。"
        "字段：overall_score, dimension_scores, constraint_check, strengths, "
        "issues, revision_advice, scoring_rationale。"
    )
    user = messages[-1]["content"]
    rubric_start = user.find("【Rubric】")
    task_start = user.find("【用户任务】")
    script_start = user.find("【待评价剧本】")
    task_block = user[task_start:script_start] if task_start >= 0 and script_start >= 0 else ""
    script_block = user[script_start:] if script_start >= 0 else user[-4000:]
    compact = (
        "按0-100分评价。维度包括任务遵循、逻辑因果、主题深度、人物立体、"
        "转折悬念、结构完整、对白场面、原创性。请指出问题位置和严重程度。"
        "输出短JSON：issues/strengths/revision_advice各最多3条，"
        "每条80字以内，scoring_rationale 120字以内。\n\n"
        f"{task_block[-1800:]}\n\n{script_block[-4500:]}"
    )
    if rubric_start >= 0:
        compact = compact + "\n\n必须使用同一套固定rubric，不要因workflow不同改变标准。"
    return [{"role": "system", "content": system}, {"role": "user", "content": compact}]


def _ensure_dimension_keys(payload: dict[str, Any]) -> dict[str, Any]:
    scores = payload.get("dimension_scores")
    if not isinstance(scores, dict):
        scores = {}
    normalized_scores: dict[str, float] = {}
    for key in JUDGE_DIMENSION_KEYS:
        try:
            normalized_scores[key] = max(0.0, min(100.0, float(scores.get(key, 0))))
        except (TypeError, ValueError):
            normalized_scores[key] = 0.0
    payload["dimension_scores"] = normalized_scores
    return payload


def _judge_failure_payload(description: str) -> dict[str, Any]:
    return normalize_judge_payload(
        {
            "overall_score": 0,
            "dimension_scores": {},
            "constraint_check": {"request_failed": True},
            "strengths": [],
            "issues": [
                {
                    "severity": "critical",
                    "location": "judge_request",
                    "description": description,
                    "suggestion": "Increase JUDGE_TIMEOUT/JUDGE_MAX_TOKENS or use a faster judge model.",
                }
            ],
            "revision_advice": [],
            "scoring_rationale": "Evaluation failed because the judge model request failed.",
        }
    )
