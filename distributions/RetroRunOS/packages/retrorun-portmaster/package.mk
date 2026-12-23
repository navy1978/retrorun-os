# SPDX-License-Identifier: GPL-2.0-or-later
PKG_NAME="retrorun-portmaster"
PKG_VERSION="2026.11.17-0700"
PKG_SHA256="d96a921ed3110f3c1b56b1f5b88d34539241723bd2fb003f29edbce5402a4fef"
PKG_LICENSE="MIT AND GPL-2.0-or-later"
PKG_SITE="https://github.com/PortsMaster/PortMaster-GUI"
PKG_URL="https://github.com/PortsMaster/PortMaster-GUI/releases/download/${PKG_VERSION}/PortMaster.zip"
PKG_SOURCE_DIR="PortMaster"
PKG_DEPENDS_TARGET="toolchain retrorun-bash retrorun-storage Python3 SDL2 SDL2_image SDL2_ttf retrorun-sdl2-mixer retrorun-sdl2-gfx retrorun-libmodplug retrorun-mpg123 libvorbis curl p7zip"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="PortMaster manager with RetroRunOS native ports integration"
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/share/retrorun-portmaster" "${INSTALL}/usr/lib/retrorun-portmaster" "${INSTALL}/usr/bin" "${INSTALL}/opt/tools"
  mkdir -p "${INSTALL}/usr/share/retrorun-portmaster/PortMaster"
  # The install tree is a hidden child of PKG_BUILD; never recursively copy it.
  cp -a "${PKG_BUILD}/"* "${INSTALL}/usr/share/retrorun-portmaster/PortMaster/"
  cp -a "${PKG_DIR}/sources/"*.py "${PKG_DIR}/sources/ports-env.sh" "${PKG_DIR}/sources/compat-env.sh" "${PKG_DIR}/sources/retroarch" "${INSTALL}/usr/lib/retrorun-portmaster/"
  # PortMaster uses physical face-button labels on ARC-D, while the
  # launcher keeps its positional navigation mappings.
  sed '/,rg_arc_joypad,/s/a:b1,b:b3,x:b0,y:b2,/a:b3,b:b1,x:b2,y:b0,/' \
    "${PKG_DIR}/../retrorun-system/sources/SDL_GameControllerDB/gamecontrollerdb.txt" \
    > "${INSTALL}/usr/lib/retrorun-portmaster/arc-gamecontrollerdb.txt"
  cp "${PKG_DIR}/sources/retrorun-portmaster" "${PKG_DIR}/sources/retrorun-port" "${INSTALL}/usr/bin/"
  cp "${PKG_DIR}/sources/retroarch" "${INSTALL}/usr/bin/retroarch"
  chmod +x "${INSTALL}/usr/bin/retroarch" "${INSTALL}/usr/lib/retrorun-portmaster/retroarch"
  chmod +x "${INSTALL}/usr/bin/retrorun-portmaster" "${INSTALL}/usr/bin/retrorun-port"
  ln -s /storage/roms/ports/PortMaster "${INSTALL}/opt/tools/PortMaster"
}
