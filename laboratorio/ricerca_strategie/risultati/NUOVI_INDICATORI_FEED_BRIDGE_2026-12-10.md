# Nuovi Indicatori Calcolabili dai Dati Bridge (feed-8001)

**Data analisi:** 10 dicembre 2026  
**Fonte dati:** laboratorio/ricerca_strategie/risultati/magazzino_candele/ (feed-8001)  
**Asset con M1:** EURUSD, GBPUSD, USDJPY, XAUUSD, XAGUSD, US30, US500, USDCAD, USDCHF, AUDUSD, NZDUSD, EURGBP, EURJPY, GBPJPY, DJI  
**Timeframe disponibili:** M1, H1, H4, D1 (alcuni asset solo ponte 2026)  

---

## Sintesi Dati Disponibili

### Magazzino Candele (NPZ - magazzino-candele-1)
| Campo | Tipo | Descrizione |
|-------|------|-------------|
| 	 | int64 | Timestamp UTC (secondi) |
| o | float64 | Open |
| h | float64 | High |
| l | float64 | Low |
| c | float64 | Close |
|  | float64 | Tick volume (conteggio tick, non volume reale) |
| chiavi | string[3] | [asset, timeframe, source] |
| scarto | int64 | Offset UTC in secondi (es. 7200 = UTC+2) |

**Campione EURUSD M1:** 2.057 barre, volume min=1, max=2.088, mean=105.7  
**Campione XAUUSD M1:** 2.058 barre, volume min=52, max=476, mean=170.4  
**Campione US30 M1:** 2.057 barre, volume min=21, max=289, mean=117.3  

### Endpoint Bridge (/history - porta 8001)
Restituisce candele OHLCV con:
- 	ime (UTC corretto), open, high, low, close, 	ick_volume
- utc_offset_seconds_applied: offset dichiarato dal broker
- digits: decimali del simbolo

### Endpoint Bridge (/ticks - porta 8001) - DATO CHIAVE PER ORDER FLOW
Restituce tick storici REALI con:
- 	ime_ms: timestamp UTC al millisecondo
- id, sk, last: prezzi
- olume: olume_real se disponibile, altrimenti olume (tick volume)
- lags: **TICK_FLAG_BUY=32, TICK_FLAG_SELL=64** (lato aggressore dichiarato dal broker)
- quality: lags / idask / 	ickrule (qualità del footprint)

### WebSocket Bridge (/ws/ticks/{symbol} - porta 8001)
Push tick live con stessi campi di /ticks + heartbeat.

---

## Indicatori Attuali in pp.html (da INDICATOR_DEFS)

| Chiave | Descrizione |
|--------|-------------|
| 	vp3d | Temporal Volume Profile 3D |
| p_daily | Profili volumetrici giornalieri |
| p_sessions | Profili volumetrici sessioni |
| olume_default | Volume semplice (solo Live) |
| sr_breaks | Support/Resistance con rotture |
| ema_ind | EMA + smoothing opzionale |
| sl_ssl_fvg | Buyside/Sellside Liquidity + FVG allineati |
| ict_reversal_setup | ICT Reversal (MSS, Breaker, FVG, dashboard) |
| order_blocks | Order Blocks (struttura + impulso, mitigazione) |
| custom_script | Script Pine-like personalizzato |
| i_converted | Indicatore convertito con AI |
| xau_sweep_v2 | XAUUSD Liquidity Sweep v2 (scaletta setup) |
| md_fvg_trade, md_poc_trade | AMD FVG/POC Trade |
| complex_hs | Complex Head & Shoulders |
| mss_sweep_fib | MSS Sweep Fibonacci |
| 
o_wick_retest | No Wick Retest |
| open10_key_levels | Open 10 Key Levels |
| sweeps_ifvg | Sweeps + iFVG |
| 	rendline_liquidity | Trendline Liquidity |
| 	riangles | Triangoli |
| alid_bos_pullback | Valid BOS Pullback |
| tr_ind, 
si_ind, macd_ind, dx_ind, sma_ind | Classici |

---

## Nuovi Indicatori Fattibili (10 categorie)

### 1. Cumulative Volume Delta (CVD) per Sessione

**Input necessari (da /ticks o WebSocket):**
- last (prezzo last trade)
- olume (volume_real o tick volume)
- lags (TICK_FLAG_BUY=32, TICK_FLAG_SELL=64) - dato certo lato aggressore
- 	ime_ms per aggregazione per sessione

**Formula:**
`
Per ogni tick:
  se flags & 32 (BUY):  delta = +volume
  se flags & 64 (SELL): delta = -volume
  altrimenti (quality=bidask):  delta = sign(last - (bid+ask)/2) * volume
  altrimenti (quality=tickrule): delta = sign(last - prev_last) * volume

CVD_sessione = SUM delta tick nella sessione
CVD_rolling_N = SUM delta ultime N candele (es. N=100)
`

**Output atteso:**
- Linea CVD cumulativa (reset a mezzanotte UTC o sessione NY/London)
- CVD rolling (finestra mobile)
- Divergenza: prezzo fa HH ma CVD fa LH - bearish divergence

**Timeframe consigliati:** M1, M5, M15 (richiede tick data)  
**Integrazione:** **Primario** per order flow - conferma direzione trend, veto su divergenze forti

---

### 2. Volume Profile Dinamico / POC Rolling (Volume at Price per Timeframe)

**Input necessari (da /ticks):**
- Tutti i tick della finestra (es. ultime 500 candele M1)
- last + olume + lags per classificazione buy/sell volume per livello

**Formula:**
`
Per ogni tick nella finestra:
  price_level = round(last / tick_size) * tick_size
  buy_vol[price_level]  += volume se flags&BUY
  sell_vol[price_level] += volume se flags&SELL
  total_vol[price_level] += volume

POC = price_level con max(total_vol)
VAH/VAL = livelli che coprono 70% volume (Value Area)
Buy/Sell Pressure per livello = buy_vol / sell_vol
`

**Output atteso:**
- Istogramma orizzontale volume per prezzo (overlay o pannello)
- POC line (Point of Control) che si aggiorna rolling
- Value Area High/Low dinamici
- Delta per livello (buy - sell volume)

**Timeframe consigliati:** M1, M5, M15, H1 (rolling window 500-2000 barre)  
**Integrazione:** **Primario** per identificare zone di accettazione/rifiuto prezzo - **Conferma** per entry su test POC/VAH/VAL

---

### 3. Fair Value Gap (FVG) Detection Migliorato con Volume

**Input necessari (da magazzino + /ticks):**
- OHLC da magazzino (già disponibile)
- Volume per FVG da tick data (volume nei 3 candle che formano l'FVG)

**Formula (estensione sl_ssl_fvg / ict_reversal_setup):**
`
FVG classico (3 candele):
  Bull FVG: low[i] > high[i-2]  (gap tra i-2 e i)
  Bear FVG: high[i] < low[i-2]

Miglioramento con volume:
  fvg_volume = SUM volume[tick] per tick in [open[i-2], close[i]]
  fvg_delta  = SUM delta[tick]   per stessi tick
  fvg_strength = fvg_volume / avg_volume_ultime_20_candele
  fvg_delta_bias = fvg_delta / fvg_volume  (-1..+1)

Filtraggio: solo FVG con fvg_strength > 1.0 e |fvg_delta_bias| > 0.3
`

**Output atteso:**
- FVG evidenziati solo se volume-backed
- Colore intensità = fvg_strength
- Etichetta delta bias (es. FVG+ 2.3x δ=+0.6)

**Timeframe consigliati:** M1, M5, M15, H1  
**Integrazione:** **Primario** - sostituisce/affina FVG attuali in sl_ssl_fvg e ict_reversal_setup

---

### 4. Market Structure Shift (MSS) Quality Score

**Input necessari (da magazzino):**
- OHLC (già disponibile)
- Swing high/low (pivot) - già calcolati in ict_reversal_setup, sr_breaks, order_blocks
- Volume tick per conferma rottura (da /ticks o  del magazzino)

**Formula:**
`
MSS rialzista: close > ultimo LH dopo LL
MSS ribassista: close < ultimo HL dopo HH

Quality Score (0-100):
  1. Struttura pre-MSS: HH/HL/LL/LH chiari (pivotLen=5-10) - 25pts
  2. Volume rottura: volume[candle_break] > 1.5 * avg_volume_20 - 25pts
  3. Delta rottura: CVD spike nella stessa direzione - 20pts
  4. Retest: prezzo torna a testare livello rotto entro 10 candele - 15pts
  5. Confluenza: livello = POC / VAH/VAL / Order Block attivo - 15pts
`

**Output atteso:**
- Score MSS (0-100) per ogni rottura struttura
- Etichetta: MSS 87/100 con breakdown componenti
- Solo MSS > 60 disegnati di default

**Timeframe consigliati:** M5, M15, H1, H4  
**Integrazione:** **Primario** - filtra MSS in ict_reversal_setup, order_blocks, xau_sweep_v2

---

### 5. Liquidity Sweep Detection Multi-Timeframe

**Input necessari (da magazzino multi-TF):**
- OHLC M1, M5, M15, H1, H4 (tutti nel magazzino)
- Equal highs/lows detection per TF
- Volume tick per conferma sweep (da /ticks)

**Formula:**
`
Per ogni TF:
  1. Trova equal highs (tolleranza = 0.1 * ATR) e equal lows
  2. Sweep = prezzo penetra livello + chiude oltre (wick rejection)
  3. Conferma volume: tick_volume[sweep_candle] > 1.2 * avg_20
  4. Allineamento MTF: sweep su M1 + M5 + M15 nella stessa direzione = Allineato

Sweep Score:
  - Base: 40pts (sweep confermato)
  - Volume: +20pts se volume > 1.5x avg
  - MTF alignment: +15pts per TF allineato (max 3 TF = 45pts)
  - Confluenza struttura: +15pts se sweep = test Order Block / FVG / POC
`

**Output atteso:**
- Sweep markers per TF (colore = TF, forma = direzione)
- Sweep MTF Allineato badge quando 2+ TF concordano
- Livelli liquidità (equal highs/lows) estesi come linee tratteggiate

**Timeframe consigliati:** M1 (esecuzione), M5/M15/H1 (struttura)  
**Integrazione:** **Primario** per xau_sweep_v2, sl_ssl_fvg - **Conferma** per entry

---

### 6. VWAP con Bande (Volume Weighted Average Price)

**Input necessari (da /ticks o magazzino con volume):**
- last + olume per ogni tick (ideale) - oppure close + 	ick_volume per candela (approssimazione)
- Sessione di riferimento (reset mezzanotte UTC, NY open, London open)

**Formula:**
`
VWAP_sessione = SUM(price * volume) / SUM(volume)  dall'inizio sessione

VWAP rolling (N candele): stesso calcolo su finestra mobile

Bande VWAP (deviazione standard ponderata):
  σ² = SUM volume * (price - VWAP)^2 / SUM volume
  Upper 1σ = VWAP + σ, Lower 1σ = VWAP - σ
  Upper 2σ = VWAP + 2σ, Lower 2σ = VWAP - 2σ
`

**Output atteso:**
- Linea VWAP sessione (spessa) + VWAP rolling (sottile)
- Bande ±1σ, ±2σ (riempimento opzionale)
- Etichetta: VWAP 3752.4 | +1σ 3758.2 | -1σ 3746.6

**Timeframe consigliati:** M1, M5, M15, H1 (sessione), H4/D1 (rolling)  
**Integrazione:** **Primario** per mean reversion / trend following - **Veto** se prezzo > 2σ da VWAP senza volume

---

### 7. Delta Divergenza (Prezzo vs Volume/Delta)

**Input necessari (da /ticks):**
- CVD (vedi indicatore 1)
- Prezzo close per candela

**Formula:**
`
Per ogni swing high/low confermato (pivotLen=5):
  price_trend  = +1 (HH), -1 (LL), 0 (LH/HL)
  delta_trend  = +1 (CVD HH), -1 (CVD LL), 0 (CVD LH/HL)

Divergenza regolare:
  price_trend != 0 AND delta_trend != 0 AND price_trend != delta_trend
  - Bearish div: price HH + CVD LH
  - Bullish div: price LL + CVD HL

Divergenza nascosta:
  price_trend != 0 AND delta_trend != 0 AND price_trend == -delta_trend
  - Bearish hidden: price LH + CVD HH (trend continua down)
  - Bullish hidden: price HL + CVD LL (trend continua up)

Strength = |CVD_change| / ATR * 100
`

**Output atteso:**
- Linee tratteggiate colleganti swing prezzo vs swing CVD
- Etichette: Div Bearish Regolare (Strength 2.3)
- Dashboard angolo: ultime 5 divergenze con esito (funzionato/fallito)

**Timeframe consigliati:** M5, M15, H1, H4  
**Integrazione:** **Conferma** forte per reversal - **Veto** su entry contro divergenza regolare forte (>2.0)

---

### 8. Cumulative Volume Delta (CVD) per Sessione (già coperto in #1)

*Vedi indicatore 1 - stesso calcolo, output per sessione (Asia, London, NY, Chiusura)*

---

### 9. Volume at Price per Timeframe (già coperto in #2)

*Vedi indicatore 2 - Volume Profile dinamico include volume at price per TF*

---

### 10. Microstructure: Bid/Ask Imbalance Proxy da Tick Volume

**Input necessari (da /ticks + WebSocket live):**
- id, sk, last, olume, lags per ogni tick
- spread = ask - bid

**Formula:**
`
Per finestra N tick (es. 100 tick) o N secondi (es. 10s):

Bid/Ask Imbalance:
  bid_vol  = SUM volume dove last <= bid + spread*0.25  (aggressore sell)
  ask_vol  = SUM volume dove last >= ask - spread*0.25  (aggressore buy)
  imbalance = (ask_vol - bid_vol) / (ask_vol + bid_vol)  in [-1, +1]

Microstructure metrics:
  - Trade intensity: tick_count / secondi_finestra
  - Avg trade size: SUM volume / tick_count
  - Spread percentile: spread corrente vs distribuzione ultime 1000 tick
  - Order flow toxicity (VPIN proxy): |imbalance| * trade_intensity
`

**Output atteso:**
- Oscillatore Imbalance [-1, +1] (pannello separato)
- Heatmap tempo-prezzo: intensità trade + imbalance colore
- Alert: Imbalance > 0.7 per 30s - possibile move direzionale
- Toxicity index: 0-100 (alto = mercato tossico, evita entry)

**Timeframe consigliati:** M1, M5 (live), M1 (storico via /ticks)  
**Integrazione:** **Veto** primario - non entrare se toxicity > 80 o imbalance estremo contro direzione

---

## Tabella Riassuntiva Fattibilità

| # | Indicatore | Dati Richiesti | Disponibilità | Complessità | Priorità |
|---|------------|----------------|---------------|-------------|----------|
| 1 | CVD Sessione | /ticks (flags, volume, last) | Completa | Media | **ALTA** |
| 2 | Volume Profile Dinamico/POC | /ticks (last, volume, flags) | Completa | Alta | **ALTA** |
| 3 | FVG Volume-Enhanced | Magazzino OHLC + /ticks volume | Completa | Bassa | **ALTA** |
| 4 | MSS Quality Score | Magazzino OHLC + volume + struttura | Completa | Media | **ALTA** |
| 5 | Liquidity Sweep MTF | Magazzino multi-TF + /ticks volume | Completa | Media | **ALTA** |
| 6 | VWAP con Bande | /ticks (last, volume) o magazzino | Completa | Media | **MEDIA** |
| 7 | Delta Divergenza | CVD (da #1) + prezzo | Completa | Bassa | **MEDIA** |
| 8 | CVD per Sessione | Vedi #1 | Completa | Bassa | **MEDIA** |
| 9 | Volume at Price/TF | Vedi #2 | Completa | Media | **MEDIA** |
| 10 | Bid/Ask Imbalance | /ticks + WebSocket live | Completa | Alta | **ALTA** (veto) |

---

## Piano di Implementazione Consigliato

### Fase 1: Fondamenta Order Flow (Settimana 1-2)
1. **Modulo orderflow_engine.js** in pp.html:
   - Connessione WebSocket /ws/ticks/{symbol} 
   - Buffer tick live (ultimi 50.000 tick)
   - Calcolo incrementale CVD, Imbalance, Trade Intensity
   - Backfill storico via GET /ticks all'avvio

2. **Indicatore cvd_session** (primario):
   - CVD per sessione (Asia, London, NY, Close)
   - CVD rolling 100/500 barre
   - Divergenza prezzo-CVD base

### Fase 2: Volume Profile & FVG (Settimana 2-3)
3. **Indicatore p_rolling** (primario):
   - Volume at price rolling (finestra 500 barre M1)
   - POC, VAH, VAL dinamici
   - Buy/Sell delta per livello

4. **Estensione vg_volume** per sl_ssl_fvg e ict_reversal_setup:
   - Filtro volume su FVG esistenti
   - Delta bias per FVG

### Fase 3: Struttura Qualificata (Settimana 3-4)
5. **Indicatore mss_quality** (primario):
   - Score 0-100 per ogni MSS
   - Integrazione in ict_reversal_setup, order_blocks, xau_sweep_v2

6. **Indicatore sweep_mtf** (primario):
   - Equal highs/lows multi-TF
   - Sweep confermati volume
   - Allineamento MTF badge

### Fase 4: VWAP & Divergenze (Settimana 4-5)
7. **Indicatore wap_bands** (primario/conferma):
   - VWAP sessione + rolling
   - Bande ±1σ, ±2σ

8. **Indicatore delta_divergence** (conferma):
   - Divergenze regolari/nascoste prezzo vs CVD
   - Dashboard storica esiti

### Fase 5: Microstructure Veto (Settimana 5-6)
9. **Indicatore microstructure_veto** (veto):
   - Bid/Ask imbalance live
   - Toxicity index (VPIN proxy)
   - Alert toxicity > 80 / imbalance estremo

---

## Note di Integrazione in pp.html

### Architettura Dati
`javascript
// Nuovo modulo condiviso (da aggiungere prima di INDICATOR_DEFS)
const ORDERFLOW_ENGINE = {
  ws: null,
  tickBuffer: [],      // max 50k tick
  cvd: { session: 0, rolling: [] },
  vp: { levels: new Map(), poc: NaN, vah: NaN, val: NaN },
  imbalance: 0,
  toxicity: 0,
  // Metodi: connect(), disconnect(), onTick(), computeCVD(), computeVP(), ...
};
`

### Regole di Integrazione (da cervello/REGOLE.md)
- **Regola tempo/dati**: Si misura la sorgente prima di toccare il grafico (curl /history, si guarda utc_offset_seconds_applied)
- **Niente candele false**: Meglio meno candele, detto nella barra di stato
- **Compute incrementale**: Tutti gli indicatori usano st.builtTo e rifanno da zero se upToIdx < st.builtTo (replay)
- **Live vs Storico**: Volume reale solo in Live (MT5/Capital.com) - in Storico non si disegna MAI come dato di mercato reale

### Posizione nel Processo Decisionale

| Ruolo | Indicatori | Azione |
|-------|------------|--------|
| **Primario** | CVD, VP Rolling, MSS Quality, Sweep MTF, VWAP, FVG Vol | Generano setup direzionali |
| **Conferma** | Delta Divergenza, VWAP bande, FVG Vol | Validano setup primari |
| **Veto** | Microstructure Imbalance/Toxicity | Bloccano entry se condizioni avverse |

---

## Test di Validazione Necessari

Per ogni indicatore, creare test in laboratorio/:
1. **Unit test** calcolo matematico (input noti - output atteso)
2. **Integration test** su dati magazzino (EURUSD M1, XAUUSD M1, US30 M1)
3. **Replay test** (ash laboratorio/collauda.sh) - verifica upToIdx < builtTo reset
4. **Live smoke test** - WebSocket connesso, tick arrivano, calcoli incrementali corretti
5. **Backtest comparativo** - stesso setup con/senza indicatore su 2024-2025

---

## Rischi e Mitigazioni

| Rischio | Mitigazione |
|---------|-------------|
| Broker non fornisce lags (quality=tickrule) | Fallback a bidask/tickrule; indicatore mostra badge qualità |
| /ticks retention limitato (pochi giorni) | Volume Profile rolling su finestra disponibile; CVD sessione reset se gap dati |
| WebSocket disconnessioni frequenti | Heartbeat 2s (già in bridge); auto-riconnect con backfill /ticks gap |
| Tick volume ≠ volume reale (forex OTC) | Etichetta sempre Tick Volume mai Volume Reale; usare per relazioni non assoluti |
| Performance calcolo VP su 50k tick/frame | Web Worker per VP/CVD; throttle render a 30fps; sampling se >100k tick |

---

## Prossimi Passi

1. **Approvazione proprietario** su priorità (fase 1 vs fase 5 veto)
2. **Prototipo CVD + WebSocket** in branch eat/orderflow-foundation
3. **Test su dati reali** ponte 8001 (market aperto)
4. **Integrazione progressiva** in INDICATOR_DEFS con feature flag orderflowEnabled

---

*Report generato automaticamente dall'analisi del magazzino eed-8001 e specifiche bridge mt5_feed_server.py.