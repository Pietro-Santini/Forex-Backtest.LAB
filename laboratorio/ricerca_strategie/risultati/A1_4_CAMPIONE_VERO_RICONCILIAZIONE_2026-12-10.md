# A1.4 — Il campione vero: riconciliazione numeri WR/PF — 10 dicembre 2026

**Blocco A, A1.4.** Obiettivo: stabilire quale insieme di operazioni produce i numeri citati (WR 39,1% / PF 0,64 del proprietario vs WR 36,36% / PF 0,663 del report 8 dic su 154 trades vs baseline 9 dic 816 trades WR 37,13% / PF 0,6346).

## Fonti disponibili e loro numeri

| Fonte | N | WR | PF | Note |
|---|---:|---:|---:|---|
| **Proprietario (a voce)** | ? | **39,1%** | **0,64** | Non sa quale campione |
| **Report 8 dic (cit. SCALETTA)** | **154** | **36,36%** | **0,663** | File non trovato nel repo (prob. report giornaliero ML_POST_TRADE o simile del giorno) |
| **Baseline broker 9 dic (RAW 816)** | **816** | **37,13%** | **0,6346** | `STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json` (MetaQuotes-Demo 10013846026, 27 nov-9 dic, commissioni=0) |
| **P0-1 (SL <20 pip)** | **84** | — | — | Sottoinsieme ML "trade chiusi" (non broker RAW) |
| **Confluence C (csv_storico XAUUSD M15)** | 1095 | ~35,8% | ~1,28 | Backtest storico 2025, costi 1.5 EUR/lotto + 1 pip slippage, NON confrontabile con demo |

## Differenze chiave

1. **Commissioni**: Demo MetaQuotes = 0.0 (RAW 816). FTMO/reale = 1.5-5 EUR/lotto → PF netto **peggiore** del PF lordo demo.
2. **Swap**: Demo -10.75 su 816; reale diverso.
3. **Popolazione**:
   - 816 = TUTTI i deal chiusi dal broker (history_deals), include manuali, EA, ponte.
   - 154 = Sottoinsieme (prob. solo operazioni "bot" o ML_POST_TRADE del giorno).
   - 84 = Trade ML con classificazione strategia (P0-1).
4. **Definizione WR**: `WIN/(WIN+LOSS+BE)` = 37,13% (RAW) vs `WIN/(WIN+LOSS)` = 37,88% (RAW). Il 36,36% su 154 suggerisce definizione diversa o campione diverso.

## Dove si perdono i soldi (RAW 816, per A1.1)

| Asset | N | WR% | PF | PnL lordo |
|---|---:|---:|---:|---:|
| XAUUSD | 529 | 33,6% | 0,46 | **core del problema** (64,8% dei trade) |
| XAGUSD | 150 | 48,7% | 1,11 | Positivo |
| GBPUSD | 48 | 41,7% | 1,09 | Positivo |
| EURUSD | 28 | 53,6% | 1,58 | Positivo |
| USDJPY | 61 | 27,9% | 0,66 | Negativo |

| Ora UTC | N | WR% | PF |
|---|---:|---:|---:|
| 00 | 88 | 18,2% | 0,34 |
| 04 | 66 | 15,2% | 0,15 |
| 10 | 42 | 9,5% | 0,09 |
| 18-20 | 23 | 0-21% | 0-0,08 |

| Giorno UTC | N | WR% | PF |
|---|---:|---:|---:|
| Mer | 188 | 21,3% | 0,30 |
| Dom | 7 | 28,6% | 0,31 |

**Concentrazione**: 64,8% XAUUSD (33,6% WR, PF 0,46). Il PF aggregato 0,63 è trascinato GIÙ dall'oro.

## Conclusione operativa per A1.4

- **Il campione "vero" per il blocco A è la baseline RAW 816 (congelata, immutabile, broker history_deals).** È l'unico con provenienza certa, N dichiarato, e include tutto ciò che il conto ha chiuso.
- I numeri del proprietario (39,1% / 0,64) **non corrispondono a nessun file attuale** — sono probabilmente una media/sintesi di un periodo diverso o definizione WR diversa.
- Il report 154 trades (36,36% / 0,663) è un **sottoinsieme non identificato** (prob. ML_POST_TRADE di un giorno o pochi giorni). Non usare come baseline.
- **Per confrontare miglioramenti futuri**: usare SEMPRE la baseline RAW 816 (stessa sorgente, stesso conto, stessa finestra). Specificare se si usa PnL lordo (profit) o netto (profit+commission+swap).

## Prossimo passo (A1.1)

Produrre la tabella completa A1 (ogni operazione chiusa = riga con asset, TF, strategia, sessione, MFE/MAE, motivo chiusura, R, durata) facendo join tra RAW 816 e registro decisioni app/ML. Il file `REGISTRO_TRADE_LIVE.json` ha 2725 tentativi ma 0 chiusure popolate → serve pipeline join.

## File creato
- Questo report: `laboratorio/ricerca_strategie/risultati/A1_4_CAMPIONE_VERO_RICONCILIAZIONE_2026-12-10.md`