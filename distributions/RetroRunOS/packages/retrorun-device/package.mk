PKG_NAME="retrorun-device"
PKG_VERSION="0.1.5"
PKG_LICENSE="GPL-2.0-or-later"
PKG_DEPENDS_TARGET="toolchain alsa-lib"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="RG351P/M/MP volume and brightness shortcuts and low-battery LED"
configure_target() { :; }
make_target() {
  ${CC} ${CFLAGS} -Os -Wall -Wextra -o retrorun-device retrorun-device.c ${LDFLAGS} -lasound
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun-device "${INSTALL}/usr/bin/"
}
post_install() { enable_service retrorun-device.service; }
