"""A copied SDK must never search its donor's sysroot for target libraries."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which('cmake'), 'CMake required')
class CMakeSysrootTests(unittest.TestCase):
    def test_copied_toolchain_uses_device_sdl_headers_and_library(self):
        functions = (ROOT / 'config/functions').read_text()
        start = functions.index('      if ! grep -Fxq "SET(CMAKE_SYSROOT')
        stop = functions.index('      export HOST_CC', start)
        generate = functions[start:stop]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sdk = root / 'sdk'
            sysroot = sdk / 'target/sysroot'
            include = sysroot / 'usr/include/SDL2'
            library = sysroot / 'usr/lib'
            include.mkdir(parents=True)
            library.mkdir(parents=True)
            (include / 'SDL.h').touch()
            (library / 'libSDL2.so').touch()
            conf = root / 'toolchain.cmake'
            env = dict(os.environ, CMAKE_CONF=str(conf), TOOLCHAIN=str(sdk),
                       TARGET_ARCH='aarch64', CC='cc', CXX='c++', CPP='cpp')
            donor = root / 'donor/sysroot'
            subprocess.run(['bash', '-ec', generate], env=dict(env, SYSROOT_PREFIX=str(donor)),
                           check=True)
            project = root / 'project'
            project.mkdir()
            (project / 'CMakeLists.txt').write_text('''cmake_minimum_required(VERSION 3.16)
project(FindTargetSDL NONE)
find_path(SDL2_INCLUDE_DIR SDL.h PATH_SUFFIXES SDL2 REQUIRED)
find_library(SDL2_LIBRARY SDL2 REQUIRED)
''')

            def configure(name):
                return subprocess.run(['cmake', '-S', project, '-B', root / name,
                                       f'-DCMAKE_TOOLCHAIN_FILE={conf}'], capture_output=True,
                                      text=True)

            self.assertNotEqual(configure('before').returncode, 0)
            subprocess.run(['bash', '-ec', generate], env=dict(env, SYSROOT_PREFIX=str(sysroot)),
                           check=True)
            result = configure('after')
            self.assertEqual(result.returncode, 0, result.stderr)
            cache = (root / 'after/CMakeCache.txt').read_text()
            self.assertIn(f'SDL2_INCLUDE_DIR:PATH={include}', cache)
            self.assertIn(f'SDL2_LIBRARY:FILEPATH={library}/libSDL2.so', cache)
