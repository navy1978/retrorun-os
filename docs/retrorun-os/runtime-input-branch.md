# Temporary runtime input branch

RetroRun OS pins `8aea716d4c6f3299e2f5362a271b833fd6f75fd2` from `navy1978/retrorun`, branch `fix/n64-threaded-input`. The branch adds main-thread input polling for threaded Mupen64Plus-Next GLideN64, atomic input snapshots for core workers, synchronized evdev state copying, optional aggregate tracing, and safe shutdown ordering. False mode and other cores retain existing timing.

The pin also includes coordinated neon themes and the accepted DOS option, viewport and audio startup corrections. The pin includes earlier managed settings, viewport, startup loading, exit status, native effects and shutdown changes. The old OS runtime patches 001–009 must not be reapplied. Newer experimental duplicate-frame/loading changes remain outside this commit.

Validation: host runtime unit suite passes; both GO2 and SDL2 build from the exact commit plus its pinned rcheevos submodule using the existing ARM SDK. The vendor Mali libraries retain their existing linker symbol warnings. OS suite: 130 tests, 12 skipped, no failures. The subsequent `factory-20261108-sd2fix` full image includes the preceding `3df7cbee` pin and was accepted by the user on RG351MP. Threaded input was previously verified on RG351MP; long-session core/driver memory growth remains unresolved.

To change the temporary runtime, update both PKG_VERSION (immutable commit) and PKG_GIT_CLONE_BRANCH in the runtime recipe and rerun the runtime package tests/builds. Launcher changes and other pending OS work remain separate.

## Accepted portrait-video correction

The current branch pin also fixes a zero-sized GO2 viewport for portrait games
whose aspect matched the legacy reciprocal-display comparison. Native non-Tate
viewports now fit both orientations. MAME 2003-Plus already rotates internally
when the frontend declines SET_ROTATION, so the GO2 path no longer adds a second
portrait quarter-turn. Explicit Tate, other cores and the SDL path retain their
existing policy. 1941 on RG351MP was accepted after both fixes.

The actual rotation-policy regression and normal/fast-math viewport tests pass;
both GO2 and SDL2 binaries built with the existing ARM SDK. No new full OS image
was generated. The committed branch remains `fix/n64-threaded-input`; temporary
local investigation branches are not the OS source reference.

The seven launcher component recipes now use the clean source export
`1.0.0-rc.1-g0a7fedce8846` from launcher commit
`0a7fedce88464762088dfbb7eed8e4219f5f48f8` (1,418 files, archive SHA-256
`cff9cb1a96988d96ac80a3da3a7d8054f54d729eb9d9571c4d432a0432cf7e0d`).
This includes accepted artwork details, alphabetical systems, Demo Scene storage
selection/previews and Extra navigation. The source pins are ready for a future
build; the previously published factory image is not changed by this update.

Theme branch audit: `feature/osd-themes` at `e1fb80e` is an ancestor of the
current runtime pin. Its complete implementation is retained, with the later
`3023c8c` neon synchronization change on top: `retrorun`, `retrorun-blue` and
`retrorun-green`, plus the separate Classic option. The launcher exports
`RETRORUN_OSD_THEME`; the FE validates it and applies it before rendering workers
start. The palette/launch-override regression passes. No duplicate theme merge
is needed. Latest OS source/package suite: 132 tests, 12 skipped, no failures.
