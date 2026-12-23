"""Keep removed product integration out of the RetroRun build path."""
from pathlib import Path
import hashlib
import unittest
ROOT = Path(__file__).resolve().parents[2]
class SourceCleanupTests(unittest.TestCase):
    def test_unused_distribution_and_metapackage_are_absent(self):
        for name in ('packages/amberelec', 'distributions/AmberELEC', 'scripts/update_packages', '.github/README.md'):
            self.assertFalse((ROOT/name).exists(), name)
    def test_controller_database_is_preserved_and_owned_by_system_package(self):
        source=ROOT/'distributions/RetroRunOS/packages/retrorun-system/sources/SDL_GameControllerDB/gamecontrollerdb.txt'
        lines = source.read_bytes().splitlines(keepends=True)
        arc = [line for line in lines if b',rg_arc_joypad,' in line]
        self.assertEqual(len(arc), 1)
        self.assertIn(b',a:b1,b:b3,x:b0,y:b2,', arc[0])
        inherited = b''.join(line for line in lines if line not in arc)
        self.assertEqual(hashlib.sha256(inherited).hexdigest(), '88b244aaca351c475d43d48ac640f4e40f1a32b70c0712436af39984f1c93325')
        recipe=(source.parents[2]/'package.mk').read_text()
        self.assertIn('${PKG_DIR}/sources/SDL_GameControllerDB/gamecontrollerdb.txt', recipe)
    def test_build_entry_points_select_retrorun(self):
        self.assertIn('${DISTRO:-RetroRunOS}', (ROOT/'config/options').read_text())
        self.assertIn('export DISTRO := RetroRunOS', (ROOT/'Makefile').read_text())
        self.assertIn('exec ./tools/build-retrorun-os.sh', (ROOT/'scripts/build_distro').read_text())
        self.assertNotIn('AMBERELEC_LOCK_HELD', (ROOT/'config/path').read_text())
