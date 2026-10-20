PKG_NAME="libxmp-lite"
PKG_VERSION="4.7.4"
PKG_SHA256="d4b6108b6e8c7ecc106403bc4bab28fb46686867a7b5247567371ad557634c12"
PKG_LICENSE="MIT"
PKG_SITE="https://github.com/libxmp/libxmp"
PKG_URL="${PKG_SITE}/releases/download/libxmp-${PKG_VERSION}/libxmp-lite-${PKG_VERSION}.tar.gz"
PKG_DEPENDS_TARGET="toolchain"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="Compact MOD/XM/S3M/IT decoder; loaded only by explicit module tools"
PKG_CMAKE_OPTS_TARGET="-DBUILD_STATIC=OFF -DBUILD_SHARED=ON -DLIBXMP_DISABLE_IT=OFF"

post_makeinstall_target() {
  mkdir -p "${INSTALL}/usr/share/licenses/libxmp-lite"
  cp "${PKG_BUILD}/README" "${INSTALL}/usr/share/licenses/libxmp-lite/README"
}
