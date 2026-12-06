# Regole strategie candidate v1 (misurate, non promesse)

Data: 2026-12-05. Base: backtest reali su XAUUSD HistData M1 2022-01-02 -> 2025-12-31 (replay, motore `motore_comune_backtest`, costo 0.20 EUR/trade, no ordini reali). Controllo recente: ponte MT5 GET /history (47-52 giorni, cap 50k M1) = solo validazione breve, non robustezza.

## Scenari
- **libero**: nessun limite giornaliero/totale.
- **prop_firm_prudente**: limite 5% giorno / 10% totale (capitale iniziale 10.000 EUR).
- **Rischio standard**: 0.5% del capitale per trade (compounding) per simulazione equity.

## Promossa (candidata)
**Confluence C = base + sweep A1** (unico candidato con OOS positivo nei test fatti)
- TF: **M15 primario**, M30/H1 conferma. **No M5**.
- Sessione: **NY 13:00-21:00 UTC** migliore su M15/M30 (misura H24); 13:00-16:00 overlap buona alternativa. 07:00-16:00 peggiore su M15/M30 rispetto a NY. (Proxy UTC, DST non gestito.)
- Bias: long EMA50>EMA200, short EMA50<EMA200.
- Ingresso: pullback a EMA20 (zona +/-0.2*ATR14) + candela di ripresa + sweep A1 (lookback 20, sweep 5 barre + rientro).
- Stop: swing ultimi 5 barre + 0.3*ATR; se sweep usa il più protettivo (swing/sweep wick).
- Gestione: RR 2.0, BE a 1R->0R, trailing 1.5R dist 1R. one_position=true.
- Rischio: 0.5%/trade su 10.000 EUR.

### Numeri (XAUUSD, HistData 4 anni)
- M15 C (sessione 07-16, ablation): trade 1482, PF 1.197, exp +0.79 EUR, PnL +1173 EUR, DD 3.15%, DD giorno 0.92%, mesi+ 31/48. OOS train 1.298 / test 1.100.
- M15 C (NY 13-21, confronto sessioni): PF 1.253, DD 1.85%, 1223 trade, 29/48 mesi+.
- M30 C: PF 1.099 (07-16) / 1.424 (NY 13-21), DD 3.59%/2.01%.
- H1 C: PF 1.166 (07-16), DD 3.66%.
- Equity rischio 0.5% (libero): M15 10.000->12.106 (+21.1%, DD picco 22.9%); M30 ->11.163; H1 ->11.200.
- Portfolio solo C M15+M30+H1 (no M5, 1 posizione): 10.000->13.894 (+38.9%), DD picco 11.83%, PF 1.111, expR 0.055, mesi+ 29/48.

## Scartate / non promuovere (evidenza negativa o insufficiente)
- Mean reversion BB/RSI: PF < 1 su tutti i TF.
- Bollinger+ADX: PF < 1.
- SMA trend (canonico): PF ~0.49-0.58, distruttivo in compounding.
- A1 sweep da solo (proxy): PF 0.80-0.89, DD alto / prop fallita.
- MACD/RSI_EMA su M5/M15: PF < 1.
- Blend “tutte le strategie/TF insieme”: 10.000->0 (PF 0.53) in libero; prop ferma a -5.1% (protezione). **Non mischiare strategie negative.**
- Regime ATR 0.6-1.8: ridondante nella forma testata (nessun contributo misurabile).
- RSI+EMA M30: PF alto ma campione piccolo/metriche incoerenti -> non affidabile.

## Regole di rischio (obbligatorie)
- Rischio max 0.5% per trade.
- Max 1 posizione per simbolo (evita overtrading/correlazione).
- Limiti prop 5% giorno / 10% totale come hard stop.
- No M5. No re-entry a raffica. No H24 se la finestra sessione dà DD/qualità migliore.

## Limiti / da confermare prima di promozione finale
- OOS fatto su split semplice 2022-2023/2024-2025 (ok) ma serve walk-forward multi-split.
- DST non gestito (fasce UTC fisse).
- Sweep A1 è proxy (non SMC completo).
- Costo fisso 0.20; no slippage/spread variabile reale.
- Multi-asset non robusto: ponte MT5 solo 47-52 giorni; serve HistData lungo per altri asset.
- Filone ICT: concetti MSS/FVG/OB/premium-discount/killzone ecc. ancora da codificare e testare in ablazione.
