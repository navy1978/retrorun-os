# SPDX-License-Identifier: GPL-2.0-or-later
# ARC-D TF1 preview. The board DTB excludes eMMC and TF2.
UPDATE_DISABLED=yes
check_update() { :; }

draw_arc_boot() {
  local mode=--boot
  if grep -qw 'retrorun.bootlog=1' /proc/cmdline; then
    mode=--boot-log
    {
      dmesg 2>/dev/null | tail -n 5
      printf '%s\n' "$2"
    } > /dev/.retrorun-boot-log
  fi
  /sysroot/usr/lib/retrorun-os/retrorun-firstboot --root /sysroot "$mode" "$1" "$2" >/dev/null 2>&1 || :
}

draw_normal_boot() {
  [ -e /dev/.retrorun-normal-boot ] || return 0
  if [ "$1" = 85 ]; then
    local entry
    for entry in dev flash proc run storage sys tmp var; do
      if [ ! -d "/sysroot/$entry" ]; then
        draw_arc_boot 85 "SYSTEM is missing /$entry"
        echo "RetroRunOS: SYSTEM is missing /$entry" >&2
        while :; do sleep 60; done
      fi
    done
  fi
  draw_arc_boot "$1" "$2"
}

load_splash() {
  draw_arc_boot 35 "Preparing game storage..."
}

mount_games() {
  RETRORUN_SYSTEM_ROOT=/sysroot
  . /sysroot/usr/lib/retrorun-os/mount-games
  if mount_retrorun_games; then
    : > /dev/.retrorun-normal-boot
    return 0
  fi
  progress "GAMES unavailable; SSH recovery remains available"
}
