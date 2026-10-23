# RetroRun OS — RG351MP prototype

This private prototype reuses AmberELEC's build engine and RG351MP hardware
configuration to produce a separate, minimal RetroRun system. The inherited root
README describes the upstream project. Product direction is recorded in
[requirements](docs/retrorun-os/requirements.md). Track current work in the
[project checklist](docs/retrorun-os/checklist.md).

## Current image: alpha13

Alpha13 consolidates published launcher `e71715f`, the five independently packaged
GUI/backends, RetroRun 3.2.4 and hardware service 0.1.3. It includes the accepted
Settings/Internet organization, structured RAM/storage information, overflow
indicators, compact confirmations, state chooser/previews and account-based
RetroAchievements Activity. The source archive records the exact launcher commit
and per-file hashes; the native default theme remains launcher-owned.

The complete compatible-SDK image passed the 71 OS tests and offline validation
of 230 AArch64 ELFs, nine cores and all 13 system/catalog/launch-preparation paths.
Factory partitions, ext4, initramfs and disposable first-boot GAMES creation were
verified. This is not yet physical alpha13 boot/gameplay acceptance or a clean
SDK/toolchain reproducibility claim. Preserve user data before a fresh-card test.

The dated prototype descriptions below retain historical context; the
[checklist](docs/retrorun-os/checklist.md) describes current implemented features
and remaining work.

The selected image boots the independent SDL2 RetroRun Launcher directly. A game
replaces the UI with its small session helper, which waits for native RetroRun
and then restores the selection. systemd handles service crashes. No additional
resident watchdog, desktop or frontend is required.

The initial core allowlist contains Gambatte, Snes9x2010, mGBA, PCSX ReARMed,
Genesis Plus GX, PicoDrive, Stella, FCEUmm and the Flycast 2022 Low-End candidate. The runtime's
[documented tested families](https://github.com/navy1978/retrorun/blob/master/doc/RUNNING.md)
guide this subset; Gambatte also passed actual RG351MP launcher/runtime testing.
Inclusion does not mean every ROM/core/version combination is validated.
See [systems and provisioning](docs/retrorun-os/systems.md) for the reviewed
13-system subset, Dreamcast paths and actual validation scope.

The read-only root image contains programs and /system/cores. /storage holds
configuration, raw ROMs, BIOS files, saves and optional core overrides. Matching
/storage/cores filenames take precedence. BIOS and ROM content are not shipped.
Compressed ROM archives are not advertised in the initial configuration.

## Build on Linux

The inherited full source path first bootstraps the generic RK3326 SDK. This
path is not validated by the initial donor-SDK image build. With the upstream
Linux build prerequisites installed:

```sh
DISTRO=RetroRunOS PROJECT=Rockchip DEVICE=RK3326 ARCH=aarch64 ./scripts/build toolchain
./tools/build-retrorun-os.sh
```

An explicit development mode copies an existing compatible AmberELEC SDK into
an isolated build directory, reusing host tools and compiler/libc runtimes while
rebuilding target packages, kernel and U-Boot:

```sh
RETRORUN_OS_SDK=/path/to/compatible/toolchain \
RETRORUN_OS_SOURCE_CACHE=/path/to/existing/sources \
RETRORUN_OS_SSH_KEY=/path/to/developer.pub \
./tools/build-retrorun-os.sh
```

The source cache is copied per package before use; donor sources/SDK are not
modified. SDK mode is a development shortcut and depends on the donor compiler
wrappers remaining usable. It is not a self-contained redistributable SDK or a
claim of clean-source reproducibility. The generated sdk-manifest records its
compiler/libc. Default concurrency is three packages with four jobs each.

The component source archive records its base launcher commit and SHA-256 in
each package recipe. Release exports are verified against that commit; reviewed
working-tree candidates instead include SOURCE-MANIFEST.json with every file hash
and an explicit snapshot flag, without claiming the changes are committed. The local source archive allows private builds without
embedding GitHub credentials. The runtime is pinned independently to its public
source commit.

Prototype SSH/SFTP accepts user `root` with the default password `retrorun`.
Public-key authentication remains supported: supply a public key while building,
or place ssh_authorized_keys on the FAT boot partition before first boot.
SFTP uses the existing OpenSSH service on port 22; ROMs are in `/storage/roms`.
Change the default password with `passwd` when needed; normal setup preserves
the password stored in writable storage. Wi-Fi uses ConnMan; there is not yet a
network settings UI. For first-boot connectivity, an optional `wifi.config` on the
boot FAT is copied once into ConnMan's writable configuration:

```ini
[service_home]
Type=wifi
Name=YOUR_SSID
Passphrase=YOUR_WIFI_PASSWORD
```

Keep that local provisioning file outside Git. The selected firmware supports the test MT7601U USB adapter.

## Prototype limitations and hardware checks

New images use fixed private ext4 storage plus desktop-readable exFAT GAMES.
First boot creates GAMES and automatically restarts, with a factory setup screen
showing device/image details and stages. Existing ext4 cards are not migrated.
Use a separate expendable test SD. Building does not flash a card or modify a
running console. Kernel/U-Boot changes require actual RG351MP boot validation.

The power button requests clean poweroff; suspend and automatic save-before-
shutdown are not enabled in this prototype.

Confirm display/controller, audio routing and hotkeys, Wi-Fi/SSH, poweroff, then
Game Boy/Tetris launch and Menu Quit return with selection restored. Check crash
recovery and a missing/invalid core without losing configuration. Verify stable
core fallback after removing an override. Measure cold boot, UI CPU/RAM, launch
and return against a matched AmberELEC baseline. No 8-second/60-FPS/50-MB target
is claimed achieved by this prototype. The current UI still needs idle rendering
optimization; theme/settings/scraper/updater/instant-play are future work.


## Validated prototype state

The alpha1 image booted on RG351MP and expanded its storage filesystem; Wi-Fi
and key-based SSH were verified. The maintainer accepted the updated launcher
layout, artwork/demo metadata, START options menu and volume-control candidate.
The menu offers launcher restart, system reboot and clean shutdown with explicit
confirmation. Launcher restart preserves the selected system/game. Long metadata
scrolls horizontally; the full-width description scrolls vertically. The hardware
helper watches input-device creation so volume keys appearing late during boot
are included without periodic filesystem scans.

Launcher tests passed 5/5 on macOS and native Linux ARM64; target packages built
against the prototype SDK, and the deployed target loader resolved dependencies.
The UI/hardware update was tested using persistent writable-storage service
overrides, without replacing the original alpha1 SYSTEM image. Remove those test
overrides when switching to a newly built base containing these packages.

Alpha4 replaces the inherited Python entropy scripts with systemd's native
one-shot random-seed service, persisting its private seed on internal ext4.
It also supplies the profile device name before RetroRun starts and includes the
small BusyBox grep applet used by its hardware queries. No resident monitor or
Python runtime is added. Modern systemd/legacy kernel compatibility warnings
still need targeted review on the rebuilt image.

Desktop-readable storage status and the remaining first-boot work are recorded in
[storage implementation](docs/retrorun-os/storage.md). The guarded GAMES transaction
passed both a temporary RAM-backed loop-disk test and creation on the physical
RG351MP SD. Alpha3 fixes a missing early-boot `blkid` command exposed by that
physical test and adds first-start status. Corrected normal boot and desktop
acceptance still require verification.

The current launcher package includes the accepted top navigation, compact
SELECT information cards and confirmed START actions. Favorites and Activity
are navigation placeholders; content aggregation is a later incremental step.

## Alpha4 candidate

Alpha4 combines the committed launcher `a7f0715` with guarded exFAT first-start
setup, early-boot blkid and native systemd seed persistence. The 43 storage/setup
checks pass on macOS and Linux. The complete RG351MP SDK image passes the root
validator (225 AArch64 executables/libraries, 9 cores) and initramfs validator
(30 ELF files). Offline checks inspect the actual boot image, embedded initramfs,
factory descriptors, ext4 filesystem, launcher assets and partition preservation.

These checks do not establish physical alpha4 boot success. The current test
console still uses alpha2 firmware and a writable-storage launcher override.
Its temporary GAMES recovery unit must remain until corrected early mounting has
been verified on a real boot. Upgrading that card must preserve its existing
GAMES partition and user data; do not reflash it merely to test the new launcher.

## Alpha5 early-mount fix

The maintainer validated alpha4's packaged launcher and Tetris launch/return.
Its temporary recovery service still had to mount GAMES: initramfs BusyBox ash
preferred its own blkid applet, returning a full record instead of the requested
single value. Alpha5 uses the explicit util-linux executable in the mount hook.
The 47 macOS/Linux tests include applet shadowing and refusal of a foreign
filesystem, label or boot card. Two real RG351MP restarts passed: GAMES mounted in initramfs, then again after
removing the temporary recovery service. The packaged launcher stayed active
with zero automatic restarts and no failed systemd units. These are restart
checks, not cold power-on benchmarks.

## Alpha6 vendor hardware database

The image now builds the vendor hardware database before packing SYSTEM, using
a native `systemd-hwdb` on the Linux build host (override its path with
`RETRORUN_HWDB_COMPILER`). Only image vendor sources enter an isolated root;
host/user hwdb rules are excluded. A compiler/source fingerprint caches the result,
and a build manifest records compiler identity, source hashes and output hash.
Relative compiler paths avoid temporary build-directory names in the database.
The prototype host compiler is systemd245; the actual target255 reader and
native override compiler are checked for compatibility, rather than assumed.

The existing boot updater remains available for actual user `.hwdb` rules or a
missing vendor database. The default README alone no longer triggers rebuilding.
All vendor text rules are retained so native user-override compilation still
includes vendor properties. No new resident service or runtime dependency is added.

Alpha6 passed 54 macOS/Linux fixture tests, full image validation and two actual
RG351MP restarts. The stock updater was skipped on both and no `/run/hwdb.bin`
was created. Observed systemd totals were 4.541 and 5.052 seconds versus alpha5's
7.195 seconds; these exclude firmware/U-Boot and do not establish a cold power-on
target. Actual device alias queries match the old database, and an isolated
native user-rule compilation retains vendor properties. The maintainer still
needs to accept physical navigation/volume/game return on this new image.

## Alpha7 consolidated launcher candidate

Alpha7 includes launcher `172c087`: cached libraries/favorites, theme controls,
notifications, optional UI audio/credits music, 13-system scraper coverage with
disc identification, firmware preflight and per-game metadata context actions.
Nested disc folders are supported for PlayStation, Mega CD and Dreamcast.
The launcher catalog is copied from the CMake output directory, fixing the
previous package's omission of compiled Italian translations.

Linux OS tests pass 56/56, including out-of-source catalog packaging. The full
image validator checks 227 AArch64 ELF files, 9 cores and 30 initramfs ELF files.
Offline image checks pass for factory descriptors, ext4, embedded initramfs,
packaged binaries/assets and GAMES creation on a disposable image copy.
These results do not establish physical alpha7 boot success or new performance
measurements. No live console upgrade or SD flash is part of this preparation.
A fresh-SD test must preserve user data first and validate initial setup, desktop
GAMES access, optional networking, launch/return, audio, sleep and context actions.

The alpha7 fresh-SD smoke test subsequently passed on RG351MP (first boot,
GAMES creation, SSH/SFTP, Game Boy launch/return and volume). User data restoration
is complete. The source package now pins launcher `4cc569b`, adding tested
Tools logs, FE diagnostics and date/time/timezone settings. These additions were
accepted on the console through a storage override; a complete image rebuild
with the new snapshot remains pending.

## Alpha8 consolidation candidate

Alpha8 packages launcher c6f9eef, including aligned Systems/Activity/Tools logo
lists and the supplied console/menu preview artwork, optional responsive
Flat/Case cover rendering, and independent red focus/gold applied-state checks.
Quick Info uses a compact themed panel with the existing native status data and
battery bar. The launcher source is exported exactly from the published commit;
its package recipe records both source commit and archive hash. No ROMs or BIOS
files are supplied. The 13-system/core allowlist and storage/boot architecture
are unchanged. This is an incremental compatible-SDK build; a fresh-SD hardware
regression and matched performance benchmarks remain separate acceptance steps.

## Alpha9 asset ownership correction (candidate)

The default theme now installs directly from the pinned launcher source archive.
The redundant distribution-owned theme mirror was removed after byte comparison;
there is no fallback to a stale OS copy. This changes packaging ownership, not
the theme images or GUI behavior. Scraper runtime logic already runs in a separate
on-demand executable; an independently packaged scraper and further frontend/
backend boundary work remain future steps. Alpha9 does not claim that the entire
launcher is free of business rules.

## Alpha10 consolidation candidate (2026-10-22)

Alpha10 pins published launcher `4e6909092671c3a90617f4901b38a93de892db4b`.
It includes accepted navigation (Left/Right tabs, Up/Down lists, L1/R1 paging,
reset on leaving a tab), consistent menus/overlays and regenerated Activity/Tools
wordmarks. The scraper builds and installs as a separate on-demand package from
the same exact source archive; UI code does not link its hashing/download backend.
There is one source of truth for theme assets in the launcher source.

The image also includes the verified ZIP runtime patch on the existing tested
RetroRun base, NES/SNES ZIP extensions and hash-based archive scraping, exact
No-Intro/TOSEC artwork aliases and separate identity/artwork result counts.
No new system/core was added: Saturn remains outside the reviewed13-system/9-core
profile until its libretro integration and hardware tests are complete.

OS63/63 tests, the incremental compatible-SDK image build and offline image
validation pass. Checks cover ELF dependencies, split-package ownership, exact
binary/theme bytes, embedded initramfs, factory storage descriptors, ext4 and
GAMES partition creation on a disposable8GiB image. This is not a clean toolchain
rebuild, measured boot benchmark or physical alpha10 first-boot acceptance.
The generic image contains no developer SSH key or game/console-BIOS content.
Fresh-SD regression remains pending; back up user data and identify the actual
removable destination before flashing. Do not restore old development service
or executable overrides over the new factory packages.

## Alpha11 profiles/core-options candidate (2026-10-22)

The launcher, scraper and core/profile backend are independent packages built
from the same reviewed working-tree snapshot, based on launcher `4e69090`.
Source version `0.1.0-s20261022-899730157f73` includes a per-file hash manifest;
this is an uncommitted candidate, not a published source revision.
The GUI package disables backend compilation and installs only its own binaries,
locale and theme. `retrorun-core-manager` uses pugixml/C++ without SDL, networking,
UI assets or a resident service. It owns sparse game/system profile merging;
the GUI uses its bounded structured IPC interface.

Audited catalogs cover the nine installed cores (361 declarations). They are
backend data under `/usr/share/retrorun-core-manager/core-options`, configured via
`<retrorun><coreOptions>` in each system. During image assembly,
`tools/prepare-retrorun-core-options.py` checks exact core and catalog SHA-256s,
then binds size and SquashFS inode timestamp. A changed core fails the build until
its options have been audited again. No core is executed during image assembly,
and Python/developer probes/test ROMs are not included in the target image.
FCEUmm's common catalog was captured using original synthetic mapper-0 content,
without running emulated frames; game-specific DIP switches are not generalized.

Advanced options use per-key game > system > unchanged base configuration >
runtime/core defaults. Auto means inherit at the edited scope. Explicit OFF stays
explicit. Reset only removes that scope's profile. Tested system cores remain
read-only; user core overrides remain separate in `/storage/cores`.
The optional Flycast performance catalog can still override manual tuning when
separately enabled inside RetroRun; it stays disabled in this image by default.
Core downloads/updaters, Saturn integration and deeper Activity features remain
separate work. This does not claim all older launcher policy has been extracted.

Validation: OS67/67, incremental compatible-SDK full image build and offline
compressed-image checks pass. The extracted packaged ARM backend resolves all13
systems with nonempty core options (NES44, Dreamcast84); all228 AArch64 ELFs have
resolved dependencies. Exact package binary/theme bytes, ext4, embedded initramfs
and disposable8GiB partition creation were checked. Compressed image SHA-256:
`69e32b857805efd522e854f6b12ea0f7ae41587e56651cc20931b86cf4ca076f`.
Physical SD boot/gameplay validation remains pending. This is not a clean-toolchain
build or a measured boot/return performance improvement.


## Alpha12 configuration compatibility follow-up (2026-10-22)

Alpha12 keeps alpha11's independent packages and adds backward-compatible catalog
discovery in the backend. An explicit `<coreOptions>` path still wins; otherwise
a portable catalog directory beside the helper takes priority, then installed
`../share/retrorun-core-manager/core-options` relative to its executable directory.
Older writable system configurations need no rewrite to discover OS catalogs.
Discovery happens per service request, never every UI frame, and writes no user
configuration. Two native service regressions verify prefix discovery and
portable/explicit path precedence (22 backend test cases total).
Source snapshot: `0.1.0-s20261022-ffa0d9967b07`, explicitly uncommitted with its
per-file hash manifest. Alpha11 artifacts remain unchanged.


## Current account/Activity and readable-text candidate (2026-10-22)

All five launcher/backend recipes now use source `0.1.0-g6174275d7a01`
(894 hashed files), SHA-256 `3b7e11a9264f4d25b038fced14570bbfec77bf32e6ff0a24afed8fd6c46e6424`.
The committed export includes per-game saved-slot selection, token-only account setup,
Encore mode and read-only Activity trophies using the user's Connect token;
no additional Web API Key is required. Progress is cached and queried on demand;
Load more systems checks another four console IDs. Games with zero unlocks
cannot be distinguished from unplayed games by this protocol and are not claimed
as a complete historical feed. No achievement runtime is duplicated in the GUI.

Trophy previews show title, image, state and wrapped description. Shared UI text
keeps native glyph size and scrolls inside its viewport, with cached wrapping and
scheduled redraws only for visible overflowing text. The Linux launcher suite
passes60/60 and the RK3326 SDK build passes. Actual existing-account read-only
checks on RG351MP retrieved progress, earned/locked trophies and a badge.

The runtime remains on its tested pinned base with viewport/ZIP patches plus
atomic state-preview and explicit-slot patches; a small version patch matches
the published RetroRun3.2.4 release. This updates source packaging, not the already
flashed alpha12 factory image. A new full image build/regression is still pending.
