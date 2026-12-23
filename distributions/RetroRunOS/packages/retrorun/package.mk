PKG_NAME="retrorun"
PKG_VERSION="8aea716d4c6f3299e2f5362a271b833fd6f75fd2"
PKG_LICENSE="GPLv2"
PKG_SITE="https://github.com/navy1978/retrorun"
PKG_URL="${PKG_SITE}.git"
PKG_GIT_CLONE_BRANCH="fix/n64-threaded-input"
PKG_DEPENDS_TARGET="toolchain SDL2 libpng curl zlib libdrm libevdev librga openal-soft ${OPENGLES}"
PKG_TOOLCHAIN="manual"
# The pinned branch includes managed settings, loading UI, effects and shutdown.
# Do not reapply the historical 001-009 patch stack to these sources.
# Scoped 010 adds TATE presentation; 011 adds launcher palettes;
# 012 supports contentless libretro ports with panel-aware aspect fitting.
# 013 removes physical panel rotation from screenshots and save-state previews.
# 014 keeps unmodified PCSX cores compatible through their internal file I/O.
# 015 protects frontend numeric registers across ARM64 core frame callbacks.
# 016 corrects capture pixel aspect and keeps state previews free of effects.
# 017 adds the matching grayscale Black&White frontend palette.
PKG_LONGDESC="RetroRun Classic GO2 and optional SDL2/GLES runtimes with built-in OSD themes"
configure_target() { :; }
make_target() {
  # Resolve transitive shared libraries inside this SDK, including seeded SDKs.
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
  export CFLAGS="${CFLAGS} $(pkg-config --cflags libdrm libevdev)"
  export CXXFLAGS="${CXXFLAGS} $(pkg-config --cflags libdrm libevdev)"
  make CC="${CC}" CXX="${CXX}" CPP="${CPP}" LD="${CXX}" PLATFORM=linux-go2 config=release ARCH= verbose=1
  make CC="${CC}" CXX="${CXX}" CPP="${CPP}" LD="${CXX}" PLATFORM=linux-sdl2 config=release ARCH= verbose=1 \
    SDL_CFLAGS="$(pkg-config --cflags sdl2)" SDL_LIBS="$(pkg-config --libs sdl2)"
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun "${INSTALL}/usr/bin/retrorun-go2"
  cp retrorun-sdl2 "${INSTALL}/usr/bin/retrorun-sdl2"
  ln -s retrorun-go2 "${INSTALL}/usr/bin/retrorun"
  mkdir -p "${INSTALL}/usr/share/licenses/retrorun"
  cp "${PKG_BUILD}/deps/minizip/LICENSE" "${INSTALL}/usr/share/licenses/retrorun/minizip.txt"
  mkdir -p "${INSTALL}/usr/share/retrorun-os"
  runtime_version="$(sed -n 's/^std::string release = "\([^"]*\)";.*/\1/p' "${PKG_BUILD}/src/globals.cpp")"
  [ -n "${runtime_version}" ] || runtime_version="unknown"
  runtime_version+=" · ${PKG_VERSION:0:7}"
  if [ -n "${PKG_GIT_CLONE_BRANCH}" ]; then
    runtime_version+=" (${PKG_GIT_CLONE_BRANCH})"
  fi
  printf '%s\n' "${runtime_version}" > "${INSTALL}/usr/share/retrorun-os/retrorun-version"
}
