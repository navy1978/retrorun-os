"""Exercise packaging of the native logind policy without invoking power actions."""
from pathlib import Path
import configparser, os, subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[2]
PACKAGE=ROOT/'distributions/RetroRunOS/packages/retrorun-system'

class PowerPolicyTests(unittest.TestCase):
    def test_installed_native_short_and_long_actions(self):
        with tempfile.TemporaryDirectory() as temporary:
            image=Path(temporary)
            subprocess.run(['bash','-ec','source "$1"; install_power_policy','recipe',str(PACKAGE/'package.mk')],env=dict(os.environ,INSTALL=str(image),PKG_DIR=str(PACKAGE)),check=True)
            login=configparser.ConfigParser();login.read(image/'usr/lib/systemd/logind.conf.d/60-retrorun-power.conf')
            self.assertEqual(login['Login']['HandlePowerKey'],'suspend')
            self.assertEqual(login['Login']['HandlePowerKeyLongPress'],'poweroff')
            self.assertEqual(login['Login']['PowerKeyIgnoreInhibited'],'no')
            sleep=configparser.ConfigParser();sleep.read(image/'usr/lib/systemd/sleep.conf.d/60-retrorun-suspend.conf')
            self.assertEqual(sleep['Sleep']['SuspendState'],'mem')
            self.assertEqual(sleep['Sleep']['AllowSuspend'],'yes')
            for option in ('AllowHibernation','AllowHybridSleep','AllowSuspendThenHibernate'):
                self.assertEqual(sleep['Sleep'][option],'no')
            self.assertEqual(len([f for f in image.rglob('*') if f.is_file()]),2)

if __name__=='__main__':unittest.main()
