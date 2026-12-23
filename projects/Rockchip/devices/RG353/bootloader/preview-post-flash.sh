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
      enable_rg353_preview_update
      return 0
    fi
  fi
  progress "GAMES unavailable; SSH recovery remains available"
}

# Only accept the RG353 preview TAR from the SD's GAMES update inbox.
find_games_update() {
  local candidate= archive
  [ "$#" -eq 0 ] || return 1
  [ "${GAMES_UPDATE_TARGET:-}" = RG353 ] || return 1
  [ -d /storage/roms/update ] && [ ! -L /storage/roms/update ] || return 1
  for archive in /storage/roms/update/RetroRunOS-RG353.aarch64-*-sd-preview-r[0-9]*.tar; do
    [ -f "$archive" ] && [ ! -L "$archive" ] || continue
    case "${archive##*/}" in *[!a-zA-Z0-9._-]*) continue;; esac
    [ -z "$candidate" ] || return 1
    candidate=$archive
  done
  [ -n "$candidate" ] || return 1
  printf '%s\n' "$candidate"
}

enable_rg353_preview_update() {
  case "$DEVICE" in 'Anbernic RG353M'|'Anbernic RG353P'|'Anbernic RG353V') ;; *) return 0;; esac
  case "${rr_disk:-}" in /dev/mmcblk[0-9]) ;; *) return 0;; esac
  [ "${rr_flash:-}" = "${rr_disk}p3" ] && [ "${rr_storage:-}" = "${rr_disk}p4" ] &&
    [ "${rr_games:-}" = "${rr_disk}p5" ] || return 0
  [ "$(cat "/sys/class/block/${rr_disk##*/}/device/type" 2>/dev/null)" = SD ] || return 0
  grep -Fqx 'target=RG353' /sysroot/usr/share/retrorun-os/image-info || return 0
  GAMES_UPDATE_TARGET=RG353
  find_games_update >/dev/null || return 0
  local stage=/storage/.update-rg353-preview
  [ ! -L "$stage" ] || return 0
  mkdir -p "$stage" || return 0
  # The existing initramfs handles extraction, MD5, progress and SD writes.
  for entry in "$stage"/* "$stage"/.[!.]* "$stage"/..?*; do
    [ ! -e "$entry" ] && [ ! -L "$entry" ] || return 0
  done
  UPDATE_ROOT=$stage
  UPDATE_DIR=$stage
  UPDATE_DISABLED=no
}
