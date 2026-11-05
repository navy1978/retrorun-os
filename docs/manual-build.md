# Manual RG351MP image build

The complete OS image is built on Linux. macOS can start the Linux VM build
through SSH; the native macOS launcher build is not a firmware image build.

## Linux VM, existing configured checkout

```sh
cd /path/to/retrorun-os
export RETRORUN_OS_SDK=/path/to/compatible/toolchain
export RETRORUN_OS_SOURCE_CACHE=/path/to/source-cache
export THREADCOUNT=2 CONCURRENCY_MAKE_LEVEL=3
export OS_VERSION=1.0 ADDON_VERSION=1.0 LIBREELEC_VERSION=1.0.0-rc.1
export CUSTOM_VERSION="1.0.0-rc.1-test-$(date +%Y%m%d-%H%M)"
export CUSTOM_GIT_HASH="$(git rev-parse HEAD)"
./tools/build-retrorun-os.sh 2>&1 | tee build-manual.log
```

Enable `set -o pipefail` in bash before the command to propagate build errors.
The SDK/source-cache variables are optional for a full source toolchain build;
that path takes substantially longer and is not covered by the donor-SDK tests.
An optional `RETRORUN_OS_SSH_KEY=/path/to/public-key.pub` installs a public test
SSH key. Never provide a private key or commit local credentials.

Outputs are in `target/`: `.img.gz` for flashing a card, `.tar` for an installed
system update. Inspect the exit status before using output from an earlier run.

```sh
python3 tools/check-retrorun-os-root.py build.RetroRunOS-RG351MP.aarch64/image/system
python3 tools/check-retrorun-os-root.py build.RetroRunOS-RG351MP.aarch64/initramfs --initramfs
gzip -t target/RetroRunOS-RG351MP.aarch64-$CUSTOM_VERSION.img.gz
sha256sum target/RetroRunOS-RG351MP.aarch64-$CUSTOM_VERSION.img.gz
```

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
component snapshot, update the version/hash of all seven component recipes,
and audit/test it before an image build. Never copy development binaries into
an assembled release image as a substitute for that source update.

Flash a backed-up or spare SD using the `.img.gz`. Flashing replaces its contents.
Hardware first-boot testing is still required after software validation.

## Arcade / Neo Geo integration checkpoint

The new FBNeo, MAME 2003 Plus, NeoCD and Beetle NeoPop recipes have compiled
for RG351MP. Their core-option catalogs still require an audit before building
the next image. FBNeo did not publish options in the default metadata-only
probe mode; investigate its initialization requirements rather than bypassing
catalog verification. This integration checkpoint is not an image-ready release.

The launcher directory-selection changes also require exporting a new component
source snapshot and updating the component recipe pins before the next image.
