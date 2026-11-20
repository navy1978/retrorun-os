# RG351P / RG351M trial image

RetroRun OS is derived from AmberELEC. RG351P and RG351M share the AmberELEC RG351P board profile: `rk3326-rg351p-linux.dtb`, `rg351p` U-Boot and a 320×480 panel displayed as 480×320. The DT model is `Anbernic RG351P` on both variants. This is a separate image from RG351MP.

Build on the documented Linux VM with the existing compatible AArch64 SDK:

```sh
DEVICE=RG351P RETRORUN_OS_SDK=/path/to/compatible/toolchain ./tools/build-retrorun-os.sh
```

Use a dedicated build directory; the helper keeps RG351P and RG351MP outputs separate. The inherited SDL KMSDRM rotation patch, kernel configuration and U-Boot board selection must be rebuilt for RG351P. The frontend defaults and image model guard use that board ID. First-start and logo output account for the portrait scanout. No SD2 is assumed: the single card contains BOOT, private STORAGE and GAMES. First boot creates the owned GAMES exFAT partition in the remaining capacity and restarts automatically; keep power connected.

Write the `.img.gz` using an image writer (or decompress to `.img` first). The whole selected card is replaced. After initialization, copy your own games into the GAMES system folders; no ROMs, BIOS, IPTV accounts or developer SSH key are included. Keep your existing card as a rollback. RG351M networking uses its own hardware; RG351P may need a supported USB Wi-Fi adapter.

The RG351MP launcher changes were physically accepted before this build. The P/M image is a trial: first boot, orientation, controls, audio, networking, games and media playback still require testing on an actual RG351P/M. A successful build or 480×320 UI fixture does not establish hardware compatibility.

References: [AmberELEC RG351P options](https://github.com/AmberELEC/AmberELEC/blob/dev/projects/Rockchip/devices/RG351P/options), [AmberELEC installation](https://amberelec.org/installation). Original copyright and license notices remain in their source projects.

The P/M first-start status is rendered directly at 480×320 with the 16-pixel Terminus font and then rotated pixel-for-pixel to the panel. Normal boot diagnostics use the 20-pixel console font, with metadata bounded to the 48 available columns. No 640×480 status downscaling is used on P/M. Compact launcher viewports use one scrolling caption line to preserve illustration space.

P/M brightness uses L3 + L1 (lower) / R1 (raise), handled by retrorun-device
for menus and games. The launcher and video player display backlight feedback.
The analogue wheel does not expose a reliable digital position; software volume
controls and their feedback remain available separately.

The wheel profile starts codec playback at full software gain when no explicit
software volume has been saved (237/237, -6.75dB on the checked P codec). The old
raw60% level was -42.13dB before wheel attenuation. Explicit software settings
remain available. The device daemon also exposes bounded P/M PWM rumble pulses
through a local abstract datagram endpoint; it leaves the backlight PWM alone.

P/M outputs use the codec's `HP` DAC path for both speakers and headphones.
Selecting its `SPK` class-D path produced very quiet output on the tested P,
even with both playback channels at 237/237. Switching only the route restored
usable volume; this change does not amplify PCM. Other board profiles retain
their speaker/headphone routing. A reported left/right imbalance remains under
investigation; no automatic balance correction is applied.

RetroRun FE declines the optional VFS interface for PCSX-ReARMed, allowing
unmodified distributed cores to use their internal file implementation. Their
legacy stdio adapter expects a zero seek-success status, whereas frontend VFS
callbacks return the resulting position. VFS remains available to other cores,
including Stella, which requires it. No PCSX core patch is needed in this image.
The runtime negotiates this policy by library identity before registering
callbacks, independently of the core filename.
