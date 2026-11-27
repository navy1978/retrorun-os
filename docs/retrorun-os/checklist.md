# RetroRun OS checklist

Updated 2026-10-25. Current status only; historical candidate descriptions remain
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
- [x] Separate automatic/manual state and original-core compatibility evidence in
  the core backend; Save & Shutdown/Instant Play remain future work.
- [x] Explicit local/HTTPS Backup & Restore implemented and accepted.
- [ ] rclone remotes, optional save sync and separately licensed test content.
- [ ] BIOS import/hash validation; optional externally imported installer bundle
  in GAMES/scripts, with name/version, controller-based system selection,
  per-core selective Abdess/retrobios downloads, size preview, checksum checks,
  cancellation and preservation of valid existing files. No BIOS payloads or
  automatic BIOS downloads in the factory image. Generic POSIX-shell runner is a
  candidate; external bundle and interactive selection remain pending.
- [ ] Measured kernel/service/boot optimization; legacy/mainline evaluation later.
- [ ] Additional hardware uses separate identified images after RG351MP stability.

Performance targets are experimental goals, not guarantees. A source export,
local GUI installation or successful build does not establish full-image or
physical hardware acceptance.

## Nuove funzioni pianificate — 25 ottobre 2026

- [x] Client Internet Archive generico candidato nel servizio OS, con UI Tools nel launcher:
  query manuale, API JSON paginata, metadata/file e download espliciti in storage
  generico; nessun catalogo specifico, installazione o estrazione automatica.
  Build/test locali disponibili; installazione e QA sul dispositivo ancora da fare.
- [x] Media V1 candidate: inherited mpv 0.35/FFmpeg4 build corrected for GCC15,
  disabled mpv gamepad/Lua/JS, explicit minimal dependencies and virtual OS dependency.
  OS media modules provide private catalog/source persistence and curl fetches;
  launcher uses external mpv JSON IPC. Actual RG351MP DRM release/restore with retained
  SDL resources and generated HTTP/HLS decode pass. Physical playback QA, maintenance/
  decoder audit and factory-image source consolidation remain; current output is software.

- [ ] Preservare backend/GUI separati e log senza credenziali/token per entrambi.
  Specifiche dettagliate e ordine di implementazione sono nei documenti
  `docs/internet-archive-browser.md`, `docs/media-v1.md` e
  `docs/roadmap-ordered.md` del repository launcher.

## Seconda scheda SD — analisi richiesta (RG351MP come riferimento)

- [x] Analisi completata in [second-sd-analysis.md](second-sd-analysis.md): come AmberELEC gestisce la seconda SD: script di boot/mount, identificazione dispositivi/partizioni, filesystem supportati, priorità e percorsi per ROM/BIOS/salvataggi.
- [x] Adattato nel backend OS (`mount-games`/`games-ready`, test automatici): riutilizzare quel meccanismo dove compatibile con RetroRun OS, mantenendo separato il backend dal launcher; non creare una soluzione parallela senza necessità.
- [ ] Verificare avvio con/senza SD2, scelta dello storage giochi, recupero in caso di scheda assente/errore e comportamento alla rimozione. Nessuna formattazione automatica né modifica distruttiva dei dati.

## Preparazione versione 1 — pulizia e cronologia

- [ ] Inventariare dipendenze e componenti AmberELEC effettivamente usati; rimuovere quelli non necessari da codice, pacchetti, documentazione, nomi e percorsi senza rompere build, aggiornamenti o recupero.
- [ ] Conservare licenze, avvisi di copyright e attribuzioni richiesti per il codice e gli asset riutilizzati; distinguere questi avvisi dai riferimenti operativi/branding superflui.
- [ ] Alla preparazione di v1, valutare una storia Git nuova basata su uno snapshot verificato, preservando backup privato/riferimenti di provenienza e tracciabilità di sorgenti, patch e licenze. Preparare il risultato e il piano prima di qualsiasi riscrittura pubblica.
- [ ] Documentare che la nuova storia non elimina cloni, fork, release o oggetti già distribuiti. Nessuna riscrittura effettuata durante lo sviluppo alpha.

## Backup remoto e traduzioni — candidato corrente

- [x] Backend/UI rclone con conferma, manifest/SHA-256, annullamento del gruppo di processi e cache sulla partizione GAMES; test con remoto alias locale e UI 640×480.
- [ ] Verifica su provider autenticato e build immagine consolidata con il nuovo pacchetto rclone.
- [x] Cataloghi iniziali ES/FR/NL/DE/PT selezionabili, inglese predefinito e fallback.
- [ ] Completare e revisionare le traduzioni dei messaggi tecnici.

## Consolidation — 2026-10-30

- Launcher/backend/service snapshot includes console-accepted EPG/media UI,
  emulator launch tests, backup/cloud UX and initial additional languages.
- Still required for 1.0: complete-image build, fresh-card/upgrade regression,
  recovery verification and published checksums/known limitations.
- Physical SD2 acceptance is deferred; do not describe it as hardware-tested.
- Explicitly deferred until after 1.0: investigate RKMPP/FFmpeg H.264 macroblock
  corruption. Software decoding removes the observed artifacts but is too slow;
  hardware-copy mode did not remove them. Hardware remains the default.

## Feedback RG351P — 20 novembre 2026

- [x] Corretto il routing P/M: speaker e cuffie usano il percorso DAC HP.
  Volume generale e separazione dei canali confermati sulla P con PCM identico;
  nessun boost digitale o compensazione globale del bilanciamento.
- [ ] Isolare il sinistro più debole, rilevato su speaker e cuffie; i livelli
  digitali sono uguali. Verificare M/MP, persistenza in una nuova immagine e
  confronto FBNeo/NeoGeo sulla stessa scena.
- [x] Riprodotto e corretto l'avvio PSX CUE/BIN: l'adattatore stdio del core
  interpretava una posizione VFS non nulla come errore. FE conserva il contratto
  VFS per gli altri core; per PCSX declina l’interfaccia opzionale, usando il
  percorso interno del core. Il core distribuito resta originale, senza patch
  PCSX richiesta ad AmberELEC. Test con core originale: disco sintetico caricato,
  120 frame FE in VM e controllo Stella con VFS mantenuto passati.
  Prova avvio Tekken sulla P con nuova FE e core originale superata: exit 0,
  592 frame core in 10 secondi. Restano gameplay e altri formati.
- [ ] Estendere PSX a gameplay, salvataggi e CHD/PBP/M3U; non dedurre la
  compatibilità di tutti i giochi dalla prova di avvio di Tekken.
- [x] UI storage basata su capacità condivise: niente SD2 fisica su P/M,
  mantenute opzioni MP e memorie esterne realmente montate. Test GUI e ARM passati.
- [x] Nuove anteprime SaveState senza rotazione fisica del pannello; Tate
  conservato, test automatici e build ARM passati.
- [ ] Confermare su hardware le anteprime P/MP e i menu storage della nuova build.
- [x] FPS a zero durante la partita PSX riprodotti dal SaveState dell'utente.
  Nel codice ARM64 del core alcuni registri numerici del chiamante non vengono
  conservati. FE ora protegge d8–d15 al confine della chiamata `retro_run`;
  calcolo FPS e core rimangono invariati. Sullo stesso stato: prima zeri alternati
  a 60, dopo 60 stabili dopo il caricamento, con circa 480 frame elaborati in
  entrambe le prove da 8 secondi. Originale SaveState verificato invariato.
  Test ABI intenzionalmente non conforme passa su macOS/Linux ARM64; verifica
  diretta del core: 59/60 frame alterano registri senza guardia, 0/60 con guardia.
- [ ] Accettazione manuale del contatore in partita e regressione su altri core.
- [ ] Nuova immagine consolidata e prova da boot pulito: i test tramite override
  non sostituiscono l'accettazione dell'immagine. Menu/OSD dei port senza ROM
  sproporzionati restano un punto distinto, precedentemente rinviato.

## Prossime attività richieste — 20 novembre 2026

- [ ] **Kill current app:** combinazione proposta **R1 + L1 + R3 + L3**, con
  pressione prolungata e attivazione singola. Rilevarla nel supervisore OS anche
  se il gioco o FE sono bloccati; terminare esclusivamente il gruppo processi
  dell'app in primo piano avviata dal launcher (giochi, port e altre app).
  Recuperare video/audio/input e tornare al launcher. Al rientro mostrare una
  notifica localizzata, ad esempio «App terminata forzatamente». Distinguere
  questo intervento volontario da un crash; nessuna azione se non c'è un'app
  attiva. Durata della pressione e mapping sui vari dispositivi da verificare.
  Funzione pianificata, non implementata; distinta dall'uscita normale SELECT+START.
- [x] **Titoli e cover:** layout condiviso senza titolo superiore ridondante
  in Sistemi/giochi, Preferiti, Ultimi giocati, Demo Scene e Free Games;
  font Normal/Bigger e dimensionamento adattivo implementati nel launcher
  `f239dbd` e inclusi nelle sorgenti OS attuali. Anche Ports riusa il layout.
- [ ] Distribuire e ricontrollare il launcher aggiornato sulla console: quello
  attivo nella verifica del 20 novembre corrisponde ancora all'immagine completa
  `20261117-145907`, precedente a `f239dbd`. I test FE temporanei non aggiornano
  automaticamente il launcher; le vecchie dimensioni delle cover non provano
  che la modifica ai sorgenti sia andata persa.

### Punti del tester ancora aperti

- [ ] Audio FBNeo/NeoGeo dopo il fix di routing; sinistro più debole da isolare
  e regressione cuffie/speaker e altri modelli.
- [ ] Rapporto 3:2 su NGP/NGPC: configurazione risolta, pixel perfect e viewport.
- [ ] Cartelle aggiunte non rilevate; alias/estensioni/refresh e matrice dei
  sistemi/core supportati rispetto a quelli attesi dal tester.
- [ ] Prestazioni DOS/Dreamcast e scelta dei default Adaptive Frameskip dopo
  confronto controllato con stessi giochi, core e configurazioni.
- [ ] Accesso condivisioni `\\IP`: scelta e integrazione Samba, distinta da
  SFTP già disponibile; impostazione hostname e discovery separati.
- [ ] Regressione PSX su altri giochi/formati CHD/PBP/M3U e salvataggi.
- [ ] Accettazione hardware anteprime SaveState P/MP e menu SD2 aggiornati.
- [ ] Immagine consolidata con Ports/PortMaster, nuovo launcher e fix FE/audio;
  prova da boot pulito e persistenza dopo reboot. Il volume generale, l'avvio
  Tekken e il contatore FPS hanno già una correzione verificata sulla P.

Separatamente resta rinviata la revisione di menu/messaggi FE sproporzionati
nei port senza ROM. La nuova scorciatoia di arresto è un'aggiunta richiesta dal
manutentore, non una segnalazione originaria del tester.

### Screenshot PSX — 21 novembre 2026

- [x] Corretto il rapporto dei pixel in fase di cattura: il raster PSX
  368×480 viene salvato in 4:3 (640×480); anteprima SaveState 320×240.
- [x] Screenshot manuali con l'effetto attivo, anteprime SaveState pulite.
  Conversione e rotazione condivise, indipendenti dalla rotazione del pannello.
- [x] Suite FE completa, build ARM64 GO2 e SDL e test software/GPU di cattura.
  Tekken sulla RG351P: uscita regolare, PNG controllati visivamente e salvataggio
  originale invariato. Screenshot manuale verificato richiamando la funzione
  reale da una build diagnostica; combinazione fisica dei tasti da ricontrollare.
- [ ] Regressione visiva hardware OpenGL e sugli altri dispositivi.
  La cattura GPU è coperta dai test automatici, non da questa prova PSX software.
- [ ] Accettazione utente dalla galleria; i PNG precedenti non sono convertiti.

FE pubblico `785dbdd`, integrazione OS nella patch 016. Sulla P installata
una prova temporanea GO2, SHA-256
`cf9c99513f0a6ae72a14b153b9a5c017bfdf9235fdf710e70932e1707bcb7e0a`,
abbinata al core stock. Riavviando si torna alla precedente coppia FE/core;
la nuova immagine completa non è ancora stata generata.

### Black&White — 21 novembre 2026

- [x] Tema nativo `black-white`, nome visualizzato **Black&White**, palette
  interamente neutra con selezione chiara/testo nero e contrasto proprio.
- [x] Riutilizzo di layout, font e illustrazioni: conversione in grigi solo
  delle illustrazioni dei sistemi; cover e screenshot conservano i colori.
- [x] Palette FE abbinata e selezionabile tramite le impostazioni condivise.
- [x] Build launcher e test native-theme/launcher-settings; test palette OSD,
  conservazione alpha e conversione delle illustrazioni; anteprima controllata.
- [ ] Accettazione sul dispositivo e immagine consolidata contenente il tema.

### Selezione e loghi — 21 novembre 2026

- [x] Lista giochi: colore selezionato nero/bianco determinato dalla stessa
  barra semantica degli altri menu, per tutti i temi e le raccolte condivise.
- [x] Lista Sistemi: loghi più grandi sui display compatti (circa +30% a
  480 pixel), con scala progressiva fra 480 e 640 pixel e clipping esistente.
- [x] Build Mac/ARM e test lista giochi, tema nativo e selezione. Prova P
  temporanea installata; accettazione visiva utente ancora da confermare.
- [x] Policy immagine allineata a PortMaster: consente Python e solo l'esatto
  traduttore RetroArch→FE distribuito dal progetto. Il seed ufficiale multiarch
  è trattato come dati, separatamente dagli ELF del sistema. Un RetroArch
  sostituito o altri ELF di sistema restano verificati/rifiutati.

### Consolidamento e guida temi — 21 novembre 2026

- [x] Export launcher aggiornato con trasparenza condivisa e guida italiana
  `docs/guida-temi.md`; copia di consultazione nel Documents del manutentore.
- [x] La partizione SYSTEM passa da 256 a 512 MiB: il payload con PortMaster
  occupa circa 300 MiB. La verifica geometrica usa la misura della distribuzione.
- [x] La copia di KERNEL/SYSTEM nel ramo Rockchip interrompe la creazione al
  primo errore, invece di comprimere un'immagine priva del payload completo.
- [x] Nuova immagine `20261121-060419`: build, verifica artefatti e copia su
  Mac completate. Sorgenti OS `bd3382a1`, launcher `a6bf910`; SYSTEM 512 MiB.
  Include Black&White, contrasto selezione, loghi compatti e trasparenza.
  Il tentativo 20261121-055407 resta non distribuibile (FAT piena).
- [ ] Avvio fisico della nuova immagine e persistenza dopo reboot. La verifica
  degli artefatti non sostituisce questa prova.

### Verifica su RG351P — 27 novembre 2026

- [x] L'immagine `20261126-180752` completa il primo avvio, crea GAMES e
  raggiunge il launcher. Il controllo del layout accetta 256 e 512 MiB e
  l'immagine fornisce `/bin/sh` al servizio di inizializzazione.
- [x] PortMaster si apre e un port funziona da Extra → Ports.
- [x] Tekken 3 riparte dallo stato con FPS stabili. Screenshot e anteprima
  hanno le proporzioni attese e applicano gli effetti come previsto.
- [x] Tema Black&White, leggibilità delle selezioni, loghi e palette del menu
  in gioco verificati.
- [x] «Loading PortMaster...» è visibile sulla RG351P con l'aggiornamento di
  prova applicato alla build 180752.
- [x] Amoebax si avvia, è giocabile e torna a Ports all'uscita con ModPlug
  e Vorbis. Un errore del port mostra la finestra di errore del launcher.
- [ ] Generare un'immagine con le correzioni e ripetere la prova dopo il
  riavvio, così da verificare le librerie incluse nel firmware.
