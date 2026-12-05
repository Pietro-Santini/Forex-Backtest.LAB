# Backtest combo pullback+trend+struttura (XAUUSD)

Generato: 2026-12-05T03:55:50.864271+00:00

- Motore: `motore_comune_backtest.py` (reale, su candele). **Nessun ordine reale.**
- Dati: `dati/candele_M1.npz` (XAUUSD, reale).
- Strategia (causale): trend EMA50>EMA200 (long) / EMA50<EMA200 (short); pullback verso EMA20 (tocco zona EMA20 +/- ATR*0.2) con prezzo precedente dal lato trend; candela di ripresa (bullish/bearish e close oltre EMA20).
- Stop: swing ultimi 5 barre +/- buffer ATR*0.3. RR=2.0. Costo=0.20 EUR/trade. one_position=True. Replay.
- Modi: `libero` (nessun limite challenge) e `prop_firm_prudente_5_10` (limite giornaliero 5%, totale 10% del capitale iniziale).

## Tabella risultati

| concetto | strategia | timeframe | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M5 | libero | 6197 | 33.98 | 0.980 | -0.0540 | -334.36 | 7.44 | 0.83 | False |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M5 | prop_firm_prudente_5_10 | 6197 | 33.98 | 0.980 | -0.0540 | -334.36 | 7.44 | 0.83 | False |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M15 | libero | 2059 | 34.05 | 1.075 | 0.3400 | 699.98 | 4.22 | 0.82 | False |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M15 | prop_firm_prudente_5_10 | 2059 | 34.05 | 1.075 | 0.3400 | 699.98 | 4.22 | 0.82 | False |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M30 | libero | 1066 | 38.65 | 1.217 | 1.3247 | 1412.1 | 5.33 | 1.2 | False |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | M30 | prop_firm_prudente_5_10 | 1066 | 38.65 | 1.217 | 1.3247 | 1412.1 | 5.33 | 1.2 | False |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | H1 | libero | 578 | 37.02 | 1.106 | 0.9426 | 544.83 | 8.15 | 1.41 | False |
| combo_pullback_trend_struttura | EMA50/200 trend + pullback EMA20 + candela ripresa + stop swing5 ATR*0.3 | H1 | prop_firm_prudente_5_10 | 578 | 37.02 | 1.106 | 0.9426 | 544.83 | 8.15 | 1.41 | False |

## Top 3 combinazioni (PF stabile e DD basso)

Criterio ranking (trasparente): `score = min(PF,5) - 0.03*maxDD% - 0.02*DDgiorno% - penalita(se trade < 20)`. PF None trattato come 0. Si privilegia stabilita (>=20 trade) e DD contenuto.

1. **M30 / libero** - PF=1.217, maxDD%=5.33, DDgiorno%=1.2, trade=1066, win%=38.65, PnL=1412.1 EUR, expectancy=1.3247 EUR, challenge_fallita=False (score=1.0331)
2. **M30 / prop_firm_prudente_5_10** - PF=1.217, maxDD%=5.33, DDgiorno%=1.2, trade=1066, win%=38.65, PnL=1412.1 EUR, expectancy=1.3247 EUR, challenge_fallita=False (score=1.0331)
3. **M15 / libero** - PF=1.075, maxDD%=4.22, DDgiorno%=0.82, trade=2059, win%=34.05, PnL=699.98 EUR, expectancy=0.34 EUR, challenge_fallita=False (score=0.932)

## Note

- Backtest su dati reali del motore/candele (`candele_M1.npz`). Nessun ordine reale inviato.
- Le metriche prop (`prop_firm_prudente_5_10`) usano i limiti 5% giornaliero / 10% totale sul capitale iniziale (10.000 EUR) come da motore.
- `expectancy EUR` = PnL netto EUR / numero trade.
- PF `null` indica assenza di trade perdenti (o nessun trade); leggere insieme a numero trade.
