# A2 — Misure di base sui 816 trade (MetaQuotes)

Generato da `laboratorio/ricerca_strategie/a2_misure.py`. Sorgenti (sola lettura): `STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json` (816 trade) e `MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json` (`calcolati_n=764`, `non_calcolabili_n=52`).

Per sapere **su quale copia** dei due file sono state fatte queste misure, se un altro agente li riscrive: SHA-256 (primi 16 caratteri) al momento del calcolo — RAW `fc6dde759e0bfe78`, MFE/MAE `ba6430e872d96d34`. Il generatore del MFE/MAE dichiara `generato_utc=2026-12-09T23:13:10.199950+00:00`.

Definizioni usate in tutto il documento: **WR** = trade con `profit > 0` in percentuale (un `profit == 0` non e' un vincente: misurati 16 piatti su 816); **PF** = somma dei profit positivi diviso il valore assoluto della somma dei negativi; **R** = `|priceOpen - sl|` iniziale preso dallo storico RAW; **mfe_r** = `mfe / R`.

Nota importante e ripetuta in ogni sezione: **il file MFE/MAE non contiene ne' `mfe_r` ne' il rischio**: misurato, `mfe_r` e' `null` su 816/816 e `sl` dentro `mfe_mae` e' `null` su 816/816. Il calcolo di R e' fatto da questo script unendo il RAW sul `positionId`.
## (a) Filtri 'banali': cosa si sa GIA' al momento dell'apertura

Campi usati: symbol, side, volume, priceOpen, sl, tp, timeOpen. Nessun dato futuro, nessuna candela. Base: **816 trade**.

Ogni riga e' **un filtro solo**, applicato da solo sull'intero insieme. Le soglie non sono scelte a occhio: sono i percentili misurati della distribuzione (metodo nearest-rank), riportati nella tabella delle distribuzioni qui sotto.

Base: N=816, vincenti=303, perdenti=497, piatti=16, **WR=37.13%**, **PF=0.63** (somma positivi 9271.43 / |somma negativi| 14609.72).

### Distribuzioni reali dei campi (misurate, non assunte)

| campo | N | min | p10 | p25 | mediana | p75 | p90 | p95 | max |
|---|---|---|---|---|---|---|---|---|---|
| distanza SL in % del prezzo | 813 | 0.0044 | 0.0457 | 0.0971 | 0.2319 | 0.4410 | 0.6601 | 0.8587 | 2.0626 |
| R:R teorico TP/SL | 809 | 0.0286 | 1.0755 | 1.7051 | 1.9895 | 2.4169 | 4.0078 | 5.1475 | 31.0000 |
| volume lotto | 816 | 0.0100 | 0.0100 | 0.0200 | 0.0400 | 0.1300 | 0.2600 | 0.5900 | 2.0200 |

| symbol | N | di cui BUY | di cui SELL | WR | PF |
|---|---|---|---|---|---|
| EURUSD | 28 | 11 | 17 | 53.6% | 1.58 |
| GBPUSD | 48 | 29 | 19 | 41.7% | 1.09 |
| USDJPY | 61 | 38 | 23 | 27.9% | 0.66 |
| XAGUSD | 150 | 85 | 65 | 48.7% | 1.11 |
| XAUUSD | 529 | 252 | 277 | 33.6% | 0.46 |

| ora UTC di apertura | N | WR | PF |
|---|---|---|---|
| 00 | 88 | 18.2% | 0.34 |
| 01 | 63 | 42.9% | 0.40 |
| 02 | 45 | 44.4% | 1.07 |
| 03 | 41 | 34.1% | 0.69 |
| 04 | 66 | 15.2% | 0.15 |
| 05 | 67 | 28.4% | 0.55 |
| 06 | 72 | 63.9% | 2.06 |
| 07 | 41 | 41.5% | 0.42 |
| 08 | 69 | 42.0% | 0.76 |
| 09 | 10 | 50.0% | 2.09 |
| 10 | 42 | 9.5% | 0.09 |
| 11 | 16 | 50.0% | 0.74 |
| 12 | 9 | 66.7% | 2.48 |
| 13 | 19 | 84.2% | 4.01 |
| 14 | 34 | 41.2% | 0.92 |
| 15 | 30 | 73.3% | 2.59 |
| 16 | 20 | 30.0% | 0.46 |
| 17 | 18 | 22.2% | 0.38 |
| 18 | 14 | 21.4% | 0.08 |
| 19 | 2 | 0.0% | 0.00 |
| 20 | 7 | 0.0% | 0.00 |
| 21 | 0 | n/d% | n/d |
| 22 | 2 | 50.0% | 12.00 |
| 23 | 41 | 39.0% | 0.87 |

| giorno (UTC) | N | WR | PF |
|---|---|---|---|
| lun | 211 | 47.4% | 0.87 |
| mar | 200 | 41.0% | 0.91 |
| mer | 188 | 21.3% | 0.30 |
| gio | 45 | 26.7% | 0.62 |
| ven | 165 | 40.6% | 0.54 |
| sab | 0 | n/d% | n/d |
| dom | 7 | 28.6% | 0.31 |

### Direzione

**Filtri per direzione**

| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |
|---|---|---|---|---|---|---|---|---|---|
| scarta BUY (tieni solo SELL) | 415 | 401 | 37.1% | 41.6% | 0.63 | 0.69 | 136 | 271 | 8 |
| scarta SELL (tieni solo BUY) | 401 | 415 | 37.1% | 32.8% | 0.63 | 0.59 | 167 | 226 | 8 |

### Symbol

**Filtri per asset**

| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |
|---|---|---|---|---|---|---|---|---|---|
| tieni solo EURUSD (scarta gli altri) | 788 | 28 | 37.1% | 53.6% | 0.63 | 1.58 | 288 | 484 | 16 |
| tieni solo GBPUSD (scarta gli altri) | 768 | 48 | 37.1% | 41.7% | 0.63 | 1.09 | 283 | 471 | 14 |
| tieni solo USDJPY (scarta gli altri) | 755 | 61 | 37.1% | 27.9% | 0.63 | 0.66 | 286 | 453 | 16 |
| tieni solo XAGUSD (scarta gli altri) | 666 | 150 | 37.1% | 48.7% | 0.63 | 1.11 | 230 | 420 | 16 |
| tieni solo XAUUSD (scarta gli altri) | 287 | 529 | 37.1% | 33.6% | 0.63 | 0.46 | 125 | 160 | 2 |

### Ora del giorno UTC (scarto un'ora alla volta; soglia = l'ora, non un numero scelto)

_Come e' calcolata l'ora: `datetime.utcfromtimestamp(timeOpen)`. Assumiamo, come dichiarato nella consegna, che `timeOpen` sia epoch UTC. **Non e' verificabile dai due file**: il broker MetaQuotes puo' avere un orario server diverso, e il file MFE/MAE dichiara un solo `utc_offset_seconds_applied_feed = 7200` per le candele, non per i trade. Le ore di questa sezione vanno lette con questo limite._

**Filtri per ora UTC**

| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |
|---|---|---|---|---|---|---|---|---|---|
| scarta l'ora UTC 00 (N=88) | 88 | 728 | 37.1% | 39.4% | 0.63 | 0.70 | 16 | 72 | 0 |
| scarta l'ora UTC 01 (N=63) | 63 | 753 | 37.1% | 36.7% | 0.63 | 0.65 | 27 | 36 | 0 |
| scarta l'ora UTC 02 (N=45) | 45 | 771 | 37.1% | 36.7% | 0.63 | 0.62 | 20 | 25 | 0 |
| scarta l'ora UTC 03 (N=41) | 41 | 775 | 37.1% | 37.3% | 0.63 | 0.63 | 14 | 26 | 1 |
| scarta l'ora UTC 04 (N=66) | 66 | 750 | 37.1% | 39.1% | 0.63 | 0.69 | 10 | 56 | 0 |
| scarta l'ora UTC 05 (N=67) | 67 | 749 | 37.1% | 37.9% | 0.63 | 0.64 | 19 | 46 | 2 |
| scarta l'ora UTC 06 (N=72) | 72 | 744 | 37.1% | 34.5% | 0.63 | 0.57 | 46 | 25 | 1 |
| scarta l'ora UTC 07 (N=41) | 41 | 775 | 37.1% | 36.9% | 0.63 | 0.65 | 17 | 22 | 2 |
| scarta l'ora UTC 08 (N=69) | 69 | 747 | 37.1% | 36.7% | 0.63 | 0.62 | 29 | 37 | 3 |
| scarta l'ora UTC 09 (N=10) | 10 | 806 | 37.1% | 37.0% | 0.63 | 0.63 | 5 | 3 | 2 |
| scarta l'ora UTC 10 (N=42) | 42 | 774 | 37.1% | 38.6% | 0.63 | 0.68 | 4 | 37 | 1 |
| scarta l'ora UTC 11 (N=16) | 16 | 800 | 37.1% | 36.9% | 0.63 | 0.63 | 8 | 8 | 0 |
| scarta l'ora UTC 12 (N=9) | 9 | 807 | 37.1% | 36.8% | 0.63 | 0.63 | 6 | 2 | 1 |
| scarta l'ora UTC 13 (N=19) | 19 | 797 | 37.1% | 36.0% | 0.63 | 0.62 | 16 | 3 | 0 |
| scarta l'ora UTC 14 (N=34) | 34 | 782 | 37.1% | 37.0% | 0.63 | 0.62 | 14 | 20 | 0 |
| scarta l'ora UTC 15 (N=30) | 30 | 786 | 37.1% | 35.8% | 0.63 | 0.57 | 22 | 7 | 1 |
| scarta l'ora UTC 16 (N=20) | 20 | 796 | 37.1% | 37.3% | 0.63 | 0.64 | 6 | 13 | 1 |
| scarta l'ora UTC 17 (N=18) | 18 | 798 | 37.1% | 37.5% | 0.63 | 0.64 | 4 | 14 | 0 |
| scarta l'ora UTC 18 (N=14) | 14 | 802 | 37.1% | 37.4% | 0.63 | 0.65 | 3 | 11 | 0 |
| scarta l'ora UTC 19 (N=2) | 2 | 814 | 37.1% | 37.2% | 0.63 | 0.64 | 0 | 2 | 0 |
| scarta l'ora UTC 20 (N=7) | 7 | 809 | 37.1% | 37.5% | 0.63 | 0.64 | 0 | 7 | 0 |
| scarta l'ora UTC 22 (N=2) | 2 | 814 | 37.1% | 37.1% | 0.63 | 0.63 | 1 | 1 | 0 |
| scarta l'ora UTC 23 (N=41) | 41 | 775 | 37.1% | 37.0% | 0.63 | 0.62 | 16 | 24 | 1 |

### Giorno della settimana (scarto un giorno alla volta)

- **sab**: N=0 (nessun trade). Non e' un filtro: non c'e' niente da scartare.

**Filtri per giorno**

| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |
|---|---|---|---|---|---|---|---|---|---|
| scarta lun (N=211) | 211 | 605 | 37.1% | 33.6% | 0.63 | 0.56 | 100 | 108 | 3 |
| scarta mar (N=200) | 200 | 616 | 37.1% | 35.9% | 0.63 | 0.55 | 82 | 115 | 3 |
| scarta mer (N=188) | 188 | 628 | 37.1% | 41.9% | 0.63 | 0.78 | 40 | 148 | 0 |
| scarta gio (N=45) | 45 | 771 | 37.1% | 37.7% | 0.63 | 0.64 | 12 | 33 | 0 |
| scarta ven (N=165) | 165 | 651 | 37.1% | 36.3% | 0.63 | 0.65 | 67 | 88 | 10 |
| scarta dom (N=7) | 7 | 809 | 37.1% | 37.2% | 0.63 | 0.64 | 2 | 5 | 0 |

### Distanza SL in % del prezzo (soglie = percentili misurati dei trade con SL valido)
Soglie misurate: p10=0.0457%, p25=0.0971%, p75=0.4410%, p90=0.6601% (su N=813 trade con SL valido).

**Filtri sulla distanza dello SL (in % del prezzo)**

| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |
|---|---|---|---|---|---|---|---|---|---|
| scarta SL piu' stretto del p10 (< 0.0457%) | 84 | 732 | 37.1% | 39.1% | 0.63 | 0.72 | 17 | 64 | 3 |
| scarta SL piu' stretto del p25 (< 0.0971%) | 206 | 610 | 37.1% | 41.1% | 0.63 | 0.68 | 52 | 145 | 9 |
| scarta SL piu' largo del p75 (> 0.4410%) | 206 | 610 | 37.1% | 32.8% | 0.63 | 0.60 | 103 | 103 | 0 |
| scarta SL piu' largo del p90 (> 0.6601%) | 84 | 732 | 37.1% | 34.3% | 0.63 | 0.58 | 52 | 32 | 0 |

### R:R teorico dichiarato dal broker (TP/SL)

**Avviso misurato:** in **3 trade il TP e' dal lato sbagliato** rispetto al lato dichiarato (per esempio un BUY con il TP sotto l'ingresso). `distanza_tp` usa il valore assoluto, quindi quei 3 TP entrano qui come distanza valida pur essendo prezzi che non hanno senso economico: vanno letti come rumore sulla coda destra, non come R:R veri.
Soglie misurate: p10=1.075, p25=1.705, mediana=1.990, p75=2.417, p90=4.008 (N=809; mancano 7 trade senza tp o senza sl).

**Filtri sul R:R teorico**

| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |
|---|---|---|---|---|---|---|---|---|---|
| scarta R:R sotto p10 (< 1.075) | 87 | 729 | 37.1% | 34.2% | 0.63 | 0.66 | 54 | 33 | 0 |
| scarta R:R sotto p25 (< 1.705) | 209 | 607 | 37.1% | 33.1% | 0.63 | 0.63 | 102 | 104 | 3 |
| scarta R:R sotto la mediana (< 1.990) | 411 | 405 | 37.1% | 29.6% | 0.63 | 0.55 | 183 | 224 | 4 |
| scarta R:R sotto p75 (< 2.417) | 613 | 203 | 37.1% | 28.1% | 0.63 | 0.53 | 246 | 359 | 8 |
| scarta R:R sotto 1.0 (soglia 'naturale', per confronto) | 79 | 737 | 37.1% | 34.5% | 0.63 | 0.66 | 49 | 30 | 0 |

### Volume (lotto)
Soglie misurate: p25=0.0200, mediana=0.0400, p75=0.1300, p90=0.2600 (N=816).

**Filtri sul volume**

| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |
|---|---|---|---|---|---|---|---|---|---|
| scarta lotti <= p25 (0.0200) | 304 | 512 | 37.1% | 27.0% | 0.63 | 0.53 | 165 | 138 | 1 |
| scarta lotti <= mediana (0.0400) | 420 | 396 | 37.1% | 29.5% | 0.63 | 0.64 | 186 | 230 | 4 |
| scarta lotti > p75 (0.1300) | 194 | 622 | 37.1% | 38.6% | 0.63 | 0.59 | 63 | 124 | 7 |
| scarta lotti > p90 (0.2600) | 81 | 735 | 37.1% | 38.1% | 0.63 | 0.66 | 23 | 56 | 2 |

### Distanza SL in pip, per asset (solo asset con N>=30)

- **EURUSD**: N=28. N troppo piccolo, numero non dato.

- **GBPUSD** (N=48): SL in pip p25=25.1, mediana=28.5, p75=31.1.

- **USDJPY** (N=61): SL in pip p25=23.8, mediana=26.5, p75=31.8.

- **XAGUSD** (N=150): SL in pip p25=23.8, mediana=28.4, p75=38.4.

- **XAUUSD** (N=529): SL in pip p25=27.8, mediana=73.1, p75=128.8.

**Filtri sulla distanza SL in pip (dentro un solo asset)**

| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |
|---|---|---|---|---|---|---|---|---|---|
| GBPUSD: scarta SL < p25 in pip (25.1) | 11 | 37 | 41.7% | 32.4% | 1.09 | 0.70 | 8 | 3 | 0 |
| GBPUSD: scarta SL > p75 in pip (31.1) | 12 | 36 | 41.7% | 50.0% | 1.09 | 1.59 | 2 | 10 | 0 |
| USDJPY: scarta SL < p25 in pip (23.8) | 15 | 46 | 27.9% | 26.1% | 0.66 | 0.47 | 5 | 10 | 0 |
| USDJPY: scarta SL > p75 in pip (31.8) | 15 | 46 | 27.9% | 30.4% | 0.66 | 0.69 | 3 | 12 | 0 |
| XAGUSD: scarta SL < p25 in pip (23.8) | 36 | 114 | 48.7% | 49.1% | 1.11 | 1.05 | 17 | 19 | 0 |
| XAGUSD: scarta SL > p75 in pip (38.4) | 36 | 114 | 48.7% | 42.1% | 1.11 | 0.81 | 25 | 11 | 0 |
| XAUUSD: scarta SL < p25 in pip (27.8) | 134 | 395 | 33.6% | 38.5% | 0.46 | 0.53 | 26 | 102 | 6 |
| XAUUSD: scarta SL > p75 in pip (128.8) | 134 | 395 | 33.6% | 29.6% | 0.46 | 0.50 | 61 | 72 | 1 |

_Attenzione: i filtri per pip qui sopra si applicano **dentro un asset solo**, quindi le percentuali WR/PF sono confrontabili solo con quel sottoinsieme, non con gli 816._

### Sintesi: i filtri singoli ordinati per PF risultante (stessa base 816)

Ordinamento automatico, nessuna scelta: in cima sta il filtro che lascia il PF piu' alto. **Un PF alto su pochi trade rimasti non e' una prova**: la colonna N rimasti dice quanto resta. Il filtro 'tieni solo EURUSD' resta con N=28.

| # | filtro | N rimasti | WR dopo | PF dopo | PF prima |
|---|---|---|---|---|---|
| 1 | tieni solo EURUSD (scarta gli altri) | 28 | 53.6% | 1.58 | 0.63 |
| 2 | tieni solo XAGUSD (scarta gli altri) | 150 | 48.7% | 1.11 | 0.63 |
| 3 | tieni solo GBPUSD (scarta gli altri) | 48 | 41.7% | 1.09 | 0.63 |
| 4 | scarta mer (N=188) | 628 | 41.9% | 0.78 | 0.63 |
| 5 | scarta SL piu' stretto del p10 (< 0.0457%) | 732 | 39.1% | 0.72 | 0.63 |
| 6 | scarta l'ora UTC 00 (N=88) | 728 | 39.4% | 0.70 | 0.63 |
| 7 | scarta BUY (tieni solo SELL) | 401 | 41.6% | 0.69 | 0.63 |
| 8 | scarta l'ora UTC 04 (N=66) | 750 | 39.1% | 0.69 | 0.63 |
| 9 | scarta SL piu' stretto del p25 (< 0.0971%) | 610 | 41.1% | 0.68 | 0.63 |
| 10 | scarta l'ora UTC 10 (N=42) | 774 | 38.6% | 0.68 | 0.63 |
| 11 | scarta R:R sotto p10 (< 1.075) | 729 | 34.2% | 0.66 | 0.63 |
| 12 | tieni solo USDJPY (scarta gli altri) | 61 | 27.9% | 0.66 | 0.63 |
| 13 | scarta R:R sotto 1.0 (soglia 'naturale', per confronto) | 737 | 34.5% | 0.66 | 0.63 |
| 14 | scarta lotti > p90 (0.2600) | 735 | 38.1% | 0.66 | 0.63 |
| 15 | scarta l'ora UTC 18 (N=14) | 802 | 37.4% | 0.65 | 0.63 |
| 16 | scarta ven (N=165) | 651 | 36.3% | 0.65 | 0.63 |
| 17 | scarta l'ora UTC 01 (N=63) | 753 | 36.7% | 0.65 | 0.63 |
| 18 | scarta l'ora UTC 07 (N=41) | 775 | 36.9% | 0.65 | 0.63 |
| 19 | scarta lotti <= mediana (0.0400) | 396 | 29.5% | 0.64 | 0.63 |
| 20 | scarta l'ora UTC 17 (N=18) | 798 | 37.5% | 0.64 | 0.63 |
| 21 | scarta l'ora UTC 05 (N=67) | 749 | 37.9% | 0.64 | 0.63 |
| 22 | scarta l'ora UTC 20 (N=7) | 809 | 37.5% | 0.64 | 0.63 |
| 23 | scarta dom (N=7) | 809 | 37.2% | 0.64 | 0.63 |
| 24 | scarta l'ora UTC 16 (N=20) | 796 | 37.3% | 0.64 | 0.63 |
| 25 | scarta l'ora UTC 19 (N=2) | 814 | 37.2% | 0.64 | 0.63 |
| 26 | scarta gio (N=45) | 771 | 37.7% | 0.64 | 0.63 |
| 27 | scarta l'ora UTC 22 (N=2) | 814 | 37.1% | 0.63 | 0.63 |
| 28 | scarta l'ora UTC 11 (N=16) | 800 | 36.9% | 0.63 | 0.63 |
| 29 | scarta l'ora UTC 03 (N=41) | 775 | 37.3% | 0.63 | 0.63 |
| 30 | scarta l'ora UTC 12 (N=9) | 807 | 36.8% | 0.63 | 0.63 |
| 31 | scarta l'ora UTC 09 (N=10) | 806 | 37.0% | 0.63 | 0.63 |
| 32 | scarta R:R sotto p25 (< 1.705) | 607 | 33.1% | 0.63 | 0.63 |
| 33 | scarta l'ora UTC 08 (N=69) | 747 | 36.7% | 0.62 | 0.63 |
| 34 | scarta l'ora UTC 23 (N=41) | 775 | 37.0% | 0.62 | 0.63 |
| 35 | scarta l'ora UTC 13 (N=19) | 797 | 36.0% | 0.62 | 0.63 |
| 36 | scarta l'ora UTC 14 (N=34) | 782 | 37.0% | 0.62 | 0.63 |
| 37 | scarta l'ora UTC 02 (N=45) | 771 | 36.7% | 0.62 | 0.63 |
| 38 | scarta SL piu' largo del p75 (> 0.4410%) | 610 | 32.8% | 0.60 | 0.63 |
| 39 | scarta lotti > p75 (0.1300) | 622 | 38.6% | 0.59 | 0.63 |
| 40 | scarta SELL (tieni solo BUY) | 415 | 32.8% | 0.59 | 0.63 |
| 41 | scarta SL piu' largo del p90 (> 0.6601%) | 732 | 34.3% | 0.58 | 0.63 |
| 42 | scarta l'ora UTC 06 (N=72) | 744 | 34.5% | 0.57 | 0.63 |
| 43 | scarta l'ora UTC 15 (N=30) | 786 | 35.8% | 0.57 | 0.63 |
| 44 | scarta lun (N=211) | 605 | 33.6% | 0.56 | 0.63 |
| 45 | scarta mar (N=200) | 616 | 35.9% | 0.55 | 0.63 |
| 46 | scarta R:R sotto la mediana (< 1.990) | 405 | 29.6% | 0.55 | 0.63 |
| 47 | scarta R:R sotto p75 (< 2.417) | 203 | 28.1% | 0.53 | 0.63 |
| 48 | scarta lotti <= p25 (0.0200) | 512 | 27.0% | 0.53 | 0.63 |
| 49 | tieni solo XAUUSD (scarta gli altri) | 529 | 33.6% | 0.46 | 0.63 |

## (b) Percorso dei trade persi contro i vinti

**Base dichiarata.** Su 816: 764 con stato `calcolato`, 52 `non_calcolabile` (fuori da (b)(c)(d)-percorso: non hanno percorso).

**Il campo `mfe_r` nel file MFE/MAE e' `null` su TUTTI gli 816** (misurato: 0 valori non nulli). E anche `mfe_mae.sl` e `mfe_mae.rischio_prezzo` sono `null` su tutti. Quindi `mfe_r` qui lo calcolo io: `mfe / |priceOpen - sl|`, con lo SL preso dallo storico RAW sul `positionId`. Trade con stato `calcolato` ma senza SL valido: **3** (restano fuori anche loro, elencati sotto).

Esclusi perche' senza SL valido: 152979646479, 153002402476, 153002611421

Base del percorso: **N=761**.

Composizione: perdenti 460, vincenti 286, piatti 15.

### Quanti PERDENTI erano gia' andati in guadagno prima di tornare indietro

| soglia | perdenti che l'hanno toccata | % sui perdenti | N perdenti |
|---|---|---|---|
| mfe_r >= 0.5 | 237 | 51.5% | 460 |
| mfe_r >= 1.0 | 119 | 25.9% | 460 |
| mfe_r >= 1.5 | 71 | 15.4% | 460 |

### Quanti VINCENTI hanno toccato 1R (e oltre)

| soglia | vincenti che l'hanno toccata | % sui vincenti | N vincenti |
|---|---|---|---|
| mfe_r >= 0.5 | 260 | 90.9% | 286 |
| mfe_r >= 1.0 | 205 | 71.7% | 286 |
| mfe_r >= 1.5 | 143 | 50.0% | 286 |

### Distribuzione di mfe_r (percentili nearest-rank; la mediana aritmetica e' sotto)

| gruppo | N | p10 | p25 | p50 | p75 | p90 | max |
|---|---|---|---|---|---|---|---|
| perdenti | 460 | 0.084 | 0.191 | 0.526 | 1.038 | 1.679 | 14.023 |
| vincenti | 286 | 0.533 | 0.885 | 1.484 | 2.016 | 2.524 | 9.261 |
| tutti | 761 | 0.122 | 0.345 | 0.846 | 1.622 | 2.133 | 14.023 |

Mediana aritmetica di mfe_r (con N pari: media dei due valori centrali): **perdenti 0.5271** (N=460), **vincenti 1.4934** (N=286).

## (c) Perdenti con MFE 'quasi nullo': distribuzione dell'esito

Base: **N=761** con percorso (perdenti 460, vincenti 286). Soglie usate: 0.05, 0.10, 0.20 di R, piu' il caso limite `mfe <= 0` (mai andato a favore di un punto). Sono soglie scelte a priori da chi ha scritto lo script; non esiste una pre-registrazione verificabile (nessun commit le fissa prima del calcolo), quindi vanno lette come una scelta dichiarata, non come una prova.

Misurato: il valore minimo di `mfe` in prezzo sui trade con percorso e' **0.000000** (quindi `mfe <= 0` esiste).

| soglia | perdenti catturati | % sui perdenti | VINCENTI catturati | % sui vincenti |
|---|---|---|---|---|
| mfe_r <= 0.05 | 28 | 6.1% | 0 | 0.0% |
| mfe_r <= 0.10 | 58 | 12.6% | 3 | 1.0% |
| mfe_r <= 0.20 | 118 | 25.7% | 3 | 1.0% |
| mfe <= 0 | 11 | 2.4% | 0 | 0.0% |

Il costo di un filtro che scarta `mfe_r <= X` sta nella colonna dei VINCENTI: quei vincenti sarebbero stati buttati via. Nessun filtro su questa base puo' avere un costo zero, perche' al momento dell'apertura il percorso non c'e' ancora: queste righe misurano un **esito**, non un ingresso. Servono a dire quanto margine c'e' per un criterio futuro, non sono applicabili oggi.

## (d) Le stesse misure per asset e per fascia oraria UTC (gruppi con N>=30)

La soglia N>=30 vale per il **gruppo** (asset o fascia). Dentro un gruppo abbastanza grande, una singola statistica puo' comunque poggiare su pochi trade: per questo le mediane con N<30 vengono sostituite da **numero non dato**, con il loro N accanto.

### Per asset

### Asset EURUSD

N (tutti i trade del gruppo) = **28**; WR=53.6%, PF=1.58.

**N troppo piccolo (28): le misure di percorso non sono date. Sopra ci sono solo WR e PF.**

### Asset GBPUSD

N (tutti i trade del gruppo) = **48**; WR=41.7%, PF=1.09.

Trade del gruppo con percorso misurabile: **48** su 48 (0 senza percorso, `non_calcolabile`).

| misura | valore | N |
|---|---|---|
| mediana mfe_r dei VINCENTI | numero non dato (N<30) | 20 |
| mediana mfe_r dei PERDENTI | numero non dato (N<30) | 26 |
| perdenti che hanno toccato 1R | 1 (3.8%) | 26 |
| perdenti con mfe_r <= 0.10 ('partiti male') | 4 (15.4%) | 26 |
| VINCENTI con mfe_r <= 0.10 (costo del filtro) | 0 (0.0%) | 20 |

### Asset USDJPY

N (tutti i trade del gruppo) = **61**; WR=27.9%, PF=0.66.

Trade del gruppo con percorso misurabile: **61** su 61 (0 senza percorso, `non_calcolabile`).

| misura | valore | N |
|---|---|---|
| mediana mfe_r dei VINCENTI | numero non dato (N<30) | 17 |
| mediana mfe_r dei PERDENTI | 0.350 | 44 |
| perdenti che hanno toccato 1R | 14 (31.8%) | 44 |
| perdenti con mfe_r <= 0.10 ('partiti male') | 9 (20.5%) | 44 |
| VINCENTI con mfe_r <= 0.10 (costo del filtro) | 0 (0.0%) | 17 |

### Asset XAGUSD

N (tutti i trade del gruppo) = **150**; WR=48.7%, PF=1.11.

Trade del gruppo con percorso misurabile: **138** su 150 (12 senza percorso, `non_calcolabile`).

| misura | valore | N |
|---|---|---|
| mediana mfe_r dei VINCENTI | 1.711 | 62 |
| mediana mfe_r dei PERDENTI | 0.524 | 76 |
| perdenti che hanno toccato 1R | 25 (32.9%) | 76 |
| perdenti con mfe_r <= 0.10 ('partiti male') | 9 (11.8%) | 76 |
| VINCENTI con mfe_r <= 0.10 (costo del filtro) | 0 (0.0%) | 62 |

### Asset XAUUSD

N (tutti i trade del gruppo) = **529**; WR=33.6%, PF=0.46.

Trade del gruppo con percorso misurabile: **486** su 529 (40 senza percorso, `non_calcolabile`).

| misura | valore | N |
|---|---|---|
| mediana mfe_r dei VINCENTI | 1.298 | 172 |
| mediana mfe_r dei PERDENTI | 0.638 | 301 |
| perdenti che hanno toccato 1R | 77 (25.6%) | 301 |
| perdenti con mfe_r <= 0.10 ('partiti male') | 32 (10.6%) | 301 |
| VINCENTI con mfe_r <= 0.10 (costo del filtro) | 3 (1.7%) | 172 |

### Per fascia oraria UTC

Fasce usate (dichiarate, non dedotte dai risultati): **00-06** notte asiatica, **06-12** Londra, **12-17** New York, **17-21** tardo NY, **21-24** chiusura. Sono confini di sessione, non quartili: servono a leggere il grafico delle 24 ore qui sopra.

### Fascia 00-06 UTC

N (tutti i trade del gruppo) = **370**; WR=28.6%, PF=0.44.

Trade del gruppo con percorso misurabile: **364** su 370 (4 senza percorso, `non_calcolabile`).

| misura | valore | N |
|---|---|---|
| mediana mfe_r dei VINCENTI | 1.468 | 105 |
| mediana mfe_r dei PERDENTI | 0.618 | 256 |
| perdenti che hanno toccato 1R | 74 (28.9%) | 256 |
| perdenti con mfe_r <= 0.10 ('partiti male') | 34 (13.3%) | 256 |
| VINCENTI con mfe_r <= 0.10 (costo del filtro) | 1 (1.0%) | 105 |

### Fascia 06-12 UTC

N (tutti i trade del gruppo) = **250**; WR=43.6%, PF=0.75.

Trade del gruppo con percorso misurabile: **249** su 250 (1 senza percorso, `non_calcolabile`).

| misura | valore | N |
|---|---|---|
| mediana mfe_r dei VINCENTI | 1.277 | 109 |
| mediana mfe_r dei PERDENTI | 0.334 | 131 |
| perdenti che hanno toccato 1R | 30 (22.9%) | 131 |
| perdenti con mfe_r <= 0.10 ('partiti male') | 21 (16.0%) | 131 |
| VINCENTI con mfe_r <= 0.10 (costo del filtro) | 1 (0.9%) | 109 |

### Fascia 12-17 UTC

N (tutti i trade del gruppo) = **112**; WR=57.1%, PF=1.50.

Trade del gruppo con percorso misurabile: **111** su 112 (0 senza percorso, `non_calcolabile`).

| misura | valore | N |
|---|---|---|
| mediana mfe_r dei VINCENTI | 1.658 | 64 |
| mediana mfe_r dei PERDENTI | 0.644 | 44 |
| perdenti che hanno toccato 1R | 13 (29.5%) | 44 |
| perdenti con mfe_r <= 0.10 ('partiti male') | 0 (0.0%) | 44 |
| VINCENTI con mfe_r <= 0.10 (costo del filtro) | 1 (1.6%) | 64 |

### Fascia 17-21 UTC

N (tutti i trade del gruppo) = **41**; WR=17.1%, PF=0.18.

Trade del gruppo con percorso misurabile: **35** su 41 (6 senza percorso, `non_calcolabile`).

| misura | valore | N |
|---|---|---|
| mediana mfe_r dei VINCENTI | numero non dato (N<30) | 7 |
| mediana mfe_r dei PERDENTI | numero non dato (N<30) | 28 |
| perdenti che hanno toccato 1R | 2 (7.1%) | 28 |
| perdenti con mfe_r <= 0.10 ('partiti male') | 2 (7.1%) | 28 |
| VINCENTI con mfe_r <= 0.10 (costo del filtro) | 0 (0.0%) | 7 |

### Fascia 21-24 UTC

N (tutti i trade del gruppo) = **43**; WR=39.5%, PF=0.87.

Trade del gruppo con percorso misurabile: **2** su 43 (41 senza percorso, `non_calcolabile`).

**N del percorso troppo piccolo (2), numero non dato.** Sopra ci sono solo WR e PF: le misure di percorso di questo gruppo non reggerebbero, e il file lo dice invece di mostrare mediane su 1 trade.

## Punto 3 — Cosa servirebbe all'arbitro per riconoscere ogni gruppo PRIMA di aprire

Tre livelli, come richiesto. Nessuna proposta di criterio: solo la lista dei campi e la loro disponibilita' oggi, misurata sui due file e sul magazzino.

### (i) Campi gia' disponibili al momento dell'apertura (letti dal file RAW)

| campo | presente in | note misurate |
|---|---|---|
| `symbol` | RAW 816/816 | 5 valori: XAUUSD 529, XAGUSD 150, USDJPY 61, GBPUSD 48, EURUSD 28 |
| `side` | RAW 816/816 | BUY 415 / SELL 401 |
| `volume` | RAW 816/816 | lotto |
| `priceOpen` | RAW 816/816 | prezzo d'ingresso |
| `sl` | RAW 813/816 | **3 trade senza SL** (misurato) |
| `tp` | RAW 809/816 | **7 trade senza TP**; 3 con TP dal lato sbagliato rispetto al lato dichiarato |
| `timeOpen` | RAW 816/816 | epoch secondi, **assunto** UTC (vedi limite 4): da qui ora del giorno e giorno della settimana |

Derivabili senza altri dati (conti, non dati nuovi): distanza SL in prezzo, distanza SL in % del prezzo, distanza SL in pip, distanza TP, R:R teorico = TP/SL.

### (ii) Derivabili da dati che gia' registriamo, ma che nessuno calcola oggi

| campo | da dove verrebbe | cosa manca oggi |
|---|---|---|
| `mfe_r` e `mae_r` all'apertura passata (storia) | candele M1 del magazzino (`/registratore/csv`) + SL del trade | il file MFE/MAE ha `mfe_r` e `mae_r` **null su 816/816** e `sl` null dentro `mfe_mae`: il valore va calcolato, non e' scritto |
| distanza dallo SL in ATR M1/M5 al momento dell'apertura | candele M1 gia' nel magazzino | nessuno la calcola e nessuno la registra: la SL in % e' un grezzo, non normalizzato per volatilita' del momento |
| spread e sua media del momento | registratore tick/candele | non e' in nessuno dei due file |
| esito e mfe_r dei trade PRECEDENTI dello stesso simbolo/ora | storico broker che gia' abbiamo | non e' mai stato aggregato; servirebbe un calcolo al volo prima di aprire |
| volatilita' realizzata dell'ora precedente (range M1) | candele M1 | non registrata come campo, ricavabile a posteriori |

### (iii) NON registrati affatto: un criterio che li usa non e' applicabile oggi

| campo | perche' non c'e' |
|---|---|
| il **motivo/contesto dell'ingresso** (setup, segnale, sweep, news) | il campo `reason` del RAW e' il motivo di **chiusura** (SL 574, TP 175, EA 52, MANUAL 8, PONTE 6, prova invio ordini 1: somma 816), non dell'apertura: misurato che non c'e' un campo 'perche' sono entrato' |
| **ordine pendente o a mercato**, e prezzo di richiesta vs prezzo di riempimento | non c'e' nessun campo: lo slippage sul singolo trade non e' misurabile |
| **stato del mercato all'apertura** (aperto/chiuso, sessione del broker, ora legale) | non registrato per trade; il file MFE/MAE dichiara un `utc_offset_seconds_applied_feed = 7200` unico, non per trade |
| **rischio in valuta** deciso dall'operatore (quanti soldi rischiare) | non c'e': il rischio si ricava solo a posteriori dal profit |
| **eventi macro/news** vicini all'apertura | nessuna fonte nel repo |
| **identita' dell'apritore** (chi ha aperto: app, EA, ponte, mano) | il campo `reason` non lo dice; `MANUAL` e `PONTE` sono chiusure/comandi, non apritori |

**Conseguenza misurata, non opinione:** oggi un arbitro puo' usare solo i campi di (i). Tutti i criteri basati sul 'percorso' — quanti R ha fatto prima di tornare — non sono applicabili **all'ingresso**, perche' il percorso e' un esito. Al massimo si puo' usare la storia dei trade precedenti (ii), che pero' nessuno aggrega oggi.

## Criteri proposti per l'arbitro (PROPOSTE: la decisione finale e' di Claude Code)

Solo campo dell'ingresso, mai l'esito: un criterio che ha bisogno del percorso del trade (`mfe_r`, ATR dello SL, spread, motivo d'ingresso) **non e' applicabile oggi**, perche' quei dati non sono registrati al momento dell'apertura (livello (iii) del punto 3). Avvertenza su tutta la sezione: questi 816 trade sono 12 giorni di UN broker, in demo MetaQuotes, e un arco cosi' corto non dimostra un vantaggio futuro — dimostra solo che certi gruppi, su questo campione, hanno perso in modo diverso dagli altri.

### CRITERIO 1 — la fascia oraria decide se aprire (APRI / ATTENDI)

Campi usati: `timeOpen` (ora UTC) + `symbol`. E' il filtro con l'effetto piu' grande e misurabile.

| fascia UTC | N | WR | PF |
|---|---|---|---|
| 00-06 | 370 | 28.6% | 0.44 |
| 06-12 | 250 | 43.6% | 0.75 |
| 12-17 | 112 | 57.1% | 1.50 |
| 17-21 | 41 | 17.1% | 0.18 |
| 21-24 | 43 | 39.5% | 0.87 |

- **togliere 17-21 UTC**: N rimasti 775, WR 38.19%, PF 0.67 (base: N 816, WR 37.13%, PF 0.63).
- **togliere 17-21 e 00-06 (resta 06-17)**: N rimasti 362, WR 47.79%, PF 0.97 (base: N 816, WR 37.13%, PF 0.63).

Proposta: **APRI** dentro 06-17 UTC (misurata come la fascia migliore: 12-17 con N 112, WR 57.1%, PF 1.50), **ATTENDI** in 17-21 UTC (N 41, WR 17.1%, PF 0.18). Costo misurato: tenendo solo 06-17 restano 362 trade su 816, quindi l'arbitro sta in ATTENDI piu' della meta' del tempo, e il PF resta sotto 1 in quasi tutte le combinazioni (solo '06-17' da 0.97): questo criterio riduce il danno, non lo trasforma in profitto.

### CRITERIO 2 — l'ampiezza dello SL in % del prezzo (campo `sl` + `priceOpen`)

Campi usati: `sl`, `priceOpen` (distanza SL in % = rischio/prezzo). Soglie dai percentili misurati, non scelte a occhio.

- **scartare SL sotto p25 (0,0971%)**: N rimasti 609, WR 41.22%, PF 0.68.
- **SL fra p25 e p75**: N rimasti 406, WR 36.70%, PF 0.61.
- **SL >= p25 E fascia 06-17 UTC**: N rimasti 290, WR 52.07%, PF 1.14.

Proposta: **ATTENDI** (non e' un rifiuto, e' un 'aspetta uno stop piu' largo') quando lo SL iniziale sta sotto p25, cioe' uno stop che in percentuale e' piu' stretto del 25% dei trade di questo campione. Da solo l'effetto e' piccolo (PF 0.68 contro 0.63): serve come secondo filtro sopra al criterio 1, mai da solo.

### CRITERIO 3 — asset: su XAUUSD l'arbitro parte in ATTENDI

Campi usati: `symbol`. E' il gruppo con il numero piu' grande, quindi il piu' misurabile.

| asset | N | WR | PF |
|---|---|---|---|
| EURUSD | 28 | 53.6% | 1.58 (N < 30: numero da leggere con cautela) |
| GBPUSD | 48 | 41.7% | 1.09 |
| USDJPY | 61 | 27.9% | 0.66 |
| XAGUSD | 150 | 48.7% | 1.11 |
| XAUUSD | 529 | 33.6% | 0.46 |

Proposta: su **XAUUSD** (N 529, WR 33.6%, PF 0.46 — il gruppo piu' numeroso e il peggiore del campione) l'arbitro parte in **ATTENDI** e passa a **APRI** solo se gli altri due criteri sono soddisfatti. Su XAGUSD (N 150, PF 1.11) e GBPUSD (N 48, PF 1.09) il campione e' piu' promettente ma N resta piccolo; su EURUSD (N 28) il percorso non si puo' nemmeno dare (N troppo piccolo).

### Cosa NON propongo, e perche' (misurato, non per cautela)

- **Qualunque criterio sul percorso** («aprirlo solo se prima va a favore di 1R»): `mfe_r` e `mae_r` sono null su 816/816 nel file MFE/MAE e misurano un **esito**, non un ingresso. Applicare una regola del genere significa giudicare col senn di poi.
- **Direzione secca (solo SELL o solo BUY)**: misurato, solo SELL da PF 0.69 contro 0.59 del solo BUY, ma su N 401/415 la differenza puo' venire da pochi trade; non ha una ragione di mercato misurabile in questi file, solo un numero.
- **R:R teorico sotto 1** (79 trade): l'effetto misurato e' nullo (WR 34.5% contro 37.1% di base): lo scrivo perche' l'ho misurato, non perche' serva.

## Walk-forward dei criteri (misura, non scelta)

Come si fa: split per ordine CRONOLOGICO (prima la taratura, dopo la verifica), tre tagli (50/50, 60/40, 70/30). Stessi criteri della sezione «Criteri proposti», stesso conto (WR e PF). Serve a rispondere a una domanda sola: quali criteri reggono quando la verifica arriva DOPO la taratura, invece di essere mescolata dentro.

**Avvertenza che resta valida in tutta la sezione**: nove giorni di UN broker in demo, tre tagli e nessuna ripetizione del metodo. Questa misura dice «non tutto cioe' che in taratura sembra bravo lo e'»; non dice quale criterio e' buono, e non e' una base per pubblicare.

### Taglio 50/50 — taratura 408 (27/11 05:00 -> 02/12 05:01) · verifica 408 (02/12 05:02 -> 08/12 09:02)

| criterio | taratura N | taratura WR | taratura PF | verifica N | verifica WR | verifica PF |
|---|---|---|---|---|---|---|
| nessun filtro | 408 | 38.24% | 0.60 | 408 | 36.03% | 0.69 |
| fascia 06-17 UTC | 171 | 59.06% | 1.23 | 191 | 37.70% | 0.68 |
| fuori 17-21 UTC | 389 | 39.59% | 0.64 | 386 | 36.79% | 0.73 |
| SL >= p25 (0,0971%) | 280 | 43.93% | 0.60 | 329 | 38.91% | 0.79 |
| SL >= p25 E fascia 06-17 | 124 | 66.94% | 1.67 | 166 | 40.96% | 0.77 |
| solo XAUUSD escluso | 130 | 45.38% | 1.09 | 157 | 42.04% | 0.94 |
| XAUUSD escluso E fascia 06-17 | 78 | 58.97% | 1.80 | 84 | 36.90% | 0.61 |

Lettura: rispetto al PF della verifica senza filtri (0.69) — migliorano: fuori 17-21 UTC, SL >= p25 (0,0971%), SL >= p25 E fascia 06-17, solo XAUUSD escluso. Peggiorano o uguali: nessun filtro, fascia 06-17 UTC, XAUUSD escluso E fascia 06-17.

### Taglio 60/40 — taratura 489 (27/11 05:00 -> 02/12 16:00) · verifica 327 (02/12 16:00 -> 08/12 09:02)

| criterio | taratura N | taratura WR | taratura PF | verifica N | verifica WR | verifica PF |
|---|---|---|---|---|---|---|
| nessun filtro | 489 | 38.65% | 0.64 | 327 | 34.86% | 0.63 |
| fascia 06-17 UTC | 223 | 57.40% | 1.25 | 139 | 32.37% | 0.45 |
| fuori 17-21 UTC | 470 | 39.79% | 0.67 | 305 | 35.74% | 0.66 |
| SL >= p25 (0,0971%) | 358 | 43.02% | 0.65 | 251 | 38.65% | 0.77 |
| SL >= p25 E fascia 06-17 | 175 | 62.86% | 1.59 | 115 | 35.65% | 0.50 |
| solo XAUUSD escluso | 172 | 40.12% | 0.95 | 115 | 48.70% | 1.29 |
| XAUUSD escluso E fascia 06-17 | 106 | 50.94% | 1.43 | 56 | 41.07% | 0.60 |

Lettura: rispetto al PF della verifica senza filtri (0.63) — migliorano: fuori 17-21 UTC, SL >= p25 (0,0971%), solo XAUUSD escluso. Peggiorano o uguali: nessun filtro, fascia 06-17 UTC, SL >= p25 E fascia 06-17, XAUUSD escluso E fascia 06-17.

### Taglio 70/30 — taratura 571 (27/11 05:00 -> 04/12 01:25) · verifica 245 (04/12 01:30 -> 08/12 09:02)

| criterio | taratura N | taratura WR | taratura PF | verifica N | verifica WR | verifica PF |
|---|---|---|---|---|---|---|
| nessun filtro | 571 | 36.43% | 0.61 | 245 | 38.78% | 0.73 |
| fascia 06-17 UTC | 251 | 51.00% | 1.05 | 111 | 40.54% | 0.70 |
| fuori 17-21 UTC | 552 | 37.32% | 0.64 | 223 | 40.36% | 0.80 |
| SL >= p25 (0,0971%) | 422 | 39.81% | 0.63 | 187 | 44.39% | 0.92 |
| SL >= p25 E fascia 06-17 | 203 | 54.19% | 1.20 | 87 | 47.13% | 0.92 |
| solo XAUUSD escluso | 197 | 41.62% | 1.02 | 90 | 47.78% | 1.07 |
| XAUUSD escluso E fascia 06-17 | 116 | 46.55% | 1.27 | 46 | 50.00% | 0.90 |

Lettura: rispetto al PF della verifica senza filtri (0.73) — migliorano: fuori 17-21 UTC, SL >= p25 (0,0971%), SL >= p25 E fascia 06-17, solo XAUUSD escluso, XAUUSD escluso E fascia 06-17. Peggiorano o uguali: nessun filtro, fascia 06-17 UTC.

## P1-2 — quando funzona cosa: asset x fascia oraria (WR e PF con N)

Stessa definizione di WR/PF del resto del documento. **Regola di lettura**: una casella con N < 30 non riceve numero; il suo N resta scritto, perche' una percentuale su 4 trade non e' una misura. Fasce da due ore (dichiarate, non scelte sui risultati).

| asset | 00-02 | 02-04 | 04-06 | 06-08 | 08-10 | 10-12 | 12-14 | 14-16 | 16-18 | 18-20 | 20-22 | 22-24 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EURUSD | N=7 | N=0 | N=0 | N=10 | N=1 | N=1 | N=0 | N=6 | N=1 | N=0 | N=0 | N=2 |
| GBPUSD | N=5 | N=0 | N=1 | N=11 | N=9 | N=16 | N=1 | N=5 | N=0 | N=0 | N=0 | N=0 |
| USDJPY | N=6 | N=1 | N=14 | N=17 | N=10 | N=0 | N=1 | N=7 | N=0 | N=5 | N=0 | N=0 |
| XAGUSD | N=23 | N=19 | N=25 | N=23 | N=17 | N=4 | N=4 | N=15 | N=5 | N=1 | N=2 | N=12 |
| XAUUSD | WR 23% / PF 0.13 (N=110) | WR 42% / PF 1.02 (N=66) | WR 20% / PF 0.28 (N=93) | WR 60% / PF 1.42 (N=52) | WR 57% / PF 2.08 (N=42) | WR 19% / PF 0.20 (N=37) | N=22 | WR 39% / PF 0.50 (N=31) | WR 19% / PF 0.29 (N=32) | N=10 | N=5 | N=29 |

### Caselle sopra la soglia (N >= 30), ordinate per PF

| asset | fascia UTC | N | WR | PF |
|---|---|---|---|---|
| XAUUSD | 08-10 | 42 | 57.1% | 2.08 |
| XAUUSD | 06-08 | 52 | 59.6% | 1.42 |
| XAUUSD | 02-04 | 66 | 42.4% | 1.02 |
| XAUUSD | 14-16 | 31 | 38.7% | 0.50 |
| XAUUSD | 16-18 | 32 | 18.8% | 0.29 |
| XAUUSD | 04-06 | 93 | 20.4% | 0.28 |
| XAUUSD | 10-12 | 37 | 18.9% | 0.20 |
| XAUUSD | 00-02 | 110 | 22.7% | 0.13 |

Lettura: 8 caselle su 60 superano la soglia. La migliore e' XAUUSD 08-10 (PF 2.08, N=42) e la peggiore fra queste e' XAUUSD 00-02 (PF 0.13, N=110): su 60 caselle e 816 trade la mappa dice piu' 'qui non si puo' misurare' che 'qui funziona'.

**Cosa non dice**: se una casella e' buona perche' l'ora e' buona o perche' quel giorno su quell'asset e' andata bene: con nove giorni non si separano le due cose. E' una mappa da riempire con piu' giorni, non una regola da applicare.

## P1-3 — news: copertura della fonte e differenza fra trade con e senza evento

Fonte: `http://127.0.0.1:8000/news`. Eventi letti: **105**; fra questi High: **23**.

**Copertura della fonte**: evento piu' vecchio 07/12/2026 00:29, mentre il primo trade della baseline e' del 27/11/2026 05:00. Confronto misurato: la fonte copre circa 4.8 di giorni, i trade hanno 11.2 giorni: la parte piu' vecchia della baseline NON ha news addosso, e non e' un buco dei trade.

| gruppo | N | WR | PF |
|---|---|---|---|
| con evento High vicino (finestra dichiarata: da 7200 s prima dell'apertura alla chiusura + 7200 s) | 66 | 31.8% | 0.56 |
| senza evento High vicino | 750 | 37.6% | 0.64 |

**Da quale evento viene il gruppo** (conteggio per titolo, misurato):

- Cash Rate: 35 trade su 66 del gruppo
- ECB President-Designate Hernandez de Cos Speaks: 21 trade su 66 del gruppo
- RBA Press Conference: 8 trade su 66 del gruppo
- Official Cash Rate: 2 trade su 66 del gruppo

**Avvertenza che va con questi numeri**: il titolo piu' frequente copre da solo 35 dei 66 trade del gruppo (53%). Un numero cosi' concentrato dice «quel discorso», non «la news». Con N=66 e una manciata di eventi High, la differenza di WR/PF qui sopra non e' una regola applicabile: e' il motivo per cui il punto (1) — una fonte piu' lunga — serve al proprietario per decidere.


## Riproducibilita' e limiti di queste misure

Comando che rigenera **questo stesso documento** e la copia `.txt` (stessi numeri, perche' e' lo stesso codice):

```
python laboratorio/ricerca_strategie/a2_misure.py
```

Banco del calcolo (casi con numeri noti costruiti a mano: +100/-50/-50 => WR 33.33%, PF 1.00; profit 0 non vincente; `mfe_r` mancante; `non_calcolabile` escluso dal percorso; trappola `sl == None`):

```
python -m pytest laboratorio/ricerca_strategie/a2_misure_test.py -q
# esito al momento della consegna: 17 passed
```

### Cose che NON ho potuto misurare, e perche'

1. **`mfe_r` non e' nel file che dovrebbe contenerlo.** Misurato: null su 816/816, e anche `mfe_mae.sl` e `mfe_mae.rischio_prezzo` null su 816/816. Il valore l'ho calcolato io unendo il RAW. Se qualcuno legge `mfe_r` da `MFE_MAE_BASELINE_...json` ottiene 816 volte `None`.
2. **52 trade senza percorso, con TRE motivi diversi (ricalcolati sul file):** copertura M1 insufficiente **41**, durata zero **5**, nessuna candela restituita dalla sorgente **6**. Restano fuori da (b), (c) e (d)-percorso: non hanno MFE/MAE, quindi non hanno ne' percorso ne' mfe_r. Non li ho riempiti a stima.
2-bis. **Un trade dei 816 e' un ordine di PROVA, non un trade di strategia.** Misurato: `positionId 153008398887`, EURUSD BUY 0.01, `reason` = "prova invio ordini 2.2.178, chiusura subito dopo", aperto e chiuso in 34 secondi, profit -0.03. Sta dentro ogni numero di questo rapporto (base 816). Escludendolo i numeri non cambiano in modo percepibile (N=815, WR 37.18%, PF 0.635), ma tenerlo o toglierlo e' una decisione del proprietario, non mia: qui e' dichiarato, non nascosto.
3. **Altri 3 trade senza SL** tra i 764 'calcolato': senza SL non c'e' R, quindi niente mfe_r. Base del percorso: 761.
4. **L'ora UTC non e' verificabile dai due file.** Uso `utcfromtimestamp(timeOpen)` come da consegna; il broker puo' avere orario server diverso e il file MFE/MAE dichiara un solo offset per le candele (`utc_offset_seconds_applied_feed = 7200`), non per i trade.
5. **La fascia 21-24 UTC ha 41 trade su 43 senza percorso**: di quella fascia si conosce solo WR e PF, non il percorso. E' un buco di copertura, non un risultato.
6. **Niente news, niente spread, niente motivo d'ingresso**: non sono in nessuno dei due file, quindi nessuna misura li riguarda (vedi punto 3, livello iii).
7. **Il `mfe` e' in prezzo e viene dalla vita del trade filtrata sulle candele M1**: e' il MFE dichiarato dal file di baseline, non ricalcolato da me. Se quel calcolo ha un difetto, queste misure lo ereditano.
