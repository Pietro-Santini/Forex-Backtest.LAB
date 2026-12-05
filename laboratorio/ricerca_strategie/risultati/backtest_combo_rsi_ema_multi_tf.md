# Backtest combo RSI + EMA trend filter (multi-timeframe)

Generato (UTC): 2026-12-05T03:59:04.157371Z
Strumento: XAUUSD | Modalità: replay

Nota: Dati reali dal motore su candele M1 aggregate; nessun ordine reale. Backtest simulato causale: segnali su barra chiusa, uscite su M1. Stop iniziale ATR-based (1.5*ATR14).

## Strategia
- Concetto: trend_filter_rsi_pullback
- Regole: Long solo se EMA20>EMA50 e RSI(14) torna sopra soglia oversold (cross up: RSI[t-1] <= soglia, RSI[t] > soglia). Short speculare: EMA20<EMA50 e RSI(14) torna sotto soglia overbought (cross down: RSI[t-1] >= soglia, RSI[t] < soglia). Stop iniziale = prezzo +/- 1.5*ATR(14).
- Varianti: RSI(14) soglie 30/70 e 35/65 (stesso filtro EMA20/EMA50, stesso stop ATR 1.5x)
- Parametri uscita: RR=2.0, BE dopo 1.0R a 0.0R, trailing dopo 1.5R distanza 1.0R, one_position=True, costo=0.2 EUR
- Modi: libero (nessun limite prop) / prop_firm_prudente (limite giornaliero 5%, limite totale 10%)

## Tabella risultati

| concetto | strategia | TF | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | mesi+ / tot | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M5 | libero | 222 | 31.08% | 0.719 | -0.46 | -102.16 | 1.31% | 0.16% | 19/48 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M5 | prop_firm_prudente | 222 | 31.08% | 0.719 | -0.46 | -102.16 | 1.31% | 0.16% | 19/48 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M15 | libero | 100 | 41.00% | 1.017 | 0.05 | 4.83 | 0.97% | 0.35% | 21/41 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M15 | prop_firm_prudente | 100 | 41.00% | 1.017 | 0.05 | 4.83 | 0.97% | 0.35% | 21/41 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M30 | libero | 59 | 47.46% | 1.442 | 1.95 | 114.76 | 0.89% | 0.42% | 20/35 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | M30 | prop_firm_prudente | 59 | 47.46% | 1.442 | 1.95 | 114.76 | 0.89% | 0.42% | 20/35 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | H1 | libero | 40 | 37.50% | 0.987 | -0.06 | -2.32 | 0.99% | 0.23% | 11/30 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os30_ob70 | H1 | prop_firm_prudente | 40 | 37.50% | 0.987 | -0.06 | -2.32 | 0.99% | 0.23% | 11/30 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | M5 | libero | 1015 | 33.79% | 0.869 | -0.21 | -212.10 | 2.66% | 0.37% | 20/48 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | M5 | prop_firm_prudente | 1015 | 33.79% | 0.869 | -0.21 | -212.10 | 2.66% | 0.37% | 20/48 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | M15 | libero | 366 | 30.60% | 0.706 | -0.87 | -318.83 | 3.96% | 0.50% | 19/48 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | M15 | prop_firm_prudente | 366 | 30.60% | 0.706 | -0.87 | -318.83 | 3.96% | 0.50% | 19/48 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | M30 | libero | 201 | 37.31% | 1.089 | 0.31 | 62.85 | 0.85% | 0.34% | 27/48 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | M30 | prop_firm_prudente | 201 | 37.31% | 1.089 | 0.31 | 62.85 | 0.85% | 0.34% | 27/48 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | H1 | libero | 110 | 39.09% | 0.953 | -0.25 | -28.04 | 1.54% | 0.40% | 20/43 | False |
| trend_filter_rsi_pullback | combo_rsi_ema_rsi14_os35_ob65 | H1 | prop_firm_prudente | 110 | 39.09% | 0.953 | -0.25 | -28.04 | 1.54% | 0.40% | 20/43 | False |

## Top 3 combinazioni (PF stabile / DD basso, min 30 trade)

1. **combo_rsi_ema_rsi14_os30_ob70 M30 libero** — PF 1.442, DD 0.89%, DD giorno 0.42%, PnL 114.76 EUR, trade 59, expectancy 1.95 EUR, mesi+ 20/35, challenge fallita False
2. **combo_rsi_ema_rsi14_os30_ob70 M30 prop_firm_prudente** — PF 1.442, DD 0.89%, DD giorno 0.42%, PnL 114.76 EUR, trade 59, expectancy 1.95 EUR, mesi+ 20/35, challenge fallita False
3. **combo_rsi_ema_rsi14_os35_ob65 M30 libero** — PF 1.089, DD 0.85%, DD giorno 0.34%, PnL 62.85 EUR, trade 201, expectancy 0.31 EUR, mesi+ 27/48, challenge fallita False

_Report generato da backtest reale su motore comune; nessun ordine reale._