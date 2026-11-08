# RG351MP package audit

The build selects 157 package names (including the on-demand rclone utility). The retained
set includes the union of target, host, init, bootstrap and unpack dependencies
for `image` and the parallel build scheduler, with the seeded-SDK shortcut
**disabled** during evaluation. Local RetroRun/hardware recipes take precedence.
Shared base recipes and files explicitly imported by retained build code remain.
The evaluated definitions are recorded in
`distributions/RetroRunOS/package-closure.json`.

521 unselected global recipe directories and seven obsolete tracked component
archives were removed: 176,191,993 source bytes. Untracked local experiments were
left alone. Wayland, Weston, X11, EmulationStation and unrelated emulator/tool
recipes are excluded. The old ES/Yabadabadoo integration tests and documentation
were removed with the feature they tested; Saturn uses YabaSanshiro.

Wayland is absent from both the complete build dependency closure and the
assembled target filesystem. SDL2 uses KMS/DRM. `libxml2` and host Python remain
because build tools need them; their names do not imply a desktop or target
Python installation. The image validator rejects target Python and the old
frontends and checks ELF shared-library dependencies.

This cleanup targets the current RG351MP/aarch64 profile, including its compiler
bootstrap dependencies. Adding hardware/features later requires adding and
validating their recipe closure. Remaining shared build/hardware sources retain
upstream attribution and licensing.

Deleting unselected recipes reduces source size rather than installed image size:
the previous image already excluded those packages. The large installed files
are principally the Mali driver, supported emulator cores, multimedia codecs,
MuPDF and hardware databases. Required resources, licenses and supported cores
are retained. Full source toolchain bootstrap remains a separate validation gate;
seeded-SDK image success does not prove it.

Validation after pruning: 92 OS tests passed. The build engine resolves a full
175-step image/toolchain plan without the seeded-SDK shortcut and without missing
dependencies. The actual clean-source toolchain compile is not claimed. The global
`packages` tree decreased from approximately 17 MiB to 2.3 MiB. Required font and
PCI build helpers moved out of the old X11 namespace.

The runtime package builds both GO2 and SDL2 from commit
`e2b5fae499976b5623f3e2f81137916146417b02` on `fix/n64-threaded-input`.
This includes the accepted asynchronous N64 input and clean-shutdown fixes.
The historical OS runtime patch stack is already incorporated in these sources
and is no longer applied. Experimental duplicate-frame/loading work is excluded. GO2 is the default (`retrorun` links to `retrorun-go2`); SDL2 remains an
explicit Advanced options alternative. The OS sets `retrorun_osd_theme = retrorun`;
the standalone OSD keeps Classic by default. Native GO2 requires libevdev and
OpenAL, so those two shared recipes are retained again. The evaluated all-mode
closure contains 157 package names; these dependencies are required runtime
components, rather than leftover display stacks. The factory Flycast catalog
profile is `best_performance`.

After the dual-runtime change, 95 OS tests passed, including actual package
installation fixtures for both binaries and the default symlink. Both runtime
variants build against the available ARM SDK. This does not claim a new full
image build or a clean-source toolchain bootstrap.

The rclone backup candidate adds one standalone ARM64 executable (1.75.2,
SHA-256 pinned official archive), not a resident service or Go toolchain.
Remote configuration is imported privately, never shipped in the image.
