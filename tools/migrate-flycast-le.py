#!/usr/bin/env python3
"""Prepare a non-destructive, host-side migration to the single Flycast 2022 LE.

No network, target writes, credentials or emulator execution. A deployment first
archives the previous binary under --archive-core, then applies these staged
files with backups. The target OS does not need Python.
"""
import argparse
import copy
from pathlib import Path
import re
import xml.etree.ElementTree as ET

CANONICAL = 'flycast2022_libretro.so'
ALIAS = 'flycast2021le_libretro.so'
SYSTEMS = {'dreamcast', 'naomi', 'atomiswave'}


def load(path, tag, maximum):
    data = Path(path).read_bytes()
    if len(data) > maximum:
        raise ValueError('Oversized migration input')
    root = ET.fromstring(data, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    if root.tag != tag:
        raise ValueError('Unexpected migration input')
    return root


def allowed_options(catalog):
    root = load(catalog, 'coreOptions', 128 * 1024)
    if root.get('core') != CANONICAL:
        raise ValueError('Expected canonical Flycast catalog')
    return {o.get('key'): {v.get('id') for v in o.findall('value')}
            for o in root.findall('option')}


def migrate(systems, preferences, catalog, archive_core, old_core_values=''):
    if not re.fullmatch(r'flycast2022-legacy-[a-f0-9]{8,64}_libretro\.so', archive_core):
        raise ValueError('Invalid archived-core filename')
    allowed = allowed_options(catalog)
    root = load(systems, 'systemList', 4 * 1024 * 1024)
    prefs = load(preferences, 'retroRunProfiles', 1024 * 1024)
    if prefs.get('version') != '1':
        raise ValueError('Unsupported core preference schema')
    already_archived = prefs.get('flycastLeMigration') == archive_core
    changed = copied = 0
    for system in root.findall('system'):
        if system.findtext('name') not in SYSTEMS:
            continue
        launch = system.find('retrorun')
        if launch is None:
            continue
        core = launch.find('core')
        if core is not None and core.text in (ALIAS, CANONICAL):
            core.text = CANONICAL
            core.set('label', 'Flycast 2022 LE')
        choices = launch.find('cores')
        if choices is None:
            choices = ET.SubElement(launch, 'cores')
        for item in list(choices):
            if item.text in (CANONICAL, ALIAS, archive_core):
                choices.remove(item)
        if core is not None and core.text != CANONICAL:
            ET.SubElement(choices, 'core', label='Flycast 2022 LE').text = CANONICAL
        ET.SubElement(choices, 'core', label='Flycast 2022 LE (previous build 827b8b5)', stateOnly='true').text = ALIAS
        archive_label = archive_core[len('flycast2022-legacy-'):-len('_libretro.so')]
        ET.SubElement(choices, 'core', label='Flycast 2022 LE (previous binary ' + archive_label + ')', stateOnly='true').text = archive_core
        legacy = launch.find('legacySaveCore')
        if legacy is None:
            legacy = ET.SubElement(launch, 'legacySaveCore')
        if legacy.text in (None, CANONICAL):
            legacy.text = archive_core
        changed += 1
    for scope in prefs:
        if scope.tag not in ('system', 'game') or scope.get('system') not in SYSTEMS:
            continue
        if scope.get('core') == ALIAS and scope.get('source') == 'system':
            scope.set('core', CANONICAL)
        existing = {(s.get('core'), s.get('key')) for s in scope.findall('setting')}
        for setting in list(scope.findall('setting')):
            owner, key, value = setting.get('core'), setting.get('key', ''), setting.get('value')
            if owner == CANONICAL:
                if already_archived:
                    continue
                destination, translated = archive_core, key
            elif owner == ALIAS:
                destination = CANONICAL
                translated = 'flycast2022_' + key[len('flycast2021le_'):] if key.startswith('flycast2021le_') else key
                if value not in allowed.get(translated, set()):
                    continue
            else:
                continue
            if (destination, translated) in existing:
                continue
            clone = copy.deepcopy(setting)
            clone.set('core', destination)
            clone.set('key', translated)
            scope.append(clone)
            existing.add((destination, translated))
            copied += 1
    prefs.set('flycastLeMigration', archive_core)
    values = {}
    for raw in old_core_values.splitlines():
        line = raw.strip()
        if not line.startswith('flycast2021le_') or '=' not in line:
            continue
        key, value = (p.strip() for p in line.split('=', 1))
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        key = 'flycast2022_' + key[len('flycast2021le_'):]
        if value in allowed.get(key, set()):
            values[key] = value
    return root, prefs, values, {'systems': changed, 'copied_settings': copied}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('systems', 'preferences', 'catalog', 'archive-core', 'output'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--old-core-values', help='Only historical core-option lines; never a full user configuration')
    args = parser.parse_args()
    old = Path(args.old_core_values).read_text() if args.old_core_values else ''
    systems, prefs, values, report = migrate(args.systems, args.preferences, args.catalog, args.archive_core, old)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(systems).write(output/'systems.next.xml', encoding='utf-8', xml_declaration=True)
    ET.ElementTree(prefs).write(output/'profiles.next.xml', encoding='utf-8', xml_declaration=True)
    (output/'legacy-core-values.cfg').write_text(''.join(f'{k} = {v}\n' for k, v in values.items()))
    print('Migrated systems: {systems}; copied core settings: {copied_settings}'.format(**report))
