#!/usr/bin/env python3
"""Export reviewed system IDs or a device-specific factory configuration."""
import argparse
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET


def system_names(path):
    root = ET.parse(path).getroot()
    if root.tag != 'systemList':
        raise ValueError('Expected systemList configuration')
    names = []
    for system in root.findall('system'):
        name = system.findtext('name', '')
        if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*', name) or name in names:
            raise ValueError('Invalid or duplicate system ID')
        if system.findtext('path') != '/storage/roms/'+name:
            raise ValueError('System ROM path must match its provisioned directory')
        if not system.findtext('retrorun/core') or not system.findtext('extension'):
            raise ValueError('Missing core or ROM extensions')
        names.append(name)
    if not names:
        raise ValueError('No reviewed systems configured')
    return names


def write_factory_config(path, device, previous=False):
    if previous and device not in {'RGARCD', 'RG351MP'}:
        sys.stdout.buffer.write(path.read_bytes())
        return

    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    config = ET.parse(path, parser=parser)
    if not previous or device == 'RG351MP':
        psp, = (system for system in config.getroot().findall('system')
                if system.findtext('name') == 'psp')
        psp.find('retrorun/executable').text = '/usr/bin/retrorun-psp'
    else:
        dreamcast, = (system for system in config.getroot().findall('system')
                      if system.findtext('name') == 'dreamcast')
        runtime = dreamcast.find('retrorun')
        default = runtime.find('core')
        flycast, = (core for core in runtime.findall('cores/core')
                    if core.text == 'flycast_libretro.so')
        default.text, flycast.text = flycast.text, default.text
        default.attrib, flycast.attrib = flycast.attrib, default.attrib
    if device == 'RG351MP' and not previous:
        jaguar, = (system for system in config.getroot().findall('system')
                   if system.findtext('name') == 'atarijaguar')
        jaguar.find('retrorun/executable').text = '/usr/bin/retrorun-jaguar'
    config.write(sys.stdout.buffer, encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path)
    parser.add_argument('--factory-device')
    parser.add_argument('--previous-factory', action='store_true')
    args = parser.parse_args()
    names = system_names(args.config)
    if args.factory_device:
        write_factory_config(args.config, args.factory_device, args.previous_factory)
    else:
        print('\n'.join(names))
