# Backtest A1 — Sweep BSL/SSL proxy (multi-TF)

- Generato (UTC): 2026-12-05T03:50:40.534856+00:00
- Strumento: XAUUSD (dati locali HistData M1 2022-2025, vedi MANIFESTO.json)
- Modalita': replay (ingresso a chiusura barra segnale, uscite su M1)
- Costi: 0.20 EUR per operazione (andata+ritorno), no slippage aggiuntivo
- RR: 2.0 | one_position: true | capitale iniziale: 10000 EUR
- Segnale: N_lookback=20, buffer_stop=0.3 USD

> Nota esplicita: proxy causale del concetto A1 (sweep BSL/SSL); non incorpora ancora conferma MSS/FVG completa. Nessun ordine reale.

## Risultati

| concetto | strategia | timeframe | modo | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | mesi+/mesi tot | challenge fallita |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| A1_sweep_BSL_SSL | A1_sweep_proxy_M5_libero | M5 | libero | 20647 | 34.06 | 0.871 | -0.18 | -3640.9 | 39.54 | 7/48 | False |
| A1_sweep_BSL_SSL | A1_sweep_proxy_M5_prop_firm_prudente | M5 | prop_firm_prudente | 4631 | 33.92 | 0.8 | -0.22 | -1000.42 | 10.23 | 1/12 | True |
| A1_sweep_BSL_SSL | A1_sweep_proxy_M15_libero | M15 | libero | 7503 | 33.28 | 0.893 | -0.23 | -1746.64 | 20.2 | 12/48 | False |
| A1_sweep_BSL_SSL | A1_sweep_proxy_M15_prop_firm_prudente | M15 | prop_firm_prudente | 3999 | 32.98 | 0.847 | -0.25 | -1001.28 | 10.04 | 6/29 | True |
| A1_sweep_BSL_SSL | A1_sweep_proxy_M30_libero | M30 | libero | 3918 | 31.96 | 0.894 | -0.32 | -1234.45 | 14.31 | 19/48 | False |
| A1_sweep_BSL_SSL | A1_sweep_proxy_M30_prop_firm_prudente | M30 | prop_firm_prudente | 3377 | 32.22 | 0.887 | -0.3 | -1001.73 | 10.47 | 17/42 | True |
| A1_sweep_BSL_SSL | A1_sweep_proxy_H1_libero | H1 | libero | 1938 | 31.53 | 0.85 | -0.62 | -1211.16 | 13.4 | 15/48 | False |
| A1_sweep_BSL_SSL | A1_sweep_proxy_H1_prop_firm_prudente | H1 | prop_firm_prudente | 1755 | 31.4 | 0.848 | -0.57 | -1000.42 | 10.28 | 13/44 | True |

## Lettura rapida

- **M5 libero**: 20647 trade, win 34.06%, PF 0.871, expectancy -0.18 EUR, PnL -3640.9 EUR, DD 39.54%, mesi+ 7/48, challenge fallita=False.
- **M5 prop_firm_prudente**: 4631 trade, win 33.92%, PF 0.8, expectancy -0.22 EUR, PnL -1000.42 EUR, DD 10.23%, mesi+ 1/12, challenge fallita=True.
- **M15 libero**: 7503 trade, win 33.28%, PF 0.893, expectancy -0.23 EUR, PnL -1746.64 EUR, DD 20.2%, mesi+ 12/48, challenge fallita=False.
- **M15 prop_firm_prudente**: 3999 trade, win 32.98%, PF 0.847, expectancy -0.25 EUR, PnL -1001.28 EUR, DD 10.04%, mesi+ 6/29, challenge fallita=True.
- **M30 libero**: 3918 trade, win 31.96%, PF 0.894, expectancy -0.32 EUR, PnL -1234.45 EUR, DD 14.31%, mesi+ 19/48, challenge fallita=False.
- **M30 prop_firm_prudente**: 3377 trade, win 32.22%, PF 0.887, expectancy -0.3 EUR, PnL -1001.73 EUR, DD 10.47%, mesi+ 17/42, challenge fallita=True.
- **H1 libero**: 1938 trade, win 31.53%, PF 0.85, expectancy -0.62 EUR, PnL -1211.16 EUR, DD 13.4%, mesi+ 15/48, challenge fallita=False.
- **H1 prop_firm_prudente**: 1755 trade, win 31.4%, PF 0.848, expectancy -0.57 EUR, PnL -1000.42 EUR, DD 10.28%, mesi+ 13/44, challenge fallita=True.

## Limiti del proxy

- Usa solo sweep + re-entry (close back inside range) come proxy di liquidity grab.
- Non implementa MSS/displacement, FVG, bias multi-timeframe, premium/discount, session filter.
- Parametri fissi (N=20, buffer=0.30 USD, RR=2.0): nessuna ottimizzazione.
- Risultato su storico XAUUSD 2022-2025 (HistData MT M1); nessuna garanzia out-of-sample.
- Nessun ordine reale, nessun collegamento a conto.
