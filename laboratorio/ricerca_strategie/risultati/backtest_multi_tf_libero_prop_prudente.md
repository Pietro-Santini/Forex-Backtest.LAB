# Backtest completo multi-timeframe (libero + prop firm prudente)

Generato: 2026-12-05T03:51:01.597058+00:00

Backtest reale su motore_comune_backtest (XAUUSD M1 aggregato). Modalita' replay. Libero=no limiti prop; prop_firm_prudente=limiti 5% giorno / 10% totale. Baseline per confronto; non incorpora ancora il filtro A1+A2 nei segnali di ingresso.

| concetto | strategia | TF | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| baseline_price_action | sma_trend_20_50 | M5 | libero | 23202 | 33.57 | 0.90 | -0.1541 | -3574.30 | 38.33 | 1.32 | False |
| baseline_price_action | sma_trend_20_50 | M5 | prop_firm_prudente | 4266 | 32.51 | 0.81 | -0.2344 | -1000.14 | 10.27 | 0.37 | True |
| baseline_price_action | sma_trend_20_50 | M15 | libero | 7222 | 34.28 | 0.99 | -0.0337 | -243.63 | 10.26 | 0.95 | False |
| baseline_price_action | sma_trend_20_50 | M15 | prop_firm_prudente | 7222 | 34.28 | 0.99 | -0.0337 | -243.63 | 10.26 | 0.95 | False |
| baseline_price_action | sma_trend_20_50 | M30 | libero | 3796 | 35.14 | 1.06 | 0.2518 | 955.87 | 5.51 | 1.03 | False |
| baseline_price_action | sma_trend_20_50 | M30 | prop_firm_prudente | 3796 | 35.14 | 1.06 | 0.2518 | 955.87 | 5.51 | 1.03 | False |
| baseline_price_action | sma_trend_20_50 | H1 | libero | 2032 | 35.19 | 1.03 | 0.1667 | 338.82 | 5.83 | 0.87 | False |
| baseline_price_action | sma_trend_20_50 | H1 | prop_firm_prudente | 2032 | 35.19 | 1.03 | 0.1667 | 338.82 | 5.83 | 0.87 | False |
| baseline_price_action | donchian_breakout_20 | M5 | libero | 14755 | 32.92 | 0.88 | -0.1828 | -2697.64 | 28.25 | 0.72 | False |
| baseline_price_action | donchian_breakout_20 | M5 | prop_firm_prudente | 5689 | 32.92 | 0.84 | -0.1759 | -1000.43 | 10.25 | 0.41 | True |
| baseline_price_action | donchian_breakout_20 | M15 | libero | 4922 | 33.52 | 0.93 | -0.1835 | -903.13 | 10.03 | 1.11 | False |
| baseline_price_action | donchian_breakout_20 | M15 | prop_firm_prudente | 4922 | 33.52 | 0.93 | -0.1835 | -903.13 | 10.03 | 1.11 | False |
| baseline_price_action | donchian_breakout_20 | M30 | libero | 2508 | 34.45 | 1.03 | 0.1137 | 285.15 | 4.33 | 2.02 | False |
| baseline_price_action | donchian_breakout_20 | M30 | prop_firm_prudente | 2508 | 34.45 | 1.03 | 0.1137 | 285.15 | 4.33 | 2.02 | False |
| baseline_price_action | donchian_breakout_20 | H1 | libero | 1244 | 34.08 | 1.05 | 0.2543 | 316.37 | 3.87 | 0.77 | False |
| baseline_price_action | donchian_breakout_20 | H1 | prop_firm_prudente | 1244 | 34.08 | 1.05 | 0.2543 | 316.37 | 3.87 | 0.77 | False |