# Device roadmap

RetroRun OS currently builds images for **RG351P/M** and **RG351MP**.
Run `./tools/build-retrorun-os.sh --list-devices` for build targets and see
[the build guide](../manual-build.md) for prerequisites and verification.

| Expansion | First work |
| --- | --- |
| RG351V (RK3326) | Validate its boot configuration and panel variants, then test controls, audio and the second SD slot. |
| RG552 (RK3399) | Validate the separate boot chain, graphics stack and input/audio configuration with a matching SDK. |
| Other RK3326 models | Audit the boot and display detection inherited from upstream, then test each advertised model. |
| RG353 family and RG503 (RK3566) | Validate the RK3566 toolchain, kernel and graphics stack before testing the shared and model-specific images upstream uses. |

This roadmap covers both the [AmberELEC stable downloads](https://amberelec.org/download)
and the broader [AmberELEC prerelease device list](https://github.com/AmberELEC/AmberELEC-prerelease/releases).
An inherited device directory is a starting point. Each new target needs a
verified image and physical checks of cold boot, display, controls, audio,
storage and launch/return before it is listed as supported.
