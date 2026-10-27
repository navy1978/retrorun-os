"""The retained source tree must satisfy its evaluated RG351MP closure."""
from pathlib import Path
import json, unittest
ROOT=Path(__file__).resolve().parents[2]
class PackageClosureTests(unittest.TestCase):
    def test_all_modes_and_sources_resolve(self):
        data=json.loads((ROOT/'distributions/RetroRunOS/package-closure.json').read_text())
        packages=data['packages']
        for name,record in packages.items():
            self.assertTrue((ROOT/record['source']/'package.mk').is_file(),name)
            for mode in ('host','target','init','bootstrap','unpack'):
                for dependency in record[mode].split():
                    self.assertIn(dependency.split(':')[0],packages,(name,mode,dependency))
        for recipe in data['shared_global_recipes']:
            self.assertTrue((ROOT/recipe/'package.mk').is_file(),recipe)
    def test_no_unused_display_stack(self):
        for name in ('wayland','x11','ui/emulationstation'):
            self.assertFalse((ROOT/'packages'/name).exists(),name)
