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

## Device support

| Handheld | Build target | Status |
| --- | --- | --- |
| Anbernic RG351P / RG351M | `RG351P` | Shared image. The RG351P has been used for hardware testing. |
| Anbernic RG351V | `RG351V` | Separate image. The RC8 image passed a hardware test. |
| Anbernic RG351MP | `RG351MP` | Separate image. |

The **1.0.0** firmware is in release-candidate testing. See the [device roadmap](docs/retrorun-os/devices.md)
for additional AmberELEC models and the [quick start](docs/retrorun-os/quick-start.md)
for installation and first boot.

## Features

- System and game browsing, favorites, activity and save-slot selection.
- System-wide settings and per-game overrides for supported cores.
- Metadata scraping by ROM identity or user-selected title, plus RetroAchievements integration.
- Local game manuals with a lightweight MuPDF viewer.
- File management, archive extraction, diagnostics and backup/restore tools.
- A generic Internet Archive browser with explicit, user-selected downloads.
- Optional Media playback through mpv, M3U playlists and cached XMLTV EPG.
- Download-only Demo Scene videos, Free Games and the Emulator Test Suite.
- A separate first-start preparation screen, then a compact logo and image
  diagnostics on normal boots; see [boot presentation](docs/retrorun-os/boot-screen.md).

New installations start with Neon Red, Case artwork, UI sounds enabled and a target audio volume of 90%.

## Architecture

[RetroRun Launcher](https://github.com/navy1978/retrorun-launcher) owns the SDL2
interface, controller input and navigation. Separately built backend components
handle configuration, library policy and platform operations. On-demand workers
handle tasks such as scraping, downloads and account services.

[RetroRun](https://github.com/navy1978/retrorun) runs games in a separate process.
Media uses an external mpv process; manual rendering uses a separate MuPDF helper.
The launcher returns to browsing when playback or a game ends.

## Installation and user data

Write the image for your model to a microSD card. Flashing erases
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
The [Firmware release workflow](.github/workflows/firmware-release.yml) builds
and verifies an image and update archive for each device. Successful builds
are collected in a draft release.

### Which project should I build?

| Project | Output | Instructions |
| --- | --- | --- |
| RetroRun OS | Device-specific SD image and update archive | [Linux image build](docs/manual-build.md) |
| RetroRun Launcher | SDL interface, shared backend and on-demand workers | [Launcher source](https://github.com/navy1978/retrorun-launcher) |
| RetroRun | Standalone libretro runtime, GO2 and SDL2 variants | [Runtime source](https://github.com/navy1978/retrorun) |

For an image matching the tested firmware, use the component versions and hashes
in this repository's package recipes. A desktop launcher or standalone runtime
build does not produce an operating-system image. See
[release validation](docs/retrorun-os/release-validation.md) before distributing a build.

## Licenses and credits

See [licenses](LICENSE.md) and [third-party provenance](docs/retrorun-os/upstream-provenance.md)
for the retained build, hardware, library and artwork notices.
