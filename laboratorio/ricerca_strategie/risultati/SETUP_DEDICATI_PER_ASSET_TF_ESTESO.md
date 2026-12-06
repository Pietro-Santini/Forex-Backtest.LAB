# Setup dedicati per asset e timeframe — ESTESO (simulazione)

Generato: 2026-12-05T20:21:21.323173+00:00

## Limiti / onestà
- **Sola simulazione** su dati locali OHLCV M1. **Nessun ordine reale**, nessun ponte live.
- **No footprint/DOM/book reale.** Filtro volume-profile = **proxy** basato su `tick_volume` per bin prezzo (20 bin, finestra 240 barre TF). Non è volume reale DOM/footprint.
- **Tick_volume disponibile solo nel ponte 2026** (JSON). Lo storico csv_storico (npz) non contiene tick_volume: il filtro volume-proxy **NON è testabile** sul lungo storico.
- Costi modello: commissione 1.50 €/lato/lotto + slippage 1 pip/lato. Capitale 10000€, rischio 0.5% compounding (simulato su R-multiple), limiti prop 5% giornaliero / 10% totale (iniziale + high-watermark).
- `csv_storico` = serie lunga (per XAUUSD troncata agli ultimi 400k M1 per runtime). `ponte_2026` = ~50k M1 (~1-2 mesi) **OOS/corto**: marcato NON ROBUSTO.
- Caveat motore/size: PnL fixed-lot scalato con `dimensione=1.0` e commissione su `lotti=0.01` (semplificazione del motore comune); confrontare soprattutto PF/R/DD%, non l’euro assoluto tra asset con contract size diversi. Il compounding 0.5% è simulato su R-multiple (indipendente dal contract size).
- Campione <30 trade o solo ponte => **NON ROBUSTO**.

## Tabella sintetica (per asset / TF / periodo) — baseline senza filtro volume

| asset | TF | periodo | dati | miglior RENDIMENTO | trade | WR% | PnL€ | PF | R tot | DD% | DDgg% | prop | miglior PROP (comp 0.5%) | trade | ret% | PF | R tot | DD% | DDgg% | prop | stesso? | robustezza |
|---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|:---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
|EURUSD|M5|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|1031|0.0|-31.22|0.0|0.0|0.31|0.0|OK|breakout_donchian20 SL1.5ATR RR2.0|1|-24.924|0.0|-49.849|24.924|24.924|FAIL|no|ok (campione sufficiente)|
|EURUSD|M5|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|126|0.0|-3.8|0.0|0.0|0.04|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|1|-19.614|0.0|-39.229|19.614|19.614|FAIL|no|NON ROBUSTO: solo ponte 2026 (corto)|
|EURUSD|M15|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|321|0.0|-9.77|0.0|0.0|0.1|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|1|-5.382|0.0|-10.765|5.382|5.382|FAIL|no|ok (campione sufficiente)|
|EURUSD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|44|0.0|-1.32|0.0|0.0|0.01|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|1|-16.715|0.0|-33.431|16.715|16.715|FAIL|sì|NON ROBUSTO: solo ponte 2026 (corto)|
|EURUSD|M30|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|156|0.0|-4.66|0.0|0.0|0.05|0.0|OK|breakout_donchian20 SL1.5ATR RR2.0|1|-6.279|0.0|-12.557|6.279|6.279|FAIL|no|ok (campione sufficiente)|
|EURUSD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|27|0.0|-0.82|0.0|0.0|0.01|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|1|-6.096|0.0|-12.192|6.096|6.096|FAIL|no|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (27 trade)|
|EURUSD|H1|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|76|0.0|-2.2|0.0|0.0|0.02|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|2|-6.144|0.0|-12.482|6.144|6.144|FAIL|no|ok (campione sufficiente)|
|EURUSD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|11|0.0|-0.33|0.0|0.0|0.0|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|1|-5.192|0.0|-10.384|5.192|5.192|FAIL|no|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (11 trade)|
|EURUSD|H4|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|23|0.0|-0.66|0.0|0.0|0.01|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|3|-5.183|0.0|-10.541|5.183|5.183|FAIL|sì|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (23 trade)|
|EURUSD|H4|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|2|0.0|-0.05|0.0|0.0|0.0|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|2|-5.438|0.0|-11.028|5.438|5.438|FAIL|sì|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (2 trade)|
|USDJPY|M5|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|991|28.66|-52.81|0.627|0.0|0.54|0.0|OK|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|12|-5.262|0.206|-10.753|5.262|5.262|FAIL|no|ok (campione sufficiente)|
|USDJPY|M5|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|189|44.97|-7.18|0.399|0.0|0.07|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|17|-5.168|0.457|-10.489|5.168|5.168|FAIL|no|NON ROBUSTO: solo ponte 2026 (corto)|
|USDJPY|M15|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|348|29.89|-16.67|0.784|0.0|0.17|0.0|OK|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|12|-5.295|0.205|-10.819|5.295|5.295|FAIL|no|ok (campione sufficiente)|
|USDJPY|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|64|48.44|-1.95|0.67|0.0|0.03|0.0|OK|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|8|-5.23|0.056|-10.696|5.23|5.23|FAIL|no|NON ROBUSTO: solo ponte 2026 (corto)|
|USDJPY|M30|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|151|35.76|2.54|1.058|0.0|0.12|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|9|-5.036|0.0|-10.306|5.036|5.036|FAIL|no|ok (campione sufficiente)|
|USDJPY|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|35|42.86|-1.58|0.66|0.0|0.02|0.0|OK|pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0|8|-5.131|0.0|-10.501|5.131|5.131|FAIL|no|NON ROBUSTO: solo ponte 2026 (corto)|
|USDJPY|H1|csv_storico|LUNGO csv_storico|ema_cross20/50 SL2.0ATR RR2.5|80|38.75|5.8|1.194|0.0|0.05|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|80|10.105|1.359|19.839|3.757|3.1|OK|sì|ok (campione sufficiente)|
|USDJPY|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|34|47.06|0.57|1.106|0.0|0.03|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|15|-3.981|0.412|-8.045|3.981|3.981|OK|no|NON ROBUSTO: solo ponte 2026 (corto)|
|USDJPY|H4|csv_storico|LUNGO csv_storico|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|62|48.39|7.89|1.294|0.0|0.08|0.0|OK|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|38|-1.56|0.86|-3.029|3.183|2.123|OK|no|ok (campione sufficiente)|
|USDJPY|H4|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|6|66.67|1.66|2.514|0.0|0.01|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|2|-0.019|0.964|-0.033|0.537|0.537|OK|no|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (6 trade)|
|XAUUSD|M5|csv_storico|LUNGO csv_storico|rsi_mom14 EMA50 th60/40 SL1.5ATR RR2.5|2352|30.74|992.28|1.143|0.0|2.35|0.0|OK|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|69|-5.108|0.774|-10.239|5.848|5.108|FAIL|no|ok (campione sufficiente)|
|XAUUSD|M5|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0|378|36.51|303.36|1.165|0.0|2.0|0.0|OK|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|175|17.71|1.272|34.078|7.944|1.856|OK|no|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|M15|csv_storico|LUNGO csv_storico|rsi_mom14 EMA50 th60/40 SL1.5ATR RR2.5|778|32.9|991.82|1.261|0.0|1.98|0.0|OK|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|30|-5.067|0.537|-10.3|5.813|5.067|FAIL|no|ok (campione sufficiente)|
|XAUUSD|M15|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|68|30.88|467.07|1.555|0.0|1.86|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|49|9.641|1.578|18.867|2.528|1.54|OK|no|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|M30|csv_storico|LUNGO csv_storico|breakout_donchian55 SL2.0ATR RR3.0|172|33.14|883.18|1.506|0.0|2.32|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|172|30.72|1.485|55.132|7.411|1.866|OK|sì|ok (campione sufficiente)|
|XAUUSD|M30|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0|62|38.71|275.28|1.417|0.0|1.98|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|19|5.884|2.14|11.59|1.496|1.496|OK|no|NON ROBUSTO: solo ponte 2026 (corto)|
|XAUUSD|H1|csv_storico|LUNGO csv_storico|breakout_donchian55 SL2.0ATR RR3.0|92|35.87|1001.73|1.794|0.0|2.67|0.0|OK|breakout_donchian55 SL2.0ATR RR3.0|92|21.45|1.675|39.749|5.572|0.0|OK|sì|ok (campione sufficiente)|
|XAUUSD|H1|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|ema_cross20/50 SL2.0ATR RR2.5|9|55.56|223.52|2.383|0.0|1.5|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|9|4.289|3.092|8.486|0.518|0.0|OK|sì|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (9 trade)|
|XAUUSD|H4|csv_storico|LUNGO csv_storico|breakout_donchian20 SL1.5ATR RR2.0|72|44.44|970.71|1.876|0.0|1.57|0.0|OK|ema_cross10/30 SL1.5ATR RR2.0|32|10.497|2.422|20.168|1.113|0.513|OK|no|ok (campione sufficiente)|
|XAUUSD|H4|ponte_2026|PONTE 2026 corto (OOS se esiste storico)|breakout_donchian20 SL1.5ATR RR2.0|10|60.0|297.22|2.15|0.0|2.02|0.0|OK|ema_cross20/50 SL2.0ATR RR2.5|3|2.002|4.953|3.998|0.506|0.0|OK|no|NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (10 trade)|

## Volume-profile proxy (tick_volume) — confronto vs baseline

Nota: testato solo su periodi con tick_volume (ponte 2026). Per csv_storico: **non testabile** (npz senza tick_volume).

| asset | TF | periodo | filtro | setup (best con filtro) | trade base | PnL base | PF base | DD base | trade filt | PnL filt | PF filt | DD filt | ΔPnL | ΔPF | ΔDD | prop base | prop filt | verdetto |
|---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
|EURUSD|M5|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|EURUSD|M5|ponte_2026|hvn|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|222|-6.7|0.0|0.07|71|-2.15|0.0|0.02|+4.55|+0.000|-0.050|FAIL|FAIL|MIGLIORA|
|EURUSD|M5|ponte_2026|lvn_reject|ema_cross20/50 SL2.0ATR RR2.5|126|-3.8|0.0|0.04|117|-3.52|0.0|0.04|+0.28|+0.000|+0.000|FAIL|FAIL|MIGLIORA|
|EURUSD|M15|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|EURUSD|M15|ponte_2026|hvn|breakout_donchian55 SL2.0ATR RR3.0|57|-1.72|0.0|0.02|22|-0.66|0.0|0.01|+1.06|+0.000|-0.010|FAIL|FAIL|MIGLIORA|
|EURUSD|M15|ponte_2026|lvn_reject|ema_cross20/50 SL2.0ATR RR2.5|44|-1.32|0.0|0.01|36|-1.09|0.0|0.01|+0.23|+0.000|+0.000|FAIL|FAIL|MIGLIORA|
|EURUSD|M30|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|EURUSD|M30|ponte_2026|hvn|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|36|-1.07|0.0|0.01|10|-0.29|0.0|0.0|+0.78|+0.000|-0.010|FAIL|FAIL|MIGLIORA|
|EURUSD|M30|ponte_2026|lvn_reject|breakout_donchian55 SL2.0ATR RR3.0|27|-0.82|0.0|0.01|18|-0.53|0.0|0.01|+0.29|+0.000|+0.000|FAIL|FAIL|MIGLIORA|
|EURUSD|H1|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|EURUSD|H1|ponte_2026|hvn|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|20|-0.62|0.0|0.01|4|-0.12|0.0|0.0|+0.50|+0.000|-0.010|FAIL|FAIL|MIGLIORA|
|EURUSD|H1|ponte_2026|lvn_reject|ema_cross20/50 SL2.0ATR RR2.5|14|-0.41|0.0|0.0|9|-0.25|0.0|0.0|+0.16|+0.000|+0.000|FAIL|FAIL|MIGLIORA|
|EURUSD|H4|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|EURUSD|H4|ponte_2026|hvn|ema_cross10/30 SL1.5ATR RR2.0|8|-0.24|0.0|0.0|0|0.0|0.0|0.0|+0.24|+0.000|+0.000|FAIL|OK|MIGLIORA|
|EURUSD|H4|ponte_2026|lvn_reject|ema_cross10/30 SL1.5ATR RR2.0|8|-0.24|0.0|0.0|0|0.0|0.0|0.0|+0.24|+0.000|+0.000|FAIL|OK|MIGLIORA|
|USDJPY|M5|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|USDJPY|M5|ponte_2026|hvn|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|189|-7.18|0.399|0.07|73|-3.23|0.332|0.03|+3.95|-0.067|-0.040|FAIL|FAIL|MIGLIORA|
|USDJPY|M5|ponte_2026|lvn_reject|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|189|-7.18|0.399|0.07|136|-5.11|0.408|0.06|+2.07|+0.009|-0.010|FAIL|FAIL|MIGLIORA|
|USDJPY|M15|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|USDJPY|M15|ponte_2026|hvn|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|64|-1.95|0.67|0.03|21|-0.47|0.757|0.01|+1.48|+0.087|-0.020|FAIL|OK|MIGLIORA|
|USDJPY|M15|ponte_2026|lvn_reject|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|64|-1.95|0.67|0.03|38|-0.62|0.811|0.01|+1.33|+0.141|-0.020|FAIL|OK|MIGLIORA|
|USDJPY|M30|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|USDJPY|M30|ponte_2026|hvn|ema_cross20/50 SL2.0ATR RR2.5|33|-2.63|0.642|0.04|14|0.47|1.191|0.02|+3.10|+0.549|-0.020|FAIL|OK|MIGLIORA|
|USDJPY|M30|ponte_2026|lvn_reject|meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2|35|-1.58|0.66|0.02|21|-0.53|0.795|0.01|+1.05|+0.135|-0.010|FAIL|OK|MIGLIORA|
|USDJPY|H1|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|USDJPY|H1|ponte_2026|hvn|ema_cross10/30 SL1.5ATR RR2.0|28|-2.33|0.624|0.03|8|0.13|1.096|0.01|+2.46|+0.472|-0.020|OK|OK|MIGLIORA|
|USDJPY|H1|ponte_2026|lvn_reject|meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5|34|0.57|1.106|0.03|16|-0.4|0.85|0.02|-0.97|-0.256|-0.010|OK|OK|MISTO/NEUTRO|
|USDJPY|H4|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|USDJPY|H4|ponte_2026|hvn|ema_cross10/30 SL1.5ATR RR2.0|8|-0.97|0.668|0.02|0|0.0|0.0|0.0|+0.97|-0.668|-0.020|OK|OK|MIGLIORA|
|USDJPY|H4|ponte_2026|lvn_reject|ema_cross10/30 SL1.5ATR RR2.0|8|-0.97|0.668|0.02|0|0.0|0.0|0.0|+0.97|-0.668|-0.020|OK|OK|MIGLIORA|
|XAUUSD|M5|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|XAUUSD|M5|ponte_2026|hvn|pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0|378|303.36|1.165|2.0|265|239.81|1.196|1.9|-63.55|+0.031|-0.100|OK|FAIL|MISTO/NEUTRO|
|XAUUSD|M5|ponte_2026|lvn_reject|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|175|236.94|1.176|2.44|169|284.85|1.227|1.8|+47.91|+0.051|-0.640|OK|OK|MIGLIORA|
|XAUUSD|M15|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|XAUUSD|M15|ponte_2026|hvn|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|68|467.07|1.555|1.86|54|250.04|1.4|2.35|-217.03|-0.155|+0.490|OK|FAIL|MISTO/NEUTRO|
|XAUUSD|M15|ponte_2026|lvn_reject|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|68|467.07|1.555|1.86|63|513.36|1.696|1.86|+46.29|+0.141|+0.000|OK|OK|MIGLIORA|
|XAUUSD|M30|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|XAUUSD|M30|ponte_2026|hvn|pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0|62|275.28|1.417|1.98|45|328.82|1.808|1.44|+53.54|+0.391|-0.540|FAIL|OK|MIGLIORA|
|XAUUSD|M30|ponte_2026|lvn_reject|ema_cross20/50 SL2.0ATR RR2.5|19|262.42|2.023|1.22|17|344.31|2.778|1.04|+81.89|+0.755|-0.180|OK|OK|MIGLIORA|
|XAUUSD|H1|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|XAUUSD|H1|ponte_2026|hvn|pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0|19|148.6|1.327|2.1|9|379.48|3.972|1.31|+230.88|+2.645|-0.790|OK|OK|MIGLIORA|
|XAUUSD|H1|ponte_2026|lvn_reject|breakout_donchian55 SL2.0ATR RR3.0|20|67.96|1.126|2.72|10|330.24|2.591|2.38|+262.28|+1.465|-0.340|OK|OK|MIGLIORA|
|XAUUSD|H4|csv_storico|HVN/LVN|-|-|-|-|-|-|-|-|-|-|-|-|-|-|NON TESTABILE (no tick_volume storico)|
|XAUUSD|H4|ponte_2026|hvn|ema_cross10/30 SL1.5ATR RR2.0|5|87.26|1.818|1.31|0|0.0|0.0|0.0|-87.26|-1.818|-1.310|OK|OK|MISTO/NEUTRO|
|XAUUSD|H4|ponte_2026|lvn_reject|ema_cross10/30 SL1.5ATR RR2.0|5|87.26|1.818|1.31|0|0.0|0.0|0.0|-87.26|-1.818|-1.310|OK|OK|MISTO/NEUTRO|

## Lettura rapida per asset/TF (top rendimento & prop, inclusi M5/H4)

### EURUSD M5 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=1031 WR=0.0% PnL=-31.22€ PF=0.0 R=0.0 DD=0.31% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian20 SL1.5ATR RR2.0** | trade=1 ret=-24.924% PF=0.0 R=-49.849 DD=24.924% DDgg=24.924% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### EURUSD M5 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=126 WR=0.0% PnL=-3.8€ PF=0.0 R=0.0 DD=0.04% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=1 ret=-19.614% PF=0.0 R=-39.229 DD=19.614% DDgg=19.614% prop=FAIL
- Volume-proxy hvn (stesso setup best): ΔPnL=+4.55 ΔPF=+0.000 ΔDD=-0.050 (trade 222→71)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+0.28 ΔPF=+0.000 ΔDD=+0.000 (trade 126→117)

### EURUSD M15 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=321 WR=0.0% PnL=-9.77€ PF=0.0 R=0.0 DD=0.1% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=1 ret=-5.382% PF=0.0 R=-10.765 DD=5.382% DDgg=5.382% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### EURUSD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=44 WR=0.0% PnL=-1.32€ PF=0.0 R=0.0 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross20/50 SL2.0ATR RR2.5** | trade=1 ret=-16.715% PF=0.0 R=-33.431 DD=16.715% DDgg=16.715% prop=FAIL
- Volume-proxy hvn (stesso setup best): ΔPnL=+1.06 ΔPF=+0.000 ΔDD=-0.010 (trade 57→22)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+0.23 ΔPF=+0.000 ΔDD=+0.000 (trade 44→36)

### EURUSD M30 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=156 WR=0.0% PnL=-4.66€ PF=0.0 R=0.0 DD=0.05% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian20 SL1.5ATR RR2.0** | trade=1 ret=-6.279% PF=0.0 R=-12.557 DD=6.279% DDgg=6.279% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### EURUSD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (27 trade)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=27 WR=0.0% PnL=-0.82€ PF=0.0 R=0.0 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** | trade=1 ret=-6.096% PF=0.0 R=-12.192 DD=6.096% DDgg=6.096% prop=FAIL
- Volume-proxy hvn (stesso setup best): ΔPnL=+0.78 ΔPF=+0.000 ΔDD=-0.010 (trade 36→10)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+0.29 ΔPF=+0.000 ΔDD=+0.000 (trade 27→18)

### EURUSD H1 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=76 WR=0.0% PnL=-2.2€ PF=0.0 R=0.0 DD=0.02% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=2 ret=-6.144% PF=0.0 R=-12.482 DD=6.144% DDgg=6.144% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### EURUSD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (11 trade)
- Miglior RENDIMENTO (fixed 0.01 lot): **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** | trade=11 WR=0.0% PnL=-0.33€ PF=0.0 R=0.0 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross20/50 SL2.0ATR RR2.5** | trade=1 ret=-5.192% PF=0.0 R=-10.384 DD=5.192% DDgg=5.192% prop=FAIL
- Volume-proxy hvn (stesso setup best): ΔPnL=+0.50 ΔPF=+0.000 ΔDD=-0.010 (trade 20→4)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+0.16 ΔPF=+0.000 ΔDD=+0.000 (trade 14→9)

### EURUSD H4 — csv_storico
- Dati: LUNGO csv_storico | robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (23 trade)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=23 WR=0.0% PnL=-0.66€ PF=0.0 R=0.0 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross20/50 SL2.0ATR RR2.5** | trade=3 ret=-5.183% PF=0.0 R=-10.541 DD=5.183% DDgg=5.183% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### EURUSD H4 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (2 trade)
- Miglior RENDIMENTO (fixed 0.01 lot): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** | trade=2 WR=0.0% PnL=-0.05€ PF=0.0 R=0.0 DD=0.0% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** | trade=2 ret=-5.438% PF=0.0 R=-11.028 DD=5.438% DDgg=5.438% prop=FAIL
- Volume-proxy hvn (stesso setup best): ΔPnL=+0.24 ΔPF=+0.000 ΔDD=+0.000 (trade 8→0)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+0.24 ΔPF=+0.000 ΔDD=+0.000 (trade 8→0)

### USDJPY M5 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=991 WR=28.66% PnL=-52.81€ PF=0.627 R=0.0 DD=0.54% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** | trade=12 ret=-5.262% PF=0.206 R=-10.753 DD=5.262% DDgg=5.262% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### USDJPY M5 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** | trade=189 WR=44.97% PnL=-7.18€ PF=0.399 R=0.0 DD=0.07% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross20/50 SL2.0ATR RR2.5** | trade=17 ret=-5.168% PF=0.457 R=-10.489 DD=5.168% DDgg=5.168% prop=FAIL
- Volume-proxy hvn (stesso setup best): ΔPnL=+3.95 ΔPF=-0.067 ΔDD=-0.040 (trade 189→73)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+2.07 ΔPF=+0.009 ΔDD=-0.010 (trade 189→136)

### USDJPY M15 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=348 WR=29.89% PnL=-16.67€ PF=0.784 R=0.0 DD=0.17% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** | trade=12 ret=-5.295% PF=0.205 R=-10.819 DD=5.295% DDgg=5.295% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### USDJPY M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** | trade=64 WR=48.44% PnL=-1.95€ PF=0.67 R=0.0 DD=0.03% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** | trade=8 ret=-5.23% PF=0.056 R=-10.696 DD=5.23% DDgg=5.23% prop=FAIL
- Volume-proxy hvn (stesso setup best): ΔPnL=+1.48 ΔPF=+0.087 ΔDD=-0.020 (trade 64→21)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+1.33 ΔPF=+0.141 ΔDD=-0.020 (trade 64→38)

### USDJPY M30 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=151 WR=35.76% PnL=2.54€ PF=1.058 R=0.0 DD=0.12% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=9 ret=-5.036% PF=0.0 R=-10.306 DD=5.036% DDgg=5.036% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### USDJPY M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** | trade=35 WR=42.86% PnL=-1.58€ PF=0.66 R=0.0 DD=0.02% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0** | trade=8 ret=-5.131% PF=0.0 R=-10.501 DD=5.131% DDgg=5.131% prop=FAIL
- Volume-proxy hvn (stesso setup best): ΔPnL=+3.10 ΔPF=+0.549 ΔDD=-0.020 (trade 33→14)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+1.05 ΔPF=+0.135 ΔDD=-0.010 (trade 35→21)

### USDJPY H1 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=80 WR=38.75% PnL=5.8€ PF=1.194 R=0.0 DD=0.05% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross20/50 SL2.0ATR RR2.5** | trade=80 ret=10.105% PF=1.359 R=19.839 DD=3.757% DDgg=3.1% prop=OK
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### USDJPY H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** | trade=34 WR=47.06% PnL=0.57€ PF=1.106 R=0.0 DD=0.03% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=15 ret=-3.981% PF=0.412 R=-8.045 DD=3.981% DDgg=3.981% prop=OK
- Volume-proxy hvn (stesso setup best): ΔPnL=+2.46 ΔPF=+0.472 ΔDD=-0.020 (trade 28→8)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=-0.97 ΔPF=-0.256 ΔDD=-0.010 (trade 34→16)

### USDJPY H4 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** | trade=62 WR=48.39% PnL=7.89€ PF=1.294 R=0.0 DD=0.08% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **meanrev_BB20k2.5 RSI14 SL1.5ATR RR1.2** | trade=38 ret=-1.56% PF=0.86 R=-3.029 DD=3.183% DDgg=2.123% prop=OK
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### USDJPY H4 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (6 trade)
- Miglior RENDIMENTO (fixed 0.01 lot): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** | trade=6 WR=66.67% PnL=1.66€ PF=2.514 R=0.0 DD=0.01% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=2 ret=-0.019% PF=0.964 R=-0.033 DD=0.537% DDgg=0.537% prop=OK
- Volume-proxy hvn (stesso setup best): ΔPnL=+0.97 ΔPF=-0.668 ΔDD=-0.020 (trade 8→0)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+0.97 ΔPF=-0.668 ΔDD=-0.020 (trade 8→0)

### XAUUSD M5 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **rsi_mom14 EMA50 th60/40 SL1.5ATR RR2.5** | trade=2352 WR=30.74% PnL=992.28€ PF=1.143 R=0.0 DD=2.35% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** | trade=69 ret=-5.108% PF=0.774 R=-10.239 DD=5.848% DDgg=5.108% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### XAUUSD M5 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0** | trade=378 WR=36.51% PnL=303.36€ PF=1.165 R=0.0 DD=2.0% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** | trade=175 ret=17.71% PF=1.272 R=34.078 DD=7.944% DDgg=1.856% prop=OK
- Volume-proxy hvn (stesso setup best): ΔPnL=-63.55 ΔPF=+0.031 ΔDD=-0.100 (trade 378→265)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+47.91 ΔPF=+0.051 ΔDD=-0.640 (trade 175→169)

### XAUUSD M15 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **rsi_mom14 EMA50 th60/40 SL1.5ATR RR2.5** | trade=778 WR=32.9% PnL=991.82€ PF=1.261 R=0.0 DD=1.98% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **meanrev_BB20k2.0 RSI14 SL1.5ATR RR1.5** | trade=30 ret=-5.067% PF=0.537 R=-10.3 DD=5.813% DDgg=5.067% prop=FAIL
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### XAUUSD M15 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **pullback_trend EMA20/50 RSI14 SL2.0ATR RR3.0** | trade=68 WR=30.88% PnL=467.07€ PF=1.555 R=0.0 DD=1.86% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=49 ret=9.641% PF=1.578 R=18.867 DD=2.528% DDgg=1.54% prop=OK
- Volume-proxy hvn (stesso setup best): ΔPnL=-217.03 ΔPF=-0.155 ΔDD=+0.490 (trade 68→54)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+46.29 ΔPF=+0.141 ΔDD=+0.000 (trade 68→63)

### XAUUSD M30 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **breakout_donchian55 SL2.0ATR RR3.0** | trade=172 WR=33.14% PnL=883.18€ PF=1.506 R=0.0 DD=2.32% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=172 ret=30.72% PF=1.485 R=55.132 DD=7.411% DDgg=1.866% prop=OK
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### XAUUSD M30 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto)
- Miglior RENDIMENTO (fixed 0.01 lot): **pullback_trend EMA20/50 RSI14 SL1.5ATR RR2.0** | trade=62 WR=38.71% PnL=275.28€ PF=1.417 R=0.0 DD=1.98% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross20/50 SL2.0ATR RR2.5** | trade=19 ret=5.884% PF=2.14 R=11.59 DD=1.496% DDgg=1.496% prop=OK
- Volume-proxy hvn (stesso setup best): ΔPnL=+53.54 ΔPF=+0.391 ΔDD=-0.540 (trade 62→45)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+81.89 ΔPF=+0.755 ΔDD=-0.180 (trade 19→17)

### XAUUSD H1 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **breakout_donchian55 SL2.0ATR RR3.0** | trade=92 WR=35.87% PnL=1001.73€ PF=1.794 R=0.0 DD=2.67% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **breakout_donchian55 SL2.0ATR RR3.0** | trade=92 ret=21.45% PF=1.675 R=39.749 DD=5.572% DDgg=0.0% prop=OK
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### XAUUSD H1 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (9 trade)
- Miglior RENDIMENTO (fixed 0.01 lot): **ema_cross20/50 SL2.0ATR RR2.5** | trade=9 WR=55.56% PnL=223.52€ PF=2.383 R=0.0 DD=1.5% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross20/50 SL2.0ATR RR2.5** | trade=9 ret=4.289% PF=3.092 R=8.486 DD=0.518% DDgg=0.0% prop=OK
- Volume-proxy hvn (stesso setup best): ΔPnL=+230.88 ΔPF=+2.645 ΔDD=-0.790 (trade 19→9)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=+262.28 ΔPF=+1.465 ΔDD=-0.340 (trade 20→10)

### XAUUSD H4 — csv_storico
- Dati: LUNGO csv_storico | robustezza: ok (campione sufficiente)
- Miglior RENDIMENTO (fixed 0.01 lot): **breakout_donchian20 SL1.5ATR RR2.0** | trade=72 WR=44.44% PnL=970.71€ PF=1.876 R=0.0 DD=1.57% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross10/30 SL1.5ATR RR2.0** | trade=32 ret=10.497% PF=2.422 R=20.168 DD=1.113% DDgg=0.513% prop=OK
- Volume-proxy: NON TESTABILE su csv_storico (npz senza tick_volume).

### XAUUSD H4 — ponte_2026
- Dati: PONTE 2026 corto (OOS se esiste storico) | robustezza: NON ROBUSTO: solo ponte 2026 (corto); campione piccolo (10 trade)
- Miglior RENDIMENTO (fixed 0.01 lot): **breakout_donchian20 SL1.5ATR RR2.0** | trade=10 WR=60.0% PnL=297.22€ PF=2.15 R=0.0 DD=2.02% DDgg=0.0% prop=OK
- Miglior PROP (compounding 0.5%, 10k, 5/10): **ema_cross20/50 SL2.0ATR RR2.5** | trade=3 ret=2.002% PF=4.953 R=3.998 DD=0.506% DDgg=0.0% prop=OK
- Volume-proxy hvn (stesso setup best): ΔPnL=-87.26 ΔPF=-1.818 ΔDD=-1.310 (trade 5→0)
- Volume-proxy lvn_reject (stesso setup best): ΔPnL=-87.26 ΔPF=-1.818 ΔDD=-1.310 (trade 5→0)

## Errori / limiti runtime

- Nessun errore runtime rilevato.

## Conclusione onesta
- I risultati sono **solo simulazioni** su dati storici/ponte presenti. Nessun ordine reale inviato.
- I setup su ponte 2026 (corto) sono **NON ROBUSTI**; usarli solo come indicazione OOS preliminare.
- Il filtro volume-profile è un **proxy tick_volume** (non DOM/footprint): migliora/peggiora in modo misurabile solo dove testato (ponte).
