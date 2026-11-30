#!/usr/bin/env python3
"""First-boot transaction tests: real native geometry guard, sandboxed commands.

The test copy rewrites absolute device/mount paths into a temporary directory;
partition/format/mount/reboot commands are stubs, never real block operations.
"""
import json
import os
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT/'distributions/RetroRunOS/packages'
STUB = r'''#!/usr/bin/env python3
import json, os, pathlib, struct, sys
root=pathlib.Path(os.environ['RR_TEST_ROOT'])
name=pathlib.Path(sys.argv[0]).name
with (root/'calls').open('a') as f: f.write(json.dumps([name,*sys.argv[1:]])+'\n')
state=json.loads((root/'state').read_text())
def save(): (root/'state').write_text(json.dumps(state))
if name=='blkid':
 target=sys.argv[-1]
 if target.endswith('p1'): print('RETRORUN')
 elif 'TYPE' in sys.argv:
  if state['kind']: print(state['kind'])
  else: sys.exit(2)
 else: print(state['label'])
elif name=='parted':
 if os.environ.get('FAIL_CREATE_BEFORE'): sys.exit(1)
 disk=root/'dev/mmcblk0'
 with disk.open('r+b') as f:
  f.seek(478); f.write(bytes([0,0,0,0,7,0,0,0])+struct.pack('<II',state['start'],state['count']))
 if not os.environ.get('NO_NODE'): (root/'dev/mmcblk0p3').touch()
 if os.environ.get('FAIL_CREATE_AFTER'): sys.exit(1)
elif name=='mkfs.exfat':
 state.update(kind='exfat',label='GAMES'); save()
 if os.environ.get('FAIL_FORMAT_AFTER'): sys.exit(1)
elif name=='fsck.exfat' and os.environ.get('BAD_FS'): sys.exit(1)
elif name=='mount' and os.environ.get('FAIL_MOUNT'): sys.exit(1)
'''


class StorageInitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build=tempfile.TemporaryDirectory(prefix='rr-init-build-')
        cls.binary=Path(cls.build.name)/'plan'
        subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c11','-Wall','-Wextra','-Werror','-O2',
            str(PACKAGE/'retrorun-storage/sources/retrorun-storage-plan.c'),'-o',str(cls.binary)],check=True)

    @classmethod
    def tearDownClass(cls): cls.build.cleanup()

    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='rr-init-test-')
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.storage=self.root/'storage'; self.storage.mkdir()
        (self.root/'dev').mkdir(); (self.root/'bin').mkdir()
        self.disk=self.root/'dev/mmcblk0'
        self.start=32768+256*2048+1024*2048
        self.count=8*1024**3//512-2048-self.start
        mbr=bytearray(512); mbr[510:]=b'\x55\xaa'; struct.pack_into('<I',mbr,440,123456)
        for n,t,s,c,b in [(0,12,32768,256*2048,128),(1,0x83,32768+256*2048,1024*2048,0)]:
            at=446+16*n; mbr[at]=b; mbr[at+4]=t; struct.pack_into('<II',mbr,at+8,s,c)
        with self.disk.open('wb') as f: f.write(mbr); f.truncate(8*1024**3)
        self.descriptor=f'RRGS1 123456 32768 {256*2048} {32768+256*2048} {1024*2048}\n'
        self.marker=self.storage/'.please_resize_me'; self.marker.write_text(self.descriptor)
        (self.storage/'.retrorun-storage-layout').write_text(self.descriptor)
        (self.root/'image-info').write_text('model=Anbernic RG351MP\n')
        self.model=self.root/'model'; self.model.write_bytes(b'Anbernic RG351MP\0')
        self.mounts=self.root/'mounts'
        self.mounts.write_text(f'{self.disk}p1 /flash vfat ro 0 0\n{self.disk}p2 /storage ext4 rw 0 0\n')
        (self.root/'state').write_text(json.dumps(dict(start=self.start,count=self.count,kind='',label='')))
        self.stub=self.root/'bin/stub'; self.stub.write_text(STUB); self.stub.chmod(0o700)
        sys_block=self.root/'sys/mmcblk0p3'; sys_block.mkdir(parents=True)
        (sys_block/'start').write_text(str(self.start))
        (sys_block/'size').write_text(str(self.count))
        for command in ('blkid','parted','mkfs.exfat','fsck.exfat','mount','umount','udevadm','reboot','sync'):
            (self.root/'bin'/command).symlink_to('stub')
        source=(PACKAGE/'retrorun-system/sources/fs-resize').read_text()
        source=source.replace('/usr/share/retrorun-os/image-info',str(self.root/'image-info'))
        source=source.replace('/proc/device-tree/model',str(self.model)).replace('/proc/mounts',str(self.mounts))
        source=source.replace('/usr/lib/retrorun-os/retrorun-storage-plan',str(self.binary))
        source=source.replace('/dev/mmcblk',str(self.root/'dev/mmcblk'))
        source=source.replace('/sys/class/block',str(self.root/'sys'))
        # Keep mount columns stable while relocating every absolute storage path.
        source=source.replace('/storage',str(self.storage))
        self.mounts.write_text(self.mounts.read_text().replace(' /storage ',f' {self.storage} '))
        self.assertIn('if [ ! -b "$games" ];',source)
        source=source.replace('if [ ! -b "$games" ];','if [ ! -f "$games" ];')
        self.script=self.root/'init'; self.script.write_text(source)

    def calls(self,name):
        path=self.root/'calls'
        return [row for row in map(json.loads,path.read_text().splitlines()) if row[0]==name] if path.exists() else []

    def run_init(self,success=True,**flags):
        env=dict(os.environ,RR_TEST_ROOT=str(self.root),PATH=str(self.root/'bin')+os.pathsep+os.environ['PATH'])
        env.update({key:str(value) for key,value in flags.items()})
        with self.disk.open('rb') as f: before=f.read(478)
        result=subprocess.run(['sh',str(self.script)],env=env,capture_output=True,text=True,timeout=15)
        self.assertEqual(result.returncode,0 if success else 1,result.stdout+result.stderr)
        with self.disk.open('rb') as f: self.assertEqual(f.read(478),before,'bootloader or p1/p2 changed')
        return result

    def existing_partition(self,kind='exfat',label='GAMES',phase=None):
        with self.disk.open('r+b') as f:
            f.seek(478); f.write(bytes([0,0,0,0,7,0,0,0])+struct.pack('<II',self.start,self.count))
        (self.root/'dev/mmcblk0p3').touch()
        state=json.loads((self.root/'state').read_text()); state.update(kind=kind,label=label)
        (self.root/'state').write_text(json.dumps(state))
        if phase: (self.storage/'.retrorun-games-phase').write_text(phase+'\n')

    def test_fresh_initialization_and_repeat_noop(self):
        self.run_init()
        self.assertEqual(len(self.calls('parted')),1); self.assertEqual(len(self.calls('mkfs.exfat')),1)
        self.assertFalse(self.marker.exists()); self.assertTrue((self.storage/'.retrorun-storage-layout').exists())
        self.assertEqual(len(self.calls('reboot')),1)
        self.run_init()
        self.assertEqual(len(self.calls('mkfs.exfat')),1)

    def test_foreign_partition_is_never_adopted_without_journal(self):
        self.existing_partition()
        self.run_init(success=False)
        self.assertFalse(self.calls('mkfs.exfat')); self.assertFalse(self.calls('parted'))
        self.assertTrue(self.marker.exists())

    def test_interruption_before_creation_retries_owned_transaction(self):
        self.run_init(success=False,FAIL_CREATE_BEFORE=1)
        self.assertEqual((self.storage/'.retrorun-games-phase').read_text().strip(),'armed')
        self.run_init(); self.assertEqual(len(self.calls('mkfs.exfat')),1)

    def test_partition_write_before_kernel_discovery_retries_without_recreate(self):
        self.run_init(FAIL_CREATE_AFTER=1)
        self.assertTrue(self.marker.exists()); self.assertEqual(len(self.calls('reboot')),1)
        self.run_init(); self.assertEqual(len(self.calls('parted')),1)
        self.assertEqual(len(self.calls('mkfs.exfat')),1)

    def test_missing_node_requests_reboot_before_format(self):
        self.run_init(NO_NODE=1)
        self.assertFalse(self.calls('mkfs.exfat')); self.assertTrue(self.marker.exists())
        (self.root/'dev/mmcblk0p3').touch()
        self.run_init(); self.assertEqual(len(self.calls('parted')),1)

    def test_stale_kernel_partition_start_requests_reboot(self):
        (self.root/'sys/mmcblk0p3/start').write_text(str(self.start+2048))
        self.run_init()
        self.assertTrue(self.marker.exists()); self.assertFalse(self.calls('mkfs.exfat'))
        self.assertEqual(len(self.calls('reboot')),1)

    def test_phase_symlink_is_not_overwritten(self):
        owned=self.root/'preserve'; owned.write_text('owned fixture')
        (self.storage/'.retrorun-games-phase.tmp').symlink_to(owned)
        self.run_init(success=False)
        self.assertEqual(owned.read_text(),'owned fixture'); self.assertFalse(self.calls('parted'))

    def test_completed_format_before_phase_update_is_preserved(self):
        self.run_init(success=False,FAIL_FORMAT_AFTER=1)
        self.assertEqual((self.storage/'.retrorun-games-phase').read_text().strip(),'formatting')
        self.run_init(); self.assertEqual(len(self.calls('mkfs.exfat')),1)

    def test_existing_valid_owned_volume_is_never_formatted(self):
        self.existing_partition(phase='armed')
        self.run_init(); self.assertFalse(self.calls('mkfs.exfat'))

    def test_unknown_partial_format_requires_manual_recovery(self):
        self.existing_partition(kind='',label='',phase='formatting')
        self.run_init(success=False); self.assertFalse(self.calls('mkfs.exfat'))
        self.assertTrue(self.marker.exists())

    def test_damaged_exfat_is_not_reformatted(self):
        self.existing_partition(phase='formatting')
        self.run_init(success=False,BAD_FS=1); self.assertFalse(self.calls('mkfs.exfat'))

    def test_foreign_filesystem_is_not_reformatted(self):
        self.existing_partition(kind='ext4',phase='armed')
        self.run_init(success=False); self.assertFalse(self.calls('mkfs.exfat'))

    def test_wrong_label_is_not_reformatted(self):
        self.existing_partition(label='OTHER',phase='armed')
        self.run_init(success=False); self.assertFalse(self.calls('mkfs.exfat'))

    def test_mount_failure_leaves_recovery_marker(self):
        self.run_init(success=False,FAIL_MOUNT=1)
        self.assertTrue(self.marker.exists()); self.assertFalse(self.calls('reboot'))
        self.run_init(); self.assertEqual(len(self.calls('mkfs.exfat')),1)

    def test_other_card_or_model_refused_before_partition_commands(self):
        self.model.write_text('Another device')
        self.run_init(success=False); self.assertFalse(self.calls('parted'))
        self.model.write_text('Anbernic RG351MP')
        self.mounts.write_text(self.mounts.read_text().replace(str(self.disk)+'p1',str(self.root/'dev/mmcblk1p1')))
        self.run_init(success=False); self.assertFalse(self.calls('parted'))

    def test_shared_image_accepts_rg35_but_refuses_partial_model(self):
        (self.root/'image-info').write_text('model=Anbernic RG351MP\nextra_models=Anbernic RG35|Magicx XU10|SZDiiER D007 Plus\n')
        self.model.write_bytes(b'Anbernic RG3\0')
        self.run_init(success=False); self.assertFalse(self.calls('parted'))
        self.model.write_bytes(b'Anbernic RG35\0')
        self.run_init()
        self.assertTrue(self.calls('parted'))

    def test_descriptor_mismatch_and_invalid_phase_refused(self):
        (self.storage/'.retrorun-storage-layout').write_text('invalid')
        self.run_init(success=False); self.assertFalse(self.calls('parted'))
        (self.storage/'.retrorun-storage-layout').write_text(self.descriptor)
        (self.storage/'.retrorun-games-phase').write_text('invalid')
        self.run_init(success=False); self.assertFalse(self.calls('parted'))


if __name__=='__main__': unittest.main()
