"""Vendor compiler isolation/cache tests; never touches host hardware state."""
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('prepare_hwdb',ROOT/'tools/prepare-retrorun-hwdb.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class VendorHwdbTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='rr-test-hwdb-');self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.image=self.root/'image';self.cache=self.root/'cache'
        self.sources=self.image/'usr/lib/udev/hwdb.d';self.sources.mkdir(parents=True)
        (self.sources/'20-vendor.hwdb').write_text('usb:v1234*\n ID_VENDOR_FROM_DATABASE=Fixture\n')
        user=self.root/'user';user.mkdir();(user/'99-user.hwdb').write_text('must not enter vendor image')
        (self.image/'etc/udev').mkdir(parents=True);(self.image/'etc/udev/hwdb.d').symlink_to(user)
        self.compiler=self.root/'compiler';self.count=self.root/'calls'
        self.compiler.write_text('''#!/usr/bin/env python3
from pathlib import Path
import struct,sys
if '--version' in sys.argv:print('fixture compiler 255');sys.exit(0)
assert sys.argv[1:]==['--strict','--usr','--root=root','update']
assert not list(Path('root/etc/udev/hwdb.d').iterdir()), 'User rules leaked'
assert Path('root/lib').is_symlink()
count=Path('''+repr(str(self.count))+''');count.write_text(str(int(count.read_text())+1) if count.exists() else '1')
# Valid layout with one 24-byte node and a one-byte strings section.
data=struct.pack('<8s9Q',b'KSLPHHRH',255,105,80,24,16,32,80,24,1)+bytes(25)
Path('root/usr/lib/udev/hwdb.bin').write_bytes(data)
''');self.compiler.chmod(0o700)

    def prepare(self):return module.prepare(self.image,self.cache,self.compiler)

    def test_isolates_user_rules_and_publishes_valid_database(self):
        result=self.prepare();self.assertFalse(result['cached'])
        self.assertEqual(module.validate_database((self.image/'usr/lib/udev/hwdb.bin').read_bytes()),255)
        info=json.loads((self.image/'usr/share/retrorun-os/hwdb-build.json').read_text())
        self.assertEqual(list(info['sources']),['20-vendor.hwdb'])
        self.assertEqual(info['database_sha256'],result['sha256'])

    def test_identical_build_reuses_cache(self):
        self.prepare();self.assertTrue(self.prepare()['cached']);self.assertEqual(self.count.read_text(),'1')

    def test_source_change_or_removal_invalidates_cache(self):
        self.prepare();(self.sources/'99-extra.hwdb').write_text('usb:*\n KEY=VALUE\n')
        self.assertFalse(self.prepare()['cached']);self.assertEqual(self.count.read_text(),'2')
        (self.sources/'20-vendor.hwdb').unlink();self.assertFalse(self.prepare()['cached'])
        self.assertEqual(self.count.read_text(),'3')

    def test_corrupt_cache_is_rebuilt(self):
        self.prepare();next(self.cache.glob('*/hwdb.bin')).write_bytes(b'broken')
        self.assertFalse(self.prepare()['cached']);self.assertEqual(self.count.read_text(),'2')

    def test_compiler_failure_preserves_previous_database(self):
        self.prepare();old=(self.image/'usr/lib/udev/hwdb.bin').read_bytes()
        self.compiler.write_text('#!/bin/sh\ncase "$1" in --version) echo broken;; *) exit 1;; esac\n')
        with self.assertRaises(subprocess.CalledProcessError):self.prepare()
        self.assertEqual((self.image/'usr/lib/udev/hwdb.bin').read_bytes(),old)

    def test_empty_sources_and_vendor_symlinks_are_refused(self):
        (self.sources/'20-vendor.hwdb').unlink()
        with self.assertRaises(ValueError):self.prepare()
        (self.sources/'20-vendor.hwdb').symlink_to(self.root/'user/99-user.hwdb')
        with self.assertRaises(ValueError):self.prepare()

    def test_bad_database_layout_is_refused(self):
        with self.assertRaises(ValueError):module.validate_database(b'not a database')
        data=struct.pack('<8s9Q',b'KSLPHHRH',255,105,80,24,16,999,80,24,1)+bytes(25)
        with self.assertRaises(ValueError):module.validate_database(data)


if __name__=='__main__':unittest.main()
