PKG_NAME="ppsspp-standalone"
PKG_VERSION="2.0.2"
PKG_ARCH="aarch64"
PKG_LICENSE="GPL-2.0-or-later"
PKG_SITE="https://github.com/Ganimoth/ppsspp"
PKG_URL="${PKG_SITE}/releases/download/Malisx2/ppsspp-pm-v${PKG_VERSION}.zip"
PKG_SHA256="3a586e01c4e3c998add0f2107a59ed68a721cef67a75d55ec6778e1b0588e447"
PKG_SOURCE_DIR="ppsspp"
PKG_DEPENDS_TARGET="toolchain SDL2 ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="PPSSPP standalone with direct Vulkan display and GLES support"

configure_target() { :; }
make_target() { :; }
makeinstall_target() {
  local destination="${INSTALL}/usr/lib/ppsspp-standalone"
  mkdir -p "${destination}" "${INSTALL}/usr/bin"
  cp -a ppsspp.aarch64 vkprobe.aarch64 assets controls.default.ini libs.aarch64 \
    libs.aarch64.vulkan-loader malisx2 licenses README.md "${destination}/"
  find "${destination}/assets" -type f -name '*.wav' -delete
  chmod 755 "${destination}/ppsspp.aarch64" "${destination}/vkprobe.aarch64"
  install -m755 "${PKG_DIR}/sources/retrorun-psp" "${INSTALL}/usr/bin/"
}
