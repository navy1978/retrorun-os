PKG_NAME="malisx2"
PKG_VERSION="0.8.1"
PKG_SHA256="0348b7dfcd88fb6454b62d832864a79ba7ab64c8aae601038220a567d106f514"
PKG_ARCH="aarch64"
PKG_SITE="https://github.com/bmdhacks/malisx2"
PKG_URL="${PKG_SITE}/releases/download/v${PKG_VERSION}/malisx2-${PKG_VERSION}-aarch64.tar.gz"
PKG_SOURCE_DIR="malisx2"
PKG_LICENSE="MIT"
PKG_DEPENDS_TARGET="toolchain vulkan-loader ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Mali Vulkan driver for compatible kbase kernels"

make_target() { :; }
makeinstall_target() {
  local icd_dir="${INSTALL}/usr/share/vulkan/icd.d"
  mkdir -p "${icd_dir}"
  install -m755 "${PKG_VERSION}/libvulkan_malisx2.so" "${icd_dir}/"
  install -m644 "${PKG_VERSION}/malisx2_icd.aarch64.json" "${icd_dir}/"
  install -m644 "${PKG_VERSION}/MANIFEST.json" "${icd_dir}/malisx2-manifest"
  mkdir -p "${INSTALL}/usr/share/licenses/malisx2"
  install -m644 "${PKG_DIR}/sources/LICENSE" "${INSTALL}/usr/share/licenses/malisx2/LICENSE"
}
