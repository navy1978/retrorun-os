"""Boot graphics bounds, PNG alpha coverage and non-scrolling console details."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class BootSplashTests(unittest.TestCase):
    def test_first_boot_never_draws_logo_but_normal_boot_does(self):
        source = (ROOT/'packages/sysutils/busybox/scripts/init').read_text()
        start = source.index('retrorun_boot_info() {')
        functions = source[start:source.index('\ndo_reboot() {', start)]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ['dev', 'splash', 'storage/.config', 'sysroot/etc',
                         'sysroot/usr/lib/retrorun-os']:
                (root/name).mkdir(parents=True, exist_ok=True)
            (root/'dev/fb0').touch()
            (root/'splash/splash-640.png').touch()
            (root/'storage/.config/device').write_text('RG351MP')
            (root/'sysroot/etc/os-release').write_text('ID=retrorunos\nVERSION=fixture\n')
            helper = root/'sysroot/usr/lib/retrorun-os/retrorun-firstboot'
            helper.write_text('#!/bin/sh\nprintf "preparing\\n" >> "$BOOT_LOG"\n')
            helper.chmod(0o755)
            functions = re.sub(r'/(sysroot|storage|splash|dev)(?=/|[\s";])',
                               lambda match: str(root)+match.group(), functions)
            prelude = '''progress(){ :; }; debug_msg(){ :; }
fbset(){ echo 'geometry 640 480 640 480 32'; }
ply-image(){ printf 'logo\\n' >> "$BOOT_LOG"; }
DEVICE='Anbernic RG351MP'
'''
            env = dict(os.environ, BOOT_LOG=str(root/'calls'))
            marker = root/'storage/.retrorun-firstboot-pending'
            marker.touch()
            for _ in range(2):
                subprocess.run(['bash','-ec',prelude+functions+'\nload_splash'],env=env,check=True)
            self.assertEqual((root/'calls').read_text().splitlines(),['preparing','preparing'])
            self.assertFalse((root/'dev/console').exists())
            marker.unlink()
            subprocess.run(['bash','-ec',prelude+functions+'\nload_splash'],env=env,check=True)
            self.assertEqual((root/'calls').read_text().splitlines(),['preparing','preparing','logo'])
            self.assertIn(b'Device:',(root/'dev/console').read_bytes())

    def test_kernel_cursor_is_hidden_only_for_retrorun(self):
        options = ROOT/'projects/Rockchip/devices/RG351MP/options'
        for distro in ['RetroRunOS','AmberELEC']:
            result = subprocess.check_output(['bash','-c',
                                             'source "$1"; if [ "$DISTRO" = RetroRunOS ]; then source "$2"; fi; printf "%s" "$EXTRA_CMDLINE"',
                                             'test',str(options),str(ROOT/'distributions/RetroRunOS/device-options')],
                                             env=dict(os.environ,TARGET_ARCH='aarch64',DISTRO=distro,
                                                      DEVICE='RG351MP',DISTRO_DIR=str(ROOT/'distributions')))
            self.assertEqual(b'vt.global_cursor_default=0' in result,distro=='RetroRunOS')

    def test_native_layout_and_transparent_white_pixels(self):
        compiler = shutil.which('cc')
        if not compiler:
            self.skipTest('native C compiler unavailable')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'layout.c'
            source.write_text(r'''
#include <assert.h>
#include "retrorun-splash.h"
int main(void) {
  struct rr_splash_rect mp = rr_splash_layout(640, 480, 441, 147);
  assert(mp.x == 12 && mp.y == 12 && mp.width == 360 && mp.height == 120);
  for (int w=1; w<2048; w+=13) for (int h=1; h<1200; h+=17) {
    struct rr_splash_rect r = rr_splash_layout(w,h,441,147);
    assert(r.x>=0 && r.y>=0 && r.x+r.width<=w && r.y+r.height<=h);
  }
  for (unsigned a=0; a<256; ++a) {
    uint32_t p=rr_splash_white((a<<24)|0x00ff0080);
    assert(((p>>16)&255)==a && ((p>>8)&255)==a && (p&255)==a);
  }
  assert(rr_splash_white(0x00ff0000)==0xff000000);
  assert(rr_splash_white(0xff000000)==0xffffffff);
  assert(rr_splash_layout(0,480,441,147).width==0);
  return 0;
}
''')
            executable = root / 'layout'
            subprocess.run([compiler, '-std=c99', '-Wall', '-Wextra', '-Werror',
                            '-I', str(ROOT/'distributions/RetroRunOS/splash'),
                            str(source), '-o', str(executable)], check=True)
            subprocess.run([str(executable)], check=True)

    def test_real_console_formatter_does_not_scroll_or_wrap(self):
        source = (ROOT/'packages/sysutils/busybox/scripts/init').read_text()
        start = source.index('retrorun_boot_info() {')
        function = source[start:source.index('\nload_splash() {', start)]
        env = dict(os.environ, S_DEVICE='Anbernic RG351MP',
                   LIBREELEC_ARCH='RG351MP.aarch64', VERSION='1.0.0-rc.1',
                   BUILD_ID='1234567890abcdef', BUILD_DATE='Tue Nov 10 08:30:22 UTC 2026')
        env.pop('COREELEC_DEVICE', None)
        output = subprocess.check_output(['bash', '-c', function+'\nretrorun_boot_info 480'], env=env)
        self.assertIn(b'\x1b[21;1H', output)
        self.assertEqual(output.count(b'\n'), 3)
        self.assertFalse(output.endswith(b'\n'))
        self.assertIn(b'RG351MP.aarch64', output)
        self.assertIn(b'1.0.0-rc.1 (1234567)', output)
        clean = re.sub(rb'\x1b\[[0-9;]*[A-Za-z]', b'', output)
        self.assertTrue(all(len(line)<=64 for line in clean.splitlines()))

    def test_portrait_board_console_metadata_fits_native_columns(self):
        source=(ROOT/'packages/sysutils/busybox/scripts/init').read_text()
        start=source.index('retrorun_boot_info() {')
        function=source[start:source.index('\nload_splash() {',start)]
        output=subprocess.check_output(['bash','-c',function+'\nretrorun_boot_info 320'],env=dict(os.environ,S_DEVICE='Anbernic RG351P',VERSION='V'*100,BUILD_DATE='B'*100))
        self.assertIn(b'\x1b[13;1H',output)
        clean=re.sub(rb'\x1b\[[0-9;]*[A-Za-z]',b'',output)
        self.assertEqual(output.count(b'\n'),3)
        self.assertTrue(all(len(line)<=48 for line in clean.splitlines()))

    def test_long_build_metadata_is_bounded(self):
        source = (ROOT/'packages/sysutils/busybox/scripts/init').read_text()
        start = source.index('retrorun_boot_info() {')
        function = source[start:source.index('\nload_splash() {', start)]
        output = subprocess.check_output(['bash', '-c', function+'\nretrorun_boot_info 480'],
                                         env=dict(os.environ, S_DEVICE='D'*200,
                                                  VERSION='V'*200, BUILD_DATE='B'*200))
        clean = re.sub(rb'\x1b\[[0-9;]*[A-Za-z]', b'', output)
        self.assertEqual(len(clean.splitlines()), 4)
        self.assertTrue(all(len(line)<=64 for line in clean.splitlines()))
