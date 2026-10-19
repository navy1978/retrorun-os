# Desktop-readable storage preparation

## Verified status

The running alpha1 still has a boot FAT partition and a growing ext4 `/storage`
partition. It does **not** yet expose a desktop-readable GAMES partition.
No SD repartitioning or formatting was performed for this preparation.

The RG351MP kernel already enables `CONFIG_EXFAT_FS=y`. The OS profile now depends
on the existing `exfat` package, pinned to
`66747e2df0771b23ea30cbef3767f2b72488e914`. Its existing no-FUSE patch builds native
format/check tools only. Keep the inherited `EXFAT` switch disabled: enabling it
also pulls an overlapping exfatprogs suite. There is no new filesystem daemon,
FUSE process or kernel rebuild for this change.

The target package built with the existing RG351MP SDK. On the actual MP, its
formatter and read-only checker were exercised against a new 64 MiB regular file
under `/tmp` (RAM), attached to an unused loop device. Native kernel mounting,
creating 13 system directories, writing a filename/content with spaces and Unicode,
unmounting, checking, and mounting read-only all passed. The content survived;
all filesystem checks reported no errors. The temporary mount/file/loop association
were removed. The SD MBR was compared before/after and remained unchanged.
This establishes driver/tool compatibility on this kernel, not desktop acceptance,
large-volume performance, crash recovery or a completed image layout.

## Next image integration

Keep POSIX configuration, SSH permissions, caches and executable core overrides
on a private ext4 partition. Put ROMs and artwork on exFAT GAMES, using the existing
`/storage/roms/<system>` API and the generated reviewed `systems.list`. Decide and
document the placement of BIOS, saves and states as part of the layout so they
cannot accidentally fill a small internal partition. Do not move user data merely
because a newer factory configuration exists.

The existing `fs-resize` grows partition 2 to the end of the card. It must be
replaced together with image geometry and initramfs mounting, before claiming
GAMES support. The old outside-tree storage experiment is incomplete.

Required first-boot and recovery checks:

- Act only on a fresh-image marker and the verified boot card/expected geometry;
  never select a device by label alone or format TF2 opportunistically.
- Preserve the bootloader area and partitions 1/2. Reject unexpected partitions,
  mismatched sector sizes and unsupported card capacities before writing.
- Handle interruption between partition creation, kernel discovery, formatting
  and marker removal. Preserve any already-created valid user filesystem;
  never retry by blindly formatting a nonempty partition.
- Mount the expected GAMES filesystem before ROM-directory provisioning. A mount
  failure must remain diagnosable over SSH and must not silently create a second
  hidden ROM collection beneath an unmounted directory.
- Test first boot, repeat boot, malformed markers, existing-data refusal and
  interrupted phases against disposable image files before SD deployment.
- Finally validate Windows/macOS/Linux access, large filenames/files and clean
  eject on the same candidate image. exFAT alone does not provide POSIX permissions
  or power-loss guarantees.

No formatter, partition editor or collection scan is needed on normal boots.
The desktop-readable partition remains pending until these steps are implemented
and verified in a new complete image.
