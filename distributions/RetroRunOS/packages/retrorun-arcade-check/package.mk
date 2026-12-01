# Source export based on launcher 42ea9300; see SOURCE-MANIFEST.json.
# Independent backend: no SDL, UI assets, network client or resident service.
PKG_NAME="retrorun-arcade-check"
PKG_VERSION="1.0.0-rc.1-g42ea9300298e"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="b0dec76451e2ad32a22104bf80be39fc428ca75e3ca21f16b2c844fa0e38b6ad"
PKG_DEPENDS_TARGET="toolchain pugixml libarchive openssl zlib"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="On-demand source-matched arcade DAT and CRC preflight"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release"
configure_package() {
  PKG_CMAKE_SCRIPT="${PKG_BUILD}/components/arcade-check/CMakeLists.txt"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/share/licenses/retrorun-arcade-check"
  cp retrorun-arcade-check "${INSTALL}/usr/bin/"
  mkdir -p "${SYSROOT_PREFIX}/usr/lib/retrorun-build"
  cp "${PKG_BUILD}/tools/compile-arcade-dat.py" "${SYSROOT_PREFIX}/usr/lib/retrorun-build/"
  cp "${PKG_BUILD}/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-arcade-check/COPYING"
}
