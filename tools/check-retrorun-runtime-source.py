#!/usr/bin/env python3
"""Check a runtime candidate against the prepared OS package sources.

Run BEFORE building an overlay runtime. The reference must already include all
OS package patches; a clean upstream checkout is not an equivalent OS candidate.
"""
import argparse
import hashlib
from pathlib import Path


def inputs(root):
    return {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (root / 'src').rglob('*')
            if path.is_file() and path.suffix in {'.h', '.hpp', '.cpp', '.c', '.cc'}}


def differences(source, reference):
    actual, expected = inputs(source), inputs(reference)
    if not actual or not expected:
        raise ValueError('Both trees must contain runtime source files')
    return sorted(name for name in actual.keys() | expected.keys()
                  if actual.get(name) != expected.get(name))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--reference', type=Path, required=True)
    args = parser.parse_args()
    changed = differences(args.source, args.reference)
    if changed:
        print('Runtime candidate differs from the patched OS source:')
        print('\n'.join(changed))
        return 1
    print('Runtime source parity: PASS (src/ matches the prepared OS package)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
