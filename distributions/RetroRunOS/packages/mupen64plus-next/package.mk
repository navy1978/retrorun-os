PKG_NAME="mupen64plus-next"
PKG_VERSION="15bada85906593376e8fd697f1b0b3af3a20f512"
PKG_SHA256="0b739581f2610fa6967891a657c749557fa4f7555d6a7e2e3475c9b397302b13"
PKG_LICENSE="GPLv2"
PKG_SITE="https://github.com/libretro/mupen64plus-libretro-nx"
PKG_URL="https://codeload.github.com/libretro/mupen64plus-libretro-nx/tar.gz/${PKG_VERSION}"
PKG_SOURCE_NAME="${PKG_NAME}-${PKG_VERSION}.tar.gz"
PKG_SOURCE_DIR="mupen64plus-libretro-nx-${PKG_VERSION}"
PKG_DEPENDS_TARGET="toolchain ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Pinned N64 core for RetroRun OS; no experimental texture cache patches"
configure_target() { :; }
make_target() {
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
  make CC="${CC}" CXX="${CXX}" AR="${AR}" LD="${CXX}" platform=unix GIT_VERSION=${PKG_VERSION:0:8} WITH_DYNAREC=aarch64 FORCE_GLES3=1 HAVE_PARALLEL_RSP=0 HAVE_PARALLEL_RDP=0
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/share/retrorun-os/n64"
  cp mupen64plus-core/data/mupen64plus.ini "${INSTALL}/usr/share/retrorun-os/n64/mupen64plus.ini"
  mkdir -p "${INSTALL}/usr/lib/libretro"
  cp mupen64plus_next_libretro.so "${INSTALL}/usr/lib/libretro/"
}
