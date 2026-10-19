# Keep the existing, pinned Flycast Low-End package and its core identity.
. "${ROOT}/packages/games/libretro/flycast2022/package.mk"
PKG_NEED_UNPACK="${ROOT}/packages/games/libretro/flycast2022/package.mk"

# The core's arm64 Makefile replaces environment LDFLAGS. Preserve the SDK's
# explicit sysroot/library paths, including when building with a seeded SDK.
make_target() {
  # OpenMP serves optional texture upscaling/software rendering, not this
  # profile's native GLES renderer. Avoid a libgomp dependency/thread pool.
  make ${PKG_MAKE_OPTS_TARGET} HAVE_OPENMP=0 CC="${CC}" CXX="${CXX}" \
       LDFLAGS="${LDFLAGS}" ${MAKEFLAGS}
}
