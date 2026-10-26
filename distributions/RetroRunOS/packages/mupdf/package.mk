PKG_NAME="mupdf"
PKG_VERSION="1.28.5"
PKG_SHA256="98a5c10cda20c3992cdf76ff6b2a1149c32bd79cc796d3f703230b1185b7e934"
PKG_LICENSE="AGPL-3.0-or-later"
PKG_SITE="https://mupdf.com"
PKG_URL="https://mupdf.com/downloads/archive/mupdf-${PKG_VERSION}-source.tar.gz"
PKG_SOURCE_DIR="mupdf-${PKG_VERSION}-source"
PKG_DEPENDS_TARGET="toolchain"
PKG_TOOLCHAIN="manual"
configure_target() { :; }
make_target() {
  make build=release OUT=build/retrorun CC="${CC}" CXX="${CXX}" AR="${AR}" RANLIB="${RANLIB}" \
    HAVE_X11=no HAVE_GLUT=no HAVE_CURL=no HAVE_LIBCRYPTO=no HAVE_OBJCOPY=no \
    USE_SYSTEM_LIBS=no USE_SYSTEM_CURL=no mujs=no html=no extract=no xps=no svg=no \
    tofu=yes tofu_cjk=yes XCFLAGS="${CFLAGS} -DFZ_ENABLE_CBZ=0 -DFZ_ENABLE_IMG=0" libs
}
makeinstall_target() {
  mkdir -p "${SYSROOT_PREFIX}/usr/include" "${SYSROOT_PREFIX}/usr/lib" "${INSTALL}/usr/share/licenses/mupdf"
  cp -a include/mupdf "${SYSROOT_PREFIX}/usr/include/"
  cp build/retrorun/libmupdf*.a "${SYSROOT_PREFIX}/usr/lib/"
  cp COPYING "${INSTALL}/usr/share/licenses/mupdf/"
  # Preserve notices shipped with bundled third-party sources.
  find thirdparty -type f \( -iname '*copying*' -o -iname '*license*' \) -exec cp --parents '{}' "${INSTALL}/usr/share/licenses/mupdf/" \;
}
