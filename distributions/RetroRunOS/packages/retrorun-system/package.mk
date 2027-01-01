PKG_NAME="retrorun-system"
PKG_VERSION="0.1.0"
PKG_LICENSE="GPL-2.0-or-later"
PKG_TOOLCHAIN="manual"
# Kernel exFAT support is built in. Prepare the small native format/check tools
# without enabling the inherited EXFAT option's second, overlapping tool suite.
PKG_DEPENDS_TARGET="toolchain Python3 avahi samba mpv rclone retrorun-portmaster retrorun retrorun-launcher retrorun-arcade-check retrorun-scraper retrorun-core-manager retrorun-library-service retrorun-system-service retrorun-device retrorun-storage exfat ntfs-3g_ntfsprogs ${RETRORUN_CORES}"
PKG_DEPENDS_TARGET+=" ppsspp-standalone"
if [ "${DEVICE}" = RG351MP ]; then
  PKG_DEPENDS_TARGET+=" bigpemu"
fi
PKG_LONGDESC="Minimal RetroRun OS configuration and boot integration"
PKG_NEED_UNPACK="${PKG_DIR}/sources ${DISTRO_DIR}/${DISTRO}/cores-base.conf ${DISTRO_DIR}/${DISTRO}/options ${DISTRO_DIR}/${DISTRO}/device-options ${ROOT}/tools/generate-retrorun-systems.py ${ROOT}/tools/prepare-retrorun-core-options.py ${ROOT}/tools/prepare-retrorun-core-defaults.py ${ROOT}/packages/games/tools/retrorun/retrorun.cfg ${DISTRO_DIR}/${DISTRO}/packages/retrorun-core-manager/catalogs"
configure_target() { :; }
make_target() { :; }
makeinstall_target() {
  mkdir -p "${INSTALL}/usr/config/retrorun-launcher" "${INSTALL}/usr/config/retrorun" "${INSTALL}/usr/config/retrorun-os" "${INSTALL}/usr/config/SDL-GameControllerDB" "${INSTALL}/usr/lib/retrorun-os" "${INSTALL}/usr/share/retrorun-os"
  "${TOOLCHAIN}/bin/python3" "${ROOT}/tools/generate-retrorun-systems.py" \
    es_systems.cfg --factory-device "${DEVICE}" > "${INSTALL}/usr/config/retrorun-launcher/es_systems.cfg" \
    || die "RetroRun OS factory system configuration generation failed"
  if [ "${DEVICE}" = RGARCD ]; then
    for directory in dev flash proc run storage sys tmp var; do
      mkdir -p "${INSTALL}/$directory"
    done
  fi
  local previous_systems
  previous_systems="$(mktemp)"
  "${TOOLCHAIN}/bin/python3" "${ROOT}/tools/generate-retrorun-systems.py" \
    es_systems.cfg --factory-device "${DEVICE}" --previous-factory > "$previous_systems" \
    || die "Previous factory system configuration generation failed"
  sha256sum "$previous_systems" es_systems.cfg | cut -d ' ' -f 1 \
    > "${INSTALL}/usr/share/retrorun-os/previous-system-defaults.sha256"
  rm -f "$previous_systems"
  case "${DEVICE}" in
    RG353|RG503|RG552|RGARCD)
      printf 'sd-v1\n' > "${INSTALL}/usr/share/retrorun-os/ota-sd-layout"
      ;;
  esac
  cp retrorun-profiles.xml "${INSTALL}/usr/config/retrorun-launcher/"
  cp retrorun.cfg "${INSTALL}/usr/config/retrorun/"
  sed -i "s/^retrorun_device_name = .*/retrorun_device_name = ${DEVICE}/" "${INSTALL}/usr/config/retrorun/retrorun.cfg"
  cp "${PKG_DIR}/sources/SDL_GameControllerDB/gamecontrollerdb.txt" "${INSTALL}/usr/config/SDL-GameControllerDB/"
  touch "${INSTALL}/usr/share/retrorun-os/storage-browser"
  cp storage-roots "${INSTALL}/usr/share/retrorun-os/"
  cp system-profile-baseline.xml "${INSTALL}/usr/share/retrorun-os/"
  cp setup.sh fs-resize mount-games games-ready restore-ready merge-core-defaults ssh-welcome "${INSTALL}/usr/lib/retrorun-os/"
  cp "${DISTRO_DIR}/${DISTRO}/branding/retrorun-os-logo.png" "${INSTALL}/usr/share/retrorun-os/"
  "${TOOLCHAIN}/bin/python3" "${ROOT}/tools/generate-retrorun-systems.py" \
    es_systems.cfg > "${INSTALL}/usr/share/retrorun-os/systems.list" \
    || die "RetroRun OS system directory export failed"
  chmod 755 "${INSTALL}/usr/lib/retrorun-os/"*
  if [ -n "${RETRORUN_OS_SSH_KEY}" ]; then
    cp "${RETRORUN_OS_SSH_KEY}" "${INSTALL}/usr/config/retrorun-os/authorized_keys"
  fi
}
install_power_policy() {
  mkdir -p "${INSTALL}/usr/lib/systemd/logind.conf.d" "${INSTALL}/usr/lib/systemd/sleep.conf.d"
  cp "${PKG_DIR}/sources/power-key.conf" "${INSTALL}/usr/lib/systemd/logind.conf.d/60-retrorun-power.conf"
  cp "${PKG_DIR}/sources/suspend.conf" "${INSTALL}/usr/lib/systemd/sleep.conf.d/60-retrorun-suspend.conf"
  if [ "${DEVICE}" = RG351V ]; then
    install -Dm755 "${PKG_DIR}/sources/rg351v-sleep" "${INSTALL}/usr/lib/systemd/system-sleep/60-retrorun-rg351v"
  fi
}
post_install() {
  mkdir -p "${INSTALL}/system/cores" "${INSTALL}/etc/openal" "${INSTALL}/usr/share/licenses/retrorun-os"
  for core in "${INSTALL}/usr/lib/libretro/"*.so; do
    [ ! -f "${core}" ] || mv "${core}" "${INSTALL}/system/cores/"
  done
  rmdir "${INSTALL}/usr/lib/libretro"
  # Cores are already stripped by their package builds: bind official DATs to
  # these exact installed bytes, never to a generic core filename/version label.
  for package in fbneo mame2003-plus; do
    source="$(get_build_dir "${package}")"
    revision="$(get_pkg_version "${package}")"
    if [ "${package}" = fbneo ]; then
      core=fbneo_libretro.so
      dat="${source}/dats/FinalBurn Neo (ClrMame Pro XML, Arcade only).dat"
      url="https://github.com/libretro/FBNeo/tree/${revision}/dats"
    else
      core=mame2003_plus_libretro.so
      dat="${source}/metadata/mame2003-plus.xml"
      url="https://github.com/libretro/mame2003-plus-libretro/blob/${revision}/metadata/mame2003-plus.xml"
    fi
    "${TOOLCHAIN}/bin/python3" "${SYSROOT_PREFIX}/usr/lib/retrorun-build/compile-arcade-dat.py" \
      --dat "${dat}" --core "${INSTALL}/system/cores/${core}" \
      --out "${INSTALL}/usr/share/retrorun-arcade-check/${core}" \
      --revision "${revision}" --source-url "${url}" \
      || die "Cannot bind official arcade DAT to installed ${core}"
    mkdir -p "${INSTALL}/usr/share/licenses/retrorun-arcade-check/dats"
    cp "${source}/LICENSE.md" "${INSTALL}/usr/share/licenses/retrorun-arcade-check/dats/${package}-LICENSE.md"
    if [ "${package}" = fbneo ]; then
      cp "${source}/src/license.txt" "${INSTALL}/usr/share/licenses/retrorun-arcade-check/dats/fbneo-license.txt"
    fi
  done
  "${TOOLCHAIN}/bin/python3" "${ROOT}/tools/prepare-retrorun-core-options.py" \
    "${INSTALL}" "${DISTRO_DIR}/${DISTRO}/packages/retrorun-core-manager/catalogs" --device "$DEVICE" --omit-unaudited \
    || die "RetroRun core option catalogs do not match installed cores"
  sed "s/^retrorun_device_name = .*/retrorun_device_name = ${DEVICE}/" "${PKG_DIR}/sources/retrorun-platform.cfg" > "${PKG_BUILD}/retrorun-platform-device.cfg"
  "${TOOLCHAIN}/bin/python3" "${ROOT}/tools/prepare-retrorun-core-defaults.py" \
    --reference "${ROOT}/packages/games/tools/retrorun/retrorun.cfg" \
    --catalogs "${INSTALL}/usr/share/retrorun-core-manager/core-options" \
    --platform "${PKG_BUILD}/retrorun-platform-device.cfg" \
    --output "${INSTALL}/usr/config/retrorun/retrorun.cfg" \
    || die "RetroRun core defaults import failed"
  ln -sfn /storage/roms "${INSTALL}/roms"
  cp "${PKG_DIR}/sources/profile" "${INSTALL}/etc/profile"
  printf 'drivers=alsa
' > "${INSTALL}/etc/openal/alsoft.conf"
  printf 'defaults.pcm.card 0
defaults.ctl.card 0
' > "${INSTALL}/etc/asound.conf"
  cp "${PKG_DIR}/sources/setup.sh" "${INSTALL}/usr/bin/userconfig-setup"
  cp "${PKG_DIR}/sources/fs-resize" "${INSTALL}/usr/lib/libreelec/fs-resize"
  chmod 755 "${INSTALL}/usr/bin/userconfig-setup" "${INSTALL}/usr/lib/libreelec/fs-resize"
  install -m 0755 "${PKG_DIR}/sources/retrorun-ota" "${INSTALL}/usr/bin/retrorun-ota"
  install -m 0755 "${PKG_DIR}/sources/retrorun-network-access" "${INSTALL}/usr/bin/retrorun-network-access"
  cp "${PKG_DIR}/sources/network-base-setup" "${INSTALL}/usr/sbin/network-base-setup"
  chmod 755 "${INSTALL}/usr/sbin/network-base-setup"
  # Refresh the first-boot default even when busybox's package was cached.
  # Existing writable user passwords are not replaced during normal setup.
  sed -i '/^root:/d' "${INSTALL}/usr/cache/shadow"
  add_user root "${ROOT_PASSWORD}" 0 0 "Root User" "/storage" "/bin/sh"
  sed -i '/^PermitRootLogin /d; /^PasswordAuthentication /d; /^KbdInteractiveAuthentication /d; /^StrictModes /d' "${INSTALL}/etc/ssh/sshd_config"
  printf '\nPasswordAuthentication yes\nKbdInteractiveAuthentication no\nPermitRootLogin yes\nStrictModes yes\n' >> "${INSTALL}/etc/ssh/sshd_config"
  sed -i '/^ConditionKernelCommandLine=/d; /^ConditionPathExists=/d; /^Description=/a After=userconfig.service\nRequires=userconfig.service\nConditionPathExists=!/storage/.config/retrorun-ssh-disabled' "${INSTALL}/usr/lib/systemd/system/sshd.service"
  # The profile supplies the device before RetroRun's early hardware detection.
  printf 'DEVICE_NAME=%s\nRETRORUN_MPV_TS_RECOVERY=1\n' "${DEVICE}" > "${INSTALL}/usr/share/retrorun-os/device.env"
  # These services are not part of the prototype's functionality.
  for service in add-entropy.service add-random-at-shutdown.service debug-shell.service debugconfig.service shell.service show-version.service systemd-timesyncd-setup.service wait-time-sync.service; do
    find "${INSTALL}/usr/lib/systemd/system" -type l -name "${service}" -delete
  done
  # Native logind handles press duration and kernel wake; no competing input daemon.
  install_power_policy
  # No background Wi-Fi scanning, tethering or mandatory online boot wait.
  sed -i 's/^BackgroundScanning =.*/BackgroundScanning = false/' "${INSTALL}/etc/connman/main.conf"
  find "${INSTALL}/usr/lib/systemd/system" -type l -name '*wait-online*' -delete
  mkdir -p "${INSTALL}/usr/lib/systemd/system/sysinit.target.wants"
  ln -sfn ../systemd-random-seed.service "${INSTALL}/usr/lib/systemd/system/sysinit.target.wants/systemd-random-seed.service"
  mkdir -p "${INSTALL}/usr/lib/systemd/system/systemd-hwdb-update.service.d"
  cp "${PKG_DIR}/system.d/systemd-hwdb-update.service.d/10-retrorun-vendor.conf" \
    "${INSTALL}/usr/lib/systemd/system/systemd-hwdb-update.service.d/"
  mkdir -p "${INSTALL}/usr/lib/systemd/system/systemd-timesyncd.service.d"
  cp "${PKG_DIR}/system.d/systemd-timesyncd.service.d/20-manual-clock.conf" "${INSTALL}/usr/lib/systemd/system/systemd-timesyncd.service.d/"
  cp "${PKG_DIR}/system.d/retrorun-manual-clock.service" "${INSTALL}/usr/lib/systemd/system/"
  enable_service retrorun-manual-clock.service
  enable_service retrorun-launcher.service
}
