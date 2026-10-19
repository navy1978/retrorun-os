#!/bin/sh
set -eu
mkdir -p /storage/.config /storage/.cache /storage/roms /storage/cores /storage/saves /storage/bios /storage/screenshots /storage/.ssh
for name in retrorun-launcher retrorun retrorun-os SDL-GameControllerDB; do
  mkdir -p "/storage/.config/$name"
  for file in "/usr/config/$name/"*; do
    [ -f "$file" ] || continue
    [ -e "/storage/.config/$name/${file##*/}" ] || cp "$file" "/storage/.config/$name/"
  done
done
set --
while IFS= read -r system; do
  case "$system" in ''|*[!a-z0-9_-]*) exit 1;; esac
  set -- "$@" "/storage/roms/$system" "/storage/saves/$system"
  [ "$system" != dreamcast ] || set -- "$@" /storage/bios/dc
done < /usr/share/retrorun-os/systems.list
[ "$#" -gt 0 ] || exit 1
mkdir -p "$@"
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
