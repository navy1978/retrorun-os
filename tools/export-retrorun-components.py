#!/usr/bin/env python3
"""Export a clean launcher Git revision and update its eight OS source pins."""
import argparse
import hashlib
import io
import json
import re
from pathlib import Path
import subprocess
import tarfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('launcher', type=Path)
    parser.add_argument('--review-manifest', type=Path, help='Explicit reviewed working-tree file hashes; no implicit untracked files')
    args = parser.parse_args()
    source = args.launcher.resolve()
    root = Path(__file__).resolve().parents[1]

    def git(*args):
        return subprocess.check_output(['git', '-C', str(source), *args])

    if not args.review_manifest and git('status', '--porcelain', '--untracked-files=all').strip():
        parser.error('launcher checkout must be clean, including untracked files')
    commit = git('rev-parse', 'HEAD').decode().strip()
    files = {}
    with tarfile.open(fileobj=io.BytesIO(git('archive', '--format=tar', commit))) as archive:
        for entry in archive:
            if entry.isdir():
                continue
            if not entry.isfile():
                parser.error(f'unsupported Git archive entry: {entry.name}')
            files[entry.name] = (archive.extractfile(entry).read(), entry.mode)
    if args.review_manifest:
        reviewed = json.loads(args.review_manifest.read_text())['launcher']
        if reviewed['base_commit'] != commit:
            parser.error('reviewed base commit differs')
        changed = set(git('diff', '--name-only', 'HEAD').decode().splitlines())
        if not changed <= set(reviewed['files']):
            parser.error('unreviewed tracked changes')
        for name, digest in reviewed['files'].items():
            path = source / name
            if path.is_symlink() or not path.resolve().is_relative_to(source):
                parser.error('unsafe reviewed path: ' + name)
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                parser.error('reviewed file changed: ' + name)
            files[name] = (data, 0o755 if path.stat().st_mode & 0o111 else 0o644)
    hashes = {name: hashlib.sha256(data).hexdigest()
              for name, (data, _) in sorted(files.items())}
    snapshot = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
    version = f'1.0.0-rc.1-s{snapshot[:12]}' if args.review_manifest else f'1.0.0-rc.1-g{commit[:12]}'
    prefix = f'retrorun-components-{version}'
    manifest = dict(base_commit=commit, snapshot_sha256=snapshot,
                    working_tree_snapshot=bool(args.review_manifest), files=hashes)
    files['SOURCE-MANIFEST.json'] = ((json.dumps(manifest, indent=2, sort_keys=True)+'\n').encode(), 0o644)
    directory = root/'distributions/RetroRunOS/sources/retrorun-components'
    destination = directory/f'{prefix}.tar.xz'
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode='w:xz', format=tarfile.PAX_FORMAT) as archive:
        for name, (data, mode) in sorted(files.items()):
            entry = tarfile.TarInfo(f'{prefix}/{name}')
            entry.size, entry.mode, entry.mtime = len(data), mode, 0
            archive.addfile(entry, io.BytesIO(data))
    payload = output.getvalue()
    checksum = hashlib.sha256(payload).hexdigest()
    packages = root/'distributions/RetroRunOS/packages'
    recipes = []
    for recipe in sorted(packages.glob('retrorun-*/package.mk')):
        text = recipe.read_text()
        if 'sources/retrorun-components/retrorun-components-' not in text:
            continue
        text = re.sub(r'^# Source export.*$', f'# Source export based on launcher {commit[:8]}; see SOURCE-MANIFEST.json.', text, flags=re.M)
        text = re.sub(r'^PKG_VERSION="[^"]+"', f'PKG_VERSION="{version}"', text, flags=re.M)
        text = re.sub(r'^PKG_SHA256="[^"]+"', f'PKG_SHA256="{checksum}"', text, flags=re.M)
        recipes.append((recipe, text))
    if len(recipes) != 8:
        parser.error(f'expected eight component recipes, found {len(recipes)}')
    if destination.exists() and destination.read_bytes() != payload:
        parser.error(f'existing archive differs: {destination}')
    destination.write_bytes(payload)
    for recipe, text in recipes:
        recipe.write_text(text)
    print(json.dumps(dict(archive=str(destination), sha256=checksum,
                         launcher_commit=commit, files=len(hashes), recipes=len(recipes)), indent=2))


if __name__ == '__main__':
    main()
