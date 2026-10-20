PKG_NAME="retrorun-launcher"
PKG_VERSION="0.1.0-audio-rumble"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${PKG_DIR}/source/retrorun-launcher-${PKG_VERSION}.tar.xz"
PKG_SHA256="7fcf6938b51c4356ea2fcf468cbcc304f54d2eca9d185ce2e275f8b5bc1c1386"
PKG_DEPENDS_TARGET="toolchain SDL2 SDL2_ttf SDL2_image pugixml curl openssl libxmp-lite"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="Independent C++/SDL2 RetroRun Launcher and libc session supervisor"
PKG_NEED_UNPACK="${PKG_DIR}/source ${DISTRO_DIR}/${DISTRO}/themes/default"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DRETRORUN_BUILD_MODULE_AUDIO=ON"
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun-launcher retrorun-launcher-session retrorun-scraper retrorun-module-probe "${INSTALL}/usr/bin/"
  mkdir -p "${INSTALL}/usr/share/retrorun-launcher/themes"
  cp "${PKG_BUILD}/resources/credits.txt" "${INSTALL}/usr/share/retrorun-launcher/"
  cp -a "${DISTRO_DIR}/${DISTRO}/themes/default" "${INSTALL}/usr/share/retrorun-launcher/themes/"
  cp -a "${PKG_BUILD}/resources/locale" "${INSTALL}/usr/share/retrorun-launcher/"
}
