"""Media packages preserve target ABI links, headers and image constraints."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[2]
PACKAGES=ROOT/'distributions/RetroRunOS/packages'

class MediaStackTests(unittest.TestCase):
    def test_mpp_install_preserves_runtime_links_and_stages_build_headers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);build=root/'build';source=root/'source'
            (build/'mpp').mkdir(parents=True)
            (build/'mpp/librockchip_mpp.so.0').write_bytes(b'ELF fixture')
            (build/'mpp/librockchip_mpp.so.1').symlink_to('librockchip_mpp.so.0')
            (build/'mpp/librockchip_mpp.so').symlink_to('librockchip_mpp.so.1')
            (build/'rockchip_mpp.pc').write_text('prefix=/usr\n')
            (source/'inc').mkdir(parents=True);(source/'inc/rk_mpi.h').write_text('header')
            (source/'LICENSES').mkdir();(source/'LICENSES/Apache-2.0').write_text('license')
            env=dict(os.environ,INSTALL=str(root/'image'),SYSROOT_PREFIX=str(root/'sdk'),PKG_BUILD=str(source))
            subprocess.run(['bash','-ec','source "$1"; makeinstall_target','test',str(PACKAGES/'rkmpp/package.mk')],cwd=build,env=env,check=True)
            self.assertEqual((root/'image/usr/lib/librockchip_mpp.so.1').read_bytes(),b'ELF fixture')
            self.assertTrue((root/'image/usr/lib/librockchip_mpp.so.1').is_symlink())
            self.assertEqual((root/'sdk/usr/include/rockchip/rk_mpi.h').read_text(),'header')
            self.assertFalse((root/'image/usr/include').exists())
            self.assertTrue((root/'image/usr/share/licenses/rkmpp/Apache-2.0').is_file())

    def test_ffmpeg_configuration_keeps_target_sysroot_and_tested_decoder_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            configure=root/'configure';configure.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > args\n');configure.chmod(0o755)
            env=dict(os.environ,PKG_BUILD=str(root),TARGET_PREFIX='target-',SYSROOT_PREFIX='/fixture/sysroot',CC='target-gcc',CXX='target-g++',AR='target-ar',NM='target-nm',HOST_CC='host-cc',TOOLCHAIN='/fixture/toolchain',CFLAGS='-O2',LDFLAGS='')
            subprocess.run(['bash','-ec','get_pkg_directory(){ echo /fixture/rkmpp; }; source "$1"; post_unpack; configure_target','test',str(PACKAGES/'ffmpeg/package.mk')],env=env,check=True)
            self.assertEqual((root/'VERSION').read_text().strip(),'6.1.6-rkmpp-797387de1c9c')
            args=(root/'args').read_text().splitlines()
            for arg in ['--enable-rkmpp','--enable-libdrm','--sysroot=/fixture/sysroot','--disable-autodetect','--disable-static','--enable-shared']:
                self.assertIn(arg,args)
            self.assertNotIn('--enable-rkrga',args)
            self.assertNotIn('--enable-nonfree',args)

    def test_validator_requires_matching_backend_and_no_development_overlays(self):
        text=(ROOT/'tools/check-retrorun-os-root.py').read_text()
        self.assertIn("require('/usr/lib/libretrorun-frontend-backend.so.7')",text)
        for name in ['ffmpeg','rkmpp','mpv']:
            recipe=(PACKAGES/name/'package.mk').read_text()
            self.assertNotIn('/tmp/rr-',recipe)
            self.assertNotIn('/storage/.local',recipe)
            self.assertIn('PKG_SHA256=',recipe)

    def test_network_timestamp_recovery_is_packaged_not_a_development_wrapper(self):
        recipe=(PACKAGES/'retrorun-system/package.mk').read_text()
        self.assertIn('RETRORUN_MPV_TS_RECOVERY=1',recipe)
        patch=(PACKAGES/'mpv/patches/mpv-003-mpegts-timestamp-recovery.patch').read_text()
        self.assertIn('ts-discontinuity-threshold',patch)
        self.assertIn('matches_avinputformat_name(priv, "mpegts")',patch)
