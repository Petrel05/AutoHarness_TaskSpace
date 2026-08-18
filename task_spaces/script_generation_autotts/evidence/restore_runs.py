#!/usr/bin/env python3
"""Restore checksum-verified immutable run evidence from split archives."""

from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
from pathlib import Path
import shutil
import tarfile
import tempfile


HERE = Path(__file__).resolve().parent
ARCHIVES = HERE / "archives"
MANIFEST = HERE / "archive_manifest.json"
DEFAULT_OUTPUT = HERE / "runs"


def _join_and_verify(entry: dict[str, object], destination: Path) -> None:
    archive_name = str(entry["archive"])
    parts = sorted(ARCHIVES.glob(f"{archive_name}.part-*.b64"))
    expected_parts = int(entry["parts"])
    if len(parts) != expected_parts:
        raise RuntimeError(
            f"{archive_name}: expected {expected_parts} parts, found {len(parts)}"
        )

    digest = hashlib.sha256()
    with destination.open("wb") as output:
        for part in parts:
            encoded = b"".join(part.read_bytes().split())
            try:
                chunk = base64.b64decode(encoded, validate=True)
            except (ValueError, binascii.Error) as exc:
                raise RuntimeError(f"{part.name}: invalid Base64 payload") from exc
            digest.update(chunk)
            output.write(chunk)
    actual = digest.hexdigest()
    expected = str(entry["sha256"])
    if actual != expected:
        raise RuntimeError(f"{archive_name}: SHA-256 mismatch: {actual} != {expected}")


def _safe_members(archive: tarfile.TarFile, run_id: str) -> list[tarfile.TarInfo]:
    members = archive.getmembers()
    prefix = f"{run_id}/"
    for member in members:
        name = member.name
        if name != run_id and not name.startswith(prefix):
            raise RuntimeError(f"unexpected archive member outside {run_id}: {name}")
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise RuntimeError(f"unsafe archive path: {name}")
        if member.issym() or member.islnk():
            raise RuntimeError(f"links are not allowed in evidence archives: {name}")
    return members


def restore(entry: dict[str, object], output_root: Path, verify_only: bool) -> None:
    run_id = str(entry["run_id"])
    final_path = output_root / run_id
    if final_path.exists() and not verify_only:
        raise FileExistsError(f"refusing to overwrite existing run: {final_path}")

    with tempfile.TemporaryDirectory(prefix=f"restore-{run_id}-") as temporary:
        temp_root = Path(temporary)
        joined = temp_root / str(entry["archive"])
        _join_and_verify(entry, joined)
        if verify_only:
            print(f"verified {run_id}")
            return

        extracted = temp_root / "extracted"
        extracted.mkdir()
        with tarfile.open(joined, "r:gz") as archive:
            members = _safe_members(archive, run_id)
            archive.extractall(extracted, members=members, filter="data")
        restored = extracted / run_id
        if not restored.is_dir():
            raise RuntimeError(f"archive did not restore expected directory: {run_id}")
        output_root.mkdir(parents=True, exist_ok=True)
        shutil.move(str(restored), str(final_path))
        print(f"restored {run_id} -> {final_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", action="append", help="restore only this run; repeatable")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = list(manifest["archives"])
    selected = set(args.run_id or [])
    known = {str(entry["run_id"]) for entry in entries}
    unknown = selected - known
    if unknown:
        raise SystemExit(f"unknown run id(s): {', '.join(sorted(unknown))}")
    for entry in entries:
        if not selected or str(entry["run_id"]) in selected:
            restore(entry, args.output.resolve(), args.verify_only)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
