PKG_NAME="mupen64plus-rearmed"
PKG_VERSION="c009d50651b296a493faefdd2a939a8dff04edc3"
PKG_SHA256="5b88c8e86f534e505dea3b4f4bbdfedcdc2e8c49661e72ac5bccfac10a02e98a"
PKG_LICENSE="GPLv2"
PKG_SITE="https://github.com/Renetrox/Mupen64Plus-ReARMed"
PKG_URL="https://codeload.github.com/Renetrox/Mupen64Plus-ReARMed/tar.gz/${PKG_VERSION}"
PKG_SOURCE_NAME="${PKG_NAME}-${PKG_VERSION}.tar.gz"
PKG_SOURCE_DIR="Mupen64Plus-ReARMed-${PKG_VERSION}"
PKG_DEPENDS_TARGET="toolchain ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Pinned N64 core for RetroRun OS; no experimental texture cache patches"
configure_target() { :; }
make_target() {
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
  make CC="${CC}" CXX="${CXX}" AR="${AR}" LD="${CXX}" platform=unix GIT_VERSION=${PKG_VERSION:0:8} WITH_DYNAREC=aarch64 FORCE_GLES=1
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/share/retrorun-os/n64"
  cp gles2rice/data/RiceVideoLinux.ini "${INSTALL}/usr/share/retrorun-os/n64/RiceVideoLinux.ini"
  mkdir -p "${INSTALL}/usr/lib/libretro"
  cp mupen64plus_rearmed_libretro.so "${INSTALL}/usr/lib/libretro/"
}
