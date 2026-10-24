import importlib.util
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('flycast_migration', ROOT/'tools/migrate-flycast-le.py')
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


class FlycastMigrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.systems = self.root/'systems.xml'
        self.preferences = self.root/'profiles.xml'
        self.catalog = self.root/'catalog.xml'
        self.archive = 'flycast2022-legacy-6086674a_libretro.so'
        self.systems.write_text('''<systemList><!-- keep comment --><system><name>dreamcast</name><path>/roms/dc</path><retrorun><core label="Old">flycast2021le_libretro.so</core><saveDirectory>/saved</saveDirectory><legacySaveCore>flycast2022_libretro.so</legacySaveCore><cores><core>flycast_libretro.so</core><core>flycast2021_libretro.so</core><core>flycast2022_libretro.so</core></cores></retrorun></system><system><name>saturn</name><retrorun><core>yabasanshiro_libretro.so</core></retrorun></system></systemList>''')
        self.preferences.write_text('''<retroRunProfiles version="1"><game system="dreamcast" rom="/roms/game.chd" core="flycast2021le_libretro.so" source="system"><setting core="flycast2021le_libretro.so" key="flycast2021le_quality" value="accurate"/><setting core="flycast2022_libretro.so" key="flycast2022_quality" value="fast"/></game><system system="saturn" core="yabadabadoo_libretro.so" source="system"/></retroRunProfiles>''')
        self.catalog.write_text('''<coreOptions core="flycast2022_libretro.so"><option key="flycast2022_quality"><value id="fast"/><value id="accurate"/></option></coreOptions>''')

    def test_one_low_end_choice_legacy_states_and_other_systems_preserved(self):
        systems, prefs, values, report = migration.migrate(self.systems, self.preferences, self.catalog, self.archive,
            'flycast2021le_quality = accurate\nflycast2021le_unknown = ignore\nretrorun_password = must-not-copy\n')
        core = systems.find('system/retrorun')
        self.assertEqual(core.findtext('core'), migration.CANONICAL)
        self.assertEqual(core.find('core').get('label'), 'Flycast 2022 LE')
        self.assertEqual(core.findtext('saveDirectory'), '/saved')
        self.assertEqual(core.findtext('legacySaveCore'), self.archive)
        self.assertEqual([c.text for c in core.findall('cores/core') if c.get('stateOnly') != 'true'], ['flycast_libretro.so', 'flycast2021_libretro.so'])
        self.assertEqual({c.text for c in core.findall('cores/core') if c.get('stateOnly') == 'true'}, {migration.ALIAS, self.archive})
        self.assertEqual(systems.findall('system')[1].findtext('retrorun/core'), 'yabasanshiro_libretro.so')
        self.assertEqual(prefs.find('game').get('core'), migration.CANONICAL)
        self.assertEqual(prefs.find('system').get('core'), 'yabadabadoo_libretro.so')
        self.assertEqual(values, {'flycast2022_quality': 'accurate'})
        self.assertIn('keep comment', ET.tostring(systems, encoding='unicode'))
        settings = {(s.get('core'), s.get('key')): s.get('value') for s in prefs.find('game').findall('setting')}
        self.assertEqual(settings[(migration.CANONICAL, 'flycast2022_quality')], 'fast')
        self.assertEqual(settings[(self.archive, 'flycast2022_quality')], 'fast')
        self.assertEqual(settings[(migration.ALIAS, 'flycast2021le_quality')], 'accurate')

    def test_alias_settings_copy_only_when_supported_and_not_already_configured(self):
        self.preferences.write_text('''<retroRunProfiles version="1"><system system="dreamcast"><setting core="flycast2021le_libretro.so" key="flycast2021le_quality" value="accurate"/><setting core="flycast2021le_libretro.so" key="flycast2021le_removed" value="anything"/></system></retroRunProfiles>''')
        systems, prefs, _, _ = migration.migrate(self.systems, self.preferences, self.catalog, self.archive)
        copied = [s for s in prefs.find('system').findall('setting') if s.get('core') == migration.CANONICAL]
        self.assertEqual([(s.get('key'), s.get('value')) for s in copied], [('flycast2022_quality', 'accurate')])
        ET.ElementTree(systems).write(self.systems)
        ET.ElementTree(prefs).write(self.preferences)
        before = ET.tostring(prefs)
        _, again, _, _ = migration.migrate(self.systems, self.preferences, self.catalog, self.archive)
        self.assertEqual(before, ET.tostring(again))

    def test_invalid_archive_path_is_rejected(self):
        for path in ('../outside.so', 'other_libretro.so', '/tmp/flycast2022.so'):
            with self.assertRaises(ValueError):
                migration.migrate(self.systems, self.preferences, self.catalog, path)


if __name__ == '__main__':
    unittest.main()
