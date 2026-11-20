"""The core's generated revision must not inherit the firmware Git revision."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT/'packages/games/libretro/pcsx_rearmed/package.mk'

@unittest.skipUnless(shutil.which('make') and shutil.which('bash'), 'make and bash required')
class PcsxPackageTests(unittest.TestCase):
    def test_generated_revision_is_pinned_even_with_forced_upstream_rule(self):
        for device, platform in [('RG351P', 'rk3326'), ('RG552', 'rk3399')]:
            with self.subTest(device=device), tempfile.TemporaryDirectory() as directory:
                build = Path(directory)
                (build/'include').mkdir()
                (build/'Makefile.libretro').write_text('''all: include/revision.h
\t@cp include/revision.h captured-revision
\t@printf '%s' '$(platform)' > captured-platform
include/revision.h: FORCE
\t@printf '#define REV "enclosing-firmware-revision"\\n' > $@
.PHONY: all FORCE
''')
                subprocess.run(['bash', '-ec', 'source "$1"; make_target', 'test', str(PACKAGE)],
                    env=dict(os.environ, PKG_BUILD=str(build), DEVICE=device), check=True, capture_output=True)
                self.assertEqual((build/'captured-revision').read_text(), '#define REV "da2cb8ec"\n')
                self.assertEqual((build/'captured-platform').read_text(), platform)
