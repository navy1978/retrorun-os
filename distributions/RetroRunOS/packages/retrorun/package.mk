PKG_NAME="retrorun"
PKG_VERSION="56fddbafa2e579860a893b6027f35d98d8893700"
PKG_LICENSE="GPLv2"
PKG_SITE="https://github.com/navy1978/retrorun"
PKG_URL="${PKG_SITE}.git"
PKG_DEPENDS_TARGET="toolchain libdrm libpng libevdev librga openal-soft curl zlib ${OPENGLES}"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Native RetroRun GO2/DRM runtime"
configure_target() { :; }
make_target() {
  make CC="${CC}" CXX="${CXX}" CPP="${CPP}" LD="${CXX}" PLATFORM=linux-go2 config=release ARCH= verbose=1
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin"
  cp retrorun "${INSTALL}/usr/bin/"
}
