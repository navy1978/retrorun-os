# RG351MP package audit

The build selects 154 package names from 684 available definitions. The retained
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

The consolidated OSD build selects the SDL2 runtime from the pinned
`feature/osd-themes` branch. The OS sets `retrorun_osd_theme = retrorun`; the
standalone runtime keeps Classic by default. Runtime-specific libevdev/OpenAL
dependencies are dropped; the evaluated closure is refreshed for this profile.
