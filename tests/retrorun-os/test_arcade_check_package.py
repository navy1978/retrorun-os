"""Independent checker packaging and source-matched, post-strip DAT binding."""
from pathlib import Path
import hashlib,os,subprocess,sys,tempfile,unittest,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[2]
PKG=ROOT/'distributions/RetroRunOS/packages/retrorun-arcade-check/package.mk'
class ArcadeCheckPackageTests(unittest.TestCase):
 def test_worker_and_host_only_compiler_install(self):
  self.assertIn('components/arcade-check/CMakeLists.txt',PKG.read_text())
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);source=root/'src';build=root/'build';build.mkdir();(source/'tools').mkdir(parents=True)
   (source/'LICENSE').write_text('fixture');(source/'tools/compile-arcade-dat.py').write_text('# build only\n');(build/'retrorun-arcade-check').write_bytes(b'ELF fixture')
   subprocess.run(['bash','-ec','source "$1"; makeinstall_target','test',str(PKG)],cwd=build,env=dict(os.environ,PKG_BUILD=str(source),INSTALL=str(root/'install'),SYSROOT_PREFIX=str(root/'sysroot')),check=True)
   self.assertTrue((root/'install/usr/bin/retrorun-arcade-check').is_file())
   self.assertTrue((root/'sysroot/usr/lib/retrorun-build/compile-arcade-dat.py').is_file())
   self.assertFalse(list((root/'install').rglob('*.py')))
 def test_assembly_uses_exact_installed_core_and_source_dat(self):
  text=(PKG.parent.parent/'retrorun-system/package.mk').read_text()
  self.assertIn('$(get_build_dir "${package}")',text);self.assertIn('$(get_pkg_version "${package}")',text)
  self.assertIn('--core "${INSTALL}/system/cores/${core}"',text)
  self.assertIn('ClrMame Pro XML, Arcade only',text);self.assertIn('metadata/mame2003-plus.xml',text)
  gui=(PKG.parent.parent/'retrorun-launcher/package.mk').read_text();self.assertIn('retrorun-arcade-check',gui);self.assertIn('-DRETRORUN_BUILD_ARCADE_CHECK=OFF',gui)
 def test_assembled_root_detects_dat_core_mismatch(self):
  with tempfile.TemporaryDirectory() as temporary:
   root=Path(temporary);core=root/'system/cores/fbneo_libretro.so';core.parent.mkdir(parents=True);core.write_bytes(b'synthetic core')
   bundle=root/'usr/share/retrorun-arcade-check/fbneo_libretro.so';bundle.mkdir(parents=True);data=b'synthetic records';(bundle/'records.bin').write_bytes(data)
   index=E.Element('arcadeDat',version='1',core=core.name,revision='fixture',coreSha256=hashlib.sha256(core.read_bytes()).hexdigest(),dataSha256=hashlib.sha256(data).hexdigest());E.ElementTree(index).write(bundle/'index.xml')
   def check():return subprocess.run([sys.executable,str(ROOT/'tools/check-retrorun-os-root.py'),str(root)],capture_output=True,text=True,timeout=10)
   first=check();self.assertNotIn('Traceback',first.stderr);self.assertNotIn('Arcade DAT/core identity mismatch',first.stdout+first.stderr)
   core.write_bytes(b'changed core');changed=check();self.assertIn('Arcade DAT/core identity mismatch: fbneo_libretro.so',changed.stdout+changed.stderr)
if __name__=='__main__':unittest.main()
