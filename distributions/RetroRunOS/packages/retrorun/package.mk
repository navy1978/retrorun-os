PKG_NAME="retrorun"
PKG_VERSION="d6b487f2da85fb78b47d3664a997f5149a4a7d8f"
PKG_LICENSE="GPLv2"
PKG_SITE="https://github.com/navy1978/retrorun"
PKG_URL="${PKG_SITE}.git"
PKG_GIT_CLONE_BRANCH="feature/osd-themes"
PKG_DEPENDS_TARGET="toolchain SDL2 libpng curl zlib libdrm libevdev librga openal-soft ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_NEED_UNPACK="${PKG_DIR}/patches"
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
  printf '%s (%s, GO2 default + SDL2, OSD themes)\n' "${runtime_version}" "${PKG_VERSION:0:7}" > "${INSTALL}/usr/share/retrorun-os/retrorun-version"
}
