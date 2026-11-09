"""Factory arcade routing, scoped TATE and non-destructive upgrade inputs."""
from pathlib import Path
import unittest,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[2]
SOURCES=ROOT/'distributions/RetroRunOS/packages/retrorun-system/sources'
class ArcadeSystemsTests(unittest.TestCase):
 def test_distinct_directories_defaults_and_archive_formats(self):
  rows=E.parse(SOURCES/'es_systems.cfg').getroot().findall('system')
  systems={s.findtext('name'):s for s in rows};self.assertEqual(len(systems),len(rows))
  for name,core,extensions in [('arcade','mame2003_plus_libretro.so',{'.zip'}),('arcade-tate','mame2003_plus_libretro.so',{'.zip'}),('mame','mame2003_plus_libretro.so',{'.zip'}),('fbneo','fbneo_libretro.so',{'.zip','.7z'}),('fbneo-tate','fbneo_libretro.so',{'.zip','.7z'}),('neogeo','fbneo_libretro.so',{'.zip','.7z'})]:
   s=systems[name];self.assertEqual(s.findtext('path'),'/storage/roms/'+name)
   self.assertEqual(s.findtext('retrorun/core'),core);self.assertEqual(set(s.findtext('extension').split()),extensions)
   tate=s.find('retrorun/defaults/setting[@key="retrorun_tate_mode"]')
   if name.endswith('-tate'):self.assertIsNotNone(tate);self.assertEqual(tate.get('value'),'enabled')
   else:self.assertIsNone(tate)
   self.assertEqual(s.findtext('retrorun/saveDirectory'),'/storage/saves/'+name)
   self.assertEqual(s.findtext('retrorun/systemDirectory'),'/storage/bios')
 def test_upgrade_recognizes_old_factory_not_user_choices(self):
  old=E.parse(SOURCES/'system-profile-baseline.xml').getroot().find("system[name='arcade']")
  self.assertEqual(old.findtext('retrorun/core'),'fbneo_libretro.so')
  self.assertIn('.system-profiles-v5',(SOURCES/'setup.sh').read_text())
if __name__=='__main__':unittest.main()
