# Release validation

RetroRun OS is an independently maintained AmberELEC-derived distribution.
The initial release target is RG351MP; standalone RetroRun support for another
handheld does not establish OS image support for it.

## Build and artifact checks

- Keep the reviewed OS source revision/manifest, SDK identity and component
  archive hashes with the build. Keep launcher, ABI 7 backend and worker pins
  coherent; preserve upstream licenses and package provenance.
- Run the OS checks: `python3 -m unittest discover -s tests/retrorun-os -q`.
  Record environment-dependent skips as well as passes.
- Validate both SYSTEM and initramfs ELF dependencies and the selected core,
  option-catalog and arcade DAT identities.
- Check the disk artifact itself, not just staging: KERNEL/SYSTEM, boot command
  line, embedded initramfs, image BUILD_ID and source hash must agree.
- Check gzip integrity and SHA-256 after transferring the image. Recheck the
  source manifest if anything changed before or during compilation.
- Ensure normal operation uses packaged binaries and libraries, with no
  development bind mounts, absolute SDK runtime paths or transient wrappers.

## Physical acceptance

1. Flash a backed-up or spare SD1 and boot without SD2. Verify first-start
   preparation, GAMES creation, reboot and the launcher.
2. First-start preparation is white/gray and does not briefly display the normal
   logo. Subsequent boots show the corner logo and diagnostic text without an
   initial VT cursor.
3. Check input, audio, Wi-Fi, settings persistence, game launch/return and a cold
   first MAME launch. Test the selected hardware/core combinations explicitly.
4. Check Media aspect changes, X EPG, Y aspect, SELECT+B statistics and normal
   hardware-decoded channels. One malformed channel timing case remains open;
   no universal stream compatibility or manual audio offset is a release default.
5. Exercise supported SD2 cases, update, backup and restore; preserve unrelated
   cards and existing user data. A successful clean install does not establish
   every upgrade/foreign-card path.

## Distribution review

Review component notices, redistribution terms, documentation and default access
policy before public delivery. No personal Wi-Fi settings, accounts, playlists,
private SSH keys, ROMs or proprietary BIOS assets belong in the image or source.
Developer public-key access in a test candidate must be deliberately resolved
for the public image. Record remaining limits rather than presenting an RC as
fully certified. Publishing repositories, release tags or assets is a separate,
explicit maintainer decision.
