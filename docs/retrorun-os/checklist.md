# RetroRun OS / Launcher checklist

Work in small verified steps. Checked entries describe completed scope only;
performance targets and future interfaces are not promises of current behavior.
The next-phase list is a development roadmap, not a list of features already
available for the maintainer to test.

## Current consolidation — alpha10 (2026-10-22)

This summary supersedes older candidate notes below; dated sections retain the
implementation history. Alpha10 is built and verified offline, not flashed.

- [x] Pin approved launcher4e69090 with accepted navigation, UI and menu artwork.
- [x] Separate scraper package, single theme source and tested ZIP runtime patch;
  NES/SNES ZIP discovery and archive-aware backend with verified artwork aliases.
- [x] OS63/63 tests, compatible-SDK incremental image build and offline validation.
- [x] Validate actual image binaries/assets,227AArch64 ELF dependencies/9cores,
  factory descriptors/ext4/initramfs and disposable GAMES partition creation.
- [ ] Back up user data and freshly identify the test SD before flashing.
- [ ] Physical alpha10 first boot, desktop GAMES access, networking and game/return,
  BIOS warning, volume/standby, UI, shutdown/reboot regression.
- [ ] Measure boot/launch/return and idle/RAM separately from functional acceptance.
- [ ] Add Saturn only after verified libretro core/profile/BIOS/hardware integration.

## Completed on the RG351MP prototype

- [x] Independent C++/SDL2 launcher, metadata, artwork and controller navigation.
- [x] Real RetroRun launching and normal Tetris exit/selection restoration.
- [x] Gameplay supervisor replaces the GUI during gameplay; no second watchdog.
- [x] Alpha5 early GAMES mount, verified without temporary recovery service.
- [x] Curated 13-system/9-core image, without EmulationStation or RetroArch.
- [x] Desktop-compatible exFAT GAMES layout created; no existing-alpha1 migration.
- [x] START confirmed actions, SELECT compact information, top navigation shell.
- [x] First static Systems CPU/RAM baseline (about 3% of one core, 38 MiB RSS).

## Current work

- [x] Generate vendor hardware database during image build; preserve user overrides.
- [x] Validate image, native device queries, override compilation and two real restarts.
- [x] Maintainer acceptance of navigation, volume and Tetris launch/return on alpha6.
- [x] Maintainer reports acceptable boot/launch behavior and successful desktop GAMES access.
  No external timings or per-platform desktop test matrix were supplied; retain
  the separate quantitative benchmark tasks below.
- [x] Record build/test results, compiler provenance and rollback information.
  Alpha6 systemd restart totals: 4.541 / 5.052 s versus alpha5 7.195 s; firmware
  and U-Boot are excluded. This is not a cold power-on or first-usable-frame result.

## Next incremental phases

1. [ ] Record numeric cold power-on to usable UI, first present, launch and return
   timings. Compare matched hardware/SD/content/configuration with AmberELEC.
   Desktop access was accepted by the maintainer; record individual platforms
   when a cross-platform validation matrix is assembled.
2. [x] First shared lazy RAM/persistent cache increment, manually tested with
   normal browsing and 10,000 synthetic entries plus real Tetris launch/return.
   Mac/Linux 15 tests and native RG351MP cache tests pass. Actual return loaded
   10,001 entries from disk in 92.54 ms; process RSS 47.18 MiB / PSS 43.07 MiB afterward.
   First uncached stress load still uses about 60 MiB RSS and needs memory work.
   Cold/external full-return benchmarks and base-image packaging remain separate;
   this candidate is not in alpha6's read-only image.
3. [ ] Localization candidate implemented: English default, optional Italian via
   Tools -> Language, GNU PO/MO catalogs, cached allocation-free lookup and atomic
   preference. Mac/Linux 18/18 tests and RG351MP SDK build pass; catalog/settings
   tests also pass on the console. Storage-only candidate is running on RG351MP;
   maintainer language-switch/readability/game-return acceptance is pending.
   Detailed backend diagnostics and scraper progress remain untranslated.
   Consolidating the current source into the OS package/image remains pending;
   install compiled locale assets and ensure gettext:host when doing so.
4. [ ] Favorites candidate implemented: X/F toggle, cached star, atomic launcher
   overrides preserving gamelist metadata, lazy cross-system collection and shared
   launch pipeline. Maintainer reports functionality works; the missing star font
   glyph is replaced with a cached theme PNG. User now accepts the PNG
   indicator and Favorites behavior. A follow-up adds
   validated Favorites resume origin to the existing supervisor/checkpoint;
   return/restart selection needs the next physical test. Benchmark
   large-library first collection load and memory after collection use.
5. [ ] Inactivity display sleep: Off / 1 / 3 / 5 minutes, saved preference, safe
   wake and no game interruption. Measure retained GUI versus deeper idle before
   choosing extra process lifetime behavior; add no permanent watchdog.
6. [ ] Basic Activity and global search over the shared index and launch pipeline.
7. [ ] Native theme infrastructure and gradual Art Book Water compatibility.
8. [ ] Expand verified settings through portable backends: display/audio, Wi-Fi,
   date/time, language, controllers/hotkeys. Expose supported controls only.

## Requested UI follow-ups

- [ ] ZIP launch support: bounded on-demand preprocessing and payload-based
  scraping; keep archive selection/metadata identity and stable save naming.
  NES currently requires an extracted `.nes`; enabling `.zip` alone is insufficient.


- [ ] BIOS/firmware launch preflight: warn for missing required firmware using
  verified per-core requirements and the effective BIOS directory; distinguish
  optional/HLE cases, show expected names, and keep checks out of the frame loop.

- [x] Left/Right game-list system switching: maintainer accepts the candidate
  on RG351MP after the proposed system-change/selection test. L1/R1 retain
  top-level section changes. No exhaustive edge-case matrix was supplied.

- [ ] Physically validate the implemented volume overlay candidate: actual
  hardware-range level, hold/repeat, timeout, mute/max, START/SELECT overlays,
  Fn brightness separation and normal game return. Maintainer confirms the
  volume control and visible overlay work; the remaining edge-case matrix is
  not individually reported. Launcher Mac/Linux 17-test
  suites and native RG351MP IPC test pass. Existing retrorun-device service
  publishes notifications; no additional service or continuous mixer polling.

## Reported issues

- [ ] Dreamcast scraping is unsupported by the current cartridge-only scraper.
  Inspect database identifiers and disc/container formats before adding the
  system mapping; the NES header/payload fallback does not cover Dreamcast.

## Core selection architecture

- [ ] System default core plus optional per-game override, reusing GameLauncher;
  separate core identity from Stable/Latest channel. Add a profile catalog and
  only expose installed compatible alternatives. Explicit Stable bypasses user
  overrides; missing-core fallback and save-state compatibility need clear UX.
  Implement selection before independent core downloads/update management.

## Core/system coverage audit

- [ ] Complete coverage of RetroRun's historically tested families beyond the
  current 13 systems/9 cores: N64, PSP, Naomi, Atomiswave, Jaguar, DOS,
  Virtual Boy and Saturn. Verify target core/backend, extensions, firmware and
  launch/return on RG351MP before enabling each entry; create folders from the
  reviewed profile. Alternate cores for one system do not need extra folders.

## Later, after the base is measured and stable

- [ ] Independent core updates with stable read-only fallback and rollback.
- [ ] Save-state/session contract with RetroRun, Continue Playing and optional Instant Play.
- [ ] RetroAchievements presentation/configuration reusing RetroRun's runtime.
- [ ] User-directed backup/restore, optional synchronization and legal test content.
- [ ] Additional devices with separate images; evaluate legacy/mainline by measurement.

No new UI features or screensaver are implemented merely by adding this list.
Each phase needs its own tests and appropriate hardware validation. Preserve the
current cached textures, metadata, input handling and idempotent SDL/TTF cleanup.

## Proposed tool evaluation

- [ ] Evaluate one on-demand file manager under Tools -> Files: first candidate
  351Files; compare actual footprint/controls/return before packaging. Current
  AmberELEC recipe adds SDL2_gfx to the shared SDL2-based dependency set. Retain
  desktop exFAT/SFTP access. This is a proposal, not an installed tool.

## Next menu organization requested by maintainer

- [ ] Tools -> Settings: Theme/Appearance, Language, Date/Time and Brightness.
  Move the existing Language picker under Settings. Remove restart/shutdown from
  Settings; retain confirmed actions in START and read-only Quick Info in SELECT.
- [ ] Tools entries: Settings, File Explorer, Internet Connection, and on-demand
  Joypad Test / Audio Test / Rumble Test utilities, while retaining About.
  Inspect device/SDL capability support before exposing diagnostics or brightness
  controls; no permanent background test services. File/network/time/brightness
  implementation remains incremental through portable backends.

These menu entries are planned, not newly installed by recording this request.

- [ ] Lightweight action toasts (Growl-style): localized added/removed favorite
  feedback and failures; success only after successful persistence. Short timeout,
  bounded/coalesced notifications, cached SDL text/icons, no extra daemon/thread
  or per-frame filesystem work. Coordinate placement with volume/quick overlays.

## UI polish candidate

- [ ] Validate rounded top tabs, systems icons at 2/3 previous size, recognized
  games total above the image and system position fraction below. Counts are
  cached per GUI session and refreshed on list entry / explicit Refresh.
- [ ] Validate matching START/SELECT overlay layout, read-only Quick Info,
  and removal of the duplicate Favorites heading. Keep normal game-list system
  names. Automated Mac/Linux checks cover cached counts and read-only input;
  physical visual acceptance remains separate.

- [ ] Validate the shared bottom controls strip: separated background/divider,
  circular A/B/X badges, START/SELECT capsules and contextual localized hints.
  Check white outlines on every top tab, red fill only on the selected tab, and
  Tools rows matching the game-name font face and 20-point size. Candidate only;
  not yet consolidated into a new OS image.

- [ ] Validate connected active tab (open lower edge/page border interrupted
  underneath it) at first/middle/last positions. B at each top-level tab must
  preserve that section; overlay Back and game-list Back remain available.
  Mac/Linux 19/19 checks and RG351MP build pass; candidate deployed for review.

## Context actions and scraper policy candidate

- [ ] Validate X on system -> System Options -> Scrape; X on game/Favorites ->
  Add/Remove favorite based on actual cached state. B cancels without mutation.
- [ ] Validate Cancel / Only missing games / Overwrite found games from START
  and system context. Legacy provenance needs one verification for size/mtime;
  complete unchanged games skip hashing/database/network and preserve XML.
- [ ] Dreamcast CHD identification: verified CHD v5 on MP, pinned database has
  individual BIN track hashes, target has no standalone CHD decoder. Mapping
  alone insufficient. Evaluate pinned helper-only libchdr, bounded track/serial
  reading, ambiguous variants, licensing/footprint, malformed inputs and real
  CHD/GDI tests before enabling. Not implemented in current candidate.
- [ ] Context-menu future candidates from AmberELEC ES: single-game scrape,
  metadata editing, per-game core/video settings, media/save-state browsing.
  Reuse planned backends; do not expose unsupported actions.

- [ ] Validate dynamic artwork fallback on MP: black/white outline, drawn icon
  and localized text, adaptive to available bounds with no placeholder asset.
  Two synthetic non-playable GB TEST entries sit between Tetris and Wario Land
  for visual navigation checks; remove these named fixtures after acceptance.
  Check normal/Favorites, valid->missing->valid artwork and stable metadata.
  Mac/Linux 19/19 tests pass; no new OS image/source archive yet.

- [ ] Recheck corrected cover shape: initial full-column rectangular fallback
  was rejected beside square GB covers. New candidate uses same-system reference
  cover dimensions (actual GB covers512x512), same fit as valid art, including
  missing-first selection and independent source systems inside Favorites.
  Default square only when no reference exists. Two GB TEST entries remain.

- [ ] Compare Mega Drive real cover vs synthetic TEST entry: missing/valid
  covers now share the same subdued1px frame and2pxgap. A nonplayable64byte
  Mega Turrican TEST .md file joins the existing2GBfixtures for manual review.
  Remove these named fixtures after acceptance when requested.

Maintainer accepted the current launcher/menu/artwork behavior on 2026-10-19
and requested publication. This covers the basic interactive review, not every
future benchmark or complete hardware edge-case matrix above. The OS image still
needs a refreshed launcher source package and compiled gettext catalogs.

- [ ] Scraper enrichment audit: tested NES variants match sparse exact records
  without developer/genre; headerless payload records are also sparse. Inspect
  verified same-identity merging, including duplicate same-hash records, before
  adding fields. Never merge by title alone. Source also offers publisher, users,
  region/month/series/age classification and some system-specific flags; importing
  these is a separate UI/product decision.

## Alpha7 image consolidation (2026-10-20)

- [x] Package launcher172c087 with disc/firmware/context actions, audio and theme assets.
- [x] Fix missing compiled Italian catalog in out-of-source package installation;
  two regression tests exercise the actual package function.
- [x] Build complete RG351MP alpha7 image using the compatible cached SDK.
- [x] Linux OS56/56, root227ELF/9cores and initramfs30ELF checks pass.
- [x] Verify the compressed image, ext4/factory markers, embedded initramfs,
  packaged binaries/media and GAMES partition creation on a disposable image.
- [x] Back up and verify user data before identifying an expendable SD to flash.
- [ ] Physical fresh-SD alpha7 setup/desktop GAMES/network/launch regression.
- [ ] Measure cold boot and current launcher/standby performance separately.

The source package is current; earlier notes describing Dreamcast scraping and
per-game metadata actions as unimplemented are historical candidate records.
Physical tests and measurements retain their stated scope. No new image was
flashed or installed on the running console during alpha7 preparation.

Alpha7 physical follow-up: first start/GAMES creation and normal boot verified on
RG351MP; maintainer accepted Game Boy, volume and normal game exit/return smoke.
SSH/SFTP and absence of failed units verified. PlayStation/Dreamcast data restore completed with file hashes verified; cold-boot
measurements and the full desktop compatibility matrix remain.

## Accepted Tools source package

- [x] Package exact launcher 4cc569b with Logs, FE diagnostics, timezone/date/time settings, aligned Quick Info and gold favorite stars.
- [x] Maintainer accepted the combined RG351MP candidate after physical testing.
- [ ] Build a complete image with this new source snapshot; alpha7 factory binaries remain the previous snapshot.

## Display persistence follow-up candidate

- [x] Reuse retrorun-device for brightness persistence: bounded integer percentage,
  startup restore and clean-stop capture of physical-key changes. No new service.
- [x] Atomic state fixtures, malformed/truncated inputs and no-op write avoidance
  pass; hardware helper compiles with RG351MP SDK and warnings treated as errors.
- [x] Maintainer accepted physical reboot with brightness selected from Settings → Display.
- [ ] Refresh the launcher source archive and build the complete image after
  combined Display/Activity acceptance. The source package now pins accepted
  launcher acd0f10; full image consolidation remains pending.

Maintainer accepted Display/Activity and authorized publication on 2026-10-20.
Exact source archive retrorun-launcher-0.1.0-activity.tar.xz accompanies the hardware brightness persistence update.

## Accepted logo lists and Activity gallery

- [x] Package exact launcher dd001e7: static centered logo rows for Systems,
  Activity and Tools, Art Book Water PNG assets and matching Tools wordmarks.
- [x] Activity screenshot gallery loads on request from verified RetroRun config
  roots, with a bounded catalog and a single cached image; no startup scan.
- [x] Preserve source attribution, font/icon notices and offline conversion provenance.
- [x] Launcher Linux 37/37 tests, final affected 2/2 and RG351MP SDK build passed;
  OS 59/59 package/storage checks passed. Maintainer accepted the live candidate.
- [ ] Consolidate into the next full image; alpha7 factory binaries remain unchanged.

The current source package pins `retrorun-launcher-0.1.0-gallery.tar.xz`,
an exact verified git archive of dd001e7. No full image rebuild is implied.

## Accepted context, tools and input increment (2026-10-20)

- [x] Package exact launcher 974e52b as 0.1.0-context-tools: UI-audio ownership,
  artwork-relative metadata, themed information, held navigation/log paging, modal
  isolation, nested-folder facts, Last Played facts and native storage tools.
- [x] Add Scripts/File Manager theme wordmarks with matching source notices.
- [x] Launcher Linux 40/40 checks and RG351MP SDK build passed; final affected
  checks and device backend tests passed. Maintainer accepted the live candidate.
- [x] OS package/storage tests: 59/59 passed. Archive contents verified against
  the exact git commit; SHA256 recorded in the package recipe and manifest.
- [ ] Full-image consolidation remains pending; this updates the source package only.

Cover-case and Systems visual trials are subsequent, uncommitted development.

## Alpha8 visual/state consolidation (2026-10-20)

- [x] Pin launcher c6f9eef as exact 0.1.0-visual-state source archive; verify every
  exported file against its git blob and record the archive SHA-256 in the recipe.
- [x] Include supplied Systems/Activity/Tools preview assets in the packaged theme,
  alongside Flat/Case rendering and independent focus/applied settings indicators.
- [x] Incremental compatible-SDK full image build; OS unit tests 59/59 pass.
- [x] Offline alpha8 verification: 227 AArch64 ELFs/9 cores, packaged theme assets,
  ext4, embedded initramfs and disposable first-boot partition plan pass.
- [x] Copy/check compressed artifact on host (SHA-256 5288be95036f6b61cb2b8e9186f3d0c308508c5e127da61131c9137f4025c2c0).
- [ ] Complete physical SD validation.
- [ ] Diagnose current black-screen report after charging; no SD fault established.
- [ ] Fresh-card hardware regression with verified user-data backup and explicit
  destination identification. Do not restore old development service overrides.

## Asset ownership / backend boundary follow-up (2026-10-20, uncommitted)

- [x] Remove 262 byte-identical theme duplicates after comparison with launcher
  source. Install default theme directly from the pinned launcher archive.
- [x] Real recipe fixtures verify source theme/attribution and rejection of a
  missing source theme even if a stale OS copy exists; OS tests61/61 pass.
- [ ] Independently package scraper/backend; current executable is already
  on-demand but still bundled in launcher build/package. No resident daemon.
- [ ] Include packaging change in the next image build; published alpha8 remains
  the previously checked immutable artifact, not silently replaced.


## Alpha11 profiles/core-options integration (2026-10-22)

- [x] Package autonomous core/profile backend separately; launcher disables its
  bundled build. No SDL/network/runtime daemon dependency in backend package.
- [x] Include reviewed working-tree source snapshot with per-file hashes and
  explicit uncommitted status; preserve previous source archives/images.
- [x] Bind all nine audited core catalogs (361 declarations) to exact packaged
  binary SHA-256s. Changed cores/catalogs fail before any catalog is replaced.
- [x] Configure the shared backend-data path in all13 systems; account for
  SquashFS timestamp resolution without modifying core bytes/timestamps.
- [x] OS67/67 tests and compatible-SDK full alpha11 image build pass.
- [x] Complete compressed-image/offline validation:228 AArch64 ELFs, actual packaged
  ARM service queries for all13 systems, ext4/MBR/initramfs and disposable8GiB
  partition creation pass. Mac compressed/raw hashes and803 source-file hashes
  verified; prior alpha10 artifact preserved.
- [ ] Fresh-SD physical validation: Advanced options system/game/inherit/reset,
  persistence, actual game launch/return, empty-library help and first boot.
- [ ] Resolve manual tuning precedence when optional Flycast performance catalog
  is enabled; disabled by default, not claimed fixed.


## Alpha12 older-config compatibility (2026-10-22)

- [x] Backend-only portable/installed catalog discovery, preserving explicit
  paths and old writable config bytes;22 native backend cases pass.
- [x] Full alpha12 build and actual extracted ARM backend legacy-config check
  pass, alongside all13systems/9cores and228ELF/image/storage checks.
- [x] Final Mac raw/gzip checksum and803 source-file hashes verified. Alpha11
  and alpha10 artifacts preserved; no SD/device mutation or commit/push.
- [ ] Physical fresh-card validation; identify the current removable destination
  before preparing the flash command. Do not reuse old developer overrides.

## On-demand Tools/Search/Activity services — 2026-10-22

- [x] Launcher candidate has independent library/platform CMake components;
  libdbus/ALSA stay in the OS backend, no additional resident service.
- [x] New OS recipes `retrorun-library-service` and `retrorun-system-service`;
  GUI package explicitly disables embedded backend builds, distribution depends
  on both independent packages, root validator requires binaries/notices.
- [x] All five launcher-component recipes share reviewed uncommitted source
  snapshot `0.1.0-s20261022-609742f53540` (849 hashed files).
  Archive SHA256 `4e3698f7b8d9c2c1ecef6f2a19b1e1e06ff4d8af3aeb7c71f8c11eefb3ddea10`.
- [x] Standalone backend configure/build/install and RG351MP SDK candidate build.
  Read-only real ConnMan/mixer queries and isolated live GUI startup pass;
  actual radio mutation/audio/controller UI acceptance remains pending.
- [ ] Build/verify a new full image with these recipes after candidate acceptance.
  Existing alpha12 image remains unchanged; its factory contents do not include
  these two helpers. This is a storage-only candidate with factory rollback.
- [ ] Physical search/diagnostics/Activity and launcher game-return regression.

Follow-up before the next image: the installed GUI additionally restores supplied
technical illustrations and accepts the `continue` CLI return origin. Resnapshot
these launcher changes; the pinned609742f53540 archive intentionally remains the
previous reviewed candidate and does not include this feedback correction.


## Consolidated source for next image — 2026-10-22

- [x] Five independent GUI/backend recipes aligned to `0.1.0-g6174275d7a01`;
  per-file source manifest and archive SHA retained.
- [x] Include account-token Activity/Encore, saved-state chooser, previews and
  readable native-size scrolling text; GUI/backend packaging remains separate.
- [x] Runtime3.2.4 version patch accompanies existing atomic preview/slot patches.
- [ ] Build and validate a new complete image from this source; current SD factory
  remains alpha12, with reversible development candidates installed separately.
