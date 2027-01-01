"""Factory emulator routing and ARC-D configuration migration."""
from pathlib import Path
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ROOT / 'tools/generate-retrorun-systems.py'
FACTORY = ROOT / 'distributions/RetroRunOS/packages/retrorun-system/sources/es_systems.cfg'


class ArcFactoryCoreTests(unittest.TestCase):
    def factory_bytes(self, device, *options):
        return subprocess.check_output([
            sys.executable, GENERATOR, FACTORY, '--factory-device', device, *options,
        ])

    def test_previous_arc_d_factory_preserves_migration_hash(self):
        for device in ('RG351P', 'RG351V', 'RG353', 'RG503', 'RG552'):
            with self.subTest(device=device):
                self.assertEqual(self.factory_bytes(device, "--previous-factory"), FACTORY.read_bytes())

        original = ET.parse(FACTORY).getroot()
        arc = ET.fromstring(self.factory_bytes('RGARCD', '--previous-factory'))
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

    def test_all_supported_devices_use_standalone_psp_and_flycast_le(self):
        for device in ('RG351P', 'RG351V', 'RG351MP', 'RG353', 'RG503', 'RG552', 'RGARCD'):
            with self.subTest(device=device):
                original = ET.parse(FACTORY).getroot()
                current = ET.fromstring(self.factory_bytes(device))
                for before, after in zip(original, current, strict=True):
                    name = before.findtext('name')
                    if name == 'psp':
                        self.assertEqual(after.findtext('retrorun/executable'), '/usr/bin/retrorun-psp')
                        self.assertEqual(after.findtext('retrorun/core'), 'ppsspp_libretro.so')
                        after.find('retrorun/executable').text = before.findtext('retrorun/executable')
                    if name == 'atarijaguar' and device == 'RG351MP':
                        self.assertEqual(after.findtext('retrorun/executable'), '/usr/bin/retrorun-jaguar')
                        self.assertEqual(after.findtext('retrorun/core'), 'virtualjaguar_libretro.so')
                        after.find('retrorun/executable').text = before.findtext('retrorun/executable')
                    if name == 'dreamcast':
                        self.assertEqual(after.findtext('retrorun/core'), 'flycast2022_libretro.so')
                    self.assertEqual(ET.tostring(before), ET.tostring(after))
