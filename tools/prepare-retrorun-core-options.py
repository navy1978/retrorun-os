#!/usr/bin/env python3
"""Bind previously audited option catalogs to exact cores in a SquashFS image.

Build-time only: never executes cores or ships Python in the target image.
Only catalogs for audited binaries can be installed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET


def state_identity(data):
    """Existing RetroRun RRIDENTITY1 FNV-1a64, computed once at image build."""
    value = 14695981039346656037
    for byte in data:
        value = ((value ^ byte) * 1099511628211) & 0xffffffffffffffff
    return f'{value:016x}'


def prepare(root, templates, device=None, *, omit_unaudited=False):
    root, templates = Path(root), Path(templates)
    manifest = json.loads((templates/'manifest.json').read_text())
    if manifest.get('version') != 1:
        raise ValueError('Unsupported core catalog manifest')
    cores = root/'system/cores'
    records = manifest['cores']
    if set(records) != {p.name for p in cores.glob('*.so')}:
        raise ValueError('Core/catalog allowlist mismatch; audit new or removed cores')
    pending = []
    for name, record in sorted(records.items()):
        if not re.fullmatch(r'[a-zA-Z0-9_.-]+\.so', name):
            raise ValueError('Invalid catalog core filename')
        core = cores/name
        catalog = templates/(name+'.xml')
        if not core.is_file() or core.is_symlink() or not catalog.is_file() or catalog.stat().st_size > 128*1024:
            raise ValueError('Invalid core/catalog file: '+name)
        binary = core.read_bytes()
        digest = hashlib.sha256(binary).hexdigest()
        audited = digest in (record['core_sha256'], record.get('device_sha256', {}).get(device))
        if not audited and not omit_unaudited:
            raise ValueError('Core changed; regenerate option audit: '+name)
        data = catalog.read_bytes()
        if hashlib.sha256(data).hexdigest() != record['catalog_sha256']:
            raise ValueError('Catalog checksum mismatch: '+name)
        tree = ET.fromstring(data)
        if tree.tag != 'coreOptions' or tree.get('core') != name or len(tree.findall('option')) != record['options']:
            raise ValueError('Invalid audited catalog: '+name)
        record['core_sha256'] = digest
        if not audited:
            print(f'Omitting unaudited core options: {name} ({digest})')
            records[name] = {'core_sha256': digest, 'catalog_available': False}
            continue
        stamp = core.stat()
        # SHA-256 was verified above; do not trust stale template identities.
        tree.set('identity', state_identity(binary))
        tree.set('bytes', str(stamp.st_size))
        # SquashFS stores second-resolution inode times. The runtime compares
        # against that read-only inode; assembled-root validation uses the same.
        tree.set('modified', str(stamp.st_mtime_ns//1_000_000_000*1_000_000_000))
        pending.append((name+'.xml', ET.tostring(tree, encoding='utf-8', xml_declaration=True)))
    if device:
        manifest['target'] = f'{device} / aarch64'
    destination = root/'usr/share/retrorun-core-manager/core-options'
    destination.mkdir(parents=True, exist_ok=True)
    # Validate everything before replacing any installed catalog.
    for name, data in pending:
        temporary = destination/(name+'.pending')
        temporary.write_bytes(data)
        temporary.replace(destination/name)
    for old in destination.glob('*.xml'):
        if old.name not in {name for name, _ in pending}:
            old.unlink()
    (destination.parent/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return len(pending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('templates', type=Path)
    parser.add_argument('--device')
    parser.add_argument('--omit-unaudited', action='store_true')
    args = parser.parse_args()
    print('Prepared %d audited core catalogs' % prepare(args.root, args.templates, args.device, omit_unaudited=args.omit_unaudited))
