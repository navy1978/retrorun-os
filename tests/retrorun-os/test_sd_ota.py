"""SD-only hardware validation must work before the update can write to FAT."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
INIT = ROOT / 'packages/sysutils/busybox/scripts/init'
TARGETS = {
    'RG353': ('Anbernic RG353M', (3, 4, 5)),
    'RG503': ('Anbernic RG503', (3, 4, 5)),
    'RGARCD': ('Anbernic RG ARC-D', (3, 4, 5)),
    'RG552': ('Anbernic RG552', (1, 2, 3)),
}


class SdOtaTests(unittest.TestCase):
    def test_device_and_three_mounts_must_identify_the_same_sd(self):
        source = INIT.read_text()
        start = source.index('sd_update_card_matches() {')
        stop = source.index('\n}\n', start) + 3
        function = source[start:stop]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / 'ota-sd-layout'
            marker.write_text('sd-v1\n')
            model_file = root / 'model'
            media_type = root / 'type'
            stub = root / 'mount-games'
            function = (function
                        .replace('/sysroot/usr/share/retrorun-os/ota-sd-layout', str(marker))
                        .replace('/proc/device-tree/model', str(model_file))
                        .replace('/sysroot/usr/lib/retrorun-os/mount-games', str(stub))
                        .replace('/sys/class/block/${rr_disk##*/}/device/type', str(media_type)))

            def accepted(target, model, parts, disk_type, games_disk='mmcblk1', mounted=True):
                model_file.write_bytes(model.encode() + b'\0')
                media_type.write_text(disk_type + '\n')
                boot, storage, games = parts
                stub.write_text(
                    'retrorun_select_games() {\n'
                    f'  rr_disk=/dev/mmcblk1 rr_flash=/dev/mmcblk1p{boot}\n'
                    f'  rr_storage=/dev/mmcblk1p{storage} rr_games=/dev/{games_disk}p{games}\n'
                    '}\n'
                    f'retrorun_games_mounted() {{ {"true" if mounted else "false"}; }}\n'
                )
                return subprocess.run(
                    ['sh', '-c', function + '\nGAMES_UPDATE_TARGET=$1\nsd_update_card_matches',
                     'fixture', target], check=False,
                ).returncode == 0

            for device, (model, parts) in TARGETS.items():
                with self.subTest(device=device):
                    self.assertTrue(accepted(device, model, parts, 'SD'))
                    self.assertFalse(accepted(device, model, parts, 'MMC'))
                    self.assertFalse(accepted(device, 'Other device', parts, 'SD'))
                    self.assertFalse(accepted(device, model, parts, 'SD', 'mmcblk0'))
                    self.assertFalse(accepted(device, model, parts, 'SD', mounted=False))
                    self.assertFalse(accepted(device, model, (2, 3, 4), 'SD'))
            marker.unlink()
            self.assertFalse(accepted('RGARCD', *TARGETS['RGARCD'], 'SD'))

    def test_changed_boot_dtb_requires_a_new_sd_image(self):
        source = INIT.read_text()
        start = source.index('sd_update_dtbs_match() {')
        stop = source.index('\n}\n', start) + 3
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            flash = root / 'flash'
            flash.mkdir()
            update = root / 'update'
            bootloader = update / 'usr/share/bootloader'
            bootloader.mkdir(parents=True)
            marker = update / 'usr/share/retrorun-os/ota-sd-layout'
            marker.parent.mkdir()
            marker.write_text('sd-v1\n')
            function = (source[start:stop]
                        .replace('/flash/', f'{flash}/')
                        .replace('/update/', f'{update}/')
                        .replace('/usr/bin/busybox sha256sum', 'sha256sum'))
            name = 'rk3566-arc-d-sd-probe.dtb'
            (flash / name).write_bytes(b'current compatible DTB')
            incoming = bootloader / name
            command = ['sh', '-c', function + '\nGAMES_UPDATE_TARGET=RGARCD\nsd_update_dtbs_match']
            incoming.write_bytes((flash / name).read_bytes())
            self.assertEqual(subprocess.run(command).returncode, 0)
            incoming.write_bytes(b'different DTB')
            self.assertNotEqual(subprocess.run(command).returncode, 0)
            incoming.unlink()
            self.assertNotEqual(subprocess.run(command).returncode, 0)

    def test_release_manifest_requires_and_includes_all_seven_tars(self):
        tool = ROOT / 'tools/create-retrorun-ota-manifest.py'
        version = '1.0.1-rc.1'
        devices = ('RG351P', 'RG351V', 'RG351MP', *TARGETS)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for device in devices:
                stem = f'RetroRunOS-{device}.aarch64-{version}'
                (root / f'{stem}.img.gz').touch()
                with tarfile.open(root / f'{stem}.tar', 'w') as archive:
                    for file in ('KERNEL', 'SYSTEM', 'KERNEL.md5', 'SYSTEM.md5'):
                        entry = tarfile.TarInfo(f'{stem}/target/{file}')
                        entry.size = 1
                        archive.addfile(entry, io.BytesIO(b'x'))
            command = [sys.executable, tool, version, root]
            subprocess.run(command, check=True)
            manifest = json.loads((root / 'ota-manifest.json').read_text())
            self.assertEqual(set(manifest['targets']), set(devices))
            (root / f'RetroRunOS-RGARCD.aarch64-{version}.tar').unlink()
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
