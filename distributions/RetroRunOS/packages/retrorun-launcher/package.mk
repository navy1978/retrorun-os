# Source export based on launcher 71f8a46e; see SOURCE-MANIFEST.json.
PKG_NAME="retrorun-launcher"
PKG_VERSION="1.0.0-rc.1-g71f8a46e2625"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="0383bf573e65b95372daa7c9ab0e7a0ba5271d735219ea6b5317d71f9fc2e29a"
PKG_DEPENDS_TARGET="toolchain retrorun-frontend-backend retrorun-arcade-check SDL2 SDL2_ttf SDL2_image retrorun-sdl2-mixer pugixml libxmp-lite"
PKG_TOOLCHAIN="cmake"
PKG_STAMP="${LIBREELEC_VERSION}"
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
  python3 - "${PKG_BUILD}/SOURCE-MANIFEST.json" "${INSTALL}/usr/share/retrorun-launcher" <<'PYTHON' || return 1
import json
from pathlib import Path
import sys

manifest = json.loads(Path(sys.argv[1]).read_text())
destination = Path(sys.argv[2])
(destination / "source-commit").write_text(manifest["base_commit"] + "\n")
if manifest.get("branch"):
    (destination / "source-branch").write_text(manifest["branch"] + "\n")
PYTHON
  {
    printf '# RetroRun OS %s\n' "${LIBREELEC_VERSION}"
    printf '%s\n' 'Developer: navy1978' 'Based on AmberELEC.' ''
    printf '%s\n' '# RetroRun Launcher' 'Developer: navy1978' 'A lightweight front-end written in SDL2.' ''
    cat "${PKG_BUILD}/resources/credits.txt"
  } > "${INSTALL}/usr/share/retrorun-launcher/credits.txt" || return 1
  cp -a "${PKG_BUILD}/resources/themes/"* "${INSTALL}/usr/share/retrorun-launcher/themes/"
  cp -a "${PKG_BUILD}/resources/freegames" "${PKG_BUILD}/resources/demoscene" "${PKG_BUILD}/resources/testsuite" "${INSTALL}/usr/share/retrorun-launcher/"
  cp -a resources/locale "${INSTALL}/usr/share/retrorun-launcher/"
}
