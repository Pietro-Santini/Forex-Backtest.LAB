# Confluence C (base+sweep A1) - Prova multi-asset (separata per asset)

Backtest **REALE simulato** su storico/ponte. **Nessun ordine reale.** Nessun ponte/app/installer.

- Generato UTC: 2026-12-05T18:10:29.251247+00:00
- Strategia: **C_base_piu_sweep_a1** (trend EMA50/200 + pullback EMA20 0.2*ATR + ripresa + sweep A1 proxy)
- TF: M15, M30, H1 | Modi: libero, prop_firm_prudente (5% giorno / 10% totale)
- Rischio: **0.5% dell'equity corrente per trade (compounding)**, capitale iniziale 10.000 EUR
- Sessione: NY 13:00-21:00 UTC (proxy, DST non gestito)
- RR=2.0, one_position=true, BE 1R->0R, trailing 1.5R (dist 1R), stop swing 5 barre + 0.3*ATR + sweep wick (come ablation)
- Costi: commissione 1.5 EUR/lotto/lato + slippage 1 pip/lato (manifesto motore_multi_asset). Diverso dal costo fisso 0.20 dell'ablazione XAU-only; più realistico multi-asset.

## Nota dati (importante)

- **Dati lunghi (CSV storico)**: EURUSD (2025, 372k M1), USDJPY (2025, 371k M1), XAUUSD (2022-2025, 1.37M M1).
- **Solo ponte 2026 (campione corto, ~50k M1, ~1-2 mesi, out-of-sample rispetto al progetto)**: AUDUSD, EURGBP, EURJPY, GBPJPY, GBPUSD, NZDUSD, US30, US500, USDCAD, USDCHF, XAGUSD, DJI.
- **DJI**: serie NON continua (40984 buchi, primo timestamp 2022) - risultato NON affidabile.
- Periodi NON cuciti.

## Tabella risultati - Confluence C (compounding 0.5%)

| asset | fonte | periodo | TF | modo | trade | win% | PF | expectancy R | rendimento% (comp0.5) | equity finale | DD picco % | DD giorno % | mesi+/tot | fail engine |
|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| EURUSD | CSV storico (lungo) | 2025-01-01..2025-12-31 | M15 | libero | 269 | 32.34 | 0.921 | -0.0739 | -9.90 | 9009.53 | 11.13 | 1.74 | 2/12 | False |
| EURUSD | CSV storico (lungo) | 2025-01-01..2025-12-31 | M15 | prop_firm_prudente | 1 | 100.00 |  | 0.4705 | 0.24 | 10023.52 | 0.00 | 0.00 | 1/1 | True |
| EURUSD | CSV storico (lungo) | 2025-01-01..2025-12-31 | M30 | libero | 167 | 32.34 | 0.876 | -0.0344 | -3.13 | 9687.02 | 8.93 | 1.07 | 6/12 | False |
| EURUSD | CSV storico (lungo) | 2025-01-01..2025-12-31 | M30 | prop_firm_prudente | 4 | 25.00 | 3.016 | -0.0648 | -0.13 | 9986.75 | 0.65 | 0.57 | 0/1 | True |
| EURUSD | CSV storico (lungo) | 2025-01-01..2025-12-31 | H1 | libero | 97 | 30.93 | 0.726 | -0.1769 | -8.35 | 9165.02 | 9.46 | 0.98 | 3/12 | False |
| EURUSD | CSV storico (lungo) | 2025-01-01..2025-12-31 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.4096 | -0.20 | 9979.52 | 0.20 | 0.20 | 0/1 | True |
| GBPUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | libero | 37 | 35.14 | 1.174 | 0.0951 | 1.71 | 10170.71 | 1.81 | 1.11 | 1/2 | False |
| GBPUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | prop_firm_prudente | 3 | 66.67 | 4.398 | 0.4106 | 0.61 | 10061.12 | 0.60 | 0.60 | 1/1 | True |
| GBPUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | libero | 18 | 27.78 | 0.578 | -0.2456 | -2.21 | 9778.51 | 3.23 | 0.57 | 1/2 | False |
| GBPUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | prop_firm_prudente | 7 | 14.29 | 0.103 | -0.6553 | -2.27 | 9772.57 | 2.27 | 0.57 | 0/1 | True |
| GBPUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | libero | 11 | 45.45 | 0.520 | -0.1662 | -0.92 | 9907.97 | 1.34 | 0.55 | 0/2 | False |
| GBPUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | prop_firm_prudente | 2 | 50.00 | 1.167 | 0.0205 | 0.02 | 10001.74 | 0.55 | 0.55 | 1/2 | True |
| AUDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | libero | 39 | 35.90 | 0.868 | -0.1351 | -2.66 | 9734.16 | 3.00 | 1.70 | 0/2 | False |
| AUDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | prop_firm_prudente | 2 | 50.00 | 3.607 | -0.3617 | -0.36 | 9963.62 | 0.67 | 0.67 | 0/1 | True |
| AUDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | libero | 26 | 38.46 | 1.037 | 0.0135 | 0.12 | 10012.48 | 2.30 | 1.71 | 1/2 | False |
| AUDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | prop_firm_prudente | 9 | 22.22 | 0.365 | -0.3633 | -1.63 | 9836.61 | 1.79 | 0.64 | 0/1 | True |
| AUDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | libero | 13 | 46.15 | 1.885 | 0.5098 | 3.34 | 10333.64 | 1.15 | 1.10 | 2/2 | False |
| AUDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | prop_firm_prudente | 5 | 40.00 | 1.299 | 0.1096 | 0.27 | 10026.60 | 1.09 | 1.10 | 1/2 | True |
| USDCAD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | libero | 30 | 56.67 | 2.393 | 0.3573 | 5.44 | 10543.93 | 1.16 | 0.62 | 2/2 | False |
| USDCAD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | prop_firm_prudente | 2 | 50.00 | 2.601 | 0.1873 | 0.18 | 10018.29 | 0.58 | 0.58 | 1/1 | True |
| USDCAD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | libero | 13 | 46.15 | 2.116 | 0.2567 | 1.65 | 10165.45 | 1.80 | 1.09 | 2/2 | False |
| USDCAD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | prop_firm_prudente | 1 | 100.00 |  | 1.8689 | 0.93 | 10093.45 | 0.00 | 0.00 | 1/1 | True |
| USDCAD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | libero | 10 | 40.00 | 1.405 | 0.1656 | 0.81 | 10081.07 | 1.07 | 0.55 | 2/2 | False |
| USDCAD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | prop_firm_prudente | 3 | 33.33 | 0.412 | -0.3959 | -0.60 | 9940.39 | 1.07 | 0.55 | 0/1 | True |
| USDCHF | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | libero | 33 | 39.39 | 1.116 | 0.1540 | 2.51 | 10250.71 | 1.86 | 0.70 | 2/2 | False |
| USDCHF | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | prop_firm_prudente | 2 | 50.00 | 0.234 | 0.4170 | 0.41 | 10041.43 | 0.35 | 0.00 | 1/1 | True |
| USDCHF | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | libero | 17 | 35.29 | 0.920 | -0.0856 | -0.75 | 9924.77 | 2.30 | 0.56 | 1/2 | False |
| USDCHF | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | prop_firm_prudente | 11 | 18.18 | 0.384 | -0.3367 | -1.85 | 9814.74 | 2.00 | 0.56 | 0/2 | True |
| USDCHF | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | libero | 7 | 42.86 | 0.734 | 0.0103 | 0.02 | 10002.11 | 1.05 | 0.55 | 1/2 | False |
| USDCHF | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | prop_firm_prudente | 2 | 50.00 | 0.924 | -0.1228 | -0.13 | 9987.49 | 0.55 | 0.55 | 1/2 | True |
| NZDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | libero | 51 | 25.49 | 0.456 | -0.4469 | -10.85 | 8914.79 | 11.11 | 1.35 | 0/2 | False |
| NZDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | prop_firm_prudente | 13 | 23.08 | 0.361 | -0.4378 | -2.83 | 9717.40 | 3.11 | 1.15 | 0/1 | True |
| NZDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | libero | 20 | 30.00 | 0.727 | -0.2375 | -2.38 | 9761.58 | 3.70 | 1.26 | 1/2 | False |
| NZDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | prop_firm_prudente | 7 | 0.00 | 0.000 | -0.8069 | -2.79 | 9720.74 | 2.79 | 1.26 | 0/1 | True |
| NZDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | libero | 14 | 35.71 | 0.945 | -0.0283 | -0.22 | 9978.44 | 2.27 | 1.13 | 1/2 | False |
| NZDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | prop_firm_prudente | 5 | 0.00 | 0.000 | -0.8267 | -2.05 | 9794.92 | 2.05 | 1.13 | 0/2 | True |
| EURGBP | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | libero | 42 | 23.81 | 0.424 | -0.4548 | -9.18 | 9081.94 | 10.13 | 1.06 | 0/2 | False |
| EURGBP | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | prop_firm_prudente | 22 | 18.18 | 0.362 | -0.5029 | -5.42 | 9458.31 | 6.41 | 0.80 | 0/2 | True |
| EURGBP | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | libero | 22 | 4.55 | 0.028 | -0.6865 | -7.29 | 9270.63 | 7.29 | 1.05 | 0/2 | False |
| EURGBP | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | prop_firm_prudente | 12 | 8.33 | 0.065 | -0.6183 | -3.65 | 9634.68 | 3.65 | 0.81 | 0/2 | True |
| EURGBP | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | libero | 7 | 14.29 | 0.528 | -0.4148 | -1.45 | 9854.76 | 1.78 | 1.11 | 1/2 | False |
| EURGBP | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | prop_firm_prudente | 6 | 16.67 | 0.735 | -0.3001 | -0.91 | 9909.44 | 1.23 | 1.11 | 1/2 | True |
| USDJPY | CSV storico (lungo) | 2025-01-01..2025-12-31 | M15 | libero | 308 | 30.52 | 0.770 | -0.1173 | -16.96 | 8303.97 | 18.68 | 1.60 | 4/12 | False |
| USDJPY | CSV storico (lungo) | 2025-01-01..2025-12-31 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.0254 | -0.01 | 9998.73 | 0.01 | 0.01 | 0/1 | True |
| USDJPY | CSV storico (lungo) | 2025-01-01..2025-12-31 | M30 | libero | 154 | 32.47 | 0.712 | -0.0989 | -7.56 | 9244.47 | 9.89 | 1.04 | 3/12 | False |
| USDJPY | CSV storico (lungo) | 2025-01-01..2025-12-31 | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.0926 | -0.05 | 9995.37 | 0.05 | 0.05 | 0/1 | True |
| USDJPY | CSV storico (lungo) | 2025-01-01..2025-12-31 | H1 | libero | 91 | 28.57 | 0.723 | -0.1807 | -8.05 | 9195.27 | 10.74 | 1.05 | 2/12 | False |
| USDJPY | CSV storico (lungo) | 2025-01-01..2025-12-31 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.0223 | -0.01 | 9998.89 | 0.01 | 0.01 | 0/1 | True |
| EURJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | libero | 36 | 33.33 | 0.702 | -0.1122 | -2.06 | 9794.04 | 4.63 | 1.07 | 1/2 | False |
| EURJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | prop_firm_prudente | 1 | 100.00 |  | 0.0295 | 0.01 | 10001.48 | 0.00 | 0.00 | 1/1 | True |
| EURJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | libero | 24 | 33.33 | 0.633 | -0.2059 | -2.48 | 9752.10 | 2.89 | 1.04 | 0/2 | False |
| EURJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.0394 | -0.02 | 9998.03 | 0.02 | 0.02 | 0/1 | True |
| EURJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | libero | 13 | 23.08 | 0.510 | -0.2063 | -1.35 | 9864.87 | 2.58 | 0.52 | 0/2 | False |
| EURJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.0323 | -0.02 | 9998.38 | 0.02 | 0.02 | 0/1 | True |
| GBPJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | libero | 32 | 28.12 | 0.750 | -0.1783 | -2.87 | 9713.28 | 3.83 | 1.52 | 0/2 | False |
| GBPJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.0938 | -0.05 | 9995.31 | 0.05 | 0.05 | 0/1 | True |
| GBPJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | libero | 25 | 40.00 | 0.817 | -0.0865 | -1.12 | 9888.45 | 2.48 | 1.04 | 1/2 | False |
| GBPJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.0122 | -0.01 | 9999.39 | 0.01 | 0.01 | 0/1 | True |
| GBPJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | libero | 12 | 33.33 | 0.823 | -0.1185 | -0.73 | 9926.79 | 1.11 | 1.06 | 1/2 | False |
| GBPJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.1772 | -0.09 | 9991.14 | 0.09 | 0.09 | 0/1 | True |
| XAUUSD | CSV storico (lungo) | 2022-01-02..2025-12-31 | M15 | libero | 1095 | 36.71 | 1.279 | 0.0902 | 60.55 | 16054.55 | 9.78 | 2.43 | 32/48 | False |
| XAUUSD | CSV storico (lungo) | 2022-01-02..2025-12-31 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.3366 | -0.17 | 9983.17 | 0.17 | 0.17 | 0/1 | True |
| XAUUSD | CSV storico (lungo) | 2022-01-02..2025-12-31 | M30 | libero | 657 | 37.44 | 1.408 | 0.1332 | 52.98 | 15298.02 | 9.00 | 1.94 | 33/48 | False |
| XAUUSD | CSV storico (lungo) | 2022-01-02..2025-12-31 | M30 | prop_firm_prudente | 1 | 0.00 | 0.000 | -1.0084 | -0.50 | 9949.58 | 0.50 | 0.50 | 0/1 | True |
| XAUUSD | CSV storico (lungo) | 2022-01-02..2025-12-31 | H1 | libero | 404 | 38.61 | 1.222 | 0.1239 | 27.41 | 12740.89 | 8.28 | 1.27 | 28/48 | False |
| XAUUSD | CSV storico (lungo) | 2022-01-02..2025-12-31 | H1 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.3124 | -0.16 | 9984.38 | 0.16 | 0.16 | 0/1 | True |
| XAGUSD | Ponte 2026 (corto out-of-sample) | 2026-10-07..2026-11-27 | M15 | libero | 47 | 48.94 | 1.336 | 0.3547 | 8.58 | 10857.98 | 3.22 | 1.11 | 2/2 | False |
| XAGUSD | Ponte 2026 (corto out-of-sample) | 2026-10-07..2026-11-27 | M15 | prop_firm_prudente | 1 | 0.00 | 0.000 | -0.0367 | -0.02 | 9998.17 | 0.02 | 0.02 | 0/1 | True |
| XAGUSD | Ponte 2026 (corto out-of-sample) | 2026-10-07..2026-11-27 | M30 | libero | 31 | 35.48 | 1.099 | 0.1460 | 2.23 | 10222.94 | 1.55 | 1.08 | 2/2 | False |
| XAGUSD | Ponte 2026 (corto out-of-sample) | 2026-10-07..2026-11-27 | M30 | prop_firm_prudente | 1 | 100.00 |  | 0.2078 | 0.10 | 10010.39 | 0.00 | 0.00 | 1/1 | True |
| XAGUSD | Ponte 2026 (corto out-of-sample) | 2026-10-07..2026-11-27 | H1 | libero | 8 | 37.50 | 0.804 | 0.2279 | 0.90 | 10089.60 | 1.53 | 0.52 | 1/2 | False |
| XAGUSD | Ponte 2026 (corto out-of-sample) | 2026-10-07..2026-11-27 | H1 | prop_firm_prudente | 1 | 100.00 |  | 0.1871 | 0.09 | 10009.36 | 0.00 | 0.00 | 1/1 | True |
| US30 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | M15 | libero | 40 | 30.00 | 0.901 | -0.0303 | -0.68 | 9931.85 | 5.11 | 1.02 | 1/2 | False |
| US30 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | M15 | prop_firm_prudente | 4 | 25.00 | 0.617 | -0.1212 | -0.25 | 9975.02 | 0.72 | 0.72 | 0/1 | True |
| US30 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | M30 | libero | 24 | 37.50 | 1.935 | 0.3199 | 3.86 | 10386.46 | 2.52 | 0.52 | 2/2 | False |
| US30 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | M30 | prop_firm_prudente | 1 | 100.00 |  | 1.4554 | 0.73 | 10072.77 | 0.00 | 0.00 | 1/1 | True |
| US30 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | H1 | libero | 10 | 20.00 | 1.285 | -0.0086 | -0.06 | 9994.18 | 2.02 | 0.50 | 1/2 | False |
| US30 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | H1 | prop_firm_prudente | 2 | 0.00 | 0.000 | -0.4487 | -0.45 | 9955.14 | 0.45 | 0.44 | 0/1 | True |
| DJI | Ponte 2026 (corto out-of-sample) | 2022-03-23..2026-11-27 | M15 | libero | 258 | 0.00 | 0.000 | -32.8629 | -100.00 | 0.00 | 100.00 | 26.19 | 0/55 | False |
| DJI | Ponte 2026 (corto out-of-sample) | 2022-03-23..2026-11-27 | M15 | prop_firm_prudente | 258 | 0.00 | 0.000 | -21.4390 | -10.72 | 8928.05 | 10.72 | 10.72 | 0/1 | False |
| DJI | Ponte 2026 (corto out-of-sample) | 2022-03-23..2026-11-27 | M30 | libero | 207 | 0.00 | 0.000 | -26.2663 | -100.00 | 0.00 | 100.00 | 10.64 | 0/52 | False |
| DJI | Ponte 2026 (corto out-of-sample) | 2022-03-23..2026-11-27 | M30 | prop_firm_prudente | 207 | 0.00 | 0.000 | -20.4496 | -10.22 | 8977.52 | 10.22 | 10.22 | 0/1 | False |
| DJI | Ponte 2026 (corto out-of-sample) | 2022-03-23..2026-11-27 | H1 | libero | 133 | 0.00 | 0.000 | -17.3870 | -100.00 | 0.05 | 100.00 | 10.57 | 0/46 | False |
| DJI | Ponte 2026 (corto out-of-sample) | 2022-03-23..2026-11-27 | H1 | prop_firm_prudente | 133 | 0.00 | 0.000 | -6.3584 | -12.13 | 8787.30 | 12.13 | 3.70 | 0/1 | False |
| US500 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | M15 | libero | 49 | 32.65 | 0.712 | -0.2349 | -5.68 | 9432.26 | 8.60 | 1.87 | 1/2 | False |
| US500 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | M15 | prop_firm_prudente | 49 | 32.65 | 0.712 | -0.2349 | -5.68 | 9432.26 | 8.60 | 1.87 | 1/2 | False |
| US500 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | M30 | libero | 25 | 40.00 | 1.736 | 0.1337 | 1.64 | 10163.59 | 2.39 | 1.20 | 1/2 | False |
| US500 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | M30 | prop_firm_prudente | 25 | 40.00 | 1.736 | 0.1337 | 1.64 | 10163.59 | 2.39 | 1.20 | 1/2 | False |
| US500 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | H1 | libero | 10 | 30.00 | 1.035 | -0.1473 | -0.75 | 9924.85 | 1.59 | 1.08 | 1/2 | False |
| US500 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | H1 | prop_firm_prudente | 10 | 30.00 | 1.035 | -0.1473 | -0.75 | 9924.85 | 1.59 | 1.08 | 1/2 | False |

## Top 10 (rendimento compounding 0.5%, poi PF, poi DD)

| # | asset | fonte | TF | modo | trade | PF | expR | rend% | DD picco% | DD giorno% | mesi+/tot |
|---:|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | XAUUSD | CSV storico (lungo) | M15 | libero | 1095 | 1.279 | 0.0902 | 60.55 | 9.78 | 2.43 | 32/48 |
| 2 | XAUUSD | CSV storico (lungo) | M30 | libero | 657 | 1.408 | 0.1332 | 52.98 | 9.00 | 1.94 | 33/48 |
| 3 | XAUUSD | CSV storico (lungo) | H1 | libero | 404 | 1.222 | 0.1239 | 27.41 | 8.28 | 1.27 | 28/48 |
| 4 | XAGUSD | Ponte 2026 (corto out-of-sample) | M15 | libero | 47 | 1.336 | 0.3547 | 8.58 | 3.22 | 1.11 | 2/2 |
| 5 | USDCAD | Ponte 2026 (corto out-of-sample) | M15 | libero | 30 | 2.393 | 0.3573 | 5.44 | 1.16 | 0.62 | 2/2 |
| 6 | US30 | Ponte 2026 (corto out-of-sample) | M30 | libero | 24 | 1.935 | 0.3199 | 3.86 | 2.52 | 0.52 | 2/2 |
| 7 | AUDUSD | Ponte 2026 (corto out-of-sample) | H1 | libero | 13 | 1.885 | 0.5098 | 3.34 | 1.15 | 1.10 | 2/2 |
| 8 | USDCHF | Ponte 2026 (corto out-of-sample) | M15 | libero | 33 | 1.116 | 0.1540 | 2.51 | 1.86 | 0.70 | 2/2 |
| 9 | XAGUSD | Ponte 2026 (corto out-of-sample) | M30 | libero | 31 | 1.099 | 0.1460 | 2.23 | 1.55 | 1.08 | 2/2 |
| 10 | GBPUSD | Ponte 2026 (corto out-of-sample) | M15 | libero | 37 | 1.174 | 0.0951 | 1.71 | 1.81 | 1.11 | 1/2 |

## Baseline veloce (SMA trend, no sweep) - solo M30 libero

| asset | fonte | periodo | trade | win% | PF | expR | rend% comp0.5 | DD picco% | mesi+/tot |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| EURUSD | CSV storico (lungo) | 2025-01-01..2025-12-31 | 213 | 31.46 | 0.877 | -0.1038 | -10.82 | 11.50 | 4/12 |
| GBPUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | 22 | 31.82 | 0.747 | -0.1349 | -1.50 | 2.81 | 1/2 |
| AUDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | 33 | 39.39 | 0.748 | -0.0656 | -1.15 | 4.72 | 1/2 |
| USDCAD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | 18 | 38.89 | 1.687 | 0.0790 | 0.67 | 2.97 | 1/2 |
| USDCHF | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | 24 | 33.33 | 0.822 | 0.0640 | 0.72 | 2.30 | 1/2 |
| NZDUSD | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | 29 | 27.59 | 0.627 | -0.2469 | -3.57 | 5.14 | 1/2 |
| EURGBP | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | 30 | 26.67 | 0.334 | -0.3723 | -5.48 | 6.12 | 0/2 |
| USDJPY | CSV storico (lungo) | 2025-01-01..2025-12-31 | 220 | 29.55 | 0.704 | -0.1497 | -15.50 | 16.12 | 3/12 |
| EURJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | 30 | 40.00 | 1.052 | -0.0408 | -0.66 | 3.59 | 1/2 |
| GBPJPY | Ponte 2026 (corto out-of-sample) | 2026-10-12..2026-11-27 | 28 | 46.43 | 1.887 | 0.2839 | 4.00 | 2.48 | 1/2 |
| XAUUSD | CSV storico (lungo) | 2022-01-02..2025-12-31 | 859 | 38.88 | 1.432 | 0.1420 | 80.98 | 7.25 | 35/48 |
| XAGUSD | Ponte 2026 (corto out-of-sample) | 2026-10-07..2026-11-27 | 37 | 37.84 | 1.340 | 0.2469 | 4.59 | 1.14 | 2/2 |
| US30 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | 28 | 46.43 | 2.655 | 0.3521 | 4.99 | 3.02 | 2/2 |
| DJI | Ponte 2026 (corto out-of-sample) | 2022-03-23..2026-11-27 | 320 | 0.00 | 0.000 | -32.2760 | -100.00 | 100.00 | 0/53 |
| US500 | Ponte 2026 (corto out-of-sample) | 2026-10-08..2026-11-27 | 33 | 36.36 | 2.052 | 0.0957 | 1.53 | 3.74 | 1/2 |

## Limiti / onestà

- I risultati **ponte 2026** sono su campione corto (~1-2 mesi): utili solo come segnale preliminare, NON come prova di robustezza.
- DJI ponte è serie non continua (buchi enormi): ignorare per decisioni.
- Sessione NY fissata 13:00-21:00 UTC (no DST).
- Sweep A1 è un proxy semplificato (non SMC completo).
- Compounding 0.5% calcolato su R netti dei trade (dopo commissioni+slippage del motore multi-asset).
- `one_position=true` per asset; nessun portfolio cross-asset qui.
- Parametri BE/trailing impostati come ablazione: BE 1R->0R, trailing 1.5R distanza 1R, RR=2.0, one_position.
- Sessione richiesta: NY 13:00-21:00 UTC (diversa dall'ablazione originale che usava 07:00-16:00 UTC). Questo rende i numeri XAU non direttamente confrontabili con il report ablazione precedente.
- Costi: commissione+slippage del motore multi-asset (manifesto), non il costo fisso 0.20 EUR dell'ablazione single-asset. Confronto interno multi-asset è coerente (stessi parametri per tutti).
- Dimensione contratto (assunzione esplicita, non nel manifesto): forex=100000, XAUUSD=100, XAGUSD=5000, indici=1. Serve per rendere realistico il rapporto commissione/rischio (R). La metrica primaria richiesta è compounding 0.5% su R.
- Nessuna garanzia di performance futura.
