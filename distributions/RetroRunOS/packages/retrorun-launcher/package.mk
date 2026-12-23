# Source export based on launcher ceace757; see SOURCE-MANIFEST.json.
PKG_NAME="retrorun-launcher"
PKG_VERSION="1.0.0-rc.1-gceace757cd5c"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="ae917a77d69b82362c76ef0a8a79f4884672115f55edb97c7ff05ec57cc4bd3f"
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
  # Firmware supplies its own credits at the Launcher's installed resource path.
  {
    printf '%s\n' '# RetroRun OS' 'Developer: navy1978' 'https://github.com/navy1978/retrorun-os' ''
    if ! grep -Fxq '# RetroRun Launcher' "${PKG_BUILD}/resources/credits.txt"; then
      printf '%s\n' '# RetroRun Launcher' 'Developer: navy1978' 'https://github.com/navy1978/retrorun-launcher' ''
    fi
    cat "${PKG_BUILD}/resources/credits.txt"
  } > "${INSTALL}/usr/share/retrorun-launcher/credits.txt" || return 1
  cp -a "${PKG_BUILD}/resources/themes/"* "${INSTALL}/usr/share/retrorun-launcher/themes/"
  cp -a "${PKG_BUILD}/resources/freegames" "${PKG_BUILD}/resources/demoscene" "${PKG_BUILD}/resources/testsuite" "${INSTALL}/usr/share/retrorun-launcher/"
  cp -a resources/locale "${INSTALL}/usr/share/retrorun-launcher/"
}
