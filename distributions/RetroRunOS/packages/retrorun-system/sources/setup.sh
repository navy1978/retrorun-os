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
for system in gb gbc gba nes snes psx megadrive mastersystem gamegear segacd sega32x atari2600; do
  mkdir -p "/storage/roms/$system" "/storage/saves/$system"
done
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
