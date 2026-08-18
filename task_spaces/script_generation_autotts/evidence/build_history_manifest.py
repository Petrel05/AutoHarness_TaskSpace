#!/usr/bin/env python3
"""Build a deterministic inventory for the compact workflow/evidence history."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path


TASK_ROOT = Path(__file__).resolve().parents[1]
HISTORY_ROOT = TASK_ROOT / "evidence" / "history"
WORKFLOW_ROOT = TASK_ROOT / "runtime" / "workflows"
OUTPUT = HISTORY_ROOT / "manifest.json"


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def entry(path: Path) -> dict[str, object]:
    return {
        "path": path.relative_to(TASK_ROOT).as_posix(),
        "bytes": path.stat().st_size,
        "sha256": digest(path),
    }


def files_under(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.rglob("*")
        if path.is_file()
        and path != OUTPUT
        and "__pycache__" not in path.parts
        and path.suffix != ".pyc"
    )


def main() -> None:
    workflow_paths = files_under(WORKFLOW_ROOT)
    evidence_paths = files_under(HISTORY_ROOT)
    evidence_kinds = Counter(path.name for path in evidence_paths)
    run_dirs = {
        path.relative_to(HISTORY_ROOT / "runs").parts[0]
        for path in evidence_paths
        if (HISTORY_ROOT / "runs") in path.parents
    }
    payload = {
        "schema_version": 1,
        "scope": "complete workflow source history plus compact reasoning/evaluation evidence",
        "workflow_file_count": len(workflow_paths),
        "evidence_file_count": len(evidence_paths),
        "evidence_run_directory_count": len(run_dirs),
        "evidence_kind_counts": dict(sorted(evidence_kinds.items())),
        "excluded_large_artifacts": [
            "scripts/ and artifacts/ generated screenplay exports",
            "records.jsonl full generated texts and traces",
            "llm_checkpoint.jsonl replay payloads outside the five selected raw archives",
            "stage_outputs/ and stage_events.jsonl per-call payloads",
            "live/review HTML and creator scratch state",
        ],
        "workflows": [entry(path) for path in workflow_paths],
        "evidence": [entry(path) for path in evidence_paths],
    }
    OUTPUT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
