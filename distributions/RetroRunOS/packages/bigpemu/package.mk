PKG_NAME="bigpemu"
PKG_VERSION="1.221"
PKG_SHA256="a73cb33b27cf1178e487c9eb5b784bdcaac2209fe92a8ed85d3905d52a37a7e4"
PKG_ARCH="aarch64"
PKG_LICENSE="BigPEmu"
PKG_SITE="https://www.richwhitehouse.com/jaguar"
PKG_URL="${PKG_SITE}/builds/BigPEmu_LinuxARM64_v1221.tar.gz"
PKG_SOURCE_DIR="bigpemu"
PKG_DEPENDS_TARGET="toolchain SDL2 bigpemu-gl4es ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="BigPEmu Atari Jaguar emulator"
PKG_NEED_UNPACK="${PKG_DIR}/sources"

make_target() {
  "${CC}" ${CFLAGS} $(pkg-config --cflags sdl2) -fPIC -shared     "${PKG_DIR}/sources/bigpemu-sdl.c" -o bigpemu-sdl.so     ${LDFLAGS} $(pkg-config --libs sdl2) -ldl
}

makeinstall_target() {
  local destination="${INSTALL}/usr/lib/bigpemu"
  mkdir -p "$destination/compat" "${INSTALL}/usr/bin"
  cp -a bigpemu ReadMe.txt Data Scripts Strings plugins "$destination/"
  install -m755 bigpemu-sdl.so "$destination/compat/"
  ln -s /storage/.config/SDL-GameControllerDB/gamecontrollerdb.txt "$destination/gamecontrollerdb.txt"
  patchelf --set-rpath '$ORIGIN/../compat' "$destination/plugins/bigpemu_various_sdl2.so"
  install -m755 "${PKG_DIR}/sources/retrorun-jaguar" "${INSTALL}/usr/bin/"
}
