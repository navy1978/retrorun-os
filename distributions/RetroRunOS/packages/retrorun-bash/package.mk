# SPDX-License-Identifier: GPL-2.0-or-later
PKG_NAME="retrorun-bash"
PKG_VERSION="5.2.37"
PKG_SHA256="9599b22ecd1d5787ad7d3b7bf0c59f312b3396d1e281175dd1f8a4014da621ff"
PKG_LICENSE="GPL-3.0-or-later"
PKG_SITE="https://www.gnu.org/software/bash/"
PKG_URL="https://ftp.gnu.org/gnu/bash/bash-${PKG_VERSION}.tar.gz"
PKG_SOURCE_DIR="bash-${PKG_VERSION}"
PKG_DEPENDS_TARGET="toolchain busybox"
# GNU release tarballs ship configure/config.h.in; autoheader cannot rebuild
# Bash's hand-maintained config.h.in with the SDK autotools templates.
PKG_TOOLCHAIN="configure"
PKG_LONGDESC="Genuine Bash for native PortMaster launch scripts"
PKG_CONFIGURE_OPTS_TARGET="--disable-nls --disable-readline --without-bash-malloc"
pre_configure_target() {
  export CFLAGS="${CFLAGS} -std=gnu17"
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/share/licenses/retrorun-bash"
  cp bash "${INSTALL}/usr/bin/retrorun-bash"
  # The image links /bin to /usr/bin after package installation.
  ln -s retrorun-bash "${INSTALL}/usr/bin/bash"
  cp "${PKG_BUILD}/COPYING" "${INSTALL}/usr/share/licenses/retrorun-bash/"
}
