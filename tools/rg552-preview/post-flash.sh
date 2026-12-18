# Keep the known-good AmberELEC initramfs. This trial runs only from TF1.
check_update() { :; }
load_splash() {
  [ "$DEVICE" = "Anbernic RG552" ] || return 1
  fbset -g 1152 1920 1152 1920 32 >/dev/null 2>&1 || :
  if /sysroot/usr/lib/retrorun-os/retrorun-firstboot --root /sysroot --boot 35 "Preparing game storage..." >/dev/null 2>&1; then
    : > /dev/.retrorun-normal-boot
  fi
}
mount_games() {
  local sysdev bootdev sd
  [ "$DEVICE" = "Anbernic RG552" ] || return 1
  sysdev=$(awk '$2=="/storage" && $3=="ext4" {print $1; exit}' /proc/mounts)
  bootdev=$(awk '$2=="/flash" && $3=="vfat" {print $1; exit}' /proc/mounts)
  case "$sysdev" in /dev/mmcblk[0-9]p2) sd=${sysdev%p2};; *) return 1;; esac
  [ "$bootdev" = "${sd}p1" ] &&
    [ "$(cat "/sys/class/block/${sd##*/}/device/type" 2>/dev/null)" = SD ] &&
    [ -b "${sd}p3" ] || return 1
  mkdir -p /storage/roms
  mount -t exfat -o rw,noatime,nodev,nosuid,exec,gid=496,fmask=0002,dmask=0002 "${sd}p3" /storage/roms || return 1
  for directory in update media; do
    if [ ! -e "/storage/roms/$directory" ] && [ ! -L "/storage/roms/$directory" ]; then
      mkdir "/storage/roms/$directory" || printf 'Could not create GAMES/%s\n' "$directory" >&2
    fi
  done
  if [ -e /dev/.retrorun-normal-boot ]; then
    /sysroot/usr/lib/retrorun-os/retrorun-firstboot --root /sysroot --boot 85 "Preparing system services..." >/dev/null 2>&1 || :
  fi
}
