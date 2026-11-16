# RetroRun OS

A lightweight Linux operating system for retro handhelds, built around
**RetroRun Launcher** and the **RetroRun libretro runtime**. Designed for fast,
controller-first navigation with a small, readable SDL2 interface.

**RetroRun OS is derived from [AmberELEC](https://github.com/AmberELEC/AmberELEC).**
Its build system, package infrastructure and much of the Rockchip/RG351MP
boot, kernel and hardware integration come from AmberELEC and its upstreams.
RetroRun OS adds its own launcher, runtime integration and selected system
services. It is an independently maintained distribution. Original authorship,
copyright headers and component licenses are retained; see
[upstream provenance](docs/retrorun-os/upstream-provenance.md).

The current reference device is the **Anbernic RG351MP**: RK3326, 640×480.
Other devices are not yet validated for this release.

## Release status

**1.0.0-rc.1** is a release candidate, not the final 1.0 release.
Complete RG351MP candidates have been built and passed automated image,
shared-library and core-catalog checks. The preceding candidate received positive
physical feedback; the latest first-boot/cursor refinements still require their
own clean-card test. RC status does not certify every core, stream or device.

## Features

- System and game browsing, favorites, activity and save-slot selection.
- System-wide settings and per-game overrides for supported cores.
- Scraping and RetroAchievements integration.
- Local game manuals with a lightweight MuPDF viewer.
- File management, archive extraction, diagnostics and backup/restore tools.
- A generic Internet Archive browser with explicit, user-selected downloads.
- Optional Media playback through mpv, M3U playlists and cached XMLTV EPG.
- Download-only Demo Scene videos, Free Games and the Emulator Test Suite.
- A separate first-start preparation screen, then a compact logo and image
  diagnostics on normal boots; see [boot presentation](docs/retrorun-os/boot-screen.md).

The interface uses a dark background, white text, red focus indicators and gold
status accents, with layouts optimized for the handheld display.

## Architecture

[RetroRun Launcher](https://github.com/navy1978/retrorun-launcher) owns the SDL2
interface, controller input and navigation. Separately built backend components
handle configuration, library policy and platform operations. On-demand workers
handle tasks such as scraping, downloads and account services.

[RetroRun](https://github.com/navy1978/retrorun) runs games in a separate process.
Media uses an external mpv process; manual rendering uses a separate MuPDF helper.
The launcher returns to browsing when playback or a game ends.

## Installation and user data

The RG351MP image is intended to be written to a microSD card. Flashing erases
the selected card: back up your data or use a separate test card.
First boot prepares the desktop-readable **GAMES** partition and restarts.
ROM folders are available under `/storage/roms` on the device.

RetroRun OS does not include game ROMs, proprietary BIOS files, personal accounts
or media playlists. Users supply their own content. External BIOS/manual download
scripts are not distributed with the project.

## Development and support

- [Build instructions and image validation](README.retrorun-os.md)
- [Development checklist](docs/retrorun-os/checklist.md)
- [Systems and storage](docs/retrorun-os/systems.md)
- [Report a RetroRun OS issue](https://github.com/navy1978/retrorun-os/issues)

Full images are built on Linux using `tools/build-retrorun-os.sh`.
No automated release workflow is currently configured for this repository.

### Which project should I build?

| Project | Output | Instructions |
| --- | --- | --- |
| RetroRun OS | Complete RG351MP SD image and update archive | [Linux image build](docs/manual-build.md) |
| RetroRun Launcher | SDL interface, shared backend and on-demand workers | [Launcher source](https://github.com/navy1978/retrorun-launcher) |
| RetroRun | Standalone libretro runtime, GO2 and SDL2 variants | [Runtime source](https://github.com/navy1978/retrorun) |

For an image matching the tested firmware, use the component versions and hashes
in this repository's package recipes. A desktop launcher or standalone runtime
build does not produce an operating-system image. See
[release validation](docs/retrorun-os/release-validation.md) before distributing a build.

## Licenses and credits

See [licenses](LICENSE.md) and [third-party provenance](docs/retrorun-os/upstream-provenance.md)
for the retained build, hardware, library and artwork notices.
