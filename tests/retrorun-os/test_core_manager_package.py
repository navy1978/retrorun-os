"""Independent backend packaging and exact-core catalog binding, no emulation."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
PACKAGE=ROOT/'distributions/RetroRunOS/packages/retrorun-core-manager/package.mk'
spec=importlib.util.spec_from_file_location('prepare_core_options',ROOT/'tools/prepare-retrorun-core-options.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class CoreManagerPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.image=self.root/'image';self.templates=self.root/'catalogs'
        self.templates.mkdir();self.core=self.image/'system/cores/fixture_libretro.so'
        self.core.parent.mkdir(parents=True);self.core.write_bytes(b'trusted core fixture')
        os.utime(self.core,ns=(1700000000123456789,1700000000123456789))
        data=b'<coreOptions core="fixture_libretro.so" bytes="1" modified="0"><option key="quality" default="fast"><value id="fast"/></option></coreOptions>'
        (self.templates/'fixture_libretro.so.xml').write_bytes(data)
        self.manifest={'version':1,'cores':{'fixture_libretro.so':{
            'core_sha256':hashlib.sha256(self.core.read_bytes()).hexdigest(),
            'catalog_sha256':hashlib.sha256(data).hexdigest(),'options':1}}}
        (self.templates/'manifest.json').write_text(json.dumps(self.manifest))

    def test_exact_binary_rebound_for_squashfs_without_modifying_core(self):
        before=self.core.stat()
        self.assertEqual(module.prepare(self.image,self.templates),1)
        catalog=self.image/'usr/share/retrorun-core-manager/core-options/fixture_libretro.so.xml'
        root=ET.parse(catalog).getroot()
        self.assertEqual(root.get('identity'),'bf1adf24655868ee')
        self.assertEqual(root.get('bytes'),str(before.st_size))
        self.assertEqual(root.get('modified'),'1700000000000000000')
        self.assertEqual(self.core.stat().st_mtime_ns,before.st_mtime_ns)
        data=catalog.read_bytes();module.prepare(self.image,self.templates)
        self.assertEqual(catalog.read_bytes(),data)

    def test_changed_core_fails_before_replacing_any_catalog(self):
        module.prepare(self.image,self.templates)
        output=self.image/'usr/share/retrorun-core-manager/core-options/fixture_libretro.so.xml'
        before=output.read_bytes();self.core.write_bytes(b'new unaudited core')
        with self.assertRaisesRegex(ValueError,'Core changed'):
            module.prepare(self.image,self.templates)
        self.assertEqual(output.read_bytes(),before)

    def test_rebuilt_core_does_not_receive_its_stale_catalog(self):
        module.prepare(self.image,self.templates)
        self.core.write_bytes(b'new unaudited core')
        self.assertEqual(module.prepare(self.image,self.templates,omit_unaudited=True),0)
        installed=self.image/'usr/share/retrorun-core-manager'
        self.assertFalse((installed/'core-options/fixture_libretro.so.xml').exists())
        entry=json.loads((installed/'manifest.json').read_text())['cores'][self.core.name]
        self.assertEqual(entry,{'core_sha256':hashlib.sha256(self.core.read_bytes()).hexdigest(),
                                'catalog_available':False})

    def test_device_specific_audit_requires_matching_target(self):
        self.core.write_bytes(b'device build')
        digest=hashlib.sha256(self.core.read_bytes()).hexdigest()
        self.manifest['cores']['fixture_libretro.so']['device_sha256']={'RG351V':digest}
        (self.templates/'manifest.json').write_text(json.dumps(self.manifest))
        with self.assertRaisesRegex(ValueError,'Core changed'):
            module.prepare(self.image,self.templates,'RG351MP')
        self.assertEqual(module.prepare(self.image,self.templates,'RG351V'),1)
        manifest=self.image/'usr/share/retrorun-core-manager/manifest.json'
        self.assertEqual(json.loads(manifest.read_text())['cores']['fixture_libretro.so']['core_sha256'],digest)

    def test_changed_catalog_and_unmapped_core_fail_closed(self):
        catalog=self.templates/'fixture_libretro.so.xml';before=catalog.read_bytes()
        catalog.write_bytes(b'not audited')
        with self.assertRaisesRegex(ValueError,'checksum'):
            module.prepare(self.image,self.templates)
        catalog.write_bytes(before)
        (self.core.parent/'unmapped.so').write_bytes(b'unknown')
        with self.assertRaisesRegex(ValueError,'allowlist'):
            module.prepare(self.image,self.templates)

    def test_independent_recipe_installs_only_backend_and_license(self):
        source=self.root/'source';build=self.root/'build';install=self.root/'install'
        source.mkdir();build.mkdir();(source/'LICENSE').write_bytes(b'GPL fixture')
        (build/'retrorun-core-manager').write_bytes(b'backend fixture')
        script='source "$1"; configure_package; printf "%s\\n%s\\n" "$PKG_DEPENDS_TARGET" "$PKG_CMAKE_SCRIPT"; makeinstall_target'
        result=subprocess.run(['bash','-ec',script,'test',str(PACKAGE)],cwd=build,
            env=dict(os.environ,PKG_BUILD=str(source),INSTALL=str(install)),capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        deps,entry=result.stdout.splitlines()
        self.assertEqual(deps,'toolchain pugixml')
        self.assertEqual(entry,str(source/'components/core-manager/CMakeLists.txt'))
        files={str(p.relative_to(install)) for p in install.rglob('*') if p.is_file()}
        self.assertEqual(files,{'usr/bin/retrorun-core-manager','usr/share/licenses/retrorun-core-manager/COPYING'})
        gui=(ROOT/'distributions/RetroRunOS/packages/retrorun-launcher/package.mk').read_text()
        self.assertIn('-DRETRORUN_BUILD_CORE_MANAGER=OFF',gui)
