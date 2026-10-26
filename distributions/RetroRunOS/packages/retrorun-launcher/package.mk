# Source export from launcher commit d6be62956518c42cef8393432906473fab8cac9d.
PKG_NAME="retrorun-launcher"
PKG_VERSION="1.0.0-rc.1-gd6be62956518"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="f454eb9c827b70a274cb5a93e2d2b4a08cbbbaa92f8c0e0de6914168f4cdfba6"
PKG_DEPENDS_TARGET="toolchain retrorun-frontend-backend SDL2 SDL2_ttf SDL2_image pugixml libxmp-lite"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="Independent C++/SDL2 RetroRun Launcher and libc session supervisor"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DRETRORUN_USE_SYSTEM_BACKEND=ON -DCMAKE_BUILD_TYPE=Release -DRETRORUN_BUILD_MODULE_AUDIO=ON -DRETRORUN_BUILD_SCRAPER=OFF -DRETRORUN_BUILD_CORE_MANAGER=OFF -DRETRORUN_BUILD_LIBRARY_SERVICE=OFF -DRETRORUN_BUILD_SYSTEM_SERVICE=OFF -DRETRORUN_LAUNCHER_VERSION=1.0.0-rc.1"
pre_configure_target() {
  # Keep transitive SDL dependencies inside the active target sysroot at link
  # time; do not embed development library paths into the installed binary.
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun-launcher retrorun-launcher-session retrorun-module-probe "${INSTALL}/usr/bin/"
  mkdir -p "${INSTALL}/usr/share/retrorun-launcher/themes"
  cp "${PKG_BUILD}/resources/credits.txt" "${INSTALL}/usr/share/retrorun-launcher/"
  cp -a "${PKG_BUILD}/resources/themes/default" "${INSTALL}/usr/share/retrorun-launcher/themes/"
  cp -a resources/locale "${INSTALL}/usr/share/retrorun-launcher/"
}
