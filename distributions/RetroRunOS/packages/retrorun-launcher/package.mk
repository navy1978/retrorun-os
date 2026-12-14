# Source export based on launcher 6e06a2f5; see SOURCE-MANIFEST.json.
PKG_NAME="retrorun-launcher"
PKG_VERSION="1.0.0-rc.1-g6e06a2f5de58"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="56d516e3e9f29d6fa0bf0b8bd9cf882c99df14dbbf89e6af7a9835fe3d73d656"
PKG_DEPENDS_TARGET="toolchain retrorun-frontend-backend retrorun-arcade-check SDL2 SDL2_ttf SDL2_image retrorun-sdl2-mixer pugixml libxmp-lite"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="Independent C++/SDL2 RetroRun Launcher and libc session supervisor"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DRETRORUN_USE_SYSTEM_BACKEND=ON -DCMAKE_BUILD_TYPE=Release -DRETRORUN_BUILD_MODULE_AUDIO=ON -DRETRORUN_BUILD_ARCADE_CHECK=OFF -DRETRORUN_BUILD_SCRAPER=OFF -DRETRORUN_BUILD_CORE_MANAGER=OFF -DRETRORUN_BUILD_LIBRARY_SERVICE=OFF -DRETRORUN_BUILD_SYSTEM_SERVICE=OFF -DRETRORUN_LAUNCHER_VERSION=1.0.0-rc.1"
pre_configure_target() {
  # Keep transitive SDL dependencies inside the active target sysroot at link
  # time; do not embed development library paths into the installed binary.
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  test -d "${PKG_BUILD}/resources/themes/default" || return 1
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun-launcher retrorun-launcher-session retrorun-module-probe "${INSTALL}/usr/bin/"
  mkdir -p "${INSTALL}/usr/share/retrorun-launcher/themes"
  cp "${PKG_BUILD}/resources/credits.txt" "${INSTALL}/usr/share/retrorun-launcher/"
  cp -a "${PKG_BUILD}/resources/themes/"* "${INSTALL}/usr/share/retrorun-launcher/themes/"
  cp -a "${PKG_BUILD}/resources/freegames" "${PKG_BUILD}/resources/demoscene" "${PKG_BUILD}/resources/testsuite" "${INSTALL}/usr/share/retrorun-launcher/"
  cp -a resources/locale "${INSTALL}/usr/share/retrorun-launcher/"
}
