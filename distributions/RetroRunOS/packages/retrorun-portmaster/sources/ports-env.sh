# SPDX-License-Identifier: MIT
# Sourced after upstream control.txt, also by installed port scripts.
if [ -n "${RETRORUN_PORTS_ROOT:-}" ]; then
  case "$RETRORUN_PORTS_ROOT" in /*/ports) directory="${RETRORUN_PORTS_ROOT%/ports}"; export directory="${directory#/}";; esac
fi
export CFW_NAME=RetroRunOS
export controlfolder=${RETRORUN_PM_HOME:-/storage/roms/ports/PortMaster}

# Upstream's single-ADC probe can mistake the ARC-D for another handheld.
if grep -qx 'DEVICE_NAME=RGARCD' /usr/share/retrorun-os/device.env; then
  get_controls() {
    export DEVICE=1900d6324b4800002c0a000000010000
    export param_device=rg_arc
    export HOTKEY=guide ANALOGSTICKS=0 LOWRES=N
    local database=/storage/.config/SDL-GameControllerDB/gamecontrollerdb.txt
    local launcher_database=/usr/config/SDL-GameControllerDB/gamecontrollerdb.txt
    local launcher_mapping
    launcher_mapping=$(grep -m1 "^$DEVICE," "$launcher_database")
    if ! sdl_controllerconfig=$(grep -m1 "^$DEVICE," "$database" 2>/dev/null) ||
       [ "$sdl_controllerconfig" = "$launcher_mapping" ]; then
      database="${RETRORUN_PM_INTEGRATION:-/usr/lib/retrorun-portmaster}/arc-gamecontrollerdb.txt"
      sdl_controllerconfig=$(grep -m1 "^$DEVICE," "$database") || return 1
    fi
    export SDL_GAMECONTROLLERCONFIG_FILE="$database"
    export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"
  }
  get_controls
fi

# The LÖVE runtime adds its own directory but also uses PortMaster's shared
# architecture-specific libraries, such as libtheoradec.
if [ "${RETRORUN_NATIVE_PORT:-}" = 1 ]; then
  case "${DEVICE_ARCH:-}" in
    aarch64|armhf|x86_64)
      shared_libs="$controlfolder/libs.$DEVICE_ARCH"
      if [ -d "$shared_libs" ]; then
        case ":${LD_LIBRARY_PATH:-}:" in
          *":$shared_libs:"*) ;;
          *) export LD_LIBRARY_PATH="${LD_LIBRARY_PATH:+$LD_LIBRARY_PATH:}$shared_libs" ;;
        esac
      fi
      unset shared_libs
      ;;
  esac
fi

# Native ports commonly end with "game; pm_finish". Keep the result of
# the game while letting PortMaster perform its normal cleanup.
if [ "${RETRORUN_NATIVE_PORT:-}" = 1 ] && retrorun_finish_definition=$(declare -f pm_finish); then
  case "$retrorun_finish_definition" in
    *retrorun_upstream_pm_finish*) ;;
    *)
      # Clone the loaded Bash function under a private name before wrapping it.
      eval "retrorun_upstream_pm_finish${retrorun_finish_definition#pm_finish}"
      pm_finish() {
        local port_status=$?
        retrorun_upstream_pm_finish "$@" || :
        return "$port_status"
      }
      ;;
  esac
  unset retrorun_finish_definition
fi
