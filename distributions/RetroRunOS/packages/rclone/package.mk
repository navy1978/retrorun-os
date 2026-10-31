# Official standalone ARM64 utility; runs only for explicit backup jobs.
PKG_NAME="rclone"
PKG_VERSION="1.75.2"
PKG_ARCH="aarch64"
PKG_LICENSE="MIT"
PKG_SITE="https://rclone.org"
PKG_URL="https://github.com/rclone/rclone/releases/download/v${PKG_VERSION}/rclone-v${PKG_VERSION}-linux-arm64.zip"
PKG_SHA256="7e1e8d69654941b7b7df84ee74c5f7fb09cce7d5496947fb7bf16b55ff427d10"
PKG_SOURCE_DIR="rclone-v${PKG_VERSION}-linux-arm64"
PKG_DEPENDS_TARGET="toolchain"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="On-demand remote backup transport; no daemon or shipped accounts"
configure_target() { :; }
make_target() { :; }
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/share/licenses/rclone"
  cp rclone "${INSTALL}/usr/bin/"
  chmod 755 "${INSTALL}/usr/bin/rclone"
  cp README.txt "${INSTALL}/usr/share/licenses/rclone/upstream-README.txt"
}
