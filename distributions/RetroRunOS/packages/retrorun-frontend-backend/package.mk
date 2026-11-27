# Portable shared backend: no SDL, fonts, assets or resident daemon.
PKG_NAME="retrorun-frontend-backend"
PKG_VERSION="1.0.0-rc.1-gd5f63b2b5bfc"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="74dd257caa362f2e84f011814d53f28629c2aecc0af7ae6e0d499d272a8c3c6f"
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
