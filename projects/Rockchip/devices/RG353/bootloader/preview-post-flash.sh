# Sourced by the initramfs after mounting the RG353 preview boot partition.
UPDATE_DISABLED=yes

mount_games() {
  local games_helper=/sysroot/usr/lib/retrorun-os/mount-games
  # Repair the empty password cache left by the original SD preview.
  local shadow=/storage/.cache/shadow
  local factory=/sysroot/usr/cache/shadow
  if /usr/bin/busybox mountpoint -q /storage && [ ! -L "$shadow" ] &&
      { [ ! -e "$shadow" ] || { [ -f "$shadow" ] && [ ! -s "$shadow" ]; }; } &&
      [ -s "$factory" ]; then
    (
      umask 077
      mkdir -p /storage/.cache || exit 1
      local staging
      staging=$(mktemp /storage/.cache/.shadow-rg353.XXXXXX) || exit 1
      if cat "$factory" > "$staging" && chmod 000 "$staging" &&
          mv -f "$staging" "$shadow"; then
        exit 0
      fi
      rm -f "$staging"
      exit 1
    ) || progress "Could not restore the SSH password cache"
  fi
  if [ -r "$games_helper" ]; then
    RETRORUN_SYSTEM_ROOT=/sysroot
    . "$games_helper"
    if mount_retrorun_games; then
      return 0
    fi
  fi
  progress "GAMES unavailable; SSH recovery remains available"
}
