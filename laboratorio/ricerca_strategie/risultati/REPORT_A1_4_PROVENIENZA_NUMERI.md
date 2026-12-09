# A1.4 — Provenienza numeri WR/PF (misura, non deduzione)

- Generato (UTC): 2026-12-09
- Scopo: chiudere la domanda “da dove escono 39,1% / PF 0,64 / 36,36% / 0,663” e fissare la regola di baseline.
- Regola: **nessun confronto tra numeri di sorgenti diverse**. Ogni riga sotto ha N + fonte + data/istante.

## Tabella insiemi trovati (4 insiemi storici + baseline nuova)

| Insieme | N (chiusi) | W/L/BE | WR A (WIN/(W+L+BE)) | WR B (WIN/(W+L)) | PF | PnL | Fonte / data | Note |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Misura proprietario (istantanea precedente) | non registrato | non registrato | **39,1%** (dichiarato) | n/d | **0,64** (dichiarato, abbinamento da confermare) | n/d | Misura del proprietario su un’istantanea precedente, con meno chiusure; data e N non registrati (spiegazione proprietario MSG-0094). | Non è un numero “senza fondamento”: è la stessa misura su un’istantanea precedente. Non è riproducibile dai file presenti nel repo perché data/N/sorgente esatta non sono registrati. |
| Report 2026-12-07 | 158 | 56/92/10 | 35,44% (56/158) | 37,84% (56/148) | 0,640 (1270,85/1984,19) | -713,34 EUR | `laboratorio/ricerca_strategie/risultati/REPORT_ANALISI_RISULTATI_REALI_2026-12-07.md` (generato 2026-12-07 18:55:06Z) da `laboratorio/ricerca_strategie/analisi_risultati_reali.py`, fonte `ML_POST_TRADE.json` (snapshot di allora). | Riproducibile come script, ma la sorgente `ML_POST_TRADE.json` è stata poi rigenerata/filtrata. |
| Snapshot 2026-12-08 (citato) | 154 | 56/88/10 | 36,36% | 38,89% | 0,663 (1270,85/1918,11) | -647,26 EUR | Citato in `cervello/LISTA-MAIN-PROPRIETARIO.md` e `cervello/DIARIO.md` (8 dic 2026) come analisi su `ML_POST_TRADE` snapshot di allora. | File-report generatore non presente in `laboratorio/ricerca_strategie/risultati/`; numeri presenti come citazione. Stesso W=56 ma N/L diversi dal report 7-dic → popolazione/snapshot diverso. |
| ML corrente (workspace) | 62 | 20/41/1 | 32,26% | 32,79% | 0,665 | -353,69 EUR | Misura diretta su `laboratorio/ricerca_strategie/risultati/ML_POST_TRADE.json` (stato workspace 2026-12-09; file rigenerato/filtrato). | Diverso dagli snapshot precedenti: conferma che ML_POST_TRADE non è sorgente stabile. |
| CSV P0-1 v2 (contesto) | 20 | 5/14/1 | n/d (N<100, non dichiarare) | n/d | n/d (N<100) | n/d | `laboratorio/ricerca_strategie/risultati/P0_1_ESITI_CHIUSI_SOLO_METAQUOTES_V2.csv` + report v2. | Campione piccolo; usato per struttura/contesto, non per WR/PF. |

## Baseline nuova (congelata, sorgente immutabile)

| Campo | Valore |
|---|---|
| Sorgente | `GET /history_deals` broker ponte (MetaQuotes-Demo) |
| Conto | 10013846026 MetaQuotes-Demo (Pietro Sanini) — **non mescolare con FTMO** |
| Endpoint | `GET http://127.0.0.1:8000/history_deals?from_ts=1735689600&to_ts=2000000000` |
| Grezzo salvato | `laboratorio/ricerca_strategie/risultati/STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json` |
| Baseline calcolata | `laboratorio/ricerca_strategie/risultati/BASELINE_BROKER_METAQUOTES_2026-12-09.json` / `.md` |
| Finestra UTC | 2026-11-27T05:00:35Z → 2026-12-09T06:44:59Z |
| N posizioni chiuse | 816 |
| W/L/BE | 303 / 497 / 16 (N=816) |
| WR A = WIN/(W+L+BE) | 37,1324% (N=816) |
| WR B = WIN/(W+L) | 37,875% (N=800) |
| PF gross_pos/gross_neg | 0,634607 (gross_pos=9271,43; gross_neg=14609,72; N=816) |
| PnL netto (somma profit) | -5338,29 (N=816) |
| Breakdown symbol | XAUUSD=529, XAGUSD=150, USDJPY=61, GBPUSD=48, EURUSD=28 |
| Breakdown reason | SL=574, TP=175, EA=52, MANUAL=8, PONTE=6, altro=1 |

## Conclusione (A1.4)

- Il 39,1% del proprietario è una misura reale su un’istantanea precedente (meno chiusure), ma data/N non sono registrati: **non si può usare come baseline di confronto**.
- 35,44%/0,640 (7 dic, N=158) e 36,36%/0,663 (8 dic, N=154) sono snapshot su `ML_POST_TRADE` in momenti diversi; ML corrente dà 32,26%/0,665 (N=62). Questo conferma la lezione: **stessa “famiglia” di misura ma sorgente/istantanea che cambia → numeri diversi**.
- **Nessuno dei quattro insiemi storici è baseline.** La baseline va congelata sullo storico broker (immutabile) con grezzo salvato accanto. La baseline nuova MetaQuotes è sopra (N=816, stessa sorgente broker, rieseguibile).
- Da qui in avanti: ogni miglioramento/regressione va dichiarato **solo** contro baseline broker congelata dello stesso conto, con N accanto. Sotto N=100 non si dichiarano WR/PF.

## Limiti misurati

- Il raw broker non contiene strategia/timeframe di decisione/MFE-MAE: per A1 servono join per ticket con decisioni app (MSG-0089 regola 2).
- `REGISTRO_TRADE_LIVE.json` (1502 record) non è registro chiusure broker (motivo_chiusura vuoto 1502/1502): non usarlo come verità di esito.
- Baseline FTMO non estratta in questo turno (richiede collegamento/switch conto; bot sta raccogliendo su MetaQuotes).
