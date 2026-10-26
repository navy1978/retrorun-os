# Source export from launcher commit d6be62956518c42cef8393432906473fab8cac9d.
# Independent on-demand backend: no SDL/UI/theme or service-unit dependency.
PKG_NAME="retrorun-scraper"
PKG_VERSION="1.0.0-rc.1-gd6be62956518"
PKG_LICENSE="GPL-3.0"
PKG_SITE="https://github.com/navy1978/retrorun-launcher"
PKG_URL="file://${DISTRO_DIR}/${DISTRO}/sources/retrorun-components/retrorun-components-${PKG_VERSION}.tar.xz"
PKG_SOURCE_DIR="retrorun-components-${PKG_VERSION}"
PKG_SHA256="f454eb9c827b70a274cb5a93e2d2b4a08cbbbaa92f8c0e0de6914168f4cdfba6"
PKG_DEPENDS_TARGET="toolchain pugixml curl openssl zlib"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="Autonomous Libretro scraper and metadata backend, started only on request"
PKG_NEED_UNPACK="${DISTRO_DIR}/${DISTRO}/sources/retrorun-components"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release"
configure_package() {
  PKG_CMAKE_SCRIPT="${PKG_BUILD}/components/scraper/CMakeLists.txt"
}
pre_configure_target() {
  # Seeded compiler wrappers retain their donor search paths. Resolve curl's
  # transitive target DSOs in this sysroot at link time without an ELF RPATH.
  export LDFLAGS="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib -Wl,-rpath-link,${SYSROOT_PREFIX}/lib"
}
pre_unpack() {
  printf '%s  %s\n' "${PKG_SHA256}" "${PKG_SOURCE_NAME}" | sha256sum -c -
}
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/bin" "${INSTALL}/usr/share/licenses/retrorun-scraper"
  cp retrorun-scraper "${INSTALL}/usr/bin/"
  cp "${PKG_BUILD}/third_party/minizip/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-scraper/minizip.txt"
  cp "${PKG_BUILD}/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-scraper/COPYING"
  cp "${PKG_BUILD}/third_party/libchdr/LICENSE.txt" "${INSTALL}/usr/share/licenses/retrorun-scraper/libchdr.txt"
  cp "${PKG_BUILD}/third_party/libchdr/DR_FLAC_LICENSE.txt" "${INSTALL}/usr/share/licenses/retrorun-scraper/dr_flac.txt"
  cp "${PKG_BUILD}/third_party/libchdr/deps/lzma-25.01/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-scraper/lzma.txt"
  cp "${PKG_BUILD}/third_party/libchdr/deps/zstd-1.5.7/LICENSE" "${INSTALL}/usr/share/licenses/retrorun-scraper/zstd.txt"
}
