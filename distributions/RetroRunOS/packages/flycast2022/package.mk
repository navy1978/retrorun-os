# Same low-end project historically packaged under multiple names.
# Resolve upstream master before a release; pin the reviewed commit for reproducibility.
. "${ROOT}/packages/games/libretro/flycast2022/package.mk"
PKG_VERSION="408ee72169d30040adbb7ef579ac93cc1e28ac54"
PKG_URL="${PKG_SITE}/archive/${PKG_VERSION}.tar.gz"
PKG_SHA256="48a7adc40d373c11f725d792a314c11850f60020cb242270b82f92be8449af1a"
PKG_NEED_UNPACK="${ROOT}/packages/games/libretro/flycast2022/package.mk"
PKG_LONGDESC="Flycast 2022 LE for low-power ARM handhelds"
pre_configure_target() {
  # getpid is declared by unistd on Linux as well as macOS.
  sed -i 's/^#ifdef __APPLE__$/#if !defined(_WIN32)/' core/deps/libzip/mkstemp.c core/deps/libzip/zip_close.c
  sed -i 's/^CFLAGS[[:space:]]*:=[[:space:]]*//' "${PKG_BUILD}/Makefile"
  sed -i 's/^CXXFLAGS[[:space:]]*:=[[:space:]]*//' "${PKG_BUILD}/Makefile"
  sed -i 's/^LDFLAGS[[:space:]]*:=[[:space:]]*//' "${PKG_BUILD}/Makefile"
  sed -i 's/define CORE_OPTION_NAME "reicast"/define CORE_OPTION_NAME "flycast2022"/' core/libretro/libretro_core_option_defines.h
  sed -i 's/"Flycast"/"Flycast 2022 LE"/g; s/RETRO_PIXEL_FORMAT_XRGB8888/RETRO_PIXEL_FORMAT_RGB565/g' core/libretro/libretro.cpp
  sed -i '/^static bool set_vulkan_hw_render()/,+2 s/retro_hw_render_callback hw_render;/retro_hw_render_callback hw_render{};/' core/libretro/libretro.cpp
}
make_target() {
  export BUILD_SYSROOT="${SYSROOT_PREFIX}"
  local vulkan=0
  case "${DEVICE}" in RK3326|RG351P|RG351V|RG351MP|RK3566|RG353|RG503|RGARCD) vulkan=1 ;; esac
  make ARCH=arm platform=arm64 HAVE_VULKAN="$vulkan" HAVE_OPENMP=0 FORCE_GLES=1 HAVE_LTCG=0 \
    GIT_VERSION="${PKG_VERSION:0:7}" CC="${CC}" CXX="${CXX}" SHARED="-shared" \
    LDFLAGS="${LDFLAGS}" ${MAKEFLAGS}
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/lib/libretro" "${INSTALL}/usr/share/licenses/flycast2022"
  cp flycast_libretro.so "${INSTALL}/usr/lib/libretro/flycast2022_libretro.so"
  cp LICENSE "${INSTALL}/usr/share/licenses/flycast2022/COPYING"
}
