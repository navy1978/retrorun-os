"""Exercise the early mount hook with disposable records and a shadowing blkid.

Only the block-node predicate is replaced with a regular-file predicate. Mount
is a shell stub; no real filesystem, block device or namespace is modified.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT/'distributions/RetroRunOS/packages/retrorun-system/sources/mount-games'


class GamesMountTests(unittest.TestCase):
    def run_hook(self, kind='exfat', label='GAMES', flash_card=0):
        with tempfile.TemporaryDirectory(prefix='rr-games-mount-') as work:
            root = Path(work)
            for name in ('dev', 'storage', 'flash'):
                (root/name).mkdir()
            (root/'dev/mmcblk0p3').touch()
            records = root/'mounts'
            records.write_text(
                f'{root}/dev/mmcblk0p2 {root}/storage ext4 rw 0 0\n'
                f'{root}/dev/mmcblk{flash_card}p1 {root}/flash vfat ro 0 0\n')
            native = root/'native-blkid'
            native.write_text('''#!/bin/sh
[ "$1" = -s ] && [ "$3" = -o ] && [ "$4" = value ] || exit 2
case "$2" in TYPE) printf '%s\\n' "$TEST_KIND";; LABEL) printf '%s\\n' "$TEST_LABEL";; *) exit 2;; esac
''')
            native.chmod(0o700)
            source = HOOK.read_text().replace('/usr/sbin/blkid', str(native))
            source = source.replace('/proc/mounts', str(records))
            source = source.replace('/dev/mmcblk', str(root/'dev/mmcblk'))
            source = source.replace('/storage', str(root/'storage'))
            source = source.replace('/flash', str(root/'flash'))
            source = source.replace('[ -b "$rr_games" ]', '[ -f "$rr_games" ]')
            log = root/'mount-called'
            # Emulate BusyBox standalone ash's applet preference. Its output
            # includes every field even when -s/-o were supplied (observed on MP).
            source += '''
blkid() { printf '/dev/mmcblk0p3: LABEL="GAMES" TYPE="exfat"\\n'; }
mount() { printf '%s\\n' "$*" > "$TEST_MOUNT_LOG"; }
mount_retrorun_games
'''
            env = {**os.environ, 'TEST_KIND': kind, 'TEST_LABEL': label,
                   'TEST_MOUNT_LOG': str(log)}
            result = subprocess.run(['sh', '-c', source], env=env,
                                    capture_output=True, text=True, timeout=5)
            return result.returncode, log.read_text() if log.exists() else ''

    def test_native_probe_bypasses_shadowing_applet(self):
        status, mount = self.run_hook()
        self.assertEqual(status, 0)
        self.assertIn('-t exfat -o rw,noatime,nodev,nosuid,noexec', mount)

    def test_foreign_type_is_not_mounted(self):
        status, mount = self.run_hook(kind='ext4')
        self.assertNotEqual(status, 0)
        self.assertEqual(mount, '')

    def test_foreign_label_is_not_mounted(self):
        status, mount = self.run_hook(label='OTHER')
        self.assertNotEqual(status, 0)
        self.assertEqual(mount, '')

    def test_different_boot_card_is_not_mounted(self):
        status, mount = self.run_hook(flash_card=1)
        self.assertNotEqual(status, 0)
        self.assertEqual(mount, '')


if __name__ == '__main__':
    unittest.main()
