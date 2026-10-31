"""The installed suite includes its catalog, not ROMs or extra services."""
from pathlib import Path
import hashlib,json,os,re,subprocess,tarfile,tempfile,unittest
ROOT=Path(__file__).resolve().parents[2]
DISTRO=ROOT/'distributions/RetroRunOS'
PKG=DISTRO/'packages/retrorun-system-service/package.mk'
class EmulatorSuitePackageTests(unittest.TestCase):
 def test_catalog_source_and_install(self):
  recipe=PKG.read_text();version=re.search(r'^PKG_VERSION="([^"]+)"',recipe,re.M)[1];sha=re.search(r'^PKG_SHA256="([^"]+)"',recipe,re.M)[1]
  archive=DISTRO/'sources/retrorun-components'/('retrorun-components-'+version+'.tar.xz');self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(),sha)
  with tarfile.open(archive) as tar:
   catalog=tar.extractfile('retrorun-components-'+version+'/resources/testsuite/test-roms.json').read()
   for name in tar.getnames():
    if name.endswith(('.gb','.gbc','.gba','.nes','.wad')):
     # Existing example-library files are plain text, not executable game data.
     self.assertIn('/examples/roms/',name)
     self.assertEqual(tar.extractfile(name).read(),b'RetroRun Launcher placeholder ROM file.\n')
  parsed=json.loads(catalog);self.assertEqual(parsed['version'],1);self.assertEqual(len([e for e in parsed['entries'] if e.get('download')]),5)
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);source=root/'source';build=root/'build';install=root/'install';build.mkdir()
   for path,data in [('LICENSE',b'GPL fixture'),('components/system-service/rcheevos-auth/LICENSE',b'MIT fixture'),('components/system-service/licenses/libarchive-COPYING',b'BSD fixture'),('resources/testsuite/test-roms.json',catalog)]:
    target=source/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
   (build/'retrorun-system-service').write_bytes(b'ELF fixture')
   subprocess.run(['bash','-ec','source "$1"; makeinstall_target','test',str(PKG)],cwd=build,env=dict(os.environ,INSTALL=str(install),PKG_BUILD=str(source)),check=True)
   self.assertEqual((install/'usr/share/retrorun/test-roms.json').read_bytes(),catalog)
   self.assertFalse((install/'usr/lib/systemd').exists())
