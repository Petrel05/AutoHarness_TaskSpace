from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any


ISSUE_FAMILIES: dict[str, tuple[str, ...]] = {
    "turn_pacing": ("转变", "情感转折", "稍快", "过快", "触动", "抉择"),
    "foreshadow_payoff": ("铺垫", "伏笔", "前文无", "回收", "出现突兀", "关系突兀"),
    "logic_or_rule_consistency": (
        "逻辑",
        "规则",
        "冲突",
        "前后矛盾",
        "规则矛盾",
        "状态矛盾",
        "不一致",
        "可信",
        "技术",
        "校验",
        "交代",
        "来源",
        "边界",
        "容错",
    ),
    "pressure_sustain": ("时间压力", "紧迫", "倒计时", "危机提示", "压力淡化"),
    "scene_voice_genre_fit": (
        "主题表达",
        "现实隐喻",
        "情感层次",
        "说教",
        "生活化对话",
        "破坏紧张气氛",
        "喜剧感不足",
        "类型预期",
        "语调偏正剧",
        "幽默桥段",
        "对白",
        "台词",
        "叙述性提示",
        "可拍性",
        "白话",
        "观众理解",
        "术语稍密集",
    ),
    "character_depth": ("人物", "类型化", "控制欲", "脆弱", "孤独", "自我矛盾", "立体"),
    "subtext_symbolism": ("象征", "直白", "潜台词", "沉默", "微妙"),
    "ending_resolution": ("结尾", "收束", "仓促", "升华", "后续"),
    "length_constraint": (
        "字数",
        "长度",
        "低于",
        "超过",
        "全文",
        "汉字",
        "字符数",
        "中文字符",
        "总字符",
        "未达到最低",
        "总长",
    ),
    "judge_format_failure": ("Judge did not return valid JSON", "judge_request", "valid JSON"),
}


@dataclass
class EvidenceGateDecision:
    baseline_workflow: str
    candidate_workflow: str
    baseline_summary: str
    candidate_summary: str
    passed: bool
    reasons: list[str]
    baseline_quality: float
    candidate_quality: float
    quality_delta: float
    baseline_production_tokens: int
    candidate_production_tokens: int
    token_ratio: float
    baseline_valid_judge_count: int
    candidate_valid_judge_count: int
    baseline_invalid_judge_count: int
    candidate_invalid_judge_count: int
    min_valid_count: int
    max_invalid_count: int
    min_quality_delta: float
    max_token_ratio: float

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_summary(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evidence_gate(
    *,
    baseline_summary_path: str | Path,
    candidate_summary_path: str | Path,
    min_valid_count: int = 5,
    max_invalid_count: int = 0,
    min_quality_delta: float = 0.0,
    max_token_ratio: float = 1.05,
) -> EvidenceGateDecision:
    baseline = load_summary(baseline_summary_path)
    candidate = load_summary(candidate_summary_path)

    baseline_quality = _quality_for_gate(baseline)
    candidate_quality = _quality_for_gate(candidate)
    quality_delta = candidate_quality - baseline_quality
    baseline_tokens = int(baseline.get("production_tokens") or 0)
    candidate_tokens = int(candidate.get("production_tokens") or 0)
    token_ratio = (
        candidate_tokens / baseline_tokens
        if baseline_tokens > 0 and candidate_tokens > 0
        else float("inf")
    )
    baseline_valid = int(baseline.get("valid_judge_count") or 0)
    candidate_valid = int(candidate.get("valid_judge_count") or 0)
    baseline_invalid = int(baseline.get("invalid_judge_count") or 0)
    candidate_invalid = int(candidate.get("invalid_judge_count") or 0)

    reasons: list[str] = []
    if baseline_valid < min_valid_count:
        reasons.append(f"baseline_valid_judge_count<{min_valid_count}")
    if candidate_valid < min_valid_count:
        reasons.append(f"candidate_valid_judge_count<{min_valid_count}")
    if baseline_invalid > max_invalid_count:
        reasons.append(f"baseline_invalid_judge_count>{max_invalid_count}")
    if candidate_invalid > max_invalid_count:
        reasons.append(f"candidate_invalid_judge_count>{max_invalid_count}")
    if quality_delta < min_quality_delta:
        reasons.append(f"quality_delta<{min_quality_delta:g}")
    if token_ratio > max_token_ratio:
        reasons.append(f"token_ratio>{max_token_ratio:g}")

    return EvidenceGateDecision(
        baseline_workflow=_workflow_label(baseline, baseline_summary_path),
        candidate_workflow=_workflow_label(candidate, candidate_summary_path),
        baseline_summary=str(baseline_summary_path),
        candidate_summary=str(candidate_summary_path),
        passed=not reasons,
        reasons=reasons,
        baseline_quality=baseline_quality,
        candidate_quality=candidate_quality,
        quality_delta=quality_delta,
        baseline_production_tokens=baseline_tokens,
        candidate_production_tokens=candidate_tokens,
        token_ratio=token_ratio,
        baseline_valid_judge_count=baseline_valid,
        candidate_valid_judge_count=candidate_valid,
        baseline_invalid_judge_count=baseline_invalid,
        candidate_invalid_judge_count=candidate_invalid,
        min_valid_count=min_valid_count,
        max_invalid_count=max_invalid_count,
        min_quality_delta=float(min_quality_delta),
        max_token_ratio=float(max_token_ratio),
    )


def write_gate_decision(decision: EvidenceGateDecision, path: str | Path) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(decision.as_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def evidence_review(
    *,
    records_path: str | Path,
    min_case_support: int = 2,
    include_invalid: bool = False,
) -> dict[str, Any]:
    records = _load_records(records_path)
    families: dict[str, dict[str, Any]] = {}
    valid_count = 0
    invalid_count = 0
    workflow_names: set[str] = set()
    for record in records:
        workflow_name = record.get("workflow_name")
        if workflow_name:
            workflow_names.add(str(workflow_name))
        valid = bool(record.get("judge_valid_json"))
        if valid:
            valid_count += 1
        else:
            invalid_count += 1
            if not include_invalid:
                continue
        judge = record.get("judge") if isinstance(record.get("judge"), dict) else {}
        for issue in judge.get("issues", []) or []:
            if not isinstance(issue, dict):
                continue
            labels = classify_issue(issue)
            for label in labels:
                item = families.setdefault(
                    label,
                    {
                        "family": label,
                        "issue_count": 0,
                        "case_ids": set(),
                        "severity_counts": {},
                        "examples": [],
                    },
                )
                item["issue_count"] += 1
                item["case_ids"].add(str(record.get("case_id", "")))
                severity = str(issue.get("severity") or "unknown")
                item["severity_counts"][severity] = item["severity_counts"].get(severity, 0) + 1
                if len(item["examples"]) < 5:
                    item["examples"].append(
                        {
                            "case_id": record.get("case_id"),
                            "score": judge.get("overall_score"),
                            "judge_valid_json": valid,
                            "severity": severity,
                            "location": issue.get("location", ""),
                            "description": issue.get("description", ""),
                            "suggestion": issue.get("suggestion", ""),
                        }
                    )
    family_list = [_finalize_family(item, min_case_support) for item in families.values()]
    family_list.sort(
        key=lambda item: (
            item["mechanism_candidate"],
            item["case_count"],
            item["issue_count"],
            item["severity_weight"],
        ),
        reverse=True,
    )
    return {
        "records_path": str(records_path),
        "workflow_names": sorted(workflow_names),
        "record_count": len(records),
        "valid_judge_count": valid_count,
        "invalid_judge_count": invalid_count,
        "include_invalid": bool(include_invalid),
        "min_case_support": int(min_case_support),
        "families": family_list,
        "mechanism_candidates": [
            item
            for item in family_list
            if item["mechanism_candidate"] and item["family"] not in {"judge_format_failure", "other"}
        ],
        "evaluation_infrastructure_candidates": [
            item
            for item in family_list
            if item["mechanism_candidate"] and item["family"] == "judge_format_failure"
        ],
        "single_case_observations": [
            item for item in family_list if not item["mechanism_candidate"]
        ],
    }


def write_evidence_review(review: dict[str, Any], path: str | Path) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(review, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def classify_issue(issue: dict[str, Any]) -> list[str]:
    text = " ".join(
        str(issue.get(key) or "")
        for key in ("severity", "location", "description", "suggestion")
    )
    labels = [
        family
        for family, keywords in ISSUE_FAMILIES.items()
        if any(keyword in text for keyword in keywords)
    ]
    if "length_constraint" in labels:
        labels = [
            label
            for label in labels
            if label in {"length_constraint", "judge_format_failure"}
        ]
    if "scene_voice_genre_fit" in labels and _is_scene_voice_primary(text):
        labels = [
            label
            for label in labels
            if label not in {"logic_or_rule_consistency", "character_depth"}
        ]
    return labels or ["other"]


def _is_scene_voice_primary(text: str) -> bool:
    return any(
        keyword in text
        for keyword in (
            "对白",
            "台词",
            "叙述性提示",
            "可拍性",
            "白话",
            "观众理解",
            "术语稍密集",
            "说教",
            "生活化对话",
        )
    )


def _quality_for_gate(summary: dict[str, Any]) -> float:
    if "mean_quality_valid_judges" in summary:
        return float(summary.get("mean_quality_valid_judges") or 0.0)
    return float(summary.get("mean_quality") or 0.0)


def _workflow_label(summary: dict[str, Any], summary_path: str | Path) -> str:
    if summary.get("workflow_name"):
        return str(summary["workflow_name"])
    source_records = str(summary.get("source_records") or "")
    if source_records:
        return Path(source_records).parent.name or Path(source_records).stem
    path = Path(summary_path)
    return path.parent.name or path.stem


def _load_records(path: str | Path) -> list[dict[str, Any]]:
    records = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        records.append(json.loads(line))
    return records


def _finalize_family(item: dict[str, Any], min_case_support: int) -> dict[str, Any]:
    severity_counts = dict(item["severity_counts"])
    case_ids = sorted(case_id for case_id in item["case_ids"] if case_id)
    severity_weight = (
        3 * int(severity_counts.get("critical", 0))
        + 2 * int(severity_counts.get("major", 0))
        + int(severity_counts.get("minor", 0))
    )
    return {
        "family": item["family"],
        "issue_count": int(item["issue_count"]),
        "case_count": len(case_ids),
        "case_ids": case_ids,
        "severity_counts": severity_counts,
        "severity_weight": severity_weight,
        "mechanism_candidate": item["family"] != "other" and len(case_ids) >= int(min_case_support),
        "examples": item["examples"],
    }
