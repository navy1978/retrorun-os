"""PortMaster data must not exempt a real RetroArch or system ELF from checks."""
import pathlib,shutil,subprocess,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
class PortMasterImagePolicyTests(unittest.TestCase):
 def test_translator_and_seed_have_narrow_exceptions(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);binary=root/'usr/bin';binary.mkdir(parents=True)
   for name in ('retrorun-portmaster','python3'):(binary/name).write_text('fixture')
   shim=ROOT/'distributions/RetroRunOS/packages/retrorun-portmaster/sources/retroarch'
   shutil.copyfile(shim,binary/'retroarch')
   seed=root/'usr/share/retrorun-portmaster/PortMaster';seed.mkdir(parents=True)
   (seed/'foreign').write_bytes(b'\x7fELFfixture')
   def check():return subprocess.run([sys.executable,str(ROOT/'tools/check-retrorun-os-root.py'),str(root),'--readelf',shutil.which('false')],capture_output=True,text=True).stderr
   errors=check();self.assertNotIn('Unexpected RetroArch',errors);self.assertNotIn('readelf failed',errors)
   (binary/'retroarch').write_bytes(b'\x7fELFfixture')
   errors=check();self.assertIn('Unexpected RetroArch',errors);self.assertIn('readelf failed: usr/bin/retroarch',errors)
