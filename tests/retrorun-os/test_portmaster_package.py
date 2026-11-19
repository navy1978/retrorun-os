import hashlib, pathlib, subprocess, tempfile, unittest, os, shutil
ROOT=pathlib.Path(__file__).resolve().parents[2]
PACKAGE=ROOT/'distributions/RetroRunOS/packages/retrorun-portmaster'
class PortMasterPackageTests(unittest.TestCase):
 def test_wrapper_and_adapter(self):
  for name in ['retrorun-portmaster','retrorun-port','ports-env.sh']:
   subprocess.run(['bash','-n',str(PACKAGE/'sources'/name)],check=True)
  compile((PACKAGE/'sources/sitecustomize.py').read_text(),'sitecustomize.py','exec')
  with tempfile.TemporaryDirectory(prefix="ports ' $()-") as tmp:
   root=pathlib.Path(tmp);script=root/'Test port.sh';script.write_text('printf "%s\\n%s\\n" "$PWD" "$RETRORUN_PORTS_ROOT"; exit 7\n')
   result=subprocess.run(['bash',str(PACKAGE/'sources/retrorun-port'),str(root),str(script)],capture_output=True,text=True,env=dict(os.environ,RETRORUN_BASH=shutil.which("bash")))
   self.assertEqual(result.returncode,7);self.assertEqual(result.stdout.splitlines(),[str(root.resolve()),str(root.resolve())])
   bad=subprocess.run(['bash',str(PACKAGE/'sources/retrorun-port'),str(root),'/bin/bash'],capture_output=True)
   self.assertEqual(bad.returncode,2)
 def test_seed_install_does_not_copy_its_own_install_tree(self):
  with tempfile.TemporaryDirectory() as tmp:
   build=pathlib.Path(tmp)/'source';build.mkdir();(build/'pugwash').write_text('fixture')
   install=build/'.install_pkg';install.mkdir()
   env=dict(os.environ,INSTALL=str(install),PKG_BUILD=str(build),PKG_DIR=str(PACKAGE),RECIPE=str(PACKAGE/'package.mk'))
   subprocess.run(['bash','-c','source "$RECIPE"; makeinstall_target'],env=env,cwd=build,check=True,capture_output=True)
   seed=install/'usr/share/retrorun-portmaster/PortMaster'
   self.assertEqual((seed/'pugwash').read_text(),'fixture');self.assertFalse((seed/'.install_pkg').exists())
   self.assertTrue(os.access(install/'usr/bin/retroarch',os.X_OK))
   self.assertEqual(os.readlink(install/'opt/tools/PortMaster'),'/storage/roms/ports/PortMaster')
 def test_pinned_dependencies(self):
  recipe=(PACKAGE/'package.mk').read_text()
  for value in ['d96a921ed3110f3c1b56b1f5b88d34539241723bd2fb003f29edbce5402a4fef','Python3','retrorun-sdl2-mixer','2026.11.17-0700']:self.assertIn(value,recipe)
  self.assertIn('retrorun-portmaster',(PACKAGE.parent/'retrorun-system/package.mk').read_text())
if __name__=='__main__':unittest.main()
