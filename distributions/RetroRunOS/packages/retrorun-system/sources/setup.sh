#!/bin/sh
set -eu
report() {
  [ -e /storage/.retrorun-firstboot-pending ] || return 0
  /usr/lib/retrorun-os/retrorun-firstboot "$@" || :
}
trap 'code=$?; if [ "$code" -ne 0 ]; then
  report 0 "Setup stopped" "Game folder setup failed. SSH recovery is available."
fi' 0
mkdir -p /storage/.config /storage/.cache /storage/roms /storage/cores /storage/.ssh
mkdir -p /storage/.config/rclone
chmod 700 /storage/.config/rclone
for name in retrorun-launcher retrorun retrorun-os SDL-GameControllerDB; do
  mkdir -p "/storage/.config/$name"
  for file in "/usr/config/$name/"*; do
    [ -f "$file" ] || continue
    [ -e "/storage/.config/$name/${file##*/}" ] || cp "$file" "/storage/.config/$name/"
  done
done
# A firmware update may change the factory emulator for a device.
# Replace an exact factory copy and preserve edited system configurations.
systems_config=/storage/.config/retrorun-launcher/es_systems.cfg
previous_default=/usr/share/retrorun-os/previous-dreamcast-default.sha256
if [ ! -f "$previous_default" ]; then
  previous_default=/usr/share/retrorun-os/previous-psp-default.sha256
fi
if [ -f "$previous_default" ] && [ -f "$systems_config" ] && [ ! -L "$systems_config" ] &&
   [ "$(sha256sum "$systems_config" | cut -d ' ' -f 1)" = "$(cat "$previous_default")" ]; then
  staged=$(mktemp "$systems_config.factory.XXXXXX")
  if ! cat /usr/config/retrorun-launcher/es_systems.cfg > "$staged" ||
     ! mv -f "$staged" "$systems_config"; then
    rm -f "$staged"
    exit 1
  fi
fi
# Extend core defaults only; user runtime/device/account values stay untouched.
if [ -f /usr/config/retrorun/retrorun.cfg ] && [ -f /storage/.config/retrorun/retrorun.cfg ] &&
   [ ! -L /storage/.config/retrorun/retrorun.cfg ]; then
  /usr/lib/retrorun-os/merge-core-defaults /usr/config/retrorun/retrorun.cfg /storage/.config/retrorun/retrorun.cfg
fi
# RG353 is the image family. RetroRun FE needs the exact board model.
runtime_config=/storage/.config/retrorun/retrorun.cfg
if [ -r /proc/device-tree/model ] && [ -f "$runtime_config" ] && [ ! -L "$runtime_config" ]; then
  case "$(tr -d '\000' < /proc/device-tree/model)" in
    "Anbernic RG353M") runtime_model=RG353M ;;
    "Anbernic RG353P") runtime_model=RG353P ;;
    "Anbernic RG353V") runtime_model=RG353V ;;
    *) runtime_model= ;;
  esac
  if [ -n "$runtime_model" ] &&
     grep -Eq '^retrorun_device_name = RG353([MPV])?$' "$runtime_config" &&
     ! grep -Fxq "retrorun_device_name = $runtime_model" "$runtime_config"; then
    staged=$(mktemp "$runtime_config.model.XXXXXX")
    if ! sed -E "s/^retrorun_device_name = RG353([MPV])?$/retrorun_device_name = $runtime_model/" "$runtime_config" > "$staged" ||
       ! mv -f "$staged" "$runtime_config"; then
      rm -f "$staged"
      exit 1
    fi
  fi
fi
# Extend only known factory defaults, preserving custom profiles and core paths.
if [ ! -e /storage/.config/retrorun-launcher/.system-profiles-v5 ] &&
   [ -f /storage/.config/retrorun-launcher/es_systems.cfg ]; then
  /usr/bin/retrorun-library-service --operation upgrade-systems \
    --systems /usr/config/retrorun-launcher/es_systems.cfg \
    --config /storage/.config/retrorun-launcher/es_systems.cfg \
    --baseline /usr/share/retrorun-os/system-profile-baseline.xml
  touch /storage/.config/retrorun-launcher/.system-profiles-v5
fi

if [ ! -f /storage/.ssh/authorized_keys ]; then
  if [ -f /flash/ssh_authorized_keys ]; then
    cp /flash/ssh_authorized_keys /storage/.ssh/authorized_keys
  elif [ -f /usr/config/retrorun-os/authorized_keys ]; then
    cp /usr/config/retrorun-os/authorized_keys /storage/.ssh/authorized_keys
  fi
fi
chmod 700 /storage/.ssh
[ ! -f /storage/.ssh/authorized_keys ] || chmod 600 /storage/.ssh/authorized_keys

# Optional first-boot ConnMan provisioning from the desktop-accessible boot FAT.
if [ -f /flash/wifi.config ] && [ ! -e /storage/.cache/connman/wifi.config ]; then
  mkdir -p /storage/.cache/connman
  cp /flash/wifi.config /storage/.cache/connman/wifi.config
  chmod 600 /storage/.cache/connman/wifi.config
fi

# Keep account/network recovery working when a new GAMES mount is unavailable.
# Never populate a hidden ROM tree beneath a failed mount.
if [ -e /storage/.retrorun-storage-layout ] || [ -e /storage/.please_resize_me ]; then
  if ! /usr/lib/retrorun-os/games-ready; then
    report 0 "Setup stopped" "GAMES is unavailable. SSH recovery remains available."
    exit 0
  fi
  if [ -f /usr/share/retrorun-os/storage-browser ]; then
    . /usr/lib/retrorun-os/mount-games
    mount_retrorun_secondary
  fi
  report 95 "Preparing game folders" "Creating only supported system folders"
  for directory in update bgm; do
    if [ ! -e "/storage/roms/$directory" ] && [ ! -L "/storage/roms/$directory" ]; then
      mkdir -p "/storage/roms/$directory"
    fi
  done
  for name in bios saves screenshots; do
    if [ -L "/storage/$name" ]; then
      [ "$(readlink "/storage/$name")" = "roms/$name" ] || exit 1
    else
      [ ! -e "/storage/$name" ] || exit 1
      ln -s "roms/$name" "/storage/$name"
    fi
    mkdir -p "/storage/roms/$name"
  done
else
  mkdir -p /storage/bios /storage/saves /storage/screenshots
  # The RK3566 SD previews mount GAMES directly without the storage-layout marker.
  if grep -Eq '^target=(RG353|RG503)$' /usr/share/retrorun-os/image-info &&
     awk '$2 == "/storage/roms" && $4 ~ /(^|,)rw(,|$)/ { found=1 } END { exit !found }' /proc/mounts &&
     [ ! -e /storage/roms/update ] && [ ! -L /storage/roms/update ]; then
    mkdir -p /storage/roms/update
  fi
fi
set --
while IFS= read -r system; do
  case "$system" in ''|*[!a-z0-9_-]*) exit 1;; esac
  set -- "$@" "/storage/roms/$system" "/storage/saves/$system"
  [ "$system" != dreamcast ] || set -- "$@" /storage/bios/dc
done < /usr/share/retrorun-os/systems.list
[ "$#" -gt 0 ] || exit 1
mkdir -p "$@"
# User-imported utility bundles; no external scripts are shipped by the OS.
if [ ! -e /storage/roms/scripts ] && [ ! -L /storage/roms/scripts ]; then
  mkdir -p /storage/roms/scripts
fi
# Provision SD2 independently. BIOS remain shared on the always-present SD1.
if [ -f /usr/share/retrorun-os/storage-browser ] && /usr/lib/retrorun-os/games-ready --secondary; then
  . /usr/lib/retrorun-os/mount-games
  retrorun_select_games && retrorun_select_secondary && retrorun_secondary_root
  set -- "$rr_secondary_root/saves" "$rr_secondary_root/screenshots" "$rr_secondary_root/scripts" "$rr_secondary_root/bios"
  while IFS= read -r system; do
    case "$system" in ''|*[!a-z0-9_-]*) exit 1;; esac
    set -- "$@" "$rr_secondary_root/$system" "$rr_secondary_root/saves/$system"
    [ "$system" != dreamcast ] || set -- "$@" "$rr_secondary_root/bios/dc"
  done < /usr/share/retrorun-os/systems.list
  mkdir -p "$@"
fi
# First-install official compatibility databases; never overwrite user BIOS files.
if [ -d /storage/bios ] && [ -d /usr/share/retrorun-os/n64 ]; then
  [ -e /storage/bios/RiceVideoLinux.ini ] || cp /usr/share/retrorun-os/n64/RiceVideoLinux.ini /storage/bios/
  mkdir -p /storage/bios/Mupen64plus
  [ -e /storage/bios/Mupen64plus/mupen64plus.ini ] || cp /usr/share/retrorun-os/n64/mupen64plus.ini /storage/bios/Mupen64plus/
fi

report 100 "Setup complete" "Starting RetroRun Launcher"
rm -f /storage/.retrorun-firstboot-pending
