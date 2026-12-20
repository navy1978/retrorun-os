#!/usr/bin/env python3
"""Describe the exact firmware packages shipped in a GitHub Release."""
import argparse
import hashlib
import json
from pathlib import Path
import re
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
    digest = hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return {
        "asset": archive.name,
        "size": archive.stat().st_size,
        "staging": staging + 32 * 1024 * 1024,
        "sha256": digest.hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    devices = ("RG351P", "RG351V", "RG351MP", "RG353", "RG503", "RG552", "RGARCD")
    parser.add_argument("version")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--device", choices=devices, help="Build a single-target lab manifest")
    args = parser.parse_args()
    version = args.version
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-rc\.[0-9]+)?", version):
        raise ValueError("Invalid firmware version")
    root = args.directory
    targets = {}
    for target in (args.device,) if args.device else devices:
        stem = f"RetroRunOS-{target}.aarch64-{version}"
        if not args.device and not (root / f"{stem}.img.gz").is_file():
            raise FileNotFoundError(f"{stem}.img.gz")
        targets[target] = describe(root / f"{stem}.tar")
    (root / "ota-manifest.json").write_text(json.dumps({
        "schema": 1, "version": version, "targets": targets,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
