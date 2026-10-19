#!/usr/bin/env python3
"""Compile the vendor hwdb on the build host, without reading host/user rules."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate_database(data):
    if len(data) < 80:
        raise ValueError('Truncated hardware database')
    signature, version, size, header, node, child, value, root, nodes, strings = struct.unpack('<8s9Q', data[:80])
    if (signature != b'KSLPHHRH' or size != len(data) or header < 80 or
            node != 24 or child != 16 or value not in (16, 32) or
            header+nodes+strings != size or not header <= root < header+nodes):
        raise ValueError('Unsupported or invalid hardware database layout')
    return version


def prepare(image_root, cache, compiler):
    image_root, cache = Path(image_root).resolve(), Path(cache).resolve()
    executable = shutil.which(str(compiler))
    if not executable:
        raise RuntimeError('Install a native systemd-hwdb compiler on the Linux build host')
    executable = str(Path(executable).resolve())
    version = subprocess.check_output([executable, '--version'], text=True).splitlines()[0]
    source = image_root/'usr/lib/udev/hwdb.d'
    files = sorted(source.glob('*.hwdb'))
    if not files or any(p.is_symlink() or not p.is_file() for p in files):
        raise ValueError('Expected regular vendor hwdb sources')
    inputs = {p.name: digest(p.read_bytes()) for p in files}
    identity = {'compiler_version': version, 'compiler_sha256': digest(Path(executable).read_bytes()),
                'sources': inputs, 'recipe': 'isolated-relative-root-strict-usr-v1'}
    key = digest(json.dumps(identity, sort_keys=True).encode())
    entry = cache/key
    entry.mkdir(parents=True, exist_ok=True)
    database, metadata = entry/'hwdb.bin', entry/'manifest.json'
    cached = False
    try:
        data = database.read_bytes()
        validate_database(data)
        cached = json.loads(metadata.read_text())['database_sha256'] == digest(data)
    except (OSError, ValueError, KeyError):
        pass
    if not cached:
        with tempfile.TemporaryDirectory(prefix='compile-', dir=entry) as work:
            work = Path(work)
            root = work/'root'
            destination = root/'usr/lib/udev/hwdb.d'
            destination.mkdir(parents=True)
            # Do not follow the image /etc symlink into build-host /storage.
            (root/'etc/udev/hwdb.d').mkdir(parents=True)
            (root/'lib').symlink_to('usr/lib')  # Host compilers may use /lib/udev.
            for path in files:
                shutil.copyfile(path, destination/path.name)
            result = subprocess.run([executable, '--strict', '--usr', '--root=root', 'update'],
                                    cwd=work, check=True, text=True, capture_output=True)
            data = (root/'usr/lib/udev/hwdb.bin').read_bytes()
            validate_database(data)
            # A relative root avoids temporary build paths in the binary's provenance strings.
            info = {**identity, 'database_sha256': digest(data), 'database_bytes': len(data),
                    'database_tool_version': validate_database(data), 'compiler_diagnostics': result.stderr.strip()}
            database.write_bytes(data)
            metadata.write_text(json.dumps(info, indent=2, sort_keys=True)+'\n')
    target = image_root/'usr/lib/udev/hwdb.bin'
    temporary = target.with_name('hwdb.bin.new')
    temporary.write_bytes(data)
    temporary.chmod(0o644)
    os.replace(temporary, target)
    manifest = image_root/'usr/share/retrorun-os/hwdb-build.json'
    manifest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(metadata, manifest)
    return {'cached': cached, 'bytes': len(data), 'sha256': digest(data), 'compiler': version}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--cache', required=True, type=Path)
    parser.add_argument('--compiler', default=os.environ.get('RETRORUN_HWDB_COMPILER', 'systemd-hwdb'))
    args = parser.parse_args()
    print(json.dumps(prepare(args.root, args.cache, args.compiler)))


if __name__ == '__main__':
    main()
