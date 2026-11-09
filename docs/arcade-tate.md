# Arcade, FBNeo and TATE collections

`/roms` is the OS alias for `/storage/roms`; no second catalog or ROM copy is
created. Systems are shown by the existing launcher only when they contain games.

| Directory | System | Factory core | Content |
|---|---|---|---|
| `/roms/arcade` | Arcade | MAME 2003-Plus | `.zip` |
| `/roms/arcade-tate` | Arcade TATE | MAME 2003-Plus | `.zip` |
| `/roms/fbneo` | FBNeo | FinalBurn Neo | `.zip`, `.7z` |
| `/roms/fbneo-tate` | FBNeo TATE | FinalBurn Neo | `.zip`, `.7z` |
| `/roms/mame` | MAME | MAME 2003-Plus | `.zip` |

Neo Geo remains FBNeo. Existing custom CPS definitions are not rewritten. Use a
ROM set matching the chosen core: MAME 2003-Plus and FBNeo sets are not generally
interchangeable. MAME 2003-Plus does not advertise native 7z loading; put such
FBNeo sets in its dedicated directory. Per-game core selection remains available.

## Rotation and controls

The two TATE definitions declare `retrorun_tate_mode=enabled` in their launch
`defaults`. The core manager applies these to its bounded, atomic runtime profile;
the global `retrorun.cfg` is never edited. Explicit global/core/system/game
preferences retain their normal precedence. Advanced system/game options → Tate
mode can disable TATE or select Reversed for the opposite physical orientation.
Choosing Auto (system) at game scope inherits the collection default.

Existing RetroRun digital and analog-to-digital input rotation is reused. MAME's
internally oriented frames receive only the requested quarter-turn, avoiding the
old additional portrait rotation. GO2 uses the existing presenter/RGA transform;
no CPU rotation pass or rendering dependency is added. Native arcade TATE viewports
fit the reciprocal display aspect, preserving non-3:4 proportions instead of
stretching every game across the panel. Other cores' explicit TATE paths remain
unchanged. Launching a new emulator process restores ordinary orientation; no
launcher/controller/global setting is persisted by the collection default.

## Parent ROMs, BIOS and supporting files

There is deliberately **no search or symlink into the normal collection**.
For a split clone in a TATE directory, place its matching parent archive in that
same directory. Prefer full non-merged sets for independently movable games.
Moving only a clone ZIP from `arcade` to `arcade-tate` is insufficient.

For MAME 2003-Plus, required separate BIOS sets belong alongside the ROM in the
selected directory (including `arcade-tate`). CHDs retain their core-required
set-name subdirectories and correct MAME 0.78 CHD version. For FBNeo, BIOS sets may
be alongside the selected ROM, or in the selected BIOS directory's `fbneo/`
subdirectory (recommended), or its root. For the default BIOS source these are
`/storage/bios/fbneo/` and `/storage/bios/`. FBNeo samples use `fbneo/samples` under
that BIOS source. SD2 and explicit BIOS-source selection continue using the
existing projected paths. No ROM or BIOS archive is extracted or modified.

Sources: [FBNeo](https://docs.libretro.com/library/fbneo/),
[MAME 2003-Plus](https://docs.libretro.com/library/mame2003_plus/).

## Upgrade and verification

The existing upgrade-systems operation adds missing definitions only once. Its
reviewed baseline recognizes the former factory Arcade/FBNeo default and migrates
it to MAME while preserving paths, metadata, custom core paths and per-game
preferences. Setup uses a new v5 migration marker. External AmberELEC `fbneo`
folders are no longer aliased into Arcade: they appear solely as FBNeo. Existing
MAME directory aliases remain.

No full OS image or device installation is part of this change. Before release,
test a legally obtained portrait game with each core in normal/TATE/reverse modes,
D-pad and analog-to-digital directions, aspect/pixel-perfect/effects, parent and
BIOS resolution on SD1 and read-only SD2, per-game overrides and exit/relaunch.
Verify both the physical clockwise and reversed grip on RG351MP. Software tests
cannot establish physical orientation, frame pacing or every arcade driver.

## Changed implementation files

OS configuration: `distributions/RetroRunOS/packages/retrorun-system/sources/`
`es_systems.cfg`, `setup.sh`, `system-profile-baseline.xml`; the runtime recipe and
`retrorun/patches/010-tate-arcade-orientation.patch`; seven component source recipes;
`tools/check-retrorun-os-root.py`; `tests/retrorun-os/test_arcade_systems.py` and
`test_runtime_theme_package.py`. The reviewed source snapshot includes the matching
ABI5 launcher/backend from the accepted preceding work, avoiding mixed interfaces.

Launcher: `components/core-manager/RuntimeProfiles.cpp`,
`src/catalog/SystemCatalog.h`, `src/platform/GameStorages.cpp`,
`src/scrape/LibretroScraper.cpp`, `src/scrape/MetadataIndex.cpp`,
`src/ui/SystemListView.cpp`, `src/artwork/VintageCoverAssets.h`,
`resources/themes/default/systems/console-artwork.xml`,
`docs/core-option-groups.md`, and regression tests `CoreManagerTests.py`,
`GameStoragesTests.cpp`, `NativeArchiveScraperTests.py`, `SystemProfilesTests.py`.

Runtime patch: `src/video/aspect_viewport.h`, `src/video/video-helper.cpp`,
`src/video/video.cpp`, `tests/aspect_viewport_test.cpp`,
`tests/portrait_rotation_test.py`, `tests/tate_input_test.py`, `tests/Makefile`.
The patch applies exactly to the pinned `fix/n64-threaded-input` source commit;
the historical OS patches are not reapplied.

Validation: OS suite 134 tests, 122 passed and 12 environment-dependent skips;
macOS launcher build and five targeted tests passed; native Linux backend/scraper,
profile migration and storage tests passed. ARM launcher, core manager, library
service, scraper, GO2 and SDL2 runtime builds passed. Actual rotation/input bodies
and viewport tests pass on the host, including a fast-math build and unchanged
SDL TATE behavior. The GO2/SDL SDK linker reports its existing Mali/GBM symbol and
serial-LTO warnings; no new dependency was introduced. No hardware performance
measurement or physical TATE correctness claim is made.
