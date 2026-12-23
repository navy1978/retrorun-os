# SPDX-License-Identifier: GPL-2.0-or-later
# Internal FUSE keeps the compatibility reader independent of a second library.
PKG_NAME="ntfs-3g_ntfsprogs"
PKG_VERSION="2022.10.3"
PKG_SHA256="f20e36ee68074b845e3629e6bced4706ad053804cbaf062fbae60738f854170c"
PKG_LICENSE="GPL-2.0-or-later LGPL-2.1-or-later"
PKG_SITE="https://github.com/tuxera/ntfs-3g"
PKG_URL="https://download.tuxera.com/opensource/${PKG_NAME}-${PKG_VERSION}.tgz"
PKG_DEPENDS_TARGET="toolchain"
# Use the release tarball configure script. Crypto is disabled below.
PKG_TOOLCHAIN="configure"
PKG_LONGDESC="NTFS game-card compatibility reader; RetroRun mounts foreign cards read-only without recovery"
PKG_CONFIGURE_OPTS_TARGET="--exec-prefix=/usr --disable-library --disable-ntfsprogs --disable-crypto --disable-plugins --with-fuse=internal --without-uuid"
post_makeinstall_target() {
  # Only the mount driver is needed. No NTFS formatting/repair tools are shipped.
  for binary in "${INSTALL}/usr/bin/"*; do
    [ "${binary##*/}" = ntfs-3g ] || rm -f "$binary"
  done
  rm -rf "${INSTALL}/sbin" "${INSTALL}/usr/sbin" "${INSTALL}/usr/lib" "${INSTALL}/usr/include" "${INSTALL}/usr/share/man" "${INSTALL}/usr/share/doc"
  mkdir -p "${INSTALL}/usr/share/licenses/ntfs-3g"
  cp "${PKG_BUILD}/COPYING" "${PKG_BUILD}/COPYING.LIB" "${INSTALL}/usr/share/licenses/ntfs-3g/"
}
