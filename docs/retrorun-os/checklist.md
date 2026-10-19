# RetroRun OS / Launcher checklist

Work in small verified steps. Checked entries describe completed scope only;
performance targets and future interfaces are not promises of current behavior.
The next-phase list is a development roadmap, not a list of features already
available for the maintainer to test.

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
3. [ ] **Not implemented:** add lightweight catalog localization with English default and optional Italian.
4. [ ] **Not implemented:** favorite toggle, persistent star beside titles and aggregated Favorites.
5. [ ] Inactivity display sleep: Off / 1 / 3 / 5 minutes, saved preference, safe
   wake and no game interruption. Measure retained GUI versus deeper idle before
   choosing extra process lifetime behavior; add no permanent watchdog.
6. [ ] Basic Activity and global search over the shared index and launch pipeline.
7. [ ] Native theme infrastructure and gradual Art Book Water compatibility.
8. [ ] Expand verified settings through portable backends: display/audio, Wi-Fi,
   date/time, language, controllers/hotkeys. Expose supported controls only.

## Requested UI follow-ups

- [ ] BIOS/firmware launch preflight: warn for missing required firmware using
  verified per-core requirements and the effective BIOS directory; distinguish
  optional/HLE cases, show expected names, and keep checks out of the frame loop.

- [x] Left/Right game-list system switching: maintainer accepts the candidate
  on RG351MP after the proposed system-change/selection test. L1/R1 retain
  top-level section changes. No exhaustive edge-case matrix was supplied.

- [ ] Physically validate the implemented volume overlay candidate: actual
  hardware-range level, hold/repeat, timeout, mute/max, START/SELECT overlays,
  Fn brightness separation and normal game return. Launcher Mac/Linux 17-test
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
