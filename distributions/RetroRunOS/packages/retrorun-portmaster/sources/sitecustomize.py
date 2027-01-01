# SPDX-License-Identifier: MIT
# Loaded outside the writable manager so upstream updates retain the adapter.
from os import environ
from pathlib import Path

from harbourmaster.platform import HM_PLATFORMS
from harbourmaster.platform.base import PlatformBase
class PlatformRetroRunOS(PlatformBase):
    ES_NAME = None  # The session supervisor restores the launcher after exit.
    def gamelist_file(self):
        return self.hm.ports_dir / 'gamelist.xml'
HM_PLATFORMS['retrorunos'] = PlatformRetroRunOS


def register_firmware_support():
    # Keep the actual firmware name for platform selection, caches and ports.
    # Older manager versions do not have this startup compatibility table.
    try:
        from pugwash.scenes.startup import FULL_SUPPORT
    except ImportError:
        return
    if isinstance(FULL_SUPPORT, set):
        FULL_SUPPORT.add('retrorunos')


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


def filter_rg351v_left_y():
    try:
        model = Path("/proc/device-tree/model").read_bytes().rstrip(b"\0")
    except OSError:
        return
    if model != b"Anbernic RG351V":
        return

    import sdl2
    import sdl2.ext

    get_events = sdl2.ext.get_events

    def get_calibrated_events(*args, **kwargs):
        events = get_events(*args, **kwargs)
        for event in events:
            if event.type != sdl2.SDL_CONTROLLERAXISMOTION:
                continue
            axis = event.caxis
            # The internal pad can report a resting Y around +8000. Pugwash
            # treats values outside +/-4096 as a held navigation direction.
            if axis.axis != sdl2.SDL_CONTROLLER_AXIS_LEFTY or abs(axis.value) >= 12000:
                continue
            controller = sdl2.SDL_GameControllerFromInstanceID(axis.which)
            if (controller and sdl2.SDL_GameControllerGetVendor(controller) == 0x1209
                    and sdl2.SDL_GameControllerGetProduct(controller) == 0x3100):
                axis.value = 0
        return events

    sdl2.ext.get_events = get_calibrated_events


if environ.get("RETRORUN_PM_CLEAR_LOADING") == "1":
    register_firmware_support()
    clear_loading_after_first_frame()
    filter_rg351v_left_y()
