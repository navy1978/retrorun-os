"""Native discovery and destructive-operation guards, disposable files only."""
from pathlib import Path
import os, shutil, subprocess, sys, tempfile, unittest
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'distributions/RetroRunOS/packages/retrorun-storage/sources/retrorun-sd2.cpp'

@unittest.skipUnless(sys.platform.startswith('linux') and shutil.which('g++'),'Linux block-device API required')
class Sd2PrepareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build=tempfile.TemporaryDirectory(prefix='rr-sd2-build-')
        folder=Path(cls.build.name);cls.program=folder/'probe'
        (folder/'probe.cpp').write_text('#define RR_SD2_NO_MAIN\n#define RR_SD2_FIXTURES\n#include "'+str(SOURCE)+'"\n'+r'''
#include <cassert>
int main(int argc,char** argv){
 try{
  sd2::Paths p;const sd2::fs::path root=argv[1];p.dev=root/"dev";p.sys=root/"sys";p.proc=root/"proc";p.model=root/"model";p.blkid=root/"blkid";p.roots=root/"cards";p.lock=root/"lock";
  const auto table=sd2::partitionTable(131072);
  assert(table[450]==7&&table[454]==0&&table[455]==8&&table[458]==0&&table[459]==248&&table[460]==1&&table[510]==85&&table[511]==170);
  try{sd2::partitionTable(UINT64_MAX);return 4;}catch(const std::exception&){}
  if(argc>2&&std::string(argv[2])=="image"){
   sd2::Fd disk(open((root/"image").c_str(),O_RDWR|O_CREAT|O_TRUNC,0600));assert(disk.value>=0);
   assert(ftruncate(disk.value,67108864)==0);sd2::writePartitionTable(disk.value,131072);
   std::array<unsigned char,512> actual{};assert(pread(disk.value,actual.data(),actual.size(),0)==512);assert(actual==table);
   if(argc>3){p.mkfs=argv[3];sd2::formatPartition(disk.value,p);assert(pread(disk.value,actual.data(),actual.size(),0)==512);assert(std::memcmp(actual.data()+3,"EXFAT   ",8)==0);}
   std::cout<<"image prepared";return 0;
  }
  const auto card=sd2::probe(p);
  if(argc>2){try{sd2::prepare(p,card.token);return 5;}catch(const std::exception&){std::cout<<"write refused\n";}}
  std::cout<<card.status<<" "<<card.canFormat<<" "<<card.distro<<"\n";
 }catch(const std::exception& error){std::cerr<<error.what();return 2;}
}
''')
        subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Werror',str(folder/'probe.cpp'),'-o',str(cls.program)],check=True)
    @classmethod
    def tearDownClass(cls):cls.build.cleanup()
    def setUp(self):
        temporary=tempfile.TemporaryDirectory(prefix='rr-sd2-fixture-');self.addCleanup(temporary.cleanup);self.root=Path(temporary.name)
        for name in ('dev','sys','proc/self','cards'):(self.root/name).mkdir(parents=True)
        (self.root/'model').write_text('Anbernic RG351MP')
        (self.root/'proc/mounts').write_text('/dev/mmcblk0p2 /storage ext4 rw 0 0\n/dev/mmcblk0p1 /flash vfat ro 0 0\n')
        (self.root/'proc/self/mountinfo').write_text('');(self.root/'proc/swaps').write_text('Filename Type Size Used Priority\n')
        # A fixture probe returns canned signatures. No filesystem tools run.
        (self.root/'blkid').write_text('#!/bin/sh\nfor p do :; done\nfile="'+str(self.root)+'/signatures/${p##*/}"\n[ -e "$file" ] || exit 2\ncat "$file"\n')
        (self.root/'blkid').chmod(0o700);(self.root/'signatures').mkdir()
        self.card('mmcblk0',0)
    def card(self,name,minor=32,kind='SD'):
        node=self.root/'sys'/name;(node/'device').mkdir(parents=True);(node/'holders').mkdir()
        (node/'device/type').write_text(kind);(node/'device/cid').write_text('a'*32)
        (node/'dev').write_text(f'179:{minor}');(node/'size').write_text('131072');(node/'ro').write_text('0')
        with (self.root/'dev'/name).open('wb') as file:file.truncate(64*1024*1024)
    def partition(self,name,minor=33,signature='TYPE=exfat\nLABEL=GAMES\n'):
        node=self.root/'sys'/name;node.mkdir();(node/'holders').mkdir();(node/'dev').write_text(f'179:{minor}');(node/'size').write_text('129024')
        with (self.root/'dev'/name).open('wb') as file:file.truncate(63*1024*1024)
        (self.root/'signatures'/name).write_text(signature)
        (self.root/'signatures/mmcblk1').write_text('PTTYPE=dos\n')
    def run_probe(self,*extra):return subprocess.run([str(self.program),str(self.root),*extra],text=True,capture_output=True,timeout=10)
    def test_actual_mbr_write_on_disposable_image(self):
        result=self.run_probe('image');self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual((self.root/'image').stat().st_size,67108864)
        with (self.root/'image').open('rb') as image:
            image.seek(510);self.assertEqual(image.read(2),b'\x55\xaa')
    @unittest.skipUnless(os.environ.get('RR_SD2_TEST_MKFS'),'Existing formatter tool required')
    def test_actual_formatter_uses_inherited_image_descriptor(self):
        result=self.run_probe('image',os.environ['RR_SD2_TEST_MKFS']);self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('image prepared',result.stdout)

    def test_absent_and_blank(self):
        self.assertIn('none 0',self.run_probe().stdout);self.card('mmcblk1');self.assertIn('blank 1',self.run_probe().stdout)
    def test_regular_file_can_never_be_formatted_even_in_fixture_build(self):
        self.card('mmcblk1');before=(self.root/'dev/mmcblk1').stat().st_mtime_ns
        result=self.run_probe('attempt-format');self.assertEqual(result.returncode,0,result.stderr);self.assertIn('write refused',result.stdout)
        self.assertEqual((self.root/'dev/mmcblk1').stat().st_mtime_ns,before)
    def test_foreign_boot_cards_and_arkos_games_partition(self):
        self.card('mmcblk1');self.partition('mmcblk1p1',33,'TYPE=vfat\nLABEL=AMBRELEC\n');self.partition('mmcblk1p3',35)
        self.assertIn('compatible 1 AmberELEC',self.run_probe().stdout)
        (self.root/'signatures/mmcblk1p1').write_text('TYPE=vfat\nLABEL=BOOT\n');(self.root/'signatures/mmcblk1p3').write_text('TYPE=exfat\nLABEL=EASYROMS\n');self.assertIn('compatible 1 ArkOS',self.run_probe().stdout)
    def test_unknown_data_is_not_blank(self):
        self.card('mmcblk1')
        with (self.root/'dev/mmcblk1').open('r+b') as disk:disk.write(b'Unrecognized data, not an empty card')
        self.assertIn('unknown 1',self.run_probe().stdout)
    def test_encrypted_or_unsupported_filesystem_is_not_blank(self):
        self.card('mmcblk1');(self.root/'signatures/mmcblk1').write_text('TYPE=crypto_LUKS\n')
        self.assertIn('unsupported 1',self.run_probe().stdout)
    def test_mounted_and_held_devices_are_not_eligible(self):
        self.card('mmcblk1');self.partition('mmcblk1p1');(self.root/'proc/self/mountinfo').write_text('10 1 179:33 / /media/user rw - exfat /dev/mmcblk1p1 rw\n')
        self.assertIn('busy 0',self.run_probe().stdout)
        (self.root/'proc/self/mountinfo').write_text('');(self.root/'sys/mmcblk1/holders/dm-0').touch();self.assertIn('busy 0',self.run_probe().stdout)
    def test_emmc_is_not_selected(self):self.card('mmcblk1',kind='MMC');self.assertIn('none 0',self.run_probe().stdout)
    def test_ambiguous_or_changed_identity_is_refused(self):
        self.card('mmcblk1');self.card('mmcblk2',64);self.assertNotEqual(self.run_probe().returncode,0)
    def test_bad_cid_and_boot_identity_are_refused(self):
        self.card('mmcblk1');(self.root/'sys/mmcblk1/device/cid').write_text('../not-a-card');self.assertNotEqual(self.run_probe().returncode,0)
        (self.root/'sys/mmcblk1/device/cid').write_text('a'*32);(self.root/'proc/mounts').write_text('/dev/mmcblk0p2 /storage ext4 rw 0 0\n/dev/mmcblk1p1 /flash vfat ro 0 0\n');self.assertNotEqual(self.run_probe().returncode,0)
    def test_device_symlink_and_probe_error_are_refused(self):
        self.card('mmcblk1');(self.root/'dev/mmcblk1').unlink();(self.root/'dev/mmcblk1').symlink_to(self.root/'dev/mmcblk0');self.assertNotEqual(self.run_probe().returncode,0)
        (self.root/'dev/mmcblk1').unlink();(self.root/'dev/mmcblk1').touch();(self.root/'blkid').write_text('#!/bin/sh\nexit 4\n');self.assertNotEqual(self.run_probe().returncode,0)

if __name__=='__main__':unittest.main()
