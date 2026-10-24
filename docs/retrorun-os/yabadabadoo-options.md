# Yabadabadoo core options and the ES bridge

Audited upstream revision: `59703097c1fa607d1ab524902264fd70fab0b368`.
Definitions: [`libretro_core_options.h`](https://github.com/ProRapSuperstarOriginalMaster/Yabadabadoo/blob/59703097c1fa607d1ab524902264fd70fab0b368/yabause/src/libretro/libretro_core_options.h).
Consumer: [`libretro.c`](https://github.com/ProRapSuperstarOriginalMaster/Yabadabadoo/blob/59703097c1fa607d1ab524902264fd70fab0b368/yabause/src/libretro/libretro.c).
The declarations were also captured through the existing libretro metadata probe
from the unmodified AArch64 build (`HAVE_THREADS=1`, `DYNAREC=0`): 16 options.
The checked-in test fixture records that audit and the declaration-header hash;
it is test data, not another runtime configuration format.

## Frontend boundary

The current RetroRun OS image uses **RetroRun Launcher**, not EmulationStation.
Its existing **Advanced options → Core options** menu consumes the independent
core-manager catalog and already exposes the 16 registered Yabadabadoo options.
No renderer or native-launcher settings system is added here.

The requested ES integration uses the pre-existing AmberELEC-compatible files:

1. `packages/ui/emulationstation/config/es_systems.cfg` adds optional
   Saturn / RetroRun / `yabadabadoo`; the existing default remains unchanged.
2. `es_features.cfg` declares this core's choices under the `retrorun` emulator.
3. ES's existing space-to-underscore feature names and distribution.conf scopes
   feed `packages/games/tools/retrorun/retrorun.sh`.
4. Only when `CORE=yabadabadoo`, that wrapper writes the exact core keys into
   its existing `RRCONF`, validates values and supplies `-c "$RRCONF"` at launch.
   The existing command line for other cores is unchanged.

This is the **RetroRun/libretro** launch route; it does not modify RetroArch
configuration, its audio driver, shaders, rewind, runahead or CPU governor.
These ES assets are not a new ES installation, core package or consolidated OS
image. A build actually shipping ES and the core must install the usual core at
its existing `/tmp/cores/yabadabadoo_libretro.so` location. The current isolated
native-launcher test installation is a different deployment and is not replaced.

## Exposed options

Every key below has prefix **`yabadabadoo_`**. Values are literal core values;
labels such as Off/On in ES are presentation only.

| Key suffix | ES preference | Supported values | Core default |
| --- | --- | --- | --- |
| `frameskip` | `frameskip_mode` | `disabled`, `auto`, `auto_threshold`, `fixed_interval` | `auto` |
| `frameskip_interval` | `frameskip_interval` | `1`, `2`, `3`, `4`, `5` | `2` |
| `frameskip_threshold` | `frameskip_threshold` | `15`, `18`, `21`, `24`, `27`, `30`, `33`, `36`, `39`, `42`, `45`, `48`, `51`, `54`, `57`, `60` | `33` |
| `frameskip_sprites` | `skip_polygon_drawing` | `disabled`, `enabled` | `disabled` |
| `vdp1_draw_timing` | `vdp1_draw_timing` | `frame_change`, `every_frame` | `frame_change` |
| `m68k_idle_skip` | `sound_cpu_idle_skipping` | `enabled`, `disabled` | `enabled` |
| `sound_thread` | `sound_cpu_on_second_core` | `enabled`, `disabled` | `enabled` |
| `rotation_line_color` | `rotation_line_colour` | `enabled`, `disabled` | `enabled` |
| `sh2_timeslice` | `sh2_time_slice` | `deciline`, `line` | `line` |
| `numthreads` | `number_of_threads` | `1`, `2`, `4`, `8`, `16`, `32` | `4` |
| `worker_priority` | `render_thread_priority` | `low`, `normal` | `low` |
| `video_standard` | `video_standard` | `auto`, `ntsc`, `pal` | `auto` |

Frameskip labels are Off, Auto, Auto (Threshold), Fixed Interval. There is no
separate `manual` value. Missing, inherited Auto or invalid ES preferences use
the declared core default; in particular mode Auto, interval 2, threshold 33.
The interval's internal no-variable fallback is 3 in libretro.c, but the core's
registered option default is **2**: the ES bridge uses the registered default.
Defaults are local to this core's bridge and do not alter other Saturn cores.

Threshold is an audio-buffer percentage and only applies to Auto (Threshold).
Interval is a fixed skip count in Fixed Interval and the maximum consecutive
skips in **both** Auto modes. It is unused when frameskip is disabled. Polygon
skipping affects skipped frames. SH2 timeslice affects only the interpreter.
Threads and worker priority are present in the audited threaded build. Core
settings declared restart-required take effect on the next game launch through
ES, as does the rest of this launch-time bridge.

The existing ES feature declarations do not use a conditional-visibility
mechanism; controls remain visible. No conditional UI subsystem was introduced.

## SH-2 selection is not a selectable libretro option

`yabadabadoo_sh2_core` appears in the source inside **`#if 0`**, nested under
`SH2_DYNAREC`. It is not registered, including in a dynarec build, and is absent
from the captured metadata. No ES setting is created for it. The build selects
SH-2 interpreter/dynarec; the dynarec source has a debugging-only
`YAB_SH2_INTERP` environment override, not a user-facing core option. This patch
neither changes that environment variable nor modifies the core source.
The audited AArch64 test build uses the interpreter; its upstream ARM recompiler
is AArch32, not AArch64.

## Auto mode depends on frontend support

The current RetroRun runtime does not implement
`RETRO_ENVIRONMENT_SET_AUDIO_BUFFER_STATUS_CALLBACK`. Upstream Yabadabadoo's
`init_frameskip()` explicitly falls back from either automatic mode to fixed
interval 1 when that callback is unavailable. Thus `auto` can be correctly saved
and passed while the core chooses that fallback internally. This patch does not
pretend that exposing a menu supplies the missing frontend API. Genuine automatic
buffer-based behavior needs frontend support as a separate runtime task.

## Existing options intentionally not added to the ES performance menu

- `yabadabadoo_addon_cartridge`: `none`, `1M_ram`, `4M_ram`; default `4M_ram`.
  This is primarily a compatibility/RAM-expansion choice; the core describes
  possible performance benefits for some games. It may merit a separate menu.
- `yabadabadoo_bios`: `auto`, `japan`, `usa_europe`; default `auto`.
- `yabadabadoo_multitap_port1`, `yabadabadoo_multitap_port2`:
  `disabled`, `enabled`; default `disabled`.

BIOS and multitap are not performance controls. The removed HLE BIOS option and
Dev-build diagnostics are not advertised by the tested release core.

## Example output and validation

For ES preferences:

```
saturn.frameskip_mode=fixed_interval
saturn.frameskip_interval=3
saturn.frameskip_threshold=42
```

The existing RetroRun configuration contains:

```
yabadabadoo_frameskip = fixed_interval
yabadabadoo_frameskip_interval = 3
yabadabadoo_frameskip_threshold = 42
```

No new configuration file format is used. The wrapper retains its existing
ROM → system → global preference precedence. Only exact allowlisted values are
written, and repeated launches replace each key once.

`test_yabadabadoo_es_options.py` runs the complete wrapper with isolated config
paths and an emulator stub: 12 declarations / 48 choices match captured core
metadata; defaults, invalid values, inheritance and the explicit config launch
argument are checked. Other Saturn cores retain their old values and arguments.
Both XML files parse. Pre-existing bare ampersands in Beetle VB palette labels
were XML-escaped; their decoded names/values, like every other pre-existing ES
declaration, were checked unchanged.

The affected production files are XML and shell, with no C/C++ source changes;
syntax/configuration tests apply rather than an emulator recompilation. Live ES
UI interaction and a new ES image build are **not** claimed: ES is not the active
frontend of the current device. Do not confuse these source checks with an ES
hardware acceptance test.

Validation for this revision: Linux suite **77/77 passed** (12.290 s), including
four new tests exercising all 48 exposed choices. Both ES XML configurations and
`bash -n` passed. A structural before/after comparison confirmed that removing the
new Yabadabadoo nodes reproduces every pre-existing ES declaration exactly after
XML entity decoding. No files were deployed to the running console for this ES
patch, and no commit/push was performed.
