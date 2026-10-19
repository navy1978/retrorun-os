# Curated systems and ROM directories

The maintained list is `distributions/RetroRunOS/packages/retrorun-system/sources/es_systems.cfg`.
It is a reviewed subset of RetroRun-compatible systems, not AmberELEC's complete
directory tree. Empty systems remain hidden in the launcher.

| System IDs | Packaged core |
| --- | --- |
| gb, gbc | Gambatte |
| gba | mGBA |
| snes | Snes9x2010 |
| psx | PCSX ReARMed |
| megadrive, mastersystem, gamegear, segacd | Genesis Plus GX |
| sega32x | PicoDrive |
| atari2600 | Stella |
| nes | FCEUmm |
| dreamcast | Flycast 2022 Low-End |

The build-host helper `tools/generate-retrorun-systems.py` validates IDs, unique
names, ROM paths and the presence of core/extensions, then exports
`/usr/share/retrorun-os/systems.list`. First-boot setup reads this small list to
create `/storage/roms/<system>` and `/storage/saves/<system>` in one mkdir call, without an XML parser
or Python on the console. It preserves existing configuration and user files.
The image checker also verifies the list against the XML and shipped cores.
Adding a supported system therefore requires its core and launch configuration;
no second hard-coded directory list needs updating.

## Dreamcast candidate

The package reuses the existing Flycast 2022 Low-End revision
`f254ccf92d2eda240c1d3ae9df6a29caf13c648a`. The RetroRun OS override preserves the
SDK link flags and disables optional OpenMP support for this native GLES profile,
avoiding an additional libgomp dependency. Other distributions' recipes and the
core repository are unchanged.

- Core: `/system/cores/flycast2022_libretro.so`.
- Optional override: `/storage/cores/flycast2022_libretro.so`.
- ROMs: `/storage/roms/dreamcast`.
- Configured formats: `.chd`, `.gdi`, `.cdi`, `.cue`, `.m3u`, taken from the core's
  advertised extensions. CHD is the format exercised in the initial test.
- BIOS directory: `/storage/bios/dc`, beneath the system-directory argument
  `/storage/bios`. Supply your own `dc_boot.bin` and `dc_flash.bin`.
- VMU/save directory: `/storage/saves/dreamcast`, supplied through the existing
  structured RetroRun launch configuration. The profile sets
  `flycast2022_per_content_vmus = All VMUs`: four per-game VMU files were verified
  in this directory after a real launch/exit. The core's unconfigured shared-VMU
  default instead uses the BIOS directory; existing shared VMUs are not deleted
  or automatically migrated.

The candidate built for RG351MP and loaded through its actual libretro exports
on the console. A ChuChu Rocket CHD launch and normal exit returned status 0 and
restored the selected game. Visual output, controls, performance and broader game
compatibility still need physical testing. ROMs, BIOS files and existing save
states are not included in the source or image. Dreamcast scraping is not yet
implemented; do not confuse emulator support with scraper coverage.
During the game, the main process was verified to be the session supervisor
with no SDL libraries mapped; the launcher executable returned after normal exit.
The live alpha1 uses storage overrides for this trial; its read-only SYSTEM image
has not been replaced.

## Remaining coverage and storage work

Other documented RetroRun families such as N64, PSP, Naomi and Atomiswave are not
enabled merely because a matching icon or directory name exists. Integrate and
validate their cores/configuration before extending this subset.

The alpha2 candidate uses the same reviewed list to provision the desktop-readable
GAMES partition; see [storage](storage.md) for the first-boot transaction.
Current live storage remains ext4; no exFAT partition or SD repartitioning has
been deployed by this integration.

## Reproduce the package builds

On the existing Linux build VM (not the macOS shell):

```sh
cd /home/navy78/retrorun-os
export DISTRO=RetroRunOS PROJECT=Rockchip DEVICE=RG351MP ARCH=aarch64
export RETRORUN_OS_SDK=/home/navy78/AmberELEC-rg35-integration-20260920/build.AmberELEC-RG351MP.aarch64/toolchain
./scripts/build flycast2022
./scripts/build exfat
./scripts/build retrorun-storage
./scripts/build retrorun-system
```

These are incremental package builds, not a rebuilt/flashable exFAT image.
For physical acceptance, select Dreamcast and the supplied owned test CHD,
launch with A, verify picture/audio/controls, exit RetroRun normally and verify
that the same game is selected. Repeat and check that per-game VMUs persist.
Keep saves backed up when changing core versions; state compatibility is not
implied by this launch test.
