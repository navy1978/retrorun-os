# RetroRun OS checklist

Updated 2026-10-23. Current status only; historical candidate descriptions remain
in Git history. The launcher repository's `docs/checklist.md` is the complete
product roadmap. This list covers OS packaging, hardware and image validation.

## Current accepted prototype

- [x] Alpha14 assembled, offline verified (240 AArch64 ELF files, 21 catalog/
  prepare-launch queries and 15 audited cores), flashed/readback verified and
  accepted at normal first boot on RG351MP.
- [x] Maintainer accepts RetroAchievements login and the File Manager/clock UI
  refinements. Recursive folder deletion requires explicit confirmation; files
  and folders have distinct icons. Manual time uses a field-based picker.
- [x] Post-flash fixes accepted: explicit Apply request routing and power-action
  whitelist, actual ConnMan Clock API manual/auto policy, monotonic SDL timers.
  Same-process ±6h probe fails against old SDL and passes with the corrected build.
- [x] Real Soulcalibur CDI and Daytona Saturn CUE scrape/cover checks pass after
  Sega product-code normalization and boot-region priority over data-track size.
- [x] Final launcher76/76 and OS73/73 tests, SDK builds and targeted device probes.
- [ ] Alpha15 consolidation image: current recipes use the committed launcher
  export including all accepted fixes; build and offline verification are pending.
  The original alpha14 image predates the overlays currently used on the console.

## Previous alpha13 baseline

- [x] RG351MP alpha13 built, flashed/readback-verified and accepted at first boot;
  factory launcher and services run from /usr/bin without development overrides.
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
- [x] Guarded boot/ext4 backup, source/backup comparison, complete image
  readback, boot provisioning and ejection succeeded through the user-run flasher.
- [x] Normal first boot and GAMES creation accepted; no failed units, stale
  developer overrides or Drastic folder. All13 live core catalogs/folders pass.
- [ ] Physical interrupted-setup recovery remains a separate test.
- [ ] Test exFAT GAMES separately from macOS/Windows/Linux.
- [x] Fresh-image Wi-Fi connection, SSH and SFTP protocol checks pass.
- [ ] Account setup and timezone/brightness/preferences persistence after reboot.
- [ ] Scanner/scraper/BIOS/core options, ZIP/disc/subfolder launches, save-slot resume,
  normal exit/crash return, volume, display sleep/wake and reboot/shutdown.
- [ ] Naturally occurring battery threshold notification/rumble checks.
- [ ] Numeric cold boot, first present, launch/return, CPU/RAM/FPS and standby energy
  measurements. Match SD/hardware/configuration for any AmberELEC comparison.

## Remaining OS work

- [x] Provision 21 systems and 15 audited core binaries, including Saturn/N64/PSP/
  Naomi/Atomiswave/Jaguar/DOS/Virtual Boy. This does not prove actual gameplay/FPS.
- [ ] Real game/BIOS/performance acceptance for each newly added family.
- [x] Explicit HTTPS/SHA256 core overrides, validated base fallback, provenance
  and rollback through the OS backend; no automatic production feed.
- [ ] Curated public core manifest and representative hardware update acceptance.
- [x] ConnMan automatic/manual clock and global/system/game controller/hotkey operations.
- [x] Native File Manager selected and tested; regular-file copy/move, confirmed
  recursive folder deletion and bounded viewers. 351Files compiles separately.
- [ ] Quantitative 351Files comparison; recursive folder copy/move and text editing
  remain outside the accepted scope.
- [ ] Remaining settings/storage/activity boundaries extracted incrementally; no
  always-running generic broker, scraper or unnecessary synchronization service.
- [ ] Safe separate automatic/manual state identity before Save & Shutdown/Instant Play.
- [ ] User-directed Backup & Restore, optional save sync and licensed test content.
- [ ] BIOS import/hash validation; optional externally imported installer bundle
  in GAMES/scripts, with name/version, controller-based system selection,
  per-core selective Abdess/retrobios downloads, size preview, checksum checks,
  cancellation and preservation of valid existing files. No BIOS payloads or
  automatic BIOS downloads in the factory image. Scripts runner/backend pending.
- [ ] Measured kernel/service/boot optimization; legacy/mainline evaluation later.
- [ ] Additional hardware uses separate identified images after RG351MP stability.

Performance targets are experimental goals, not guarantees. A source export,
local GUI installation or successful build does not establish full-image or
physical hardware acceptance.

## Seconda scheda SD — analisi richiesta (RG351MP come riferimento)

- [ ] Prima di progettare modifiche, analizzare come AmberELEC gestisce la seconda SD: script di boot/mount, identificazione dispositivi/partizioni, filesystem supportati, priorità e percorsi per ROM/BIOS/salvataggi.
- [ ] Riutilizzare/adattare quel meccanismo dove compatibile con RetroRun OS, mantenendo separato il backend dal launcher; non creare una soluzione parallela senza necessità.
- [ ] Verificare avvio con/senza SD2, scelta dello storage giochi, recupero in caso di scheda assente/errore e comportamento alla rimozione. Nessuna formattazione automatica né modifica distruttiva dei dati.

## Preparazione versione 1 — pulizia e cronologia

- [ ] Inventariare dipendenze e componenti AmberELEC effettivamente usati; rimuovere quelli non necessari da codice, pacchetti, documentazione, nomi e percorsi senza rompere build, aggiornamenti o recupero.
- [ ] Conservare licenze, avvisi di copyright e attribuzioni richiesti per il codice e gli asset riutilizzati; distinguere questi avvisi dai riferimenti operativi/branding superflui.
- [ ] Alla preparazione di v1, valutare una storia Git nuova basata su uno snapshot verificato, preservando backup privato/riferimenti di provenienza e tracciabilità di sorgenti, patch e licenze. Preparare il risultato e il piano prima di qualsiasi riscrittura pubblica.
- [ ] Documentare che la nuova storia non elimina cloni, fork, release o oggetti già distribuiti. Nessuna riscrittura effettuata durante lo sviluppo alpha.
