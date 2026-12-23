# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2009-2016 Stephan Raue (stephan@openelec.tv)
# Copyright (C) 2016-present Team LibreELEC (https://libreelec.tv)

PKG_NAME="configtools"
PKG_VERSION="28ea239c53a2d5d8800c472bc2452eaa16e37af2"
PKG_SHA256="645d875657c2518efd64c05eea7b32b3a54c756a5df92b6e04262fdfa98ea8b5"
PKG_LICENSE="GPL"
PKG_SITE="https://git.savannah.gnu.org/git/config.git"
# Use the same GNU config revision from a checksummed mirror archive.
PKG_URL="https://github.com/chipp/gnu-config/archive/${PKG_VERSION}.tar.gz"
PKG_DEPENDS_HOST=""
PKG_LONGDESC="configtools"
PKG_TOOLCHAIN="manual"

makeinstall_host() {
  mkdir -p ${TOOLCHAIN}/configtools
  cp config.* ${TOOLCHAIN}/configtools
}
