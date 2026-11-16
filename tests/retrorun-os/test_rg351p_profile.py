"""Board selection must retain MP defaults and produce a real P/M profile."""
from pathlib import Path
import os, subprocess, unittest
ROOT=Path(__file__).resolve().parents[2]
class Rg351pProfileTests(unittest.TestCase):
    def test_board_kernel_model_and_console(self):
        for device,model,rotation,dtb,uboot in [
            ('RG351P','Anbernic RG351P','3','rk3326-rg351p-linux.dtb','rg351p'),
            ('RG351MP','Anbernic RG351MP','0','rk3326-rg351mp-linux.dtb','rg351mp')]:
            script='source "$1"; source "$2"; printf "%s\\n" "$RETRORUN_EXPECTED_MODEL" "$EXTRA_CMDLINE" "$KERNEL_MAKE_EXTRACMD" "$UBOOT_SYSTEM"'
            output=subprocess.check_output(['bash','-ec',script,'test',str(ROOT/f'projects/Rockchip/devices/{device}/options'),str(ROOT/'distributions/RetroRunOS/device-options')],env=dict(os.environ,DEVICE=device,TARGET_ARCH='aarch64',DISTRO_DIR=str(ROOT/'distributions'),DISTRO='RetroRunOS'),text=True).splitlines()
            self.assertEqual(output[0],model)
            self.assertIn('fbcon=rotate:'+rotation,output[1]);self.assertIn('vt.global_cursor_default=0',output[1])
            self.assertEqual(output[2].strip(),'rockchip/'+dtb);self.assertEqual(output[3],uboot)
