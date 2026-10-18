PKG_NAME="retrorun-launcher"
PKG_VERSION="0.1.0-scraper"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${PKG_DIR}/source/retrorun-launcher-0.1.0-scraper.tar.xz"
PKG_SHA256="38c65f34710217c40d2bd2357bef6b0099f02989e4fef8ce7e25ec8b2e37c487"
PKG_DEPENDS_TARGET="toolchain SDL2 SDL2_ttf SDL2_image pugixml curl openssl"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="Independent C++/SDL2 RetroRun Launcher and libc session supervisor"
PKG_NEED_UNPACK="${PKG_DIR}/source ${DISTRO_DIR}/${DISTRO}/themes/default"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release"
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun-launcher retrorun-launcher-session retrorun-scraper "${INSTALL}/usr/bin/"
  mkdir -p "${INSTALL}/usr/share/retrorun-launcher/themes"
  cp "${PKG_BUILD}/resources/credits.txt" "${INSTALL}/usr/share/retrorun-launcher/"
  cp -a "${DISTRO_DIR}/${DISTRO}/themes/default" "${INSTALL}/usr/share/retrorun-launcher/themes/"
}
