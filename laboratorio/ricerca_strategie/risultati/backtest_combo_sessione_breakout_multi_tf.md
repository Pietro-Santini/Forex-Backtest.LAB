# Backtest combo sessione + breakout (Donchian) multi-timeframe

Generato (UTC): 2026-12-05T03:54:59.989179Z
Strumento: XAUUSD | Modalità: replay

Nota: Dati reali motore/candele. Proxy sessione UTC dichiarato: 07:00-16:00 UTC (ora apertura barra, epoch seconds) come proxy Londra/NY. Nessun ordine reale. Backtest simulato causale (segnali su barra chiusa, uscite su M1).

## Strategia
- Concetto: sessione+breakout
- Strategia: combo_sessione_breakout_donchian20_atr1.5
- Regole: Filtro sessione: solo barre con timestamp UTC nell'intervallo 07:00-16:00 (proxy Londra/NY, ora apertura barra). Dentro finestra: breakout Donchian 20 (close > max high precedenti 20 / close < min low precedenti 20). Stop = 1.5*ATR(14). Fuori finestra nessun nuovo ingresso.
- Parametri uscita: RR=2.0, costo=0.20 EUR, one_position=True, replay.
- Modi: libero (nessun limite prop) / prop_firm_prudente (limite giornaliero 5%, limite totale 10%).

## Risultati

| concetto | strategia | TF | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | M5 | libero | 6249 | 33.40% | 0.938 | -0.1417 | -885.21 | 9.97% | 0.56% | False |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | M5 | prop_firm_prudente | 6249 | 33.40% | 0.938 | -0.1417 | -885.21 | 9.97% | 0.56% | False |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | M15 | libero | 2633 | 34.18% | 0.982 | -0.0642 | -169.15 | 7.06% | 0.81% | False |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | M15 | prop_firm_prudente | 2633 | 34.18% | 0.982 | -0.0642 | -169.15 | 7.06% | 0.81% | False |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | M30 | libero | 1528 | 34.03% | 1.050 | 0.2299 | 351.26 | 5.45% | 0.70% | False |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | M30 | prop_firm_prudente | 1528 | 34.03% | 1.050 | 0.2299 | 351.26 | 5.45% | 0.70% | False |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | H1 | libero | 829 | 34.26% | 1.042 | 0.2636 | 218.53 | 3.69% | 0.97% | False |
| sessione+breakout | combo_sessione_breakout_donchian20_atr1.5 | H1 | prop_firm_prudente | 829 | 34.26% | 1.042 | 0.2636 | 218.53 | 3.69% | 0.97% | False |

## Top 3 combinazioni (PF stabile / DD basso)

1. **M30 libero** — PF=1.050, max DD=5.45%, DD giorno=0.70%, trade=1528, expectancy=0.2299 EUR, PnL=351.26 EUR, win=34.03%
2. **M30 prop_firm_prudente** — PF=1.050, max DD=5.45%, DD giorno=0.70%, trade=1528, expectancy=0.2299 EUR, PnL=351.26 EUR, win=34.03%
3. **H1 libero** — PF=1.042, max DD=3.69%, DD giorno=0.97%, trade=829, expectancy=0.2636 EUR, PnL=218.53 EUR, win=34.26%

## Lettura rapida

- M5 libero: trade=6249, win=33.40% , PF=0.938, expectancy=-0.1417 EUR, PnL=-885.21 EUR, DD=9.97% , DD giorno=0.56% , challenge_fallita=False
- M5 prop_firm_prudente: trade=6249, win=33.40% , PF=0.938, expectancy=-0.1417 EUR, PnL=-885.21 EUR, DD=9.97% , DD giorno=0.56% , challenge_fallita=False
- M15 libero: trade=2633, win=34.18% , PF=0.982, expectancy=-0.0642 EUR, PnL=-169.15 EUR, DD=7.06% , DD giorno=0.81% , challenge_fallita=False
- M15 prop_firm_prudente: trade=2633, win=34.18% , PF=0.982, expectancy=-0.0642 EUR, PnL=-169.15 EUR, DD=7.06% , DD giorno=0.81% , challenge_fallita=False
- M30 libero: trade=1528, win=34.03% , PF=1.050, expectancy=0.2299 EUR, PnL=351.26 EUR, DD=5.45% , DD giorno=0.70% , challenge_fallita=False
- M30 prop_firm_prudente: trade=1528, win=34.03% , PF=1.050, expectancy=0.2299 EUR, PnL=351.26 EUR, DD=5.45% , DD giorno=0.70% , challenge_fallita=False
- H1 libero: trade=829, win=34.26% , PF=1.042, expectancy=0.2636 EUR, PnL=218.53 EUR, DD=3.69% , DD giorno=0.97% , challenge_fallita=False
- H1 prop_firm_prudente: trade=829, win=34.26% , PF=1.042, expectancy=0.2636 EUR, PnL=218.53 EUR, DD=3.69% , DD giorno=0.97% , challenge_fallita=False

_Report generato da backtest reale su motore comune; nessun ordine reale._