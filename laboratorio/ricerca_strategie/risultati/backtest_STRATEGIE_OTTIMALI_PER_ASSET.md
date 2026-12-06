# Strategie ottimali PER ASSET (prove separate)

Generato: 2026-12-05T18:08:18.815899+00:00

- **NESSUN ordine reale.** Backtest simulato su dati storici/ponte.
- Ogni asset riportato separatamente. Lungo (`csv_storico`) e ponte corto OOS 2026 (`ponte_2026`) **separati**.
- TF: M15,M30,H1 | Sessione: NY 13:00-21:00 UTC (proxy fisso, no DST) | RR=2.0 | one_position=true
- Costi: modello `motore_multi_asset` (commissione 1.50 EUR/lotto/lato + slippage 1 pip/lato, pip_size da manifesto). Nota richiesta originale: `costo 0.20`; usato modello multi-asset per correttezza per-asset.
- Sizing: `dimensione` = contract size per 1 lotto (FX=100000, XAU=100, XAG=5000, indici=1), lotti=1. **PnL etichettato EUR dal motore ma senza conversione FX** (per coppie USD-quotate è ~USD; per JPY cross sovrastimato; per indici punti). Confronto valido SOLO intra-asset.
- Rischio richiesto 0.5% compounding 10k EUR: **NON modellato** (dimensione fissa). Limite.
- Modi: `libero` / `prop_firm_prudente` (5% giorn., 10% totale).

## Strategie testate
- **confluence_C_base_sweepA1**: Trend EMA50/200 + sessione NY 13-21 UTC + pullback EMA20 (zona 0.2*ATR14) + ripresa + sweep A1 proxy (ultime 20 barre). Stop = min/max swing5-0.3*ATR e sweep-wick-0.3*ATR.
- **pullback_trend_struttura**: Trend EMA50/200 + sessione NY 13-21 UTC + pullback EMA20 (zona 0.2*ATR14) + candela ripresa. Stop swing5 +/- 0.3*ATR14. (Stessa base di Confluence A, con sessione NY esplicita.)
- **breakout_atr**: Sessione NY 13-21 UTC + breakout Donchian 20 (close > max high prev 20 / < min low prev 20). Stop 1.5*ATR(14).
- **rsi_ema_confronto**: CONFRONTO: trend EMA200 + RSI(14) cross da oversold(30)/overbought(70) in sessione NY. Stop swing5 +/- 0.3*ATR14.

## LUNGO (csv_storico)

### EURUSD (csv_storico, pip=0.0001, barre M1=372024)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 1 trade):** confluence_C_base_sweepA1 | TF M30 | modo libero | trade=3 | PF=2.555 | exp=91.8833 | PnL=275.65 | DD%=3.36 | DDgg%=2.93 | win%=66.67 | mesi+=1/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| confluence_C_base_sweepA1 | M30 | libero | 3 | 66.67 | 2.555 | 91.8833 | 275.65 | 3.36 | 2.93 | 1/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 3 | 66.67 | 2.555 | 91.8833 | 275.65 | 3.36 | 2.93 | 1/1 | True |
| pullback_trend_struttura | M30 | libero | 2 | 50.00 | 2.419 | 125.7450 | 251.49 | 3.39 | 1.77 | 1/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 2 | 50.00 | 2.419 | 125.7450 | 251.49 | 3.39 | 1.77 | 1/1 | True |
| breakout_atr | M30 | libero | 2 | 100.00 | n/a | 231.3450 | 462.69 | 1.53 | 0.49 | 1/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 2 | 100.00 | n/a | 231.3450 | 462.69 | 1.53 | 0.49 | 1/1 | True |
| breakout_atr | M15 | libero | 2 | 100.00 | n/a | 315.9950 | 631.99 | 1.53 | 1.26 | 1/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 2 | 100.00 | n/a | 315.9950 | 631.99 | 1.53 | 1.26 | 1/1 | True |
| breakout_atr | H1 | libero | 2 | 100.00 | n/a | 481.1400 | 962.28 | 3.63 | 1.95 | 1/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 2 | 100.00 | n/a | 481.1400 | 962.28 | 3.63 | 1.95 | 1/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 100.00 | n/a | 393.0000 | 393.00 | 2.91 | 0.99 | 1/1 | True |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 393.0000 | 393.00 | 2.91 | 0.99 | 1/1 | True |
| pullback_trend_struttura | M15 | libero | 1 | 100.00 | n/a | 305.0000 | 305.00 | 2.53 | 1.86 | 1/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 305.0000 | 305.00 | 2.53 | 1.86 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 1 | 100.00 | n/a | 328.0000 | 328.00 | 2.53 | 2.08 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 328.0000 | 328.00 | 2.53 | 2.08 | 1/1 | True |
| rsi_ema_confronto | M15 | libero | 2 | 0.00 | 0.000 | -183.9900 | -367.98 | 5.15 | 2.59 | 0/2 | True |
| rsi_ema_confronto | M15 | prop_firm_prudente | 2 | 0.00 | 0.000 | -183.9900 | -367.98 | 5.15 | 2.59 | 0/2 | True |
| pullback_trend_struttura | H1 | libero | 2 | 0.00 | 0.000 | -247.3150 | -494.63 | 7.23 | 2.58 | 0/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 2 | 0.00 | 0.000 | -247.3150 | -494.63 | 7.23 | 2.58 | 0/1 | True |
| rsi_ema_confronto | H1 | libero | 2 | 0.00 | 0.000 | -294.5400 | -589.08 | 6.86 | 4.32 | 0/2 | True |
| rsi_ema_confronto | H1 | prop_firm_prudente | 2 | 0.00 | 0.000 | -294.5400 | -589.08 | 6.86 | 4.32 | 0/2 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 0.00 | 0.000 | -325.0000 | -325.00 | 5.13 | 1.85 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -325.0000 | -325.00 | 5.13 | 1.85 | 0/1 | True |

### USDJPY (csv_storico, pip=0.01, barre M1=371643)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 1 trade):** breakout_atr | TF H1 | modo libero | trade=1 | PF=n/a | exp=1197.0000 | PnL=1197.00 | DD%=10.03 | DDgg%=0.00 | win%=100.00 | mesi+=1/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_atr | H1 | libero | 1 | 100.00 | n/a | 1197.0000 | 1197.00 | 10.03 | 0.00 | 1/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 1197.0000 | 1197.00 | 10.03 | 0.00 | 1/1 | True |
| rsi_ema_confronto | H1 | libero | 1 | 100.00 | n/a | 297.0000 | 297.00 | 10.03 | 0.00 | 1/1 | True |
| rsi_ema_confronto | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 297.0000 | 297.00 | 10.03 | 0.00 | 1/1 | True |
| breakout_atr | M30 | libero | 1 | 0.00 | 0.000 | -1703.0000 | -1703.00 | 17.03 | 17.03 | 0/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -1703.0000 | -1703.00 | 17.03 | 17.03 | 0/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -2203.0000 | -2203.00 | 22.03 | 22.03 | 0/1 | True |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2203.0000 | -2203.00 | 22.03 | 22.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 1 | 0.00 | 0.000 | -2303.0000 | -2303.00 | 23.03 | 23.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2303.0000 | -2303.00 | 23.03 | 23.03 | 0/1 | True |
| pullback_trend_struttura | M15 | libero | 1 | 0.00 | 0.000 | -2303.0000 | -2303.00 | 23.03 | 23.03 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2303.0000 | -2303.00 | 23.03 | 23.03 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 0.00 | 0.000 | -2303.0000 | -2303.00 | 23.03 | 23.03 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2303.0000 | -2303.00 | 23.03 | 23.03 | 0/1 | True |
| pullback_trend_struttura | H1 | libero | 1 | 0.00 | 0.000 | -2303.0000 | -2303.00 | 23.03 | 23.03 | 0/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2303.0000 | -2303.00 | 23.03 | 23.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | libero | 1 | 0.00 | 0.000 | -4403.0000 | -4403.00 | 44.03 | 44.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -4403.0000 | -4403.00 | 44.03 | 44.03 | 0/1 | True |
| pullback_trend_struttura | M30 | libero | 1 | 0.00 | 0.000 | -4403.0000 | -4403.00 | 44.03 | 44.03 | 0/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -4403.0000 | -4403.00 | 44.03 | 44.03 | 0/1 | True |
| rsi_ema_confronto | M15 | libero | 1 | 0.00 | 0.000 | -4503.0000 | -4503.00 | 45.03 | 45.03 | 0/1 | True |
| rsi_ema_confronto | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -4503.0000 | -4503.00 | 45.03 | 45.03 | 0/1 | True |
| breakout_atr | M15 | libero | 1 | 0.00 | 0.000 | -4603.0000 | -4603.00 | 46.03 | 46.03 | 0/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -4603.0000 | -4603.00 | 46.03 | 46.03 | 0/1 | True |

### XAUUSD (csv_storico, pip=0.01, barre M1=1372863)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 1 trade):** pullback_trend_struttura | TF M15 | modo libero | trade=2 | PF=1.654 | exp=116.8350 | PnL=233.67 | DD%=3.57 | DDgg%=3.57 | win%=50.00 | mesi+=1/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| pullback_trend_struttura | M15 | libero | 2 | 50.00 | 1.654 | 116.8350 | 233.67 | 3.57 | 3.57 | 1/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 2 | 50.00 | 1.654 | 116.8350 | 233.67 | 3.57 | 3.57 | 1/1 | True |
| rsi_ema_confronto | M15 | libero | 2 | 50.00 | 1.385 | 56.7900 | 113.58 | 4.06 | 2.95 | 1/2 | True |
| rsi_ema_confronto | M15 | prop_firm_prudente | 2 | 50.00 | 1.385 | 56.7900 | 113.58 | 4.06 | 2.95 | 1/2 | True |
| rsi_ema_confronto | M30 | libero | 1 | 100.00 | n/a | 466.6000 | 466.60 | 1.22 | 0.38 | 1/1 | True |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 466.6000 | 466.60 | 1.22 | 0.38 | 1/1 | True |
| breakout_atr | M30 | libero | 1 | 100.00 | n/a | 566.0000 | 566.00 | 1.92 | 0.00 | 1/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 566.0000 | 566.00 | 1.92 | 0.00 | 1/1 | True |
| breakout_atr | M15 | libero | 1 | 100.00 | n/a | 547.3200 | 547.32 | 1.61 | 0.50 | 1/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 547.3200 | 547.32 | 1.61 | 0.50 | 1/1 | True |
| rsi_ema_confronto | H1 | libero | 1 | 100.00 | n/a | 322.1000 | 322.10 | 4.11 | 2.28 | 1/1 | True |
| rsi_ema_confronto | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 322.1000 | 322.10 | 4.11 | 2.28 | 1/1 | True |
| breakout_atr | H1 | libero | 1 | 100.00 | n/a | 283.3000 | 283.30 | 4.13 | 2.38 | 1/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 283.3000 | 283.30 | 4.13 | 2.38 | 1/1 | True |
| pullback_trend_struttura | H1 | libero | 2 | 0.00 | 0.000 | -416.1150 | -832.23 | 8.70 | 5.68 | 0/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 2 | 0.00 | 0.000 | -416.1150 | -832.23 | 8.70 | 5.68 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 1 | 0.00 | 0.000 | -291.0000 | -291.00 | 5.44 | 2.91 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -291.0000 | -291.00 | 5.44 | 2.91 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 0.00 | 0.000 | -442.0000 | -442.00 | 5.42 | 4.42 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -442.0000 | -442.00 | 5.42 | 4.42 | 0/1 | True |
| pullback_trend_struttura | M30 | libero | 1 | 0.00 | 0.000 | -581.8500 | -581.85 | 5.82 | 5.82 | 0/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -581.8500 | -581.85 | 5.82 | 5.82 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | libero | 1 | 0.00 | 0.000 | -599.1500 | -599.15 | 5.99 | 5.99 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -599.1500 | -599.15 | 5.99 | 5.99 | 0/1 | True |

## PONTE CORTO OOS 2026 (ponte_2026)

### AUDUSD (ponte_2026, pip=0.0001, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** pullback_trend_struttura | TF M30 | modo libero | trade=16 | PF=1.536 | exp=46.0719 | PnL=737.15 | DD%=7.54 | DDgg%=3.34 | win%=56.25 | mesi+=2/2 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| pullback_trend_struttura | M30 | libero | 16 | 56.25 | 1.536 | 46.0719 | 737.15 | 7.54 | 3.34 | 2/2 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 16 | 56.25 | 1.536 | 46.0719 | 737.15 | 7.54 | 3.34 | 2/2 | True |
| breakout_atr | M15 | libero | 21 | 23.81 | 0.393 | -39.8324 | -836.48 | 10.25 | 2.02 | 0/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 21 | 23.81 | 0.393 | -39.8324 | -836.48 | 10.25 | 2.02 | 0/1 | True |
| pullback_trend_struttura | M15 | libero | 17 | 23.53 | 0.533 | -38.1024 | -647.74 | 6.67 | 4.02 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 17 | 23.53 | 0.533 | -38.1024 | -647.74 | 6.67 | 4.02 | 0/1 | True |
| breakout_atr | M30 | libero | 14 | 21.43 | 0.386 | -51.0907 | -715.27 | 10.17 | 3.54 | 0/2 | True |
| breakout_atr | M30 | prop_firm_prudente | 14 | 21.43 | 0.386 | -51.0907 | -715.27 | 10.17 | 3.54 | 0/2 | True |
| confluence_C_base_sweepA1 | M30 | libero | 8 | 37.50 | 0.906 | -9.1900 | -73.52 | 6.40 | 4.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 8 | 37.50 | 0.906 | -9.1900 | -73.52 | 6.40 | 4.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 2 | 50.00 | 3.607 | 116.0100 | 232.02 | 2.74 | 2.14 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 2 | 50.00 | 3.607 | 116.0100 | 232.02 | 2.74 | 2.14 | 1/1 | True |
| pullback_trend_struttura | H1 | libero | 5 | 40.00 | 1.070 | 9.6480 | 48.24 | 7.90 | 3.83 | 1/2 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 5 | 40.00 | 1.070 | 9.6480 | 48.24 | 7.90 | 3.83 | 1/2 | True |
| breakout_atr | H1 | libero | 9 | 11.11 | 0.189 | -105.3133 | -947.82 | 10.15 | 2.84 | 0/2 | True |
| breakout_atr | H1 | prop_firm_prudente | 9 | 11.11 | 0.189 | -105.3133 | -947.82 | 10.15 | 2.84 | 0/2 | True |
| rsi_ema_confronto | M15 | libero | 1 | 100.00 | n/a | 15.0000 | 15.00 | 0.66 | 0.50 | 1/1 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 15.0000 | 15.00 | 0.66 | 0.50 | 1/1 | False |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -136.2600 | -136.26 | 1.73 | 1.32 | 0/1 | False |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -136.2600 | -136.26 | 1.73 | 1.32 | 0/1 | False |
| rsi_ema_confronto | H1 | libero | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 0.00 | 0.000 | -136.0000 | -136.00 | 5.18 | 4.06 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -136.0000 | -136.00 | 5.18 | 4.06 | 0/1 | True |

### EURGBP (ponte_2026, pip=0.0001, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** breakout_atr | TF M30 | modo libero | trade=27 | PF=0.589 | exp=-24.2400 | PnL=-654.48 | DD%=9.66 | DDgg%=2.54 | win%=33.33 | mesi+=0/2 | challenge_fallita=False

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_atr | M30 | libero | 27 | 33.33 | 0.589 | -24.2400 | -654.48 | 9.66 | 2.54 | 0/2 | False |
| breakout_atr | M30 | prop_firm_prudente | 27 | 33.33 | 0.589 | -24.2400 | -654.48 | 9.66 | 2.54 | 0/2 | False |
| pullback_trend_struttura | M15 | libero | 37 | 35.14 | 0.570 | -22.0551 | -816.04 | 10.14 | 2.26 | 0/2 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 37 | 35.14 | 0.570 | -22.0551 | -816.04 | 10.14 | 2.26 | 0/2 | True |
| confluence_C_base_sweepA1 | M15 | libero | 20 | 25.00 | 0.457 | -38.6285 | -772.57 | 10.20 | 1.70 | 0/2 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 20 | 25.00 | 0.457 | -38.6285 | -772.57 | 10.20 | 1.70 | 0/2 | True |
| breakout_atr | H1 | libero | 17 | 29.41 | 0.601 | -29.2041 | -496.47 | 10.23 | 2.02 | 1/2 | True |
| breakout_atr | H1 | prop_firm_prudente | 17 | 29.41 | 0.601 | -29.2041 | -496.47 | 10.23 | 2.02 | 1/2 | True |
| pullback_trend_struttura | M30 | libero | 17 | 29.41 | 0.575 | -32.0806 | -545.37 | 10.15 | 3.93 | 1/2 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 17 | 29.41 | 0.575 | -32.0806 | -545.37 | 10.15 | 3.93 | 1/2 | True |
| breakout_atr | M15 | libero | 21 | 19.05 | 0.230 | -44.4562 | -933.58 | 10.15 | 2.26 | 0/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 21 | 19.05 | 0.230 | -44.4562 | -933.58 | 10.15 | 2.26 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | libero | 14 | 28.57 | 0.491 | -55.5321 | -777.45 | 10.20 | 2.94 | 0/2 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 14 | 28.57 | 0.491 | -55.5321 | -777.45 | 10.20 | 2.94 | 0/2 | True |
| pullback_trend_struttura | H1 | libero | 11 | 27.27 | 0.537 | -48.2255 | -530.48 | 10.36 | 2.19 | 1/2 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 11 | 27.27 | 0.537 | -48.2255 | -530.48 | 10.36 | 2.19 | 1/2 | True |
| confluence_C_base_sweepA1 | H1 | libero | 6 | 33.33 | 0.703 | -40.2650 | -241.59 | 8.00 | 4.52 | 1/2 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 6 | 33.33 | 0.703 | -40.2650 | -241.59 | 8.00 | 4.52 | 1/2 | True |
| rsi_ema_confronto | M15 | libero | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | M30 | libero | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | M30 | prop_firm_prudente | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | H1 | libero | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |

### EURJPY (ponte_2026, pip=0.01, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 1 trade):** breakout_atr | TF H1 | modo libero | trade=1 | PF=n/a | exp=4997.0000 | PnL=4997.00 | DD%=10.03 | DDgg%=0.00 | win%=100.00 | mesi+=1/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_atr | H1 | libero | 1 | 100.00 | n/a | 4997.0000 | 4997.00 | 10.03 | 0.00 | 1/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 4997.0000 | 4997.00 | 10.03 | 0.00 | 1/1 | True |
| breakout_atr | M15 | libero | 1 | 100.00 | n/a | 2797.0000 | 2797.00 | 10.03 | 0.00 | 1/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 2797.0000 | 2797.00 | 10.03 | 0.00 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 1 | 100.00 | n/a | 497.0000 | 497.00 | 10.03 | 4.00 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 497.0000 | 497.00 | 10.03 | 4.00 | 1/1 | True |
| pullback_trend_struttura | M15 | libero | 1 | 100.00 | n/a | 497.0000 | 497.00 | 10.03 | 4.00 | 1/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 497.0000 | 497.00 | 10.03 | 4.00 | 1/1 | True |
| rsi_ema_confronto | M15 | libero | 1 | 0.00 | 0.000 | -1803.0000 | -1803.00 | 18.03 | 18.03 | 0/1 | True |
| rsi_ema_confronto | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -1803.0000 | -1803.00 | 18.03 | 18.03 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 0.00 | 0.000 | -2103.0000 | -2103.00 | 21.03 | 21.03 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2103.0000 | -2103.00 | 21.03 | 21.03 | 0/1 | True |
| pullback_trend_struttura | H1 | libero | 1 | 0.00 | 0.000 | -2103.0000 | -2103.00 | 21.03 | 21.03 | 0/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2103.0000 | -2103.00 | 21.03 | 21.03 | 0/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -2203.0000 | -2203.00 | 22.03 | 22.03 | 0/1 | True |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2203.0000 | -2203.00 | 22.03 | 22.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | libero | 1 | 0.00 | 0.000 | -2403.0000 | -2403.00 | 24.03 | 24.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2403.0000 | -2403.00 | 24.03 | 24.03 | 0/1 | True |
| pullback_trend_struttura | M30 | libero | 1 | 0.00 | 0.000 | -2403.0000 | -2403.00 | 24.03 | 24.03 | 0/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2403.0000 | -2403.00 | 24.03 | 24.03 | 0/1 | True |
| rsi_ema_confronto | H1 | libero | 1 | 0.00 | 0.000 | -5103.0000 | -5103.00 | 51.03 | 51.03 | 0/1 | True |
| rsi_ema_confronto | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -5103.0000 | -5103.00 | 51.03 | 51.03 | 0/1 | True |
| breakout_atr | M30 | libero | 1 | 0.00 | 0.000 | -5503.0000 | -5503.00 | 55.03 | 55.03 | 0/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -5503.0000 | -5503.00 | 55.03 | 55.03 | 0/1 | True |

### EURUSD (ponte_2026, pip=0.0001, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** breakout_atr | TF M15 | modo libero | trade=17 | PF=0.476 | exp=-47.1229 | PnL=-801.09 | DD%=10.15 | DDgg%=4.13 | win%=23.53 | mesi+=0/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_atr | M15 | libero | 17 | 23.53 | 0.476 | -47.1229 | -801.09 | 10.15 | 4.13 | 0/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 17 | 23.53 | 0.476 | -47.1229 | -801.09 | 10.15 | 4.13 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 2 | 50.00 | 3.642 | 156.6900 | 313.38 | 3.22 | 1.95 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 2 | 50.00 | 3.642 | 156.6900 | 313.38 | 3.22 | 1.95 | 1/1 | True |
| pullback_trend_struttura | M15 | libero | 7 | 14.29 | 0.292 | -95.5371 | -668.76 | 8.43 | 2.69 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 7 | 14.29 | 0.292 | -95.5371 | -668.76 | 8.43 | 2.69 | 0/1 | True |
| breakout_atr | M30 | libero | 6 | 0.00 | 0.000 | -144.5417 | -867.25 | 10.16 | 3.70 | 0/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 6 | 0.00 | 0.000 | -144.5417 | -867.25 | 10.16 | 3.70 | 0/1 | True |
| breakout_atr | H1 | libero | 5 | 0.00 | 0.000 | -174.1680 | -870.84 | 10.18 | 3.30 | 0/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 5 | 0.00 | 0.000 | -174.1680 | -870.84 | 10.18 | 3.30 | 0/1 | True |
| rsi_ema_confronto | M15 | libero | 4 | 50.00 | 1.026 | 1.4200 | 5.68 | 3.96 | 3.02 | 1/2 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 4 | 50.00 | 1.026 | 1.4200 | 5.68 | 3.96 | 3.02 | 1/2 | False |
| pullback_trend_struttura | M30 | libero | 4 | 50.00 | 0.880 | -13.1950 | -52.78 | 6.61 | 2.06 | 0/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 4 | 50.00 | 0.880 | -13.1950 | -52.78 | 6.61 | 2.06 | 0/1 | True |
| rsi_ema_confronto | H1 | libero | 2 | 100.00 | n/a | 285.0700 | 570.14 | 3.04 | 1.83 | 1/1 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 2 | 100.00 | n/a | 285.0700 | 570.14 | 3.04 | 1.83 | 1/1 | False |
| confluence_C_base_sweepA1 | M30 | libero | 4 | 0.00 | 0.000 | -223.0775 | -892.31 | 9.07 | 2.75 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 4 | 0.00 | 0.000 | -223.0775 | -892.31 | 9.07 | 2.75 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 100.00 | n/a | 229.0000 | 229.00 | 3.63 | 1.64 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 229.0000 | 229.00 | 3.63 | 1.64 | 1/1 | True |
| pullback_trend_struttura | H1 | libero | 3 | 0.00 | 0.000 | -232.4167 | -697.25 | 7.84 | 5.15 | 0/2 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 3 | 0.00 | 0.000 | -232.4167 | -697.25 | 7.84 | 5.15 | 0/2 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -162.1000 | -162.10 | 1.63 | 1.62 | 0/1 | False |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -162.1000 | -162.10 | 1.63 | 1.62 | 0/1 | False |

### GBPJPY (ponte_2026, pip=0.01, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 1 trade):** breakout_atr | TF H1 | modo libero | trade=1 | PF=n/a | exp=2497.0000 | PnL=2497.00 | DD%=10.03 | DDgg%=0.00 | win%=100.00 | mesi+=1/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_atr | H1 | libero | 1 | 100.00 | n/a | 2497.0000 | 2497.00 | 10.03 | 0.00 | 1/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 2497.0000 | 2497.00 | 10.03 | 0.00 | 1/1 | True |
| breakout_atr | M15 | libero | 1 | 100.00 | n/a | 597.0000 | 597.00 | 10.03 | 0.00 | 1/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 597.0000 | 597.00 | 10.03 | 0.00 | 1/1 | True |
| rsi_ema_confronto | M15 | libero | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | H1 | libero | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| confluence_C_base_sweepA1 | M30 | libero | 1 | 0.00 | 0.000 | -303.0000 | -303.00 | 10.03 | 3.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -303.0000 | -303.00 | 10.03 | 3.03 | 0/1 | True |
| pullback_trend_struttura | M30 | libero | 1 | 0.00 | 0.000 | -303.0000 | -303.00 | 10.03 | 3.03 | 0/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -303.0000 | -303.00 | 10.03 | 3.03 | 0/1 | True |
| pullback_trend_struttura | M15 | libero | 1 | 0.00 | 0.000 | -1603.0000 | -1603.00 | 16.03 | 16.03 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -1603.0000 | -1603.00 | 16.03 | 16.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 1 | 0.00 | 0.000 | -2903.0000 | -2903.00 | 29.03 | 29.03 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -2903.0000 | -2903.00 | 29.03 | 29.03 | 0/1 | True |
| breakout_atr | M30 | libero | 1 | 0.00 | 0.000 | -4103.0000 | -4103.00 | 41.03 | 41.03 | 0/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -4103.0000 | -4103.00 | 41.03 | 41.03 | 0/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -4303.0000 | -4303.00 | 43.03 | 43.03 | 0/1 | True |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -4303.0000 | -4303.00 | 43.03 | 43.03 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 0.00 | 0.000 | -5003.0000 | -5003.00 | 50.03 | 50.03 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -5003.0000 | -5003.00 | 50.03 | 50.03 | 0/1 | True |
| pullback_trend_struttura | H1 | libero | 1 | 0.00 | 0.000 | -5003.0000 | -5003.00 | 50.03 | 50.03 | 0/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -5003.0000 | -5003.00 | 50.03 | 50.03 | 0/1 | True |

### GBPUSD (ponte_2026, pip=0.0001, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** pullback_trend_struttura | TF M15 | modo libero | trade=11 | PF=0.654 | exp=-34.5309 | PnL=-379.84 | DD%=6.77 | DDgg%=2.33 | win%=27.27 | mesi+=0/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| confluence_C_base_sweepA1 | M15 | libero | 3 | 66.67 | 4.398 | 162.5233 | 487.57 | 3.03 | 1.44 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 3 | 66.67 | 4.398 | 162.5233 | 487.57 | 3.03 | 1.44 | 1/1 | True |
| breakout_atr | M15 | libero | 7 | 42.86 | 1.378 | 22.4243 | 156.97 | 4.96 | 2.96 | 1/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 7 | 42.86 | 1.378 | 22.4243 | 156.97 | 4.96 | 2.96 | 1/1 | True |
| breakout_atr | M30 | libero | 4 | 75.00 | 3.918 | 98.3525 | 393.41 | 4.27 | 3.90 | 1/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 4 | 75.00 | 3.918 | 98.3525 | 393.41 | 4.27 | 3.90 | 1/1 | True |
| pullback_trend_struttura | M15 | libero | 11 | 27.27 | 0.654 | -34.5309 | -379.84 | 6.77 | 2.33 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 11 | 27.27 | 0.654 | -34.5309 | -379.84 | 6.77 | 2.33 | 0/1 | True |
| breakout_atr | H1 | libero | 3 | 66.67 | 3.190 | 111.6600 | 334.98 | 4.03 | 1.96 | 1/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 3 | 66.67 | 3.190 | 111.6600 | 334.98 | 4.03 | 1.96 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 2 | 50.00 | 1.167 | 22.3800 | 44.76 | 4.53 | 2.67 | 1/2 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 2 | 50.00 | 1.167 | 22.3800 | 44.76 | 4.53 | 2.67 | 1/2 | True |
| rsi_ema_confronto | H1 | libero | 2 | 50.00 | 1.029 | 3.5800 | 7.16 | 4.26 | 2.10 | 1/2 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 2 | 50.00 | 1.029 | 3.5800 | 7.16 | 4.26 | 2.10 | 1/2 | False |
| rsi_ema_confronto | M15 | libero | 2 | 100.00 | n/a | 250.0600 | 500.12 | 2.60 | 1.00 | 2/2 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 2 | 100.00 | n/a | 250.0600 | 500.12 | 2.60 | 1.00 | 2/2 | False |
| pullback_trend_struttura | M30 | libero | 3 | 0.00 | 0.000 | -158.5700 | -475.71 | 5.20 | 2.39 | 0/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 3 | 0.00 | 0.000 | -158.5700 | -475.71 | 5.20 | 2.39 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | libero | 3 | 0.00 | 0.000 | -163.1833 | -489.55 | 5.35 | 2.39 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 3 | 0.00 | 0.000 | -163.1833 | -489.55 | 5.35 | 2.39 | 0/1 | True |
| pullback_trend_struttura | H1 | libero | 1 | 100.00 | n/a | 327.0000 | 327.00 | 2.60 | 1.56 | 1/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 327.0000 | 327.00 | 2.60 | 1.56 | 1/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -176.6600 | -176.66 | 2.68 | 1.77 | 0/1 | False |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -176.6600 | -176.66 | 2.68 | 1.77 | 0/1 | False |

### NZDUSD (ponte_2026, pip=0.0001, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** breakout_atr | TF M30 | modo libero | trade=20 | PF=1.339 | exp=18.9445 | PnL=378.89 | DD%=7.99 | DDgg%=2.54 | win%=50.00 | mesi+=1/2 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| rsi_ema_confronto | H1 | libero | 4 | 75.00 | 5.550 | 165.8900 | 663.56 | 2.13 | 1.46 | 2/2 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 4 | 75.00 | 5.550 | 165.8900 | 663.56 | 2.13 | 1.46 | 2/2 | False |
| breakout_atr | M30 | libero | 20 | 50.00 | 1.339 | 18.9445 | 378.89 | 7.99 | 2.54 | 1/2 | True |
| breakout_atr | M30 | prop_firm_prudente | 20 | 50.00 | 1.339 | 18.9445 | 378.89 | 7.99 | 2.54 | 1/2 | True |
| breakout_atr | H1 | libero | 11 | 45.45 | 1.361 | 27.1582 | 298.74 | 9.14 | 2.52 | 1/2 | True |
| breakout_atr | H1 | prop_firm_prudente | 11 | 45.45 | 1.361 | 27.1582 | 298.74 | 9.14 | 2.52 | 1/2 | True |
| pullback_trend_struttura | M30 | libero | 21 | 33.33 | 0.883 | -10.3810 | -218.00 | 8.99 | 3.32 | 1/2 | False |
| pullback_trend_struttura | M30 | prop_firm_prudente | 21 | 33.33 | 0.883 | -10.3810 | -218.00 | 8.99 | 3.32 | 1/2 | False |
| pullback_trend_struttura | H1 | libero | 9 | 44.44 | 1.310 | 34.8544 | 313.69 | 8.82 | 3.56 | 1/2 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 9 | 44.44 | 1.310 | 34.8544 | 313.69 | 8.82 | 3.56 | 1/2 | True |
| confluence_C_base_sweepA1 | M15 | libero | 15 | 26.67 | 0.532 | -41.4400 | -621.60 | 10.15 | 2.96 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 15 | 26.67 | 0.532 | -41.4400 | -621.60 | 10.15 | 2.96 | 0/1 | True |
| pullback_trend_struttura | M15 | libero | 16 | 25.00 | 0.438 | -45.8581 | -733.73 | 10.14 | 3.05 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 16 | 25.00 | 0.438 | -45.8581 | -733.73 | 10.14 | 3.05 | 0/1 | True |
| breakout_atr | M15 | libero | 12 | 8.33 | 0.061 | -80.8783 | -970.54 | 10.47 | 3.11 | 0/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 12 | 8.33 | 0.061 | -80.8783 | -970.54 | 10.47 | 3.11 | 0/1 | True |
| rsi_ema_confronto | M15 | libero | 3 | 33.33 | 0.237 | -70.7867 | -212.36 | 4.15 | 1.02 | 0/2 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 3 | 33.33 | 0.237 | -70.7867 | -212.36 | 4.15 | 1.02 | 0/2 | False |
| confluence_C_base_sweepA1 | H1 | libero | 4 | 0.00 | 0.000 | -203.7650 | -815.06 | 10.21 | 3.86 | 0/2 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 4 | 0.00 | 0.000 | -203.7650 | -815.06 | 10.21 | 3.86 | 0/2 | True |
| confluence_C_base_sweepA1 | M30 | libero | 3 | 0.00 | 0.000 | -151.1067 | -453.32 | 8.01 | 4.68 | 0/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 3 | 0.00 | 0.000 | -151.1067 | -453.32 | 8.01 | 4.68 | 0/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -86.0800 | -86.08 | 0.96 | 0.86 | 0/1 | False |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -86.0800 | -86.08 | 0.96 | 0.86 | 0/1 | False |

### US30 (ponte_2026, pip=0.01, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** pullback_trend_struttura | TF M15 | modo libero | trade=12 | PF=0.305 | exp=-74.7942 | PnL=-897.53 | DD%=10.29 | DDgg%=3.72 | win%=16.67 | mesi+=0/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_atr | M15 | libero | 6 | 83.33 | 8.862 | 138.8517 | 833.11 | 3.46 | 2.35 | 1/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 6 | 83.33 | 8.862 | 138.8517 | 833.11 | 3.46 | 2.35 | 1/1 | True |
| pullback_trend_struttura | M15 | libero | 12 | 16.67 | 0.305 | -74.7942 | -897.53 | 10.29 | 3.72 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 12 | 16.67 | 0.305 | -74.7942 | -897.53 | 10.29 | 3.72 | 0/1 | True |
| rsi_ema_confronto | M15 | libero | 5 | 40.00 | 1.088 | 9.9200 | 49.60 | 3.84 | 3.08 | 1/1 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 5 | 40.00 | 1.088 | 9.9200 | 49.60 | 3.84 | 3.08 | 1/1 | False |
| breakout_atr | M30 | libero | 6 | 33.33 | 0.796 | -19.5817 | -117.49 | 5.58 | 4.48 | 0/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 6 | 33.33 | 0.796 | -19.5817 | -117.49 | 5.58 | 4.48 | 0/1 | True |
| pullback_trend_struttura | M30 | libero | 2 | 50.00 | 2.938 | 123.7700 | 247.54 | 2.76 | 2.76 | 1/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 2 | 50.00 | 2.938 | 123.7700 | 247.54 | 2.76 | 2.76 | 1/1 | True |
| rsi_ema_confronto | M30 | libero | 2 | 50.00 | 2.103 | 97.5150 | 195.03 | 3.58 | 3.28 | 1/1 | True |
| rsi_ema_confronto | M30 | prop_firm_prudente | 2 | 50.00 | 2.103 | 97.5150 | 195.03 | 3.58 | 3.28 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 4 | 25.00 | 0.617 | -45.5750 | -182.30 | 5.06 | 2.70 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 4 | 25.00 | 0.617 | -45.5750 | -182.30 | 5.06 | 2.70 | 0/1 | True |
| breakout_atr | H1 | libero | 3 | 100.00 | n/a | 318.8233 | 956.47 | 3.46 | 2.35 | 1/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 3 | 100.00 | n/a | 318.8233 | 956.47 | 3.46 | 2.35 | 1/1 | True |
| confluence_C_base_sweepA1 | M30 | libero | 1 | 100.00 | n/a | 438.9800 | 438.98 | 2.25 | 0.77 | 1/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 438.9800 | 438.98 | 2.25 | 0.77 | 1/1 | True |
| rsi_ema_confronto | H1 | libero | 1 | 100.00 | n/a | 27.5800 | 27.58 | 5.05 | 1.91 | 1/1 | True |
| rsi_ema_confronto | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 27.5800 | 27.58 | 5.05 | 1.91 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 100.00 | n/a | 302.4800 | 302.48 | 4.87 | 3.08 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 302.4800 | 302.48 | 4.87 | 3.08 | 1/1 | True |
| pullback_trend_struttura | H1 | libero | 1 | 100.00 | n/a | 302.4800 | 302.48 | 4.87 | 3.08 | 1/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 302.4800 | 302.48 | 4.87 | 3.08 | 1/1 | True |

### US500 (ponte_2026, pip=0.01, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** breakout_atr | TF M30 | modo libero | trade=57 | PF=1.514 | exp=8.1111 | PnL=462.33 | DD%=1.92 | DDgg%=0.94 | win%=43.86 | mesi+=1/2 | challenge_fallita=False

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_atr | M30 | libero | 57 | 43.86 | 1.514 | 8.1111 | 462.33 | 1.92 | 0.94 | 1/2 | False |
| breakout_atr | M30 | prop_firm_prudente | 57 | 43.86 | 1.514 | 8.1111 | 462.33 | 1.92 | 0.94 | 1/2 | False |
| breakout_atr | H1 | libero | 34 | 44.12 | 1.472 | 10.5779 | 359.65 | 3.04 | 1.41 | 1/2 | False |
| breakout_atr | H1 | prop_firm_prudente | 34 | 44.12 | 1.472 | 10.5779 | 359.65 | 3.04 | 1.41 | 1/2 | False |
| pullback_trend_struttura | M30 | libero | 20 | 40.00 | 1.234 | 4.8275 | 96.55 | 2.34 | 0.72 | 1/2 | False |
| pullback_trend_struttura | M30 | prop_firm_prudente | 20 | 40.00 | 1.234 | 4.8275 | 96.55 | 2.34 | 0.72 | 1/2 | False |
| confluence_C_base_sweepA1 | M30 | libero | 23 | 43.48 | 1.198 | 5.1257 | 117.89 | 3.19 | 0.80 | 1/2 | False |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 23 | 43.48 | 1.198 | 5.1257 | 117.89 | 3.19 | 0.80 | 1/2 | False |
| rsi_ema_confronto | M30 | libero | 5 | 60.00 | 2.988 | 21.5620 | 107.81 | 0.56 | 0.34 | 1/2 | False |
| rsi_ema_confronto | M30 | prop_firm_prudente | 5 | 60.00 | 2.988 | 21.5620 | 107.81 | 0.56 | 0.34 | 1/2 | False |
| breakout_atr | M15 | libero | 89 | 37.08 | 1.012 | 0.1611 | 14.34 | 3.17 | 0.90 | 1/2 | False |
| breakout_atr | M15 | prop_firm_prudente | 89 | 37.08 | 1.012 | 0.1611 | 14.34 | 3.17 | 0.90 | 1/2 | False |
| confluence_C_base_sweepA1 | M15 | libero | 42 | 28.57 | 0.735 | -6.5995 | -277.18 | 3.64 | 1.74 | 0/2 | False |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 42 | 28.57 | 0.735 | -6.5995 | -277.18 | 3.64 | 1.74 | 0/2 | False |
| pullback_trend_struttura | M15 | libero | 45 | 31.11 | 0.658 | -6.5596 | -295.18 | 4.24 | 1.11 | 0/2 | False |
| pullback_trend_struttura | M15 | prop_firm_prudente | 45 | 31.11 | 0.658 | -6.5596 | -295.18 | 4.24 | 1.11 | 0/2 | False |
| confluence_C_base_sweepA1 | H1 | libero | 7 | 28.57 | 1.047 | 2.8043 | 19.63 | 4.12 | 2.06 | 1/2 | False |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 7 | 28.57 | 1.047 | 2.8043 | 19.63 | 4.12 | 2.06 | 1/2 | False |
| pullback_trend_struttura | H1 | libero | 9 | 22.22 | 0.750 | -13.8322 | -124.49 | 5.18 | 1.50 | 0/2 | False |
| pullback_trend_struttura | H1 | prop_firm_prudente | 9 | 22.22 | 0.750 | -13.8322 | -124.49 | 5.18 | 1.50 | 0/2 | False |
| rsi_ema_confronto | M15 | libero | 4 | 0.00 | 0.000 | -28.5575 | -114.23 | 1.60 | 1.14 | 0/1 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 4 | 0.00 | 0.000 | -28.5575 | -114.23 | 1.60 | 1.14 | 0/1 | False |
| rsi_ema_confronto | H1 | libero | 1 | 100.00 | n/a | 71.8400 | 71.84 | 0.49 | 0.16 | 1/1 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 71.8400 | 71.84 | 0.49 | 0.16 | 1/1 | False |

### USDCAD (ponte_2026, pip=0.0001, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** breakout_atr | TF M30 | modo libero | trade=20 | PF=1.091 | exp=8.6185 | PnL=172.37 | DD%=9.65 | DDgg%=3.04 | win%=40.00 | mesi+=1/2 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_atr | M30 | libero | 20 | 40.00 | 1.091 | 8.6185 | 172.37 | 9.65 | 3.04 | 1/2 | True |
| breakout_atr | M30 | prop_firm_prudente | 20 | 40.00 | 1.091 | 8.6185 | 172.37 | 9.65 | 3.04 | 1/2 | True |
| breakout_atr | M15 | libero | 15 | 33.33 | 0.692 | -25.4060 | -381.09 | 10.15 | 3.43 | 0/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 15 | 33.33 | 0.692 | -25.4060 | -381.09 | 10.15 | 3.43 | 0/1 | True |
| rsi_ema_confronto | M30 | libero | 3 | 66.67 | 2.803 | 142.4733 | 427.42 | 6.00 | 4.12 | 1/2 | False |
| rsi_ema_confronto | M30 | prop_firm_prudente | 3 | 66.67 | 2.803 | 142.4733 | 427.42 | 6.00 | 4.12 | 1/2 | False |
| confluence_C_base_sweepA1 | M15 | libero | 2 | 50.00 | 2.601 | 138.8100 | 277.62 | 3.59 | 1.73 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 2 | 50.00 | 2.601 | 138.8100 | 277.62 | 3.59 | 1.73 | 1/1 | True |
| pullback_trend_struttura | H1 | libero | 2 | 50.00 | 1.378 | 42.0950 | 84.19 | 4.39 | 1.98 | 1/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 2 | 50.00 | 1.378 | 42.0950 | 84.19 | 4.39 | 1.98 | 1/1 | True |
| breakout_atr | H1 | libero | 3 | 33.33 | 0.613 | -47.0233 | -141.07 | 5.13 | 2.90 | 0/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 3 | 33.33 | 0.613 | -47.0233 | -141.07 | 5.13 | 2.90 | 0/1 | True |
| rsi_ema_confronto | M15 | libero | 3 | 100.00 | n/a | 197.4467 | 592.34 | 1.23 | 0.43 | 2/2 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 3 | 100.00 | n/a | 197.4467 | 592.34 | 1.23 | 0.43 | 2/2 | False |
| pullback_trend_struttura | M15 | libero | 3 | 100.00 | n/a | 232.4133 | 697.24 | 2.55 | 2.43 | 1/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 3 | 100.00 | n/a | 232.4133 | 697.24 | 2.55 | 2.43 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 3 | 33.33 | 0.412 | -146.2800 | -438.84 | 9.62 | 4.12 | 0/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 3 | 33.33 | 0.412 | -146.2800 | -438.84 | 9.62 | 4.12 | 0/1 | True |
| pullback_trend_struttura | M30 | libero | 2 | 100.00 | n/a | 270.6250 | 541.25 | 2.75 | 1.89 | 1/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 2 | 100.00 | n/a | 270.6250 | 541.25 | 2.75 | 1.89 | 1/1 | True |
| confluence_C_base_sweepA1 | M30 | libero | 1 | 100.00 | n/a | 615.0000 | 615.00 | 2.97 | 2.27 | 1/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 615.0000 | 615.00 | 2.97 | 2.27 | 1/1 | True |
| rsi_ema_confronto | H1 | libero | 2 | 0.00 | 0.000 | -310.5650 | -621.13 | 8.26 | 4.12 | 0/2 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 2 | 0.00 | 0.000 | -310.5650 | -621.13 | 8.26 | 4.12 | 0/2 | False |

### USDCHF (ponte_2026, pip=0.0001, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 10 trade):** pullback_trend_struttura | TF M30 | modo libero | trade=15 | PF=1.238 | exp=27.8940 | PnL=418.41 | DD%=8.47 | DDgg%=3.48 | win%=53.33 | mesi+=1/2 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| pullback_trend_struttura | M30 | libero | 15 | 53.33 | 1.238 | 27.8940 | 418.41 | 8.47 | 3.48 | 1/2 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 15 | 53.33 | 1.238 | 27.8940 | 418.41 | 8.47 | 3.48 | 1/2 | True |
| confluence_C_base_sweepA1 | M30 | libero | 11 | 45.45 | 0.925 | -9.4955 | -104.45 | 7.79 | 3.34 | 1/2 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 11 | 45.45 | 0.925 | -9.4955 | -104.45 | 7.79 | 3.34 | 1/2 | True |
| breakout_atr | M15 | libero | 13 | 15.38 | 0.273 | -72.9708 | -948.62 | 10.16 | 3.25 | 0/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 13 | 15.38 | 0.273 | -72.9708 | -948.62 | 10.16 | 3.25 | 0/1 | True |
| pullback_trend_struttura | H1 | libero | 3 | 66.67 | 3.455 | 121.6567 | 364.97 | 4.97 | 2.07 | 2/2 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 3 | 66.67 | 3.455 | 121.6567 | 364.97 | 4.97 | 2.07 | 2/2 | True |
| breakout_atr | M30 | libero | 6 | 0.00 | 0.000 | -148.7350 | -892.41 | 10.02 | 3.37 | 0/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 6 | 0.00 | 0.000 | -148.7350 | -892.41 | 10.02 | 3.37 | 0/1 | True |
| breakout_atr | H1 | libero | 6 | 0.00 | 0.000 | -160.7750 | -964.65 | 10.15 | 3.65 | 0/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 6 | 0.00 | 0.000 | -160.7750 | -964.65 | 10.15 | 3.65 | 0/1 | True |
| rsi_ema_confronto | M15 | libero | 2 | 50.00 | 1.814 | 50.2400 | 100.48 | 2.53 | 1.82 | 1/2 | False |
| rsi_ema_confronto | M15 | prop_firm_prudente | 2 | 50.00 | 1.814 | 50.2400 | 100.48 | 2.53 | 1.82 | 1/2 | False |
| confluence_C_base_sweepA1 | H1 | libero | 2 | 50.00 | 0.924 | -10.4050 | -20.81 | 7.62 | 2.14 | 1/2 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 2 | 50.00 | 0.924 | -10.4050 | -20.81 | 7.62 | 2.14 | 1/2 | True |
| confluence_C_base_sweepA1 | M15 | libero | 2 | 50.00 | 0.234 | -125.1650 | -250.33 | 5.19 | 2.50 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 2 | 50.00 | 0.234 | -125.1650 | -250.33 | 5.19 | 2.50 | 0/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -146.5800 | -146.58 | 3.08 | 1.47 | 0/1 | False |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -146.5800 | -146.58 | 3.08 | 1.47 | 0/1 | False |
| pullback_trend_struttura | M15 | libero | 1 | 0.00 | 0.000 | -327.0000 | -327.00 | 5.19 | 3.27 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -327.0000 | -327.00 | 5.19 | 3.27 | 0/1 | True |
| rsi_ema_confronto | H1 | libero | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |

### XAGUSD (ponte_2026, pip=0.01, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 1 trade):** confluence_C_base_sweepA1 | TF M30 | modo libero | trade=1 | PF=n/a | exp=2087.0000 | PnL=2087.00 | DD%=0.53 | DDgg%=0.00 | win%=100.00 | mesi+=1/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| confluence_C_base_sweepA1 | M30 | libero | 1 | 100.00 | n/a | 2087.0000 | 2087.00 | 0.53 | 0.00 | 1/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 2087.0000 | 2087.00 | 0.53 | 0.00 | 1/1 | True |
| pullback_trend_struttura | M30 | libero | 1 | 100.00 | n/a | 2087.0000 | 2087.00 | 0.53 | 0.00 | 1/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 2087.0000 | 2087.00 | 0.53 | 0.00 | 1/1 | True |
| breakout_atr | M15 | libero | 1 | 100.00 | n/a | 787.0000 | 787.00 | 0.53 | 0.00 | 1/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 787.0000 | 787.00 | 0.53 | 0.00 | 1/1 | True |
| rsi_ema_confronto | M15 | libero | 1 | 100.00 | n/a | 462.0000 | 462.00 | 0.53 | 0.00 | 1/1 | True |
| rsi_ema_confronto | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 462.0000 | 462.00 | 0.53 | 0.00 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 100.00 | n/a | 752.0000 | 752.00 | 1.25 | 1.25 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 752.0000 | 752.00 | 1.25 | 1.25 | 1/1 | True |
| pullback_trend_struttura | H1 | libero | 1 | 100.00 | n/a | 312.0000 | 312.00 | 2.70 | 2.70 | 1/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 312.0000 | 312.00 | 2.70 | 2.70 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 1 | 0.00 | 0.000 | -88.0000 | -88.00 | 5.68 | 0.88 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -88.0000 | -88.00 | 5.68 | 0.88 | 0/1 | True |
| pullback_trend_struttura | M15 | libero | 1 | 0.00 | 0.000 | -88.0000 | -88.00 | 5.68 | 0.88 | 0/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -88.0000 | -88.00 | 5.68 | 0.88 | 0/1 | True |
| rsi_ema_confronto | H1 | libero | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| rsi_ema_confronto | H1 | prop_firm_prudente | 0 | 0.00 | n/a | 0.0000 | 0 | 0.00 | 0.00 | 0/0 | False |
| breakout_atr | M30 | libero | 1 | 0.00 | 0.000 | -618.0000 | -618.00 | 6.18 | 6.18 | 0/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -618.0000 | -618.00 | 6.18 | 6.18 | 0/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -698.0000 | -698.00 | 6.98 | 6.98 | 0/1 | True |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -698.0000 | -698.00 | 6.98 | 6.98 | 0/1 | True |
| breakout_atr | H1 | libero | 1 | 0.00 | 0.000 | -718.0000 | -718.00 | 7.18 | 7.18 | 0/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -718.0000 | -718.00 | 7.18 | 7.18 | 0/1 | True |

### XAUUSD (ponte_2026, pip=0.01, barre M1=50000)

**Migliore (score PF/DD/expectancy; selezionato tra config con >= 1 trade):** confluence_C_base_sweepA1 | TF M30 | modo libero | trade=1 | PF=n/a | exp=953.0000 | PnL=953.00 | DD%=0.04 | DDgg%=0.00 | win%=100.00 | mesi+=1/1 | challenge_fallita=True

| strategia | TF | modo | trade | win% | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | chall.fallita |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| confluence_C_base_sweepA1 | M30 | libero | 1 | 100.00 | n/a | 953.0000 | 953.00 | 0.04 | 0.00 | 1/1 | True |
| confluence_C_base_sweepA1 | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 953.0000 | 953.00 | 0.04 | 0.00 | 1/1 | True |
| pullback_trend_struttura | M30 | libero | 1 | 100.00 | n/a | 953.0000 | 953.00 | 0.04 | 0.00 | 1/1 | True |
| pullback_trend_struttura | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 953.0000 | 953.00 | 0.04 | 0.00 | 1/1 | True |
| breakout_atr | M15 | libero | 1 | 100.00 | n/a | 520.0000 | 520.00 | 0.04 | 0.00 | 1/1 | True |
| breakout_atr | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 520.0000 | 520.00 | 0.04 | 0.00 | 1/1 | True |
| breakout_atr | M30 | libero | 1 | 100.00 | n/a | 587.0000 | 587.00 | 1.05 | 0.00 | 1/1 | True |
| breakout_atr | M30 | prop_firm_prudente | 1 | 100.00 | n/a | 587.0000 | 587.00 | 1.05 | 0.00 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | libero | 1 | 100.00 | n/a | 437.0000 | 437.00 | 1.63 | 0.90 | 1/1 | True |
| confluence_C_base_sweepA1 | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 437.0000 | 437.00 | 1.63 | 0.90 | 1/1 | True |
| pullback_trend_struttura | H1 | libero | 1 | 100.00 | n/a | 437.0000 | 437.00 | 1.63 | 0.90 | 1/1 | True |
| pullback_trend_struttura | H1 | prop_firm_prudente | 1 | 100.00 | n/a | 437.0000 | 437.00 | 1.63 | 0.90 | 1/1 | True |
| pullback_trend_struttura | M15 | libero | 1 | 100.00 | n/a | 73.0000 | 73.00 | 4.35 | 4.35 | 1/1 | True |
| pullback_trend_struttura | M15 | prop_firm_prudente | 1 | 100.00 | n/a | 73.0000 | 73.00 | 4.35 | 4.35 | 1/1 | True |
| confluence_C_base_sweepA1 | M15 | libero | 1 | 0.00 | 0.000 | -281.0000 | -281.00 | 5.08 | 2.81 | 0/1 | True |
| confluence_C_base_sweepA1 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -281.0000 | -281.00 | 5.08 | 2.81 | 0/1 | True |
| rsi_ema_confronto | H1 | libero | 1 | 0.00 | 0.000 | -337.0000 | -337.00 | 5.54 | 3.37 | 0/1 | True |
| rsi_ema_confronto | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -337.0000 | -337.00 | 5.54 | 3.37 | 0/1 | True |
| rsi_ema_confronto | M30 | libero | 1 | 0.00 | 0.000 | -281.0000 | -281.00 | 6.39 | 2.81 | 0/1 | True |
| rsi_ema_confronto | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -281.0000 | -281.00 | 6.39 | 2.81 | 0/1 | True |
| rsi_ema_confronto | M15 | libero | 1 | 0.00 | 0.000 | -365.0000 | -365.00 | 6.22 | 3.65 | 0/1 | True |
| rsi_ema_confronto | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -365.0000 | -365.00 | 6.22 | 3.65 | 0/1 | True |
| breakout_atr | H1 | libero | 1 | 0.00 | 0.000 | -554.0000 | -554.00 | 6.81 | 5.54 | 0/1 | True |
| breakout_atr | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -554.0000 | -554.00 | 6.81 | 5.54 | 0/1 | True |

## Sintesi ottimali consigliati (per asset)

| asset | periodo | tipo | migliore strategia | TF | modo | trade | PF | expectancy | PnL | DD% | DD giorno% | mesi+ | nota |
|---|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| EURUSD | csv_storico | lungo | confluence_C_base_sweepA1 | M30 | libero | 3 | 2.555 | 91.8833 | 275.65 | 3.36 | 2.93 | 1/1 | selezionato tra config con >= 1 trade |
| USDJPY | csv_storico | lungo | breakout_atr | H1 | libero | 1 | n/a | 1197.0000 | 1197.00 | 10.03 | 0.00 | 1/1 | selezionato tra config con >= 1 trade |
| XAUUSD | csv_storico | lungo | pullback_trend_struttura | M15 | libero | 2 | 1.654 | 116.8350 | 233.67 | 3.57 | 3.57 | 1/1 | selezionato tra config con >= 1 trade |
| AUDUSD | ponte_2026 | ponte_corto_oos_2026 | pullback_trend_struttura | M30 | libero | 16 | 1.536 | 46.0719 | 737.15 | 7.54 | 3.34 | 2/2 | selezionato tra config con >= 10 trade |
| EURGBP | ponte_2026 | ponte_corto_oos_2026 | breakout_atr | M30 | libero | 27 | 0.589 | -24.2400 | -654.48 | 9.66 | 2.54 | 0/2 | selezionato tra config con >= 10 trade |
| EURJPY | ponte_2026 | ponte_corto_oos_2026 | breakout_atr | H1 | libero | 1 | n/a | 4997.0000 | 4997.00 | 10.03 | 0.00 | 1/1 | selezionato tra config con >= 1 trade |
| EURUSD | ponte_2026 | ponte_corto_oos_2026 | breakout_atr | M15 | libero | 17 | 0.476 | -47.1229 | -801.09 | 10.15 | 4.13 | 0/1 | selezionato tra config con >= 10 trade |
| GBPJPY | ponte_2026 | ponte_corto_oos_2026 | breakout_atr | H1 | libero | 1 | n/a | 2497.0000 | 2497.00 | 10.03 | 0.00 | 1/1 | selezionato tra config con >= 1 trade |
| GBPUSD | ponte_2026 | ponte_corto_oos_2026 | pullback_trend_struttura | M15 | libero | 11 | 0.654 | -34.5309 | -379.84 | 6.77 | 2.33 | 0/1 | selezionato tra config con >= 10 trade |
| NZDUSD | ponte_2026 | ponte_corto_oos_2026 | breakout_atr | M30 | libero | 20 | 1.339 | 18.9445 | 378.89 | 7.99 | 2.54 | 1/2 | selezionato tra config con >= 10 trade |
| US30 | ponte_2026 | ponte_corto_oos_2026 | pullback_trend_struttura | M15 | libero | 12 | 0.305 | -74.7942 | -897.53 | 10.29 | 3.72 | 0/1 | selezionato tra config con >= 10 trade |
| US500 | ponte_2026 | ponte_corto_oos_2026 | breakout_atr | M30 | libero | 57 | 1.514 | 8.1111 | 462.33 | 1.92 | 0.94 | 1/2 | selezionato tra config con >= 10 trade |
| USDCAD | ponte_2026 | ponte_corto_oos_2026 | breakout_atr | M30 | libero | 20 | 1.091 | 8.6185 | 172.37 | 9.65 | 3.04 | 1/2 | selezionato tra config con >= 10 trade |
| USDCHF | ponte_2026 | ponte_corto_oos_2026 | pullback_trend_struttura | M30 | libero | 15 | 1.238 | 27.8940 | 418.41 | 8.47 | 3.48 | 1/2 | selezionato tra config con >= 10 trade |
| XAGUSD | ponte_2026 | ponte_corto_oos_2026 | confluence_C_base_sweepA1 | M30 | libero | 1 | n/a | 2087.0000 | 2087.00 | 0.53 | 0.00 | 1/1 | selezionato tra config con >= 1 trade |
| XAUUSD | ponte_2026 | ponte_corto_oos_2026 | confluence_C_base_sweepA1 | M30 | libero | 1 | n/a | 953.0000 | 953.00 | 0.04 | 0.00 | 1/1 | selezionato tra config con >= 1 trade |

## Limiti e avvertenze

- **Nessun ordine reale** inviato. Solo simulazione su candele storiche.
- **Lungo vs ponte corto**: `csv_storico` (EURUSD/USDJPY/XAUUSD) è più informativo; `ponte_2026` è OOS corto (~50k barre M1, ~ott-nov 2026) e **non basta** per robustezza. Molti ottimali ponte hanno <10 trade: **non affidabili**.
- **Sessione NY 13:00-21:00 UTC** proxy fisso (no DST). Diversa dagli script XAUUSD originali (07-16 UTC); cambia selezione trade.
- **Costi**: modello multi-asset (commissione+slippage per lato, pip corretto). Diverso da `costo 0.20` flat.
- **Sizing/PnL**: dimensione fissa 1 lotto (contract size). PnL etichettato "EUR" dal motore ma **senza conversione FX** (USD-quoted ~USD; JPY cross sovrastimato; indici punti). Usare PF/DD%/win/expectancy relativa intra-asset; non confrontare PnL tra asset diversi.
- **Rischio 0.5% compounding 10k**: non modellato. Limite.
- **RSI+EMA** solo confronto; spesso pochi trade / segnali rari.
- **Nessuna ottimizzazione parametri** (fissi). Rischio overfitting nella scelta "migliore" post-hoc.
- **Breakout Donchian su ponte corto** può mostrare 1 trade enorme (cattura un trend) -> PF None/DD alta: non è prova di edge; campione insufficiente.
- **Leva/limiti prop**: con 1 lotto FX su 10k EUR il DD può superare il 10% rapidamente (vedi casi 10.03%); il modo prop blocca ma il sizing non è calibrato al rischio 0.5%.
