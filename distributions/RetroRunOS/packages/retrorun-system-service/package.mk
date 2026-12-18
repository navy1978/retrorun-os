# Independent backend: no SDL, UI assets or resident systemd service.
PKG_NAME="retrorun-system-service"
PKG_VERSION="1.0.0-rc.1-g71f8a46e2625"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="0383bf573e65b95372daa7c9ab0e7a0ba5271d735219ea6b5317d71f9fc2e29a"
PKG_DEPENDS_TARGET="toolchain pugixml dbus alsa-lib curl openssl retrorun-manual-viewer libarchive expat zlib"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="On-demand network, audio and RetroAchievements account/activity backend"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release"
configure_package() {
  PKG_CMAKE_SCRIPT="${PKG_BUILD}/components/system-service/CMakeLists.txt"
}
pre_configure_target() {
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/share/licenses/retrorun-system-service"
  cp retrorun-system-service "${INSTALL}/usr/bin/"
  mkdir -p "${INSTALL}/usr/share/retrorun"
  cp "${PKG_BUILD}/resources/testsuite/test-roms.json" "${INSTALL}/usr/share/retrorun/"
  cp "${PKG_BUILD}/components/system-service/rcheevos-auth/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-system-service/rcheevos-MIT"
  cp "${PKG_BUILD}/components/system-service/licenses/libarchive-COPYING" "${INSTALL}/usr/share/licenses/retrorun-system-service/libarchive-COPYING"
  cp "${PKG_BUILD}/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-system-service/COPYING"
}
