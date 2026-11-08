# Power and two-card game storage

## Power button

The distribution uses systemd-logind 255's existing power-key duration handling:
short press/release requests suspend-to-RAM; a five-second hold requests normal
poweroff. The key has one owner, logind. No additional input daemon, timer thread,
SDL shortcut or polling loop is introduced. Suspend uses the kernel `mem` state;
blanking the launcher display for inactivity remains a separate feature.

RetroRun handles SIGTERM/SIGINT by publishing a signal-safe flag. The main loop
then follows its normal SRAM, optional savestate and core/audio/video cleanup.
Handlers perform no filesystem work. Existing automatic-savestate preferences
are unchanged. Suspend preserves the running session in RAM; shutdown does not
promise a resumable game unless the corresponding existing state option is used.

Short suspend/wake and long clean poweroff were accepted on the RG351MP launcher.
Software/GL game resume, extended sleep and battery consumption still need their
own physical checks. A stuck core can still delay cooperative shutdown.

## Browsing

The new storage-browser profile mounts the boot-card games partition as SD1 at
`/storage/roms`. SD2 gets a separate mount at `/storage/roms-sd2/<CID>`. CID is the
32-digit identity supplied by the SD controller; it prevents two interchangeable
cards with identical filenames sharing paths, session identity or cover/cache
keys. The old priority mount behavior remains only for legacy profiles without
the storage-browser marker. Do not enable the new launcher against a boot path
that still mounts unknown SD2 media read/write over SD1.

In Systems:

| Cards containing supported games | View |
| --- | --- |
| Both | SD1 / SD2 chooser with native red card illustrations |
| One | Systems on that card directly |
| Neither | Existing empty Systems view |

Back from a card's Systems list returns to the chooser. Favorites, activity and
search use the active game catalog. File Manager exposes both accepted card
roots, including cards without games. Media offers local browsing and merges
playlist entries from both cards, with their source shown. Scripts similarly
merges validated bundles and retains the exact source root when executing an
entry. Matching names are not treated as identical records.

Selection projects the original systems configuration into a private atomic
snapshot; it never rewrites ROM directories or the user's original systems
configuration. Switching requires other service/scrape work to finish. File
operations revalidate OS mount roots before accessing stale card paths. Discovery,
ROM-presence checks and configuration generation run on initialization, selection
or explicit refresh, not every frame. No full-library scrape/generation is added.

## BIOS

Settings → BIOS source is persistent: Auto, SD1 or SD2. Auto uses the selected
game card's BIOS folder. An explicit source is retained when missing; the normal
firmware checks report the problem instead of silently using another source.
Selecting a game card never asks for the BIOS source again. Nested ROM layouts
keep BIOS at the volume root, rather than accidentally using `roms/bios`.

## Foreign cards

Boot discovery supports exFAT, ext4, FAT/FAT32 and NTFS. NTFS uses the pinned
NTFS-3G 2022.10.3 mount driver with bundled FUSE; no NTFS repair/format tools are
installed. The existing kernel already supports FUSE. Games-volume labels
(GAMES/EASYROMS/ROMS/SHARE) take precedence across partition numbers. Known BOOT,
STORAGE and root-system partitions are excluded from automatic selection.
Multiple matching volumes require explicit selection rather than arbitrary
filesystem enumeration order.

Foreign cards are initially mounted read-only for inspection, without ext4
journal replay (`noload`) or NTFS recovery (`norecover`). Their contents are not
provisioned, repaired, moved or relabeled. The launcher asks before exposing an
external catalog in read-only mode; consent is remembered by card identity.
When necessary the user chooses the games partition and confirms read-only use.
Only a marker bound to the actual CID, written by explicit RetroRun preparation,
allows the normal writable-card mount path.

The initial reviewed layouts are AmberELEC and ArkOS games volumes, plus nested
`roms` layouts. A small reviewed alias list handles names such as genesis,
megacd, 32x, neocd and fbneo. Directory aliases cannot escape the card through
symlinks. This is not an importer for another distribution's OS configuration,
emulators, arbitrary shell scripts or savestate formats. Games still require a
compatible installed core and ROM format. Ambiguous, damaged or unsupported
filesystems are not automatically reformatted.

For read-only game cards, new SRAM/savestates use
`SD1/.retrorun/foreign/<CID>/saves/<system>`. Artwork caches remain in the normal
writable RetroRun cache. Scraping/clearing original metadata on the card is
blocked. Read-only playlist catalog edits use a private SD1 configuration overlay;
prepared playlist/EPG caches also live on SD1. Native writable cards keep their
own media catalog at `media/.retrorun/playlists.xml`. Existing primary-card media
registrations remain readable. A missing per-card prepared cache is rebuilt only
on an explicit open, never on every frame.

Reference layouts: [AmberELEC installation](https://amberelec.org/installation.html)
and [ArkOS FAQ](https://github.com/christianhaitian/arkos/wiki/Frequently-Asked-Questions---RGB30).
NTFS source: [upstream release](https://github.com/tuxera/ntfs-3g/releases/tag/2022.10.3).

## Preparing SD2

Tools → Scripts → Prepare SD2 inspects the secondary SD, displays device and
capacity, and requires explicit destructive confirmation. Apparently unformatted
media can receive an initial proposal; a missing filesystem signature alone is
not proof that a card is empty. Recognized foreign/unsupported filesystems or
nonblank unrecognized headers do not trigger automatic preparation. The probe
uses bounded signature/edge inspection rather than scanning an entire SD at boot.
No discovery or mount operation invokes a formatter.

Preparation creates one MBR partition, aligned at 1 MiB, and an exFAT filesystem,
then the installed systems' folders, BIOS, saves, screenshots, media and scripts.
It erases all partitions on the explicitly confirmed SD2. It never selects the
boot card or eMMC, accepts no device-path argument, checks CID/size/device numbers
again, rejects ambiguous or busy devices and uses exclusive block opens. Only
an owned read-only inspection mount may be unmounted, without force. The
existing platform writer lock coordinates File Manager/Backup with preparation;
logind shutdown/sleep inhibition protects the actual write interval.

The formatter currently supports 512-byte logical sectors and cards between
64 MiB and the MBR 32-bit sector limit. Partial failures are reported without
silently retrying or choosing another disk. Do not remove a card during use,
suspend or preparation. Hot-swap is not supported; change physical cards while
powered off. New card preparation does not copy games, saves or BIOS from SD1.

## Verification and release boundary

Focused fixtures cover separate roots, zero/one/two populated cards, consent,
BIOS persistence, aliases, mount loss, read-only catalog overlays and destructive
confirmation. Native preparation tests write MBR/exFAT only to disposable image
files; they do not substitute for a physical SD test. Test-only I/O mapping lives
in the test probe, with no production environment switches for block-device
fixtures. See the final task report for exact build/suite outcomes.

The boot mount policy, storage helper, NTFS driver, launcher and matching service
binaries must ship together. Do not use an old component snapshot when assembling
an image. No full OS image or source-pin consolidation is implied by compiling
these candidates. Foreign-card hardware validation must wait until the new boot
policy is installed; the earlier OS can write to SD2 before launcher startup.

## Factory image validation, 8 November 2026

The `factory-20261108-sd2fix` image was built from the reviewed launcher snapshot
`1.0.0-rc.1-s07fea55bfc31`, whose 1,354 source files exactly match launcher commit
`8b80fa0` on `build/factory-20261108`. The snapshot retains its original manifest
and checksum to preserve the tested image's provenance. All seven components
use the matching backend ABI 4. Runtime is pinned as documented in
[runtime input branch](runtime-input-branch.md).

An early-boot regression looked for the storage-browser marker in the
initramfs `/usr` instead of the installed system's `/sysroot/usr`. With an old
full OS card in slot 2, legacy selection could mount SD2 games over SD1; later
userspace readiness then rejected that mount. Early boot now supplies an
explicit system-root prefix; normal userspace keeps the unprefixed lookup.
The regression fixture fails with the old lookup and passes after correction.

A complete source rebuild also exposed previously pruned dynamic dependencies:
the initramfs metapackage and Plymouth Lite recipes. Both are restored, recorded
in the package closure and rebuilt. Kernel construction now explicitly fails
if initramfs installation fails. The generated kernel's embedded initramfs was
inspected to confirm the corrected system-root selection.

Validation: 132 OS tests, 12 skipped, no failures; system root checked 283
AArch64 ELF files and 23 cores; initramfs checked 30 ELF files. Image gzip and
SHA-256 checks passed. The user reported successful fresh first boot, reproduced
the old-card boot failure, confirmed removal of SD2 restored startup, then
accepted the corrected image on the device. This does not establish blank-card
formatting, every foreign filesystem, or suspend/resume behavior on hardware.
