# Retain the reviewed build recipe, replacing embedded firmware dumps with
# empty storage. Cartridges use HLE; optional real firmware is user-supplied.
source "${ROOT}/packages/games/libretro/virtualjaguar/package.mk"
PKG_NEED_UNPACK="${PKG_DIR}/sources ${PKG_DIR}/patches"
pre_patch() {
  cp "${PKG_DIR}/sources/"*.c "${PKG_BUILD}/src/bios/"
}
