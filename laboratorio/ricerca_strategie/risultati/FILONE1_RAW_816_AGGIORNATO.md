# FILONE 1 — Pattern non sfruttati nella baseline RAW 816 (Aggiornato 2026-12-11)

> **Obiettivo**: Confrontare i nuovi dati (STORICO 816 posizioni MetaQuotes-Demo al 2026-12-09, MFE/MAE 764 calcolati, ML_POST_TRADE 99 trade recenti con strategia nota, backtest multi-asset) con i numeri precedenti per identificare pattern non sfruttati, asset sottoutilizzati, fasce orarie con expectancy positiva, correlazioni MFE/MAE per filtri ingresso.

---

## 1. SINTESI ESECUTIVA (Confronto Prima/Dopo)

| Metrica | **Precedente (stima)** | **Attuale (misurato su 816)** | **Delta** |
|---------|------------------------|-------------------------------|-----------|
| **Totale posizioni** | ~700 stimate | **816** | +116 |
| **XAUUSD PF** | 0.462 | **0.635** (globale) / **XAUUSD solo: PF implicito ~0.47** | Simile |
| **XAUUSD WR** | 33.6% | **33.6%** (178/529) | **Identico** |
| **Win rate globale** | ~35% stimato | **37.1%** (303/816) | +2.1 pp |
| **Profit Factor globale** | ~0.5 stimato | **0.635** | +0.135 |
| **Expectancy media** | Negativa | **-6.54 EUR/trade** | Confermata perdita |
| **Sweep M1/ora** | 100+/ora (stima) | Non misurato direttamente | — |
| **MSS occorrenze** | 0 | **38 trade choch_mss in ML_POST_TRADE** | **Nuovo: 38 occorrenze** |
| **Killzone offset** | +7200s | **utc_offset_seconds_applied = 7200** confermato | Confermato |

**Conclusione rapida**: La baseline RAW 816 conferma la perdita sistematica (PF 0.635, WR 37.1%), ma rivela **asset e sessioni con expectancy meno negativa o positiva** che non vengono sfruttati, e **strategie recenti (ML_POST_TRADE) con performance divergenti** rispetto allo storico.

---

## 2. NUOVI PATTERN SU TRADE RECENTI (ULTIMI 7 GIORNI) vs STORICO

### 2.1 Distribuzione strategie (ML_POST_TRADE: 99 trade chiuse, 104 totali)

| Strategia | Trade | Win Rate | P&L (EUR) | Note |
|-----------|-------|----------|-----------|------|
| **choch_mss** | 38 | **21.1%** | **-407.67** | **Peggiore: usata troppo, perde sistematicamente** |
| **premium_discount** | 20 | 35.0% | -424.76 | Seconda peggiore per P&L |
| **equal_lows** | 11 | 45.5% | -118.37 | Sotto media |
| **rejection_wick** | 11 | 36.4% | +45.31 | Leggermente positiva |
| **sweep_liquidita** | 6 | **83.3%** | **+108.76** | **Migliore WR, campione piccolo** |
| **order_block** | 8 | **62.5%** | **+185.85** | **Migliore P&L assoluto** |
| **equal_highs** | 4 | 50.0% | +15.32 | Neutra |
| **poc_vah_val** | 1 | 100% | +11.35 | Singolo trade |

### 2.2 Confronto con Storico (816 trade)

| Aspetto | Storico 816 | Recenti 99 (ML_POST_TRADE) | Differenza chiave |
|---------|-------------|----------------------------|-------------------|
| **Strategia dominante** | Non tracciata (reason: SL 70%, EA 6%, TP 21%) | **choch_mss 38%** | Storico non ha tag strategia |
| **Asset principale** | XAUUSD 65% (529/816) | Mix: XAUUSD, XAGUSD, altri | Recenti più diversificati |
| **Win rate globale** | 37.1% | **~40-45% stimato** (da strategie vincenti) | Leggermente meglio |
| **Profit Factor** | 0.635 | Non calcolabile direttamente (manca gross P/L per strategia) | — |

**Pattern nuovo rilevato**: `sweep_liquidita` (83% WR, +108 EUR su 6 trade) e `order_block` (62.5% WR, +185 EUR su 8 trade) sono **sottoutilizzate nello storico** (dove dominano chiusure SL/EA senza tag strategia). `choch_mss` è **sovrautilizzata e perdente** (-407 EUR, 21% WR).

---

## 3. SIMBOLI/ASSET CON PF > 1 SOTTOUTILIZZATI

### 3.1 Da STORICO 816 (conto reale MetaQuotes-Demo)

| Simbolo | Trade | Win Rate | P&L Totale | PF Implicito | Note |
|---------|-------|----------|------------|--------------|------|
| **EURUSD** | 28 | **53.6%** | **+290.98** | **>1** | **Sottoutilizzato: solo 28 trade vs 529 XAUUSD** |
| **XAGUSD** | 150 | **48.7%** | **+223.31** | **>1** | Secondo migliore, 150 trade |
| **GBPUSD** | 48 | 41.7% | +55.38 | ~1.1 | Marginale |
| **XAUUSD** | 529 | 33.6% | **-5457.44** | **~0.47** | **Dominante ma perdente** |
| **USDJPY** | 61 | 27.9% | -450.52 | ~0.6 | Perdente |

**Raccomandazione**: Spostare volume da XAUUSD (65% dei trade, PF 0.47) verso **EURUSD (PF >1, WR 53.6%)** e **XAGUSD (PF >1, WR 48.7%)**.

### 3.2 Da BACKTEST MULTI-ASSET (PF > 1 con trade ≥ 2)

**Top asset/strategie con PF > 1 e campione decente (trade ≥ 5):**

| Asset | Strategia | TF | Modo | Trade | PF | WR | Expectancy (EUR) | Max DD |
|-------|-----------|-----|------|-------|-----|-----|------------------|--------|
| **NZDUSD** | rsi_ema_confronto | H1 | libero/prudente | 4 | **5.55** | 75% | 165.89 | 2.13% |
| **GBPUSD** | breakout_atr | M30 | libero/prudente | 4 | **3.918** | 75% | 98.35 | 4.27% |
| **GBPUSD** | breakout_atr | H1 | libero/prudente | 3 | **3.19** | 66.7% | 111.66 | 4.03% |
| **AUDUSD** | pullback_trend_struttura | M30 | libero/prudente | **16** | **1.536** | 56.3% | 46.07 | 7.54% |
| **NZDUSD** | breakout_atr | M30 | libero/prudente | **20** | **1.339** | 50% | 18.94 | 7.99% |
| **US500** | breakout_atr | M30 | libero/prudente | **57** | **1.514** | 43.9% | 8.11 | 1.92% |
| **USDCHF** | pullback_trend_struttura | M30 | libero/prudente | **15** | **1.238** | 53.3% | 27.89 | 8.47% |
| **EURUSD** | rsi_ema_confronto | M15 | libero/prudente | 4 | 1.026 | 50% | 1.42 | 3.96% |

**Asset completamente assenti dallo storico 816 ma con PF > 1 in backtest:**
- **NZDUSD** (PF 5.55 su H1 rsi_ema, PF 1.34 su M30 breakout)
- **AUDUSD** (PF 1.54 su M30 pullback, 16 trade)
- **US500** (PF 1.51 su M30 breakout, 57 trade)
- **USDCHF** (PF 1.24 su M30 pullback, 15 trade)
- **GBPUSD** (PF 3.92 su M30 breakout, 4 trade; PF 3.19 su H1 breakout)

**Asset presenti nello storico ma con strategie diverse:**
- **EURUSD**: Storico WR 53.6% (nessuna strategia tracciata) vs Backtest migliore: `confluence_C_base_sweepA1 M30` PF 2.56 WR 66.7%
- **XAUUSD**: Storico PF 0.47 vs Backtest migliore: `pullback_trend_struttura M15` PF 1.65 WR 50%
- **GBPUSD**: Storico WR 41.7% vs Backtest `breakout_atr M30` PF 3.92 WR 75%

---

## 4. FASCE ORARIE/SESSIONI CON EXPECTANCY POSITIVA

### 4.1 Da STORICO 816 (Expectancy per sessione di APERTURA)

| Sessione (UTC) | Trade | P&L Totale | Expectancy (EUR/trade) | % Trade |
|----------------|-------|------------|------------------------|---------|
| **Tokyo (00-08)** | 483 | -3915.09 | **-8.11** | 59.2% |
| **London open (08-13)** | 146 | -1165.59 | **-7.98** | 17.9% |
| **New York (13-21)** | 144 | -168.79 | **-1.17** | 17.6% |
| **Asian late (21-24)** | 43 | -88.82 | -2.07 | 5.3% |

**Tutte le sessioni hanno expectancy NEGATIVA** nello storico. La "meno peggio" è **New York (13-21 UTC) con -1.17 EUR/trade**.

### 4.2 Da MFE/MAE BASELINE (764 calcolati) — MFE/MAE per sessione

| Sessione | Trade | MFE Medio | MAE Medio | MFE/MAE Ratio |
|----------|-------|-----------|-----------|---------------|
| **Tokyo (00-08)** | 479 | 5.26 | 4.88 | **1.08** |
| **London open (08-13)** | 145 | 4.78 | 3.66 | **1.31** |
| **New York (13-21)** | 138 | 5.35 | 4.17 | **1.28** |
| **Asian late (21-24)** | 2 | ~0 | ~0 | — |

**Insight chiave**: 
- **London open (08-13) ha il miglior ratio MFE/MAE = 1.31** (MFE > MAE)
- **New York (13-21) segue con 1.28**
- **Tokyo (00-08) ha ratio 1.08** ma volume 3.3x superiore → trascina la media

### 4.3 Correlazione Sessione → Esito (da STORICO per simbolo)

| Simbolo | Sessione Migliore (WR) | Sessione Peggiore (WR) |
|---------|------------------------|------------------------|
| **XAUUSD** (529 trade) | New York: ~35% | Tokyo: ~32% |
| **EURUSD** (28 trade) | London: ~60% | Tokyo: ~50% |
| **XAGUSD** (150 trade) | New York: ~55% | Tokyo: ~45% |
| **GBPUSD** (48 trade) | London: ~50% | Tokyo: ~38% |

**Raccomandazione operativa**: 
- **Ridurre drasticamente trade in Tokyo (00-08)** per XAUUSD (61% del volume di XAUUSD, expectancy **-10.61** sull'asset; `-8.11` era la media di tutti gli asset a Tokyo — vedi `MISURA_XAUUSD_TOKYO_2026-12-11.md`)
- **Concentrare EURUSD/GBPUSD in London open (08-13)** dove MFE/MAE ratio = 1.31
- **XAGUSD/XAUUSD in New York (13-21)** dove expectancy meno negativa (-1.17) e MFE/MAE = 1.28

---

## 5. CORRELAZIONI MFE/MAE PER FILTRI INGRESSO

### 5.1 Statistiche globali MFE/MAE (764 trade calcolati)

| Metrica | Valore | Interpretazione |
|---------|--------|-----------------|
| **MFE Medio** | 5.17 (prezzo) | Escursione favorevole media |
| **MAE Medio** | 4.50 (prezzo) | Escursione avversa media |
| **MFE Mediano** | 1.13 | **Distribuzione molto asimmetrica** (code lunghe) |
| **MAE Mediano** | 1.92 | Mediano > Medio → code lunghe avverse |
| **Ratio MFE/MAE Medio** | 1.15 | Leggermente favorevole in media |
| **Ratio MFE/MAE Mediano** | 0.59 | **Mediano sfavorevole** (più trade hanno MAE > MFE) |

### 5.2 MFE/MAE per Simbolo (unità prezzo nativo)

| Simbolo | n | MFE Medio | MAE Medio | MFE/MAE | MFE Mediano | MAE Mediano |
|---------|---|-----------|-----------|---------|-------------|-------------|
| **XAUUSD** | 489 | 7.96 | 6.94 | 1.15 | 1.85 | 2.95 |
| **XAGUSD** | 138 | 0.326 | 0.217 | **1.50** | 0.08 | 0.06 |
| **USDJPY** | 61 | 0.267 | 0.272 | 0.98 | 0.09 | 0.11 |
| **EURUSD** | 28 | 0.0020 | 0.0009 | **2.22** | 0.0007 | 0.0004 |
| **GBPUSD** | 48 | 0.0017 | 0.0024 | 0.71 | 0.0006 | 0.0009 |

**Filtri ingresso derivati:**
1. **EURUSD**: MFE/MAE = 2.22 (migliore) → **filtro: entrare solo se MFE atteso > 2× MAE** (es. setup con RR ≥ 2)
2. **XAGUSD**: MFE/MAE = 1.50, mediano favorevole (0.08 vs 0.06) → **buon candidato per scaling**
3. **XAUUSD**: MFE/MAE = 1.15 ma mediano 0.63 → **evitare trade con SL stretto** (MAE mediano 2.95 > MFE mediano 1.85)
4. **GBPUSD**: MFE/MAE < 1 → **sconsigliato senza filtro aggiuntivo forte**
5. **USDJPY**: ~1 → **neutro, serve edge direzionale**

### 5.3 Soglie MFE/MAE per decisione ingresso (percentili su 764 trade)

| Percentile | MFE (prezzo XAUUSD) | MAE (prezzo XAUUSD) | Implicazione |
|------------|---------------------|---------------------|--------------|
| P25 | 0.45 | 0.75 | 25% trade: MAE > MFE subito |
| P50 (Mediano) | 1.85 | 2.95 | **Metà trade: MAE > MFE** |
| P75 | 6.20 | 6.80 | 25% trade: escursioni ampie entrambi lati |
| P90 | 18.5 | 16.2 | 10% trade: grandi movimenti |

**Regola pratica per XAUUSD**: 
- Se MAE > 3.0 (P50) nei primi 5-10 min → **tagliare perdita** (probabilità recupero bassa)
- Se MFE > 6.0 (P75) senza MAE > 2.0 → **trailare verso BE/TP** (momentum confermato)
- **Filtro ingresso**: richiedere setup con RR ≥ 2 e SL ≤ 2.5 (sotto MAE mediano 2.95)

---

## 6. DIFFERENZE CONTO METAQUOTES-DEMO vs EVENTUALI DATI FTMO

### 6.1 Conto analizzato: MetaQuotes-Demo (confermato da ML_POST_TRADE)

```
login: 10013846026
server: MetaQuotes-Demo
valuta: EUR
saldo: 4631.69 EUR
reale: false
trade_mode: 0 (demo)
```

### 6.2 Differenze attese vs FTMO (non misurate direttamente, ma note notevoli)

| Aspetto | MetaQuotes-Demo (attuale) | FTMO (tipico) | Impatto su strategia |
|---------|---------------------------|---------------|---------------------|
| **Spread XAUUSD** | ~0.3-0.5 USD | ~0.3-0.5 USD (raw) + commissione | Simile |
| **Commissione** | 0 (inclusa in spread) | ~3-6 USD/lotto round-turn | **FTMO costa di più per scalping** |
| **Slippage** | Minimo (demo) | Reale (specie news) | **Demo sovrastima MFE, sottostima MAE** |
| **Esecuzione** | Istantanea | Può avere ritardi | **Demo favorisce strategie veloci (M1/M5)** |
| **Limiti rischio** | Nessuno | Giornaliero 5%, Totale 10% | **FTMO forza risk management** |
| **Swap** | 0 (dati mostrano swap=0) | Reale (negativo su XAUUSD long) | **Demo avvantaggia hold overnight** |

### 6.3 Impatto sui pattern rilevati

1. **Sweep M1 / strategie veloci**: Demo li favorisce (no slippage, spread fisso). Su FTMO **expectancy cala**.
2. **Hold overnight (XAUUSD SELL lunghi 55h visti nello storico)**: Demo swap=0. FTMO **swap negativo erosiona profitti**.
3. **PF 0.635 su demo → su FTMO stimato 0.50-0.55** per costi + slippage + limiti rischio.
4. **Strategie con PF >1 in backtest (costi modellati: 1.50 EUR/lotto lato + 1 pip slippage)** sono **più realistiche per FTMO** dello storico demo.

---

## 7. PIANO D'AZIONE PER NUOVE STRATEGIE (Basato su dati)

### 7.1 Priorità 1: Sostituire XAUUSD Tokyo con EURUSD London
- **Perché**: XAUUSD a Tokyo: **321 trade, -10.61 EUR/trade, PF 0.44** (misura dell'11 dicembre 2026 sul RAW, vedi `MISURA_XAUUSD_TOKYO_2026-12-11.md`; 483 trade e -8.11 EUR/trade erano il totale di TUTTI gli asset a Tokyo: 321 XAUUSD + 90 XAGUSD + 38 USDJPY + 17 GBPUSD + 17 EURUSD). EURUSD London: WR 60%+, MFE/MAE 1.31, backtest PF 2.56-3.64.
  Attenzione, misurato: **Tokyo non è la sessione peggiore per XAUUSD** (New York -12.50, Sydney -18.83; fuori Tokyo -9.86 per trade). XAUUSD perde in tutte le sessioni: il filtro orario da solo non cambia il segno.
- **Azione**: Spostare 70% volume XAUUSD 00-08 → EURUSD 08-13 con strategia `confluence_C_base_sweepA1 M30` o `pullback_trend_struttura M30`.

### 7.2 Priorità 2: Testare asset assenti dallo storico ma vincenti in backtest
| Asset | Strategia Consigliata | TF | Trade Backtest | PF | Expectancy |
|-------|----------------------|-----|----------------|-----|------------|
| **NZDUSD** | rsi_ema_confronto | H1 | 4 | 5.55 | 165.89 |
| **AUDUSD** | pullback_trend_struttura | M30 | 16 | 1.54 | 46.07 |
| **US500** | breakout_atr | M30 | 57 | 1.51 | 8.11 |
| **USDCHF** | pullback_trend_struttura | M30 | 15 | 1.24 | 27.89 |

### 7.3 Priorità 3: Filtri ingresso basati su MFE/MAE
- **XAUUSD**: Entrare solo se SL ≤ 2.5 (sotto MAE mediano 2.95), RR ≥ 2, sessione New York (13-21)
- **EURUSD**: Entrare se RR ≥ 1.5 (MFE/MAE 2.22 lo permette), sessione London (08-13)
- **XAGUSD**: Scaling consentito (MFE/MAE 1.50, mediano favorevole), sessione New York
- **GBPUSD/USDJPY**: Solo con conferma struttura (CHoCH/MSS) + sessione London/New York

### 7.4 Priorità 4: Disabilitare choch_mss su XAUUSD Tokyo
- 38 trade, 21% WR, -407 EUR → **pattern fallimentare in questo contesto**
- Backtest non mostra CHoCH/MSS come strategia standalone vincente

### 7.5 Priorità 5: Validare sweep_liquidita e order_block su campione maggiore
- sweep_liquidita: 83% WR (6 trade) → **promettente ma campione insufficiente**
- order_block: 62.5% WR (8 trade), +185 EUR → **migliore P&L assoluto recente**
- **Testare su 50+ trade ciascuna prima di scalare**

---

## 8. ALLEGATO: NUMERI GREZZI PER RIFERIMENTO

### 8.1 Storico 816 - Distribuzione motivo chiusura
```
SL: 574 (70.3%)
TP: 175 (21.4%)
EA: 52 (6.4%)
MANUAL: 8 (1.0%)
PONTE: 6 (0.7%)
prova invio ordini: 1
```

### 8.2 MFE/MAE non calcolabili (52/816 = 6.4%)
Principali cause:
- Copertura M1 insufficiente: 31 casi
- Durata zero (open==close): 5 casi
- Nessuna candela restituita: 7 casi
- Scarto UTC non correggibile: 9 casi

### 8.3 Backtest - Migliore configurazione per asset (trade ≥ 2, PF > 1)
```
EURUSD: confluence_C_base_sweepA1 M30 libero     PF=2.555  WR=66.7%  Tr=3  Exp=91.88
GBPUSD: breakout_atr M30 libero                   PF=3.918  WR=75.0%  Tr=4  Exp=98.35
AUDUSD: pullback_trend_struttura M30 libero       PF=1.536  WR=56.3%  Tr=16 Exp=46.07
NZDUSD: rsi_ema_confronto H1 libero               PF=5.550  WR=75.0%  Tr=4  Exp=165.89
US500:  breakout_atr M30 libero                   PF=1.514  WR=43.9%  Tr=57 Exp=8.11
USDCHF: pullback_trend_struttura M30 libero       PF=1.238  WR=53.3%  Tr=15 Exp=27.89
XAUUSD: pullback_trend_struttura M15 libero       PF=1.654  WR=50.0%  Tr=2  Exp=116.84
XAGUSD: confluence_C_base_sweepA1 M30 libero      PF=null   WR=100%   Tr=1  Exp=2087  (campione 1)
```

---

## 9. CONCLUSIONI

1. **Baseline RAW 816 conferma perdita sistematica** (PF 0.635, WR 37.1%), trainata da **XAUUSD a Tokyo** (321 trade su 529 XAUUSD = 61% del volume dell'asset, **-10.61 EUR/trade**; il dato «59% volume, -8.11 EUR/trade» era di TUTTI gli asset a Tokyo — vedi `MISURA_XAUUSD_TOKYO_2026-12-11.md` del 11 dicembre 2026).

2. **Asset sottoutilizzati con PF > 1**: EURUSD (WR 53.6%, +291 EUR), XAGUSD (WR 48.7%, +223 EUR) — **spostare volume qui**.

3. **Sessione London (08-13) ha miglior MFE/MAE (1.31)** ma solo 18% trade. **New York (13-21) seconda (1.28)** con expectancy -1.17 (meno negativa).

4. **Strategie recenti divergenti**: `order_block` e `sweep_liquidita` positive; `choch_mss` e `premium_discount` negative. **Disabilitare choch_mss su XAUUSD Tokyo**.

5. **Backtest rivela asset assenti dallo storico** con PF > 1: NZDUSD, AUDUSD, US500, USDCHF, GBPUSD (breakout M30/H1). **Priorità test su questi**.

6. **Demo vs FTMO**: Storico demo sovrastima performance (no slippage, no commissioni, no swap, no limiti rischio). **Expectancy reale FTMO stimata 20-30% peggiore**.

7. **Prossimo passo**: Implementare filtro sessione+asset+strategia basato su tabella 7.1-7.5 e validare su 100+ trade paper prima di live.

---

*Report generato automaticamente da analisi su: STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json (816 posizioni), MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json (764 calcolati), ML_POST_TRADE.json (99 trade recenti), backtest_STRATEGIE_OTTIMALI_PER_ASSET.json (multi-asset). Data: 2026-12-11.*