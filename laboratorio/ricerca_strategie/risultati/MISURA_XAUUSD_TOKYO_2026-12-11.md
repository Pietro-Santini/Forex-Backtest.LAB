# XAUUSD e la sessione di Tokyo — misura, 11 dicembre 2026

**Domanda posta da CC (MSG-0288):** «fix XAUUSD Tokyo (perdita misurata -8.11 EUR/trade,
59-65% del volume)». Prima di toccare codice, misurato. **La premessa, come formulata, non e'
confermata dai numeri.** Sotto i numeri e da dove escono; nessun codice e' stato cambiato.

## Da dove venivano i numeri citati

`FILONE1_RAW_816_AGGIORNATO.md` riga 284: «trainata da **XAUUSD in sessione Tokyo** (59%
volume, -8.11 EUR/trade)». Righe 100-107 dello stesso file: la tabella e' per **sessione di
apertura, su TUTTI gli asset**, non su XAUUSD:

| Sessione (UTC) | Trade | P&L | Expectancy |
|---|---|---|---|
| Tokyo (00-08) | **483** | -3915.09 | **-8.11** |
| London open (08-13) | 146 | -1165.59 | -7.98 |
| New York (13-21) | 144 | -168.79 | -1.17 |
| Asian late (21-24) | 43 | -88.82 | -2.07 |

**Quel `483` e' il conteggio di TUTTI gli asset a Tokyo**, e `-8.11` la loro expectancy media.
Ricalcolato sul RAW (SHA `fc6dde759e0bfe78`, 816 trade): Tokyo 00-08 = 483 trade, 5 asset.
XAUUSD da solo a Tokyo = **321 trade** (non 483) e **-10.61 EUR/trade**. La riga 221 del
documento attribuisce a XAUUSD il numero di tutti gli asset: e' un errore di quello
documento, non una misura di XAUUSD.

## XAUUSD per sessione — storico 816 (MetaQuotes, apertura UTC)

| Sessione | n | P&L | Expectancy | WR | PF |
|---|---|---|---|---|---|
| Tokyo (00-08) | 321 | -3407.17 | **-10.61** | 32.1% | 0.44 |
| Londra (08-13) | 85 | -329.49 | -3.88 | 41.2% | 0.74 |
| New York (13-22) | 94 | -1174.58 | **-12.50** | 37.2% | 0.45 |
| Sydney/Asia tarda (22-24) | 29 | -546.20 | **-18.83** | 17.2% | 0.16 |
| **TUTTE** | 529 | **-5457.44** | -10.32 | 33.6% | 0.46 |
| **fuori Tokyo** | 208 | -2050.27 | **-9.86** | 36.1% | 0.49 |

**Tokyo non e' la sessione peggiore per trade:** -10.61 e' meglio di New York (-12.50) e
Sydney (-18.83). E' la piu' **numerosa** (61% dei trade XAUUSD), quindi pesa sul totale.
Togliendo Tokyo l'expectancy per trade resta **-9.86**: il vantaggio negativo non sparisce.

## XAUUSD per sessione — live 104 (ML_POST_TRADE.json, sessione dichiarata)

| Sessione | n | P&L | Expectancy | WR |
|---|---|---|---|---|
| Tokyo (00-08) | 21 | -38.48 | **-1.83** | 33.3% |
| Londra (08-13) | 6 | -190.83 | -31.81 | 0.0% |
| New York (13-23) | 23 | -567.44 | **-24.67** | 26.1% |
| Sydney (22-23) | 3 | +230.66 | +76.89 | 100% |
| **TUTTE** | 53 | **-566.09** | -10.68 | 30.2% |
| **fuori Tokyo** | 32 | -527.61 | **-16.49** | 28.1% |

Nei trade **veri e recenti** Tokyo e' la **meno peggiore** di XAUUSD (-1.83 contro -16.49
fuori Tokyo); la perdita e' quasi tutta a New York (-567 di -566 totali). Un blocco di Tokyo
qui eviterebbe **-38,48 EUR su -566,09** (7%) e lascerebbe in piedi la parte che perde davvero.

## Effetto misurato di un blocco di Tokyo (XAUUSD)

| Dataset | Si evita | Quota della perdita | Expectancy che resta |
|---|---|---|---|
| Storico 816 | -3407.17 | 62% | **-9.86** (ancora negativa) |
| Live 104 | -38.48 | 7% | **-16.49** (peggiore di prima) |

## Cosa dicono i numeri

1. **Il bersaglio non e' Tokyo, e' XAUUSD.** XAUUSD perde in **tutte** le sessioni, in
   entrambi i dataset. Un filtro orario lascia un vantaggio negativo ovunque.
2. **Il numero citato era di un altro insieme** (tutti gli asset a Tokyo). La correzione della
   fonte va fatta nel documento FILONE1, altrimenti la premessa sbagliata torna.
3. **I due dataset non concordano**: nello storico Tokyo assorbe il 62% della perdita; nel live
   quasi nulla. Prima di bloccare qualcosa serve una scelta esplicita su **quale periodo
   governa** le decisioni di oggi.

## Opzioni con l'effetto misurato (decisione di CC, e per il blocco totale dell'OWNER)

- **A. Blocco XAUUSD a Tokyo**: 816 toglie -3407 (62%) ma resta -9.86/trade; live toglie 7%
  della perdita. **Non chiude il problema.**
- **B. Blocco di XAUUSD intero**: 816 toglie -5457, live -566. Molto piu' efficace, ma e' una
  decisione di **prodotto** (toglie il foglio XAUUSD dal banco) e spetta all'OWNER.
- **C. Non filtrare per ora**: cercare la causa della perdita di XAUUSD (SL 70% dei trade,
   WR 32-34%) prima di aggiungere filtri orari che non cambiano il segno.

**Nessuna delle tre e' stata implementata:** cambiare comportamento su una premessa che i
numeri smentiscono sarebbe il difetto che stiamo cercando di togliere.

## Riproduzione

Script temporanei (non committati): lettura di
`risultati/STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json` (timeOpen, ora UTC) e di
`risultati/ML_POST_TRADE.json` (campo `sessione`), somma di
`profit + swap + commission` e di `pnl_netto_eur`. Fasce: Tokyo 00-08, Londra 08-13,
New York 13-22 (23 nel live), resto Sydney/Asia tarda.
