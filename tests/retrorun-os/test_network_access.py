"""Exercise launcher network configuration without changing the host."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / 'distributions/RetroRunOS/packages/retrorun-system/sources/retrorun-network-access'


class NetworkAccessTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.config = self.root / 'config'
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        (self.root / 'run').mkdir()
        self.units = self.root / 'system'
        self.units.mkdir()
        self.helper = self.root / 'helper'
        source = HELPER.read_text().replace('/storage/.config', str(self.config))
        source = source.replace('/run/libreelec/', str(self.root / 'run') + '/')
        source = source.replace('/run/samba', str(self.root / 'run/samba'))
        source = source.replace('/usr/lib/systemd/system/', str(self.units) + '/')
        for executable in ('busybox', 'smbpasswd'):
            source = source.replace('/usr/bin/' + executable, str(self.bin / executable))
        self.helper.write_text(source)
        self.env = dict(os.environ, PATH=str(self.bin) + ':/usr/bin:/bin', TEST_ROOT=str(self.root))
        self.command('hostname', '''if [ "$#" = 0 ]; then cat "$TEST_ROOT/name"; else
printf '%s\\n' "$1" > "$TEST_ROOT/name"; fi''')
        self.command('systemctl', '''printf '%s\\n' "$*" >> "$TEST_ROOT/systemctl.log"
test ! -e "$TEST_ROOT/systemctl-fail"''')
        self.command('flock', 'test "$1" = -x')
        self.command('busybox', '''test "$*" = 'chpasswd -c sha512' && cat > "$TEST_ROOT/password-input"''')
        self.command('ip', 'printf "%s\\n" "2: wlan0 inet 192.168.1.12/24 scope global wlan0"')
        (self.root / 'name').write_text('retrorun\n')

    def command(self, name, shell):
        p = self.bin / name
        p.write_text('#!/bin/sh\n' + shell + '\n')
        p.chmod(0o755)

    def run_helper(self, *args, text='', success=True):
        result = subprocess.run(['sh', str(self.helper), *args], input=text,
                                env=self.env, text=True, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return ET.fromstring(result.stdout).attrib

    def test_hostname_validation_persistence_and_activation(self):
        self.assertIn('error', self.run_helper('hostname', '-bad.local', success=False))
        self.assertFalse((self.config / 'hostname').exists())
        values = self.run_helper('hostname', 'Living-Room')
        self.assertEqual(values['hostname'], 'living-room')
        self.assertEqual(values['address'], '192.168.1.12')
        self.assertEqual((self.config / 'hostname').read_text(), 'living-room\n')
        self.assertIn('localhost living-room', (self.root / 'run/hosts').read_text())

    def test_ssh_toggle_persists_and_failed_start_rolls_back(self):
        self.assertEqual(self.run_helper('ssh', 'false')['ssh'], 'false')
        flag = self.config / 'retrorun-ssh-disabled'
        self.assertTrue(flag.exists())
        (self.root / 'systemctl-fail').touch()
        self.assertIn('error', self.run_helper('ssh', 'true', success=False))
        self.assertTrue(flag.exists())
        (self.root / 'systemctl-fail').unlink()
        self.assertEqual(self.run_helper('ssh', 'true')['ssh'], 'true')
        self.assertFalse(flag.exists())

    def test_password_is_passed_as_data(self):
        self.assertIn('error', self.run_helper('ssh-password', text='short\n', success=False))
        self.assertFalse((self.root / 'password-input').exists())
        password = 'Example:! pass'
        reply = self.run_helper('ssh-password', text=password + '\n')
        self.assertNotIn(password, json.dumps(reply))
        self.assertEqual((self.root / 'password-input').read_text(), f'root:{password}\n')

    def test_discovery_is_optional_and_restart_follows_rename(self):
        self.assertEqual(self.run_helper('status')['discoveryAvailable'], 'false')
        self.assertIn('error', self.run_helper('discovery', 'true', success=False))
        (self.units / 'avahi-daemon.service').touch()
        self.assertEqual(self.run_helper('discovery', 'true')['discovery'], 'true')
        self.run_helper('hostname', 'office')
        self.assertIn('restart avahi-daemon.service', (self.root / 'systemctl.log').read_text())
        self.assertEqual(self.run_helper('discovery', 'false')['discovery'], 'false')


    def test_samba_requires_a_password_and_can_be_disabled(self):
        (self.units / 'retrorun-samba.service').touch()
        self.assertIn('error', self.run_helper('samba', 'true', success=False))
        self.assertFalse((self.config / 'retrorun-smb-enabled').exists())
        self.command('smbpasswd', """test "$*" = '-c /etc/samba/smb.conf -s -a games' || exit 1
IFS= read -r first
IFS= read -r second
[ "$first" = "$second" ] || exit 1
touch "$TEST_ROOT/config/retrorun-samba/private/passdb.tdb" """)
        self.run_helper('samba-password', text='Example Samba password\n')
        self.assertEqual(self.run_helper('samba', 'true')['samba'], 'true')
        self.assertEqual(self.run_helper('samba', 'false')['samba'], 'false')
