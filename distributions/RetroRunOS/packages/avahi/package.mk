# SPDX-License-Identifier: GPL-2.0-or-later
PKG_NAME="avahi"
PKG_VERSION="0.9-rc5"
PKG_SHA256="5b0a9d88110b0fc8aaafc5cc0a26e83e7d2a4aca3a36bc27c9b626db7ead27b0"
PKG_LICENSE="LGPL-2.1-or-later"
PKG_SITE="https://github.com/avahi/avahi"
PKG_URL="https://codeload.github.com/avahi/avahi/tar.gz/refs/tags/v${PKG_VERSION}"
PKG_SOURCE_NAME="avahi-${PKG_VERSION}.tar.gz"
PKG_DEPENDS_TARGET="toolchain expat libdaemon dbus systemd autotools:host gettext:host"
PKG_TOOLCHAIN="configure"
PKG_LONGDESC="Local mDNS discovery for RetroRunOS"
PKG_CONFIGURE_OPTS_TARGET="--with-distro=none --with-xml=expat --with-avahi-user=avahi --with-avahi-group=avahi \
  --enable-dbus --enable-libdaemon --disable-glib --disable-gobject --disable-qt3 --disable-qt4 \
  --disable-qt5 --disable-gtk --disable-gtk3 --disable-python --disable-mono --disable-autoipd \
  --disable-gdbm --disable-libevent --disable-manpages --disable-xmltoman --disable-nls"

pre_configure_target() {
  NOCONFIGURE=1 "${PKG_BUILD}/autogen.sh"
}

post_makeinstall_target() {
  install -m 0644 "${PKG_DIR}/config/avahi-daemon.conf" "${INSTALL}/etc/avahi/avahi-daemon.conf"
  # Keep the image's opt-in unit instead of upstream service and socket activation.
  rm -f "${INSTALL}/usr/lib/systemd/system/avahi-daemon.service" \
    "${INSTALL}/usr/lib/systemd/system/avahi-daemon.socket" \
    "${INSTALL}/usr/lib/systemd/system/avahi-dnsconfd.service"
  # Services should only be announced while they are enabled.
  rm -f "${INSTALL}/etc/avahi/services/ssh.service" "${INSTALL}/etc/avahi/services/sftp-ssh.service" \
    "${INSTALL}/usr/share/dbus-1/system-services/org.freedesktop.Avahi.service"
}

post_install() {
  add_user avahi x 495 495 "Avahi mDNS daemon" "/var/run/avahi-daemon" "/bin/false"
  add_group avahi 495
  enable_service avahi-daemon.service
}
