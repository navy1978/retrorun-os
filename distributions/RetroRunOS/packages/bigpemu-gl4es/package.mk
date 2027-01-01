PKG_NAME="bigpemu-gl4es"
PKG_VERSION="afa2a3466a91b6e84c284e95e7586107c4cbd869"
PKG_SHA256="9d8d32f7e7b985d13d9c0aa6c3b51cd62383d935c514ce0a2bf2996caea14226"
PKG_LICENSE="MIT"
PKG_SITE="https://github.com/ptitSeb/gl4es"
PKG_URL="https://codeload.github.com/ptitSeb/gl4es/tar.gz/${PKG_VERSION}"
PKG_SOURCE_NAME="gl4es-${PKG_VERSION}.tar.gz"
PKG_SOURCE_DIR="gl4es-${PKG_VERSION}"
PKG_DEPENDS_TARGET="toolchain"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="Private GLES compatibility library for BigPEmu"
PKG_CMAKE_OPTS_TARGET="-DNOX11=ON -DNOEGL=ON -DNO_INIT_CONSTRUCTOR=ON -DGBM=OFF -DUSE_CCACHE=OFF"

makeinstall_target() {
  install -Dm755 "${PKG_BUILD}/lib/libGL.so.1" "${INSTALL}/usr/lib/bigpemu/compat/libOpenGL.so.0"
  install -Dm644 "${PKG_BUILD}/LICENSE" "${INSTALL}/usr/share/licenses/bigpemu-gl4es/LICENSE"
}
