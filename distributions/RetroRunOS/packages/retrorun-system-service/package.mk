# Independent backend: no SDL, UI assets or resident systemd service.
PKG_NAME="retrorun-system-service"
PKG_VERSION="0.1.0-ge71715f9e0bd"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="3a57f1f75340c59d211fa466cda36d575c25718d9f49971480ebd8695b294d7b"
PKG_DEPENDS_TARGET="toolchain pugixml dbus alsa-lib curl"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="On-demand network, audio and RetroAchievements account/activity backend"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release"
configure_package() {
  PKG_CMAKE_SCRIPT="${PKG_BUILD}/components/system-service/CMakeLists.txt"
}
pre_configure_target() {
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/share/licenses/retrorun-system-service"
  cp retrorun-system-service "${INSTALL}/usr/bin/"
  cp "${PKG_BUILD}/components/system-service/rcheevos-auth/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-system-service/rcheevos-MIT"
  cp "${PKG_BUILD}/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-system-service/COPYING"
}
