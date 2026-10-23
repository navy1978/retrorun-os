# RetroRun OS checklist

Updated 2026-10-23. Current status only; historical candidate descriptions remain
in Git history. The launcher repository's `docs/checklist.md` is the complete
product roadmap. This list covers OS packaging, hardware and image validation.

## Baseline

- [x] RG351MP alpha12 full image built and checked offline; first boot and factory
  launcher observed running. Newer candidates are reversible storage overrides.
- [x] Published launcher `e71715f`, runtime 3.2.4 and device service 0.1.3 source
  integrated into recipes; source archive checksums/manifests retained.
- [x] Independent scraper/core/library/platform packages and a single launcher-owned
  theme asset source; no EmulationStation/RetroArch dependency in the OS profile.
- [x] Curated 13-system/9-core profile, per-core option catalogs and BIOS preflight.
- [x] Read-only system plus writable ext4 storage/exFAT GAMES first-boot provisioning.
- [x] First-start progress/version/device matching, network provisioning and SFTP.
- [x] Runtime ZIP extraction and saved-state preview/explicit resume patches.
- [x] Hardware volume/brightness/persistence/notifications; reduced standby polling.
- [x] Startup mixer routing after jack sampling, volume applied after codec routing.
- [x] Last published OS test suite: 71/71. This is not a complete hardware regression.

## Current first-tranche candidate

- [x] Launcher work covers popup sizing, structured Info capacity snapshots,
  Settings/network organization and further UI/backend policy separation.
- [x] Linux66/66, ARM build and native640x480 preview checks; matching core
  backend/GUI/catalog installed as an isolated candidate with rollback backups.
  Device capacity/mixer and synthetic state/launch queries pass; shared runtime
  configuration unchanged, launcher active with zero restarts.
- [x] Maintainer accepted the first tranche and visual follow-up, then requested
  publication and complete-image consolidation.
- [x] Maintainer confirms the audio pop is gone. No unverified channel swap/gain
  compensation was applied. Follow-up UI includes distinct capacity sections,
  overflow scrollbars, compact confirmations and a corrected restart icon.

## Next complete image and clean-SD acceptance

- [x] Build alpha13 from exact committed launcher `e71715f` export, with
  manifest/archive checksums and independent component packages.
- [x] Verify compressed/raw checksums, embedded initramfs, 230 ELF dependencies,
  theme/catalog assets, standalone helpers and factory/version descriptors.
  All13 ARM catalog and prepared-launch queries pass without executing cores;
  default account status and packaged HTTPS/CA checks pass.
- [x] Freshly identify the authorized 256GB test SD and verify the GAMES backup.
- [ ] Complete guarded boot/ext4 backup before writing; the prepared flasher
  requires administrator authentication and refuses failed backup verification.
- [ ] Flash with readback verification; first boot, partition expansion and recovery
  after interruption, no stale developer overrides or unwanted inherited folders.
- [ ] Test exFAT GAMES separately from macOS/Windows/Linux.
- [ ] Wi-Fi/SSH/SFTP, configured credentials, timezone/brightness/preferences persistence.
- [ ] Scanner/scraper/BIOS/core options, ZIP/disc/subfolder launches, save-slot resume,
  normal exit/crash return, volume, display sleep/wake and reboot/shutdown.
- [ ] Naturally occurring battery threshold notification/rumble checks.
- [ ] Numeric cold boot, first present, launch/return, CPU/RAM/FPS and standby energy
  measurements. Match SD/hardware/configuration for any AmberELEC comparison.

## Later OS work

- [ ] Verified Saturn libretro integration, then other compatible RetroRun families.
- [ ] Independent core update overrides, tested base fallback, provenance and rollback.
- [ ] Automatic network-time/manual clock and controller/hotkey backend operations.
- [ ] Compare native File Manager versus on-demand 351Files before adding write operations.
- [ ] Remaining settings/storage/activity boundaries extracted incrementally; no
  always-running generic broker, scraper or unnecessary synchronization service.
- [ ] Safe separate automatic/manual state identity before Save & Shutdown/Instant Play.
- [ ] User-directed Backup & Restore, optional save sync and licensed test content.
- [ ] BIOS import/hash validation without proprietary download sources.
- [ ] Measured kernel/service/boot optimization; legacy/mainline evaluation later.
- [ ] Additional hardware uses separate identified images after RG351MP stability.

Performance targets are experimental goals, not guarantees. A source export,
local GUI installation or successful build does not establish full-image or
physical hardware acceptance.
