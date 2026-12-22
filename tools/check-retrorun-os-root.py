#!/usr/bin/env python3
"""Validate the assembled target root without booting or modifying it.

Run on Linux with readelf (or --readelf cross-readelf). This checks image policy
and ELF dependencies; it cannot establish hardware compatibility/performance.
"""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('root', type=Path)
parser.add_argument('--readelf', default='readelf')
parser.add_argument('--initramfs', action='store_true', help='Check early-boot ELF files instead of launcher policy')
args = parser.parse_args()
root = args.root.absolute()
errors = []

def target(path):
    """Resolve absolute symlinks inside the image rather than against the host."""
    pending = collections.deque(Path('/' + str(path).lstrip('/')).parts[1:])
    parts = []
    links = 0
    while pending:
        name = pending.popleft()
        if name in ('', '.'):
            continue
        if name == '..':
            if parts:
                parts.pop()
            continue
        candidate = root.joinpath(*parts, name)
        if candidate.is_symlink():
            links += 1
            if links > 40:
                return None
            link = os.readlink(candidate)
            if link.startswith('/'):
                parts = []
            pending.extendleft(reversed(Path(link).parts[1:] if link.startswith('/') else Path(link).parts))
        else:
            parts.append(name)
    result = root.joinpath(*parts)
    return result if result.is_file() else None

def require(path):
    if not target(path):
        errors.append('Missing image file: ' + path)

if args.initramfs:
    require('/init')
    require('/usr/bin/busybox')
    require('/usr/sbin/blkid')
    require('/splash/splash-640.png')
    actual = set()
else:
    for name in ('retrorun', 'retrorun-launcher', 'retrorun-launcher-session', 'retrorun-scraper', 'retrorun-core-manager', 'retrorun-library-service', 'retrorun-system-service', 'retrorun-module-probe', 'retrorun-device'):
        require('/usr/bin/' + name)
    for name in ('mkfs.exfat', 'fsck.exfat'):
        require('/usr/sbin/' + name)
    require('/usr/lib/retrorun-os/retrorun-storage-plan')
    require('/usr/lib/retrorun-os/retrorun-firstboot')
    require('/usr/share/retrorun-os/firstboot.psf')
    require('/usr/share/retrorun-os/image-info')
    require('/usr/share/licenses/terminus-font/OFL.TXT')
    for path in ('/usr/lib/retrorun-os/games-ready', '/usr/lib/retrorun-os/restore-ready', '/usr/bin/ssh-keyscan', '/usr/lib/retrorun-os/mount-games',
                 '/usr/lib/libreelec/fs-resize', '/usr/bin/userconfig-setup'):
        require(path)
    require('/usr/share/retrorun-os/retrorun-version')
    require('/usr/share/retrorun-os/device.env')
    require('/usr/lib/udev/hwdb.bin')
    require('/usr/share/retrorun-os/hwdb-build.json')
    require('/usr/lib/systemd/system/systemd-hwdb-update.service.d/10-retrorun-vendor.conf')
    hwdb = target('/usr/lib/udev/hwdb.bin')
    hwdb_manifest = target('/usr/share/retrorun-os/hwdb-build.json')
    if hwdb and hwdb_manifest:
        try:
            info = json.loads(hwdb_manifest.read_text())
            if hashlib.sha256(hwdb.read_bytes()).hexdigest() != info['database_sha256']:
                errors.append('Vendor hardware database hash mismatch')
        except (ValueError, KeyError):
            errors.append('Invalid hardware database build manifest')
    require('/usr/bin/mpv')
    for path in ('/usr/lib/librockchip_mpp.so.1', '/usr/lib/libavcodec.so.60',
                 '/usr/lib/libavformat.so.60', '/usr/lib/libavutil.so.58',
                 '/usr/share/licenses/rkmpp/Apache-2.0',
                 '/usr/share/licenses/ffmpeg/COPYING.GPLv3',
                 '/usr/share/licenses/mpv/LICENSE.GPL'):
        require(path)
    require('/usr/bin/rclone')
    require('/usr/share/licenses/rclone/upstream-README.txt')
    require('/usr/bin/retrorun-manual-viewer')
    require('/usr/bin/retrorun-arcade-check')
    for core in ('fbneo_libretro.so','mame2003_plus_libretro.so'):
        require('/usr/share/retrorun-arcade-check/'+core+'/index.xml')
        require('/usr/share/retrorun-arcade-check/'+core+'/records.bin')
        index = target('/usr/share/retrorun-arcade-check/'+core+'/index.xml')
        records = target('/usr/share/retrorun-arcade-check/'+core+'/records.bin')
        binary = target('/system/cores/'+core)
        if index and records and binary:
            try:
                metadata = ET.parse(index).getroot()
                if (metadata.tag != 'arcadeDat' or metadata.get('version') != '1'
                    or metadata.get('core') != core or not metadata.get('revision')
                    or metadata.get('coreSha256') != hashlib.sha256(binary.read_bytes()).hexdigest()
                    or metadata.get('dataSha256') != hashlib.sha256(records.read_bytes()).hexdigest()):
                    errors.append('Arcade DAT/core identity mismatch: '+core)
            except (OSError, ET.ParseError):
                errors.append('Invalid arcade DAT index: '+core)
    require('/usr/lib/libretrorun-frontend-backend.so.7')
    for path in (
        '/usr/share/retrorun-launcher/freegames/catalog.json',
        '/usr/share/retrorun-launcher/demoscene/catalog.json',
        '/usr/share/retrorun-launcher/testsuite/test-roms.json',
        '/usr/share/retrorun-launcher/themes/neon-blue/theme.xml',
        '/usr/share/retrorun-launcher/themes/neon-green/theme.xml',
        '/usr/share/retrorun-launcher/themes/default/no-cover/manifest.json',
        '/usr/lib/retrorun-os/retrorun-sd2',
        '/usr/share/retrorun-os/storage-browser',
        '/usr/share/retrorun-os/storage-roots',
        '/usr/lib/systemd/logind.conf.d/60-retrorun-power.conf',
        '/usr/lib/systemd/sleep.conf.d/60-retrorun-suspend.conf',
        '/usr/share/retrorun-os/n64/RiceVideoLinux.ini',
        '/usr/share/retrorun-os/n64/mupen64plus.ini',
        '/usr/config/retrorun-launcher/retrorun-profiles.xml',
    ): require(path)
    require('/usr/bin/grep')
    require('/usr/lib/systemd/systemd-random-seed')
    require('/usr/lib/systemd/system/sysinit.target.wants/systemd-random-seed.service')
    require('/usr/share/retrorun-launcher/credits.txt')
    require('/usr/lib/libsystemd.so.0') # On-demand system journal reader.
    require('/usr/share/zoneinfo/UTC')
    require('/usr/share/zoneinfo/zone1970.tab')
    require('/usr/lib/systemd/system/tz-data.service')
    require('/usr/lib/libxmp-lite.so.4') # Loaded on demand; not a DT_NEEDED dependency.
    for language in ('it','es','fr','nl','de','pt'):
        require('/usr/share/retrorun-launcher/locale/'+language+'/LC_MESSAGES/retrorun-launcher.mo')
    for asset in ('sounds/navigation-select-tick.wav', 'sounds/button-beep-tap.wav',
                  'sounds/navigation-menu-select.wav', 'music/menu.mod',
                  'sounds/README.md', 'music/README.md', 'icons/status/star.png'):
        require('/usr/share/retrorun-launcher/themes/default/' + asset)
    for notice in ('libchdr.txt', 'dr_flac.txt', 'lzma.txt', 'zstd.txt', 'minizip.txt'):
        require('/usr/share/licenses/retrorun-scraper/' + notice)
    require('/usr/share/licenses/libxmp-lite/README')
    require('/usr/share/retrorun-launcher/themes/default/icons/systems/gb.png')
    require('/usr/share/retrorun-launcher/themes/default/icons/systems/nes.png')
    # Font packages have used more than one subdirectory layout.
    if not list((root/'usr/share/fonts').rglob('LiberationSans-Regular.ttf')):
        errors.append('Missing LiberationSans-Regular.ttf')
    for name in ('emulationstation', 'vlc', 'ffmpeg', 'syncthing'):
        if target('/usr/bin/' + name):
            errors.append('Unexpected executable: ' + name)

    if target('/usr/bin/retrorun-portmaster'):
        require('/usr/bin/python3')
        shim=target('/usr/bin/retroarch')
        expected_shim=Path(__file__).resolve().parents[1]/'distributions/RetroRunOS/packages/retrorun-portmaster/sources/retroarch'
        if not shim or shim.read_bytes()!=expected_shim.read_bytes():
            errors.append('Unexpected RetroArch implementation; only the PortMaster translator is supported')
    else:
        for name in ('retroarch','python3'):
            if target('/usr/bin/'+name):errors.append('Unexpected executable: '+name)

    expected = {
        'gambatte_libretro.so', 'snes9x2010_libretro.so', 'mgba_libretro.so',
        'pcsx_rearmed_libretro.so', 'genesis_plus_gx_libretro.so',
        'picodrive_libretro.so', 'stella_libretro.so', 'fceumm_libretro.so',
        'flycast_libretro.so', 'flycast2021_libretro.so', 'flycast2022_libretro.so', 'yabasanshiro_libretro.so',
        'parallel_n64_libretro.so', 'mupen64plus_rearmed_libretro.so', 'mupen64plus_next_libretro.so', 'ppsspp_libretro.so',
        'virtualjaguar_libretro.so', 'dosbox_pure_libretro.so', 'beetle_vb_libretro.so',
        'fbneo_libretro.so', 'mame2003_plus_libretro.so', 'neocd_libretro.so', 'beetle_ngp_libretro.so',
    }
    actual = {p.name for p in (root/'system/cores').glob('*.so')}
    if actual != expected:
        errors.append('Core allowlist mismatch: missing=%s unexpected=%s' % (sorted(expected-actual), sorted(actual-expected)))
    require('/usr/share/licenses/retrorun-core-manager/COPYING')
    require('/usr/share/licenses/retrorun-library-service/COPYING')
    require('/usr/share/licenses/retrorun-system-service/COPYING')
    manifest = target('/usr/share/retrorun-core-manager/manifest.json')
    if not manifest:
        errors.append('Missing core option audit manifest')
    else:
        try:
            records = json.loads(manifest.read_text())['cores']
            if set(records) != actual:
                errors.append('Core option catalog allowlist mismatch')
            for name in sorted(actual):
                core = root/'system/cores'/name
                catalog = target('/usr/share/retrorun-core-manager/core-options/'+name+'.xml')
                record = records[name]
                if record.get('catalog_available') is False:
                    if catalog or hashlib.sha256(core.read_bytes()).hexdigest() != record['core_sha256']:
                        errors.append('Unaudited core metadata mismatch: '+name)
                    continue
                if not catalog:
                    errors.append('Missing core option catalog: '+name)
                    continue
                metadata = ET.parse(catalog).getroot()
                if (metadata.get('core') != name or not re.fullmatch(r'[0-9a-f]{16}', metadata.get('identity', ''))
                    or metadata.get('bytes') != str(core.stat().st_size)
                    or metadata.get('modified') != str(core.stat().st_mtime_ns//1_000_000_000*1_000_000_000)
                    or len(metadata.findall('option')) != records[name]['options']
                    or hashlib.sha256(core.read_bytes()).hexdigest() != records[name]['core_sha256']):
                    errors.append('Core option catalog identity mismatch: '+name)
        except (ValueError, KeyError, ET.ParseError):
            errors.append('Invalid core option audit manifest/catalog')
    runtime_config = target('/usr/config/retrorun/retrorun.cfg')
    if runtime_config:
        values = {}
        for line in runtime_config.read_text().splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                key,value = line.split('=',1)
                values[key.strip()] = value.strip().strip('"')
        for key,value in (('retrorun_runtime_backend','go2'),
                          ('retrorun_flycast_game_profile','best_performance'),
                          ('retrorun_osd_theme','retrorun')):
            if values.get(key) != value:
                errors.append('Incorrect generated factory default: '+key)
    else:
        errors.append('Missing generated runtime configuration')
    if target('/usr/bin/retrorun') != target('/usr/bin/retrorun-go2'):
        errors.append('Default runtime must resolve to GO2')
    config = root/'usr/config/retrorun-launcher/es_systems.cfg'
    if config.is_file():
        systems = ET.parse(config).getroot().findall('system')
        names = [system.findtext('name', '') for system in systems]
        provisioned = target('/usr/share/retrorun-os/systems.list')
        if not provisioned or provisioned.read_text().splitlines() != names:
            errors.append('Provisioned directories do not match configured systems')
        if not names or len(names) != len(set(names)) or not all(re.fullmatch(r'[a-z0-9][a-z0-9_-]*', name) for name in names):
            errors.append('Invalid or duplicate provisioned system ID')
        for system in systems:
            if system.findtext('path') != '/storage/roms/' + system.findtext('name', ''):
                errors.append('System path does not match provisioned directory')
            launch = system.find('retrorun')
            if launch is None:
                errors.append('Missing structured launch configuration')
                continue
            if launch.findtext('core') not in expected:
                errors.append('Unshipped configured core: ' + str(launch.findtext('core')))
            for key, value in [('systemCores', '/system/cores'), ('userCores', '/storage/cores')]:
                if launch.findtext(key) != value:
                    errors.append('Incorrect core search path: ' + key)
            if launch.findtext('coreOptions') != '/usr/share/retrorun-core-manager/core-options':
                errors.append('Incorrect core option catalog path')
    else:
        errors.append('Missing systems configuration')
    require('/usr/lib/systemd/system/multi-user.target.wants/retrorun-launcher.service')
    require('/usr/lib/kernel-overlays/base/lib/firmware/mt7601u.bin')

    disabled = {'add-entropy.service', 'add-random-at-shutdown.service', 'debug-shell.service', 'shell.service', 'show-version.service',
                'wait-time-sync.service', 'emulationstation.service', 'pulseaudio.service'}
    for unit in (root/'usr/lib/systemd/system').rglob('*'):
        if unit.is_symlink() and unit.name in disabled:
            errors.append('Unexpected enabled service: ' + str(unit.relative_to(root)))

# systemd loads its private core/shared DSOs as one group from this directory.
libraries = ['/lib', '/usr/lib', '/lib64', '/usr/lib64', '/usr/lib/mali', '/usr/lib/systemd']
count = 0
for path in root.rglob('*'):
    # The verified upstream PortMaster seed is copied to writable storage at
    # first launch. It contains multiple architectures and private runtime
    # libraries; these are distribution data, not system-loader executables.
    if path.relative_to(root).parts[:4]==('usr','share','retrorun-portmaster','PortMaster'):
        continue
    if path.is_symlink() or path.suffix == '.ko' or not path.is_file():
        continue
    try:
        with path.open('rb') as stream:
            if stream.read(4) != b'\x7fELF':
                continue
    except PermissionError:
        if path.stat().st_mode & 0o111:
            errors.append('Unreadable executable: ' + str(path.relative_to(root)))
        continue
    count += 1
    result = subprocess.run([args.readelf, '-h', '-l', '-d', str(path)], text=True, capture_output=True)
    if result.returncode:
        errors.append('readelf failed: ' + str(path.relative_to(root)))
        continue
    output = result.stdout
    if not re.search(r'Machine:\s+AArch64', output):
        errors.append('Non-AArch64 ELF: ' + str(path.relative_to(root)))
    interpreter = re.search(r'Requesting program interpreter: ([^\]]+)', output)
    if interpreter and not target(interpreter.group(1)):
        errors.append('Missing interpreter: ' + interpreter.group(1))
    search = list(libraries)
    for runpath in re.findall(r'\((?:RUNPATH|RPATH)\).*?\[([^\]]+)\]', output):
        for directory in runpath.split(':'):
            origin = '/' + str(path.parent.relative_to(root))
            directory = directory.replace('${ORIGIN}', origin).replace('$ORIGIN', origin)
            if directory.startswith('/'):
                search.append(directory)
    for needed in re.findall(r'\(NEEDED\).*?\[([^\]]+)\]', output):
        if not any(target(directory + '/' + needed) for directory in search):
            errors.append('%s requires missing %s' % (path.relative_to(root), needed))

print('Checked %d AArch64 ELF files and %d selected cores' % (count, len(actual)))
for error in errors:
    print('ERROR:', error, file=sys.stderr)
sys.exit(bool(errors))
