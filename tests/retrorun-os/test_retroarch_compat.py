from pathlib import Path
import runpy,tempfile,unittest,os,subprocess,shutil,json
ROOT=Path(__file__).resolve().parents[2]
request=runpy.run_path(str(ROOT/'distributions/RetroRunOS/packages/retrorun-portmaster/sources/retroarch'))['request']
class CompatTests(unittest.TestCase):
 def test_contentless_and_normal_argv(self):
  with tempfile.TemporaryDirectory(prefix="core ' $()-") as temp:
   root=Path(temp);core=root/'2048_libretro.so.aarch64';core.touch();rom=root/'game.rom';rom.touch()
   args,save=request(['-L',str(core)]);self.assertEqual(args[-2:],['--no-content',str(core.resolve())])
   args,_=request(['-f','-L',str(core),str(rom)]);self.assertEqual(args[-2:],[str(core.resolve()),str(rom.resolve())]);self.assertNotIn('--no-content',args)
   cfg=root/'ra.cfg';cfg.write_text('savefile_directory = "saves"\nsystem_directory = "bios"\nvideo_driver = "unrelated"\n')
   args,save=request(['-c',str(cfg),'-L',str(core)]);self.assertEqual(save,str(root.resolve()/'saves'));self.assertNotIn(str(cfg),args)
   for bad in [['-L'],['--unsupported'],['-L',str(core),'one','two']]:
    with self.assertRaises(ValueError):request(bad)
 def test_absolute_retroarch_entry_through_genuine_bash(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp);core=root/'core.so';core.touch();report=root/'argv.json';fake=root/'fake-runtime'
   fake.write_text('#!/usr/bin/env python3\nimport json,sys\nopen('+repr(str(report))+',"w").write(json.dumps(sys.argv[1:]))\n');fake.chmod(0o755)
   integration=ROOT/'distributions/RetroRunOS/packages/retrorun-portmaster/sources'
   env=dict(os.environ,RETRORUN_PM_INTEGRATION=str(integration),RETRORUN_FE_RUNTIME=str(fake),RETRORUN_PORT_SAVES=str(root/'saves'))
   result=subprocess.run([shutil.which('bash'),'-c','source "$1/compat-env.sh"; /usr/bin/retroarch -L "$2"','test',str(integration),str(core)],env=env,capture_output=True,text=True)
   self.assertEqual(result.returncode,0,result.stderr);self.assertEqual(json.loads(report.read_text())[-2:],['--no-content',str(core.resolve())])
if __name__=='__main__':unittest.main()
