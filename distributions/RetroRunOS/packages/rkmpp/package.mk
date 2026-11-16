# SPDX-License-Identifier: GPL-2.0-or-later
# Full MPP build matching the tested RG351MP media stack.
PKG_NAME="rkmpp"
PKG_VERSION="c08762ebfadeb4e986d2fed993bc7a54862d3ebe"
PKG_SHA256="82da3d7ea5926021d48fcaf56cde2e6cb39c3eaad11e06f3cf2a9bfbb3133852"
PKG_ARCH="aarch64"
PKG_LICENSE="Apache-2.0"
PKG_SITE="https://github.com/rockchip-linux/mpp"
PKG_URL="${PKG_SITE}/archive/${PKG_VERSION}.tar.gz"
PKG_DEPENDS_TARGET="toolchain libdrm linux"
PKG_LONGDESC="Rockchip MPP 1.1.0 media decoder matching RetroRun OS playback"
PKG_CMAKE_OPTS_TARGET="-DBUILD_SHARED_LIBS=ON"
pre_configure_target() {
  # Older SDK headers lack this standard UAPI header. Use our actual kernel's
  # header privately; never replace SDK headers or vendor graphics libraries.
  mkdir -p "${PKG_BUILD}/compat/linux"
  cp "$(get_build_dir linux)/include/uapi/linux/dma-buf.h" "${PKG_BUILD}/compat/linux/"
  export CFLAGS="${CFLAGS//-Ofast/-O2} -fno-fast-math -mno-outline-atomics -I${PKG_BUILD}/compat"
  export CXXFLAGS="${CXXFLAGS//-Ofast/-O2} -fno-fast-math -mno-outline-atomics -I${PKG_BUILD}/compat"
}
make_target() {
  # Upstream's ancillary tests are not part of the runtime package.
  cmake --build . --target rockchip_mpp -- -j${CONCURRENCY_MAKE_LEVEL}
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/lib" "${INSTALL}/usr/share/licenses/rkmpp"            "${SYSROOT_PREFIX}/usr/lib/pkgconfig" "${SYSROOT_PREFIX}/usr/include/rockchip"
  cp -a mpp/librockchip_mpp.so* "${INSTALL}/usr/lib/"
  cp -a mpp/librockchip_mpp.so* "${SYSROOT_PREFIX}/usr/lib/"
  cp "${PKG_BUILD}/inc/"*.h "${SYSROOT_PREFIX}/usr/include/rockchip/"
  cp rockchip_mpp.pc "${SYSROOT_PREFIX}/usr/lib/pkgconfig/"
  cp -a "${PKG_BUILD}/LICENSES/." "${INSTALL}/usr/share/licenses/rkmpp/"
}
