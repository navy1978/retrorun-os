PKG_NAME="retrorun-storage"
PKG_VERSION="0.1.0"
PKG_LICENSE="GPL-2.0-or-later"
PKG_DEPENDS_TARGET="toolchain terminus-font:init"
PKG_TOOLCHAIN="manual"
PKG_NEED_UNPACK="${PKG_DIR}/sources ${DISTRO_DIR}/RetroRunOS/splash/update-logo.gray"
PKG_STAMP="firstboot-font-${DEVICE}"
PKG_LONGDESC="Storage geometry validation and transient first-start framebuffer status"
configure_target() { :; }
make_target() {
  ${CXX} ${CXXFLAGS} -std=c++17 -Os -Wall -Wextra -Werror \
    -o retrorun-sd2 retrorun-sd2.cpp ${LDFLAGS}
  ${CC} ${CFLAGS} -std=c11 -Os -Wall -Wextra -Werror \
    -o retrorun-storage-plan retrorun-storage-plan.c ${LDFLAGS}
  ${CC} ${CFLAGS} -std=c11 -Os -Wall -Wextra -Werror \
    -o retrorun-firstboot retrorun-firstboot.c ${LDFLAGS}
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/lib/retrorun-os" "${INSTALL}/usr/share/retrorun-os" "${INSTALL}/usr/share/licenses/terminus-font"
  cp retrorun-sd2 retrorun-storage-plan retrorun-firstboot "${INSTALL}/usr/lib/retrorun-os/"
  local status_font=ter-v20n.psf
  [ "${DEVICE}" != RG351P ] || status_font=ter-v16n.psf
  cp "$(get_build_dir terminus-font)/${status_font}" "${INSTALL}/usr/share/retrorun-os/firstboot.psf" || die "Cannot install first-start status font"
  cp "${DISTRO_DIR}/RetroRunOS/splash/update-logo.gray" "${INSTALL}/usr/share/retrorun-os/" || die "Cannot install boot progress logo"
  cp "$(get_build_dir terminus-font)/OFL.TXT" "${INSTALL}/usr/share/licenses/terminus-font/"
}
