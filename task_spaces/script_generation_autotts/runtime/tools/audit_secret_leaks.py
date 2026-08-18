#!/usr/bin/env python3
"""Scan artifacts for exact environment secret values without printing them."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from typing import Iterable


SECRET_NAME_RE = re.compile(r"(?:API_KEY|TOKEN|SECRET|PASSWORD)$", re.IGNORECASE)
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules"}
SKIP_FILENAMES = {".env"}
MAX_FILE_BYTES = 32 * 1024 * 1024


def read_secrets(env_path: Path, names: set[str] | None = None) -> dict[str, bytes]:
    secrets: dict[str, bytes] = {}
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if names is not None and key not in names:
            continue
        if names is None and not SECRET_NAME_RE.search(key):
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if len(value) < 8 or value.startswith("${"):
            continue
        secrets[key] = value.encode("utf-8")
    return secrets


def iter_files(paths: Iterable[Path], *, env_path: Path) -> Iterable[Path]:
    env_resolved = env_path.resolve()
    for root in paths:
        candidates = [root] if root.is_file() else root.rglob("*")
        for path in candidates:
            if not path.is_file() or path.is_symlink():
                continue
            if path.resolve() == env_resolved or path.name in SKIP_FILENAMES:
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
            except OSError:
                continue
            yield path


def audit_paths(
    *,
    env_path: Path,
    paths: list[Path],
    secret_names: set[str] | None = None,
) -> dict:
    secrets = read_secrets(env_path, secret_names)
    matches: list[dict[str, str]] = []
    scanned = 0
    for path in iter_files(paths, env_path=env_path):
        try:
            data = path.read_bytes()
        except OSError:
            continue
        scanned += 1
        for name, secret in secrets.items():
            if secret in data:
                matches.append({"variable": name, "file": str(path)})
    return {
        "passed": not matches,
        "scanned_files": scanned,
        "secret_variable_count": len(secrets),
        "matches": matches,
        "secret_values_printed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env-file", required=True)
    parser.add_argument("--paths", nargs="+", required=True)
    parser.add_argument("--secret-names", nargs="+")
    args = parser.parse_args()
    result = audit_paths(
        env_path=Path(args.env_file),
        paths=[Path(value) for value in args.paths],
        secret_names=set(args.secret_names) if args.secret_names else None,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
