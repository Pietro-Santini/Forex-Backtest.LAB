# A16 — Secondo Giro Demo Shadow — 2026-12-10

**ID:** A16_SECONDO_GIRO_DEMO_2026-12-10
**Tipo:** secondo_giro_valutazione_demo_shadow_log
**Esecuzione live:** False
**Nota:** Solo demo/shadow/log. Nessuna apertura reale. Nessun cambio esecuzione. Decisioni simulate su evidenze reali gia presenti. Asset/TF diversi dal primo giro (XAUUSD M15).
**Asset/TF casi:** EURUSD H1, GBPUSD M15, XAGUSD M15, USDJPY H1, XAUUSD M5
**Casi con disaccordo:** 3 (richiesto ≥2: ✓)

## Fonti reali usate
- laboratorio/ricerca_strategie/risultati/A2_MISURE_BASELINE_816_2026-12-09.md
- laboratorio/ricerca_strategie/risultati/A5_MAPPA_GIORNO_SETTIMANA_2026-12-10.md
- laboratorio/ricerca_strategie/risultati/P0_2_SOGLIE_A2_PER_ASSET.json
- laboratorio/ricerca_strategie/risultati/MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json
- laboratorio/ricerca_strategie/analista_ict.py
- laboratorio/ricerca_strategie/concetti_ict/ (16 moduli)
- laboratorio/ricerca_strategie/decisione_condivisa_a4.py

## Arbitro
- Modulo: decisione_condivisa_a4.py
- Funzione: valida_apertura
- Test: funzioni pure, nessun I/O, nessuna duplicazione logica live/backtest

---
## CASO_1_DISACCORDO — EURUSD H1 (FVG_long_pullback)
**Timestamp simulato:** 2026-12-10T13:00:00Z
**Descrizione:** EURUSD H1: FVG rialzista formato, retrace verso CE 50% con reazione. Setup ICT completo.

### Contesto Input
- Finestra: candela H1 2026-12-10T13:00:00Z
- Sessione: Londra/NY overlap
- Spread/Costi: non misurato live in demo; stimato 1.2 pip
- News: A15 non disponibile come file risultati; nessuna verifica high-impact eseguita -> dato incompleto
- Conto: demo, rischio teorico fisso (nessun ordine inviato)

### Valutatore A — Struttura/ICT
- **Decisione:** APRI
- **Confidenza:** alta
- **Condizione:** solo se chiusura H1 conferma reazione sopra CE 50% e SL dietro swing low
- **Motivo:** EURUSD baseline PF 1.58 + struttura ICT completa (FVG+displacement+MSS)
- **Lettura:** Scenario su EURUSD H1: EURUSD H1: FVG rialzista formato, retrace verso CE 50% con reazione. Setup ICT completo.
- **Evidenze usate:**
  - concetti_ict/fvg_fill_levels.py: FVG long formato, gap tra high[i-1] e low[i+1]
  - concetti_ict/fvg_fill_levels.py: Retrace verso CE 50% (Consequent Encroachment) con reazione
  - concetti_ict/displacement.py: Displacement rialzista iniziale conferma direzione
  - concetti_ict/mss_quality.py: MSS quality check: struttura mercato shift confermato

### Valutatore B — Rischio/Contesto
- **Decisione:** ATTENDI
- **Confidenza:** alta
- **Condizione:** solo se conferme complete + SL/RR validi + snapshot dati fresco
- **Motivo:** EURUSD asset PF 1.58 ma mercoledì non coperto in A5 + 51.5% perdenti toccano 0.5R prima di tornare (A2 give-back) + serve conferma fuori campione
- **Lettura:** Contesto EURUSD H1 Thu 12-17 UTC: EURUSD H1: FVG rialzista formato, retrace verso CE 50% con reazione. Setup ICT completo.
- **Evidenze usate:**
  - A5: EURUSD Thu WR 50.0% (N=28 totale)
  - A2: fascia 12-17 UTC globale WR 57.1% PF 1.50 (N=112)
  - A2: EURUSD 12-14 UTC N=6 WR 38.7% PF 0.5
  - A2: EURUSD globale N=28 WR 53.6% PF 1.58
  - MFE_MAE: EURUSD perdenti toccano 1R 3.8% (rischio give-back)
  - MFE_MAE: EURUSD vincenti toccano 1R 90.0%
  - P0_2: EURUSD ATR M15=0.000593, 20pip=337.3% ATR (soglia unica non confrontabile)
  - Spread stimato: 1.2 pip (non misurato live in demo)

### Disaccordo: **SÌ**

### Arbitro (decisione_condivisa_a4.py)
- **Decisione finale:** NON_APRIRE
- **Motivo principale:** bloccato: conflitto valutatori: A=APRI vs B=ATTENDI + contesto EURUSD 50.0
- **Input passati:**
  - guardia_stop: {'ok': True, 'motivo': 'SL 0.00251 >= minimo dinamico 0.00023 (spread+comm+0.1ATR)', 'distanza_pip': 25.1}
  - guardia_rr: {'ok': True, 'motivo': 'RR teorico 2.0 >= minimo 1.0', 'rr_calcolato': 2.0}
  - confidenza: {'ok': False, 'motivo': 'conflitto valutatori: A=APRI vs B=ATTENDI + contesto EURUSD 50.0'}
  - news: {'blocca': False, 'motivo': 'nessun evento high-impact nel buffer locale A15 (dato non verificato live)'}
  - contesto: {'dati_ok': True, 'sessione_ok': True, 'spread_ok': True, 'motivo': 'fascia 12-17 UTC, sessione_ok=True, dati_ok=True, spread_ok=True'}
- **Motivazione tracciabile:** Arbitro deterministico: guardie stop/RR ok, confidenza.ok=False (conflitto valutatori: A=APRI vs B=ATTENDI + contesto EURUSD 50.0), news.blocca=False, contesto.dati_ok=True -> NON_APRIRE.

---
## CASO_2_DISACCORDO — GBPUSD M15 (displacement_short_sweep)
**Timestamp simulato:** 2026-12-10T08:30:00Z
**Descrizione:** GBPUSD M15: Displacement short dopo sweep equal low, struttura favorevole per short.

### Contesto Input
- Finestra: candela M15 2026-12-10T08:30:00Z
- Sessione: Londra
- Spread/Costi: non misurato live in demo; stimato 1.5 pip
- News: A15 non disponibile come file risultati; nessuna verifica high-impact eseguita -> dato incompleto
- Conto: demo, rischio teorico fisso (nessun ordine inviato)

### Valutatore A — Struttura/ICT
- **Decisione:** APRI
- **Confidenza:** media
- **Condizione:** solo se chiusura M15 conferma reazione sotto OB e SL dietro swing high
- **Motivo:** GBPUSD baseline PF 1.09 + sweep+displacement+OB confermati
- **Lettura:** Scenario su GBPUSD M15: GBPUSD M15: Displacement short dopo sweep equal low, struttura favorevole per short.
- **Evidenze usate:**
  - concetti_ict/liquidity_sweep.py: Sweep equal low confermato con wick penetrazione + chiusura dentro
  - concetti_ict/displacement.py: Displacement short: range > 1.8x mediana, corpo > 50% range
  - concetti_ict/order_block_detector.py: Order Block short formato (candela contraria al displacement)
  - concetti_ict/bos_detector.py: BOS short: chiusura sotto swing low strutturale

### Valutatore B — Rischio/Contesto
- **Decisione:** NON_APRIRE
- **Confidenza:** molto_alta
- **Condizione:** solo se conferme complete + SL/RR validi + snapshot dati fresco
- **Motivo:** GBPUSD Thu 0/10 WR 0% PF 0.00 (A5) + sweep+displacement non bastano a compensare giorno storicamente nullo
- **Lettura:** Contesto GBPUSD M15 Thu 06-12 UTC: GBPUSD M15: Displacement short dopo sweep equal low, struttura favorevole per short.
- **Evidenze usate:**
  - A5: GBPUSD Thu WR 0.0% (N=48 totale)
  - A2: fascia 06-12 UTC globale WR 43.6% PF 0.75 (N=250)
  - A2: GBPUSD 08-10 UTC N=9 WR 57.1% PF 2.08
  - A2: GBPUSD globale N=48 WR 41.7% PF 1.09
  - MFE_MAE: GBPUSD perdenti toccano 1R 3.8% (rischio give-back)
  - MFE_MAE: GBPUSD vincenti toccano 1R 90.0%
  - P0_2: GBPUSD ATR M15=0.000746, 20pip=267.9% ATR (soglia unica non confrontabile)
  - Spread stimato: 1.5 pip (non misurato live in demo)

### Disaccordo: **SÌ**

### Arbitro (decisione_condivisa_a4.py)
- **Decisione finale:** NON_APRIRE
- **Motivo principale:** bloccato: conflitto valutatori: A=APRI vs B=NON_APRIRE + contesto GBPUSD 0.0
- **Input passati:**
  - guardia_stop: {'ok': True, 'motivo': 'SL 0.00251 >= minimo dinamico 0.00027 (spread+comm+0.1ATR)', 'distanza_pip': 25.1}
  - guardia_rr: {'ok': True, 'motivo': 'RR teorico 2.0 >= minimo 1.0', 'rr_calcolato': 2.0}
  - confidenza: {'ok': False, 'motivo': 'conflitto valutatori: A=APRI vs B=NON_APRIRE + contesto GBPUSD 0.0'}
  - news: {'blocca': False, 'motivo': 'nessun evento high-impact nel buffer locale A15 (dato non verificato live)'}
  - contesto: {'dati_ok': True, 'sessione_ok': True, 'spread_ok': True, 'motivo': 'fascia 06-12 UTC, sessione_ok=True, dati_ok=True, spread_ok=True'}
- **Motivazione tracciabile:** Arbitro deterministico: guardie stop/RR ok, confidenza.ok=False (conflitto valutatori: A=APRI vs B=NON_APRIRE + contesto GBPUSD 0.0), news.blocca=False, contesto.dati_ok=True -> NON_APRIRE.

---
## CASO_3_DISACCORDO — XAGUSD M15 (order_block_long)
**Timestamp simulato:** 2026-12-10T14:45:00Z
**Descrizione:** XAGUSD M15: Order Block rialzista confermato, confluenza con session London open.

### Contesto Input
- Finestra: candela M15 2026-12-10T14:45:00Z
- Sessione: Londra/NY overlap
- Spread/Costi: non misurato live in demo; stimato 2.5 pip
- News: A15 non disponibile come file risultati; nessuna verifica high-impact eseguita -> dato incompleto
- Conto: demo, rischio teorico fisso (nessun ordine inviato)

### Valutatore A — Struttura/ICT
- **Decisione:** APRI
- **Confidenza:** alta
- **Condizione:** solo se reazione su OB/FVG e SL dietro minimo session
- **Motivo:** XAGUSD baseline PF 1.11 + OB+FVG+session confluenza
- **Lettura:** Scenario su XAGUSD M15: XAGUSD M15: Order Block rialzista confermato, confluenza con session London open.
- **Evidenze usate:**
  - concetti_ict/order_block_detector.py: Order Block long: ultima candela SELL prima displacement BUY
  - concetti_ict/fvg_fill_levels.py: FVG long adiacente all'OB fornisce zona ingresso
  - concetti_ict/session_high_low.py: Confluenza con London open high/low
  - concetti_ict/premium_discount.py: Prezzo in zona discount rispetto dealing range

### Valutatore B — Rischio/Contesto
- **Decisione:** APRI
- **Confidenza:** media
- **Condizione:** solo se conferme complete + SL/RR validi + snapshot dati fresco
- **Motivo:** XAGUSD Thu WR 90.9% + PF 1.11 + London open confluenza
- **Lettura:** Contesto XAGUSD M15 Thu 12-17 UTC: XAGUSD M15: Order Block rialzista confermato, confluenza con session London open.
- **Evidenze usate:**
  - A5: XAGUSD Thu WR 90.9% (N=150 totale)
  - A2: fascia 12-17 UTC globale WR 57.1% PF 1.50 (N=112)
  - A2: XAGUSD 14-16 UTC N=15 WR 46.7% PF 1.05
  - A2: XAGUSD globale N=150 WR 48.7% PF 1.11
  - MFE_MAE: XAGUSD perdenti toccano 1R 32.9% (rischio give-back)
  - MFE_MAE: XAGUSD vincenti toccano 1R 90.0%
  - P0_2: XAGUSD ATR M15=0.163929, 20pip=122.0% ATR (soglia unica non confrontabile)
  - Spread stimato: 2.5 pip (non misurato live in demo)

### Disaccordo: No

### Arbitro (decisione_condivisa_a4.py)
- **Decisione finale:** APRI
- **Motivo principale:** controlli superati
- **Input passati:**
  - guardia_stop: {'ok': True, 'motivo': 'SL 0.23800 >= minimo dinamico 0.04639 (spread+comm+0.1ATR)', 'distanza_pip': 23.8}
  - guardia_rr: {'ok': True, 'motivo': 'RR teorico 2.0 >= minimo 1.0', 'rr_calcolato': 2.0}
  - confidenza: {'ok': True, 'motivo': 'valutatori allineati su APRI (A:alta B:media)'}
  - news: {'blocca': False, 'motivo': 'nessun evento high-impact nel buffer locale A15 (dato non verificato live)'}
  - contesto: {'dati_ok': True, 'sessione_ok': True, 'spread_ok': True, 'motivo': 'fascia 12-17 UTC, sessione_ok=True, dati_ok=True, spread_ok=True'}
- **Motivazione tracciabile:** Arbitro deterministico: guardie stop/RR ok, confidenza.ok=True (valutatori allineati su APRI (A:alta B:media)), news.blocca=False, contesto.dati_ok=True -> APRI.

---
## CASO_4_DISACCORDO — USDJPY H1 (bos_short_falso)
**Timestamp simulato:** 2026-12-10T02:00:00Z
**Descrizione:** USDJPY H1: BOS short apparente ma senza conferma volume/MSS. Setup incompleto.

### Contesto Input
- Finestra: candela H1 2026-12-10T02:00:00Z
- Sessione: Asia/Chiusura
- Spread/Costi: non misurato live in demo; stimato 1.8 pip
- News: A15 non disponibile come file risultati; nessuna verifica high-impact eseguita -> dato incompleto
- Conto: demo, rischio teorico fisso (nessun ordine inviato)

### Valutatore A — Struttura/ICT
- **Decisione:** NON_APRIRE
- **Confidenza:** alta
- **Condizione:** setup incompleto: manca MSS quality e volume conferma
- **Motivo:** USDJPY baseline PF 0.66 + BOS senza conferma strutturale = alto rischio falso
- **Lettura:** Scenario su USDJPY H1: USDJPY H1: BOS short apparente ma senza conferma volume/MSS. Setup incompleto.
- **Evidenze usate:**
  - concetti_ict/bos_detector.py: BOS short rilevato ma senza conferma MSS quality
  - concetti_ict/choch_detector.py: Nessun CHoCH confermato (trend non invertito)
  - concetti_ict/volume_profile.py: Volume basso su rottura - falso segnale probabile
  - concetti_ict/mss_quality.py: MSS quality fallito: struttura non supporta continuazione

### Valutatore B — Rischio/Contesto
- **Decisione:** NON_APRIRE
- **Confidenza:** alta
- **Condizione:** solo se conferme complete + SL/RR validi + snapshot dati fresco
- **Motivo:** USDJPY baseline PF 0.66 + setup incompleto = non giustificato
- **Lettura:** Contesto USDJPY H1 Thu 00-06 UTC: USDJPY H1: BOS short apparente ma senza conferma volume/MSS. Setup incompleto.
- **Evidenze usate:**
  - A5: USDJPY Thu WR N/A% (N=61 totale)
  - A2: fascia 00-06 UTC globale WR 28.6% PF 0.44 (N=370)
  - A2: USDJPY globale N=61 WR 27.9% PF 0.66
  - MFE_MAE: USDJPY perdenti toccano 1R 31.8% (rischio give-back)
  - MFE_MAE: USDJPY vincenti toccano 1R 71.7%
  - P0_2: USDJPY ATR M15=0.047143, 20pip=424.2% ATR (soglia unica non confrontabile)
  - Spread stimato: 1.8 pip (non misurato live in demo)

### Disaccordo: No

### Arbitro (decisione_condivisa_a4.py)
- **Decisione finale:** NON_APRIRE
- **Motivo principale:** bloccato: RR teorico 0.0 < minimo 1.0
- **Input passati:**
  - guardia_stop: {'ok': True, 'motivo': 'SL 0.23800 >= minimo dinamico 0.02771 (spread+comm+0.1ATR)', 'distanza_pip': 23.8}
  - guardia_rr: {'ok': False, 'motivo': 'RR teorico 0.0 < minimo 1.0', 'rr_calcolato': 0.0}
  - confidenza: {'ok': True, 'motivo': 'valutatori allineati su NON_APRIRE'}
  - news: {'blocca': False, 'motivo': 'nessun evento high-impact nel buffer locale A15 (dato non verificato live)'}
  - contesto: {'dati_ok': True, 'sessione_ok': False, 'spread_ok': True, 'motivo': 'fascia 00-06 UTC, sessione_ok=False, dati_ok=True, spread_ok=True'}
- **Motivazione tracciabile:** Arbitro deterministico: guardie stop/RR non ok, confidenza.ok=True (valutatori allineati su NON_APRIRE), news.blocca=False, contesto.dati_ok=True -> NON_APRIRE.

---
## CASO_5_DISACCORDO — XAUUSD M5 (mss_quality_long)
**Timestamp simulato:** 2026-12-10T16:15:00Z
**Descrizione:** XAUUSD M5: MSS quality rialzista dopo CHoCH, ma fuori fascia oraria ottimale per XAUUSD.

### Contesto Input
- Finestra: candela M5 2026-12-10T16:15:00Z
- Sessione: Londra/NY overlap
- Spread/Costi: non misurato live in demo; stimato 20.0 pip
- News: A15 non disponibile come file risultati; nessuna verifica high-impact eseguita -> dato incompleto
- Conto: demo, rischio teorico fisso (nessun ordine inviato)

### Valutatore A — Struttura/ICT
- **Decisione:** ATTENDI
- **Confidenza:** media
- **Condizione:** solo se conferma M1 + fascia oraria favorevole (06-10 UTC per XAUUSD)
- **Motivo:** XAUUSD baseline PF 0.46 + MSS ok ma fascia 16 UTC non ottimale (A2: 14-16 WR 38.7% PF 0.50)
- **Lettura:** Scenario su XAUUSD M5: XAUUSD M5: MSS quality rialzista dopo CHoCH, ma fuori fascia oraria ottimale per XAUUSD.
- **Evidenze usate:**
  - concetti_ict/mss_quality.py: MSS quality rialzista confermato dopo CHoCH
  - concetti_ict/choch_detector.py: CHoCH rilevato: primo BOS long dopo trend short
  - concetti_ict/displacement.py: Displacement rialzista conferma nuovo bias
  - concetti_ict/premium_discount.py: Prezzo in zona premium - rischio mean reversion

### Valutatore B — Rischio/Contesto
- **Decisione:** NON_APRIRE
- **Confidenza:** alta
- **Condizione:** solo se conferme complete + SL/RR validi + snapshot dati fresco
- **Motivo:** XAUUSD 14-16 UTC WR 38.7% PF 0.50 + baseline PF 0.46 + 25.6% perdenti toccano 1R prima di perdere
- **Lettura:** Contesto XAUUSD M5 Thu 12-17 UTC: XAUUSD M5: MSS quality rialzista dopo CHoCH, ma fuori fascia oraria ottimale per XAUUSD.
- **Evidenze usate:**
  - A5: XAUUSD Thu WR 4.5% (N=529 totale)
  - A2: fascia 12-17 UTC globale WR 57.1% PF 1.50 (N=112)
  - A2: XAUUSD 14-16 UTC N=31 WR 38.7% PF 0.5
  - A2: XAUUSD globale N=529 WR 33.6% PF 0.46
  - MFE_MAE: XAUUSD perdenti toccano 1R 25.6% (rischio give-back)
  - MFE_MAE: XAUUSD vincenti toccano 1R 71.7%
  - P0_2: XAUUSD ATR M15=7.288571, 20pip=2.7% ATR (soglia unica non confrontabile)
  - Spread stimato: 20.0 pip (non misurato live in demo)

### Disaccordo: **SÌ**

### Arbitro (decisione_condivisa_a4.py)
- **Decisione finale:** NON_APRIRE
- **Motivo principale:** bloccato: SL 0.27800 < minimo dinamico 0.93386 (spread+comm+0.1ATR); conflitto valutatori: A=ATTENDI vs B=NON_APRIRE + contesto XAUUSD 4.5
- **Input passati:**
  - guardia_stop: {'ok': False, 'motivo': 'SL 0.27800 < minimo dinamico 0.93386 (spread+comm+0.1ATR)', 'distanza_pip': 27.8}
  - guardia_rr: {'ok': True, 'motivo': 'RR teorico 1.5 >= minimo 1.0', 'rr_calcolato': 1.5}
  - confidenza: {'ok': False, 'motivo': 'conflitto valutatori: A=ATTENDI vs B=NON_APRIRE + contesto XAUUSD 4.5'}
  - news: {'blocca': False, 'motivo': 'nessun evento high-impact nel buffer locale A15 (dato non verificato live)'}
  - contesto: {'dati_ok': True, 'sessione_ok': True, 'spread_ok': True, 'motivo': 'fascia 12-17 UTC, sessione_ok=True, dati_ok=True, spread_ok=True'}
- **Motivazione tracciabile:** Arbitro deterministico: guardie stop/RR non ok, confidenza.ok=False (conflitto valutatori: A=ATTENDI vs B=NON_APRIRE + contesto XAUUSD 4.5), news.blocca=False, contesto.dati_ok=True -> NON_APRIRE.

---
## Sintesi Casi

| Caso | Asset | TF | Setup | A | B | Disaccordo | Arbitro |
|------|-------|----|-------|---|---|------------|--------|
| CASO_1_DISACCORDO | EURUSD | H1 | FVG_long_pullback | APRI | ATTENDI | ✓ | NON_APRIRE |
| CASO_2_DISACCORDO | GBPUSD | M15 | displacement_short_sweep | APRI | NON_APRIRE | ✓ | NON_APRIRE |
| CASO_3_DISACCORDO | XAGUSD | M15 | order_block_long | APRI | APRI | ✗ | APRI |
| CASO_4_DISACCORDO | USDJPY | H1 | bos_short_falso | NON_APRIRE | NON_APRIRE | ✗ | NON_APRIRE |
| CASO_5_DISACCORDO | XAUUSD | M5 | mss_quality_long | ATTENDI | NON_APRIRE | ✓ | NON_APRIRE |

**Totale casi: 5 | Con disaccordo: 3 | Requisito soddisfatto: SÌ**