"""Sandbox early selection/mount/readiness. No real block devices or mounts."""
import json
import os
import shlex
from pathlib import Path
import subprocess
import tempfile
import unittest
import unittest.mock

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT/'distributions/RetroRunOS/packages/retrorun-system/sources'


class GamesMountTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='rr-games-mount-')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ('dev', 'storage', 'flash', 'sys', 'bin'):
            (self.root/name).mkdir()
        self.mounts = self.root/'mounts'
        self.mounts.write_text(f'{self.root}/dev/mmcblk0p2 {self.root}/storage ext4 rw 0 0\n'
                               f'{self.root}/dev/mmcblk0p1 {self.root}/flash vfat ro 0 0\n')
        self.model = self.root/'model'
        self.model.write_bytes(b'Anbernic RG351MP\0')
        self.info = {}
        self.card('mmcblk0', 'SD')
        self.volume('mmcblk0p3', 'exfat', 'GAMES')
        self.probe = self.root/'probe'
        self.probe.write_text('''#!/usr/bin/env python3
import json,sys
from pathlib import Path
v=json.loads(Path(__file__).with_name('volumes').read_text()).get(Path(sys.argv[-1]).name,{})
print(v.get(sys.argv[2],''))
''')
        self.probe.chmod(0o700)
        self.log = self.root/'mount-log'
        (self.root/'storage/.retrorun-storage-layout').touch()
        self.hook = self.root/'hook'
        self.hook.write_text(self.rewrite((SOURCES/'mount-games').read_text()))
        self.ready = self.root/'ready'
        self.ready.write_text(self.rewrite((SOURCES/'games-ready').read_text())
                              .replace('/usr/lib/retrorun-os/mount-games', str(self.hook)))

    def rewrite(self, source):
        for a,b in (('/usr/share/retrorun-os/storage-browser', str(self.root/'browser-mode')),
                    ('/usr/sbin/blkid', str(self.probe)),
                    ('/proc/device-tree/model', str(self.model)),
                    ('/proc/mounts', str(self.mounts)),
                    ('/sys/class/block', str(self.root/'sys')),
                    ('/dev/', str(self.root/'dev')+'/'),
                    ('/storage', str(self.root/'storage')),
                    ('/flash', str(self.root/'flash'))):
            source = source.replace(a,b)
        # Constrain actual node checks to disposable ordinary files.
        return source.replace('[ -b ', '[ -f ')

    def card(self, name, kind='SD'):
        (self.root/'dev'/name).touch()
        node=self.root/'sys'/name/'device'; node.mkdir(parents=True)
        (node/'type').write_text(kind+'\n')
        (node/'cid').write_text('a'*32+'\n')

    def volume(self, name, kind='exfat', label=''):
        (self.root/'dev'/name).touch()
        self.info[name]={'TYPE':kind, 'LABEL':label}

    def run_mount(self, fail=False, readonly=False):
        (self.root/'volumes').write_text(json.dumps(self.info))
        script='''
. "$RR_ROOT/hook"
# Standalone BusyBox applet must not shadow the absolute native probe.
blkid() { printf 'wrong applet output'; }
mount() {
  printf '%s\\n' "$*" >> "$RR_ROOT/mount-log"
  [ "$RR_FAIL" != 1 ] || return 1
  options="$4"; [ "$RR_OPTIONS" != ro ] || options=ro
  printf '%s %s %s %s 0 0\\n' "$5" "$6" "$2" "$options" >> "$RR_ROOT/mounts"
}
umount() { awk -v root="$1" '$2!=root' "$RR_ROOT/mounts" > "$RR_ROOT/mounts.new"; mv "$RR_ROOT/mounts.new" "$RR_ROOT/mounts"; }
mount_retrorun_games || exit $?
mount_retrorun_secondary
'''
        env={**os.environ,'RR_ROOT':str(self.root),'RR_FAIL':str(int(fail)),
             'RR_OPTIONS':'ro' if readonly else 'rw'}
        return subprocess.run([*shlex.split(os.environ.get('RR_TEST_SHELL','sh')),'-c',script],env=env,capture_output=True,text=True,timeout=5)

    def assert_mounted(self, name, kind='exfat'):
        result=self.run_mount()
        self.assertEqual(result.returncode,0,result.stderr)
        log=self.log.read_text()
        self.assertIn(str(self.root/'dev'/name),log)
        self.assertIn('-t '+kind+' -o rw,noatime,nodev,nosuid,noexec',log)
        if kind=='ext4': self.assertNotIn('fmask',log)
        self.assertEqual(subprocess.run([*shlex.split(os.environ.get('RR_TEST_SHELL','sh')),str(self.ready)]).returncode,0)

    def test_initramfs_uses_installed_system_policy_with_old_os_sd2(self):
        # Only /sysroot contains the policy marker before switch_root.
        early_root = self.root/'sysroot'
        marker = Path(str(early_root) + str(self.root/'browser-mode'))
        marker.parent.mkdir(parents=True)
        marker.touch()
        self.card('mmcblk1')
        self.volume('mmcblk1p1', 'vfat', 'RETRORUN')
        self.volume('mmcblk1p2', 'ext4', 'STORAGE')
        self.volume('mmcblk1p3', 'exfat', 'GAMES')
        with unittest.mock.patch.dict(os.environ, {'RETRORUN_SYSTEM_ROOT': str(early_root)}):
            result = self.run_mount()
        self.assertEqual(result.returncode, 0, result.stderr)
        log = self.log.read_text()
        self.assertIn(str(self.root/'dev/mmcblk0p3')+' '+str(self.root/'storage/roms')+'\n', log)
        self.assertIn(str(self.root/'dev/mmcblk1p3')+' '+str(self.root/'storage/roms-sd2'/('a'*32))+'\n', log)
        # The later userspace readiness check must agree with early boot.
        (self.root/'browser-mode').touch()
        self.assertEqual(subprocess.run(['sh', str(self.ready)]).returncode, 0)
        init = (ROOT/'packages/sysutils/busybox/scripts/init').read_text()
        self.assertIn('RETRORUN_SYSTEM_ROOT=/sysroot\n      . /sysroot/usr/lib/retrorun-os/mount-games', init)

    def test_initramfs_recipe_is_present_for_source_rebuilds(self):
        recipe = ROOT/'packages/virtual/initramfs/package.mk'
        self.assertTrue(recipe.is_file())
        self.assertIn('busybox:init', recipe.read_text())
        self.assertIn('initramfs.cpio', recipe.read_text())

    def test_browser_mounts_both_libraries_separately(self):
        (self.root/'browser-mode').touch()
        self.card('mmcblk1');self.volume('mmcblk1p1','ext4')
        result=self.run_mount();self.assertEqual(result.returncode,0,result.stderr)
        log=self.log.read_text()
        self.assertIn(str(self.root/'dev/mmcblk0p3')+' '+str(self.root/'storage/roms')+'\n',log)
        self.assertIn(str(self.root/'dev/mmcblk1p1')+' '+str(self.root/'storage/roms-sd2'/('a'*32))+'\n',log)
        self.assertNotEqual(subprocess.run(['sh',str(self.ready),'--secondary']).returncode,0)
        self.assertIn('ro,noload,noatime,nodev,nosuid,noexec',log)

    def test_only_explicitly_prepared_cards_become_writable(self):
        (self.root/'browser-mode').touch();self.card('mmcblk1');self.volume('mmcblk1p1','exfat')
        destination=self.root/'storage/roms-sd2'/('a'*32);destination.mkdir(parents=True)
        (destination/'.retrorun-sd2').write_text('RETRORUN-SD2-v1 '+'a'*32+'\n')
        self.assertEqual(self.run_mount().returncode,0)
        self.assertEqual(subprocess.run(['sh',str(self.ready),'--secondary']).returncode,0)

    def test_foreign_full_card_uses_labeled_games_not_boot_or_root(self):
        (self.root/'browser-mode').touch();self.card('mmcblk1')
        self.volume('mmcblk1p1','vfat','BOOT');self.volume('mmcblk1p2','ext4','ROOTFS');self.volume('mmcblk1p5','exfat','EASYROMS')
        result=self.run_mount();self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn(str(self.root/'dev/mmcblk1p5'),self.log.read_text())
        self.assertNotIn(str(self.root/'dev/mmcblk1p1')+' ',self.log.read_text())

    def test_ambiguous_games_partitions_are_not_chosen_arbitrarily(self):
        (self.root/'browser-mode').touch();self.card('mmcblk1')
        self.volume('mmcblk1p1','exfat','GAMES');self.volume('mmcblk1p3','ext4','SHARE')
        self.assertEqual(self.run_mount().returncode,0)
        self.assertNotIn('roms-sd2',self.log.read_text())

    def test_browser_keeps_sd1_when_sd2_is_unformatted(self):
        (self.root/'browser-mode').touch();self.card('mmcblk1')
        self.assert_mounted('mmcblk0p3')
        self.assertNotIn('roms-sd2',self.log.read_text())
        self.assertNotEqual(subprocess.run(['sh',str(self.ready),'--secondary']).returncode,0)

    def test_no_second_card_uses_owned_boot_games(self):
        self.assert_mounted('mmcblk0p3')

    def test_second_sd_partition_formats_and_priority(self):
        for partition in ('p1','p3'):
            for kind in ('exfat','ext4'):
                with self.subTest(partition=partition,kind=kind):
                    # Isolate each candidate case.
                    if not (self.root/'sys/mmcblk1').exists(): self.card('mmcblk1')
                    for p in ('p1','p3'):
                        node=self.root/'dev'/('mmcblk1'+p)
                        if node.exists(): node.unlink()
                        self.info.pop('mmcblk1'+p,None)
                    self.volume('mmcblk1'+partition,kind,'EXISTING')
                    self.assert_mounted('mmcblk1'+partition,kind)
                    self.log.unlink()

    def test_p3_precedes_p1(self):
        self.card('mmcblk1'); self.volume('mmcblk1p1'); self.volume('mmcblk1p3','ext4')
        self.assert_mounted('mmcblk1p3','ext4')

    def test_whole_device_sd(self):
        self.card('mmcblk1'); self.volume('mmcblk1','ext4')
        self.assert_mounted('mmcblk1','ext4')

    def test_emmc_never_selected(self):
        self.card('mmcblk1','MMC'); self.volume('mmcblk1p1')
        self.assert_mounted('mmcblk0p3')

    def test_other_device_does_not_enable_second_sd_policy(self):
        self.model.write_text('Other handheld')
        self.card('mmcblk1'); self.volume('mmcblk1p1')
        self.assert_mounted('mmcblk0p3')

    def test_invalid_second_sd_blocks_fallback(self):
        self.card('mmcblk1'); self.volume('mmcblk1p1','vfat')
        self.assertNotEqual(self.run_mount().returncode,0)
        self.assertFalse(self.log.exists())

    def test_failed_or_readonly_mount_never_ready(self):
        self.card('mmcblk1'); self.volume('mmcblk1p1')
        self.assertNotEqual(self.run_mount(fail=True).returncode,0)
        self.assertNotEqual(subprocess.run([*shlex.split(os.environ.get('RR_TEST_SHELL','sh')),str(self.ready)]).returncode,0)
        self.assertNotEqual(self.run_mount(readonly=True).returncode,0)
        self.assertNotEqual(subprocess.run([*shlex.split(os.environ.get('RR_TEST_SHELL','sh')),str(self.ready)]).returncode,0)

    def test_symlink_candidate_is_rejected(self):
        self.card('mmcblk1'); self.volume('mmcblk1p1')
        node=self.root/'dev/mmcblk1p1'; node.unlink(); node.symlink_to('mmcblk0p3')
        self.assertNotEqual(self.run_mount().returncode,0)
        self.assertFalse(self.log.exists())

    def test_boot_label_and_filesystem_remain_guarded(self):
        for kind,label in (('ext4','GAMES'),('exfat','OTHER')):
            self.volume('mmcblk0p3',kind,label)
            self.assertNotEqual(self.run_mount().returncode,0)
            self.assertFalse(self.log.exists())

    def test_wrong_flash_identity_is_rejected(self):
        self.mounts.write_text(self.mounts.read_text().replace('mmcblk0p1','mmcblk1p1'))
        self.assertNotEqual(self.run_mount().returncode,0)
        self.assertFalse(self.log.exists())

    def test_boot_card_number_is_not_assumed(self):
        self.mounts.write_text(self.mounts.read_text().replace('mmcblk0','mmcblk1'))
        self.card('mmcblk1')
        self.volume('mmcblk1p3','exfat','GAMES')
        (self.root/'dev/mmcblk0p3').unlink()
        self.volume('mmcblk0p1','ext4')
        self.assert_mounted('mmcblk0p1','ext4')

    def test_ambiguous_secondary_cards_are_rejected(self):
        for disk in ('mmcblk1','mmcblk2'):
            self.card(disk); self.volume(disk+'p1')
        self.assertNotEqual(self.run_mount().returncode,0)
        self.assertFalse(self.log.exists())

    def test_missing_card_node_and_empty_card_are_rejected(self):
        self.card('mmcblk1')
        (self.root/'dev/mmcblk1').unlink()
        self.assertNotEqual(self.run_mount().returncode,0)
        (self.root/'dev/mmcblk1').touch()
        self.assertNotEqual(self.run_mount().returncode,0)
        self.assertFalse(self.log.exists())

    def test_pending_resize_does_not_mount_any_card(self):
        (self.root/'storage/.please_resize_me').touch()
        self.card('mmcblk1'); self.volume('mmcblk1p1')
        self.assertEqual(self.run_mount().returncode,0)
        self.assertFalse(self.log.exists())
        self.assertNotEqual(subprocess.run([*shlex.split(os.environ.get('RR_TEST_SHELL','sh')),str(self.ready)]).returncode,0)

    def test_wrong_mounted_device_is_rejected(self):
        self.card('mmcblk1'); self.volume('mmcblk1p1')
        (self.root/'volumes').write_text(json.dumps(self.info))
        with self.mounts.open('a') as f:
            f.write(f'{self.root}/dev/mmcblk0p3 {self.root}/storage/roms exfat rw 0 0\n')
        self.assertNotEqual(subprocess.run([*shlex.split(os.environ.get('RR_TEST_SHELL','sh')),str(self.ready)]).returncode,0)


if __name__=='__main__': unittest.main()
