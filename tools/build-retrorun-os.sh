#!/bin/bash
# Build the selected RetroRunOS profile, without unconditional package cleaning.
set -euo pipefail
cd "$(dirname "$0")/.."
usage() {
  printf 'Usage: %s [--device RG351P|RG351M|RG351V|RG351MP|RG353|RG503|RG552|RGARCD | --list-devices]\n' "${0##*/}"
}
device=${DEVICE:-RG351MP}
case "${1:-}" in
  "") ;;
  -h|--help) usage; exit 0 ;;
  --list-devices) printf '%s\n' 'RG351P  Anbernic RG351P/M' 'RG351V  Anbernic RG351V' 'RG351MP RG351MP/RG35, G350, RGB20S, XU10, R35S/R36S, D007 Plus' 'RG353 RG353M/P/V' 'RG503 RG503' 'RG552 RG552' 'RGARCD ARC-D'; exit 0 ;;
  --device)
    if [ "$#" -ne 2 ] || [ -z "$2" ]; then usage >&2; exit 2; fi
    device=$2 ;;
  *) usage >&2; exit 2 ;;
esac
case "$device" in
  RG351M) device=RG351P ;;
  RG35|G350|RGB20S|XU10|R35S|R36S|D007) device=RG351MP ;;
  RG353M|RG353P|RG353V) device=RG353 ;;
  RG351MP|RG351P|RG351V|RG353|RG503|RG552|RGARCD) ;;
  *) printf 'Unsupported RetroRun OS device: %s\n' "$device" >&2; exit 2 ;;
esac
export DISTRO=RetroRunOS PROJECT=Rockchip DEVICE="$device" ARCH=aarch64
export THREADCOUNT=${THREADCOUNT:-3}
export CONCURRENCY_MAKE_LEVEL=${CONCURRENCY_MAKE_LEVEL:-4}
export RETRORUN_OS_SDK=${RETRORUN_OS_SDK:-}
export RETRORUN_OS_SOURCE_CACHE=${RETRORUN_OS_SOURCE_CACHE:-}
export RETRORUN_OS_SSH_KEY=${RETRORUN_OS_SSH_KEY:-}
if [ -n "$RETRORUN_OS_SDK" ]; then
  sdk=$(realpath "$RETRORUN_OS_SDK")
  target="$PWD/build.RetroRunOS-${DEVICE}.aarch64"
  test -x "$sdk/bin/aarch64-libreelec-linux-gnueabi-g++"
  test -f "$sdk/aarch64-libreelec-linux-gnueabi/sysroot/usr/lib/libc.so.6"
  mkdir -p "$target"
  if [ ! -d "$target/toolchain" ]; then
    cp -a "$sdk" "$target/toolchain"
  fi
  # Copied CMake toolchain files contain donor paths; let the build engine
  # regenerate them against this checkout before configuring any package.
  for config in "$target/toolchain/etc/"cmake-*.conf; do
    if [ -f "$config" ] && ! grep -Fq "$target/toolchain" "$config"; then
      rm "$config"
    fi
  done
  touch "$target/.seeded"
  mkdir -p build.RetroRunOS-RK3326.aarch64
  if [ ! -e build.RetroRunOS-RK3326.aarch64/toolchain ]; then
    ln -s "../build.RetroRunOS-${DEVICE}.aarch64/toolchain" build.RetroRunOS-RK3326.aarch64/toolchain
  fi
  # A seeded Python may retain its donor RUNPATH. Resolve host SDK libraries
  # for this bootstrap check only; do not leak them into target execution.
  LD_LIBRARY_PATH="$target/toolchain/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
    "$target/toolchain/bin/python3" -c 'import jinja2, markupsafe, elftools'
  {
    printf 'SDK donor: %s\n' "$sdk"
    "$target/toolchain/bin/aarch64-libreelec-linux-gnueabi-g++" --version | head -n 1
    sha256sum "$target/toolchain/aarch64-libreelec-linux-gnueabi/sysroot/usr/lib/libc.so.6"
  } > "$target/sdk-manifest.txt"
fi
if [ -n "$RETRORUN_OS_SSH_KEY" ]; then
  test -f "$RETRORUN_OS_SSH_KEY"
  ssh-keygen -lf "$RETRORUN_OS_SSH_KEY" >/dev/null
fi
exec ./scripts/image mkimage
