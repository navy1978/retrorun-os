# RG552 bring-up

The RG552 uses RK3399 and Mali T860. RetroRun OS inherits its board profile,
kernel configuration and Rockchip bootloader recipes from AmberELEC. Build
the SDK and the boot packages independently of the RK3566 targets.

```sh
make toolchain-RK3399
make rg552-boot
```

The current release matrix remains on RK3326. Before enabling a full RG552
image, build and audit its cores, verify the boot partition and GAMES layout,
then test SD boot, panel, controls, audio and updates on an RG552.

[AmberELEC RG552 profile](https://github.com/AmberELEC/AmberELEC/tree/66feb7579b600ed1bd38802b98d5b2521008d8b7/projects/Rockchip/devices/RG552)
