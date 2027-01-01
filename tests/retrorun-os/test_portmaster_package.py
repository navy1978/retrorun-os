import hashlib, pathlib, subprocess, tempfile, unittest, os, shutil
import runpy, sys, types
from unittest.mock import patch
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
 def test_portmaster_cleanup_preserves_game_exit_status(self):
  hook=PACKAGE/'sources/ports-env.sh'
  script='pm_finish() { echo cleanup; }; . "$1"; . "$1"; (exit "$2"); pm_finish'
  for status in (0, 7, 127, 139):
   with self.subTest(status=status):
    result=subprocess.run(['bash','-c',script,'bash',str(hook),str(status)],
                          env=dict(os.environ, RETRORUN_NATIVE_PORT='1'),
                          capture_output=True,text=True)
    self.assertEqual(result.stdout,'cleanup\n')
    self.assertEqual(result.returncode,status)

 def test_loading_frame_is_cleared_once_after_sdl_presents(self):
  calls=[]
  class Renderer:
   def present(self): calls.append('present')
  platform=types.SimpleNamespace(HM_PLATFORMS={})
  support={'amberelec'}
  with patch.dict(sys.modules,{'harbourmaster.platform':platform,
                               'harbourmaster.platform.base':types.SimpleNamespace(PlatformBase=object),
                               'pugwash.scenes.startup':types.SimpleNamespace(FULL_SUPPORT=support),
                               'sdl2.ext':types.SimpleNamespace(Renderer=Renderer)}), \
       patch.dict(os.environ,{'RETRORUN_PM_CLEAR_LOADING':'1'}), \
       patch.object(subprocess,'run',side_effect=lambda *args,**kwargs: calls.append(args[0])):
   runpy.run_path(str(PACKAGE/'sources/sitecustomize.py'))
   self.assertEqual(calls,[])
   self.assertEqual(support,{'amberelec','retrorunos'})
   renderer=Renderer()
   renderer.present()
   renderer.present()
  self.assertEqual(calls,['present',
                         ['/usr/lib/retrorun-os/retrorun-firstboot','--loading',''],
                         'present'])

 def test_native_ports_append_the_shared_runtime_library_directory_once(self):
  hook=PACKAGE/'sources/ports-env.sh'
  with tempfile.TemporaryDirectory() as tmp:
   shared=pathlib.Path(tmp)/'libs.aarch64'
   shared.mkdir()
   env=dict(os.environ, RETRORUN_NATIVE_PORT='1', RETRORUN_PM_HOME=tmp,
            DEVICE_ARCH='aarch64', LD_LIBRARY_PATH='/port/libs')
   result=subprocess.run(['bash','-c','. "$1"; . "$1"; printf "%s" "$LD_LIBRARY_PATH"','bash',str(hook)],
                         env=env,capture_output=True,text=True,check=True)
   self.assertEqual(result.stdout,f'/port/libs:{shared}')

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
  for value in ['d96a921ed3110f3c1b56b1f5b88d34539241723bd2fb003f29edbce5402a4fef','Python3','retrorun-sdl2-mixer','retrorun-sdl2-gfx','retrorun-libmodplug','retrorun-mpg123','libvorbis','2026.11.17-0700']:self.assertIn(value,recipe)
  self.assertIn('retrorun-portmaster',(PACKAGE.parent/'retrorun-system/package.mk').read_text())
if __name__=='__main__':unittest.main()
