PKG_NAME="wlan-firmware"
PKG_VERSION="12fe085fa4096dedd82a9af0901fb8721379011f"
PKG_LICENSE="Redistributable"
PKG_SITE="https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/"
PKG_DEPENDS_TARGET="toolchain rfkill"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Official MT7601U firmware for the prototype USB Wi-Fi adapter"
configure_target() { :; }
make_target() { :; }
makeinstall_target() {
  mkdir -p "${INSTALL}/$(get_full_firmware_dir)/mediatek" "${INSTALL}/usr/share/licenses/mt7601u"
  cp mt7601u.bin "${INSTALL}/$(get_full_firmware_dir)/mediatek/"
  # The inherited 4.4 driver requests the old top-level filename.
  ln -s mediatek/mt7601u.bin "${INSTALL}/$(get_full_firmware_dir)/mt7601u.bin"
  cp LICENCE.ralink_a_mediatek_company_firmware SOURCE "${INSTALL}/usr/share/licenses/mt7601u/"
}
