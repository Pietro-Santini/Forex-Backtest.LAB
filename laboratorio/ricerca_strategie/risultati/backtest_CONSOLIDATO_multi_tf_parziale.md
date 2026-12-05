# Report consolidato backtest multi-timeframe (aggiornato)

Generato da consolidamento automatico dei file `risultati/backtest_*multi_tf.json` presenti.
Scenari: `libero` e `prop_firm_prudente` (5% giorno / 10% totale). Dati reali motore XAUUSD M1 aggregato (HistData) dove indicato; i run PONTE_* usano GET /history dal ponte MT5. Replay, nessun ordine reale.

## Top 20 per Profit Factor (poi DD più bassa)

| concetto | strategia | TF | modo | trade | win% | PF | expectancy € | PnL € | max DD % | DD giorno % | challenge fallita | fonte |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M30 | libero | 59 | 47.46 | 1.44 | 0.0000 | 0.00 | 0.89 | 0.42 | False | backtest_combo_rsi_ema_multi_tf.json |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M30 | prop_firm_prudente | 59 | 47.46 | 1.44 | 0.0000 | 0.00 | 0.89 | 0.42 | False | backtest_combo_rsi_ema_multi_tf.json |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M30 | libero | 1066 | 38.65 | 1.22 | 1.3247 | 1412.10 | 5.33 | 1.20 | False | backtest_combo_pullback_trend_multi_tf.json |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M30 | prop_firm_prudente_5_10 | 1066 | 38.65 | 1.22 | 1.3247 | 1412.10 | 5.33 | 1.20 | False | backtest_combo_pullback_trend_multi_tf.json |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | H1 | libero | 578 | 37.02 | 1.11 | 0.9426 | 544.83 | 8.15 | 1.41 | False | backtest_combo_pullback_trend_multi_tf.json |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | H1 | prop_firm_prudente_5_10 | 578 | 37.02 | 1.11 | 0.9426 | 544.83 | 8.15 | 1.41 | False | backtest_combo_pullback_trend_multi_tf.json |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | M30 | libero | 201 | 37.31 | 1.09 | 0.0000 | 0.00 | 0.85 | 0.34 | False | backtest_combo_rsi_ema_multi_tf.json |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | M30 | prop_firm_prudente | 201 | 37.31 | 1.09 | 0.0000 | 0.00 | 0.85 | 0.34 | False | backtest_combo_rsi_ema_multi_tf.json |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | M30 | libero | 1966 | 34.64 | 1.09 | 0.4354 | 855.92 | 6.34 |  | False | backtest_combo_macd_atr_multi_tf.json |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | M30 | prop_firm_prudente | 1966 | 34.64 | 1.09 | 0.4354 | 855.92 | 6.34 |  | False | backtest_combo_macd_atr_multi_tf.json |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M15 | libero | 2059 | 34.05 | 1.07 | 0.3400 | 699.98 | 4.22 | 0.82 | False | backtest_combo_pullback_trend_multi_tf.json |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M15 | prop_firm_prudente_5_10 | 2059 | 34.05 | 1.07 | 0.3400 | 699.98 | 4.22 | 0.82 | False | backtest_combo_pullback_trend_multi_tf.json |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | H1 | libero | 1057 | 34.44 | 1.05 | 0.3890 | 411.19 | 4.32 |  | False | backtest_combo_macd_atr_multi_tf.json |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | H1 | prop_firm_prudente | 1057 | 34.44 | 1.05 | 0.3890 | 411.19 | 4.32 |  | False | backtest_combo_macd_atr_multi_tf.json |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | M30 | libero | 1528 | 34.03 | 1.05 | 0.2299 | 351.26 | 5.45 | 0.70 | False | backtest_combo_sessione_breakout_multi_tf.json |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | M30 | prop_firm_prudente | 1528 | 34.03 | 1.05 | 0.2299 | 351.26 | 5.45 | 0.70 | False | backtest_combo_sessione_breakout_multi_tf.json |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | H1 | libero | 1220 | 34.18 | 1.04 | 0.2329 | 284.13 | 3.87 |  | False | backtest_breakout_atr_multi_tf.json |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | H1 | prop_firm_prudente | 1220 | 34.18 | 1.04 | 0.2329 | 284.13 | 3.87 |  | False | backtest_breakout_atr_multi_tf.json |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | H1 | libero | 829 | 34.26 | 1.04 | 0.2636 | 218.53 | 3.69 | 0.97 | False | backtest_combo_sessione_breakout_multi_tf.json |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | H1 | prop_firm_prudente | 829 | 34.26 | 1.04 | 0.2636 | 218.53 | 3.69 | 0.97 | False | backtest_combo_sessione_breakout_multi_tf.json |