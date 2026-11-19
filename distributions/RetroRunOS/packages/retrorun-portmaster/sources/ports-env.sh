# SPDX-License-Identifier: MIT
# Sourced after upstream control.txt, also by installed port scripts.
if [ -n "${RETRORUN_PORTS_ROOT:-}" ]; then
  case "$RETRORUN_PORTS_ROOT" in /*/ports) directory="${RETRORUN_PORTS_ROOT%/ports}"; export directory="${directory#/}";; esac
fi
export CFW_NAME=RetroRunOS
export controlfolder=${RETRORUN_PM_HOME:-/storage/roms/ports/PortMaster}
