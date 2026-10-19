PKG_NAME="retrorun-storage"
PKG_VERSION="0.1.0"
PKG_LICENSE="GPL-2.0-or-later"
PKG_DEPENDS_TARGET="toolchain terminus-font:init"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Storage geometry validation and transient first-start framebuffer status"
configure_target() { :; }
make_target() {
  ${CC} ${CFLAGS} -std=c11 -Os -Wall -Wextra -Werror \
    -o retrorun-storage-plan retrorun-storage-plan.c ${LDFLAGS}
  ${CC} ${CFLAGS} -std=c11 -Os -Wall -Wextra -Werror \
    -o retrorun-firstboot retrorun-firstboot.c ${LDFLAGS}
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/lib/retrorun-os" "${INSTALL}/usr/share/retrorun-os" "${INSTALL}/usr/share/licenses/terminus-font"
  cp retrorun-storage-plan retrorun-firstboot "${INSTALL}/usr/lib/retrorun-os/"
  cp "$(get_build_dir terminus-font)/ter-v20n.psf" "${INSTALL}/usr/share/retrorun-os/firstboot.psf"
  cp "$(get_build_dir terminus-font)/OFL.TXT" "${INSTALL}/usr/share/licenses/terminus-font/"
}
