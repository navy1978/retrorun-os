"""The product exposes one Saturn system and one approved core."""
from pathlib import Path
import unittest,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[2]
class SaturnDefaultTests(unittest.TestCase):
    def test_single_saturn_yabasanshiro_only(self):
        systems=ET.parse(ROOT/'distributions/RetroRunOS/packages/retrorun-system/sources/es_systems.cfg').getroot()
        saturn=[s for s in systems.findall('system') if 'saturn' in s.findtext('name','').lower()]
        self.assertEqual(len(saturn),1)
        self.assertEqual(saturn[0].findtext('name'),'saturn')
        self.assertEqual(saturn[0].findtext('retrorun/core'),'yabasanshiro_libretro.so')
        self.assertEqual(saturn[0].findall('retrorun/cores/core'),[])
        cores=(ROOT/'distributions/RetroRunOS/cores-base.conf').read_text()
        self.assertIn(' yabasanshiro ',cores)
        self.assertNotIn(' yabadabadoo ',cores)
