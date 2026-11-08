# Second SD: historical AmberELEC comparison and integration plan

The 2026-10-27 priority-mount design below is historical. The current design is
[separate card browsing and read-only compatibility](power-and-game-storage.md).

Analysis and implementation date: 2026-10-27. Second-card support is implemented
in the OS startup hooks; physical two-card validation is still pending.

## Source evidence

AmberELEC checkout `36ab7f96fc7c8dd6a6eeeb79645880c5a204de98`,
`packages/sysutils/busybox/scripts/init`, `mount_games()` (unmodified locally):

- Mounts one games filesystem at `/storage/roms` before switching to systemd.
- Candidate order is exactly `mmcblk1p3`, `mmcblk1p1`, `mmcblk1`,
  `mmcblk0p3`. This gives the second controller priority in the intended
  RG351MP layout, with the boot-card games partition as fallback.
- Accepts exFAT or ext4, without a GAMES-label requirement. Whole-device
  filesystems are considered as well as partitioned cards.
- Skips normal games mounting while `.please_resize_me` exists.
- Unsupported candidate filesystems trigger shutdown. The loop breaks after
  invoking mount without checking success; this behavior should not be copied.
- There is no merged library across both cards in this path. One card replaces
  the other at the same mountpoint. This is boot-time selection, not evidence
  of safe hot removal or automatic data migration.
- `/roms` is a symlink to `/storage/roms`; paths used by applications stay stable.

## Current RetroRun OS

Inspected baseline `60e8ea95edd5e7fd1f47ee6fa67502ebb3da8844`:

- The initramfs selects the distro-specific `mount-games` hook when the new
  storage-layout marker exists; the inherited AmberELEC loop is bypassed.
- `mount-games` derives the boot disk from the actual `/storage` ext4 mount,
  checks `/flash` belongs to that disk, and accepts only its p3 exFAT filesystem
  with label GAMES. It already uses noatime/nodev/nosuid/noexec restrictions.
- `games-ready` independently enforces that same boot-card p3/exFAT identity.
  Merely changing mount priority would therefore leave setup/launcher blocked.
- `setup.sh` keeps ROMs and the bios/saves/screenshots directories on the
  selected games mount through existing symlinks. Device/account configuration
  stays on the system card. Switching cards changes the visible games and
  associated data; it does not migrate data automatically.
- First-boot resizing/formatting is scoped to the owned boot-card transaction.
  It must remain separate from second-card detection.

## Implemented minimal adaptation

Reuse the single mountpoint and boot-time priority model, inside the OS:

The implementation follows these rules:

1. Discover the boot card from mounted storage/flash as today. Identify the
   other SD card through sysfs device/type; do not assume controller numbers
   apply unchanged to every supported device or accidentally select eMMC.
2. For RG351MP, probe the second card using the inherited p3/p1/whole-device
   order, excluding boot/storage devices and invalid/symlink candidates.
   Accept exFAT and ext4; do not require relabeling an existing AmberELEC card.
3. When no second card exists, mount the existing boot-card GAMES partition.
   For a present but unsupported/unmountable card, expose an explicit recovery
   status rather than silently creating directories underneath a failed mount
   or silently saving to a different card. Preserve SSH recovery.
4. Share the selected-device validation with `games-ready`; require an actual
   successful supported mount before setup creates directories or starts the UI.
5. Keep all mounting, validation and status in OS startup/backend code. The
   launcher continues using `/roms` and needs no MMC-specific logic.
6. Do not format, resize, migrate or merge second-card contents automatically.
   Document power-off before insertion/removal. A desktop FAT32/NTFS card is not
   implicitly supported by this proposal.

The first boot may still prepare the owned internal GAMES partition before
selecting SD2. The resize hook must never receive a second-card device.
Existing card permissions and files must be preserved; ext4 needs separate
mount options rather than exFAT fmask/dmask options.

## Required validation before release

- No SD2: current GAMES fallback and first-boot resize remain unchanged.
- SD2 exFAT and ext4, partition p1/p3 and whole-device formats.
- Existing nonempty card, empty card, unsupported filesystem, mount failure,
  read-only card and absent card after a previous SD2 boot.
- ROM/BIOS/save/screenshot paths and stable launcher/File Manager boundaries.
- No writes beneath an absent mount, no device/account data migration, no
  automatic formatting or writes to boot/storage/eMMC candidates.
- Shutdown/reboot and powered-off card replacement; no hot-swap guarantee.

Verification: 16 sandboxed mount/selection/readiness tests cover the boot-card
fallback, p1/p3 priority, exFAT/ext4, whole-device format, swapped controller
numbers, eMMC exclusion, ambiguous cards, unsupported/empty cards, symlinks,
failed/read-only mounts and pending resize. Existing setup and first-boot tests
also pass. No physical second SD was mounted or modified.

The two startup consumers source the same `mount-games` policy; `games-ready`
checks that the selected device really is mounted read-write before allowing
provisioning or launcher startup. No new packages or launcher code are needed.

## RG351MP runtime validation (2026-10-27)

The unmodified candidate selected the currently mounted boot-card GAMES volume
and passed readiness on the real RG351MP. Only one physical SD was present.
A temporary test copy redirected secondary-card discovery and the games mount
into an isolated fixture: real kernel exFAT and ext4 mounts both passed write,
unmount, read-only remount and content readback, for p1 and whole-device layouts.
Readiness correctly rejected unmounted/read-only volumes. Only fresh 16 MiB
regular files were formatted and attached to loop devices; no physical card was
formatted, repartitioned or remounted. All temporary mounts/loops were removed.
This validates filesystem compatibility, not physical SD2 discovery or cold boot.
The permanent initramfs hook has not yet been deployed; physical two-card boot
validation remains required in the consolidated image.
