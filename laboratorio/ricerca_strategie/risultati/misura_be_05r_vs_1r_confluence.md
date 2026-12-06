# Punto 17 - Misura BE 0.5R vs 1R (XAUUSD Confluence)

Misura REALE su storico (replay M1). **Nessun ordine reale.** Nessuna modifica al default.

- Data misura (UTC): 2026-12-06T04:37:43.196064+00:00
- Dati: XAUUSD M1 HistData 2022-01-02..2025-12-31 UTC
- Strategia candidata: **Confluence C** (`C_base_piu_sweep_a1`) + A base controllo
- TF: M15/M30/H1 | modi: libero, prop_firm_prudente
- Parametri fissi: rr=2.0, BE a 0R, trailing dopo 1.5R distanza 1R, costo 0.20, one_position
- Varianti: NO_BE / BE 0.5R / BE 1.0R (solo `break_even_dopo_r` cambia)

## Tabella completa

| strategia | TF | modo | BE | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | R medio | BE~trade | mesi+/tot |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A_base_trend_sessione_pullback | M15 | libero | NO_BE | 1701 | 42.5 | 1.1200 | 0.4963 | 844.16 | 3.53 | 0.7 | 0.015 | 0 | 29/48 |
| A_base_trend_sessione_pullback | M15 | libero | BE_0.5R | 2546 | 23.61 | 1.0370 | 0.0846 | 215.5 | 3.62 | 0.53 | -0.0177 | 1118 | 25/48 |
| A_base_trend_sessione_pullback | M15 | libero | BE_1.0R | 1911 | 36.37 | 1.1060 | 0.3697 | 706.55 | 3.47 | 0.53 | 0.0113 | 288 | 27/48 |
| A_base_trend_sessione_pullback | M15 | prop_firm_prudente | NO_BE | 1701 | 42.5 | 1.1200 | 0.4963 | 844.16 | 3.53 | 0.7 | 0.015 | 0 | 29/48 |
| A_base_trend_sessione_pullback | M15 | prop_firm_prudente | BE_0.5R | 2546 | 23.61 | 1.0370 | 0.0846 | 215.5 | 3.62 | 0.53 | -0.0177 | 1118 | 25/48 |
| A_base_trend_sessione_pullback | M15 | prop_firm_prudente | BE_1.0R | 1911 | 36.37 | 1.1060 | 0.3697 | 706.55 | 3.47 | 0.53 | 0.0113 | 288 | 27/48 |
| C_base_piu_sweep_a1 | M15 | libero | NO_BE | 1316 | 41.49 | 1.1180 | 0.5906 | 777.24 | 5.32 | 1.11 | 0.0123 | 1 | 31/48 |
| C_base_piu_sweep_a1 | M15 | libero | BE_0.5R | 1936 | 23.35 | 1.1220 | 0.3334 | 645.47 | 3.71 | 0.92 | -0.0021 | 859 | 22/48 |
| C_base_piu_sweep_a1 | M15 | libero | BE_1.0R | 1482 | 35.83 | 1.1970 | 0.7918 | 1173.42 | 3.15 | 0.92 | 0.0294 | 237 | 31/48 |
| C_base_piu_sweep_a1 | M15 | prop_firm_prudente | NO_BE | 1316 | 41.49 | 1.1180 | 0.5906 | 777.24 | 5.32 | 1.11 | 0.0123 | 1 | 31/48 |
| C_base_piu_sweep_a1 | M15 | prop_firm_prudente | BE_0.5R | 1936 | 23.35 | 1.1220 | 0.3334 | 645.47 | 3.71 | 0.92 | -0.0021 | 859 | 22/48 |
| C_base_piu_sweep_a1 | M15 | prop_firm_prudente | BE_1.0R | 1482 | 35.83 | 1.1970 | 0.7918 | 1173.42 | 3.15 | 0.92 | 0.0294 | 237 | 31/48 |
| A_base_trend_sessione_pullback | M30 | libero | NO_BE | 1067 | 40.3 | 1.0810 | 0.4409 | 470.46 | 4.51 | 0.66 | -0.0125 | 0 | 22/48 |
| A_base_trend_sessione_pullback | M30 | libero | BE_0.5R | 1454 | 22.7 | 0.9830 | -0.0553 | -80.37 | 4.14 | 0.67 | -0.0216 | 618 | 20/48 |
| A_base_trend_sessione_pullback | M30 | libero | BE_1.0R | 1191 | 34.17 | 1.0790 | 0.3642 | 433.73 | 4.31 | 0.66 | -0.0094 | 181 | 25/48 |
| A_base_trend_sessione_pullback | M30 | prop_firm_prudente | NO_BE | 1067 | 40.3 | 1.0810 | 0.4409 | 470.46 | 4.51 | 0.66 | -0.0125 | 0 | 22/48 |
| A_base_trend_sessione_pullback | M30 | prop_firm_prudente | BE_0.5R | 1454 | 22.7 | 0.9830 | -0.0553 | -80.37 | 4.14 | 0.67 | -0.0216 | 618 | 20/48 |
| A_base_trend_sessione_pullback | M30 | prop_firm_prudente | BE_1.0R | 1191 | 34.17 | 1.0790 | 0.3642 | 433.73 | 4.31 | 0.66 | -0.0094 | 181 | 25/48 |
| C_base_piu_sweep_a1 | M30 | libero | NO_BE | 783 | 42.66 | 1.1480 | 0.9983 | 781.66 | 3.66 | 0.96 | 0.0436 | 0 | 27/48 |
| C_base_piu_sweep_a1 | M30 | libero | BE_0.5R | 1105 | 24.52 | 1.0640 | 0.2575 | 284.58 | 3.49 | 0.67 | 0.0054 | 460 | 27/48 |
| C_base_piu_sweep_a1 | M30 | libero | BE_1.0R | 885 | 36.5 | 1.0990 | 0.5716 | 505.83 | 3.59 | 0.66 | 0.0285 | 124 | 27/48 |
| C_base_piu_sweep_a1 | M30 | prop_firm_prudente | NO_BE | 783 | 42.66 | 1.1480 | 0.9983 | 781.66 | 3.66 | 0.96 | 0.0436 | 0 | 27/48 |
| C_base_piu_sweep_a1 | M30 | prop_firm_prudente | BE_0.5R | 1105 | 24.52 | 1.0640 | 0.2575 | 284.58 | 3.49 | 0.67 | 0.0054 | 460 | 27/48 |
| C_base_piu_sweep_a1 | M30 | prop_firm_prudente | BE_1.0R | 885 | 36.5 | 1.0990 | 0.5716 | 505.83 | 3.59 | 0.66 | 0.0285 | 124 | 27/48 |
| A_base_trend_sessione_pullback | H1 | libero | NO_BE | 600 | 43.83 | 1.2200 | 1.6248 | 974.87 | 2.51 | 0.88 | 0.0916 | 0 | 28/48 |
| A_base_trend_sessione_pullback | H1 | libero | BE_0.5R | 834 | 24.7 | 0.9760 | -0.1121 | -93.48 | 5.26 | 0.88 | 0.0138 | 340 | 27/48 |
| A_base_trend_sessione_pullback | H1 | libero | BE_1.0R | 665 | 36.69 | 1.1260 | 0.8283 | 550.8 | 3.4 | 0.88 | 0.0395 | 85 | 27/48 |
| A_base_trend_sessione_pullback | H1 | prop_firm_prudente | NO_BE | 600 | 43.83 | 1.2200 | 1.6248 | 974.87 | 2.51 | 0.88 | 0.0916 | 0 | 28/48 |
| A_base_trend_sessione_pullback | H1 | prop_firm_prudente | BE_0.5R | 834 | 24.7 | 0.9760 | -0.1121 | -93.48 | 5.26 | 0.88 | 0.0138 | 340 | 27/48 |
| A_base_trend_sessione_pullback | H1 | prop_firm_prudente | BE_1.0R | 665 | 36.69 | 1.1260 | 0.8283 | 550.8 | 3.4 | 0.88 | 0.0395 | 85 | 27/48 |
| C_base_piu_sweep_a1 | H1 | libero | NO_BE | 430 | 44.19 | 1.2390 | 2.4185 | 1039.94 | 3.33 | 1.9 | 0.1179 | 0 | 31/48 |
| C_base_piu_sweep_a1 | H1 | libero | BE_0.5R | 609 | 24.14 | 1.0690 | 0.4218 | 256.9 | 4.89 | 1.07 | 0.0359 | 256 | 26/48 |
| C_base_piu_sweep_a1 | H1 | libero | BE_1.0R | 482 | 35.06 | 1.1660 | 1.4792 | 712.96 | 3.66 | 1.07 | 0.0509 | 73 | 28/48 |
| C_base_piu_sweep_a1 | H1 | prop_firm_prudente | NO_BE | 430 | 44.19 | 1.2390 | 2.4185 | 1039.94 | 3.33 | 1.9 | 0.1179 | 0 | 31/48 |
| C_base_piu_sweep_a1 | H1 | prop_firm_prudente | BE_0.5R | 609 | 24.14 | 1.0690 | 0.4218 | 256.9 | 4.89 | 1.07 | 0.0359 | 256 | 26/48 |
| C_base_piu_sweep_a1 | H1 | prop_firm_prudente | BE_1.0R | 482 | 35.06 | 1.1660 | 1.4792 | 712.96 | 3.66 | 1.07 | 0.0509 | 73 | 28/48 |

## Confronto diretto 0.5R vs 1.0R

| strategia | TF | modo | PF 0.5 | PF 1.0 | PnL 0.5 | PnL 1.0 | DD 0.5% | DD 1.0% | Rm 0.5 | Rm 1.0 | dPnL (0.5-1.0) | dPF | meglio PnL | meglio PF | meglio DD |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| A_base_trend_sessione_pullback | M15 | libero | 1.0370 | 1.1060 | 215.5 | 706.55 | 3.62 | 3.47 | -0.0177 | 0.0113 | -491.05 | -0.0690 | 1.0R | 1.0R | 1.0R |
| A_base_trend_sessione_pullback | M15 | prop_firm_prudente | 1.0370 | 1.1060 | 215.5 | 706.55 | 3.62 | 3.47 | -0.0177 | 0.0113 | -491.05 | -0.0690 | 1.0R | 1.0R | 1.0R |
| C_base_piu_sweep_a1 | M15 | libero | 1.1220 | 1.1970 | 645.47 | 1173.42 | 3.71 | 3.15 | -0.0021 | 0.0294 | -527.95 | -0.0750 | 1.0R | 1.0R | 1.0R |
| C_base_piu_sweep_a1 | M15 | prop_firm_prudente | 1.1220 | 1.1970 | 645.47 | 1173.42 | 3.71 | 3.15 | -0.0021 | 0.0294 | -527.95 | -0.0750 | 1.0R | 1.0R | 1.0R |
| A_base_trend_sessione_pullback | M30 | libero | 0.9830 | 1.0790 | -80.37 | 433.73 | 4.14 | 4.31 | -0.0216 | -0.0094 | -514.1 | -0.0960 | 1.0R | 1.0R | 0.5R |
| A_base_trend_sessione_pullback | M30 | prop_firm_prudente | 0.9830 | 1.0790 | -80.37 | 433.73 | 4.14 | 4.31 | -0.0216 | -0.0094 | -514.1 | -0.0960 | 1.0R | 1.0R | 0.5R |
| C_base_piu_sweep_a1 | M30 | libero | 1.0640 | 1.0990 | 284.58 | 505.83 | 3.49 | 3.59 | 0.0054 | 0.0285 | -221.25 | -0.0350 | 1.0R | 1.0R | 0.5R |
| C_base_piu_sweep_a1 | M30 | prop_firm_prudente | 1.0640 | 1.0990 | 284.58 | 505.83 | 3.49 | 3.59 | 0.0054 | 0.0285 | -221.25 | -0.0350 | 1.0R | 1.0R | 0.5R |
| A_base_trend_sessione_pullback | H1 | libero | 0.9760 | 1.1260 | -93.48 | 550.8 | 5.26 | 3.4 | 0.0138 | 0.0395 | -644.28 | -0.1500 | 1.0R | 1.0R | 1.0R |
| A_base_trend_sessione_pullback | H1 | prop_firm_prudente | 0.9760 | 1.1260 | -93.48 | 550.8 | 5.26 | 3.4 | 0.0138 | 0.0395 | -644.28 | -0.1500 | 1.0R | 1.0R | 1.0R |
| C_base_piu_sweep_a1 | H1 | libero | 1.0690 | 1.1660 | 256.9 | 712.96 | 4.89 | 3.66 | 0.0359 | 0.0509 | -456.06 | -0.0970 | 1.0R | 1.0R | 1.0R |
| C_base_piu_sweep_a1 | H1 | prop_firm_prudente | 1.0690 | 1.1660 | 256.9 | 712.96 | 4.89 | 3.66 | 0.0359 | 0.0509 | -456.06 | -0.0970 | 1.0R | 1.0R | 1.0R |

## Sintesi

- confronti_totali: 12
- pnl_meglio_05R: 0
- pnl_meglio_10R: 12
- pf_meglio_05R: 0
- pf_meglio_10R: 12
- dd_meglio_05R: 4
- dd_meglio_10R: 8
- media_delta_pnl_05_meno_10_eur: -475.78
- media_delta_pf_05_meno_10: -0.087
- nota: delta > 0 favorisce 0.5R; delta < 0 favorisce 1.0R. Modo libero = piu potenza statistica; prop_firm = realistico.

## Lettura (fatti)

- Casi (su 12): PnL migliore 0.5R=0, 1.0R=12; PF migliore 0.5R=0, 1.0R=12; DD migliore 0.5R=4, 1.0R=8.
- Media delta PnL (0.5R-1.0R) = -475.78 EUR; media delta PF = -0.087.
- Il BE a 0.5R aumenta il numero di uscite a BE (protezione anticipata) ma puo' ridurre R medio/PnL se taglia trade che recuperano; 1.0R lascia piu' respiro ma espone a ritorni.

## Limiti

- Solo XAUUSD 2022-2025, solo Confluence A/C, solo M15/M30/H1. Nessuna validazione live/forward.
- Proxy sessione UTC fisso (DST non gestito), come ablation originale.
- Costi fissi 0.20 EUR/trade; slippage non modellato oltre costo.
- Il risultato NON autorizza cambio default da solo senza conferma robusta su altri asset/setup e validazione live.
