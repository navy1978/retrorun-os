# RetroRun OS

A lightweight Linux system for retro handhelds, built around the SDL2 RetroRun
Launcher and the RetroRun libretro runtime. The current hardware reference is
the Anbernic RG351MP (RK3326, 640×480).

## 1.0.0-rc.1 preparation

This source tree prepares the first 1.0 release candidate. A version string is
not proof of a successful image build: fresh-card boot, update/data preservation
and hardware regression tests remain release gates. The currently tested device
can still use staged development binaries until the complete image is rebuilt.

The launcher provides controller-first game browsing, favorites/activity,
settings, diagnostics, manuals, file management and optional Archive/Media
browsing. OS-owned backend components handle library/configuration policy,
scraping, core selection, accounts, downloads and system operations. The GUI
owns SDL, input, navigation and presentation. RetroRun executes games separately.

User content lives on GAMES; no game ROMs or proprietary BIOS files are bundled.
Optional externally imported scripts are not included in these source exports.

- [Build and image validation](README.retrorun-os.md)
- [Checklist](docs/retrorun-os/checklist.md)
- [Systems and storage](docs/retrorun-os/systems.md)
- [Upstream provenance and retained dependencies](docs/retrorun-os/upstream-provenance.md)
- [Licenses](LICENSE.md)

RetroRun OS has its own interface and product identity. Its build infrastructure,
hardware support and some package recipes derive from AmberELEC and its upstream
projects. Those origins and their notices are retained; this is not an official
AmberELEC release.
