# Build a RetroRun OS image on Linux

The complete OS image is built on Linux. macOS can start the Linux VM build
through SSH; the native macOS launcher build is not a firmware image build.

The image pipeline is derived from AmberELEC. See the
[upstream source](https://github.com/AmberELEC/AmberELEC) and the retained
[provenance notices](retrorun-os/upstream-provenance.md).

## Host and source preparation

Use a Linux checkout on a filesystem with normal Unix permissions, symlinks and
adequate space for the SDK, source cache, package builds and image verification.
The validated candidate builds used a Linux VM with an existing compatible
RG351MP AArch64 SDK. Run the inherited dependency checker on that build host:

```sh
git clone https://github.com/navy1978/retrorun-os.git
cd retrorun-os
DISTRO=RetroRunOS PROJECT=Rockchip DEVICE=RG351MP ARCH=aarch64 ./scripts/checkdeps
```

The checker can offer to install missing host tools. Repository access requires
normal Git authentication while the source is private; keep credentials out of
clone URLs, logs and configuration committed to the project.

An arbitrary AArch64 compiler is insufficient: the SDK must contain the matching
target libc, headers and required target packages. Existing compiler wrappers
must remain usable at their referenced locations. This build does not validate
every donor SDK or a clean toolchain bootstrap.

## Linux VM, existing configured checkout

```sh
set -euo pipefail
cd /path/to/retrorun-os
export RETRORUN_OS_SDK=/path/to/compatible/toolchain
export RETRORUN_OS_SOURCE_CACHE=/path/to/source-cache
export THREADCOUNT=2 CONCURRENCY_MAKE_LEVEL=3
export OS_VERSION=1.0 ADDON_VERSION=1.0 LIBREELEC_VERSION=1.0.0-rc.1
export CUSTOM_VERSION="1.0.0-rc.1-test-$(date +%Y%m%d-%H%M)"
export CUSTOM_GIT_HASH="$(git rev-parse HEAD)"
test -z "$(git status --porcelain)" || {
  echo 'Use a clean revision, or explicitly record and verify a reviewed source snapshot.' >&2
  exit 1
}
./tools/build-retrorun-os.sh --device RG351MP 2>&1 | tee build-manual.log
```

Enable `set -o pipefail` in bash before the command to propagate build errors.
The SDK/source-cache variables are optional for a full source toolchain build;
that path takes substantially longer and is not covered by the donor-SDK tests.
An optional `RETRORUN_OS_SSH_KEY=/path/to/public-key.pub` installs a public test
SSH key. Never provide a private key or commit local credentials.

Outputs are in `target/`: `.img.gz` for flashing a card, `.tar` for an installed
system update. Inspect the exit status before using output from an earlier run.
Run `./tools/build-retrorun-os.sh --list-devices` to see the build targets.
Use `--device RG351P` for RG351P/M, `--device RG351V` for RG351V, or
`--device RG351MP` for the shared RG351MP image. The shared image follows
AmberELEC's RK3326 device grouping for RG35, G350, RGB20S, XU10, R35S,
R36S and D007 Plus. The build tool also accepts those model names as
aliases. A first boot on each device is required to validate hardware.
The existing `DEVICE=RG351P` form also works. Commands below use RG351MP as an
example. Substitute the build target in the directory and image filenames.
Record the source revision or reviewed source manifest, SDK/compiler identity,
image version and final SHA-256 alongside the artifact. Never label a dirty
working tree using only an older Git HEAD as its provenance.

```sh
python3 tools/check-retrorun-os-root.py build.RetroRunOS-RG351MP.aarch64/image/system
python3 tools/check-retrorun-os-root.py build.RetroRunOS-RG351MP.aarch64/initramfs --initramfs
gzip -t target/RetroRunOS-RG351MP.aarch64-$CUSTOM_VERSION.img.gz
sha256sum target/RetroRunOS-RG351MP.aarch64-$CUSTOM_VERSION.img.gz
```

These commands inspect staging. Before delivery, also inspect the generated
disk image: compare its KERNEL/SYSTEM with the update payload, extract SYSTEM
for dependency/core validation, and confirm the kernel actually embeds the new
initramfs, logo and init script. The actual FAT `extlinux.conf` must contain the
expected boot options. See [the validation checklist](retrorun-os/release-validation.md).

Core catalog checks must pass. New/rebuilt cores need a metadata-only option
probe and corresponding hashes in the catalog manifest before assembling an
image; do not bypass the checks.

## Starting from macOS

Use SSH to run the same commands in the VM, then SCP the image and checksum
back to the Mac. The VM must remain running; a detached build/log is suitable
for long builds. `shasum -a 256 -c FILE.sha256` verifies the downloaded image.

The OS builds launcher/services from the pinned source archive in
`distributions/RetroRunOS/sources/retrorun-components/`. Editing a separate
launcher checkout does not automatically update that archive. Export the new
component snapshot, update the version/hash of all eight component recipes,
and audit/test it before an image build. Never copy development binaries into
an assembled release image as a substitute for that source update.

From the OS checkout, export a clean, committed launcher checkout with:

```sh
python3 tools/export-retrorun-components.py /path/to/retrorun-launcher
python3 -m unittest discover -s tests/retrorun-os -q
```

The exporter includes only Git-tracked source, records the exact launcher
commit and file hashes in `SOURCE-MANIFEST.json`, produces a deterministic
archive and updates all eight recipe pins. Review the archive and recipe
changes together. Synchronize this coherent OS source to Linux before building;
`CUSTOM_GIT_HASH` must identify the source actually used, not an older VM HEAD.

The current GUI requires frontend-backend **ABI 7**. Deploy/build the pair from
the same component export; copying only a new GUI over an older library can
cause memory corruption. The OS exporter updates all eight component recipes
together. The separate RetroRun runtime is pinned by its own recipe, including
any distribution patches; it is not selected from an arbitrary branch tip.

Normal image builds compile the pinned components and media stack. Development
bind mounts, `/tmp` player wrappers, copied test binaries and manual per-channel
audio offsets are not substitutes for packaging the corresponding source.

Flash a backed-up or spare SD using the `.img.gz`. Flashing replaces its contents.
Hardware first-boot testing is still required after software validation.

## Arcade / Neo Geo integration checkpoint

FBNeo, MAME 2003 Plus, NeoCD and Beetle NeoPop compile for RG351MP.
Isolated initialization captures 17/38/6/1 general options respectively;
FBNeo/MAME patches publish defaults before content, preserving game-time options.
The factory image now includes 23 strictly validated core/catalog pairs, including
ReARMed and Next. The installed candidates
passed user testing, including Neo Geo, Neo Geo CD and the rebuilt PSP core.
This does not replace first-boot validation of the next complete image.

Before the next full image, verify the current launcher component snapshot,
recipe pins and coherent source provenance on the build host. The separate core
update is not a new OS image.
