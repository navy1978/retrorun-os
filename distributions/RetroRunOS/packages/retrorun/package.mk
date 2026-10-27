PKG_NAME="retrorun"
PKG_VERSION="40d1d2226c73d71023fdcd11c52e4855c7289e0e"
PKG_LICENSE="GPLv2"
PKG_SITE="https://github.com/navy1978/retrorun"
PKG_URL="${PKG_SITE}.git"
PKG_GIT_CLONE_BRANCH="feature/osd-themes"
PKG_DEPENDS_TARGET="toolchain SDL2 libpng curl zlib ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_NEED_UNPACK="${PKG_DIR}/patches"
PKG_LONGDESC="RetroRun SDL2/GLES runtime with built-in OSD themes"
configure_target() { :; }
make_target() {
  # Resolve transitive shared libraries inside this SDK, including seeded SDKs.
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
  make CC="${CC}" CXX="${CXX}" CPP="${CPP}" LD="${CXX}" PLATFORM=linux-sdl2 config=release ARCH= verbose=1 \
    SDL_CFLAGS="$(pkg-config --cflags sdl2)" SDL_LIBS="$(pkg-config --libs sdl2)"
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun-sdl2 "${INSTALL}/usr/bin/retrorun"
  mkdir -p "${INSTALL}/usr/share/licenses/retrorun"
  cp "${PKG_BUILD}/deps/minizip/LICENSE" "${INSTALL}/usr/share/licenses/retrorun/minizip.txt"
  mkdir -p "${INSTALL}/usr/share/retrorun-os"
  runtime_version="$(sed -n 's/^std::string release = "\([^"]*\)";.*/\1/p' "${PKG_BUILD}/src/globals.cpp")"
  [ -n "${runtime_version}" ] || runtime_version="unknown"
  printf '%s (%s, SDL2, OSD themes)\n' "${runtime_version}" "${PKG_VERSION:0:7}" > "${INSTALL}/usr/share/retrorun-os/retrorun-version"
}
