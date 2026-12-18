# RG552 bring-up

The RG552 uses RK3399 and Mali T860. RetroRun OS inherits its board profile,
kernel configuration and Rockchip bootloader recipes from AmberELEC. Build
the SDK and the boot packages independently of the RK3566 targets.

```sh
make toolchain-RK3399
make rg552-boot
```

The SD preview has been tested on an RG552, including the launcher and
IPTV with Rockchip hardware decoding and software fallback. R9 seeds
`media` in the GAMES exFAT partition before flashing. The
[`post-flash.sh`](../../tools/rg552-preview/post-flash.sh) hook on the
preview boot partition recreates missing `media` and `update` directories
on the selected SD card. The preview uses the tested AmberELEC boot stack
with internal eMMC excluded from the Linux DTB.

The release workflow still builds RK3326 images. A regular RG552 release
needs a reproducible image build, a core audit and update validation.

[AmberELEC RG552 profile](https://github.com/AmberELEC/AmberELEC/tree/66feb7579b600ed1bd38802b98d5b2521008d8b7/projects/Rockchip/devices/RG552)
