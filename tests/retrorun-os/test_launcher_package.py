"""Exercise the actual out-of-source package install with disposable artifacts."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / 'distributions/RetroRunOS/packages/retrorun-launcher/package.mk'


class LauncherPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='rr-launcher-package-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source, self.build, self.install = [self.root / name for name in ('source', 'build', 'install')]
        self.build.mkdir()
        def put(path, content):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        self.put = put
        put(self.source/'resources/credits.txt', b'credits fixture')
        # The source locale directory intentionally has no compiled catalog.
        put(self.source/'resources/locale/README.md', b'generated catalogs belong in the build tree')
        put(self.source/'resources/themes/default/theme.xml', b'source theme fixture')
        for name in ['freegames','demoscene','testsuite']:
            put(self.source/('resources/'+name+'/catalog.json'), b'{}')
        put(self.source/'resources/themes/neon-blue/native-theme.xml', b'blue theme fixture')
        put(self.source/'resources/themes/default/systems/gb/console.png', b'blueprint fixture')
        put(self.source/'resources/themes/default/licenses/example.txt', b'attribution fixture')
        self.catalog = self.build/'resources/locale/it/LC_MESSAGES/retrorun-launcher.mo'
        put(self.catalog, b'compiled catalog fixture')
        for name in ('retrorun-launcher', 'retrorun-launcher-session', 'retrorun-module-probe'):
            put(self.build/name, name.encode())

    def install_package(self):
        env = dict(os.environ, PKG_BUILD=str(self.source), PKG_DIR=str(PACKAGE.parent),
                   INSTALL=str(self.install), DISTRO_DIR=str(self.root/'dist'), DISTRO='RetroRunOS')
        return subprocess.run(['bash', '-ec', 'source "$1"; makeinstall_target', 'package-test', str(PACKAGE)],
                              cwd=self.build, env=env, capture_output=True)

    def test_installs_compiled_catalog_from_build_tree(self):
        result = self.install_package()
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        destination = self.install/'usr/share/retrorun-launcher/locale/it/LC_MESSAGES/retrorun-launcher.mo'
        self.assertEqual(destination.read_bytes(), self.catalog.read_bytes())
        self.assertFalse((self.install/'usr/bin/retrorun-scraper').exists())
        self.assertFalse((self.install/'usr/share/licenses/retrorun-launcher-disc').exists())

    def test_missing_build_catalog_tree_fails_install(self):
        import shutil
        shutil.rmtree(self.build/'resources/locale')
        self.assertNotEqual(self.install_package().returncode, 0)

    def test_installs_theme_and_attribution_from_pinned_launcher_source(self):
        result = self.install_package()
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        source = self.source/'resources/themes/default'
        installed = self.install/'usr/share/retrorun-launcher/themes/default'
        for original in source.rglob('*'):
            if original.is_file():
                self.assertEqual((installed/original.relative_to(source)).read_bytes(), original.read_bytes())
        self.assertFalse((self.root/'dist').exists(), 'OS-owned theme tree must not be needed')

    def test_missing_source_theme_fails_instead_of_using_stale_os_copy(self):
        import shutil
        shutil.rmtree(self.source/'resources/themes/default')
        self.put(self.root/'dist/RetroRunOS/themes/default/theme.xml', b'stale OS theme')
        self.assertNotEqual(self.install_package().returncode, 0)
