# Backtest combo MACD + ATR (multi-TF)

- **Concetto/strategia**: MACD(12,26,9) incrocio linea/signal + filtro volatilità ATR(14) + stop = k*ATR.
- **Causale**: entry solo su incrocio MACD/signal alla chiusura barra; ingresso solo se `ATR(14) >= soglia minima` (evita mercato morto). Stop = `prezzo ± 1.5*ATR(14)`. TP = RR 2.0 (dal motore).
- **Dati**: reali, `dati/candele_M1.npz` (XAUUSD) aggregati dal motore comune. Nessun ordine reale.
- **Parametri fissi**: rr=2.0, costo=0.20 EUR/trade, one_position=True, replay, MACD(12,26,9), ATR period=14, k_stop=1.5.
- **Soglie ATR minime (filtro mercato morto)**: M5=0.7, M15=1.3, M30=2.0, H1=3.2 (≈10° percentile ATR per TF).
- **Modi**: `libero` (nessun limite giornaliero/totale), `prop_firm_prudente` (limite 5% giorno / 10% totale).

## Tabella risultati

| concetto | strategia | timeframe | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|:---:|
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | M5 | libero | 10696 | 33.18 | 0.944 | -0.1240 | -1326.45 | 17.99 | 0.98 | NO |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | M5 | prop_firm_prudente | 4659 | 32.56 | 0.865 | -0.2147 | -1000.34 | 10.00 | 0.51 | SI |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | M15 | libero | 3717 | 33.82 | 0.966 | -0.1275 | -473.88 | 9.51 | 1.49 | NO |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | M15 | prop_firm_prudente | 3717 | 33.82 | 0.966 | -0.1275 | -473.88 | 9.51 | 1.49 | NO |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | M30 | libero | 1966 | 34.64 | 1.087 | 0.4354 | 855.92 | 6.34 | 0.92 | NO |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | M30 | prop_firm_prudente | 1966 | 34.64 | 1.087 | 0.4354 | 855.92 | 6.34 | 0.92 | NO |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | H1 | libero | 1057 | 34.44 | 1.054 | 0.3890 | 411.19 | 4.32 | 1.17 | NO |
| MACD(12,26,9) incrocio + filtro ATR(14) minimo + stop=k*ATR (k=1.5) | combo_macd_atr | H1 | prop_firm_prudente | 1057 | 34.44 | 1.054 | 0.3890 | 411.19 | 4.32 | 1.17 | NO |

## Top 3 combinazioni (PF stabile / DD basso)

Criterio: PF più alto con penalità se trade < 30, poi DD totale più basso.

1. **M30 / libero** — PF 1.087, DD 6.34%, DD giorno 0.92%, trade 1966, win 34.64%, PnL 855.92 EUR, expectancy 0.4354 EUR, challenge fallita=NO
2. **M30 / prop_firm_prudente** — PF 1.087, DD 6.34%, DD giorno 0.92%, trade 1966, win 34.64%, PnL 855.92 EUR, expectancy 0.4354 EUR, challenge fallita=NO
3. **H1 / libero** — PF 1.054, DD 4.32%, DD giorno 1.17%, trade 1057, win 34.44%, PnL 411.19 EUR, expectancy 0.3890 EUR, challenge fallita=NO

## Note

- Backtest causale su motore comune (`motore_comune_backtest.py`), replay, segnali solo su barra chiusa.
- Nessun ordine reale inviato; solo simulazione su candele storiche.
- Il filtro ATR riduce i trade in regime di bassa volatilità; soglia fissa per TF (documentata).
- `expectancy_eur` = PnL netto / numero trade.
