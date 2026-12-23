#!/usr/bin/env python3
"""Snapshot tracked inputs for the existing firmware image verifier."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

files = {}
for name in subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0"):
    if not name:
        continue
    path = Path(name)
    if path.is_symlink():
        files[name] = "symlink:" + str(path.readlink())
    else:
        with path.open("rb") as stream:
            digest = hashlib.sha256()
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
            files[name] = digest.hexdigest()
manifest = {
    "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    "source_sha256": hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest(),
    "files": files,
}
Path(sys.argv[1]).write_text(json.dumps(manifest, indent=2) + "\n")
