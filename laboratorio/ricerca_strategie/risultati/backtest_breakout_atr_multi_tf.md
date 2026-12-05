# Backtest breakout + filtro ATR (multi-timeframe)

- Generato (UTC): 2026-12-05T03:51:21.266500+00:00
- Strumento: XAUUSD
- Sorgente: dati/candele_M1.npz (aggregato dal motore_comune_backtest)
- Modalità motore: replay
- Nota: dati reali dal motore su candele M1 aggregate; nessun ordine reale

## Strategia

Donchian breakout (20) long sopra max high precedente 20 barre / short sotto min low precedente 20 barre, con filtro volatilità ATR: entra solo se ATR(14)/media_range(100) tra 0.6 e 1.8 (esclude regimi troppo morti o troppo estremi). Causale: solo barre chiuse disponibili.

Parametri uscita: RR=2.0, break-even dopo 1R (a 0R), trailing dopo 1.5R (distanza 1R), costo 0.20 EUR/trade, one_position=true.

## Risultati

| concetto | strategia | TF | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | mesi+ / mesi tot | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | M5 | libero | 12831 | 33.22 | 0.889 | -0.1732 | -2222.38 | 24.22 | 7/48 | False |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | M5 | prop_firm_prudente | 5175 | 33.45 | 0.825 | -0.1934 | -1000.80 | 10.14 | 3/21 | True |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | M15 | libero | 4549 | 33.70 | 0.936 | -0.1711 | -778.47 | 9.56 | 17/48 | False |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | M15 | prop_firm_prudente | 4549 | 33.70 | 0.936 | -0.1711 | -778.47 | 9.56 | 17/48 | False |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | M30 | libero | 2399 | 34.18 | 1.015 | 0.0532 | 127.56 | 4.33 | 25/48 | False |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | M30 | prop_firm_prudente | 2399 | 34.18 | 1.015 | 0.0532 | 127.56 | 4.33 | 25/48 | False |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | H1 | libero | 1220 | 34.18 | 1.044 | 0.2329 | 284.13 | 3.87 | 21/48 | False |
| breakout_volatilita_atr | donchian_20_atrfilter_14_m100_r0.6-1.8 | H1 | prop_firm_prudente | 1220 | 34.18 | 1.044 | 0.2329 | 284.13 | 3.87 | 21/48 | False |

## Note lettura

- `libero`: nessun limite giornaliero/totale (simulazione senza vincoli prop).
- `prop_firm_prudente`: limiti 5% giornaliero / 10% totale (capitale iniziale motore).
- Expectancy EUR = PnL netto / numero trade.
- `mesi+ / mesi tot`: mesi con PnL realizzato > 0 sul totale mesi presenti nei trade.
- Dati reali aggregati da M1; nessun ordine reale inviato.
