. "${ROOT}/packages/devel/glibc/package.mk"
if [ -n "${RETRORUN_OS_SDK}" ]; then
  unset -f post_unpack pre_configure_target post_makeinstall_target post_makeinstall_init
  PKG_URL=""
  PKG_TOOLCHAIN="manual"
  PKG_DEPENDS_TARGET="toolchain"
  PKG_DEPENDS_HOST=""
  PKG_DEPENDS_INIT="toolchain"
  configure_target() { :; }
  make_target() { :; }
  makeinstall_target() {
    mkdir -p "${INSTALL}/usr/lib" "${INSTALL}/etc"
    for pattern in 'ld-linux*.so*' 'libc.so.6' 'libm.so*' 'libpthread.so*' 'libdl.so*' 'librt.so*' 'libresolv.so*' 'libnss_*.so*' 'libutil.so*' 'libanl.so*' 'libcrypt.so*'; do
      for lib in ${TOOLCHAIN}/${TARGET_NAME}/sysroot/usr/lib/${pattern}; do
        [ ! -e "${lib}" ] || cp -a "${lib}" "${INSTALL}/usr/lib/"
      done
    done
    cp "${ROOT}/packages/devel/glibc/config/nsswitch-target.conf" "${INSTALL}/etc/nsswitch.conf"
    cp "${ROOT}/packages/devel/glibc/config/host.conf" "${INSTALL}/etc/"
    cp "${ROOT}/packages/devel/glibc/config/gai.conf" "${INSTALL}/etc/"
    debug_strip "${INSTALL}/usr/lib"
  }
  configure_init() { :; }
  make_init() { :; }
  makeinstall_init() { makeinstall_target; }
else
  PKG_DIR="${ROOT}/packages/devel/glibc"
fi
