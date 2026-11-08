# Temporary runtime input branch

RetroRun OS pins `3df7cbee19899aa5836f19e7e5e4d8e09ee127ed` from `navy1978/retrorun`, branch `fix/n64-threaded-input`. The branch adds main-thread input polling for threaded Mupen64Plus-Next GLideN64, atomic input snapshots for core workers, synchronized evdev state copying, optional aggregate tracing, and safe shutdown ordering. False mode and other cores retain existing timing.

The pin also includes coordinated neon themes and the accepted DOS option, viewport and audio startup corrections. The pin includes earlier managed settings, viewport, startup loading, exit status, native effects and shutdown changes. The old OS runtime patches 001–009 must not be reapplied. Newer experimental duplicate-frame/loading changes remain outside this commit.

Validation: host runtime unit suite passes; both GO2 and SDL2 build from the exact commit plus its pinned rcheevos submodule using the existing ARM SDK. The vendor Mali libraries retain their existing linker symbol warnings. OS suite: 130 tests, 12 skipped, no failures. The subsequent `factory-20261108-sd2fix` full image includes this exact pin and was accepted by the user on RG351MP. Threaded input was previously verified on RG351MP; long-session core/driver memory growth remains unresolved.

To change the temporary runtime, update both PKG_VERSION (immutable commit) and PKG_GIT_CLONE_BRANCH in the runtime recipe and rerun the runtime package tests/builds. Launcher changes and other pending OS work remain separate.
