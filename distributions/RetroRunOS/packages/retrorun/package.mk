PKG_NAME="retrorun"
PKG_VERSION="56fddbafa2e579860a893b6027f35d98d8893700"
PKG_LICENSE="GPLv2"
PKG_SITE="https://github.com/navy1978/retrorun"
PKG_URL="${PKG_SITE}.git"
PKG_DEPENDS_TARGET="toolchain libdrm libpng libevdev librga openal-soft curl zlib ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_NEED_UNPACK="${PKG_DIR}/patches"
PKG_LONGDESC="Native RetroRun GO2/DRM runtime"
configure_target() { :; }
make_target() {
  # Resolve transitive shared libraries inside this SDK, including seeded SDKs.
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
  make CC="${CC}" CXX="${CXX}" CPP="${CPP}" LD="${CXX}" PLATFORM=linux-go2 config=release ARCH= verbose=1
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun "${INSTALL}/usr/bin/"
  mkdir -p "${INSTALL}/usr/share/licenses/retrorun"
  cp "${PKG_BUILD}/deps/minizip/LICENSE" "${INSTALL}/usr/share/licenses/retrorun/minizip.txt"
  mkdir -p "${INSTALL}/usr/share/retrorun-os"
  runtime_version="$(sed -n 's/^std::string release = "\([^"]*\)";.*/\1/p' "${PKG_BUILD}/src/globals.cpp")"
  [ -n "${runtime_version}" ] || runtime_version="unknown"
  printf '%s (%s, OS viewport fix, ZIP support)\n' "${runtime_version}" "${PKG_VERSION:0:7}" > "${INSTALL}/usr/share/retrorun-os/retrorun-version"
}
