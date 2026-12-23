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

## GitHub firmware releases and OTA

The Firmware release workflow accepts a version such as `1.0.0-rc.2` when run
manually, or runs for a matching `v1.0.0-rc.2` tag. While the repository
is private it uses the trusted ARM64 runner labeled `retrorun-build`.
`RETRORUN_OS_SDK` and `RETRORUN_OS_SOURCE_CACHE` optionally point to a
local SDK and source cache on that runner. Before making the repository public,
unregister the VM runner. Public builds select GitHub-hosted ARM64 runners.
Validate dependencies, available disk space and build times on that runner
before publishing the first release.

The release workflow builds seven SD images. The RG351P profile also covers RG351M,
and RG353 covers RG353M/P/V. Each matrix job builds the SDK for its chip family
before building firmware, so a clean runner does not need a pre-seeded workspace.

| Image targets | Download | OTA manifest |
| --- | --- | --- |
| RG351P, RG351V, RG351MP | SD image and update TAR | Yes |
| RG353, RG503, RG552, RGARCD | SD image and update TAR | Yes, after installing the OTA-capable SD image |

The SD-only checks verify the board DTBs, boot configuration, volume identities
and partition layout. These images use a preformatted 2 GiB GAMES volume and
leave capacity beyond the image unallocated. Their TAR updates only KERNEL
and SYSTEM on the boot SD. The installer checks the board, all three mount
identities, and that the FAT DTBs match the destination firmware. A release
requiring different boot DTBs, SPL, U-Boot or extlinux needs a new SD image.
The RG552 native boot path must be tested on TF1 before public delivery; the earlier preview booted a different
kernel and bootloader combination.

After all seven jobs pass, the workflow creates a draft GitHub Release with the
images, update TARs, SHA256SUMS, and ota-manifest.json. Both OTA
channels use the Releases page. The production client reads public release
assets anonymously. Versions with -rc.N are GitHub prereleases.

On the console, open Tools → Updates. The stable channel is the default.
Enable the prerelease channel in the update screen to test release candidates.
Firmware downloads remain in a hidden folder on GAMES until installation is
confirmed. The installer extracts the payload to the system storage at boot.
A first OTA-capable image must be installed via the supported manual update
or fresh-install procedure.

To qualify OTA on RG35 while the source repository is private, boot the
client build and place a newer RG351MP release-candidate TAR in a lab feed
directory. Generate its metadata with:

```sh
python3 tools/create-retrorun-ota-manifest.py 1.0.0-rc.3 ./lab-feed --device RG351MP
python3 -m http.server 8765 --bind 127.0.0.1 --directory ./lab-feed
```

Open an SSH reverse tunnel from the lab host so the server is available on
console loopback, for example `ssh -NT -R 127.0.0.1:8765:127.0.0.1:8765 root@CONSOLE`.
As root on the console, write `8765` to `/run/retrorun-ota-test-port` and select
the prerelease channel. The test port setting expires on reboot. Recreate
it only when continuing the lab test. Stable mode uses GitHub.

Verify that deferring leaves a normal reboot unchanged, a cancelled network
connection can be resumed against a Range-capable server, and that
installation returns to the launcher on the offered version. Exercise both
insufficient-space cases and verify that ROMs, saves and settings survive.
Repeat on RG351P/M and RG351V before enabling a stable release.


## Release candidates

In **Actions → Firmware release → Run workflow**, enter an unused version such
as `1.0.2-rc.1` and select **all** or a single device profile. When verification
passes, Actions creates a prerelease draft with the relevant SD images and OTA
archives. Open the draft in **Releases** and publish it as a prerelease to make
the downloads public.

To test OTA, select **Updates → Channel: Prerelease** in RetroRun Launcher
and check for updates. The Stable channel skips prereleases. Use a fresh
candidate version for each draft, including single-device builds. Stable
releases require all device profiles in the manifest.
