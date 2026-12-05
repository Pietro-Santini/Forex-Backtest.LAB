# Backtest mean-reversion (Bollinger/RSI) multi-timeframe

Generato (UTC): 2026-12-05T03:53:32.735090+00:00
Strumento: XAUUSD | Modalità: replay

**Nota:** Dati reali dal motore su candele M1 aggregate; nessun ordine reale. Backtest simulato causale (segnali su barra chiusa, uscite su M1).

## Strategia
- Concetto: mean_reversion
- Strategia: mean_reversion_bb_rsi
- Regole: Long se close < Bollinger lower (20,2) e RSI(14) < 30; Short se close > Bollinger upper e RSI(14) > 70. Stop = 1.5*ATR(14).
- Parametri uscita: RR=2.0, BE dopo 1.0R a 0.0R, trailing dopo 1.5R distanza 1.0R, one_position=True, costo=0.2 EUR
- Modi: libero (nessun limite prop) / prop_firm_prudente (limite giornaliero 5%, limite totale 10%)

## Risultati

| concetto | strategia | TF | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | mesi+ / mesi tot | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| mean_reversion | mean_reversion_bb_rsi | M5 | libero | 10272 | 33.59% | 0.848 | -0.25 | -2525.67 | 26.85% | 7/48 | False |
| mean_reversion | mean_reversion_bb_rsi | M5 | prop_firm_prudente | 5234 | 33.91% | 0.828 | -0.19 | -1000.44 | 10.05% | 4/26 | True |
| mean_reversion | mean_reversion_bb_rsi | M15 | libero | 3739 | 32.31% | 0.888 | -0.31 | -1155.15 | 13.90% | 16/48 | False |
| mean_reversion | mean_reversion_bb_rsi | M15 | prop_firm_prudente | 3100 | 32.32% | 0.862 | -0.32 | -1000.63 | 10.02% | 11/41 | True |
| mean_reversion | mean_reversion_bb_rsi | M30 | libero | 1943 | 32.68% | 0.880 | -0.47 | -911.74 | 11.50% | 22/48 | False |
| mean_reversion | mean_reversion_bb_rsi | M30 | prop_firm_prudente | 1889 | 32.77% | 0.861 | -0.53 | -1001.14 | 11.33% | 21/47 | True |
| mean_reversion | mean_reversion_bb_rsi | H1 | libero | 976 | 34.12% | 0.955 | -0.24 | -239.00 | 4.55% | 18/48 | False |
| mean_reversion | mean_reversion_bb_rsi | H1 | prop_firm_prudente | 976 | 34.12% | 0.955 | -0.24 | -239.00 | 4.55% | 18/48 | False |

## Lettura rapida

- **M5 libero**: trade=10272, win=33.59%, PF=0.848, expectancy=-0.25 EUR, PnL=-2525.67 EUR, DD=26.85%, mesi+=7/48, challenge_fallita=False
- **M5 prop_firm_prudente**: trade=5234, win=33.91%, PF=0.828, expectancy=-0.19 EUR, PnL=-1000.44 EUR, DD=10.05%, mesi+=4/26, challenge_fallita=True
- **M15 libero**: trade=3739, win=32.31%, PF=0.888, expectancy=-0.31 EUR, PnL=-1155.15 EUR, DD=13.90%, mesi+=16/48, challenge_fallita=False
- **M15 prop_firm_prudente**: trade=3100, win=32.32%, PF=0.862, expectancy=-0.32 EUR, PnL=-1000.63 EUR, DD=10.02%, mesi+=11/41, challenge_fallita=True
- **M30 libero**: trade=1943, win=32.68%, PF=0.880, expectancy=-0.47 EUR, PnL=-911.74 EUR, DD=11.50%, mesi+=22/48, challenge_fallita=False
- **M30 prop_firm_prudente**: trade=1889, win=32.77%, PF=0.861, expectancy=-0.53 EUR, PnL=-1001.14 EUR, DD=11.33%, mesi+=21/47, challenge_fallita=True
- **H1 libero**: trade=976, win=34.12%, PF=0.955, expectancy=-0.24 EUR, PnL=-239.00 EUR, DD=4.55%, mesi+=18/48, challenge_fallita=False
- **H1 prop_firm_prudente**: trade=976, win=34.12%, PF=0.955, expectancy=-0.24 EUR, PnL=-239.00 EUR, DD=4.55%, mesi+=18/48, challenge_fallita=False

_Report generato da backtest reale su motore comune; nessun ordine reale._