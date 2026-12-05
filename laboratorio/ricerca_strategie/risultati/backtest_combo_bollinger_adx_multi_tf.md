# Backtest combo Bollinger Bands + ADX (multi-timeframe)

Generato (UTC): 2026-12-05T03:59:27.247918Z
Strumento: XAUUSD | Modalità: replay

Nota: Dati reali dal motore su candele M1 aggregate; nessun ordine reale. Backtest simulato causale (segnali su barra chiusa, uscite su M1).

## Strategia (logica chiara)
- Concetto: mean_reversion
- Strategia: mean_reversion_bb_adx
- Logica scelta: MEAN REVERSION (una logica chiara): compra quando il prezzo chiude sotto la banda di Bollinger inferiore (estrema deviazione verso il basso) MA solo se ADX < 25 (trend debole/assente, quindi il rientro verso la media e' plausibile). Vende short quando il prezzo chiude sopra la banda superiore con ADX < 25. Se ADX è alto (trend forte) NON si entra contro-trend: il filtro ADX blocca il segnale.
- Regole: Long se close < BB lower (20,2) e ADX(14) < 25. Short se close > BB upper (20,2) e ADX(14) < 25. Stop = 1.5 * ATR(14). Uscita TP/BE/trailing gestita dal motore (RR).
- Indicatori: Bollinger Bands (SMA 20, std 2.0), ADX classico Wilder (14, smoothing Wilder), ATR(14). Tutti calcolati a mano su array numpy, nessuna libreria esterna.
- Parametri uscita: RR=2.0, BE dopo 1.0R a 0.0R, trailing dopo 1.5R distanza 1.0R, one_position=True, costo=0.2 EUR
- Modi: libero (nessun limite prop) / prop_firm_prudente (limite giornaliero 5%, limite totale 10%)

## Risultati

| concetto | strategia | TF | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | mesi+ / mesi tot | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| mean_reversion | mean_reversion_bb_adx | M5 | libero | 10924 | 33.65% | 0.852 | -0.21 | -2317.05 | 24.00% | 0.77% | 7/48 | False |
| mean_reversion | mean_reversion_bb_adx | M5 | prop_firm_prudente | 5286 | 33.73% | 0.809 | -0.19 | -1000.29 | 10.02% | 0.27% | 1/25 | True |
| mean_reversion | mean_reversion_bb_adx | M15 | libero | 3639 | 34.05% | 0.904 | -0.24 | -859.43 | 9.01% | 0.62% | 19/48 | False |
| mean_reversion | mean_reversion_bb_adx | M15 | prop_firm_prudente | 3639 | 34.05% | 0.904 | -0.24 | -859.43 | 9.01% | 0.62% | 19/48 | False |
| mean_reversion | mean_reversion_bb_adx | M30 | libero | 1886 | 31.76% | 0.843 | -0.58 | -1085.61 | 11.24% | 0.75% | 17/48 | False |
| mean_reversion | mean_reversion_bb_adx | M30 | prop_firm_prudente | 1870 | 31.93% | 0.853 | -0.53 | -1000.34 | 10.11% | 0.75% | 17/48 | True |
| mean_reversion | mean_reversion_bb_adx | H1 | libero | 919 | 32.43% | 0.807 | -1.03 | -944.55 | 10.90% | 0.83% | 16/48 | False |
| mean_reversion | mean_reversion_bb_adx | H1 | prop_firm_prudente | 919 | 32.43% | 0.807 | -1.03 | -944.55 | 10.90% | 0.83% | 16/48 | False |

## Lettura rapida

- M5 libero: trade=10924, win=33.65%, PF=0.852, exp=-0.21 EUR, PnL=-2317.05 EUR, DD=24.00%, DD giorno=0.77%, mesi+=7/48, challenge_fallita=False
- M5 prop_firm_prudente: trade=5286, win=33.73%, PF=0.809, exp=-0.19 EUR, PnL=-1000.29 EUR, DD=10.02%, DD giorno=0.27%, mesi+=1/25, challenge_fallita=True
- M15 libero: trade=3639, win=34.05%, PF=0.904, exp=-0.24 EUR, PnL=-859.43 EUR, DD=9.01%, DD giorno=0.62%, mesi+=19/48, challenge_fallita=False
- M15 prop_firm_prudente: trade=3639, win=34.05%, PF=0.904, exp=-0.24 EUR, PnL=-859.43 EUR, DD=9.01%, DD giorno=0.62%, mesi+=19/48, challenge_fallita=False
- M30 libero: trade=1886, win=31.76%, PF=0.843, exp=-0.58 EUR, PnL=-1085.61 EUR, DD=11.24%, DD giorno=0.75%, mesi+=17/48, challenge_fallita=False
- M30 prop_firm_prudente: trade=1870, win=31.93%, PF=0.853, exp=-0.53 EUR, PnL=-1000.34 EUR, DD=10.11%, DD giorno=0.75%, mesi+=17/48, challenge_fallita=True
- H1 libero: trade=919, win=32.43%, PF=0.807, exp=-1.03 EUR, PnL=-944.55 EUR, DD=10.90%, DD giorno=0.83%, mesi+=16/48, challenge_fallita=False
- H1 prop_firm_prudente: trade=919, win=32.43%, PF=0.807, exp=-1.03 EUR, PnL=-944.55 EUR, DD=10.90%, DD giorno=0.83%, mesi+=16/48, challenge_fallita=False

## Top 3 combinazioni (PF stabile / DD basso) — prudente

1. M15 libero — PF=0.904, DD=9.01%, DD giorno=0.62%, trade=3639, PnL=-859.43 EUR, mesi+=19/48, challenge_fallita=False
2. M15 prop_firm_prudente — PF=0.904, DD=9.01%, DD giorno=0.62%, trade=3639, PnL=-859.43 EUR, mesi+=19/48, challenge_fallita=False
3. M30 libero — PF=0.843, DD=11.24%, DD giorno=0.75%, trade=1886, PnL=-1085.61 EUR, mesi+=17/48, challenge_fallita=False

_Report generato da backtest reale su motore comune; nessun ordine reale._