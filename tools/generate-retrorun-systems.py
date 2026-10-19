#!/usr/bin/env python3
"""Export reviewed system IDs for shell provisioning; runs on the build host only."""
import re
import sys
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


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: generate-retrorun-systems.py es_systems.cfg')
    print('\n'.join(system_names(sys.argv[1])))
