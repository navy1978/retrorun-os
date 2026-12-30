# Reuse the pinned AmberELEC upstream source and its option identity patches.
. "${ROOT}/packages/games/libretro/flycast/package.mk"
PKG_LICENSE="GPL-2.0"
PKG_NEED_UNPACK="${ROOT}/packages/games/libretro/flycast/package.mk"
PKG_CMAKE_OPTS_TARGET="-DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DLIBRETRO=ON -DUSE_GLES=ON \
  -DUSE_VULKAN=OFF -DUSE_OPENMP=OFF -DUSE_LUA=OFF -DUSE_BREAKPAD=OFF \
  -DUSE_HOST_LIBZIP=ON -DENABLE_CTEST=OFF -DBUILD_TESTING=OFF"
pre_configure_target() {
  if [ "${DEVICE}" = RG351MP ]; then
    PKG_CMAKE_OPTS_TARGET+=" -DUSE_VULKAN=ON"
  fi
  sed -i 's/"reicast"/"flycast"/g' "${PKG_BUILD}/shell/libretro/libretro_core_option_defines.h"
  sed -i 's/RETRO_PIXEL_FORMAT_XRGB8888/RETRO_PIXEL_FORMAT_RGB565/g' "${PKG_BUILD}/shell/libretro/libretro.cpp"
}

makeinstall_target() {
  mkdir -p "${INSTALL}/usr/lib/libretro" "${INSTALL}/usr/share/licenses/flycast"
  cp flycast_libretro.so "${INSTALL}/usr/lib/libretro/"
  cp "${PKG_BUILD}/LICENSE" "${INSTALL}/usr/share/licenses/flycast/COPYING"
}
