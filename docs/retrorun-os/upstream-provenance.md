# Upstream provenance and cleanup — 1.0.0-rc.1

RetroRun OS is derived from [AmberELEC](https://github.com/AmberELEC/AmberELEC),
including its Linux build system, package infrastructure and Rockchip/RG351MP
hardware integration. AmberELEC is the technical foundation of this distribution.
RetroRun OS supplies its own SDL2 frontend, runtime integration and selected
service packages. Maintenance and releases are handled by the RetroRun OS project.

## Removed or corrected product leftovers

- Removed the inherited `.github/README.md` that shadowed the root README on GitHub.
- Removed unrelated funding/support links and inherited build/release workflows;
  these targeted upstream infrastructure and are not the RetroRun OS image pipeline.
- Removed `packages/amberelec` after moving its sole used asset (controller mappings)
  into `retrorun-system`. Removed the old `distributions/AmberELEC` profile/assets.
- Default build selection, build lock and Makefile now target RetroRun OS. Removed
  the legacy bulk updater and old multi-device/lib32 build entry points.
- Main project description now describes RetroRun OS, not a private alpha prototype.
- RetroRunOS/options owns its build defaults instead of sourcing AmberELEC/options.
  Values are preserved; home/source/issue links point to RetroRun OS.
- The licensing page no longer displays upstream logos as product branding;
  the upstream notice itself remains intact.
- RC numbering replaces alpha numbering in the RetroRun distribution version file.

## Still used and retained

| Material | Why it remains | Treatment |
| --- | --- | --- |
| Build engine, package recipes, configuration and patches | Toolchain and package/image construction | Retain original headers/licenses and document modifications |
| Rockchip/RG351MP U-Boot, kernel, device support and associated patches | Boot/display/audio/input/storage support | Keep until replacements are built and hardware-validated |
| SDL controller database in retrorun-system/sources/SDL_GameControllerDB | Imported mappings used by RetroRun | Content preserved byte-for-byte, including source attribution |
| Selected emulator/core recipes and runtime defaults | Reviewed, compatible upstream integration | Preserve recipe copyright headers and reference provenance |
| Art Book-derived theme assets | Third-party theme material | Preserve credits and asset-specific licenses |
| Build-time tools and shared base recipes | Full toolchain/bootstrap and selected package imports | Retain the evaluated dependency closure and statically imported assets |

Do not blindly delete every AmberELEC filename/string. Some are functional paths,
source URLs, patch contexts or copyright notices. Unselected global package recipes have been removed using the evaluated RG351MP
dependency closure, including host/bootstrap/unpack dependencies. See
[package audit](package-audit.md). Source-tree size and installed-image size are
reported separately. RC candidates pass automated root/dependency checks, while
each changed image still needs its own fresh-card hardware acceptance.

## Attribution and Git

Keep AmberELEC and other upstream attribution in credits, source headers and
license documentation for retained/derived material. No upstream logo or prominent
upstream branding is required as RetroRun's product identity. Applicable GPL and
artwork license conditions continue to apply regardless of Git history.

A new root commit can simplify history but does not change authorship, licenses,
or copies of earlier public commits held by GitHub/forks/clones. See the license
texts shipped with each component. Never describe a history reset as erasing origin.
