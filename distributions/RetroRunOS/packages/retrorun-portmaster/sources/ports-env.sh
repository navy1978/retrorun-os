# SPDX-License-Identifier: MIT
# Sourced after upstream control.txt, also by installed port scripts.
if [ -n "${RETRORUN_PORTS_ROOT:-}" ]; then
  case "$RETRORUN_PORTS_ROOT" in /*/ports) directory="${RETRORUN_PORTS_ROOT%/ports}"; export directory="${directory#/}";; esac
fi
export CFW_NAME=RetroRunOS
export controlfolder=${RETRORUN_PM_HOME:-/storage/roms/ports/PortMaster}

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
