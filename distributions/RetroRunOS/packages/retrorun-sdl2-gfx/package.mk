# SPDX-License-Identifier: GPL-2.0-or-later
PKG_NAME="retrorun-sdl2-gfx"
PKG_VERSION="1.0.4"
PKG_SHA256="63e0e01addedc9df2f85b93a248f06e8a04affa014a835c2ea34bfe34e576262"
PKG_LICENSE="Zlib"
PKG_SITE="https://www.ferzkopp.net/Software/SDL_gfx-2.0/"
PKG_URL="https://www.ferzkopp.net/Software/SDL2_gfx/SDL2_gfx-${PKG_VERSION}.tar.gz"
PKG_SOURCE_DIR="SDL2_gfx-${PKG_VERSION}"
PKG_DEPENDS_TARGET="toolchain SDL2"
PKG_TOOLCHAIN="configure"
PKG_LONGDESC="SDL2 graphics primitives required by native PortMaster games"
PKG_CONFIGURE_OPTS_TARGET="--disable-sdltest --disable-mmx --enable-shared --disable-static"

pre_configure_target() {
  export SDL2_CONFIG="${SYSROOT_PREFIX}/usr/bin/sdl2-config"
}
