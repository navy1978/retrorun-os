PKG_NAME="vulkan-loader"
PKG_VERSION="1.3.290"
PKG_SHA256="a1f0d80c4ee448d4fa37d1d4a4c4cf1d6d0f5873d3ca6dffe2a9498e6e654142"
PKG_SITE="https://github.com/KhronosGroup/Vulkan-Loader"
PKG_URL="https://codeload.github.com/KhronosGroup/Vulkan-Loader/tar.gz/refs/tags/v${PKG_VERSION}"
PKG_SOURCE_NAME="${PKG_NAME}-${PKG_VERSION}.tar.gz"
PKG_SOURCE_DIR="Vulkan-Loader-${PKG_VERSION}"
PKG_LICENSE="Apache-2.0"
PKG_DEPENDS_TARGET="toolchain vulkan-headers"
PKG_TOOLCHAIN="cmake"
PKG_LONGDESC="Vulkan ICD loader"
PKG_CMAKE_OPTS_TARGET="-DBUILD_TESTS=OFF -DBUILD_WSI_XCB_SUPPORT=OFF -DBUILD_WSI_XLIB_SUPPORT=OFF \
  -DBUILD_WSI_WAYLAND_SUPPORT=OFF -DBUILD_WSI_DIRECTFB_SUPPORT=OFF"

pre_configure_target() {
  # Bind internal calls to the loader when libMali is already loaded.
  export LDFLAGS="${LDFLAGS} -Wl,-Bsymbolic-functions"
}
