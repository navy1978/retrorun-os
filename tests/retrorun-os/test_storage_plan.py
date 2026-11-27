#!/usr/bin/env python3
"""Exercise the native, read-only guard using disposable sparse disk images.

No root, loop devices, mounted filesystems or real block devices are needed.
Uses the host C compiler; optionally set STORAGE_PLAN_BINARY for target tests.
"""
import os
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'distributions/RetroRunOS/packages/retrorun-storage/sources/retrorun-storage-plan.c'


class StoragePlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = tempfile.TemporaryDirectory(prefix='retrorun-storage-build-')
        cls.binary = Path(os.environ.get('STORAGE_PLAN_BINARY', Path(cls.build.name) / 'plan'))
        if 'STORAGE_PLAN_BINARY' not in os.environ:
            subprocess.run(shlex.split(os.environ.get('CC', 'cc')) + [
                '-std=c11', '-Wall', '-Wextra', '-Werror', '-O2',
                str(SOURCE), '-o', str(cls.binary),
            ], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.build.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='retrorun-storage-test-')
        self.addCleanup(self.tmp.cleanup)
        self.disk = Path(self.tmp.name) / 'card.img'
        self.marker = Path(self.tmp.name) / 'factory-marker'
        self.capacity = 8 * 1024**3
        self.first = 32768
        self.boot = 256 * 2048
        self.storage = 1024 * 2048
        self.start = self.first + self.boot + self.storage
        self.count = self.capacity // 512 - 2048 - self.start
        self.identity = 0x1234abcd
        self.mbr = bytearray(512)
        # Nonzero bootloader bytes must be left untouched.
        self.mbr[:440] = bytes(range(220)) * 2
        struct.pack_into('<I', self.mbr, 440, self.identity)
        self.entry(0, 0x0c, self.first, self.boot, boot=0x80)
        self.entry(1, 0x83, self.first + self.boot, self.storage)
        self.mbr[510:] = b'\x55\xaa'
        self.write_disk()
        self.write_marker()

    def entry(self, index, kind, start, count, boot=0):
        offset = 446 + 16 * index
        self.mbr[offset:offset + 16] = bytes(16)
        self.mbr[offset] = boot
        self.mbr[offset + 4] = kind
        struct.pack_into('<II', self.mbr, offset + 8, start, count)

    def write_disk(self):
        with self.disk.open('wb') as stream:
            stream.write(self.mbr)
            stream.truncate(self.capacity)

    def write_marker(self, **changes):
        fields = dict(identity=self.identity, first=self.first, boot=self.boot,
                      storage_start=self.first + self.boot, storage=self.storage)
        fields.update(changes)
        self.marker.write_text('RRGS1 {identity} {first} {boot} {storage_start} {storage}\n'.format(**fields))

    def run_plan(self, mode='new', success=True):
        before = self.disk.read_bytes() if self.disk.stat().st_size < 512 else None
        with self.disk.open('rb') as stream:
            sector_before = stream.read(512)
        stat_before = self.disk.stat()
        result = subprocess.run([str(self.binary), mode, str(self.disk), str(self.marker)],
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        with self.disk.open('rb') as stream:
            self.assertEqual(stream.read(512), sector_before)
        self.assertEqual(self.disk.stat().st_size, stat_before.st_size)
        self.assertEqual(self.disk.stat().st_mtime_ns, stat_before.st_mtime_ns)
        if before is not None:
            self.assertEqual(self.disk.read_bytes(), before)
        if not success:
            self.assertEqual(result.stdout, '')
        return result.stdout.strip()

    def test_fresh_card_has_aligned_bounded_plan(self):
        self.assertEqual(self.run_plan(), f'RRGS1 {self.start} {self.count} absent')

    def test_factory_image_with_512_mib_boot_partition(self):
        boot = 512 * 2048
        storage_start = self.first + boot
        games_start = storage_start + self.storage
        games_count = self.capacity // 512 - 2048 - games_start
        self.entry(0, 0x0c, self.first, boot, boot=0x80)
        self.entry(1, 0x83, storage_start, self.storage)
        self.write_disk()
        self.run_plan(success=False)
        self.write_marker(boot=boot, storage_start=storage_start)
        self.assertEqual(self.run_plan(), f'RRGS1 {games_start} {games_count} absent')

    def test_resume_before_partition_creation(self):
        self.assertEqual(self.run_plan('resume'), f'RRGS1 {self.start} {self.count} absent')

    def test_existing_partition_requires_resume(self):
        self.entry(2, 0x07, self.start, self.count)
        self.write_disk()
        self.run_plan(success=False)
        self.assertEqual(self.run_plan('resume'), f'RRGS1 {self.start} {self.count} present')

    def test_refuses_wrong_existing_partition(self):
        for kind, start, count, boot in [(0x83, self.start, self.count, 0),
                                         (7, self.start + 2048, self.count - 2048, 0),
                                         (7, self.start, self.count - 2048, 0),
                                         (7, self.start, self.count, 0x80)]:
            with self.subTest(kind=kind, start=start, count=count, boot=boot):
                self.entry(2, kind, start, count, boot)
                self.write_disk()
                self.run_plan('resume', success=False)

    def test_refuses_fourth_partition(self):
        self.entry(3, 0x83, self.start, 2048)
        self.write_disk()
        self.run_plan(success=False)

    def test_refuses_empty_entry_with_garbage(self):
        self.mbr[478] = 1
        self.write_disk()
        self.run_plan('resume', success=False)

    def test_refuses_torn_mbr_and_wrong_identity(self):
        for offset in (440, 510, 511):
            with self.subTest(offset=offset):
                self.mbr[offset] ^= 1
                self.write_disk()
                self.run_plan(success=False)
                self.mbr[offset] ^= 1

    def test_refuses_changed_boot_or_storage_geometry(self):
        original = self.mbr[:]
        for offset in (446, 450, 454, 458, 462, 466, 470, 474):
            with self.subTest(offset=offset):
                self.mbr = original[:]
                self.mbr[offset] ^= 1
                self.write_disk()
                self.run_plan(success=False)

    def test_refuses_protective_gpt(self):
        self.entry(0, 0xee, 1, 0xffffffff)
        self.write_disk()
        self.run_plan(success=False)

    def test_refuses_grown_legacy_ext4_even_with_matching_marker(self):
        self.entry(1, 0x83, self.first + self.boot, self.capacity // 512 - self.first - self.boot)
        self.write_disk()
        self.write_marker(storage=self.capacity // 512 - self.first - self.boot)
        self.run_plan(success=False)

    def test_refuses_malformed_markers(self):
        valid = self.marker.read_text()
        cases = ['', 'RRGS0 1 2 3 4 5', valid + 'extra', valid.replace('RRGS1', 'RRGS1\0'),
                 valid.replace(str(self.identity), '-1'), valid.replace(str(self.identity), '+1'),
                 valid.replace(str(self.identity), '18446744073709551616'),
                 valid.replace(str(self.identity), '0'), 'x' * 300, '$(touch /tmp/unexpected)']
        for contents in cases:
            with self.subTest(contents=repr(contents)):
                self.marker.write_text(contents)
                self.run_plan(success=False)

    def test_refuses_marker_for_other_layout(self):
        for changes in ({'boot': 128 * 2048}, {'first': 8192}, {'storage': 32 * 2048},
                        {'storage_start': self.first + self.boot + 2048}):
            with self.subTest(changes=changes):
                self.write_marker(**changes)
                self.run_plan(success=False)

    def test_refuses_symlink_inputs(self):
        target = self.disk.with_suffix('.real')
        self.disk.rename(target)
        self.disk.symlink_to(target)
        self.run_plan(success=False)
        self.disk.unlink()
        target.rename(self.disk)
        target = self.marker.with_suffix('.real')
        self.marker.rename(target)
        self.marker.symlink_to(target)
        self.run_plan(success=False)

    def test_refuses_truncated_and_unaligned_images(self):
        for size in (0, 511, self.capacity - 1):
            with self.subTest(size=size):
                self.capacity = size
                self.write_disk()
                self.run_plan(success=False)

    def test_refuses_small_cards_and_overlarge_mbr(self):
        for size in ((self.start + 256 * 2048) * 512, (0x100000000 + 2048) * 512):
            with self.subTest(size=size):
                self.capacity = size
                self.write_disk()
                self.run_plan(success=False)

    def test_unaligned_card_tail_is_excluded(self):
        self.capacity += 123 * 512
        self.write_disk()
        self.assertEqual(self.run_plan(), f'RRGS1 {self.start} {self.count} absent')


if __name__ == '__main__':
    unittest.main()
