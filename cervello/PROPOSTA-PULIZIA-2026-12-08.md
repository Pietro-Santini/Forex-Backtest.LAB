# Proposta pulizia/riordino (C-2) — 8 dicembre 2026

> Basata su `cervello/INVENTARIO-FILE-2026-12-08.md` e conoscenza del repo. **Nessuna cancellazione senza conferma del proprietario.** Prima archiviare (`git mv`) poi, solo se confermato, eliminare.

## Principi

1. **Non cancellare senza conferma** (OWNER).
2. **Separare sorgente / dati / output / archivio**.
3. **Una cosa, un posto**: script attivi in `laboratorio/ricerca_strategie/`; esperimenti conclusi in `laboratorio/ricerca_strategie/archivio/`; output in `risultati/` (preferibilmente gitignored o selezionati).
4. **Mai toccare** file referenziati da `laboratorio/collauda.sh` o dal percorso live attivo senza verifica.

## Proposte per gruppo

### 1) `laboratorio/ricerca_strategie/risultati/` (~87 MB, 100+ file)
- **KEEP** (selezionati, utili a MISURA/P0): `ML_POST_TRADE.json`, `REGISTRO_TRADE_LIVE.*`, `ESITI_*`, `REPORT_P0_1_ESITI_CONTESTO.md`, `P0_1_ESITI_CHIUSI_CONTESTO.csv`, `P0_1_TRADE_POCHI_PIP.md`, `BASELINE_P0_5.*`, report principali recenti citati in LISTA/DIARIO.
- **ARCHIVE**: report storici vecchi, PNG/PDF generati, copie intermedie, cartelle `analisi_ict/`, `archivio_segnali/` (se già archivio logico) in `laboratorio/ricerca_strategie/archivio/2026-12/risultati/` con indice.
- **DELETE (solo dopo conferma)**: file `.tmp`, duplicati evidenti, output rigenerabili senza valore storico. Verificare che nessun test li importi (grep mirato).

### 2) `laboratorio/ricerca_strategie/` script top-level
- **KEEP** (attivi / referenziati): `analisi_risultati_reali.py`, `analisi_esiti_contesto.py`, `congela_baseline_p0_5.py`, `test_analisi_esiti_contesto.py`, `test_congela_baseline_p0_5.py`, moduli live attivi (`esecutore_demo_live.py`, `analista_live_aperture.py`, `segnali_browser_decisore.py`, `apertura_live_coda.py`, `controllo_posizioni_live.py`, `sizing_rischio.py`, `regole_challenge.py`, `concetti_ict/*`, ecc., secondo REGOLE/LISTA).
- **ARCHIVE**: `agente1..24_*`, script `probe_*`, `debug_*`, `_tmp_*`, `sweep_*`, esperimenti conclusi → `laboratorio/ricerca_strategie/archivio/2026-12/script/`.
- **DELETE (dopo conferma)**: file chiaramente temporanei non tracciati e non referenziati (`_tmp_*`, `collaudo_*.txt`, `watch_*.txt`, `ultimo`, `REPORTO-BREVE.md`, `*.pkl`) solo dopo elenco esplicito e ok OWNER.

### 3) Residui in altre cartelle
- `laboratorio/app/_debug_*.mjs`, `laboratorio/_tmp_dbg_*.mjs`: valutare se servono ancora; altrimenti ARCHIVE o DELETE dopo conferma.
- `dati/` (se presente e non tracciato): verificare contenuto prima di muovere.

### 4) `cervello/`
- **KEEP**: file operativi attuali (REGOLE, LEZIONI, DIARIO, LISTA, SQUADRA/*, report P0 appena creati).
- **ARCHIVE**: prompt/sessioni vecchie superate in `cervello/archivio/` con indice (non cancellare).

## Azioni consigliate (ordine sicuro)

1. OWNER conferma questa proposta (o la modifica).
2. Creare cartelle `archivio/2026-12/` e fare `git mv` per file tracciati da archiviare.
3. Aggiornare `.gitignore` per output/temp confermati (dopo verifica che nessun test li usa).
4. Rieseguire `bash laboratorio/collauda.sh` (Git Bash) e verificare collaudo GitHub.
5. Solo dopo: cancellazione fisica dei soli file in lista DELETE approvati.

## Rischi

- Spostare file referenziati da script o da `collauda.sh` può rompere test. → verificare con grep prima di `git mv`.
- Output in `risultati/` talvolta usati come “fonte di verità” storica: archiviare, non cancellare, a meno di backup certo.
