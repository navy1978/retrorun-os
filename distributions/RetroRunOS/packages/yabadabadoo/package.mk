# Software-rendered alternative; keep Yaba Sanshiro as the Saturn default.
PKG_NAME="yabadabadoo"
PKG_VERSION="59703097c1fa607d1ab524902264fd70fab0b368"
PKG_LICENSE="GPL-2.0-or-later"
PKG_SITE="https://github.com/ProRapSuperstarOriginalMaster/Yabadabadoo"
PKG_URL="${PKG_SITE}.git"
PKG_DEPENDS_TARGET="toolchain"
PKG_TOOLCHAIN="make"
PKG_LONGDESC="Yabadabadoo libretro Saturn alternative (AArch64 SH2 interpreter)"
make_target() {
  # Upstream's ARM dynarec is AArch32 only; never advertise it on AArch64.
  make -C yabause/src/libretro platform=unix DYNAREC=0 HAVE_SSE=0 \
    CC="${CC}" CXX="${CXX}" LD="${CXX}" AR="${AR}" \
    "GIT_VERSION=\" ${PKG_VERSION:0:7}\"" ${MAKEFLAGS}
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/lib/libretro" "${INSTALL}/usr/share/licenses/yabadabadoo"
  cp yabause/src/libretro/yabadabadoo_libretro.so "${INSTALL}/usr/lib/libretro/"
  cp yabause/COPYING "${INSTALL}/usr/share/licenses/yabadabadoo/COPYING"
}
