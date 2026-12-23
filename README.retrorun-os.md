# Building RetroRun OS

RetroRun OS is derived from [AmberELEC](https://github.com/AmberELEC/AmberELEC),
whose build system, package infrastructure and device integration form its foundation.
RetroRun OS is independently maintained; upstream authorship and license notices are retained.

See the [project overview](README.md) for the current product and release status.
Firmware releases include a flashable `.img.gz` and an update `.tar` for each
device. The [Firmware release workflow](.github/workflows/firmware-release.yml)
runs the same image checks for RG351P, RG351V and RG351MP before collecting the
artifacts into a draft release. Test first boot and a firmware update on the
target device before publishing a candidate.

## Build on Linux

The inherited full source path first bootstraps the generic RK3326 SDK. This
path is not validated by the initial donor-SDK image build. With the upstream
Linux build prerequisites installed:

```sh
DISTRO=RetroRunOS PROJECT=Rockchip DEVICE=RK3326 ARCH=aarch64 ./scripts/build toolchain
./tools/build-retrorun-os.sh
```

An explicit development mode copies an existing compatible RG351MP SDK into
an isolated build directory, reusing host tools and compiler/libc runtimes while
rebuilding target packages, kernel and U-Boot:

```sh
RETRORUN_OS_SDK=/path/to/compatible/toolchain \
RETRORUN_OS_SOURCE_CACHE=/path/to/existing/sources \
RETRORUN_OS_SSH_KEY=/path/to/developer.pub \
./tools/build-retrorun-os.sh
```

The source cache is copied per package before use; donor sources/SDK are not
modified. SDK mode is a development shortcut and depends on the donor compiler
wrappers remaining usable. It is not a self-contained redistributable SDK or a
claim of clean-source reproducibility. The generated sdk-manifest records its
compiler/libc. Default concurrency is three packages with four jobs each.

The component source archive records its base launcher commit and SHA-256 in
each package recipe. Release exports are verified against that commit; reviewed
working-tree candidates instead include SOURCE-MANIFEST.json with every file hash
and an explicit snapshot flag, without claiming the changes are committed. The local source archive allows private builds without
embedding GitHub credentials. The runtime is pinned independently to its public
source commit.

SSH/SFTP accepts user `root` with the default password `retrorun`.
Public-key authentication remains supported: supply a public key while building,
or place ssh_authorized_keys on the FAT boot partition before first boot.
SFTP uses the existing OpenSSH service on port 22; ROMs are in `/storage/roms`.
Change the default password with `passwd` when needed; normal setup preserves
the password stored in writable storage. Wi-Fi uses ConnMan through the launcher Settings interface. For first-boot connectivity, an optional `wifi.config` on the
boot FAT is copied once into ConnMan's writable configuration:

```ini
[service_home]
Type=wifi
Name=YOUR_SSID
Passphrase=YOUR_WIFI_PASSWORD
```

Keep that local provisioning file outside Git. The selected firmware supports the test MT7601U USB adapter.

## RC image validation

New images use private ext4 storage plus desktop-readable exFAT GAMES. First
boot creates GAMES and restarts with a setup screen. Existing ext4 cards are not
implicitly migrated. Use a separate test SD and preserve user data. Building does
not flash a card. Kernel/U-Boot changes require real RG351MP boot validation.

The short power-button action requests suspend; a long press requests poweroff.
Launcher suspend/wake has been tested; game suspend and extended sleep still require
hardware validation. SD2 storage policies are implemented; validate card selection
and foreign-card handling on the release image before relying on them.

Before publishing the RC, verify:

- Source archive hashes and matching GUI/backend/worker pins; no development bind
  mounts or private SDK paths in the installed package closure.
- Complete license installation and image package/core manifest.
- First boot, GAMES provisioning, network settings, SSH/SFTP and clean poweroff.
- Library, favorites/history, settings persistence, core/state selection and
  game launch/return, including failure paths without data loss.
- Scraping, accounts, local manuals, file/archive operations, backup and Media/EPG.
- Physical audio/input, display handoff and battery behavior.

Use the checks under `tests/retrorun-os` and the root-image validator in `tools`.
Tests exercising the inherited shell wrappers require GNU tools, as on Linux.
The RC source snapshot is not a full-image validation result. Historical alpha
measurements are not RC boot/performance evidence. Record actual build and
hardware results before claiming readiness for final 1.0.0.

## Packaged runtime

The runtime recipe pins its own source revision independently of the launcher.
It builds native GO2 and SDL2 executables. `/usr/bin/retrorun` points to
`retrorun-go2`, the default used by the configured systems; `retrorun-sdl2`
is also installed. Consult `distributions/RetroRunOS/packages/retrorun/package.mk`
for the authoritative revision and package patches.

See the [complete build guide](docs/manual-build.md) and
[release validation checklist](docs/retrorun-os/release-validation.md).
