"""Real package installation preserves the shared backend ABI and notices."""
from pathlib import Path
import os, subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[2]
PKG=ROOT/'distributions/RetroRunOS/packages/retrorun-frontend-backend/package.mk'
class FrontendBackendPackageTests(unittest.TestCase):
    def test_shared_library_and_licenses_without_gui_or_daemon(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'source';build=root/'build';install=root/'install'
            build.mkdir();source.mkdir();(source/'LICENSE').write_text('GPL fixture')
            license=source/'components/system-service/rcheevos-auth/LICENSE';license.parent.mkdir(parents=True);license.write_text('MIT fixture')
            binary=build/'libretrorun-frontend-backend.so.1.0.0';binary.write_bytes(b'ELF fixture')
            (build/'libretrorun-frontend-backend.so.1').symlink_to(binary.name)
            (build/'libretrorun-frontend-backend.so').symlink_to('libretrorun-frontend-backend.so.1')
            subprocess.run(['bash','-ec','source "$1"; makeinstall_target','test',str(PKG)],cwd=build,env=dict(os.environ,INSTALL=str(install),PKG_BUILD=str(source),SYSROOT_PREFIX=str(root/"sysroot")),check=True)
            self.assertEqual((install/'usr/lib/libretrorun-frontend-backend.so.1').read_bytes(),b'ELF fixture')
            self.assertTrue((install/'usr/lib/libretrorun-frontend-backend.so').is_symlink())
            self.assertEqual(len(list((install/'usr/share/licenses/retrorun-frontend-backend').iterdir())),2)
            self.assertEqual((root/"sysroot/usr/lib/libretrorun-frontend-backend.so").read_bytes(),b"ELF fixture")
            self.assertFalse((install/'usr/bin').exists());self.assertFalse((install/'usr/lib/systemd').exists())
    def test_gui_uses_installed_backend_and_rc_identity(self):
        gui=(PKG.parent.parent/'retrorun-launcher/package.mk').read_text()
        self.assertIn('toolchain retrorun-frontend-backend ',gui)
        self.assertIn('-DRETRORUN_USE_SYSTEM_BACKEND=ON',gui)
        self.assertIn('-DRETRORUN_LAUNCHER_VERSION=1.0.0-rc.1',gui)
        self.assertIn('1.0.0-rc.1',(ROOT/'distributions/RetroRunOS/version').read_text())
        self.assertNotIn('AmberELEC/options',(ROOT/'distributions/RetroRunOS/options').read_text())
