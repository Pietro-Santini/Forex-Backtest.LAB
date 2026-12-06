# Backtest combo ICT (A1 sweep + trend EMA50) multi-timeframe

Generato (UTC): 2026-12-05T17:12:54.087109Z
Strumento: XAUUSD | Modalità: replay

> **Nota:** PROXY CAUSALE (sweep+trend): NON include MSS/FVG completo. Dati reali dal motore su candele M1 aggregate; nessun ordine reale. Backtest simulato causale: segnali su barra chiusa (replay), uscite su M1. Sweep = wick oltre max/min degli ultimi N bar precedenti con close che rientra dentro (liquidity grab A1). Filtro trend = trade solo in direzione EMA50 sullo stesso timeframe. Stop oltre il wick dello sweep.

## Strategia
- Concetto: A1_liquidity_sweep+trend_filter
- Strategia: combo_ict_sweep_trend_ema50
- Regole: Long: low < min(low ultimi 20 bar precedenti) AND close > quel minimo (sweep+ritorno) AND close > EMA(50). Stop = low della barra di sweep. Short: high > max(high ultimi 20 bar precedenti) AND close < quel massimo AND close < EMA(50). Stop = high della barra di sweep. RR=2.0, costo=0.2 EUR, one_position=True.
- Modi: libero (nessun limite prop) / prop_firm_prudente (limite giornaliero 5%, limite totale 10%)

## Risultati

| concetto | strategia | TF | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| A1_liquidity_sweep+trend_filter | combo_ict_sweep_trend_ema50 | M5 | libero | 2640 | 33.14% | 0.813 | -0.25 | -652.02 | 6.65% | 0.38% | False |
| A1_liquidity_sweep+trend_filter | combo_ict_sweep_trend_ema50 | M5 | prop_firm_prudente | 2640 | 33.14% | 0.813 | -0.25 | -652.02 | 6.65% | 0.38% | False |
| A1_liquidity_sweep+trend_filter | combo_ict_sweep_trend_ema50 | M15 | libero | 1040 | 36.35% | 1.070 | 0.15 | 150.95 | 2.02% | 0.51% | False |
| A1_liquidity_sweep+trend_filter | combo_ict_sweep_trend_ema50 | M15 | prop_firm_prudente | 1040 | 36.35% | 1.070 | 0.15 | 150.95 | 2.02% | 0.51% | False |
| A1_liquidity_sweep+trend_filter | combo_ict_sweep_trend_ema50 | M30 | libero | 582 | 32.65% | 1.028 | 0.08 | 48.77 | 2.54% | 0.42% | False |
| A1_liquidity_sweep+trend_filter | combo_ict_sweep_trend_ema50 | M30 | prop_firm_prudente | 582 | 32.65% | 1.028 | 0.08 | 48.77 | 2.54% | 0.42% | False |
| A1_liquidity_sweep+trend_filter | combo_ict_sweep_trend_ema50 | H1 | libero | 234 | 37.18% | 1.054 | 0.29 | 66.90 | 1.97% | 0.45% | False |
| A1_liquidity_sweep+trend_filter | combo_ict_sweep_trend_ema50 | H1 | prop_firm_prudente | 234 | 37.18% | 1.054 | 0.29 | 66.90 | 1.97% | 0.45% | False |

## Lettura rapida

- M5 libero: trade=2640, win=33.14%, PF=0.813, expectancy=-0.25 EUR, PnL=-652.02 EUR, DD=6.65%, DD giorno=0.38%, challenge_fallita=False ()
- M5 prop_firm_prudente: trade=2640, win=33.14%, PF=0.813, expectancy=-0.25 EUR, PnL=-652.02 EUR, DD=6.65%, DD giorno=0.38%, challenge_fallita=False ()
- M15 libero: trade=1040, win=36.35%, PF=1.070, expectancy=0.15 EUR, PnL=150.95 EUR, DD=2.02%, DD giorno=0.51%, challenge_fallita=False ()
- M15 prop_firm_prudente: trade=1040, win=36.35%, PF=1.070, expectancy=0.15 EUR, PnL=150.95 EUR, DD=2.02%, DD giorno=0.51%, challenge_fallita=False ()
- M30 libero: trade=582, win=32.65%, PF=1.028, expectancy=0.08 EUR, PnL=48.77 EUR, DD=2.54%, DD giorno=0.42%, challenge_fallita=False ()
- M30 prop_firm_prudente: trade=582, win=32.65%, PF=1.028, expectancy=0.08 EUR, PnL=48.77 EUR, DD=2.54%, DD giorno=0.42%, challenge_fallita=False ()
- H1 libero: trade=234, win=37.18%, PF=1.054, expectancy=0.29 EUR, PnL=66.90 EUR, DD=1.97%, DD giorno=0.45%, challenge_fallita=False ()
- H1 prop_firm_prudente: trade=234, win=37.18%, PF=1.054, expectancy=0.29 EUR, PnL=66.90 EUR, DD=1.97%, DD giorno=0.45%, challenge_fallita=False ()

_Report generato da backtest reale su motore comune; nessun ordine reale._