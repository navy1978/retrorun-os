# RetroRun OS

<p align="center">
  <img src="distributions/RetroRunOS/splash/splash-640.png" alt="RetroRun OS boot logo" width="360">
</p>

**RetroRun OS is a lightweight Linux firmware for retro handhelds.** It is
designed for quick startup, responsive controller navigation and efficient
emulation. RetroRun Launcher provides the SDL2 interface, and RetroRun FE
runs games with libretro cores selected for each hardware profile.

RetroRun OS is built on [AmberELEC](https://github.com/AmberELEC/AmberELEC)
and inherits its build system and much of its Rockchip hardware support.
Its launcher, in-game menus and day-to-day workflow are developed separately
around RetroRun. See [upstream provenance](docs/retrorun-os/upstream-provenance.md)
for component credits.

## Supported handhelds and downloads

Download the `.img.gz` for your model to make a fresh microSD installation.
The table links to the **1.0.1** images. For newer versions, see the
[latest stable release](https://github.com/navy1978/retrorun-os/releases/latest).

| Manufacturer | Models | Image profile | Download |
| --- | --- | --- | --- |
| Anbernic | RG351P, RG351M | `RG351P` | [RG351P / RG351M](https://github.com/navy1978/retrorun-os/releases/download/v1.0.1/RetroRunOS-RG351P.aarch64-1.0.1.img.gz) |
| Anbernic | RG351V | `RG351V` | [RG351V](https://github.com/navy1978/retrorun-os/releases/download/v1.0.1/RetroRunOS-RG351V.aarch64-1.0.1.img.gz) |
| Anbernic | RG351MP | `RG351MP` | [RG351MP](https://github.com/navy1978/retrorun-os/releases/download/v1.0.1/RetroRunOS-RG351MP.aarch64-1.0.1.img.gz) |
| Anbernic | RG353M, RG353P, RG353V | `RG353` | [RG353 family](https://github.com/navy1978/retrorun-os/releases/download/v1.0.1/RetroRunOS-RG353.aarch64-1.0.1.img.gz) |
| Anbernic | RG503 | `RG503` | [RG503](https://github.com/navy1978/retrorun-os/releases/download/v1.0.1/RetroRunOS-RG503.aarch64-1.0.1.img.gz) |
| Anbernic | RG552 | `RG552` | [RG552](https://github.com/navy1978/retrorun-os/releases/download/v1.0.1/RetroRunOS-RG552.aarch64-1.0.1.img.gz) |
| Anbernic | RG ARC-D | `RGARCD` | [RG ARC-D](https://github.com/navy1978/retrorun-os/releases/download/v1.0.1/RetroRunOS-RGARCD.aarch64-1.0.1.img.gz) |

The image filename starts with `RetroRunOS-<profile>.aarch64-`. If RetroRun OS
is already installed, use **Updates → Check for updates** in RetroRun Launcher.
See the [quick start](docs/retrorun-os/quick-start.md) for installation and first boot.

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
