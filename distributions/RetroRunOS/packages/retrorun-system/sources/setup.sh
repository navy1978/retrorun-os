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
# Extend core defaults only; user runtime/device/account values stay untouched.
if [ -f /usr/config/retrorun/retrorun.cfg ] && [ -f /storage/.config/retrorun/retrorun.cfg ] &&
   [ ! -L /storage/.config/retrorun/retrorun.cfg ]; then
  /usr/lib/retrorun-os/merge-core-defaults /usr/config/retrorun/retrorun.cfg /storage/.config/retrorun/retrorun.cfg
fi
# Extend only known factory defaults, preserving custom profiles and core paths.
if [ ! -e /storage/.config/retrorun-launcher/.system-profiles-v4 ] &&
   [ -f /storage/.config/retrorun-launcher/es_systems.cfg ]; then
  /usr/bin/retrorun-library-service --operation upgrade-systems \
    --systems /usr/config/retrorun-launcher/es_systems.cfg \
    --config /storage/.config/retrorun-launcher/es_systems.cfg \
    --baseline /usr/share/retrorun-os/system-profile-baseline.xml
  touch /storage/.config/retrorun-launcher/.system-profiles-v4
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
  report 95 "Preparing game folders" "Creating only supported system folders"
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
report 100 "Setup complete" "Starting RetroRun Launcher"
rm -f /storage/.retrorun-firstboot-pending
