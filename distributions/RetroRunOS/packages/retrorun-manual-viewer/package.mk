# Independent backend: no SDL, UI assets or resident systemd service.
PKG_NAME="retrorun-manual-viewer"
PKG_VERSION="1.0.0-rc.1-g0d2aa814c931"
PKG_LICENSE="AGPL-3.0-or-later"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="12411425b150ef1869cb43a456678e9e9a82d2b05d2c075c3d8d6d127c77f8fc"
PKG_DEPENDS_TARGET="toolchain mupdf"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="On-demand bounded MuPDF manual rendering"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DCMAKE_BUILD_TYPE=Release -DMUPDF_SOURCE=${SYSROOT_PREFIX}/usr -DMUPDF_LIBRARY_DIR=${SYSROOT_PREFIX}/usr/lib"
configure_package() {
  PKG_CMAKE_SCRIPT="${PKG_BUILD}/components/manual-viewer/CMakeLists.txt"
}
pre_configure_target() {
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/share/licenses/retrorun-manual-viewer"
  cp retrorun-manual-viewer "${INSTALL}/usr/bin/"
  cp "$(get_build_dir mupdf)/COPYING" "${INSTALL}/usr/share/licenses/retrorun-manual-viewer/COPYING"
}
