PKG_NAME="retrorun"
PKG_VERSION="d393909867878193bfd1a93318d3abb77fdd2f62"
PKG_LICENSE="GPLv2"
PKG_SITE="https://github.com/navy1978/retrorun"
PKG_URL="${PKG_SITE}.git"
PKG_GIT_CLONE_BRANCH="cleanup/firmware-assets"
PKG_DEPENDS_TARGET="toolchain SDL2 libpng curl zlib libdrm libevdev librga openal-soft ${OPENGLES}"
PKG_TOOLCHAIN="manual"
case "${DEVICE}" in
  RK3326|RG351P|RG351V|RG351MP|RK3566|RG353|RG503|RGARCD) PKG_DEPENDS_TARGET+=" vulkan-headers malisx2" ;;
esac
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
  local vulkan=0
  case "${DEVICE}" in RK3326|RG351P|RG351V|RG351MP|RK3566|RG353|RG503|RGARCD) vulkan=1 ;; esac
  make CC="${CC}" CXX="${CXX}" CPP="${CPP}" LD="${CXX}" PLATFORM=linux-go2 config=release ARCH= verbose=1 VULKAN="$vulkan"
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
