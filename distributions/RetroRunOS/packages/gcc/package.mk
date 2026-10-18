. "${ROOT}/packages/lang/gcc/package.mk"
if [ -n "${RETRORUN_OS_SDK}" ]; then
  unset -f post_makeinstall_target pre_configure_target post_unpack
  PKG_URL=""
  PKG_TOOLCHAIN="manual"
  PKG_DEPENDS_TARGET="toolchain"
  PKG_DEPENDS_HOST=""
  PKG_DEPENDS_BOOTSTRAP=""
  configure_init() { :; }
  make_init() { :; }
  makeinstall_init() { makeinstall_target; }
  configure_target() { :; }
  make_target() { :; }
  makeinstall_target() {
    mkdir -p "${INSTALL}/usr/lib"
    cp -a "${TOOLCHAIN}/${TARGET_NAME}/lib64/"libstdc++.so* "${INSTALL}/usr/lib/"
    cp -a "${TOOLCHAIN}/${TARGET_NAME}/lib64/"libgcc_s.so* "${INSTALL}/usr/lib/"
    rm -f "${INSTALL}/usr/lib/"*-gdb.py
    ${STRIP} --strip-unneeded "${INSTALL}/usr/lib/"libstdc++.so* "${INSTALL}/usr/lib/"libgcc_s.so*
  }
else
  PKG_DIR="${ROOT}/packages/lang/gcc"
fi
