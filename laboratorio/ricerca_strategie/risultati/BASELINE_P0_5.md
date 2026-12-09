# Baseline P0-5 (congelata)

- Congelata UTC: **2026-12-08 09:22:03Z**
- Sorgente: `laboratorio\ricerca_strategie\risultati\backtest_multi_tf_libero_prop_prudente.json` (generato sorgente: 2026-12-05T03:51:01.597058+00:00)

## Definizioni

- **WR%**: `win_rate_pct` (vinti = pnl>0 su trade totali).
- **PF**: somma vinti / |somma persi| (None se nessuna perdita).

## Baseline scelta

```json
{
  "concetto": "baseline_price_action",
  "strategia": "sma_trend_20_50",
  "timeframe": "M15",
  "modo": "libero",
  "trade": 7222,
  "win_rate_pct": 34.28,
  "profit_factor": 0.988,
  "expectancy_eur": -0.0337,
  "pnl_netto_eur": -243.63,
  "max_dd_pct": 10.26,
  "max_dd_giornaliero_pct": 0.95,
  "challenge_fallita": false,
  "motivo_challenge": ""
}
```

## Nota onesta

- Baseline da backtest storico (non live).
- Per P0-5 serve anche un **walk-forward OOS esplicito** con regole candidate e campione >= 100 per fold/test; questo file è il punto di partenza congelato.
