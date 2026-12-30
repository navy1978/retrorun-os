"""ARC-D's faster Dreamcast default must stay scoped to the factory profile."""
from pathlib import Path
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ROOT / 'tools/generate-retrorun-systems.py'
FACTORY = ROOT / 'distributions/RetroRunOS/packages/retrorun-system/sources/es_systems.cfg'


class ArcFactoryCoreTests(unittest.TestCase):
    def factory_bytes(self, device):
        return subprocess.check_output([
            sys.executable, GENERATOR, FACTORY, '--factory-device', device,
        ])

    def test_only_arc_d_prefers_standard_flycast(self):
        for device in ('RG351P', 'RG351V', 'RG353', 'RG503', 'RG552'):
            with self.subTest(device=device):
                self.assertEqual(self.factory_bytes(device), FACTORY.read_bytes())

        original = ET.parse(FACTORY).getroot()
        arc = ET.fromstring(self.factory_bytes('RGARCD'))
        for before, after in zip(original, arc, strict=True):
            if before.findtext('name') != 'dreamcast':
                self.assertEqual(ET.tostring(before), ET.tostring(after))
                continue
            runtime = after.find('retrorun')
            self.assertEqual(runtime.findtext('core'), 'flycast_libretro.so')
            self.assertEqual(runtime.find('core').get('label'), 'Flycast')
            self.assertEqual([core.text for core in runtime.findall('cores/core')],
                             ['flycast2022_libretro.so', 'flycast2021_libretro.so'])
            self.assertEqual(runtime.findtext('legacySaveCore'),
                             before.findtext('retrorun/legacySaveCore'))

    def test_mp_uses_ppsspp_dispatcher_and_keeps_libretro_core(self):
        original = ET.parse(FACTORY).getroot()
        mp = ET.fromstring(self.factory_bytes('RG351MP'))
        for before, after in zip(original, mp, strict=True):
            if before.findtext('name') == 'psp':
                self.assertEqual(after.findtext('retrorun/executable'), '/usr/bin/retrorun-psp')
                after.find('retrorun/executable').text = before.findtext('retrorun/executable')
            self.assertEqual(ET.tostring(before), ET.tostring(after))
