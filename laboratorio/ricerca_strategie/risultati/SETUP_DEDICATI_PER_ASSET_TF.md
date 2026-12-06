# Setup dedicati per asset e timeframe (simulazione)

Generato: 2026-12-05T18:43:58.640904Z

## Limiti / onestà
- **Sola simulazione** su dati locali OHLCV M1 (tick_volume). **Nessun ordine reale**, nessun ponte MT5 (127.0.0.1:5000 non raggiungibile).
- **No footprint/DOM/book reale.** Nessun volume profile/heatmap usato (solo proxy possibile da tick_volume su bin prezzo: NON applicata qui).
- Costi modello: commissione 1.50 €/lato/lotto + slippage 1 pip/lato (motore `motore_multi_asset.py`). Capitale 10000€, size 0.01 lotti, limiti prop 5% giornaliero / 10% totale (iniziale + high-watermark).
- **Lungo vs ponte corto separati:** `csv_storico` = serie lunga (per XAUUSD troncata agli ultimi 400k M1 per runtime, dichiarato). `ponte_2026` = ~50k M1 (~1-2 mesi) **OOS/corto**: marcato NON ROBUSTO.
- **Caveat motore/size:** PnL scalato con `dimensione=1.0` e commissione su `lotti=0.01` (semplificazione del motore comune); confrontare soprattutto PF/R/DD%, non l’euro assoluto tra asset con contract size diversi. Per FX i PnL assoluti su 0.01 lotto sono molto piccoli (quasi rumore su ponte corto).
- Campione <30 trade o solo ponte => **NON ROBUSTO** (non usare per decisioni reali).

## Tabella sintetica (per asset / TF / periodo)

| asset | TF | periodo | dati | miglior setup RENDIMENTO | trade | WR% | PnL€ | PF | R tot | DD% | DDgg% | prop | miglior setup PROP | trade | WR% | PnL€ | PF | R tot | DD% | DDgg% | prop | robustezza |
|---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|:---:|---|---:|---:|---:|---:|---:|---:|---:|:---:|---|
|EURUSD|M15|csv_storico|LUNGO csv_storico|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|191|0.0|-5.75|0.00|-5418.715|0.06|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|191|0.0|-5.75|0.00|-5418.715|0.06|0.0|OK|ok (campione sufficiente)|
|EURUSD|M30|csv_storico|LUNGO csv_storico|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|107|0.0|-3.23|0.00|-2132.406|0.03|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|107|0.0|-3.23|0.00|-2132.406|0.03|0.0|OK|ok (campione sufficiente)|
|EURUSD|H1|csv_storico|LUNGO csv_storico|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|50|0.0|-1.51|0.00|-620.058|0.02|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|50|0.0|-1.51|0.00|-620.058|0.02|0.0|OK|ok (campione sufficiente)|
|EURUSD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.6|0.00|-761.468|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.6|0.00|-761.468|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)|
|EURUSD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.6|0.00|-486.017|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.6|0.00|-486.017|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)|
|EURUSD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|11|0.0|-0.33|0.00|-138.165|0.0|0.0|OK|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|11|0.0|-0.33|0.00|-138.165|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (11 trade)|
|GBPUSD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|21|0.0|-0.64|0.00|-674.543|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|21|0.0|-0.64|0.00|-674.543|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (21 trade)|
|GBPUSD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|13|0.0|-0.4|0.00|-284.819|0.0|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|13|0.0|-0.4|0.00|-284.819|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (13 trade)|
|GBPUSD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|10|0.0|-0.28|0.00|-93.246|0.0|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|10|0.0|-0.28|0.00|-93.246|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (10 trade)|
|AUDUSD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|22|0.0|-0.67|0.00|-889.521|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|22|0.0|-0.67|0.00|-889.521|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (22 trade)|
|AUDUSD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|14|0.0|-0.41|0.00|-293.733|0.0|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|14|0.0|-0.41|0.00|-293.733|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (14 trade)|
|AUDUSD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|12|0.0|-0.35|0.00|-184.333|0.0|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|12|0.0|-0.35|0.00|-184.333|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (12 trade)|
|USDCAD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.61|0.00|-730.798|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.61|0.00|-730.798|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)|
|USDCAD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|15|0.0|-0.45|0.00|-376.352|0.0|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|15|0.0|-0.45|0.00|-376.352|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (15 trade)|
|USDCAD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|15|0.0|-0.43|0.00|-195.7|0.0|0.0|OK|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|15|0.0|-0.43|0.00|-195.7|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (15 trade)|
|USDCHF|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|21|0.0|-0.63|0.00|-882.123|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|21|0.0|-0.63|0.00|-882.123|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (21 trade)|
|USDCHF|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|14|0.0|-0.42|0.00|-348.439|0.0|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|14|0.0|-0.42|0.00|-348.439|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (14 trade)|
|USDCHF|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|breakout_donchian55 SL2.0ATR RR3.0|14|0.0|-0.41|0.00|-182.218|0.0|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|14|0.0|-0.41|0.00|-182.218|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (14 trade)|
|NZDUSD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.6|0.00|-1048.523|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.6|0.00|-1048.523|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)|
|NZDUSD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|26|0.0|-0.79|0.00|-663.703|0.01|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|26|0.0|-0.79|0.00|-663.703|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (26 trade)|
|NZDUSD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|breakout_donchian55 SL2.0ATR RR3.0|16|0.0|-0.49|0.00|-268.58|0.0|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|16|0.0|-0.49|0.00|-268.58|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (16 trade)|
|EURGBP|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.6|0.00|-1542.33|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|0.0|-0.6|0.00|-1542.33|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)|
|EURGBP|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|26|0.0|-0.78|0.00|-1035.354|0.01|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|26|0.0|-0.78|0.00|-1035.354|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (26 trade)|
|EURGBP|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross10/30 SL2.0ATR RR2.0|13|0.0|-0.4|0.00|-344.32|0.0|0.0|OK|ema_cross10/30 SL2.0ATR RR2.0|13|0.0|-0.4|0.00|-344.32|0.0|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (13 trade)|
|USDJPY|M15|csv_storico|LUNGO csv_storico|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|144|47.22|-7.14|0.64|-36.401|0.08|0.01|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|144|47.22|-7.14|0.64|-36.401|0.08|0.01|OK|ok (campione sufficiente)|
|USDJPY|M30|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|177|33.33|-1.64|0.97|2.928|0.13|0.02|OK|ema_cross20/50 SL2.0ATR RR2.5|177|33.33|-1.64|0.97|2.928|0.13|0.02|OK|ok (campione sufficiente)|
|USDJPY|H1|csv_storico|LUNGO csv_storico|ema_cross10/30 SL2.0ATR RR2.0|127|44.09|11.59|1.27|28.228|0.09|0.02|OK|ema_cross10/30 SL2.0ATR RR2.0|127|44.09|11.59|1.27|28.228|0.09|0.02|OK|ok (campione sufficiente)|
|USDJPY|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|22|40.91|-1.29|0.48|-10.394|0.02|0.01|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|22|40.91|-1.29|0.48|-10.394|0.02|0.01|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (22 trade)|
|USDJPY|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|35|45.71|-0.47|0.89|-4.579|0.02|0.01|OK|meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5|34|44.12|-0.19|0.96|-4.869|0.02|0.01|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|USDJPY|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|19|57.89|1.66|1.68|4.808|0.01|0.01|OK|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|19|57.89|1.66|1.68|4.808|0.01|0.01|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (19 trade)|
|EURJPY|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|23|65.22|0.98|1.64|2.494|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|23|65.22|0.98|1.64|2.494|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (23 trade)|
|EURJPY|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5|40|50.0|0.64|1.11|0.555|0.02|0.01|OK|meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5|40|50.0|0.64|1.11|0.555|0.02|0.01|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|EURJPY|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|19|84.21|6.09|7.24|17.305|0.01|0.0|OK|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|19|84.21|6.09|7.24|17.305|0.01|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (19 trade)|
|GBPJPY|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|breakout_donchian20 SL2.0ATR RR3.0|77|33.77|1.06|1.06|9.337|0.05|0.01|OK|breakout_donchian20 SL2.0ATR RR3.0|77|33.77|1.06|1.06|9.337|0.05|0.01|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|GBPJPY|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross10/30 SL2.0ATR RR2.0|30|46.67|2.1|1.32|5.966|0.02|0.01|OK|ema_cross10/30 SL2.0ATR RR2.0|30|46.67|2.1|1.32|5.966|0.02|0.01|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|GBPJPY|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|rsi_mom14 EMA50 th55/45 SL1.5 RR2.0|30|50.0|3.36|1.51|9.244|0.03|0.02|OK|breakout_donchian20 SL2.0ATR RR3.0|19|36.84|4.44|1.72|8.168|0.02|0.02|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|M15|csv_storico(ultimi_400k_M1)|LUNGO csv_storico (troncato ultimi 400k M1 per runtime)|rsi_mom14 EMA50 th60/40 SL1.5 RR2.5|831|32.61|999.06|1.25|110.143|2.76|0.88|FAIL|pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0|823|36.57|759.71|1.19|74.163|2.03|0.62|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|M30|csv_storico(ultimi_400k_M1)|LUNGO csv_storico (troncato ultimi 400k M1 per runtime)|pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0|609|37.93|959.76|1.25|79.422|1.36|0.55|FAIL|pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0|414|38.16|823.64|1.30|58.491|1.81|0.61|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|H1|csv_storico(ultimi_400k_M1)|LUNGO csv_storico (troncato ultimi 400k M1 per runtime)|pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0|286|40.56|952.23|1.40|59.587|2.05|0.8|FAIL|breakout_donchian20 SL1.5ATR RR2.0|345|37.1|341.79|1.09|37.794|4.23|0.99|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|breakout_donchian55 SL2.0ATR RR3.0|54|35.19|360.83|1.52|21.846|1.88|0.83|OK|breakout_donchian55 SL2.0ATR RR3.0|54|35.19|360.83|1.52|21.846|1.88|0.83|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA10/30 RSI14 SL2.0ATR RR3.0|39|35.9|325.02|1.48|15.623|2.08|0.93|OK|pullback_trend EMA10/30 RSI14 SL2.0ATR RR3.0|39|35.9|325.02|1.48|15.623|2.08|0.93|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0|46|45.65|382.04|1.56|15.069|2.24|0.68|OK|pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0|46|45.65|382.04|1.56|15.069|2.24|0.68|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|XAGUSD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|rsi_mom14 EMA50 th60/40 SL1.5 RR2.5|117|40.17|8.8|1.36|27.662|0.03|0.02|OK|rsi_mom14 EMA50 th60/40 SL1.5 RR2.5|117|40.17|8.8|1.36|27.662|0.03|0.02|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|XAGUSD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|28|42.86|10.71|2.06|17.469|0.04|0.02|OK|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|28|42.86|10.71|2.06|17.469|0.04|0.02|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (28 trade)|
|XAGUSD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|breakout_donchian30 SL1.5ATR RR2.5|28|50.0|12.23|2.24|18.754|0.04|0.02|OK|breakout_donchian30 SL1.5ATR RR2.5|28|50.0|12.23|2.24|18.754|0.04|0.02|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (28 trade)|
|US30|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0|10|70.0|839.47|5.82|9.977|1.99|1.67|FAIL|pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0|10|70.0|839.47|5.82|9.977|1.99|1.67|FAIL|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (10 trade)|
|US30|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|11|63.64|694.38|2.22|6.376|4.36|2.79|FAIL|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|13|53.85|142.09|1.11|2.396|6.37|3.2|OK|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (11 trade)|
|US30|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0|11|27.27|-382.07|0.72|-1.905|10.03|4.03|FAIL|pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0|11|27.27|-382.07|0.72|-1.905|10.03|4.03|FAIL|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (11 trade)|
|DJI|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|160|41.25|-7.43|0.25|-123.676|0.08|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|160|41.25|-7.43|0.25|-123.676|0.08|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|DJI|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|90|42.22|-4.25|0.35|-60.356|0.05|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|90|42.22|-4.25|0.35|-60.356|0.05|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|DJI|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|57|40.35|-3.92|0.36|-31.825|0.05|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|57|40.35|-3.92|0.36|-31.825|0.05|0.0|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|US500|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|breakout_donchian30 SL1.5ATR RR2.5|116|35.34|613.41|1.45|27.108|2.4|1.19|OK|breakout_donchian30 SL1.5ATR RR2.5|116|35.34|613.41|1.45|27.108|2.4|1.19|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|US500|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|breakout_donchian30 SL1.5ATR RR2.5|60|40.0|858.89|1.91|23.872|1.64|1.01|OK|breakout_donchian30 SL1.5ATR RR2.5|60|40.0|858.89|1.91|23.872|1.64|1.01|OK|NON ROBUSTO: solo ponte 2026 (corto)|
|US500|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|rsi_mom14 EMA50 th60/40 SL1.5 RR2.5|31|45.16|730.84|2.39|16.869|2.05|1.18|OK|rsi_mom14 EMA50 th60/40 SL1.5 RR2.5|31|45.16|730.84|2.39|16.869|2.05|1.18|OK|NON ROBUSTO: solo ponte 2026 (corto)|

## Dettaglio per-asset/TF (con note)

### EURUSD M15 — csv_storico
- Dati: LUNGO csv_storico (candele M1 periodo: 372024)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=191 WR=0.0% PnL=-5.75€ PF=0.00 R=-5418.715 DD=0.06% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=191 WR=0.0% PnL=-5.75€ PF=0.00 R=-5418.715 DD=0.06% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: ok (campione sufficiente)

### EURUSD M30 — csv_storico
- Dati: LUNGO csv_storico (candele M1 periodo: 372024)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=107 WR=0.0% PnL=-3.23€ PF=0.00 R=-2132.406 DD=0.03% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=107 WR=0.0% PnL=-3.23€ PF=0.00 R=-2132.406 DD=0.03% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: ok (campione sufficiente)

### EURUSD H1 — csv_storico
- Dati: LUNGO csv_storico (candele M1 periodo: 372024)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=50 WR=0.0% PnL=-1.51€ PF=0.00 R=-620.058 DD=0.02% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=50 WR=0.0% PnL=-1.51€ PF=0.00 R=-620.058 DD=0.02% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: ok (campione sufficiente)

### EURUSD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.6€ PF=0.00 R=-761.468 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.6€ PF=0.00 R=-761.468 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)

### EURUSD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.6€ PF=0.00 R=-486.017 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.6€ PF=0.00 R=-486.017 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)

### EURUSD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** → pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0 | trade=11 WR=0.0% PnL=-0.33€ PF=0.00 R=-138.165 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** → pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0 | trade=11 WR=0.0% PnL=-0.33€ PF=0.00 R=-138.165 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (11 trade)

### GBPUSD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=21 WR=0.0% PnL=-0.64€ PF=0.00 R=-674.543 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=21 WR=0.0% PnL=-0.64€ PF=0.00 R=-674.543 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (21 trade)

### GBPUSD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=13 WR=0.0% PnL=-0.4€ PF=0.00 R=-284.819 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=13 WR=0.0% PnL=-0.4€ PF=0.00 R=-284.819 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (13 trade)

### GBPUSD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=10 WR=0.0% PnL=-0.28€ PF=0.00 R=-93.246 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=10 WR=0.0% PnL=-0.28€ PF=0.00 R=-93.246 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (10 trade)

### AUDUSD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=22 WR=0.0% PnL=-0.67€ PF=0.00 R=-889.521 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=22 WR=0.0% PnL=-0.67€ PF=0.00 R=-889.521 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (22 trade)

### AUDUSD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=14 WR=0.0% PnL=-0.41€ PF=0.00 R=-293.733 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=14 WR=0.0% PnL=-0.41€ PF=0.00 R=-293.733 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (14 trade)

### AUDUSD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=12 WR=0.0% PnL=-0.35€ PF=0.00 R=-184.333 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=12 WR=0.0% PnL=-0.35€ PF=0.00 R=-184.333 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (12 trade)

### USDCAD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.61€ PF=0.00 R=-730.798 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.61€ PF=0.00 R=-730.798 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)

### USDCAD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=15 WR=0.0% PnL=-0.45€ PF=0.00 R=-376.352 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=15 WR=0.0% PnL=-0.45€ PF=0.00 R=-376.352 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (15 trade)

### USDCAD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** → pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0 | trade=15 WR=0.0% PnL=-0.43€ PF=0.00 R=-195.7 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** → pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0 | trade=15 WR=0.0% PnL=-0.43€ PF=0.00 R=-195.7 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (15 trade)

### USDCHF M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=21 WR=0.0% PnL=-0.63€ PF=0.00 R=-882.123 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=21 WR=0.0% PnL=-0.63€ PF=0.00 R=-882.123 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (21 trade)

### USDCHF M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=14 WR=0.0% PnL=-0.42€ PF=0.00 R=-348.439 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=14 WR=0.0% PnL=-0.42€ PF=0.00 R=-348.439 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (14 trade)

### USDCHF H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **breakout_donchian55 SL2.0ATR RR3.0** → breakout_donchian55 SL2.0ATR RR3.0 | trade=14 WR=0.0% PnL=-0.41€ PF=0.00 R=-182.218 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **breakout_donchian55 SL2.0ATR RR3.0** → breakout_donchian55 SL2.0ATR RR3.0 | trade=14 WR=0.0% PnL=-0.41€ PF=0.00 R=-182.218 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (14 trade)

### NZDUSD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.6€ PF=0.00 R=-1048.523 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.6€ PF=0.00 R=-1048.523 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)

### NZDUSD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=26 WR=0.0% PnL=-0.79€ PF=0.00 R=-663.703 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=26 WR=0.0% PnL=-0.79€ PF=0.00 R=-663.703 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (26 trade)

### NZDUSD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **breakout_donchian55 SL2.0ATR RR3.0** → breakout_donchian55 SL2.0ATR RR3.0 | trade=16 WR=0.0% PnL=-0.49€ PF=0.00 R=-268.58 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **breakout_donchian55 SL2.0ATR RR3.0** → breakout_donchian55 SL2.0ATR RR3.0 | trade=16 WR=0.0% PnL=-0.49€ PF=0.00 R=-268.58 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (16 trade)

### EURGBP M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.6€ PF=0.00 R=-1542.33 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=20 WR=0.0% PnL=-0.6€ PF=0.00 R=-1542.33 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (20 trade)

### EURGBP M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=26 WR=0.0% PnL=-0.78€ PF=0.00 R=-1035.354 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=26 WR=0.0% PnL=-0.78€ PF=0.00 R=-1035.354 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (26 trade)

### EURGBP H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **ema_cross10/30 SL2.0ATR RR2.0** → ema_cross10/30 SL2.0ATR RR2.0 | trade=13 WR=0.0% PnL=-0.4€ PF=0.00 R=-344.32 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **ema_cross10/30 SL2.0ATR RR2.0** → ema_cross10/30 SL2.0ATR RR2.0 | trade=13 WR=0.0% PnL=-0.4€ PF=0.00 R=-344.32 DD=0.0% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (13 trade)

### USDJPY M15 — csv_storico
- Dati: LUNGO csv_storico (candele M1 periodo: 371643)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=144 WR=47.22% PnL=-7.14€ PF=0.64 R=-36.401 DD=0.08% DDgg=0.01% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=144 WR=47.22% PnL=-7.14€ PF=0.64 R=-36.401 DD=0.08% DDgg=0.01% prop=OK
- Stesso vincitore? sì
- Robustezza: ok (campione sufficiente)

### USDJPY M30 — csv_storico
- Dati: LUNGO csv_storico (candele M1 periodo: 371643)
- Miglior RENDIMENTO: **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=177 WR=33.33% PnL=-1.64€ PF=0.97 R=2.928 DD=0.13% DDgg=0.02% prop=OK
- Miglior PROP (5%/10%): **ema_cross20/50 SL2.0ATR RR2.5** → ema_cross20/50 SL2.0ATR RR2.5 | trade=177 WR=33.33% PnL=-1.64€ PF=0.97 R=2.928 DD=0.13% DDgg=0.02% prop=OK
- Stesso vincitore? sì
- Robustezza: ok (campione sufficiente)

### USDJPY H1 — csv_storico
- Dati: LUNGO csv_storico (candele M1 periodo: 371643)
- Miglior RENDIMENTO: **ema_cross10/30 SL2.0ATR RR2.0** → ema_cross10/30 SL2.0ATR RR2.0 | trade=127 WR=44.09% PnL=11.59€ PF=1.27 R=28.228 DD=0.09% DDgg=0.02% prop=OK
- Miglior PROP (5%/10%): **ema_cross10/30 SL2.0ATR RR2.0** → ema_cross10/30 SL2.0ATR RR2.0 | trade=127 WR=44.09% PnL=11.59€ PF=1.27 R=28.228 DD=0.09% DDgg=0.02% prop=OK
- Stesso vincitore? sì
- Robustezza: ok (campione sufficiente)

### USDJPY M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=22 WR=40.91% PnL=-1.29€ PF=0.48 R=-10.394 DD=0.02% DDgg=0.01% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=22 WR=40.91% PnL=-1.29€ PF=0.48 R=-10.394 DD=0.02% DDgg=0.01% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (22 trade)

### USDJPY M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5 | trade=35 WR=45.71% PnL=-0.47€ PF=0.89 R=-4.579 DD=0.02% DDgg=0.01% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5 | trade=34 WR=44.12% PnL=-0.19€ PF=0.96 R=-4.869 DD=0.02% DDgg=0.01% prop=OK
- Stesso vincitore? NO (dedicato diverso)
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### USDJPY H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5 | trade=19 WR=57.89% PnL=1.66€ PF=1.68 R=4.808 DD=0.01% DDgg=0.01% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5 | trade=19 WR=57.89% PnL=1.66€ PF=1.68 R=4.808 DD=0.01% DDgg=0.01% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (19 trade)

### EURJPY M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=23 WR=65.22% PnL=0.98€ PF=1.64 R=2.494 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=23 WR=65.22% PnL=0.98€ PF=1.64 R=2.494 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (23 trade)

### EURJPY M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5 | trade=40 WR=50.0% PnL=0.64€ PF=1.11 R=0.555 DD=0.02% DDgg=0.01% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB30k2.0 RSI14 SL1.5ATR RR1.5 | trade=40 WR=50.0% PnL=0.64€ PF=1.11 R=0.555 DD=0.02% DDgg=0.01% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### EURJPY H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5 | trade=19 WR=84.21% PnL=6.09€ PF=7.24 R=17.305 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5 | trade=19 WR=84.21% PnL=6.09€ PF=7.24 R=17.305 DD=0.01% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (19 trade)

### GBPJPY M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **breakout_donchian20 SL2.0ATR RR3.0** → breakout_donchian20 SL2.0ATR RR3.0 | trade=77 WR=33.77% PnL=1.06€ PF=1.06 R=9.337 DD=0.05% DDgg=0.01% prop=OK
- Miglior PROP (5%/10%): **breakout_donchian20 SL2.0ATR RR3.0** → breakout_donchian20 SL2.0ATR RR3.0 | trade=77 WR=33.77% PnL=1.06€ PF=1.06 R=9.337 DD=0.05% DDgg=0.01% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### GBPJPY M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **ema_cross10/30 SL2.0ATR RR2.0** → ema_cross10/30 SL2.0ATR RR2.0 | trade=30 WR=46.67% PnL=2.1€ PF=1.32 R=5.966 DD=0.02% DDgg=0.01% prop=OK
- Miglior PROP (5%/10%): **ema_cross10/30 SL2.0ATR RR2.0** → ema_cross10/30 SL2.0ATR RR2.0 | trade=30 WR=46.67% PnL=2.1€ PF=1.32 R=5.966 DD=0.02% DDgg=0.01% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### GBPJPY H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **rsi_mom14 EMA50 th55/45 SL1.5 RR2.0** → rsi_mom14 EMA50 th55/45 SL1.5 RR2.0 | trade=30 WR=50.0% PnL=3.36€ PF=1.51 R=9.244 DD=0.03% DDgg=0.02% prop=OK
- Miglior PROP (5%/10%): **breakout_donchian20 SL2.0ATR RR3.0** → breakout_donchian20 SL2.0ATR RR3.0 | trade=19 WR=36.84% PnL=4.44€ PF=1.72 R=8.168 DD=0.02% DDgg=0.02% prop=OK
- Stesso vincitore? NO (dedicato diverso)
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### XAUUSD M15 — csv_storico(ultimi_400k_M1)
- Dati: LUNGO csv_storico (troncato ultimi 400k M1 per runtime) (candele M1 periodo: 400000)
- Miglior RENDIMENTO: **rsi_mom14 EMA50 th60/40 SL1.5 RR2.5** → rsi_mom14 EMA50 th60/40 SL1.5 RR2.5 | trade=831 WR=32.61% PnL=999.06€ PF=1.25 R=110.143 DD=2.76% DDgg=0.88% prop=FAIL
- Miglior PROP (5%/10%): **pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0 | trade=823 WR=36.57% PnL=759.71€ PF=1.19 R=74.163 DD=2.03% DDgg=0.62% prop=OK
- Stesso vincitore? NO (dedicato diverso)
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### XAUUSD M30 — csv_storico(ultimi_400k_M1)
- Dati: LUNGO csv_storico (troncato ultimi 400k M1 per runtime) (candele M1 periodo: 400000)
- Miglior RENDIMENTO: **pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0 | trade=609 WR=37.93% PnL=959.76€ PF=1.25 R=79.422 DD=1.36% DDgg=0.55% prop=FAIL
- Miglior PROP (5%/10%): **pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0 | trade=414 WR=38.16% PnL=823.64€ PF=1.30 R=58.491 DD=1.81% DDgg=0.61% prop=OK
- Stesso vincitore? NO (dedicato diverso)
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### XAUUSD H1 — csv_storico(ultimi_400k_M1)
- Dati: LUNGO csv_storico (troncato ultimi 400k M1 per runtime) (candele M1 periodo: 400000)
- Miglior RENDIMENTO: **pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0 | trade=286 WR=40.56% PnL=952.23€ PF=1.40 R=59.587 DD=2.05% DDgg=0.8% prop=FAIL
- Miglior PROP (5%/10%): **breakout_donchian20 SL1.5ATR RR2.0** → breakout_donchian20 SL1.5ATR RR2.0 | trade=345 WR=37.1% PnL=341.79€ PF=1.09 R=37.794 DD=4.23% DDgg=0.99% prop=OK
- Stesso vincitore? NO (dedicato diverso)
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### XAUUSD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **breakout_donchian55 SL2.0ATR RR3.0** → breakout_donchian55 SL2.0ATR RR3.0 | trade=54 WR=35.19% PnL=360.83€ PF=1.52 R=21.846 DD=1.88% DDgg=0.83% prop=OK
- Miglior PROP (5%/10%): **breakout_donchian55 SL2.0ATR RR3.0** → breakout_donchian55 SL2.0ATR RR3.0 | trade=54 WR=35.19% PnL=360.83€ PF=1.52 R=21.846 DD=1.88% DDgg=0.83% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### XAUUSD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **pullback_trend EMA10/30 RSI14 SL2.0ATR RR3.0** → pullback_trend EMA10/30 RSI14 SL2.0ATR RR3.0 | trade=39 WR=35.9% PnL=325.02€ PF=1.48 R=15.623 DD=2.08% DDgg=0.93% prop=OK
- Miglior PROP (5%/10%): **pullback_trend EMA10/30 RSI14 SL2.0ATR RR3.0** → pullback_trend EMA10/30 RSI14 SL2.0ATR RR3.0 | trade=39 WR=35.9% PnL=325.02€ PF=1.48 R=15.623 DD=2.08% DDgg=0.93% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### XAUUSD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0 | trade=46 WR=45.65% PnL=382.04€ PF=1.56 R=15.069 DD=2.24% DDgg=0.68% prop=OK
- Miglior PROP (5%/10%): **pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0 | trade=46 WR=45.65% PnL=382.04€ PF=1.56 R=15.069 DD=2.24% DDgg=0.68% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### XAGUSD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **rsi_mom14 EMA50 th60/40 SL1.5 RR2.5** → rsi_mom14 EMA50 th60/40 SL1.5 RR2.5 | trade=117 WR=40.17% PnL=8.8€ PF=1.36 R=27.662 DD=0.03% DDgg=0.02% prop=OK
- Miglior PROP (5%/10%): **rsi_mom14 EMA50 th60/40 SL1.5 RR2.5** → rsi_mom14 EMA50 th60/40 SL1.5 RR2.5 | trade=117 WR=40.17% PnL=8.8€ PF=1.36 R=27.662 DD=0.03% DDgg=0.02% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### XAGUSD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** → pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0 | trade=28 WR=42.86% PnL=10.71€ PF=2.06 R=17.469 DD=0.04% DDgg=0.02% prop=OK
- Miglior PROP (5%/10%): **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** → pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0 | trade=28 WR=42.86% PnL=10.71€ PF=2.06 R=17.469 DD=0.04% DDgg=0.02% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (28 trade)

### XAGUSD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **breakout_donchian30 SL1.5ATR RR2.5** → breakout_donchian30 SL1.5ATR RR2.5 | trade=28 WR=50.0% PnL=12.23€ PF=2.24 R=18.754 DD=0.04% DDgg=0.02% prop=OK
- Miglior PROP (5%/10%): **breakout_donchian30 SL1.5ATR RR2.5** → breakout_donchian30 SL1.5ATR RR2.5 | trade=28 WR=50.0% PnL=12.23€ PF=2.24 R=18.754 DD=0.04% DDgg=0.02% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (28 trade)

### US30 M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0 | trade=10 WR=70.0% PnL=839.47€ PF=5.82 R=9.977 DD=1.99% DDgg=1.67% prop=FAIL
- Miglior PROP (5%/10%): **pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0 | trade=10 WR=70.0% PnL=839.47€ PF=5.82 R=9.977 DD=1.99% DDgg=1.67% prop=FAIL
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (10 trade)

### US30 M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** → meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5 | trade=11 WR=63.64% PnL=694.38€ PF=2.22 R=6.376 DD=4.36% DDgg=2.79% prop=FAIL
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=13 WR=53.85% PnL=142.09€ PF=1.11 R=2.396 DD=6.37% DDgg=3.2% prop=OK
- Stesso vincitore? NO (dedicato diverso)
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (11 trade)

### US30 H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0 | trade=11 WR=27.27% PnL=-382.07€ PF=0.72 R=-1.905 DD=10.03% DDgg=4.03% prop=FAIL
- Miglior PROP (5%/10%): **pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0** → pullback_trend EMA10/30 RSI14 SL1.5ATR RR2.0 | trade=11 WR=27.27% PnL=-382.07€ PF=0.72 R=-1.905 DD=10.03% DDgg=4.03% prop=FAIL
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (11 trade)

### DJI M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=160 WR=41.25% PnL=-7.43€ PF=0.25 R=-123.676 DD=0.08% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=160 WR=41.25% PnL=-7.43€ PF=0.25 R=-123.676 DD=0.08% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### DJI M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=90 WR=42.22% PnL=-4.25€ PF=0.35 R=-60.356 DD=0.05% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=90 WR=42.22% PnL=-4.25€ PF=0.35 R=-60.356 DD=0.05% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### DJI H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=57 WR=40.35% PnL=-3.92€ PF=0.36 R=-31.825 DD=0.05% DDgg=0.0% prop=OK
- Miglior PROP (5%/10%): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** → meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2 | trade=57 WR=40.35% PnL=-3.92€ PF=0.36 R=-31.825 DD=0.05% DDgg=0.0% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### US500 M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **breakout_donchian30 SL1.5ATR RR2.5** → breakout_donchian30 SL1.5ATR RR2.5 | trade=116 WR=35.34% PnL=613.41€ PF=1.45 R=27.108 DD=2.4% DDgg=1.19% prop=OK
- Miglior PROP (5%/10%): **breakout_donchian30 SL1.5ATR RR2.5** → breakout_donchian30 SL1.5ATR RR2.5 | trade=116 WR=35.34% PnL=613.41€ PF=1.45 R=27.108 DD=2.4% DDgg=1.19% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### US500 M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **breakout_donchian30 SL1.5ATR RR2.5** → breakout_donchian30 SL1.5ATR RR2.5 | trade=60 WR=40.0% PnL=858.89€ PF=1.91 R=23.872 DD=1.64% DDgg=1.01% prop=OK
- Miglior PROP (5%/10%): **breakout_donchian30 SL1.5ATR RR2.5** → breakout_donchian30 SL1.5ATR RR2.5 | trade=60 WR=40.0% PnL=858.89€ PF=1.91 R=23.872 DD=1.64% DDgg=1.01% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

### US500 H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) (candele M1 periodo: 50000)
- Miglior RENDIMENTO: **rsi_mom14 EMA50 th60/40 SL1.5 RR2.5** → rsi_mom14 EMA50 th60/40 SL1.5 RR2.5 | trade=31 WR=45.16% PnL=730.84€ PF=2.39 R=16.869 DD=2.05% DDgg=1.18% prop=OK
- Miglior PROP (5%/10%): **rsi_mom14 EMA50 th60/40 SL1.5 RR2.5** → rsi_mom14 EMA50 th60/40 SL1.5 RR2.5 | trade=31 WR=45.16% PnL=730.84€ PF=2.39 R=16.869 DD=2.05% DDgg=1.18% prop=OK
- Stesso vincitore? sì
- Robustezza: NON ROBUSTO: solo ponte 2026 (corto)

## 10 regole pratiche "cosa usare dove" (da questi dati)

1. **XAUUSD (oro, lungo csv_storico ultimi 400k M1)**: preferire pullback-trend / RSI-momentum in direzione trend (EMA10/30 o EMA20/50, SL 1.5-2 ATR, RR 2-3). È l’unico asset con edge chiaro e campione ampio qui; usare M15/M30 per rendimento, M30/H1 per DD più controllato.
2. **XAUUSD (ponte 2026, OOS corto)**: breakout Donchian55 (M15) o pullback EMA10/30 (M30/H1) hanno retto meglio sul frammento recente, ma campione piccolo → NON robusto; trattare come conferma OOS, non come prova.
3. **Indici US (US500, US30) su ponte corto**: momentum/breakout (US500: breakout_donchian30 M15/M30, RSI_mom M1H; US30: pullback EMA10/30 M15) mostrano PnL positivo ma su ~50k M1 e con DD% elevato (fino ~9%) → solo “candidato prop aggressivo”, NON robusto.
4. **US30 M30 prop vs rendimento divergono**: rendimento sceglie meanrev BB (PnL maggiore ma DD 5.86%), prop sceglie meanrev BB k=2.5 più stretto (PnL minore ma DD 1.73%). Per prop privilegiare la variante a DD minore, non quella a PnL maggiore.
5. **EURUSD (lungo 2025 + ponte)**: nessun edge positivo nei candidati testati (tutti negativi). Non forzare un setup: serve ricerca dedicata diversa (session/range, filtri volatilità) o restare flat. Non usare gli stessi setup oro su EURUSD.
6. **USDJPY (lungo 2025)**: unico segnale decente = `ema_cross10/30` su H1 (PnL +11.59€, DD 5.61%, prop OK ma margine DD vicino al limite). M15/M30 negativi. Usare solo H1 trend-following, con rischio ridotto.
7. **Cross JPY (EURJPY, GBPJPY) su ponte corto**: mean-reversion BB (EURJPY) e breakout/EMA-cross/RSI-mom (GBPJPY) escono migliori nel frammento, ma campione corto → NON robusto. Segnare come ipotesi da validare su storico lungo prima di usarli.
8. **FX minori (AUDUSD, USDCAD, USDCHF, NZDUSD, EURGBP) ponte corto**: tutti negativi o ~zero sui candidati testati. Non c’è setup dedicato affidabile qui: evitare over-trading; se proprio si opera, solo meanrev BB k=2.5 come “meno peggio” e con size minima.
9. **Regola prop (5%/10%)**: preferire setup con `prop=OK`, DD totale < 5% e DD giornaliero << 5%; scartare comunque se <30 trade. Il “miglior rendimento” spesso coincide col “miglior prop” sui ponti corti solo perché tutto è marginale — non fidarsi.
10. **Validazione obbligatoria prima di uso reale**: nessun risultato qui è robusto per live. Serve walk-forward su storico lungo per ogni asset, conferma su ponte/OOS separato, e poi solo demo/paper. MAI soldi reali; MAI aggiornare l’app in uso.

## File prodotti
- JSON: `laboratorio/ricerca_strategie/risultati/SETUP_DEDICATI_PER_ASSET_TF.json`
- MD: `laboratorio/ricerca_strategie/risultati/SETUP_DEDICATI_PER_ASSET_TF.md`

## Nota finale
Ricerca esplorativa su dati locali. I vincitori sono “migliori nel set testato”, non strategie validate. Separazione lungo/ponte rispettata; nessun merge di serie. Nessuna modifica ad app/ponte/installer/conti.