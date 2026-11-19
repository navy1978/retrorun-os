# SPDX-License-Identifier: MIT
# Loaded outside the writable manager so upstream updates retain the adapter.
from harbourmaster.platform import HM_PLATFORMS
from harbourmaster.platform.base import PlatformBase
class PlatformRetroRunOS(PlatformBase):
    ES_NAME = None  # The session supervisor restores the launcher after exit.
    def gamelist_file(self):
        return self.hm.ports_dir / 'gamelist.xml'
HM_PLATFORMS['retrorunos'] = PlatformRetroRunOS
