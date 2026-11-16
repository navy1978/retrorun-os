#!/bin/bash
# Build the selected RG351MP or RG351P/M minimal profile, without unconditional package cleaning.
set -euo pipefail
cd "$(dirname "$0")/.."
export DISTRO=RetroRunOS PROJECT=Rockchip DEVICE=${DEVICE:-RG351MP} ARCH=aarch64
case "$DEVICE" in RG351MP|RG351P) ;; *) echo "Unsupported RetroRun OS device: $DEVICE" >&2; exit 2;; esac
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
