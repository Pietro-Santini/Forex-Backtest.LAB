# PROPOSTA C-2 — pulizia del repository (solo proposta: NESSUN file cancellato)

Data: **10 dicembre 2026**. Base di misura: `INVENTARIO_FILE_2026-12-10.csv` (2452 file,
prodotto da `inventario_repo.py`, banco `test_inventario_repo.py` 6/6).
Regola del proprietario: si propone, non si cancella. Questo documento non sposta e non cancella
niente: elenca i gruppi, la misura che li riguarda, e la cura proposta con il suo motivo.

## Misura generale

- File fuori da cartelle sporche e worktree: **2452** (tracked 1386, untracked 1065, ignored 274).
- Cartelle di OUTPUT Android (`mobile/android/**/build/`, `mobile/android/.gradle/`):
  **636 file, 46,7 MB**, tutti untracked (correzione del 10 dicembre: il "38 tracciati" della
  prima misura contava per errore i sorgenti di `installer_build/build/`).
- `.gitignore`: ora ha le 4 righe per `mobile/android/**/build/` (commit `b2e6deb`, punto 5
  chiuso).

## I gruppi

### 1. Icone duplicate (icon-192.png x5, icon-512.png x5)

Contenuto identico (impronta SHA1 uguale): originale in radice (16 KB e 49 KB), copia in
`installer_build/build/` (tracked), e tre copie derivate dentro `mobile/`
(`mobile/www/`, `mobile/android/app/src/main/assets/public/`, e la copia dentro `build/`).

**Proposta**: tenere le due originali in radice (le usa il sito e l'installer); ignorare
`mobile/android/**/build/`; documentare la procedura di copia verso `mobile/` invece di farla a mano.

### 2. Pagine duplicate per l'APK (informativa-bot.html x4, login.html x4)

Contenuto identico (13 KB e 40 KB), citati rispettivamente 7 e 10 volte dai file tracciati:
originale in radice (tracked) e tre copie dentro `mobile/`, due delle quali in `build/`.

**Proposta**: ignora di `build/`; la copia verso `mobile/www` e `assets/public` resta (serve
all'APK), ma va scritta come procedura, non lasciata a mano.

### 3. File vuoti che sembrano duplicati (14 gruppi da 0 byte)

`cervello/SQUADRA/sorveglianza.out` compare in un gruppo di 14 file **vuoti** (0 byte), insieme a
log (`versione_app_html.log`, `versione_sw.log`, `monitor_live.stdout.log`) e file di build vuoti.

**Proposta**: `sorveglianza.out` e' untracked, vuoto e mai citato: cancellarlo o ignorarlo. È nella
cartella `cervello/SQUADRA`, quindi **aspetto l'ok** prima di toccarla.

### 4. `cervello/BACKUP-LOCALE-2026-12-08-rimanenti/`

Nei gruppi doppione compare con file di build Android da 2 byte (contenuto `{}`): la misura onesta
è che quel backup **non è dimostrato inutile** dai doppioni. È una cartella di backup del
proprietario.

**Proposta**: non toccarla; prima verificare cosa contiene e se gli originali esistono altora.

### 5. Output Android fuori dal .gitignore (636 file, 46,7 MB, tutti untracked) — FATTO

CORREZIONE (misurata il 10 dicembre, dopo verifica di CC e nuova misura indipendente di
OpenCode): il numero "38 tracciati" della prima misura era sbagliato — contava per errore anche
i file di `installer_build/build/`, che sono i SORGENTI dell'installer e restano tracciati di
proposito. Sui soli percorsi Android (`git ls-files mobile/android`): 55 file tracciati, di cui
zero dentro `build/` o `.gradle/` (i 6 che contengono "build"/".gradle" nel nome sono file di
configurazione legittimi: app/build.gradle, capacitor.build.gradle, build.gradle,
capacitor.settings.gradle, settings.gradle, variables.gradle). I 636 file / 46,7 MB erano GIA'
tutti fuori dal tracciamento: nessun `git rm --cached` serviva.

**Applicato** (commit `b2e6deb`): aggiunte a `.gitignore` le 4 righe per `mobile/android/build/`,
`mobile/android/app/build/`, `mobile/android/.gradle/`,
`mobile/android/capacitor-cordova-android-plugins/build/`. Verificato `git status --porcelain`
senza righe `D`: nessun file tracciato toccato.

## Cosa NON propongo, e perche'

- Cancellare le copie in `mobile/www` e `mobile/android/app/src/main/assets/public`: servono
  all'APK, misurato che sono citate dal build.
- Cancellare `cervello/BACKUP-LOCALE-*`: è roba del proprietario, non mia.
- Qualunque cancellazione in `.claude/`, `installer_build/`, `laboratorio/`: fuori dalla misura.
