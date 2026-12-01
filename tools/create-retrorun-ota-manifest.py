#!/usr/bin/env python3
"""Describe the exact firmware packages shipped in a GitHub Release."""
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile


def describe(archive):
    with tarfile.open(archive, "r:") as package:
        members = package.getmembers()
        prefix = archive.stem + "/target/"
        required = {prefix + name for name in ("KERNEL", "SYSTEM", "KERNEL.md5", "SYSTEM.md5")}
        payload = [member for member in members if member.name in required]
        if len(payload) != len(required) or {member.name for member in payload} != required or any(
                not member.isfile() or not member.size for member in payload):
            raise ValueError(f"{archive.name}: invalid update payload")
        staging = sum((member.size + 4095) // 4096 * 4096 for member in payload)
    with archive.open("rb") as stream:
        return {
            "asset": archive.name,
            "size": archive.stat().st_size,
            "staging": staging + 32 * 1024 * 1024,
            "sha256": hashlib.file_digest(stream, "sha256").hexdigest(),
        }


def main():
    version, directory = sys.argv[1:]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-rc\.[0-9]+)?", version):
        raise ValueError("Invalid firmware version")
    root = Path(directory)
    targets = {}
    for target in ("RG351P", "RG351V", "RG351MP"):
        stem = f"RetroRunOS-{target}.aarch64-{version}"
        if not (root / f"{stem}.img.gz").is_file():
            raise FileNotFoundError(f"{stem}.img.gz")
        targets[target] = describe(root / f"{stem}.tar")
    (root / "ota-manifest.json").write_text(json.dumps({
        "schema": 1, "version": version, "targets": targets,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
