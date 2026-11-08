"""On-demand services install independently and use one reviewed source snapshot."""
from pathlib import Path
import hashlib,json,os,subprocess,tarfile,tempfile,unittest
ROOT=Path(__file__).resolve().parents[2]
PACKAGES=ROOT/'distributions/RetroRunOS/packages'

class PlatformServicesPackageTests(unittest.TestCase):
    def fields(self,name):
        script='source "$1"; configure_package; printf "%s\\n%s\\n%s\\n%s\\n" "$PKG_VERSION" "$PKG_SHA256" "$PKG_DEPENDS_TARGET" "$PKG_CMAKE_SCRIPT"'
        return subprocess.check_output(['bash','-ec',script,'recipe',str(PACKAGES/name/'package.mk')],env=dict(os.environ,PKG_BUILD='/source'),text=True).splitlines()

    def test_backends_install_only_binary_licenses_and_catalog(self):
        for name in ('retrorun-library-service','retrorun-system-service'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                root=Path(temporary);source=root/'source';source.mkdir();build=root/'build';build.mkdir();install=root/'install'
                (source/'LICENSE').write_bytes(b'license');(build/name).write_bytes(b'backend fixture')
                if name=='retrorun-system-service':
                    license_file=source/'components/system-service/rcheevos-auth/LICENSE';license_file.parent.mkdir(parents=True);license_file.write_bytes(b'MIT license fixture')
                    archive_license=source/'components/system-service/licenses/libarchive-COPYING';archive_license.parent.mkdir(parents=True);archive_license.write_bytes(b'BSD fixture')
                    catalog=source/'resources/testsuite/test-roms.json';catalog.parent.mkdir(parents=True);catalog.write_text('{"version":1,"entries":[]}')
                result=subprocess.run(['bash','-ec','source "$1"; makeinstall_target','recipe',str(PACKAGES/name/'package.mk')],cwd=build,env=dict(os.environ,PKG_BUILD=str(source),INSTALL=str(install)),capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                files={p.relative_to(install).as_posix() for p in install.rglob('*') if p.is_file()}
                expected={'usr/bin/'+name,'usr/share/licenses/'+name+'/COPYING'}
                if name=='retrorun-system-service':expected.update({'usr/share/licenses/'+name+'/rcheevos-MIT','usr/share/licenses/'+name+'/libarchive-COPYING','usr/share/retrorun/test-roms.json'})
                self.assertEqual(files,expected)

    def test_platform_dependencies_stay_out_of_gui(self):
        for component in ('library-service','system-service','frontend-backend'):
            _,_,deps,entry=self.fields('retrorun-'+component)
            self.assertEqual(entry,f'/source/components/{component}/CMakeLists.txt')
            self.assertFalse(any(d.startswith('SDL') for d in deps.split()))
        self.assertTrue({'dbus','alsa-lib','curl'} <= set(self.fields('retrorun-system-service')[2].split()))
        gui=(PACKAGES/'retrorun-launcher/package.mk').read_text()
        for component in ('LIBRARY_SERVICE','SYSTEM_SERVICE'):self.assertIn(f'-DRETRORUN_BUILD_{component}=OFF',gui)
        for name in ('retrorun-library-service','retrorun-system-service'):
            self.assertIn(name,(PACKAGES/'retrorun-system/package.mk').read_text())

    def test_all_component_recipes_pin_a_complete_matching_snapshot(self):
        pins=[]
        for name in ('retrorun-launcher','retrorun-frontend-backend','retrorun-scraper','retrorun-core-manager','retrorun-library-service','retrorun-system-service','retrorun-manual-viewer'):
            script='source "$1"; printf "%s\\n%s\\n" "$PKG_VERSION" "$PKG_SHA256"'
            pins.append(subprocess.check_output(['bash','-ec',script,'recipe',str(PACKAGES/name/'package.mk')],text=True).splitlines())
        self.assertTrue(all(pin==pins[0] for pin in pins))
        version,digest=pins[0];archive=ROOT/f'distributions/RetroRunOS/sources/retrorun-components/retrorun-components-{version}.tar.xz'
        self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(),digest)
        prefix=f'retrorun-components-{version}/'
        with tarfile.open(archive) as tar:
            manifest=json.load(tar.extractfile(prefix+'SOURCE-MANIFEST.json'))
            self.assertIsInstance(manifest['working_tree_snapshot'],bool)
            self.assertRegex(manifest['base_commit'],r'^[0-9a-f]{40}$')
            if not manifest['working_tree_snapshot']:
                self.assertEqual(version,'1.0.0-rc.1-g'+manifest['base_commit'][:12])
            for file,sha in manifest['files'].items():
                self.assertEqual(hashlib.sha256(tar.extractfile(prefix+file).read()).hexdigest(),sha,file)
            for component in ('library-service','system-service','frontend-backend'):
                self.assertIn('components/'+component+'/CMakeLists.txt',manifest['files'])
