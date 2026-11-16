"""Rebuilding an early-boot root must not trust stamps for removed files."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[2]

class InitramfsRebuildTests(unittest.TestCase):
    def test_actual_kernel_hook_reinstalls_init_payload_only(self):
        text=(ROOT/'projects/Rockchip/packages/linux/package.mk').read_text()
        start=text.index('  ( cd ${ROOT}\n    rm -rf ${BUILD}/initramfs')
        hook=text[start:text.index('  pkg_lock_status',start)]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);build=root/'build';stamps=root/'stamps';scripts=root/'scripts'
            scripts.mkdir();(build/'initramfs').mkdir(parents=True)
            for name in ['initramfs/install_target','busybox/install_init','glibc/install_init','busybox/install_target']:
                path=stamps/name;path.parent.mkdir(parents=True,exist_ok=True);path.touch()
            install=scripts/'install'
            install.write_text('''#!/bin/bash
set -eu
test "$1" = initramfs
test ! -f "$STAMPS_INSTALL/initramfs/install_target"
test ! -f "$STAMPS_INSTALL/busybox/install_init"
test ! -f "$STAMPS_INSTALL/glibc/install_init"
test -f "$STAMPS_INSTALL/busybox/install_target"
mkdir -p "$BUILD/initramfs/usr/bin"
printf init > "$BUILD/initramfs/init"
''');install.chmod(0o755)
            subprocess.run(['bash','-ec','die(){ exit 91; };\n'+hook],env=dict(os.environ,ROOT=str(root),BUILD=str(build),STAMPS_INSTALL=str(stamps),SCRIPTS=str(scripts)),check=True)
            self.assertEqual((build/'initramfs/init').read_text(),'init')

    def test_image_reinstalls_early_boot_packages_after_parallel_phase(self):
        text=(ROOT/'scripts/image').read_text()
        self.assertLess(text.index('start_multithread_build image'),text.index('${SCRIPTS}/install initramfs'))
        self.assertLess(text.index('${SCRIPTS}/install initramfs'),text.index('Successful build!'))
