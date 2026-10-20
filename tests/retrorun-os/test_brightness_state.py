"""Exercise the hardware service's actual bounded/atomic persistence functions."""
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
HEADER = ROOT / 'distributions/RetroRunOS/packages/retrorun-device/sources'

@unittest.skipUnless(shutil.which('cc'), 'C compiler required')
class BrightnessStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='retrorun-brightness-state-')
        root = pathlib.Path(cls.temp.name)
        source = root / 'probe.c'
        source.write_text('''#define _POSIX_C_SOURCE 200809L
#include "brightness-state.h"
int main(int argc,char **argv){
 if(argc==3){printf("%d\\n",brightness_load(argv[2]));return 0;}
 if(argc==4)return brightness_save(argv[2],atoi(argv[3]))==0?0:1;
 return 2;
}
''')
        cls.probe = root / 'probe'
        subprocess.run(['cc', '-std=c99', '-Wall', '-Wextra', '-Werror', '-I', str(HEADER), str(source), '-o', str(cls.probe)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_bounded_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / 'brightness'
            for text, expected in [('50\n', 50), ('100', 100), ('1\n', 1), ('0\n', -1), ('101\n', -1), ('-1', -1), ('5 junk\n', -1), ('5\n80\n', -1), ('9'*10000, -1), ('', -1)]:
                path.write_text(text)
                self.assertEqual(subprocess.check_output([str(self.probe), 'load', str(path)], text=True).strip(), str(expected), text[:40])

    def test_atomic_roundtrip_and_unchanged_setting(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / 'brightness'
            subprocess.run([str(self.probe), 'save', str(path), '65'], check=True)
            self.assertEqual(path.read_text(), '65\n')
            inode = path.stat().st_ino
            subprocess.run([str(self.probe), 'save', str(path), '65'], check=True)
            self.assertEqual(path.stat().st_ino, inode, 'unchanged value should avoid rewriting storage')
            subprocess.run([str(self.probe), 'save', str(path), '80'], check=True)
            self.assertEqual(path.read_text(), '80\n')
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_invalid_request_and_failed_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / 'brightness'
            path.write_text('40\n')
            for value in ('0', '-5', '101'):
                self.assertNotEqual(subprocess.run([str(self.probe), 'save', str(path), value]).returncode, 0)
                self.assertEqual(path.read_text(), '40\n')
            path.unlink(); path.mkdir()
            self.assertNotEqual(subprocess.run([str(self.probe), 'save', str(path), '70']).returncode, 0)
            self.assertTrue(path.is_dir())
            self.assertEqual(list(path.parent.iterdir()), [path])
