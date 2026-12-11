# Perché XAUUSD perde — indagine misurata, 11 dicembre 2026

Mandato di CC (MSG-0290): «indaga la causa della perdita XAUUSD (SL 70% dei trade, WR
32-34%): guarda size SL (troppo stretto?), orari di ingresso specifici, volatilità,
pattern/strategia che lo apre di più. Misura prima di proporre fix.»

**Fonti (sola lettura, niente ordini, niente ponte):**
- `STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json` — 816 trade reali MetaQuotes, con `sl`, `tp`,
  `timeOpen`, `profit`. **Non ha l'attribuzione della formazione.**
- `MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json` — 764 calcolati, MFE/MAE in prezzo dalle
  candele M1; `sl` interno nullo, quindi R ricalcolato unendo il RAW sul `positionId`.
- `ML_POST_TRADE.json` — 104 posizioni chiuse, **con** formazione e sessione.
- `PARAMETRI_STRATEGIA.json`, `REGISTRO_TRADE_LIVE.json` — per lo stato del motore di
  apprendimento.

## 1. La perdita live è concentrata in DUE formazioni

XAUUSD, 53 trade chiusi (totale -566,09 EUR):

| Formazione | n | P&L | Expectancy | WR |
|---|---|---|---|---|
| `premium_discount` | 18 | **-399,74** | **-22,21** | 33,3% |
| `choch_mss` | 18 | **-292,86** | **-16,27** | **11,1%** |
| `rejection_wick` | 7 | -3,78 | -0,54 | 28,6% |
| `order_block` | 6 | +108,96 | +18,16 | 50,0% |
| `equal_highs` | 2 | +6,85 | +3,42 | 50,0% |
| `poc_vah_val` | 1 | +11,35 | +11,35 | 100% |
| `sweep_liquidita` | 1 | +3,13 | +3,13 | 100% |

Le due formazioni perdenti fanno **-692,60 EUR** sul totale **-566,09**: tutto il resto è in
utile e compensa. **Il problema XAUUSD è `choch_mss` + `premium_discount`**, non la sessione
(già misurato in `MISURA_XAUUSD_TOKYO_2026-12-11.md`).

## 2. Il quartile con gli stop più stretti è il peggiore (storico 816)

Quartili per distanza assoluta `|entry - sl|` (prezzo; 1,00 di XAUUSD ≈ 1 pip):

| Quartile | SL (prezzo) | n | P&L | Expectancy | WR | PF |
|---|---|---|---|---|---|---|
| **Q1 stretti** | 0,16–2,77 | 131 | -1955,04 | **-14,92** | **19,1%** | 0,37 |
| Q2 | 2,78–7,31 | 131 | -837,39 | -6,39 | 27,5% | 0,67 |
| Q3 | 7,31–12,83 | 131 | -980,31 | -7,48 | 42,0% | 0,51 |
| Q4 larghi | 12,86–31,40 | 133 | -1309,36 | -9,84 | 45,9% | 0,39 |

Mediana dello stop: **7,31 di prezzo (0,196%)**; p10 **1,15 (0,031%)**. Il WR 19,1% di Q1
contro il 37,1% della base è statisticamente solido: **p(X≤25 su 131 | 37,1%) = 5,8·10⁻⁶**.
Attenzione: **allargare lo stop non salva** — Q4 ha WR 45,9% ma expectancy -9,84, perché il
rapporto vincita/perdita scende (Q1 1,48, Q4 0,46). Il problema è il *rapporto* fra stop e
target nelle configurazioni attuali, non solo la larghezza.

## 3. Un quarto dei perdenti è andato PRIMA in utile di +1R

Su 486 trade XAUUSD misurabili col MFE:

- **77 perdenti su 301 (25,6%)** hanno toccato **≥ +1R a favore** prima di chiudere in perdita;
- 18 (6,0%) hanno toccato **≥ +2R**;
- solo 5 vincenti hanno sofferto ≥ 1R contro.

**Effetto misurato di uno stop a break-even quando il prezzo tocca +1R** (in-sample, spread
non modellato, si assume uscita in pari):

| Regola | P&L | Expectancy | PF |
|---|---|---|---|
| com'è | -5460,75 | -10,32 | 0,46 |
| **BE a +1R** | **-3053,24** | **-5,77** | 0,61 |

Differenza: **+2407,51 EUR**. La regola esiste già nel progetto
(`break_even_trailing.py`, con i suoi test): la misura dice che applicarla **cambierebbe il
risultato**. Da verificare fuori campione.

## 4. Due ore di ingresso sono un disastro, non una sessione

XAUUSD, ora di apertura UTC (estratto; tabella completa nei dati):

| Ora | n | P&L | Expectancy | WR | p(X≤k \| 37,1%) |
|---|---|---|---|---|---|
| **00** | 60 | -1820,36 | **-30,34** | **6,7%** (4/60) | 5,4·10⁻⁸ |
| 01 | 50 | -570,90 | -11,42 | 42,0% | — |
| 02 | 38 | +154,03 | +4,05 | 50,0% | — |
| **04** | 57 | -1129,20 | **-19,81** | **14,0%** (8/57) | 1,1·10⁻⁴ |
| 06 | 33 | +486,93 | +14,76 | 72,7% | — |
| 08 | 37 | +340,96 | +9,22 | 59,5% | — |
| 10 | 25 | -578,84 | -23,15 | 12,0% | — |
| 13 | 16 | +210,56 | +13,16 | 93,8% | — |
| 15–18 | 52 | -1129,75 | -21,73 | 25,0% | — |

Le ore **00 e 04** insieme: 117 trade, WR 10,3%, p = 4,4·10⁻¹¹. Le sette ore peggiori
(00/04/10/15/16/17/18) fanno **-4658,15 EUR su -5460,75 (85% della perdita) con il 40% dei
trade** (p = 1,1·10⁻¹⁰). Il numero sopravvive alla correzione per confronti multipli (×24):
non è un'ora scelta a posteriori.

## 5. Durata: XAUUSD si chiude in 22 minuti, gli altri in ore

| Asset | n | mediana | p90 |
|---|---|---|---|
| **XAUUSD** | 524 | **21,9 min** | 159 min |
| XAGUSD | 150 | 64,4 min | 399 min |
| USDJPY | 61 | 294,6 min | 1657 min |
| EURUSD | 28 | 155,6 min | 2861 min |
| GBPUSD | 48 | 274,2 min | 1152 min |

XAUUSD viene trattato come scalping a brevissimo termine, con stop stretti e in ore di
liquidità sottile: è la stessa cosa vista dai tre lati (stop, ora, durata).

## 6. Perché il parametro `choch_mss::XAUUSD attiva=False` non c'è

`PARAMETRI_STRATEGIA.json` è **vuoto** (`{"schema":..., "parametri": {}}`). L'esecutore
(`esecutore_demo_live.py` riga 1699) **rispetta** `attiva: false`, ma nessuno lo ha scritto.
Eseguendo il motore di apprendimento **senza scrivere** (`costruisci_report`, sola lettura):

- 20 gruppi analizzati, **0 parametri generati**;
- **nessun gruppo raggiunge la soglia `SOGLIA_CAMPIONE = 30`**: il massimo è 18
  (`choch_mss|XAUUSD` R -0,73, `premium_discount|XAUUSD` R -0,49);
- il conteggio «collegate al segnale: 0» del report è un'etichetta fuorviante ma innocua: le
  104 posizioni hanno già la formazione dentro `ML_POST_TRADE.json`, quindi il registro non
  viene aperto e l'attribuzione per ticket non viene contata (verificata a parte: **104/104
  attribuibili**).

Quindi il parametro A14 non è "da attivare": **non esiste**, perché servono 30 trade per
gruppo e ce ne sono 18. La componente storica del monitor invece usa 20 trade **per
formazione su tutti gli asset**, e con quella soglia `choch_mss` (42) e `premium_discount`
(20) erano già bloccati (fix del turno precedente, commit c81fba2).

## 7. Cosa NON è la causa

- **La sessione**: già misurato, Tokyo non è la peggiore (New York -12,50 e Sydney -18,83
  nello storico; Tokyo -1,83 nel live). Il filtro orario da solo lascia l'expectancy negativa.
- **La classificazione delle sessioni**: coerente con l'ora UTC su tutti i 104 trade live.
- **Lo stop semplicemente largo/stretto**: allargarlo porta il WR al 45,9% ma l'expectancy
  resta -9,84; il problema è il rapporto stop/target, non la misura dello stop.

## 8. Ipotesi di correzione con l'effetto misurato (da validare fuori campione)

Tutte **in-sample** su 816/104, quindi da confermare prima di dire che funzionano:

| Ipotesi | P&L residuo | Expectancy | PF |
|---|---|---|---|
| base | -5460,75 | -10,32 | 0,46 |
| BE a +1R | -3053,24 | -5,77 | 0,61 |
| non aprire alle ore 00/04 | -2511,19 | -6,10 | 0,64 |
| **BE a +1R + niente ore 00/04** | **-1325,70** | **-3,22** | **0,77** |

**Nessuna ipotesi porta l'expectancy sopra zero.** La combinazione migliore resta negativa:
il vantaggio che manca è nella **strategia di ingresso**, non nella gestione dell'uscita.
Da qui la proposta (per CC, che decide il metodo):
1. **gate misurato per formazione+asset** nel monitor: con R medio ≤ 0 su un campione
   dichiarato la formazione non apre più su quell'asset. Oggi la soglia del motore (30) non
   scatta; la componente storica (20, per formazione) sì. Va scelta UNA soglia e dichiarata.
2. **BE a +1R**: la regola esiste già; misurarne l'effetto fuori campione prima di attivarla.
3. **filtro orario 00/04 per XAUUSD**: effetto grande e statisticamente solido, ma in-sample;
   da validare su un periodo tenuto da parte.

Nessuna di queste è stata implementata in questo turno.
