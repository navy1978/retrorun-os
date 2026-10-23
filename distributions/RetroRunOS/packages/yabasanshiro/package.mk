# Independent libretro core; the inherited yabasanshiroSA package is standalone.
PKG_NAME="yabasanshiro"
PKG_VERSION="09ed8e5b2e97e7a848ea2514545c34c7b809e399"
PKG_SHA256="4ba9d98c136c34e6fc6fdf2b703103fe9cdf80c38eb2c617533b4da0b5f2f91f"
PKG_LICENSE="GPL-2.0"
PKG_SITE="https://github.com/libretro/yabause/tree/yabasanshiro"
PKG_URL="https://codeload.github.com/libretro/yabause/tar.gz/${PKG_VERSION}"
PKG_SOURCE_NAME="yabasanshiro-${PKG_VERSION}.tar.gz"
PKG_DEPENDS_TARGET="toolchain ${OPENGLES}"
PKG_TOOLCHAIN="make"
PKG_LONGDESC="YabaSanshiro libretro core with AArch64 SH2 dynarec and GLES3"
PKG_MAKE_OPTS_TARGET="-C yabause/src/libretro platform=arm64_cortex_a53_gles3"
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/lib/libretro"
  cp yabause/src/libretro/yabasanshiro_libretro.so "${INSTALL}/usr/lib/libretro/"
}
