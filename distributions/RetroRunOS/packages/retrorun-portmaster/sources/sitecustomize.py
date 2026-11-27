# SPDX-License-Identifier: MIT
# Loaded outside the writable manager so upstream updates retain the adapter.
from os import environ

from harbourmaster.platform import HM_PLATFORMS
from harbourmaster.platform.base import PlatformBase
class PlatformRetroRunOS(PlatformBase):
    ES_NAME = None  # The session supervisor restores the launcher after exit.
    def gamelist_file(self):
        return self.hm.ports_dir / 'gamelist.xml'
HM_PLATFORMS['retrorunos'] = PlatformRetroRunOS


def clear_loading_after_first_frame():
    import subprocess
    from sdl2.ext import Renderer

    present = Renderer.present

    def present_and_clear(renderer, *args, **kwargs):
        result = present(renderer, *args, **kwargs)
        Renderer.present = present
        try:
            # KMS restores fbdev on exit. Clear the startup pixels while SDL
            # owns the display so they cannot reappear during its teardown.
            subprocess.run(
                ["/usr/lib/retrorun-os/retrorun-firstboot", "--loading", ""],
                check=False, timeout=1,
            )
        except (OSError, subprocess.TimeoutExpired):
            pass
        return result

    Renderer.present = present_and_clear


if environ.get("RETRORUN_PM_CLEAR_LOADING") == "1":
    clear_loading_after_first_frame()
