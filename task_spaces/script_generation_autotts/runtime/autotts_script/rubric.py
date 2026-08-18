from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .clients import BaseLLMClient
from .judge import extract_json_object


DEFAULT_RUBRIC: dict[str, Any] = {
    "name": "script_rubric_v1",
    "version": 1,
    "score_range": [0, 100],
    "language": "zh-CN",
    "dimensions": [
        {
            "key": "task_following",
            "name": "任务遵循与硬约束",
            "weight": 0.18,
            "criteria": "完整回应用户要求，满足体裁、长度、人物数、必备元素和输出格式。",
        },
        {
            "key": "logic_causality",
            "name": "逻辑因果",
            "weight": 0.16,
            "criteria": "情节推进有清楚因果，冲突、线索和结尾解释不跳跃、不自相矛盾。",
        },
        {
            "key": "theme_depth",
            "name": "主题深度",
            "weight": 0.14,
            "criteria": "具体主题鲜明，有现实或情感层次，避免空泛口号和生硬说教。",
        },
        {
            "key": "character_depth",
            "name": "人物立体程度",
            "weight": 0.14,
            "criteria": "人物有清楚动机、关系和变化，选择与行动符合人物处境。",
        },
        {
            "key": "twist_suspense",
            "name": "转折与悬念设置",
            "weight": 0.12,
            "criteria": "悬念、误导或反转有铺垫，转折既意外又合理。",
        },
        {
            "key": "structure_completeness",
            "name": "结构完整性",
            "weight": 0.10,
            "criteria": "标题、具体主题、人物表、故事大纲、分集剧情层次清晰，起承转合完整。",
        },
        {
            "key": "dialogue_scene",
            "name": "对白与场面可拍性",
            "weight": 0.08,
            "criteria": "场景动作、对白张力和画面感足够，适合短剧或微电影呈现。",
        },
        {
            "key": "originality",
            "name": "原创性与新鲜感",
            "weight": 0.08,
            "criteria": "设定和解决方式有新意，避免模板化桥段和廉价反转。",
        },
    ],
    "severity_policy": {
        "critical": "严重违背任务、缺失核心结构、结尾无法解释或价值表达明显错误。",
        "major": "影响整体质量的因果断裂、人物动机缺失、主题浅薄或关键约束未满足。",
        "minor": "局部表达、节奏、铺垫、对白或细节可信度问题。",
    },
    "overall_score_policy": {
        "90-100": "优秀，可直接作为高质量初稿。",
        "80-89": "良好，有少量可改进处。",
        "70-79": "合格，存在影响观感的明确问题。",
        "60-69": "勉强可用，需要较多重写。",
        "0-59": "不合格，核心要求或剧作质量失败。",
    },
}


def load_rubric(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_rubric(rubric: dict[str, Any], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(rubric, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def rubric_hash(rubric: dict[str, Any]) -> str:
    data = json.dumps(rubric, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:16]


def generate_rubric_with_judge(client: BaseLLMClient) -> dict[str, Any]:
    prompt = (
        "请为中文短剧/微电影剧本生成任务制定一个通用、透明、可复用的评分rubric。"
        "输出必须是JSON对象，包含name、version、score_range、dimensions、"
        "severity_policy、overall_score_policy。dimensions需覆盖任务遵循、逻辑因果、"
        "主题深度、人物立体程度、转折悬念、结构完整性、对白场面、原创性，"
        "每个维度包含key、name、weight、criteria，权重总和为1。"
    )
    response = client.complete(
        [
            {"role": "system", "content": "你是专业剧本评审标准设计者，只输出JSON。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=2400,
        response_format={"type": "json_object"},
    )
    rubric = extract_json_object(response.text)
    if not isinstance(rubric.get("dimensions"), list):
        raise ValueError("Judge rubric does not contain dimensions list")
    return rubric


def ensure_rubric(
    path: str | Path,
    *,
    client: BaseLLMClient | None = None,
    from_judge: bool = False,
) -> dict[str, Any]:
    path = Path(path)
    if path.exists():
        return load_rubric(path)
    rubric = generate_rubric_with_judge(client) if from_judge and client else DEFAULT_RUBRIC
    save_rubric(rubric, path)
    return rubric

