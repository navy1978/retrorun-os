PKG_NAME="retrorun-launcher"
PKG_VERSION="0.1.0-disc-metadata"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${PKG_DIR}/source/retrorun-launcher-${PKG_VERSION}.tar.xz"
PKG_SHA256="12428b2278da00f4224515dddca36defaed91ea1897569961f1652da02c79565"
PKG_DEPENDS_TARGET="toolchain SDL2 SDL2_ttf SDL2_image pugixml curl openssl libxmp-lite zlib"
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
  mkdir -p "${INSTALL}/usr/share/licenses/retrorun-launcher-disc"
  cp "${PKG_BUILD}/third_party/libchdr/LICENSE.txt" "${INSTALL}/usr/share/licenses/retrorun-launcher-disc/libchdr.txt"
  cp "${PKG_BUILD}/third_party/libchdr/DR_FLAC_LICENSE.txt" "${INSTALL}/usr/share/licenses/retrorun-launcher-disc/dr_flac.txt"
  cp "${PKG_BUILD}/third_party/libchdr/deps/lzma-25.01/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-launcher-disc/lzma.txt"
  cp "${PKG_BUILD}/third_party/libchdr/deps/zstd-1.5.7/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-launcher-disc/zstd.txt"
}
