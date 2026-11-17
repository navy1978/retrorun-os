# Portable shared backend: no SDL, fonts, assets or resident daemon.
PKG_NAME="retrorun-frontend-backend"
PKG_VERSION="1.0.0-rc.1-g2ed208bb11f4"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="19980c7a5b598c286120e8d3ba172373cc6d9ac5ab016ee1a0a0f7aad63dc2d7"
PKG_DEPENDS_TARGET="toolchain pugixml"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="SDL-free frontend policy, persistence, platform and media backend"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release"
configure_package() {
  PKG_CMAKE_SCRIPT="${PKG_BUILD}/components/frontend-backend/CMakeLists.txt"
}
pre_configure_target() {
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/lib" "${INSTALL}/usr/share/licenses/retrorun-frontend-backend"
  cp -a libretrorun-frontend-backend.so* "${INSTALL}/usr/lib/"
  mkdir -p "${SYSROOT_PREFIX}/usr/lib"
  cp -a libretrorun-frontend-backend.so* "${SYSROOT_PREFIX}/usr/lib/"
  cp "${PKG_BUILD}/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-frontend-backend/COPYING"
  cp "${PKG_BUILD}/components/system-service/rcheevos-auth/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-frontend-backend/rcheevos-MIT"
}
