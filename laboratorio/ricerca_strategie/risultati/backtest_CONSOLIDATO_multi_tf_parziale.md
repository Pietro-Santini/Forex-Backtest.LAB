# Report consolidato backtest multi-timeframe (aggiornato)

Generato da consolidamento automatico dei file `risultati/backtest_*multi_tf.json` presenti.
Scenari: `libero` e `prop_firm_prudente` (5% giorno / 10% totale). Dati reali motore XAUUSD M1 aggregato (HistData) dove indicato; i run PONTE_* usano GET /history dal ponte MT5. Replay, nessun ordine reale.

## Top 25 per Profit Factor (poi DD più bassa)

| concetto | strategia | TF | modo | trade | win% | PF | expectancy € | PnL € | max DD % | DD giorno % | challenge fallita | fonte |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| sma_trend_20_50 | SMA20/SMA50 trend cross + stop 1.5*ATR14 | H4 | libero | 6 | 50.00 | 2.18 | 171.2967 | 1027.78 | 8.76 | 4.67 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| sma_trend_20_50 | SMA20/SMA50 trend cross + stop 1.5*ATR14 | H4 | prop_firm_prudente | 6 | 50.00 | 2.18 | 171.2967 | 1027.78 | 8.76 | 4.67 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| pullback_ema_trend | EMA50/200 trend + pullback EMA20 + ripresa + stop swing5 ATR*0.3 | M30 | libero | 47 | 53.19 | 2.06 | 64.9843 | 3054.26 | 7.25 | 4.81 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| pullback_ema_trend | EMA50/200 trend + pullback EMA20 + ripresa + stop swing5 ATR*0.3 | M30 | prop_firm_prudente | 47 | 53.19 | 2.06 | 64.9843 | 3054.26 | 7.25 | 4.81 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| donchian_breakout_atr | Donchian20 breakout + ATR14 filtro 0.0006-0.0018 (6-18 pips) + stop 1.5*ATR14 | M5 | libero | 41 | 48.78 | 1.85 | 33.4088 | 1369.76 | 4.04 | 1.74 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| donchian_breakout_atr | Donchian20 breakout + ATR14 filtro 0.0006-0.0018 (6-18 pips) + stop 1.5*ATR14 | M5 | prop_firm_prudente | 41 | 48.78 | 1.85 | 33.4088 | 1369.76 | 4.04 | 1.74 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| trend | sma_trend_20_50 | H1 | libero |  | 54.55 | 1.81 |  |  | 0.54 |  |  | backtest_PONTE_EURUSD_multi_tf.json |
| trend | sma_trend_20_50 | H1 | prop_firm_prudente |  | 54.55 | 1.81 |  |  | 0.54 |  |  | backtest_PONTE_EURUSD_multi_tf.json |
| sma_trend_20_50 | SMA20/SMA50 trend cross + stop 1.5*ATR14 | H1 | libero | 22 | 36.36 | 1.79 | 59.6191 | 1311.62 | 9.67 | 4.72 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| sma_trend_20_50 | SMA20/SMA50 trend cross + stop 1.5*ATR14 | H1 | prop_firm_prudente | 22 | 36.36 | 1.79 | 59.6191 | 1311.62 | 9.67 | 4.72 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| pullback_ema_trend | EMA50/200 trend + pullback EMA20 + ripresa + stop swing5 ATR*0.3 | H1 | libero | 27 | 37.04 | 1.79 | 68.2452 | 1842.62 | 9.66 | 5.63 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| donchian_breakout_atr | Donchian20 breakout + ATR14 filtro 0.0006-0.0018 (6-18 pips) + stop 1.5*ATR14 | H1 | libero | 41 | 51.22 | 1.74 | 48.9524 | 2007.05 | 8.75 | 3.92 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| donchian_breakout_atr | Donchian20 breakout + ATR14 filtro 0.0006-0.0018 (6-18 pips) + stop 1.5*ATR14 | H1 | prop_firm_prudente | 41 | 51.22 | 1.74 | 48.9524 | 2007.05 | 8.75 | 3.92 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| trend_following | sma_trend_20_50 | M30 | libero | 32 | 40.62 | 1.64 | 5.1700 | 165.45 | 0.92 | 0.43 | False | backtest_PONTE_XAUUSD_multi_tf.json |
| trend_following | sma_trend_20_50 | M30 | prop_firm_prudente | 32 | 40.62 | 1.64 | 5.1700 | 165.45 | 0.92 | 0.43 | False | backtest_PONTE_XAUUSD_multi_tf.json |
| trend_following | sma_trend_20_50 | H4 | libero | 3 | 33.33 | 1.63 | 15.0500 | 45.15 | 1.33 | 0.66 | False | backtest_PONTE_XAUUSD_multi_tf.json |
| trend_following | sma_trend_20_50 | H4 | prop_firm_prudente | 3 | 33.33 | 1.63 | 15.0500 | 45.15 | 1.33 | 0.66 | False | backtest_PONTE_XAUUSD_multi_tf.json |
| trend_following | sma_trend_20_50 | H1 | libero | 13 | 38.46 | 1.55 | 6.6100 | 85.93 | 1.58 | 0.51 | False | backtest_PONTE_XAUUSD_multi_tf.json |
| trend_following | sma_trend_20_50 | H1 | prop_firm_prudente | 13 | 38.46 | 1.55 | 6.6100 | 85.93 | 1.58 | 0.51 | False | backtest_PONTE_XAUUSD_multi_tf.json |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M30 | libero | 59 | 47.46 | 1.44 | 1.9451 | 114.76 | 0.89 | 0.42 | False | backtest_combo_rsi_ema_multi_tf.json |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M30 | prop_firm_prudente | 59 | 47.46 | 1.44 | 1.9451 | 114.76 | 0.89 | 0.42 | False | backtest_combo_rsi_ema_multi_tf.json |
| donchian_breakout_atr | Donchian20 breakout + ATR14 filtro 0.0006-0.0018 (6-18 pips) + stop 1.5*ATR14 | M30 | libero | 80 | 42.50 | 1.43 | 24.2651 | 1941.21 | 10.65 | 3.95 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| donchian_breakout_atr | Donchian20 breakout + ATR14 filtro 0.0006-0.0018 (6-18 pips) + stop 1.5*ATR14 | M30 | prop_firm_prudente | 80 | 42.50 | 1.43 | 24.2651 | 1941.21 | 10.65 | 3.95 | False | backtest_PONTE_GBPUSD_multi_tf.json |
| breakout_donchian | donchian_breakout_atr | H1 | libero | 44 | 36.36 | 1.36 | 4.7100 | 207.12 | 1.23 | 0.78 | False | backtest_PONTE_XAUUSD_multi_tf.json |
| breakout_donchian | donchian_breakout_atr | H1 | prop_firm_prudente | 44 | 36.36 | 1.36 | 4.7100 | 207.12 | 1.23 | 0.78 | False | backtest_PONTE_XAUUSD_multi_tf.json |