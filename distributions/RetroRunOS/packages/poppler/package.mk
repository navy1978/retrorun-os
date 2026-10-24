# Headless PDF tools for the on-demand manuals backend, no GUI toolkit.
PKG_NAME="poppler"
PKG_VERSION="26.08.0"
PKG_LICENSE="GPL-2.0-or-later"
PKG_SITE="https://poppler.freedesktop.org/"
PKG_URL="${PKG_SITE}poppler-${PKG_VERSION}.tar.xz"
PKG_SHA256="dc906e68cea698109706ac6aa3d2c9d4512fcfcac42d90b8afcda486d1b9abd0"
PKG_DEPENDS_TARGET="toolchain zlib libpng libjpeg-turbo boost fontconfig"
PKG_TOOLCHAIN="cmake-make"
PKG_LONGDESC="Headless pdfinfo/pdftoppm for bounded single-page manual rendering"
PKG_CMAKE_OPTS_TARGET="-DCMAKE_BUILD_TYPE=Release -DENABLE_UTILS=ON \
  -DENABLE_GLIB=OFF -DENABLE_CPP=OFF -DENABLE_QT5=OFF -DENABLE_QT6=OFF \
  -DENABLE_NSS3=OFF -DENABLE_GPGME=OFF -DENABLE_LCMS=OFF \
  -DENABLE_LIBCURL=OFF -DENABLE_LIBTIFF=OFF -DENABLE_LIBOPENJPEG=OFF \
  -DCMAKE_DISABLE_FIND_PACKAGE_Cairo=TRUE -DBUILD_GTK_TESTS=OFF \
  -DBUILD_QT5_TESTS=OFF -DBUILD_QT6_TESTS=OFF -DBUILD_CPP_TESTS=OFF \
  -DBUILD_MANUAL_TESTS=OFF -DRUN_GPERF_IF_PRESENT=OFF"
pre_configure_target() {
  # Resolve SDK transitive libraries and include ARM outlined-atomic helpers in
  # the DSO; they must not remain hidden unresolved references in libpoppler.
  export LDFLAGS="${LDFLAGS} -static-libgcc -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
make_target() {
  make pdftoppm pdfinfo
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/lib" "${INSTALL}/usr/share/licenses/poppler"
  cp utils/pdfinfo utils/pdftoppm "${INSTALL}/usr/bin/"
  cp -a libpoppler.so* "${INSTALL}/usr/lib/"
  cp "${PKG_BUILD}/COPYING" "${INSTALL}/usr/share/licenses/poppler/COPYING"
}
# JPX/JPEG2000 decoding is intentionally absent from this initial test profile.
# Validate broader real-manual coverage before treating this as a final release.
