# A16 - Primo giro demo registrato (2026-12-10)

**Blocco A, A16.** Stato: primo giro demo/shadow registrato (NON esecuzione live).  
Nessuna apertura reale. Nessun cambio esecuzione. Nessun ordine inviato.

## Obiettivo
Eseguire un primo giro con 2 valutatori + arbitro su **XAUUSD M15**, usando dati reali gia presenti nel repo.

## Fonti reali usate (evidenza)
- `laboratorio/ricerca_strategie/risultati/A2_MISURE_BASELINE_816_2026-12-09.md` (baseline 816 trade MetaQuotes: WR/PF, fasce orarie, giorno, MFE/MAE percorso, walk-forward)
- `laboratorio/ricerca_strategie/risultati/A5_MAPPA_GIORNO_SETTIMANA_2026-12-10.md` (mappa asset/giorno UTC)
- `laboratorio/ricerca_strategie/risultati/P0_2_SOGLIE_A2_PER_ASSET.md` (scala pip/ATR per asset; XAUUSD 20 pip = 2.7% ATR M15)
- `laboratorio/ricerca_strategie/risultati/MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json` (baseline MFE/MAE: 816, calcolati 764, non calcolabili 52)
- `laboratorio/ricerca_strategie/concetti_ict/*.py` (evidenze struttura/ICT disponibili: `displacement.py`, `fvg_fill_levels.py`, `mss_quality.py`, `liquidity_sweep.py`, ecc.)
- Arbitro: `laboratorio/ricerca_strategie/arbitro_apertura.py`

## Fonte richiesta ma non trovata
- **A15**: nessun file risultato A15 trovato in `laboratorio/ricerca_strategie/risultati` o in `laboratorio/ricerca_strategie` (ricerca per nome). Il contesto news/buffer A15 e' stato marcato come **non verificato** nei casi.

## Test arbitro
- Comando: `python -m pytest laboratorio/ricerca_strategie/arbitro_apertura_test.py -q`
- Esito: **6 passed**

## Casi registrati (3)

| Caso | Asset/TF | Valutatore A (struttura/ICT) | Valutatore B (rischio/contesto) | Disaccordo | Arbitro (tracciabile) |
|---|---|---|---|---:|---|
| CASO_1_DISACCORDO | XAUUSD M15 (mer 13:05 UTC) | APRI (displacement+FVG+retrace CE, condizionato) | NON_APRIRE (mer XAUUSD debole: A5 WR 23.6% P/L -2073.84; A2 mer PF 0.30; give-back MFE alto) | SI | **NON_APRIRE** - `confidenza.ok=false` per conflitto+contesto debole |
| CASO_2_NO_DISACCORDO_SETUP_INCOMPLETO | XAUUSD M15 (mar 07:30 UTC) | ATTENDI (setup incompleto, no conferma FVG/sweep) | ATTENDI (contesto misto: ora 06-08 buona ma mar XAUUSD debole) | NO | **NON_APRIRE** - guardie stop/RR non definibili (blocco hard) |
| CASO_3_DISACCORDO_MORBIDO_DATI_INSUFFICIENTI | XAUUSD M15 (mer 08:10 UTC) | ATTENDI (struttura quasi completa, manca conferma) | APRI condizionato (bucket 08-10 XAUUSD PF 2.08 N=42 ma mer debole) | SI | **ATTENDI** - `contesto.dati_ok=false` (snapshot M1/M15 non fresco) |

## Disaccordo tracciabile (requisito A16)
- **CASO_1_DISACCORDO**: A=APRI vs B=NON_APRIRE. Arbitro deterministico (`arbitro_apertura.py`) riceve `confidenza.ok=false` con motivo che cita A5/A2 e restituisce `NON_APRIRE` con motivi espliciti.
- **CASO_3_DISACCORDO_MORBIDO_DATI_INSUFFICIENTI**: A=ATTENDI vs B=APRI condizionato. Arbitro restituisce `ATTENDI` per dati insufficienti (`contesto.dati_ok=false`), regola prioritaria di attesa.

## Limiti (dichiarati)
- Giro **demo/shadow/log**: nessun ordine, nessun fill, `esito_reale=null`.
- I casi sono scenari simulati costruiti su evidenze reali aggregate (A2/A5/P0_2/MFE_MAE), non replay tick-per-tick.
- A15 assente: news/high-impact non verificato.
- La mappa A2/A5 e' su 816 trade / 12 giorni / 1 broker demo MetaQuotes: non e' regola fuori campione.
- I concetti ICT sono usati come catalogo/evidenza di struttura disponibile; non e' stato eseguito un rilevamento live sullo snapshot candela corrente.

## Output
- JSON: `laboratorio/ricerca_strategie/risultati/A16_PRIMO_GIRO_DEMO_2026-12-10.json`
- Report: `laboratorio/ricerca_strategie/risultati/A16_PRIMO_GIRO_DEMO_2026-12-10.md`
