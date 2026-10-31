"""The launcher must not start before an interrupted backup restore is recovered."""
import pathlib,subprocess,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
PACKAGE=ROOT/'distributions/RetroRunOS/packages/retrorun-system'
class BackupRecoveryTests(unittest.TestCase):
 def test_recovery_is_guarded_and_failure_blocks_launcher(self):
  with tempfile.TemporaryDirectory() as temporary:
   root=pathlib.Path(temporary);journal=root/'.config/retrorun-backup/restore-journal.xml';journal.parent.mkdir(parents=True)
   worker=root/'worker';calls=root/'calls'
   worker.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "'+str(calls)+'"\nexit 7\n');worker.chmod(0o700)
   script=root/'restore-ready';script.write_text((PACKAGE/'sources/restore-ready').read_text().replace('/usr/bin/retrorun-system-service',str(worker)).replace('/storage',str(root)))
   self.assertEqual(subprocess.run(['sh',str(script)]).returncode,0);self.assertFalse(calls.exists())
   journal.write_text('fixture')
   self.assertEqual(subprocess.run(['sh',str(script)]).returncode,7)
   arguments=calls.read_text().splitlines();self.assertIn('backup-recover',arguments);self.assertIn(str(root/'roms'),arguments)
   unit=(PACKAGE/'system.d/retrorun-launcher.service').read_text()
   self.assertLess(unit.index('ExecStartPre=/usr/lib/retrorun-os/restore-ready'),unit.index('ExecStart=/usr/bin/retrorun-launcher'))
 def test_package_retains_hook_and_sftp_identity_utility(self):
  self.assertIn('games-ready restore-ready', (PACKAGE/'package.mk').read_text())
  openssh=(ROOT/'packages/network/openssh/package.mk').read_text()
  self.assertIn('if [ "${DISTRO}" != "RetroRunOS" ]; then\n    rm -rf ${INSTALL}/usr/bin/ssh-keyscan',openssh)
if __name__=='__main__':unittest.main()
