# Arcade dependency checker — implementation and validation

The launcher resolves the selected game's real core and BIOS paths first, then
starts the independent dependency worker through ServiceJob. The validated request
is retained across Cancel/Launch Anyway and handed unchanged to the existing
session supervisor. Missing/outdated DATs and interrupted checks never prohibit
launching. Emulator, input, video and gameplay code are unchanged by this feature.

## Files changed for this feature

Launcher:
- `components/arcade-check/ArcadeCheck.cpp`: indexed DAT lookup, archive CRC/size
  validation, dependency evidence, bounded cache and resource/error handling.
- `components/arcade-check/CoreRules.h`: MAME/FBNeo-specific search/BIOS policies.
- `components/arcade-check/CMakeLists.txt`: standalone SDL-free worker packaging.
- `tools/compile-arcade-dat.py`: build-host-only official DAT index compiler.
- `src/app/ApplicationArcadeCheck.cpp`, `Application.cpp`, `Application.h`:
  asynchronous launch gate, cancellation and preserved launch identity.
- `src/ui/OptionsMenu.cpp/.h`: optional confirmation title and Launch Anyway label.
- `CMakeLists.txt`, `po/it.po`: build/test registration and Italian UI labels.
- `tests/ArcadeCheckTests.py`, `tests/ApplicationArcadeCheckTests.py`: local
  synthetic-data worker and actual SDL navigation regressions.
- `docs/arcade-dependency-check.md`: formats, caching, policies and limitations.

OS:
- New `retrorun-arcade-check/package.mk` and corresponding source export pin.
- Launcher/system recipes add the worker; GUI compilation keeps it independent.
- `retrorun-system` post-install binds the official DATs to the final stripped
  installed core bytes and retains upstream license notices.
- `tools/check-retrorun-os-root.py` checks the worker, DAT records and core identity.
- `tools/export-retrorun-components.py` now updates eight matching source recipes.
- `tests/retrorun-os/test_arcade_check_package.py` and the scraper package dependency
  check cover independent packaging, host-only compiler and mismatch detection.
- The eight source recipes point to one reviewed snapshot. Earlier TATE changes
  remain included; no additional emulator changes belong to this feature.

## Checks performed

- Linux GUI/backend build, standalone checker build and ARM GUI/checker build pass.
- Seven targeted Linux test targets pass, covering the worker, actual UI gate,
  core resolution, options menu, storage, core manager and native-archive scraping.
- The checker suite contains 16 synthetic fixture tests, including 7z, split,
  merged/full non-merged, CRC-based names, missing/invalid dependencies, metadata
  mismatch, cache corruption/invalidation and an oversized member guard.
- The UI test covers six scenarios: Cancel, Launch Anyway, successful check,
  unavailable check, cancellation while running and an absent worker. A per-game
  MAME override over an FBNeo system default reaches the actual check request.
- OS suite: 137 tests, 125 passed, 12 environment-dependent skips.
- macOS launcher build and three relevant tests pass. The independent macOS worker
  was not built because libarchive development headers are absent; the Linux/ARM
  worker was built instead. No dependency installation was performed.
- Whitespace and shell/Python syntax checks pass.

Official source DATs from the pinned builds index 8,368 FBNeo sets and 5,291 MAME
sets. Index sizes are 442,380 and 274,511 bytes; record payloads 17,237,566 and
8,547,316 bytes. Building these indices took about 1.3/1.1 seconds on the build VM.

A metadata/cache probe with a synthetic empty ZIP (not a game) measured about
125/67 ms cold and 4.4/3.2 ms warm for FBNeo/MAME on the VM. This only measures
metadata identity and cache handling: no real ROM decompression or RG351MP frame
pacing was measured, so it is not a hardware performance prediction.

## Remaining checks

Test actual compatible split and full non-merged sets on RG351MP with each core,
including per-game overrides and SD2 read-only/alternate BIOS sources. Verify a
missing dependency warning, Cancel/Launch Anyway, adding a dependency after a
cached negative result and cancellation on slow storage. Measure larger cold/warm
sets on the real device. Ambiguous FBNeo BIOS variants, forced BIOS settings,
CRC-bypassing patched sets and existing CHD contents intentionally remain
inconclusive rather than producing unsupported BIOS claims.

No ROM/BIOS assets were downloaded or bundled. No new OS image, device
installation, commit or push was performed for this feature.
