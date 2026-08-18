#!/usr/bin/env python3
"""Verify raw benchmark entries and keep report-only evidence out of strict gates."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _record_metrics(path: Path, case_id: str) -> tuple[float, int]:
    matches = [record for record in _read_jsonl(path) if str(record.get("case_id")) == case_id]
    judged = [record for record in matches if isinstance(record.get("judge"), dict)]
    if len(judged) != 1:
        raise ValueError(f"expected one judged record for {case_id} in {path}, found {len(judged)}")
    record = judged[0]
    score = float(record["judge"]["overall_score"])
    usage = record.get("workflow_metadata", {}).get("production_usage", {})
    tokens = int(usage.get("total_tokens") or record.get("production_tokens") or 0)
    return score, tokens


def verify_registry(registry_path: Path, *, root: Path) -> dict[str, Any]:
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    issues: list[str] = []
    rows: list[dict[str, Any]] = []
    raw_verified = 0
    report_only = 0
    strict_pair_count = 0

    for case in registry.get("cases", []):
        case_id = str(case["case_id"])
        row = {"case_id": case_id, "label": case.get("label"), "versions": {}}
        raw_versions = 0
        for version in ("v18", "v20"):
            entry = case[version]
            source_type = entry.get("source_type")
            result = {"source_type": source_type, "score": float(entry["expected_score"])}
            if source_type == "run_record":
                path = root / entry["records_path"]
                try:
                    score, tokens = _record_metrics(path, case_id)
                    if score != float(entry["expected_score"]):
                        issues.append(f"{case_id}:{version}:score expected {entry['expected_score']} got {score}")
                    if tokens != int(entry["expected_production_tokens"]):
                        issues.append(
                            f"{case_id}:{version}:tokens expected {entry['expected_production_tokens']} got {tokens}"
                        )
                    result.update(score=score, production_tokens=tokens, verified=True, path=str(path))
                    raw_verified += 1
                    raw_versions += 1
                except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
                    issues.append(f"{case_id}:{version}:raw evidence error: {exc}")
                    result.update(verified=False, path=str(path))
            elif source_type == "report_only":
                source = root / entry["source_path"]
                if not source.is_file():
                    issues.append(f"{case_id}:{version}:missing report source {source}")
                result.update(verified=False, source_path=str(source), gate_eligible=False)
                report_only += 1
            else:
                issues.append(f"{case_id}:{version}:unknown source_type {source_type}")
            row["versions"][version] = result
        if raw_versions == 2:
            strict_pair_count += 1
        rows.append(row)

    v18_scores = [row["versions"]["v18"]["score"] for row in rows]
    v20_scores = [row["versions"]["v20"]["score"] for row in rows]
    return {
        "passed": not issues,
        "registry": str(registry_path),
        "raw_verified_entries": raw_verified,
        "report_only_entries": report_only,
        "strict_raw_pair_count": strict_pair_count,
        "formal_five_case_gate_supported": strict_pair_count == len(rows),
        "directional_score_means": {
            "v18": sum(v18_scores) / len(v18_scores),
            "v20": sum(v20_scores) / len(v20_scores),
            "gate_eligible": False,
        },
        "rows": rows,
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--registry",
        default="benchmarks/v18_v20_evidence_registry.json",
    )
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    result = verify_registry(Path(args.registry), root=Path(args.root))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
