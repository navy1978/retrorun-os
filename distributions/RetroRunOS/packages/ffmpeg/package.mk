# SPDX-License-Identifier: GPL-2.0-or-later
PKG_NAME="ffmpeg"
PKG_VERSION="797387de1c9caa9170100d7217ee093d1897f750"
PKG_SHA256="b416221effba60e0408a2c72884f7c7b16eb253357054e4fcd1fdd578f407e94"
PKG_LICENSE="GPL-3.0-only"
PKG_SITE="https://github.com/nyanmisaka/ffmpeg-rockchip"
PKG_URL="${PKG_SITE}/archive/${PKG_VERSION}.tar.gz"
PKG_DEPENDS_TARGET="toolchain zlib bzip2 openssl rkmpp libdrm"
PKG_LONGDESC="FFmpeg Rockchip 6.1 with tested RKMPP and DRM PRIME decoding"
PKG_TOOLCHAIN="manual"
PKG_NEED_UNPACK="$(get_pkg_directory rkmpp)"
post_unpack() {
  # An archive inside another Git checkout must not report the enclosing OS's
  # commit as its FFmpeg version. Upstream version.sh prefers VERSION.
  printf '6.1.6-rkmpp-%s\n' "${PKG_VERSION:0:12}" > "${PKG_BUILD}/VERSION"
}
configure_target() {
  cd "${PKG_BUILD}"
  ./configure --prefix=/usr --arch=aarch64 --cpu=cortex-a35 --target-os=linux     --enable-cross-compile --cross-prefix="${TARGET_PREFIX}" --sysroot="${SYSROOT_PREFIX}"     --cc="${CC}" --cxx="${CXX}" --ar="${AR}" --nm="${NM}"     --host-cc="${HOST_CC}" --pkg-config="${TOOLCHAIN}/bin/pkg-config"     --enable-shared --disable-static --enable-gpl --enable-version3     --enable-rkmpp --enable-libdrm --enable-openssl --enable-network     --enable-zlib --enable-bzlib --enable-pthreads --disable-autodetect     --disable-doc --disable-debug --disable-ffplay --disable-avdevice --disable-postproc     --disable-encoders --enable-encoder=png,pcm_s16le --disable-muxers     --enable-muxer=mpegts,matroska,framemd5,rawvideo,framehash,null,image2,hash     --extra-cflags="${CFLAGS//-Ofast/-O2} -fno-fast-math -mno-outline-atomics"     --extra-ldflags="${LDFLAGS} -Wl,-rpath-link,${SYSROOT_PREFIX}/usr/lib"
}
make_target() { make; }
makeinstall_target() {
  make DESTDIR="${SYSROOT_PREFIX}" install
  make DESTDIR="${INSTALL}" install
  rm -f "${INSTALL}/usr/bin/ffmpeg" "${INSTALL}/usr/bin/ffprobe"
  rm -rf "${INSTALL}/usr/include" "${INSTALL}/usr/lib/pkgconfig"
  mkdir -p "${INSTALL}/usr/share/licenses/ffmpeg"
  cp "${PKG_BUILD}/COPYING.GPLv3" "${INSTALL}/usr/share/licenses/ffmpeg/"
}
