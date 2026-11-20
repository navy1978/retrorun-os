# Independent backend: no SDL, UI assets or resident systemd service.
PKG_NAME="retrorun-library-service"
PKG_VERSION="1.0.0-rc.1-gce46ceaa81c1"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="4181ef68af6beac2fbe23381981ad774cf77a18eb7d1a94b160e6f78af8edf1f"
PKG_DEPENDS_TARGET="toolchain pugixml"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="On-demand cached library search and measured activity completion"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release"
configure_package() {
  PKG_CMAKE_SCRIPT="${PKG_BUILD}/components/library-service/CMakeLists.txt"
}
pre_configure_target() {
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/share/licenses/retrorun-library-service"
  cp retrorun-library-service "${INSTALL}/usr/bin/"
  cp "${PKG_BUILD}/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-library-service/COPYING"
}
