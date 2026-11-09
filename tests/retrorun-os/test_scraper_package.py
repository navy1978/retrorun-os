"""The backend package must install independently, without UI/theme files."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT/'distributions/RetroRunOS/packages/retrorun-scraper/package.mk'
GUI = ROOT/'distributions/RetroRunOS/packages/retrorun-launcher/package.mk'

class ScraperPackageTests(unittest.TestCase):
    def test_backend_owns_binary_and_codec_licenses_without_ui_assets(self):
        with tempfile.TemporaryDirectory(prefix='rr-backend-package-') as temporary:
            root = Path(temporary)
            source, build, install = [root/name for name in ('source','build','install')]
            build.mkdir()
            for name in ('LICENSE.txt','DR_FLAC_LICENSE.txt','deps/lzma-25.01/LICENSE','deps/zstd-1.5.7/LICENSE'):
                path = source/'third_party/libchdr'/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(b'codec fixture')
            (source/'LICENSE').write_bytes(b'project license')
            (source/'third_party/minizip').mkdir(parents=True)
            (source/'third_party/minizip/LICENSE').write_bytes(b'MiniZip license')
            (build/'retrorun-scraper').write_bytes(b'backend binary')
            env = dict(os.environ,PKG_BUILD=str(source),INSTALL=str(install))
            result = subprocess.run(['bash','-ec','source "$1"; makeinstall_target','scraper-test',str(PACKAGE)],
                                    cwd=build,env=env,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual((install/'usr/bin/retrorun-scraper').read_bytes(),b'backend binary')
            licenses = install/'usr/share/licenses/retrorun-scraper'
            self.assertEqual({p.name for p in licenses.iterdir()}, {'COPYING','libchdr.txt','dr_flac.txt','lzma.txt','zstd.txt','minizip.txt'})
            self.assertFalse((install/'usr/share/retrorun-launcher').exists())
            self.assertFalse((install/'usr/lib/systemd').exists(), 'No resident scraper service')

    def test_distinct_build_dependencies_and_standalone_cmake_entrypoint(self):
        def fields(package):
            script = 'source "$1"; if declare -F configure_package >/dev/null; then configure_package; fi; printf "%s\\n%s\\n%s\\n" "$PKG_DEPENDS_TARGET" "$PKG_CMAKE_OPTS_TARGET" "$PKG_CMAKE_SCRIPT"'
            return subprocess.check_output(['bash','-ec',script,'recipe',str(package)],
                env=dict(os.environ,PKG_BUILD='/source'),text=True).splitlines()
        deps, options, entry = fields(PACKAGE)
        self.assertFalse(any(name.startswith('SDL') or name=='retrorun-launcher' for name in deps.split()))
        self.assertEqual(entry,'/source/components/scraper/CMakeLists.txt')
        self.assertNotIn('RETRORUN_BUILD_MODULE_AUDIO',options)
        deps, options, entry = fields(GUI)
        self.assertIn('-DRETRORUN_BUILD_SCRAPER=OFF',options)
        self.assertFalse({'curl','openssl','zlib','retrorun-scraper'} & set(deps.split()))
        system = (ROOT/'distributions/RetroRunOS/packages/retrorun-system/package.mk').read_text()
        deps, _, _ = fields(ROOT/'distributions/RetroRunOS/packages/retrorun-system/package.mk')
        self.assertTrue({'retrorun-launcher','retrorun-scraper','retrorun-arcade-check'} <= set(deps.split()))
