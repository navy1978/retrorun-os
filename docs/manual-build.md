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

From the OS checkout, export a clean, committed launcher checkout with:

```sh
python3 tools/export-retrorun-components.py /path/to/retrorun-launcher
python3 -m unittest discover -s tests/retrorun-os -q
```

The exporter includes only Git-tracked source, records the exact launcher
commit and file hashes in `SOURCE-MANIFEST.json`, produces a deterministic
archive and updates all seven recipe pins. Review the archive and recipe
changes together. Synchronize this coherent OS source to Linux before building;
`CUSTOM_GIT_HASH` must identify the source actually used, not an older VM HEAD.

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
