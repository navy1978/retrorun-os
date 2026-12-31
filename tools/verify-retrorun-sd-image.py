#!/usr/bin/env python3
"""Verify the SD-only layouts before adding images to a release."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import struct
import tempfile
import tarfile
import xml.etree.ElementTree as ET

DEVICES = {
    'RG353': ('rk3566-353m.dtb', 'rk3566-353p.dtb', 'rk3566-353v.dtb'),
    'RG503': ('rk3566-503.dtb',),
    'RGARCD': ('rk3566-arc-d-sd-probe.dtb',),
    'RG552': ('rk3399-rg552-linux.dtb',),
}
MOUNTPOINTS = ('dev', 'flash', 'proc', 'run', 'storage', 'sys', 'tmp', 'var')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(device, image, archive, report):
    with tempfile.TemporaryDirectory(dir=report) as tmp:
        work = Path(tmp)
        raw = work / 'image.img'
        with gzip.open(image, 'rb') as source, raw.open('wb') as output:
            shutil.copyfileobj(source, output)

        table = json.loads(subprocess.check_output(['sfdisk', '--json', raw]))['partitiontable']
        parts = table['partitions']
        gpt = device != 'RG552'
        require(table['label'] == ('gpt' if gpt else 'dos'), 'Wrong partition table')
        require(table['sectorsize'] == 512, 'Unexpected sector size')
        require(len(parts) == (5 if gpt else 3), 'Wrong partition count')
        if gpt:
            require([(p['name'], p['start'], p['size']) for p in parts[:2]]
                    == [('uboot', 16384, 8192), ('resource', 24576, 8192)],
                    'Incorrect RK3566 bootloader partition layout')
        boot, storage, games = parts[-3:]
        require(boot['start'] == 32768, 'Boot partition must start at 16 MiB')
        require(storage['start'] == boot['start'] + boot['size'], 'Wrong STORAGE offset')
        require(games['start'] == storage['start'] + storage['size'], 'Wrong GAMES offset')
        with raw.open('rb') as disk:
            disk.seek(boot['start'] * 512)
            bpb = disk.read(512)
            fat_sectors = struct.unpack_from('<H', bpb, 19)[0] or struct.unpack_from('<I', bpb, 32)[0]
            require(fat_sectors == boot['size'], 'FAT size must match the boot partition')
            disk.seek(games['start'] * 512 + 3)
            require(disk.read(8) == b'EXFAT   ', 'GAMES partition is not exFAT')
            disk.seek(storage['start'] * 512 + 1024 + 56)
            require(disk.read(2) == b'\x53\xef', 'STORAGE partition is not ext4')
            disk.seek(32768)
            require(any(disk.read(512)), 'Missing bootloader at the Rockchip boot offset')

        def filesystem_field(part, field):
            return subprocess.check_output([
                'blkid', '-p', '-O', str(part['start'] * 512),
                '-S', str(part['size'] * 512), '-s', field, '-o', 'value', raw,
            ], text=True).strip()

        require(filesystem_field(games, 'LABEL') == 'GAMES', 'Incorrect GAMES volume label')
        boot_uuid = filesystem_field(boot, 'UUID')
        storage_uuid = filesystem_field(storage, 'UUID')
        fat = f'{raw}@@{boot["start"] * 512}'
        for file in ('KERNEL', 'SYSTEM', 'extlinux/extlinux.conf', *DEVICES[device]):
            destination = work / Path(file).name
            subprocess.run(['mcopy', '-i', fat, f'::/{file}', destination], check=True)
            require(destination.stat().st_size > 0, f'Empty boot file: {file}')
        with tarfile.open(archive, 'r:') as update:
            for file in ('KERNEL', 'SYSTEM'):
                name = f'{archive.stem}/target/{file}'
                member = update.getmember(name)
                require(member.isfile(), f'Invalid OTA payload: {file}')
                with update.extractfile(member) as payload, (work / file).open('rb') as installed:
                    require(hashlib.file_digest(payload, 'sha256').digest() ==
                            hashlib.file_digest(installed, 'sha256').digest(),
                            f'OTA and SD image payloads differ: {file}')
        config = (work / 'extlinux.conf').read_text()
        require('LINUX /KERNEL' in config and f'boot=UUID={boot_uuid}' in config
                and f'disk=UUID={storage_uuid}' in config, 'Invalid extlinux boot command')
        if device == 'RG353':
            require('FDTDIR /' in config, 'Missing RG353 automatic DTB selection')
        else:
            require(f'FDT /{DEVICES[device][0]}' in config, 'Wrong DTB in extlinux')
        if device == 'RGARCD':
            hook = subprocess.check_output(['mcopy', '-i', fat, '::/post-flash.sh', '-'])
            require(b'draw_arc_boot()' in hook and b'UPDATE_DISABLED=yes' not in hook,
                    'Wrong ARC-D boot hook')
            dtb = work / DEVICES[device][0]
            for node in ('/sdhci@fe310000', '/dwmmc@fe2c0000'):
                status = subprocess.check_output(['fdtget', dtb, node, 'status'], text=True)
                require(status.strip() == 'disabled', f'ARC-D must exclude {node}')
        entries = subprocess.check_output(['unsquashfs', '-ll', work / 'SYSTEM'], text=True)
        for directory in MOUNTPOINTS:
            require(any(line.startswith('d') and line.endswith(f' squashfs-root/{directory}')
                        for line in entries.splitlines()), f'SYSTEM is missing /{directory}')
        marker = subprocess.check_output([
            'unsquashfs', '-cat', work / 'SYSTEM', 'usr/share/retrorun-os/ota-sd-layout'])
        require(marker.strip() == b'sd-v1', 'SYSTEM is missing its SD OTA layout marker')
        for dtb in DEVICES[device]:
            payload = subprocess.check_output([
                'unsquashfs', '-cat', work / 'SYSTEM', f'usr/share/bootloader/{dtb}'])
            require(payload == (work / dtb).read_bytes(), f'SYSTEM and boot DTBs differ: {dtb}')
        factory = subprocess.check_output([
            'unsquashfs', '-cat', work / 'SYSTEM', 'usr/config/retrorun-launcher/es_systems.cfg'])
        systems = {system.findtext('name'): system for system in ET.fromstring(factory).findall('system')}
        require(systems['dreamcast'].findtext('retrorun/core') == 'flycast2022_libretro.so',
                'Dreamcast must default to Flycast 2022 LE')
        require(systems['psp'].findtext('retrorun/executable') == '/usr/bin/retrorun-psp',
                'PSP must use the standalone dispatcher')
        for path in ('usr/bin/retrorun-psp', 'usr/lib/libretro/ppsspp_libretro.so',
                     'usr/lib/libretro/flycast2022_libretro.so'):
            require(any(line.endswith(f' squashfs-root/{path}') for line in entries.splitlines()),
                    f'SYSTEM is missing /{path}')
        marker_path = 'squashfs-root/usr/lib/ppsspp-standalone/enable-vulkan'
        has_vulkan = any(line.endswith(f' {marker_path}') for line in entries.splitlines())
        require(has_vulkan == (device != 'RG552'), 'Unexpected PSP Vulkan policy')
        (report / 'partitions.json').write_text(json.dumps(table, indent=2) + '\n')
    print(f'{device}: verified partition geometry, boot files and SYSTEM')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', required=True, choices=DEVICES)
    parser.add_argument('--image', required=True, type=Path)
    parser.add_argument('--tar', required=True, type=Path)
    parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    args.report.mkdir(parents=True, exist_ok=True)
    verify(args.device, args.image, args.tar, args.report)
