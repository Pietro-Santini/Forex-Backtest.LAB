# Nuove Strategie / Pattern Non Sfruttati — 10 dicembre 2026

**Sorgenti esaminate (tutti file in laboratorio/ricerca_strategie/risultati/):**
- STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json — 816 trade (baseline congelata, SHA-256 c6dde759e0bfe78)
- MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json — 764 trade con MFE/MAE calcolati da candele M1 (SHA-256 a6430e872d96d34)
- Magazzino candele eed-8001 — ~2.000 barre M1 per asset (XAUUSD, XAGUSD, USDJPY, GBPUSD, EURUSD, US30, US500) coprenti 8-10 dic 2026
- A2_MISURE_BASELINE_816_2026-12-09.md — distribuzioni per asset/ora/giorno/direzione con walk-forward 50/50, 60/40, 70/30
- P0_2_SOGLIE_A2_PER_ASSET.md — soglia 20 pip non confrontabile cross-asset (0,1% ATR su BTCUSD vs 424% su USDJPY)

**Strategie già esistenti (NON proporre duplicati):**
- **Confluence C** (promossa A13): multi-TF M15 primario + M30/H1 conferma, sessione NY 13-21 UTC, bias EMA50/200, ingresso pullback EMA20 ±0.2×ATR14 + candela ripresa + sweep A1, stop swing 5 barre +0.3×ATR, RR2, BE 1R→0R, trailing 1.5R dist 1R, rischio 0.5%
- **Filtro A1+A2 Sweep**: liquidity sweep BSL/SSL obbligatorio prima di BOS/CHoCH; blocca BOS casuali senza hunt
- **Arbitro apertura (A2)**: filtri durevoli su sessione, SL minimo, RR minimo, confidenza, news, spread

---

## Pattern 1 — Filtro Mercoledì Nero (Calendar Avoidance)

### Logica
Il giorno mercoledì UTC mostra performance drasticamente peggiori di tutti gli altri giorni: WR 21.3%, PF 0.30 su N=188 trade. Lunedì è il migliore (WR 47.4%, PF 0.87, N=211). La differenza non è spiegabile da composizione asset/ora: mercoledì ha 188 trade distribuiti su tutti gli asset maggiori.

### Dati a supporto (da A2_MISURE_BASELINE_816_2026-12-09.md, sezione Giorno della settimana)

| giorno | N | WR | PF |
|---|---|---|---|
| lun | 211 | 47.4% | 0.87 |
| mar | 200 | 41.0% | 0.91 |
| mer | 188 | 21.3% | 0.30 |
| gio | 45 | 26.7% | 0.62 |
| ven | 165 | 40.6% | 0.54 |
| dom | 7 | 28.6% | 0.31 |

Walk-forward 50/50: escludere mercoledì porta verifica PF da 0.69 a 0.73 (N=386 vs 408).
Walk-forward 70/30: escludere mercoledì porta verifica PF da 0.73 a 0.80 (N=223 vs 245).

### Come si misurerebbe (Entry/Exit/SL/TP)
- Entry block: se datetime.utcfromtimestamp(timeOpen).weekday() == 2 (mercoledì) → NON_APRIRE
- Nessun cambio a SL/TP/Exit: è un filtro pre-ingresso, compatibile con qualsiasi strategia a valle
- Misurazione live: contatore mercoledi_bloccati + confronto PF con/senza filtro su finestra rolling 100 trade

### Perché non è catturato da Confluence C / Sweep A1+A2
- Confluence C usa sessione NY 13-21 UTC come filtro orario, ma non filtra per giorno della settimana
- Sweep A1+A2 è un filtro su struttura di mercato (sweep prima di BOS), ortogonale al calendario
- L'arbitro apertura (arbitro_apertura.py) ha contesto.sessione_ok ma nessun campo giorno_settimana_ok

---

## Pattern 2 — SL Normalizzato per Volatilità (ATR-Relative Stop Distance)

### Logica
La soglia fissa 20 pip (regola A2 attuale) vale dallo 0,1% dell'ATR M15 (BTCUSD) al 424% (USDJPY) — fattore 4000. Su XAUUSD (529 trade, 65% del campione) la distribuzione SL in pip è p25=27.8, mediana=73.1, p75=128.8: il 75% degli SL supera abbondantemente 20 pip. Il filtro SL < p25 in % prezzo (< 0,0971%) migliora PF da 0.63 a 0.68 (N=610), ma usa % prezzo grezza, non normalizzata per volatilità del momento.

### Dati a supporto
- P0_2_SOGLIE_A2_PER_ASSET.md: 20 pip = 2,7% ATR M15 su XAUUSD, 424% su USDJPY, 337% su EURUSD
- A2_MISURE_BASELINE_816_2026-12-09.md: XAUUSD SL in pip p25=27.8, mediana=73.1, p75=128.8
- Stesso report: scartare SL < p25 (% prezzo) → PF 0.68; scartare SL > p75 (% prezzo) → PF 0.60 (peggiora)

### Come si misurerebbe (Entry/Exit/SL/TP)
- Pre-trade: calcola ATR_M1(14) o ATR_M5(14) al momento del segnale
- Filtro entry: SL_distanza_pip / ATR_pip in [0.15, 0.40] (range da validare; p25-p75 su XAUUSD ≈ 28-129 pip, ATR M1 ~15-25 pip → ratio ~1.1-5.1; serve studio su dati storici)
- SL dinamico: se segnale valida ma SL fuori range → ATTENDI (aspetta pullback per SL più stretto / allarga SL per rientrare in range)
- Exit: invariato (gestito da strategia a valle: Confluence C usa swing + 0.3×ATR)

### Perché non è catturato da Confluence C / Sweep A1+A2
- Confluence C usa ATR per il trailing (1.5R dist 1R) e buffer stop (0.3×ATR), ma l'SL iniziale è fisso su swing degli ultimi 5 barre — non è validato contro ATR corrente
- Sweep A1+A2 non guarda ampiezza SL né volatilità
- apertura_live_coda.py ha DISTANZA_MIN_PIP_A2 = 20.0 hardcoded (con fallback su point), nessun riferimento ad ATR

---

## Pattern 3 — Early MAE Exit / Trailing Stop Immediato (Path-Dependent Risk Cut)

### Logica
Analisi del percorso (MFE/MAE) su 761 trade con dati M1: 51.5% dei perdenti (237/460) tocca 0.5R MFE prima di tornare e chiudere in perdita, 25.9% tocca 1R. Ma i perdenti con mfe_r ≤ 0.10 (partiti male subito) sono 58 (12.6%) contro solo 3 vincenti (1.0%). Chi parte subito contro (MAE > 0.1R nei primi minuti) ha probabilità di recupero bassissima.

### Dati a supporto (da A2_MISURE_BASELINE_816_2026-12-09.md, sezione (b)-(c))

| soglia | perdenti che l'hanno toccata | % sui perdenti |
|---|---|---|
| mfe_r ≥ 0.5 | 237 | 51.5% |
| mfe_r ≥ 1.0 | 119 | 25.9% |
| mfe_r ≥ 1.5 | 71 | 15.4% |

| soglia | perdenti catturati | % perdenti | VINCENTI catturati (costo filtro) | % vincenti |
|---|---|---|---|---|
| mfe_r ≤ 0.05 | 28 | 6.1% | 0 | 0.0% |
| mfe_r ≤ 0.10 | 58 | 12.6% | 3 | 1.0% |
| mfe_r ≤ 0.20 | 118 | 25.7% | 3 | 1.0% |

Mediana mfe_r: perdenti 0.527, vincenti 1.493 — separazione netta.

### Come si misurerebbe (Entry/Exit/SL/TP)
- Entry: invariato (usa strategia base)
- Durante trade (nuova regola): se MAE_r > 0.15 entro i primi 5-10 minuti (o prime 3-5 barre M1) → CHIUDI SUBITO (exit early cut)
  - Soglia 0.15R: cattura ~15-20% dei perdenti, costo <2% vincenti (da validare su OOS)
  - Finestra temporale: primi 300-600 secondi (evita taglio su rumore iniziale spread)
- SL/TP: SL iniziale invariato; questa regola anticipa l'uscita rispetto allo SL
- Misurazione live: early_cut_triggered, early_cut_saved_R, early_cut_false_positive (vincenti tagliati)

### Perché non è catturato da Confluence C / Sweep A1+A2
- Confluence C ha BE a 1R (sposta SL a breakeven) e trailing a 1.5R, ma entrambe si attivano DOPO che il trade va a favore — non proteggono da MAE immediato
- Sweep A1+A2 valida l'ingresso (sweep prima di BOS), non la gestione del trade aperto
- Nessun modulo esistente monitora MAE_r in tempo reale né ha regole di taglio precoce per MAE eccessivo immediato

---

## Pattern 4 — Finestra Oro London Open 06-10 UTC (Asset-Specific Session Window)

### Logica
La mappa asset×fascia oraria (2h bins, N≥30) mostra che XAUUSD 06-10 UTC è l'unica finestra con PF > 1.0 e N significativo: 06-08 (N=52, WR 59.6%, PF 1.42), 08-10 (N=42, WR 57.1%, PF 2.08). Al contrario, 10-18 UTC è disastrosa (PF 0.20-0.50). Confluence C usa 13-21 UTC (NY) — manca completamente la finestra migliore (06-10 London).

### Dati a supporto (da A2_MISURE_BASELINE_816_2026-12-09.md, tabella P1-2)

| asset | fascia UTC | N | WR | PF |
|---|---|---|---|---|
| XAUUSD | 08-10 | 42 | 57.1% | 2.08 |
| XAUUSD | 06-08 | 52 | 59.6% | 1.42 |
| XAUUSD | 02-04 | 66 | 42.4% | 1.02 |
| XAUUSD | 14-16 | 31 | 38.7% | 0.50 |
| XAUUSD | 16-18 | 32 | 18.8% | 0.29 |
| XAUUSD | 10-12 | 37 | 18.9% | 0.20 |
| XAUUSD | 00-02 | 110 | 22.7% | 0.13 |

XAUUSD = 529/816 trade (65%). La fascia 06-10 UTC ha 94 trade combinati, WR ~58%, PF ~1.7 medio.

### Come si misurerebbe (Entry/Exit/SL/TP)
- Entry filter: se symbol == XAUUSD E ora_UTC in [06, 10) → BOOST CONFIDENZA (es. abbassa soglia confidenza, permette size pieno)
- Entry block inverso: se symbol == XAUUSD E ora_UTC in [10, 18) → ATTENDI / SIZE RIDOTTO (PF 0.20-0.50)
- Exit/SL/TP: invariati (gestiti da Confluence C)
- Misurazione live: contatori per fascia, PF rolling per fascia, confronto vs baseline 13-21 UTC

### Perché non è catturato da Confluence C / Sweep A1+A2
- Confluence C hardcoda sessione NY 13-21 UTC come finestra apri — non ha parametro per asset-specific session windows
- Sweep A1+A2 è asset-agnostico (cerca sweep su qualsiasi asset/TF)
- L'arbitro apertura ha contesto.sessione_ok booleano, non mappa asset → fasce_orarie_ok

---

## Pattern 5 — Filtro Size Anomala (Position Size vs Asset Volatility)

### Logica
I trade con lotto ≤ p25 (0.02) hanno WR 27.0%, PF 0.53 (N=512 rimasti dopo filtro) — drasticamente peggio della baseline. I trade lotto > p75 (0.13) hanno WR 38.6% ma PF 0.59 (peggiora). La zona buona è lotto 0.02-0.13. Ma nessuna strategia normalizza il size per volatilità asset: 0.10 lotto su XAUUSD (pip value ~) ≠ 0.10 su EURUSD (pip value ~).

### Dati a supporto (da A2_MISURE_BASELINE_816_2026-12-09.md, sezione Volume (lotto))

| filtro | N rimasti | WR dopo | PF dopo |
|---|---|---|---|
| scarta lotti ≤ p25 (0.0200) | 512 | 27.0% | 0.53 |
| scarta lotti ≤ mediana (0.0400) | 396 | 29.5% | 0.64 |
| scarta lotti > p75 (0.1300) | 622 | 38.6% | 0.59 |
| scarta lotti > p90 (0.2600) | 735 | 38.1% | 0.66 |

Cross-asset: XAUUSD (529 trade) ha volumi medi più alti (mediana 0.04, p75 0.13) vs EURUSD (28 trade, volumi bassi). Il size non è normalizzato per rischio in valuta né per ATR.

### Come si misurerebbe (Entry/Exit/SL/TP)
- Pre-trade: calcola rischio_valuta = lotto × SL_pip × pip_value_asset
- Filtro: rischio_valuta in [min_risk, max_risk] dove min/max sono percentili storici (es. p25-p75 del rischio valuta, non del lotto)
- Alternativa: lotto × ATR_pip_asset in [range_normalizzato] (size proporzionale a volatilità)
- Entry: se fuori range → ATTENDI (riduci/aumenta size per rientrare)
- Exit/SL/TP: invariati

### Perché non è catturato da Confluence C / Sweep A1+A2
- Confluence C usa rischio fisso 0.5% del conto ma non valida che il lotto risultante cada in un range sano storicamente — accetta qualsiasi size che il calcolo 0.5% produca
- Sweep A1+A2 ignora completamente il position sizing
- sizing_rischio.py calcola il lotto da % rischio + SL, ma non ha guardie su size anomalo per quell'asset/volatilità

---

## Tabella Sintetica: Pattern vs Strategie Esistenti

| Pattern | Confluence C | Sweep A1+A2 | Arbitro A2 | Nuovo modulo necessario |
|---|---|---|---|---|
| 1. Mercoledì Nero | NO (solo ora, non giorno) | NO (struttura) | NO (solo sessione_ok) | filtro_calendario.py |
| 2. SL/ATR Normalizzato | PARZIALE (ATR solo trailing/buffer) | NO | NO (20 pip fisso) | guardia_sl_atr.py |
| 3. Early MAE Cut | NO (BE/trailing solo post-profit) | NO | NO | gestione_early_mae.py |
| 4. XAUUSD 06-10 UTC | NO (hardcoda 13-21 NY) | NO | NO (booleano sessione) | finestre_asset_specifiche.py |
| 5. Size/Vol | PARZIALE (0.5% fisso, no validazione) | NO | NO | validazione_size.py |

---

## Prossimi Passi Misurabili (per il proprietario)

1. Mercoledì Nero: aggiungere giorno_settimana != 2 in arbitro_apertura.py → test shadow 100 trade → se PF migliora, promuovere
2. SL/ATR: calcolare ATR_M5(14) al segnale in apertura_live_coda.py → validare range [0.2, 0.5] × ATR per SL distanza → sostituire DISTANZA_MIN_PIP_A2
3. Early MAE: aggiungere monitor MAE_r nei primi 5 min in controllo_posizioni_live.py → loggare early_cut candidati → misurare falsi positivi su 50 trade
4. XAUUSD 06-10: estendere contesto.sessione_ok a mappa asset → [fasce_ok] → testare Confluence C su 06-10 vs 13-21 su dati storici M15 (se disponibili)
5. Size/Vol: in sizing_rischio.py aggiungere rischio_valuta_target = 0.5% × equity MA lotto_finale = clamp(lotto_calcolato, lotto_min_atr, lotto_max_atr) dove min/max derivano da percentile storici per asset

---

## Limiti Dichiarati

- Campione: 816 trade = 12 giorni, 1 broker (MetaQuotes demo), 5 asset. Non è robustezza statistica — è mappa per ipotesi da validare su dati lunghi (anni, multi-broker)
- Mercoledì: con N=188 su 9 giorni = ~21 trade/mercoledì. Potrebbe essere cluster di pochi giorni sfortunati. Serve dataset 1+ anno.
- SL/ATR: ATR M1/M5 su 2.000 barre (33h) è rumore. Serve storia ≥ 30 giorni per ATR stabile.
- Early MAE: MFE/MAE da candele M1 (non tick) — granularità insufficiente per primi 5 minuti precisi.
- XAUUSD 06-10: N=94 su 12 giorni. Walk-forward su questo report mostra instabilità (PF 1.23 in taratura → 0.68 in verifica 50/50 per fascia 06-17).
- Size: manca pip_value per asset nel magazzino; serve mappa asset → pip_value_valuta_conto.

---

## File di Riferimento per Implementazione

| Pattern | File da modificare/creare | Funzione chiave |
|---|---|---|
| 1. Mercoledì | laboratorio/ricerca_strategie/arbitro_apertura.py | arbitra_apertura() → aggiungi contesto.giorno_ok |
| 2. SL/ATR | laboratorio/ricerca_strategie/apertura_live_coda.py | DISTANZA_MIN_PIP_A2 → DISTANZA_MIN_ATR_RATIO + calcolo ATR |
| 3. Early MAE | laboratorio/ricerca_strategie/controllo_posizioni_live.py | nuovo check_early_mae_cut() |
| 4. Asset-Session | laboratorio/ricerca_strategie/arbitro_apertura.py | contesto.sessione_ok → contesto.finestre_ok[asset] |
| 5. Size/Vol | laboratorio/ricerca_strategie/sizing_rischio.py | calcola_lotto() → aggiungi valida_size_per_asset() |

---

*Generato da analisi su baseline congelata 2026-12-09. Nessuna ottimizzazione sui dati: tutti i numeri sono misurazioni, non scelte. Ogni pattern richiede validazione OOS su dati indipendenti prima di uso reale.*
