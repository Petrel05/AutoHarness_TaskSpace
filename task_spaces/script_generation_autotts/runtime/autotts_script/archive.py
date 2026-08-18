from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import time
from typing import Any

from .workflow import load_workflow


def archive_workflow(
    *,
    workflow_path: str | Path,
    history_dir: str | Path = "workflows/history",
    note: str = "",
    source: str = "",
) -> dict[str, Any]:
    source_path = Path(workflow_path)
    if not source_path.exists():
        raise FileNotFoundError(source_path)
    history_path = Path(history_dir)
    history_path.mkdir(parents=True, exist_ok=True)
    workflow_name, _run, _module = load_workflow(source_path)
    digest = _sha256_file(source_path)
    archived_name = f"{workflow_name}__{digest[:8]}.py"
    archived_path = history_path / archived_name
    if not archived_path.exists():
        shutil.copyfile(source_path, archived_path)
    entry = {
        "archived_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "workflow_name": workflow_name,
        "sha256": digest,
        "source_path": str(source_path),
        "archived_path": str(archived_path),
        "source": source,
        "note": note,
    }
    manifest_path = history_path / "manifest.jsonl"
    with manifest_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def list_archived_workflows(
    *,
    history_dir: str | Path = "workflows/history",
) -> list[dict[str, Any]]:
    manifest_path = Path(history_dir) / "manifest.jsonl"
    if not manifest_path.exists():
        return []
    entries = []
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entries.append(json.loads(line))
    return entries


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
