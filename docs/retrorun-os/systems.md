# Configured systems and ROM directories

The authoritative list is `distributions/RetroRunOS/packages/retrorun-system/sources/es_systems.cfg`.
RetroRun OS is derived from AmberELEC, but ships its own curated system list;
this is not the complete AmberELEC catalog. Empty systems remain hidden.
Configured support is distinct from physical certification of every game/core.

| System IDs | Default core file |
| --- | --- |
| `gb`, `gbc` | `gambatte_libretro.so` |
| `gba` | `mgba_libretro.so` |
| `snes` | `snes9x2010_libretro.so` |
| `psx` | `pcsx_rearmed_libretro.so` |
| `megadrive`, `mastersystem`, `gamegear`, `segacd` | `genesis_plus_gx_libretro.so` |
| `sega32x` | `picodrive_libretro.so` |
| `atari2600` | `stella_libretro.so` |
| `nes` | `fceumm_libretro.so` |
| `dreamcast`, `naomi`, `atomiswave` | `flycast2022_libretro.so` |
| `saturn` | `yabasanshiro_libretro.so` |
| `n64` | `mupen64plus_rearmed_libretro.so` |
| `psp` | `ppsspp_libretro.so` |
| `atarijaguar` | `virtualjaguar_libretro.so` |
| `dos` | `dosbox_pure_libretro.so` |
| `virtualboy` | `beetle_vb_libretro.so` |
| `arcade`, `arcade-tate`, `mame` | `mame2003_plus_libretro.so` |
| `fbneo-tate`, `fbneo`, `neogeo` | `fbneo_libretro.so` |
| `neogeocd` | `neocd_libretro.so` |
| `ngp`, `ngpc` | `beetle_ngp_libretro.so` |

`tools/generate-retrorun-systems.py` validates IDs, ROM paths and required fields,
then exports `/usr/share/retrorun-os/systems.list`. Setup uses it to create the
matching ROM/save directories without an XML parser on the device. The image
validator checks the list against the XML and packaged cores.

The configured executable is `/usr/bin/retrorun` (native GO2 by default).
Core Manager can provide compatible alternatives where available. Read each
core's requirements for supported formats and BIOS files; a filename extension
alone does not establish compatibility. ROMs, proprietary BIOS files and keys
are not included. Keep each core's upstream licensing and attribution.

### Dreamcast on RG351MP

Flycast, Flycast 2021 and Flycast 2022 LE start in OpenGL. In the in-game
Video menu, select Vulkan under **Renderer (restart)** and relaunch the
game. Choose OpenGL in the same menu to switch back.

### PSP on RG351MP

The factory profile starts PPSSPP 2.0.2 standalone. It uses direct Vulkan
through the bundled MaliSX2 driver and falls back to GLES if Vulkan fails
during startup. Press Select+Start during play to exit. Standalone saves
are under `/storage/saves/psp/standalone/ppsspp/PSP`.

To switch the PSP profile to the libretro core, write `libretro` in
`/storage/.config/ppsspp-emulator`. Write `standalone` to restore automatic
Vulkan selection or `gles` to use standalone GLES. A selected libretro
save state always opens in its original core.

Use the [release checklist](release-validation.md) to record actual hardware
results. Experimental branches and historical alpha results do not certify the
current image.
