# Product requirements

Accepted direction, 2026-10-18. This is a roadmap, not a list of implemented features.

RetroRun OS is a dedicated game-first OS, independent of the RetroRun runtime and
RetroRun Launcher repositories. AmberELEC supplies the initial hardware/build
knowledge, not a mandatory final product layer. Keep the first RG351MP prototype
small, buildable and testable. Consider legacy and mainline kernels later using
measurements on the same hardware.

## Experimental performance targets

- Power button to usable launcher: approximately 8 seconds or less initially;
  longer-term approximately 50% faster than comparable AmberELEC.
- Cached game list: under approximately 100 ms.
- Launcher RAM: ideally under approximately 50 MB.
- Stable 60 FPS where supported, and minimal launch/return delay.

These are targets, not current measurements or guarantees. Benchmark with matched
hardware, SD cards, content and configuration. Optimize time from power button to
playing, rather than feature count.

## Startup and ownership

Present a usable UI before loading the full collection. Use cached systems/games,
load metadata as required, load artwork lazily and cache textures. Persistent
indexes are optional future work. No collection-wide rescans or scraping at boot.
During gameplay release the UI process; the small session helper and existing
service manager provide exit/crash recovery with remembered selection.

Keep the base OS, launcher, runtime and tested cores read-only. Writable storage
holds ROMs, saves/states, configuration, caches, artwork and updated cores. The
prototype's ext4 storage is provisional: convenient local ROM transfer from
Windows, macOS and Linux is a requirement for the final partition design.
See [storage preparation](storage.md) for the alpha2 first-boot transaction and verified
native exFAT/loop-disk checks; physical SD/desktop acceptance remains pending and
the currently running alpha1 SD remains ext4.

## UI and themes

Settings use a controller-first vertical icon list: Display, Audio, Controllers,
RetroRun, Cores, Scraper, Network and System. Prefer black/white/red, monochrome
icons, clear selection and small-screen readability. Prefer Tabler Icons (MIT),
converted from source SVG to sized PNG assets before runtime; cache textures and
allow theme replacement. Do not add a runtime SVG renderer for these icons.

Art Book Water is the reference theme:
https://github.com/navy1978/es-theme-art-book-water

Plan a native theme engine (layout, colors, fonts, images/icons, animations) with
an incremental ES XML/include/property adapter. High visual fidelity for the
reference theme precedes broad ES compatibility. Efficient water/reflection/GLSL
effects may follow, with a Calm/static alternative. Preserve a basic SDL/low-end
rendering path if OpenGL ES effects are introduced.

## Cores, settings and resume

Tested cores live in /system/cores; optional overrides in /storage/cores win by
filename. Never overwrite system cores during updates. Future controls expose
Stable/Latest, Update Core, Restore System Core and Update All Cores. Restore
removes/disables the override. Track versions, source, date and status later.
Only include runtime-supported cores; platform validation is still required.

Provide common aspect/scaling/shader/core/controller/hotkey/state/performance
settings directly in the launcher, with recoverable device defaults. Normal
configuration should not require RetroArch.

Optional Instant Play restores the last ROM/system/core/configuration/state;
Save & Shutdown saves before clean poweroff. Account for cross-version state
incompatibility and failed restores. Reliability and a normal launcher escape
path take priority over apparent suspend support.

## Optional network features

Scraping is requested work, never a startup prerequisite. Primary providers are
Libretro Database plus Libretro Thumbnails without an account. Prefer deterministic
CRC32/SHA1 identification; filename normalization/fuzzy search is a fallback and
ambiguous results require selection. Missing data is preferable to a false match.
Cache all metadata/art locally so normal navigation works without network access.
RetroBase may be evaluated; ScreenScraper credentials remain optional. Provider,
artwork types, region and matching preferences belong in a future settings UI.

Save synchronization/backup may use Syncthing or a smaller mechanism, optionally
and without an unnecessary permanent service or boot/battery penalty.

Do not implement the full roadmap in the initial image. No commits or pushes
without explicit user authorization; repository remains private for now.

## Launcher localization (pending)

English is the default user-interface language. Add optional selectable translations, including Italian, with centralized message identifiers and a lightweight local catalog. Do not hard-code translated strings throughout rendering code or introduce a heavyweight dependency. Resolve translated text outside per-frame rendering and invalidate cached text only when necessary. Menu and default metadata labels now use English. Optional language catalogs and selection remain pending. Translation UI/catalog work is not part of the current OS boot/storage step.

## Compact launcher overlays

SELECT opens read-only Quick Info: Time, Date, IP and Battery/charging, each with
a cached Tabler PNG icon. These values no longer appear on the normal browsing
screens. Dynamic reads occur on opening and at most every five seconds while
visible; closed overlays perform no status polling. Complete version/system
information and credits remain under Tools -> About.

START opens Scrape current system, Restart (Launcher/System) and Quit. Every
execution requires confirmation, initially selecting Cancel. The full legacy
settings remain reachable under Tools. Only one overlay may be open; opening or
closing it preserves the current section, game selection and caches.

The maintainer accepted these compact overlays on RG351MP. Favorites and Activity
are presently navigation placeholders; aggregation and history remain pending.


## Optional system selection effects (prototype)

START → Animations: ON/OFF is implemented with immediate application and atomic persistence in launcher.xml beside the systems configuration. The saved preference takes precedence over the optional environment default.
Prototype uses RETRORUN_SYSTEM_ANIMATIONS=1 for gentle floating and280ms directional transitions; default0 stays static/event-driven. Only images/arrows move; header remains still. Pause continuous rendering under menus and during gameplay. Benchmark CPU/FPS/power on RG351MP in both modes, retain the low-effect option, and review fast repeated input (currently ignored during each transition). Desktop GAMES acceptance, performance measurements and native/XML theme infrastructure remain pending. The animation preference is now under Tools -> Settings.


## Curated ROM directories and core coverage

Create only RetroRun-supported system directories on the writable ROM partition, using an explicit reviewed allowlist rather than copying AmberELEC’s full directory tree. Dreamcast is supported by RetroRun via the Flycast family. The current image profile now includes a pinned Flycast 2022 Low-End candidate, structured launch configuration and generated provisioning for 13 systems/9 cores. A real CHD launch/normal exit and per-game VMU files in the save directory were verified on RG351MP using storage overrides; physical gameplay validation and a rebuilt base image remain pending. Before enabling a system, wire its core, launch configuration, extensions and BIOS/save paths and validate it on RG351MP. Audit other documented RetroRun-supported families as part of completing this allowlist. Unsupported AmberELEC-only systems must not be provisioned. Launcher visibility still requires recognized ROMs; empty system directories stay hidden. No SD repartitioning is part of this documentation update.


## Console shell requirements 26–44

The launcher navigation/service plan is recorded in its `docs/navigation.md`.
Systems remains the default, with L1/R1 sections Systems/Favorites/Activity/Tools,
B ignored at the Systems root, START Quick Settings and SELECT Quick Info.
Deliver features incrementally; preserve the libc-only gameplay supervisor and
OS-independent SDL UI. Quick Info replaces duplicated normal-screen status data
(IP, battery/network/clock information) when the overlay is ready. Network/time
controls reuse ConnMan/wpa_supplicant/systemd-timesyncd/IANA data through small
backends; no new networking/achievements runtime or permanent scans. Keep
English default and prepare standard translation catalogs. Generic user-selected
remote backups and separately licensed test content are future work, with no
built-in proprietary ROM/BIOS sources.

Image delivery decision: keep one image per device, sharing compatible source,
packages and build artifacts. No universal boot image or additional boot-time
hardware detection is planned. Simplify downloads using clear model/version
labels and the first-start device/image match screen.


## Favorite marking and inactivity display sleep (pending)

Allow adding/removing a game as a favorite and display a small cached theme star
beside its title. Reuse Game::favorite, preserve metadata on persistent writes,
and update the shared Favorites view without full ROM rescans. The shortcut must
fit the existing controller map; Y remains reserved for global search.

Appearance will offer four inactivity choices: Off, 1 minute, 3 minutes (initial
default), 5 minutes, saved across restarts. Only idle launcher screens are covered;
never blank or terminate a running game. On sleep, stop visual effects/rendering
and suspend unnecessary sampling, with actual backlight/display power-off where
the hardware supports it. A black image is not equivalent to powering off the
panel. Restore brightness/selection on wake and consume wake input safely.

Prefer existing event-driven launcher/device services over adding a daemon.
Benchmark keeping the GUI asleep in RAM against terminating/restarting it before
choosing a deeper idle implementation. Killing it blindly would trigger the
current Restart=always policy and lose the intended sleep state. Preserve the
portable UI/backend boundary and measure wake latency, power and CPU on RG351MP.
These are TODOs; no screensaver, new shortcut or power behavior is activated yet.
