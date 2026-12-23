# RK3566 bring-up

This branch stages the RK3566 board options, kernel configurations, source pins, Mali G52 package and SD bootloader layout. The release builder exposes the validated RK3326 targets. Each new board needs a RetroRunOS SD image and hardware validation before it can enter that list.

| Device | Profile | Kernel DTB | U-Boot target |
| --- | --- | --- | --- |
| RG353M | RG353 | rk3566-353m.dtb | rg353 |
| RG353P | RG353 | rk3566-353p.dtb | rg353 |
| RG353V | RG353 | rk3566-353v.dtb | rg353 |
| RG503 | RG503 | rk3566-503.dtb | rg503 |
| ARC-D | RGARCD | rk3566-arc-d-sd-probe.dtb | arcd |

The RG353 and RG503 profiles come from AmberELEC commit 66feb7579b600ed1bd38802b98d5b2521008d8b7. Its kernel pin is AmberELEC/kernel-rk356x at 6564772b54d11ee1baba9e5c937d839829405c80. Its U-Boot pin is AmberELEC/uboot_anbernic_rk3566 at 94f633618000e12e8d8ac82eaeccc853e841f7f8.

The ARC-D profile comes from the hardware-tested AmberELEC firmware change f98ad8e9ff2cbe7f7af8ae4a60bc5da8a0ae8919. Keep its tested kernel 136868a02f7f48da6a143e1fc3ed911d47c6853c and U-Boot ac855fb4865927bd379a0cca3dfe492f6cd774a3 paired when building the first SD-only candidate.

The SD image bootloader uses the AmberELEC SPL, FIT and resource offsets of 32 KiB, 8 MiB and 12 MiB. The image writer checks that the files fit before writing. Use GPT and put the boot filesystem at sector 32768 or later. The RK3326 image layout and release core catalogs are separate.

Build the RK3566 SDK and the boot components on a Linux build host.

```sh
make toolchain-RK3566
make rk3566-boot DEVICE=RG353
make rk3566-boot DEVICE=RG503
make rk3566-boot DEVICE=RGARCD
```

The boot target builds the pinned kernel and its DTBs before packaging U-Boot, SPL and the resource image. Next audit the compiled cores for each target, then enable and produce SD-only preview images. Validate the SD root and GAMES discovery, board model and update eligibility. Verify the panel orientation, audio route, gamepad and hotkeys on each device. For the Android-capable models, verify booting without the Linux card and keep the internal eMMC outside the Linux update path. RG503 needs its own panel validation and ARC-D needs its six-button mapping.

[AmberELEC RG353 and RG503 source](https://github.com/AmberELEC/AmberELEC/tree/66feb7579b600ed1bd38802b98d5b2521008d8b7/projects/Rockchip/devices)

[AmberELEC ARC-D reference change](https://github.com/AmberELEC/AmberELEC/commit/f98ad8e9ff2cbe7f7af8ae4a60bc5da8a0ae8919)

The RG552 is a separate RK3399 target with an inherited board profile. See the [RG552 bring-up](rg552-bringup.md).

## RG353 SD preview

The RG353 preview uses GPT partitions 3, 4 and 5 for boot, storage and GAMES.
Its [post-flash hook](../../projects/Rockchip/devices/RG353/bootloader/preview-post-flash.sh)
enables the GPT-aware mount helper and restores an empty password cache from
the factory file. When repacking SYSTEM without root, give the image builder
read access to the factory shadow file and set its packed permissions back to
mode 000. Device setup replaces the generic factory FE model with the exact
model from the device tree.
