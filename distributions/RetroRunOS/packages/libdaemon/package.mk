# SPDX-License-Identifier: GPL-2.0-or-later
PKG_NAME="libdaemon"
PKG_VERSION="0.14"
PKG_SHA256="fd23eb5f6f986dcc7e708307355ba3289abe03cc381fc47a80bca4a50aa6b834"
PKG_LICENSE="LGPL-2.1-or-later"
PKG_SITE="https://0pointer.de/lennart/projects/libdaemon/"
PKG_URL="${PKG_SITE}libdaemon-${PKG_VERSION}.tar.gz"
PKG_DEPENDS_TARGET="toolchain"
PKG_TOOLCHAIN="configure"
PKG_LONGDESC="Daemon lifecycle library used by Avahi"
PKG_CONFIGURE_OPTS_TARGET="ac_cv_func_setpgrp_void=yes --disable-lynx"

pre_configure_target() {
  # The release's libtool drops the compiler's --sysroot when linking a DSO.
  export LDFLAGS="${LDFLAGS} -Wl,--sysroot=${SYSROOT_PREFIX}"
}
