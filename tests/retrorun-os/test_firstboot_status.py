#!/usr/bin/env python3
"""Exercise native first-start rendering with synthetic device/image/font data."""
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'distributions/RetroRunOS/packages/retrorun-storage/sources/retrorun-firstboot.c'

class FirstbootStatusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(prefix='rr-firstboot-test-')
        cls.root=Path(cls.tmp.name)
        cls.binary=cls.root/'status'
        subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-O2',str(SOURCE),'-o',str(cls.binary)],check=True)

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()

    def setUp(self):
        self.case=tempfile.TemporaryDirectory(dir=self.root); self.addCleanup(self.case.cleanup)
        self.fixture=Path(self.case.name)
        self.assets=self.fixture/'usr/share/retrorun-os'; self.assets.mkdir(parents=True)
        # PSF1 ASCII test glyphs: deliberately simple; no external font asset.
        (self.assets/'firstboot.psf').write_bytes(b'\x36\x04\x00\x10'+b'\x7e'*256*16)
        self.info=self.assets/'image-info'
        self.info.write_text('target=RG351MP\narchitecture=aarch64\nmodel=Anbernic RG351MP\nkind=Full SD image\nprofile=Minimal\n')
        (self.fixture/'etc').mkdir(); (self.fixture/'etc/os-release').write_text('VERSION="0.1.0-alpha3"\n')
        self.model=self.fixture/'proc/device-tree/model'; self.model.parent.mkdir(parents=True)
        self.model.write_bytes(b'Anbernic RG351MP\0')
        self.output=self.fixture/'status.ppm'

    def render(self,percent='50',success=True):
        result=subprocess.run([str(self.binary),'--preview',str(self.fixture),str(self.output),percent,'Preparing storage','Please wait'],capture_output=True)
        self.assertEqual(result.returncode,0 if success else 1,result.stderr)
        if success:
            data=self.output.read_bytes(); self.assertTrue(data.startswith(b'P6\n640 480\n255\n'))
            return data.split(b'\n',3)[3]

    def test_progress_and_unknown_progress(self):
        pixels=self.render()
        at=lambda data,x,y:data[(y*640+x)*3:(y*640+x)*3+3]
        self.assertEqual(at(pixels,100,385),bytes.fromhex('eeeeee'))
        self.assertEqual(at(pixels,500,385),bytes.fromhex('303030'))
        pixels=self.render('-')
        self.assertEqual(at(pixels,100,385),bytes.fromhex('303030'))

    def test_device_mismatch_and_version_are_reflected_in_output(self):
        matching=self.render()
        self.model.write_bytes(b'Another device\0')
        self.assertNotEqual(matching,self.render())
        self.model.write_bytes(b'Anbernic RG351MP\0')
        # Fixture glyphs share shapes, so use different length to detect metadata changes.
        (self.fixture/'etc/os-release').write_text('VERSION="1"\n')
        self.assertNotEqual(matching,self.render())

    def test_first_start_uses_only_white_and_gray(self):
        for model in (b'Anbernic RG351MP\0',b'Another device\0'):
            self.model.write_bytes(model)
            pixels=self.render()
            self.assertTrue(all(pixels[i]==pixels[i+1]==pixels[i+2]
                                for i in range(0,len(pixels),3)))

    def test_rg351p_uses_native_landscape_canvas(self):
        self.info.write_text('target=RG351P\narchitecture=aarch64\nmodel=Anbernic RG351P\n')
        self.model.write_bytes(b'Anbernic RG351P\0')
        subprocess.run([str(self.binary),'--preview',str(self.fixture),str(self.output),'50','Preparing storage','Please wait'],check=True)
        data=self.output.read_bytes()
        self.assertTrue(data.startswith(b'P6\n480 320\n255\n'))
        pixels=data.split(b'\n',3)[3]
        self.assertEqual(len(pixels),480*320*3)
        at=lambda x,y:pixels[(y*480+x)*3:(y*480+x)*3+3]
        self.assertEqual(at(100,250),bytes.fromhex('eeeeee'))
        self.assertEqual(at(400,250),bytes.fromhex('303030'))

    def test_portmaster_loading_draws_only_the_centered_message(self):
        self.info.write_text('model=Anbernic RG351P\n')
        subprocess.run([str(self.binary), '--preview', str(self.fixture), str(self.output),
                        '--loading', 'Loading PortMaster...'], check=True)
        data = self.output.read_bytes()
        self.assertTrue(data.startswith(b'P6\n480 320\n255\n'))
        pixels = data.split(b'\n', 3)[3]
        background = bytes.fromhex('080808')
        self.assertEqual(pixels[:1440 * 144], background * (480 * 144))
        self.assertEqual(pixels[1440 * 176:], background * (480 * 144))
        self.assertIn(bytes.fromhex('eeeeee'), pixels[1440 * 144:1440 * 176])

    def test_tar_update_reuses_logo_and_fills_each_canvas(self):
        (self.assets/'update-logo.gray').write_bytes(b'\xff'*30000)
        for model,width,height,left,logo_y,bar_y in (
                ('Anbernic RG351MP',640,480,28,20,302),
                ('Anbernic RG351P',480,320,16,10,212)):
            with self.subTest(model=model):
                self.model.write_bytes(model.encode()+b'\0')
                command=[str(self.binary),'--preview',str(self.fixture),str(self.output),'--update']
                subprocess.run(command+['50','Writing system...'],check=True)
                header,pixels=self.output.read_bytes().split(b'255\n',1)
                self.assertEqual(header,f'P6\n{width} {height}\n'.encode())
                def pixel(x,y):
                    start=(y*width+x)*3
                    return pixels[start:start+3]
                self.assertEqual(pixel(left,logo_y),b'\xee'*3)
                self.assertEqual(pixel(left,bar_y),b'\xee'*3)
                self.assertEqual(pixel(width//2,bar_y),b'\x30'*3)
                subprocess.run(command[:-1]+['--update-pulse','50','Writing system...'],check=True)
                dimmed=self.output.read_bytes().split(b'255\n',1)[1]
                self.assertNotEqual(pixels,dimmed)
                self.assertEqual(pixels[bar_y*width*3:],dimmed[bar_y*width*3:])
                self.assertEqual(subprocess.run(command+['101','Invalid']).returncode,1)

    def test_normal_boot_finishes_with_filled_bar(self):
        subprocess.run([str(self.binary),'--preview',str(self.fixture),str(self.output),
                        '--boot','100','Opening launcher...'],check=True)
        pixels=self.output.read_bytes().split(b'255\n',1)[1]
        self.assertEqual(pixels[(310*640+610)*3:(310*640+610)*3+3],bytes.fromhex('eeeeee'))

    def test_elapsed_counts_only_during_updates(self):
        (self.fixture/'dev').mkdir()
        uptime=self.fixture/'proc/uptime'
        started=self.fixture/'dev/.retrorun-update-start'
        command=[str(self.binary),'--preview',str(self.fixture),str(self.output)]
        def timer(mode):
            subprocess.run(command+[mode,'50','Working...'],check=True)
            pixels=self.output.read_bytes().split(b'255\n',1)[1]
            return pixels[368*640*3:400*640*3]
        uptime.write_text('18.00 0.00\n')
        started.write_text('15.00\n')
        update=timer('--update')
        boot=timer('--boot')
        self.assertNotEqual(update,boot)
        uptime.write_text('28.00 0.00\n')
        self.assertEqual(boot,timer('--boot'))
        self.assertNotEqual(update,timer('--update'))
        started.write_text('25.00\n')
        self.assertEqual(update,timer('--update'))

    def test_invalid_progress_or_font_fails_without_output(self):
        for value in ('-1','101','oops'):
            self.render(value,success=False)
        (self.assets/'firstboot.psf').write_bytes(struct.pack('<8I',0x864ab572,0,32,0,256,1,32,32))
        self.render(success=False)

if __name__=='__main__': unittest.main()
