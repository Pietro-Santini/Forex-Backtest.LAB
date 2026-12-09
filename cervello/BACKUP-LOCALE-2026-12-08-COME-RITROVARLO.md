# Backup locale 8 dicembre 2026 — come recuperare e confrontare (per te e per un nuovo agente AI)

Questo file spiega in modo semplice dove sono i salvataggi delle modifiche locali fatte prima dell’allineamento di `main` a `origin/main` (merge PR #9), e come recuperarli per confronti, analisi o proseguire il lavoro.

## Contesto (breve)
- Data: 8 dicembre 2026.
- Operazione: pubblicazione su `main` del lavoro “Punto 1 + A2 gate + sandbox nuove strutture” (commit `ca68568`, PR #9 mergiata in `7b25e29`).
- Prima del reset/align a `origin/main` c’erano modifiche locali (tracked e untracked) che avrebbero bloccato il fast-forward. Sono state salvate per non perdere nulla.

## Dove sono i backup

### 1) Stash Git (grosso del salvataggio, include untracked)
- Comando per vederli:
  ```bash
  git stash list
  ```
- Stash rilevante (messaggio):
  - `backup pre-allineamento main 2026-12-08 (tutti i file untracked)` (creato con `git stash push -u ...`)
- Vedere il contenuto (senza applicare):
  ```bash
  git stash show -p stash@{0}
  ```
  (sostituisci `{0}` con l’indice corretto se ce ne sono altri; usa `git stash list` per trovare l’indice.)
- Applicare in un **branch di confronto** (consigliato, non sulla `main` pulita):
  ```bash
  git checkout main
  git pull --ff-only
  git checkout -b confronto/backup-2026-12-08
  git stash apply stash@{0}
  ```
  Poi controlla `git status` e fai diff/confronti. Se vuoi solo ispezionare, puoi anche fare `git stash branch confronto/backup-2026-12-08 stash@{0}` (crea branch e applica).

> Nota: lo stash può essere grande. Se `apply` dà conflitti, risolvili con attenzione o usa `git stash show -p ... > patch_backup.txt` per salvare una patch leggibile.

### 2) Cartella di backup esplicita (file untracked rimanenti copiati)
- Percorso nel repo:
  - `cervello/BACKUP-LOCALE-2026-12-08-rimanenti/`
- Contiene copie di file untracked rimasti al momento del salvataggio (esempi tipici: alcuni JSON/MD/CSV sotto `laboratorio/ricerca_strategie/risultati/*` come `REGISTRO_TRADE_LIVE.*`, `SEGNALI_BROWSER_CURSORE.json`, `controllo_posizioni_eventi*`, ecc.). La lista esatta è quella dei file presenti in quella cartella.
- Come usarla: apri i file direttamente per confronto. Non sono tracciati da Git dentro quella cartella se copiati manualmente; sono “fotografie” dei file al momento del backup.

## Cosa NON è in questi backup (già su `main` dopo il merge)
- Modifiche del lavoro della sessione 8 dic 2026 ormai su `main` (commit `ca68568` + merge `7b25e29`), ad esempio:
  - `laboratorio/ricerca_strategie/analisi_risultati_reali.py`
  - `laboratorio/ricerca_strategie/risultati/REPORT_ANALISI_RISULTATI_REALI_2026-12-07.md`
  - `laboratorio/ricerca_strategie/risultati/INVENTARIO_TECNICO_SISTEMA_2026-12-07.md`
  - file A2 e test: `esecutore_demo_live.py`, `esecutore_demo_test.py`, `guardie_stop_rr_test.py`, `segnali_browser_decisore.py`, `segnali_browser_decisore_test.py`, `analista_live_aperture.py`, `analista_live_aperture_test.py`, `apertura_live_coda.py`, `test_apertura_live_coda_a2.py`
  - cartella `laboratorio/sandbox_nuova_struttura/` completa
  - aggiornamenti `cervello/LISTA-MAIN-PROPRIETARIO.md`, `cervello/DIARIO.md` (come da commit)

## Suggerimento per un nuovo agente AI (prompt rapido da dare)
“Leggi `cervello/BACKUP-LOCALE-2026-12-08-RECUPERO.md`. Poi elenca i contenuti di `cervello/BACKUP-LOCALE-2026-12-08-rimanenti/` e mostra `git stash list`. Proponi un piano sicuro per confrontare questi backup con `main` corrente senza sovrascrivere nulla (usa branch dedicato). Non fare `git reset --hard` e non modificare `app.html`/`sw.js`/ponte in uso.”

## Regole da ricordare (repo Forex Backtest LAB)
- Lavorare sul repo vero: `C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB`. `Desktop\...` specchio solo `app.html`.
- Prima di modifiche leggere: `cervello/PASSAGGIO-OPENCODE.md`, `cervello/REGOLE.md`, `cervello/LEZIONI.md`, e questa cartella `cervello/`.
- Nessun aggiornamento/riavvio di app o ponte in uso da parte dell’agente; il proprietario aggiorna quando vuole.
- Collaudo: `bash laboratorio/collauda.sh` (Git Bash). Conteggio fa fede quello di GitHub quando entrambi esistono.
- Lingua italiana nei messaggi/commenti/commit.

## File correlati
- `cervello/DIARIO.md`, `cervello/LISTA-MAIN-PROPRIETARIO.md` (stato progetto)
- PR di riferimento: #9 su GitHub (fix-marker-grafico → main, mergiata)
