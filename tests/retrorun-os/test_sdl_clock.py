"""Device UI timers must not depend on user/NTP wall-clock adjustments."""
from pathlib import Path
import os,subprocess,unittest
ROOT=Path(__file__).resolve().parents[2]
class SdlClockTests(unittest.TestCase):
    def options(self,distro):
        script='source "$1"; pre_configure_target; printf "%s" "$PKG_CMAKE_OPTS_TARGET"'
        return subprocess.check_output(['bash','-ec',script,'recipe',str(ROOT/'packages/games/tools/SDL2/package.mk')],env=dict(os.environ,DISTRO=distro,DEVICE='RG351MP'),text=True).split()
    def test_retrorun_uses_monotonic_sdl_timers(self):
        choices=[flag for flag in self.options('RetroRunOS') if flag.startswith('-DSDL_CLOCK_GETTIME=')]
        self.assertEqual(choices[-1],'-DSDL_CLOCK_GETTIME=ON')
    def test_other_distribution_policy_is_preserved(self):
        choices=[flag for flag in self.options('AmberELEC') if flag.startswith('-DSDL_CLOCK_GETTIME=')]
        self.assertEqual(choices[-1],'-DSDL_CLOCK_GETTIME=OFF')
