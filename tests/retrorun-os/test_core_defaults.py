"""Catalog-validated factory defaults and non-destructive user configuration upgrade."""
import importlib.util
from pathlib import Path
import subprocess,tempfile,unittest,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[2]
SOURCES=ROOT/'distributions/RetroRunOS/packages/retrorun-system/sources'
spec=importlib.util.spec_from_file_location('defaults',ROOT/'tools/prepare-retrorun-core-defaults.py');defaults=importlib.util.module_from_spec(spec);spec.loader.exec_module(defaults)
class CoreDefaultsTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
 def test_factory_values_are_supported_and_platform_policy_is_preserved(self):
  out=self.root/'retrorun.cfg';catalogs=ROOT/'distributions/RetroRunOS/packages/retrorun-core-manager/catalogs'
  audit=defaults.prepare(ROOT/'packages/games/tools/retrorun/retrorun.cfg',catalogs,SOURCES/'retrorun-platform.cfg',out)
  self.assertTrue(audit['applied']);self.assertEqual(defaults.settings(out)['retrorun_screenshot_folder'],'/storage/screenshots')
  self.assertNotIn('retrorun_audio_backend',defaults.settings(out))
  self.assertEqual(defaults.settings(out)['retrorun_osd_theme'],'retrorun')
  self.assertEqual(defaults.settings(out)['retrorun_runtime_backend'],'go2')
  self.assertEqual(defaults.settings(out)['retrorun_flycast_game_profile'],'best_performance')
  self.assertEqual(defaults.settings(out)['ppsspp_frameskip'],'disabled')
  for key,value in audit['applied'].items():
   options=[o for f in catalogs.glob('*.xml') for o in ET.parse(f).getroot().findall('option') if o.get('key')==key]
   self.assertTrue(any(value in [v.get('id') for v in o.findall('value')] for o in options),key)
  first=out.read_bytes();defaults.prepare(ROOT/'packages/games/tools/retrorun/retrorun.cfg',catalogs,SOURCES/'retrorun-platform.cfg',out);self.assertEqual(first,out.read_bytes())
 def test_duplicate_reference_keys_last_win_and_only_verified_legacy_values_translate(self):
  catalog=self.root/'catalogs';catalog.mkdir();(catalog/'fixture.xml').write_text('<coreOptions><option key="flycast_texupscale"><value id="disabled"/><value id="2x"/></option><option key="ppsspp_frameskip"><value id="disabled"/><value id="1"/></option></coreOptions>')
  reference=self.root/'reference';reference.write_text('flycast_texupscale = 2x\nflycast_texupscale = off\nppsspp_frameskip = 0\nunknown = ignore\nretrorun_audio_backend = go2\n')
  platform=self.root/'platform';platform.write_text('retrorun_screenshot_folder = /storage/screenshots\n');out=self.root/'out'
  result=defaults.prepare(reference,catalog,platform,out);self.assertEqual(defaults.settings(out)['flycast_texupscale'],'disabled');self.assertEqual(len(result['normalized']),2);self.assertNotIn('unknown',defaults.settings(out))
 def test_historical_low_end_namespace_maps_only_to_published_canonical_options(self):
  catalog=self.root/'catalogs';catalog.mkdir();(catalog/'fixture.xml').write_text('<coreOptions><option key="flycast2022_quality"><value id="accurate"/></option></coreOptions>')
  ref=self.root/'reference';ref.write_text('flycast2021le_quality = accurate\nflycast2021le_unknown = ignored\n')
  platform=self.root/'platform';platform.write_text('');out=self.root/'out'
  audit=defaults.prepare(ref,catalog,platform,out);self.assertEqual(defaults.settings(out),{'flycast2022_quality':'accurate'});self.assertEqual(audit['renamed'],{'flycast2021le_quality':'flycast2022_quality'})
 def test_upgrade_preserves_explicit_user_values_comments_and_is_idempotent(self):
  factory=self.root/'factory';current=self.root/'user';factory.write_text('retrorun_audio_backend = go2\ncore_quality = fast\ncore_frameskip = auto\n')
  original='# User settings stay untouched\ncore_quality = accurate\nretrorun_audio_backend = custom\n';current.write_text(original)
  subprocess.run(['sh',str(SOURCES/'merge-core-defaults'),str(factory),str(current)],check=True)
  self.assertTrue(current.read_text().startswith(original));self.assertEqual(defaults.settings(current)['core_quality'],'accurate');self.assertEqual(defaults.settings(current)['core_frameskip'],'auto')
  before=current.stat().st_mtime_ns;data=current.read_bytes();subprocess.run(['sh',str(SOURCES/'merge-core-defaults'),str(factory),str(current)],check=True)
  self.assertEqual(current.read_bytes(),data);self.assertEqual(current.stat().st_mtime_ns,before);self.assertEqual(current.stat().st_mode&0o777,0o600)
 def test_empty_configuration_and_missing_final_newline_are_supported(self):
  for content in ['', 'core_quality = accurate']:
   factory=self.root/'factory';current=self.root/'user';factory.write_text('core_quality = fast\nother = value\n');current.write_text(content)
   subprocess.run(['sh',str(SOURCES/'merge-core-defaults'),str(factory),str(current)],check=True);self.assertEqual(defaults.settings(current)['core_quality'],'accurate' if content else 'fast');self.assertEqual(defaults.settings(current)['other'],'value')
if __name__=='__main__':unittest.main()
