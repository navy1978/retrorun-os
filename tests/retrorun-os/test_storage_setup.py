#!/usr/bin/env python3
"""Check new/legacy provisioning and SSH recovery with synthetic mount records."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
SOURCES=ROOT/'distributions/RetroRunOS/packages/retrorun-system/sources'


class StorageSetupTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='rr-setup-test-'); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.storage=self.root/'storage'; self.storage.mkdir()
        self.flash=self.root/'flash'; self.flash.mkdir()
        self.config=self.root/'config'; self.config.mkdir()
        for name in ('retrorun-launcher','retrorun','retrorun-os','SDL-GameControllerDB'):
            (self.config/name).mkdir(); (self.config/name/'example.cfg').write_text('factory')
        (self.flash/'ssh_authorized_keys').write_text('test public key fixture\n')
        (self.flash/'wifi.config').write_text('test provisioning fixture\n')
        self.mounts=self.root/'mounts'
        self.mounts.write_text(f'/dev/mmcblk0p2 {self.storage} ext4 rw 0 0\n/dev/mmcblk0p1 {self.flash} vfat ro 0 0\n')
        self.list=self.root/'systems.list'
        names=[s.findtext('name') for s in ET.parse(SOURCES/'es_systems.cfg').getroot().findall('system')]
        self.list.write_text('\n'.join(names)+'\n'); self.names=names
        # Exercise the actual shared policy with a disposable owned boot card.
        dev=self.root/'dev'; dev.mkdir(); (dev/'mmcblk0p3').touch()
        model=self.root/'model'; model.write_text('Anbernic RG351MP')
        probe=self.root/'probe'; probe.write_text('#!/bin/sh\ncase \"$2\" in TYPE) echo exfat;; LABEL) echo GAMES;; esac\n')
        probe.chmod(0o700)
        hook=(SOURCES/'mount-games').read_text().replace('/usr/share/retrorun-os/storage-browser',str(self.root/'browser-mode')).replace('/proc/mounts',str(self.mounts))
        hook=hook.replace('/storage',str(self.storage)).replace('/flash',str(self.flash))
        hook=hook.replace('/dev/',str(dev)+'/').replace('/sys/class/block',str(self.root/'sys'))
        hook=hook.replace('/proc/device-tree/model',str(model)).replace('/usr/sbin/blkid',str(probe))
        hook=hook.replace('[ -b ', '[ -f ')
        self.mounts.write_text(self.mounts.read_text().replace('/dev/',str(dev)+'/'))
        self.hook=self.root/'mount-games'; self.hook.write_text(hook)
        ready=(SOURCES/'games-ready').read_text().replace('/usr/lib/retrorun-os/mount-games',str(self.hook))
        ready=ready.replace('/storage',str(self.storage))
        self.ready=self.root/'games-ready'; self.ready.write_text(ready); self.ready.chmod(0o700)
        self.status_log=self.root/'status.log'
        helper=self.root/'firstboot'
        helper.write_text('#!/bin/sh\nprintf \'%s\\n\' "$*" >> "'+str(self.status_log)+'"\n')
        helper.chmod(0o700)
        source=(SOURCES/'setup.sh').read_text().replace('/usr/share/retrorun-os/storage-browser',str(self.root/'browser-mode')).replace('/usr/lib/retrorun-os/mount-games',str(self.hook)).replace('/usr/lib/retrorun-os/games-ready',str(self.ready))
        source=source.replace('/usr/lib/retrorun-os/retrorun-firstboot',str(helper))
        source=source.replace('/usr/share/retrorun-os/systems.list',str(self.list))
        self.image_info=self.root/'image-info'
        source=source.replace('/usr/share/retrorun-os/image-info',str(self.image_info)).replace('/proc/mounts',str(self.mounts))
        source=source.replace('/usr/config',str(self.config)).replace('/flash',str(self.flash)).replace('/storage',str(self.storage))
        self.setup=self.root/'setup'; self.setup.write_text(source)

    def new_layout(self,mounted=True):
        (self.storage/'.retrorun-storage-layout').write_text('descriptor fixture\n')
        if mounted:
            with self.mounts.open('a') as f: f.write(f'{self.root}/dev/mmcblk0p3 {self.storage}/roms exfat rw 0 0\n')

    def run_setup(self,success=True):
        result=subprocess.run(['sh',str(self.setup)],capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,0 if success else 1,result.stdout+result.stderr)

    def test_mounted_layout_has_only_reviewed_roms_and_shared_data(self):
        self.new_layout(); self.run_setup()
        self.assertEqual({p.name for p in (self.storage/'roms').iterdir()},set(self.names)|{'bios','saves','screenshots','scripts','update','bgm'})
        for name in ('bios','saves','screenshots'):
            self.assertTrue((self.storage/name).is_symlink())
            self.assertEqual(os.readlink(self.storage/name),'roms/'+name)
        self.assertTrue((self.storage/'bios/dc').is_dir())
        self.assertEqual({p.name for p in (self.storage/'saves').iterdir()},set(self.names))
        self.run_setup()
        self.assertEqual((self.storage/'.ssh/authorized_keys').stat().st_mode&0o777,0o600)
        self.assertEqual((self.storage/'.ssh').stat().st_mode&0o777,0o700)

    def test_rg353_preview_creates_update_only_on_mounted_games(self):
        self.image_info.write_text("target=RG353\n")
        self.run_setup()
        update=self.storage/'roms/update'
        self.assertFalse(update.exists())
        with self.mounts.open('a') as f:
            f.write(f'{self.root}/dev/mmcblk0p5 {self.storage}/roms exfat rw 0 0\n')
        self.run_setup()
        self.assertTrue(update.is_dir())

    def test_rg503_gpt_uses_games_on_the_boot_sd(self):
        (self.root/'model').write_text('Anbernic RG503')
        dev=self.root/'dev'
        (dev/'mmcblk0p5').touch()
        card=self.root/'sys/mmcblk0/device'
        card.mkdir(parents=True)
        (card/'type').write_text('SD')
        self.mounts.write_text(
            f'{dev}/mmcblk0p3 {self.flash} vfat ro 0 0\n'
            f'{dev}/mmcblk0p4 {self.storage} ext4 rw 0 0\n'
            f'{dev}/mmcblk0p5 {self.storage}/roms exfat rw 0 0\n'
        )
        self.new_layout(mounted=False)
        self.assertEqual(subprocess.run(['sh',str(self.ready)],check=False).returncode,0)
        self.image_info.write_text("target=RG503\n")
        self.run_setup()
        self.assertTrue((self.storage/'roms/update').is_dir())
        (card/'type').write_text('MMC')
        self.assertNotEqual(subprocess.run(['sh',str(self.ready)],check=False).returncode,0)

    def test_existing_scripts_file_is_preserved_without_blocking_boot(self):
        self.new_layout();scripts=self.storage/'roms/scripts';scripts.parent.mkdir();scripts.write_bytes(b'user file')
        self.run_setup();self.assertEqual(scripts.read_bytes(),b'user file')
        self.assertTrue((self.storage/'roms/gb').is_dir())

    def test_existing_scripts_symlink_is_preserved_without_writing_outside_games(self):
        self.new_layout();outside=self.root/'outside';outside.mkdir()
        scripts=self.storage/'roms/scripts';scripts.parent.mkdir();scripts.symlink_to(outside,target_is_directory=True)
        self.run_setup();self.assertTrue(scripts.is_symlink());self.assertEqual(list(outside.iterdir()),[])

    def test_missing_games_keeps_ssh_network_but_no_hidden_library(self):
        self.new_layout(mounted=False); self.run_setup()
        self.assertEqual(list((self.storage/'roms').iterdir()),[])
        self.assertTrue((self.storage/'.ssh/authorized_keys').is_file())
        self.assertTrue((self.storage/'.cache/connman/wifi.config').is_file())
        self.assertFalse((self.storage/'bios').exists()); self.assertFalse((self.storage/'saves').exists())
        self.assertNotEqual(subprocess.run(['sh',str(self.ready)]).returncode,0)

    def test_pending_factory_marker_prevents_provisioning_even_with_mount(self):
        self.new_layout(); (self.storage/'.please_resize_me').touch(); self.run_setup()
        self.assertEqual(list((self.storage/'roms').iterdir()),[])
        (self.storage/'.retrorun-storage-layout').unlink()
        self.run_setup()
        self.assertEqual(list((self.storage/'roms').iterdir()),[])

    def test_existing_legacy_config_and_saves_preserved(self):
        saved=self.storage/'saves/gb/existing.sav'; saved.parent.mkdir(parents=True); saved.write_bytes(b'owned save fixture')
        config=self.storage/'.config/retrorun/example.cfg'; config.parent.mkdir(parents=True); config.write_text('user setting')
        self.run_setup(); self.run_setup()
        self.assertFalse((self.storage/'saves').is_symlink()); self.assertEqual(saved.read_bytes(),b'owned save fixture')
        self.assertEqual(config.read_text(),'user setting')
        self.assertTrue((self.storage/'roms/dreamcast').is_dir())

    def test_existing_data_directory_is_never_replaced_by_symlink(self):
        self.new_layout(); existing=self.storage/'bios'; existing.mkdir(); (existing/'owned').write_bytes(b'preserve')
        self.run_setup(success=False)
        self.assertFalse(existing.is_symlink()); self.assertEqual((existing/'owned').read_bytes(),b'preserve')

    def test_first_start_reports_stages_once_and_removes_marker(self):
        self.new_layout()
        marker=self.storage/'.retrorun-firstboot-pending'; marker.touch()
        self.run_setup()
        self.assertFalse(marker.exists())
        stages=self.status_log.read_text()
        self.assertIn('95 Preparing game folders',stages)
        self.assertIn('100 Setup complete',stages)
        self.run_setup()
        self.assertEqual(self.status_log.read_text(),stages)

    def test_failed_mount_reports_error_and_keeps_first_start_pending(self):
        self.new_layout(mounted=False)
        marker=self.storage/'.retrorun-firstboot-pending'; marker.touch()
        self.run_setup()
        self.assertTrue(marker.exists())
        self.assertIn('Setup stopped',self.status_log.read_text())
        self.assertNotIn('Setup complete',self.status_log.read_text())

    def test_formatted_second_sd_creates_folders_and_preserves_existing_files(self):
        self.new_layout(mounted=False)
        dev=self.root/'dev'; (dev/'mmcblk1').touch(); (dev/'mmcblk1p1').touch()
        node=self.root/'sys/mmcblk1/device'; node.mkdir(parents=True); (node/'type').write_text('SD')
        with self.mounts.open('a') as mounted:
            mounted.write(f'{dev}/mmcblk1p1 {self.storage}/roms exfat rw 0 0\n')
        existing=self.storage/'roms/nes/owned.nes';existing.parent.mkdir(parents=True);existing.write_bytes(b'owned ROM')
        save=self.storage/'roms/saves/nes/owned.srm';save.parent.mkdir(parents=True);save.write_bytes(b'owned save')
        self.run_setup();self.run_setup()
        for name in self.names:self.assertTrue((self.storage/'roms'/name).is_dir(),name)
        self.assertEqual(existing.read_bytes(),b'owned ROM')
        self.assertEqual(save.read_bytes(),b'owned save')
        for name in ('bios','saves','screenshots'):
            self.assertEqual(os.readlink(self.storage/name),'roms/'+name)

    def test_unformatted_second_sd_does_not_create_game_tree(self):
        self.new_layout(mounted=False)
        (self.storage/'.retrorun-firstboot-pending').touch()
        dev=self.root/'dev';(dev/'mmcblk1').touch()
        node=self.root/'sys/mmcblk1/device';node.mkdir(parents=True);(node/'type').write_text('SD')
        (self.root/'probe').write_text('#!/bin/sh\nexit 0\n')
        self.run_setup()
        self.assertEqual(list((self.storage/'roms').iterdir()),[])
        self.assertFalse((self.storage/'bios').exists())
        self.assertIn('GAMES is unavailable',self.status_log.read_text())

    def test_wrong_games_source_or_type_blocks_launcher(self):
        for device,kind in (('/dev/mmcblk1p3','exfat'),('/dev/mmcblk0p3','ext4')):
            with self.subTest(device=device,kind=kind):
                (self.storage/'.retrorun-storage-layout').touch()
                self.mounts.write_text(f'{self.root}/dev/mmcblk0p2 {self.storage} ext4 rw 0 0\n{self.root}/dev/mmcblk0p1 {self.flash} vfat ro 0 0\n{self.root}{device} {self.storage}/roms {kind} rw 0 0\n')
                self.assertNotEqual(subprocess.run(['sh',str(self.ready)]).returncode,0)


if __name__=='__main__': unittest.main()
