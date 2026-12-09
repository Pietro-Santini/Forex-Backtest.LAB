# Eventi LIVE demo — osservatore per singolo ticket

Generato da `osserva_trade_live.py`. **Pensato per essere richiamato ogni minuto da un'automazione separata** (il proprietario decide se e quando attivarla). Sola lettura del ponte: **zero POST, zero ordini, zero chiusure**.

- Ultimo aggiornamento: 2026-12-09T09:31:40Z; conto demo: True.
- Aperture viste: 8; nuove aperture: 0; nuove chiusure: 0; eventi in archivio: 141.
- Baseline prima corsa: nessuno: seme dai ticket correnti e da tutta la cronologia.
- Strategia attribuita solo con ticket dichiarato nelle fonti; altrimenti «non attribuita». SL/TP toccato e' una conclusione verosimile dal prezzo di chiusura, non una prova intrabar.

| ID | Tipo | Ticket | Asset | Dir. | Lotti | Entry | SL | TP | Prezzo | P/L EUR | Apertura UTC | Chiusura UTC | Strategia |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| CH-153023984999 | chiusura_nuova | 153023984999 | XAGUSD | SELL | 0.02 | 45.889 | 45.888 | 45.387 | 45.888 | 0,09 | 2026-12-08T02:42:49Z | 2026-12-08T03:00:26Z | non attribuita |
| AP-153024073965 | apertura_nuova | 153024073965 | XAUUSD | SELL | 0.02 | 3782.34 | 3792.95 | 3776.17 | 3782.67 | -0,61 | 2026-12-08T03:04:15Z | dato non disponibile | poc_vah_val |
| CH-153024057735 | chiusura_nuova | 153024057735 | XAUUSD | BUY | 0.08 | 3780.4 | 3780.4 | 3802.3 | 3780.4 | 0,00 | 2026-12-08T03:00:00Z | 2026-12-08T03:06:52Z | rejection_wick |
| AP-153024105100 | apertura_nuova | 153024105100 | XAGUSD | SELL | 0.01 | 45.867 | 46.133 | 45.305 | 45.895 | -1,29 | 2026-12-08T03:12:47Z | dato non disponibile | sweep_liquidita |
| AP-153024191486 | apertura_nuova | 153024191486 | XAGUSD | BUY | 0.01 | 46.001 | 45.597 | 46.791 | 45.989 | -0,55 | 2026-12-08T03:39:43Z | dato non disponibile | choch_mss |
| AP-153024194538 | apertura_nuova | 153024194538 | XAGUSD | BUY | 0.01 | 46.001 | 45.705 | 46.599 | 45.983 | -0,83 | 2026-12-08T03:40:35Z | dato non disponibile | choch_mss |
| AP-153024206765 | apertura_nuova | 153024206765 | USDJPY | BUY | 0.14 | 160.474 | 160.216 | 160.972 | 160.462 | -0,96 | 2026-12-08T03:44:49Z | dato non disponibile | choch_mss |
| AP-153024234529 | apertura_nuova | 153024234529 | XAUUSD | BUY | 0.01 | 3789.47 | 3776.64 | 3814.56 | 3789.92 | 0,41 | 2026-12-08T03:53:52Z | dato non disponibile | choch_mss |
| AP-153024255898 | apertura_nuova | 153024255898 | XAUUSD | SELL | 0.04 | 3787.12 | 3792.29 | 3780.47 | 3787.87 | -2,76 | 2026-12-08T04:00:06Z | dato non disponibile | premium_discount |
| AP-153024259708 | apertura_nuova | 153024259708 | USDJPY | BUY | 0.14 | 160.481 | 160.216 | 160.987 | 160.466 | -1,20 | 2026-12-08T04:01:09Z | dato non disponibile | choch_mss |
| AP-153024294843 | apertura_nuova | 153024294843 | XAUUSD | SELL | 0.02 | 3780.03 | 3791.25 | 3759.06 | 3779.62 | 0,75 | 2026-12-08T04:11:12Z | dato non disponibile | choch_mss |
| AP-153024296192 | apertura_nuova | 153024296192 | XAGUSD | SELL | 0.01 | 45.789 | 46.053 | 45.279 | 45.797 | -0,37 | 2026-12-08T04:11:35Z | dato non disponibile | choch_mss |
| CH-153024255898 | chiusura_nuova | 153024255898 | XAUUSD | SELL | 0.04 | 3787.12 | 3787.12 | 3780.47 | 3780.47 | 24,47 | 2026-12-08T04:00:06Z | 2026-12-08T04:11:04Z | premium_discount |
| AP-153024311465 | apertura_nuova | 153024311465 | XAUUSD | SELL | 0.01 | 3776.04 | 3791.22 | 3746.55 | 3776.66 | -0,57 | 2026-12-08T04:15:35Z | dato non disponibile | choch_mss |
| CH-153024234529 | chiusura_nuova | 153024234529 | XAUUSD | BUY | 0.01 | 3789.47 | 3776.64 | 3814.56 | 3776.64 | -11,80 | 2026-12-08T03:53:52Z | 2026-12-08T04:14:51Z | choch_mss |
| AP-153024313802 | apertura_nuova | 153024313802 | XAGUSD | SELL | 0.01 | 45.701 | 46.053 | 45.003 | 45.705 | -0,18 | 2026-12-08T04:16:00Z | dato non disponibile | choch_mss |
| CH-153024073965 | chiusura_nuova | 153024073965 | XAUUSD | SELL | 0.02 | 3782.34 | 3792.95 | 3776.17 | 3776.17 | 11,35 | 2026-12-08T03:04:15Z | 2026-12-08T04:15:46Z | poc_vah_val |
| CH-153024194538 | chiusura_nuova | 153024194538 | XAGUSD | BUY | 0.01 | 46.001 | 45.705 | 46.599 | 45.705 | -13,62 | 2026-12-08T03:40:35Z | 2026-12-08T04:15:47Z | choch_mss |
| AP-153024335320 | apertura_nuova | 153024335320 | XAUUSD | SELL | 0.01 | 3774 | 3791.21 | 3739.1 | 3773.91 | 0,08 | 2026-12-08T04:22:43Z | dato non disponibile | choch_mss |
| AP-153024401317 | apertura_nuova | 153024401317 | USDJPY | BUY | 0.14 | 160.543 | 160.287 | 161.043 | 160.534 | -0,72 | 2026-12-08T04:38:46Z | dato non disponibile | choch_mss |
| AP-153024424418 | apertura_nuova | 153024424418 | XAUUSD | BUY | 0.05 | 3773.2 | 3768.89 | 3780.51 | 3771.97 | -5,66 | 2026-12-08T04:45:07Z | dato non disponibile | premium_discount |
| AP-153024449435 | apertura_nuova | 153024449435 | XAUUSD | SELL | 0.01 | 3767.3 | 3784.47 | 3733.5 | 3767.2 | 0,09 | 2026-12-08T04:50:14Z | dato non disponibile | choch_mss |
| CH-153024424418 | chiusura_nuova | 153024424418 | XAUUSD | BUY | 0.05 | 3773.2 | 3768.89 | 3780.51 | 3768.89 | -19,84 | 2026-12-08T04:45:07Z | 2026-12-08T04:50:00Z | premium_discount |
| CH-153024057629 | chiusura_nuova | 153024057629 | XAUUSD | BUY | 0.01 | 3780.48 | 3768.32 | 3795.68 | 3768.32 | -11,20 | 2026-12-08T02:59:59Z | 2026-12-08T04:50:02Z | rejection_wick |
| AP-153024498423 | apertura_nuova | 153024498423 | XAGUSD | BUY | 0.01 | 45.917 | 45.599 | 46.487 | 45.959 | 1,93 | 2026-12-08T05:02:02Z | dato non disponibile | choch_mss |
| CH-153024057639 | chiusura_nuova | 153024057639 | XAUUSD | SELL | 0.02 | 3780.29 | 3779.13 | 3753.75 | 3778.92 | 2,52 | 2026-12-08T03:00:00Z | 2026-12-08T05:02:14Z | rejection_wick |
| CH-153024294843 | chiusura_nuova | 153024294843 | XAUUSD | SELL | 0.02 | 3780.03 | 3779.13 | 3759.06 | 3778.92 | 2,04 | 2026-12-08T04:11:12Z | 2026-12-08T05:02:14Z | choch_mss |
| AP-153024534133 | apertura_nuova | 153024534133 | XAGUSD | SELL | 0.01 | 45.819 | 46.079 | 45.299 | 45.827 | -0,37 | 2026-12-08T05:09:40Z | dato non disponibile | non attribuita |
| AP-153024534142 | apertura_nuova | 153024534142 | XAGUSD | SELL | 0.01 | 45.819 | 46.079 | 45.299 | 45.825 | -0,28 | 2026-12-08T05:09:41Z | dato non disponibile | rejection_wick |
| AP-153024572754 | apertura_nuova | 153024572754 | XAUUSD | BUY | 0.04 | 3770.4 | 3764.55 | 3778.33 | 3770.09 | -1,14 | 2026-12-08T05:19:31Z | dato non disponibile | premium_discount |
| AP-153024609438 | apertura_nuova | 153024609438 | XAUUSD | SELL | 0.02 | 3775.36 | 3783.51 | 3758.19 | 3777.14 | -3,28 | 2026-12-08T05:30:28Z | dato non disponibile | rejection_wick |
| CH-153024572754 | chiusura_nuova | 153024572754 | XAUUSD | BUY | 0.04 | 3770.4 | 3770.4 | 3778.33 | 3778.33 | 29,19 | 2026-12-08T05:19:31Z | 2026-12-08T05:35:17Z | premium_discount |
| AP-153024685247 | apertura_nuova | 153024685247 | XAUUSD | SELL | 0.05 | 3779.18 | 3783.32 | 3770.51 | 3779.03 | 0,69 | 2026-12-08T05:46:48Z | dato non disponibile | rejection_wick |
| CH-153024685247 | chiusura_nuova | 153024685247 | XAUUSD | SELL | 0.05 | 3779.18 | 3783.32 | 3770.51 | 3783.32 | -19,05 | 2026-12-08T05:46:48Z | 2026-12-08T05:50:10Z | rejection_wick |
| CH-153024609438 | chiusura_nuova | 153024609438 | XAUUSD | SELL | 0.02 | 3775.36 | 3783.51 | 3758.19 | 3783.51 | -15,00 | 2026-12-08T05:30:28Z | 2026-12-08T05:50:11Z | rejection_wick |
| AP-153024704643 | apertura_nuova | 153024704643 | XAUUSD | BUY | 0.01 | 3784.7 | 3768.01 | 3816.01 | 3784.27 | -0,40 | 2026-12-08T05:50:52Z | dato non disponibile | choch_mss |
| AP-153024707294 | apertura_nuova | 153024707294 | XAGUSD | BUY | 0.01 | 45.991 | 45.589 | 46.945 | 45.989 | -0,09 | 2026-12-08T05:51:09Z | dato non disponibile | choch_mss |
| AP-153024707303 | apertura_nuova | 153024707303 | XAGUSD | BUY | 0.01 | 45.991 | 45.693 | 46.737 | 45.989 | -0,09 | 2026-12-08T05:51:10Z | dato non disponibile | choch_mss |
| CH-153024449435 | chiusura_nuova | 153024449435 | XAUUSD | SELL | 0.01 | 3767.3 | 3784.47 | 3733.5 | 3784.47 | -15,80 | 2026-12-08T04:50:14Z | 2026-12-08T05:50:46Z | choch_mss |
| CH-153024296192 | chiusura_nuova | 153024296192 | XAGUSD | SELL | 0.01 | 45.789 | 46.053 | 45.279 | 46.053 | -12,15 | 2026-12-08T04:11:35Z | 2026-12-08T05:51:04Z | choch_mss |
| CH-153024313802 | chiusura_nuova | 153024313802 | XAGUSD | SELL | 0.01 | 45.701 | 46.053 | 45.003 | 46.053 | -16,20 | 2026-12-08T04:16:00Z | 2026-12-08T05:51:04Z | choch_mss |
| AP-153024738590 | apertura_nuova | 153024738590 | USDJPY | BUY | 0.13 | 160.635 | 160.364 | 161.165 | 160.623 | -0,89 | 2026-12-08T05:57:51Z | dato non disponibile | choch_mss |
| AP-153024847316 | apertura_nuova | 153024847316 | XAUUSD | BUY | 0.01 | 3786.19 | 3772.86 | 3811.86 | 3785.05 | -1,05 | 2026-12-08T06:24:47Z | dato non disponibile | choch_mss |
| AP-153024852738 | apertura_nuova | 153024852738 | XAUUSD | BUY | 0.01 | 3786.64 | 3772.93 | 3813.28 | 3785.44 | -1,10 | 2026-12-08T06:25:45Z | dato non disponibile | choch_mss |
| AP-153024936890 | apertura_nuova | 153024936890 | XAUUSD | SELL | 0.05 | 3784.28 | 3788.69 | 3778.14 | 3784.54 | -1,20 | 2026-12-08T06:48:27Z | dato non disponibile | premium_discount |
| CH-153024936890 | chiusura_nuova | 153024936890 | XAUUSD | SELL | 0.05 | 3784.28 | 3788.69 | 3778.14 | 3788.69 | -20,28 | 2026-12-08T06:48:27Z | 2026-12-08T06:56:35Z | premium_discount |
| AP-153025003950 | apertura_nuova | 153025003950 | USDJPY | SELL | 0.14 | 160.416 | 160.662 | 159.906 | 160.417 | -0,08 | 2026-12-08T07:04:06Z | dato non disponibile | choch_mss |
| AP-153025105992 | apertura_nuova | 153025105992 | USDJPY | SELL | 0.12 | 160.386 | 160.662 | 159.831 | 160.402 | -1,10 | 2026-12-08T07:27:00Z | dato non disponibile | choch_mss |
| CH-153024738590 | chiusura_nuova | 153024738590 | USDJPY | BUY | 0.13 | 160.635 | 160.364 | 161.165 | 160.364 | -20,20 | 2026-12-08T05:57:51Z | 2026-12-08T07:28:49Z | choch_mss |
| AP-153025147271 | apertura_nuova | 153025147271 | XAUUSD | SELL | 0.02 | 3780.95 | 3791.42 | 3760.55 | 3781.17 | -0,40 | 2026-12-08T07:35:26Z | dato non disponibile | choch_mss |
| AP-153025197252 | apertura_nuova | 153025197252 | XAGUSD | SELL | 0.01 | 45.683 | 45.973 | 45.145 | 45.703 | -0,92 | 2026-12-08T07:44:56Z | dato non disponibile | choch_mss |
| CH-153024707303 | chiusura_nuova | 153024707303 | XAGUSD | BUY | 0.01 | 45.991 | 45.693 | 46.737 | 45.693 | -13,71 | 2026-12-08T05:51:10Z | 2026-12-08T07:44:53Z | choch_mss |
| AP-153025514358 | apertura_nuova | 153025514358 | EURUSD | SELL | 0.09 | 1.08555 | 1.088 | 1.08047 | 1.08553 | 0,17 | 2026-12-08T08:48:22Z | dato non disponibile | choch_mss |
| AP-153025546784 | apertura_nuova | 153025546784 | XAUUSD | SELL | 0.01 | 3772.95 | 3792.14 | 3734.36 | 3774.26 | -1,21 | 2026-12-08T08:55:14Z | dato non disponibile | choch_mss |
| AP-153025546787 | apertura_nuova | 153025546787 | XAUUSD | SELL | 0.01 | 3772.87 | 3785.19 | 3748.26 | 3774.26 | -1,28 | 2026-12-08T08:55:15Z | dato non disponibile | choch_mss |
| CH-153024852738 | chiusura_nuova | 153024852738 | XAUUSD | BUY | 0.01 | 3786.64 | 3772.93 | 3813.28 | 3772.93 | -12,63 | 2026-12-08T06:25:45Z | 2026-12-08T08:55:08Z | choch_mss |
| CH-153024847316 | chiusura_nuova | 153024847316 | XAUUSD | BUY | 0.01 | 3786.19 | 3772.86 | 3811.86 | 3772.86 | -12,28 | 2026-12-08T06:24:47Z | 2026-12-08T08:55:10Z | choch_mss |
| AP-153025552942 | apertura_nuova | 153025552942 | USDJPY | BUY | 0.13 | 160.589 | 160.33 | 161.083 | 160.581 | -0,60 | 2026-12-08T08:56:13Z | dato non disponibile | choch_mss |
| AP-153025584297 | apertura_nuova | 153025584297 | USDJPY | BUY | 0.13 | 160.598 | 160.33 | 161.14 | 160.594 | -0,30 | 2026-12-08T09:02:03Z | dato non disponibile | choch_mss |
| CH-593735326 | chiusura_nuova | 593735326 | XAUUSD | SELL | 0.01 | 3601.14 | dato non disponibile | dato non disponibile | 3609.07 | -7,32 | 2026-11-27T02:04:53Z | 2026-11-27T02:05:32Z | non attribuita |
| CH-593735328 | chiusura_nuova | 593735328 | XAUUSD | SELL | 0.01 | 3600.49 | dato non disponibile | dato non disponibile | 3609.07 | -7,91 | 2026-11-27T02:04:53Z | 2026-11-27T02:05:32Z | non attribuita |
| CH-593735329 | chiusura_nuova | 593735329 | XAUUSD | SELL | 0.01 | 3600.79 | dato non disponibile | dato non disponibile | 3609.03 | -7,60 | 2026-11-27T02:04:54Z | 2026-11-27T02:05:32Z | non attribuita |
| CH-593735330 | chiusura_nuova | 593735330 | XAUUSD | SELL | 0.01 | 3600.83 | dato non disponibile | dato non disponibile | 3609.07 | -7,60 | 2026-11-27T02:04:54Z | 2026-11-27T02:05:32Z | non attribuita |
| CH-593735331 | chiusura_nuova | 593735331 | XAUUSD | SELL | 0.01 | 3600.73 | dato non disponibile | dato non disponibile | 3609.03 | -7,65 | 2026-11-27T02:04:55Z | 2026-11-27T02:05:32Z | non attribuita |
| CH-593735332 | chiusura_nuova | 593735332 | XAUUSD | SELL | 0.01 | 3600.64 | dato non disponibile | dato non disponibile | 3609.03 | -7,73 | 2026-11-27T02:04:55Z | 2026-11-27T02:05:32Z | non attribuita |
| CH-593735334 | chiusura_nuova | 593735334 | XAUUSD | SELL | 0.01 | 3600.6 | dato non disponibile | dato non disponibile | 3609.07 | -7,81 | 2026-11-27T02:04:56Z | 2026-11-27T02:05:32Z | non attribuita |
| CH-593745432 | chiusura_nuova | 593745432 | XAUUSD | BUY | 0.02 | 3611.98 | dato non disponibile | dato non disponibile | 3615.04 | 5,44 | 2026-11-27T02:21:11Z | 2026-11-27T02:21:41Z | non attribuita |
| CH-593778925 | chiusura_nuova | 593778925 | XAUUSD | SELL | 0.03 | 3630.58 | dato non disponibile | dato non disponibile | 3627.59 | 7,97 | 2026-11-27T03:07:40Z | 2026-11-27T03:15:12Z | non attribuita |
| CH-594066947 | chiusura_nuova | 594066947 | XAUUSD | SELL | 0.03 | 3667.29 | dato non disponibile | dato non disponibile | 3665.8 | 3,91 | 2026-11-27T12:45:45Z | 2026-11-27T12:48:17Z | non attribuita |
| AP-600496322 | apertura_nuova | 600496322 | XAUUSD | SELL | 0.01 | 3757.83 | 3788.78 | 3695.66 | 3758.45 | -0,57 | 2026-12-08T13:30:39Z | dato non disponibile | choch_mss |
| AP-600498125 | apertura_nuova | 600498125 | XAGUSD | SELL | 0.01 | 45.03 | 45.775 | 43.537 | 45.064 | -1,57 | 2026-12-08T13:32:27Z | dato non disponibile | choch_mss |
| AP-600503542 | apertura_nuova | 600503542 | XAGUSD | BUY | 0.04 | 45.225 | 44.908 | 45.733 | 45.17 | -10,14 | 2026-12-08T13:38:30Z | dato non disponibile | sweep_liquidita |
| AP-600511997 | apertura_nuova | 600511997 | XAUUSD | BUY | 0.11 | 3766.09 | 3761.18 | 3775.55 | 3764.97 | -11,35 | 2026-12-08T13:50:10Z | dato non disponibile | rejection_wick |
| AP-600521564 | apertura_nuova | 600521564 | XAUUSD | BUY | 0.04 | 3768.09 | 3756.11 | 3768.92 | 3767.23 | -3,17 | 2026-12-08T14:00:27Z | dato non disponibile | sweep_liquidita |
| CH-600521564 | chiusura_nuova | 600521564 | XAUUSD | BUY | 0.04 | 3768.09 | 3756.11 | 3768.92 | 3769 | 3,13 | 2026-12-08T14:00:27Z | 2026-12-08T14:00:58Z | sweep_liquidita |
| AP-600524664 | apertura_nuova | 600524664 | XAUUSD | BUY | 0.02 | 3775.76 | 3755.86 | 3810.55 | 3773.51 | -4,15 | 2026-12-08T14:03:07Z | dato non disponibile | choch_mss |
| CH-600511997 | chiusura_nuova | 600511997 | XAUUSD | BUY | 0.11 | 3766.09 | 3761.18 | 3775.55 | 3775.63 | 95,46 | 2026-12-08T13:50:10Z | 2026-12-08T14:03:09Z | rejection_wick |
| AP-600532253 | apertura_nuova | 600532253 | XAUUSD | SELL | 0.12 | 3774.39 | 3778.44 | 3766.91 | 3775.14 | -8,29 | 2026-12-08T14:15:05Z | dato non disponibile | premium_discount |
| AP-600533305 | apertura_nuova | 600533305 | XAUUSD | BUY | 0.02 | 3776.54 | 3755.88 | 3816.33 | 3776.84 | 0,55 | 2026-12-08T14:15:54Z | dato non disponibile | choch_mss |
| AP-600534460 | apertura_nuova | 600534460 | EURUSD | BUY | 0.21 | 1.08578 | 1.08326 | 1.09088 | 1.08577 | -0,19 | 2026-12-08T14:16:36Z | dato non disponibile | choch_mss |
| CH-600532253 | chiusura_nuova | 600532253 | XAUUSD | SELL | 0.12 | 3774.39 | 3778.44 | 3766.91 | 3778.64 | -47,88 | 2026-12-08T14:15:05Z | 2026-12-08T14:16:44Z | premium_discount |
| AP-600540885 | apertura_nuova | 600540885 | XAUUSD | BUY | 0.02 | 3779.56 | 3761.65 | 3816.94 | 3779.86 | 0,55 | 2026-12-08T14:25:16Z | dato non disponibile | choch_mss |
| AP-600544907 | apertura_nuova | 600544907 | XAGUSD | BUY | 0.03 | 45.333 | 44.99 | 45.926 | 45.293 | -5,52 | 2026-12-08T14:28:40Z | dato non disponibile | choch_mss |
| AP-600547619 | apertura_nuova | 600547619 | XAUUSD | BUY | 0.01 | 3786.1 | 3755.32 | 3842.98 | 3783.1 | -2,76 | 2026-12-08T14:30:06Z | dato non disponibile | choch_mss |
| AP-600550222 | apertura_nuova | 600550222 | XAGUSD | BUY | 0.03 | 45.394 | 44.99 | 46.04 | 45.314 | -11,05 | 2026-12-08T14:31:22Z | dato non disponibile | choch_mss |
| AP-600556699 | apertura_nuova | 600556699 | GBPUSD | BUY | 0.17 | 1.30021 | 1.29765 | 1.30518 | 1.30013 | -1,25 | 2026-12-08T14:34:32Z | dato non disponibile | choch_mss |
| CH-600496322 | chiusura_nuova | 600496322 | XAUUSD | SELL | 0.01 | 3757.83 | 3788.78 | 3695.66 | 3789.01 | -28,94 | 2026-12-08T13:30:39Z | 2026-12-08T14:34:29Z | choch_mss |
| AP-600559798 | apertura_nuova | 600559798 | XAUUSD | BUY | 0.01 | 3791.75 | 3763.68 | 3839.61 | 3799.98 | 7,57 | 2026-12-08T14:36:02Z | dato non disponibile | choch_mss |
| AP-600560164 | apertura_nuova | 600560164 | XAGUSD | BUY | 0.02 | 45.524 | 45.023 | 46.427 | 45.647 | 11,32 | 2026-12-08T14:36:09Z | dato non disponibile | choch_mss |
| AP-600565892 | apertura_nuova | 600565892 | EURUSD | BUY | 0.16 | 1.0867 | 1.08326 | 1.09343 | 1.08675 | 0,74 | 2026-12-08T14:37:18Z | dato non disponibile | choch_mss |
| AP-600567489 | apertura_nuova | 600567489 | XAGUSD | SELL | 0.04 | 45.491 | 45.739 | 44.977 | 45.495 | -0,74 | 2026-12-08T14:38:15Z | dato non disponibile | sweep_liquidita |
| AP-600577642 | apertura_nuova | 600577642 | XAUUSD | BUY | 0.07 | 3779.85 | 3772.24 | 3787.34 | 3779.4 | -2,90 | 2026-12-08T14:45:09Z | dato non disponibile | premium_discount |
| AP-600580505 | apertura_nuova | 600580505 | XAGUSD | SELL | 0.02 | 45.279 | 45.729 | 44.394 | 45.302 | -2,12 | 2026-12-08T14:47:14Z | dato non disponibile | rejection_wick |
| AP-600583276 | apertura_nuova | 600583276 | XAGUSD | SELL | 0.01 | 45.163 | 45.729 | 44.076 | 45.185 | -1,01 | 2026-12-08T14:49:01Z | dato non disponibile | rejection_wick |
| CH-600577642 | chiusura_nuova | 600577642 | XAUUSD | BUY | 0.07 | 3779.85 | 3772.24 | 3787.34 | 3772.03 | -51,11 | 2026-12-08T14:45:09Z | 2026-12-08T14:49:03Z | premium_discount |
| AP-600588637 | apertura_nuova | 600588637 | XAGUSD | BUY | 0.03 | 45.401 | 45.072 | 45.954 | 45.417 | 2,21 | 2026-12-08T14:52:05Z | dato non disponibile | rejection_wick |
| AP-600603890 | apertura_nuova | 600603890 | XAUUSD | SELL | 0.13 | 3785.61 | 3790.24 | 3777.34 | 3786.59 | -11,74 | 2026-12-08T15:02:10Z | dato non disponibile | rejection_wick |
| CH-600603890 | chiusura_nuova | 600603890 | XAUUSD | SELL | 0.13 | 3785.61 | 3790.24 | 3777.34 | 3790.24 | -56,51 | 2026-12-08T15:02:10Z | 2026-12-08T15:04:13Z | rejection_wick |
| AP-600626754 | apertura_nuova | 600626754 | XAUUSD | BUY | 0.1 | 3776.57 | 3771.69 | 3782.29 | 3775.54 | -9,49 | 2026-12-08T15:23:23Z | dato non disponibile | premium_discount |
| CH-600588637 | chiusura_nuova | 600588637 | XAGUSD | BUY | 0.03 | 45.401 | 45.072 | 45.954 | 45.069 | -46,31 | 2026-12-08T14:52:05Z | 2026-12-08T15:23:52Z | rejection_wick |
| CH-600560164 | chiusura_nuova | 600560164 | XAGUSD | BUY | 0.02 | 45.524 | 45.023 | 46.427 | 45.027 | -46,20 | 2026-12-08T14:36:09Z | 2026-12-08T15:26:55Z | choch_mss |
| CH-600544907 | chiusura_nuova | 600544907 | XAGUSD | BUY | 0.03 | 45.333 | 44.99 | 45.926 | 44.991 | -47,70 | 2026-12-08T14:28:40Z | 2026-12-08T15:27:42Z | choch_mss |
| CH-600550222 | chiusura_nuova | 600550222 | XAGUSD | BUY | 0.03 | 45.394 | 44.99 | 46.04 | 44.991 | -56,20 | 2026-12-08T14:31:22Z | 2026-12-08T15:27:42Z | choch_mss |
| CH-600626754 | chiusura_nuova | 600626754 | XAUUSD | BUY | 0.1 | 3776.57 | 3771.69 | 3782.29 | 3771.63 | -46,34 | 2026-12-08T15:23:23Z | 2026-12-08T15:32:38Z | premium_discount |
| CH-600567489 | chiusura_nuova | 600567489 | XAGUSD | SELL | 0.04 | 45.491 | 45.739 | 44.977 | 44.961 | 96,94 | 2026-12-08T14:38:15Z | 2026-12-08T15:36:21Z | sweep_liquidita |
| CH-600559798 | chiusura_nuova | 600559798 | XAUUSD | BUY | 0.01 | 3791.75 | 3763.68 | 3839.61 | 3763.56 | -26,17 | 2026-12-08T14:36:02Z | 2026-12-08T19:53:34Z | choch_mss |
| CH-600540885 | chiusura_nuova | 600540885 | XAUUSD | BUY | 0.02 | 3779.56 | 3761.65 | 3816.94 | 3761.62 | -33,36 | 2026-12-08T14:25:16Z | 2026-12-08T19:59:19Z | choch_mss |
| CH-600524664 | chiusura_nuova | 600524664 | XAUUSD | BUY | 0.02 | 3775.76 | 3755.86 | 3810.55 | 3755.84 | -37,04 | 2026-12-08T14:03:07Z | 2026-12-08T21:20:05Z | choch_mss |
| CH-600533305 | chiusura_nuova | 600533305 | XAUUSD | BUY | 0.02 | 3776.54 | 3755.88 | 3816.33 | 3755.84 | -38,48 | 2026-12-08T14:15:54Z | 2026-12-08T21:20:05Z | choch_mss |
| CH-600547619 | chiusura_nuova | 600547619 | XAUUSD | BUY | 0.01 | 3786.1 | 3755.32 | 3842.98 | 3755.22 | -28,66 | 2026-12-08T14:30:06Z | 2026-12-08T21:35:15Z | choch_mss |
| CH-600503542 | chiusura_nuova | 600503542 | XAGUSD | BUY | 0.04 | 45.225 | 44.908 | 45.733 | 44.906 | -61,40 | 2026-12-08T13:38:30Z | 2026-12-08T23:14:22Z | sweep_liquidita |
| CH-600580505 | chiusura_nuova | 600580505 | XAGUSD | SELL | 0.02 | 45.279 | 45.729 | 44.394 | 44.35 | 84,61 | 2026-12-08T14:47:14Z | 2026-12-09T01:07:55Z | rejection_wick |
| CH-153025546787 | chiusura_nuova | 153025546787 | XAUUSD | SELL | 0.01 | 3772.87 | 3785.19 | 3748.26 | 3785.19 | -11,35 | 2026-12-08T08:55:15Z | 2026-12-08T10:30:04Z | choch_mss |
| CH-153024498423 | chiusura_nuova | 153024498423 | XAGUSD | BUY | 0.01 | 45.917 | 45.599 | 46.487 | 45.599 | -14,65 | 2026-12-08T05:02:02Z | 2026-12-08T10:43:00Z | choch_mss |
| CH-153024191486 | chiusura_nuova | 153024191486 | XAGUSD | BUY | 0.01 | 46.001 | 45.597 | 46.791 | 45.597 | -18,61 | 2026-12-08T03:39:43Z | 2026-12-08T10:43:02Z | choch_mss |
| CH-153024707294 | chiusura_nuova | 153024707294 | XAGUSD | BUY | 0.01 | 45.991 | 45.589 | 46.945 | 45.589 | -18,52 | 2026-12-08T05:51:09Z | 2026-12-08T10:43:22Z | choch_mss |
| CH-153024042678 | chiusura_nuova | 153024042678 | XAGUSD | BUY | 0.01 | 45.821 | 45.549 | 46.335 | 45.549 | -12,53 | 2026-12-08T02:55:17Z | 2026-12-08T10:45:01Z | non attribuita |
| CH-153024057624 | chiusura_nuova | 153024057624 | XAGUSD | BUY | 0.01 | 45.835 | 45.549 | 46.335 | 45.549 | -13,18 | 2026-12-08T02:59:59Z | 2026-12-08T10:45:01Z | rejection_wick |
| CH-153025003950 | chiusura_nuova | 153025003950 | USDJPY | SELL | 0.14 | 160.416 | 160.662 | 159.906 | 160.662 | -19,78 | 2026-12-08T07:04:06Z | 2026-12-08T11:50:33Z | choch_mss |
| CH-153025105992 | chiusura_nuova | 153025105992 | USDJPY | SELL | 0.12 | 160.386 | 160.662 | 159.831 | 160.662 | -19,02 | 2026-12-08T07:27:00Z | 2026-12-08T11:50:33Z | choch_mss |
| CH-153024057682 | chiusura_nuova | 153024057682 | XAGUSD | SELL | 0.01 | 45.825 | 46.143 | 45.387 | 45.387 | 20,21 | 2026-12-08T03:00:00Z | 2026-12-08T12:30:50Z | sweep_liquidita |
| CH-153024704643 | chiusura_nuova | 153024704643 | XAUUSD | BUY | 0.01 | 3784.7 | 3768.01 | 3816.01 | 3768.01 | -15,40 | 2026-12-08T05:50:52Z | 2026-12-08T12:38:01Z | choch_mss |
| CH-153024105100 | chiusura_nuova | 153024105100 | XAGUSD | SELL | 0.01 | 45.867 | 46.133 | 45.305 | 45.305 | 25,91 | 2026-12-08T03:12:47Z | 2026-12-08T13:11:54Z | sweep_liquidita |
| CH-153024534133 | chiusura_nuova | 153024534133 | XAGUSD | SELL | 0.01 | 45.819 | 46.079 | 45.299 | 45.299 | 23,97 | 2026-12-08T05:09:41Z | 2026-12-08T13:11:58Z | sweep_liquidita |
| CH-153024534142 | chiusura_nuova | 153024534142 | XAGUSD | SELL | 0.01 | 45.819 | 46.079 | 45.299 | 45.299 | 23,97 | 2026-12-08T05:09:41Z | 2026-12-08T13:11:58Z | rejection_wick |
| CH-153025197252 | chiusura_nuova | 153025197252 | XAGUSD | SELL | 0.01 | 45.683 | 45.973 | 45.145 | 45.145 | 24,80 | 2026-12-08T07:44:56Z | 2026-12-08T13:28:09Z | choch_mss |
| CH-153025147271 | chiusura_nuova | 153025147271 | XAUUSD | SELL | 0.02 | 3780.95 | 3791.42 | 3760.55 | 3760.55 | 37,62 | 2026-12-08T07:35:26Z | 2026-12-08T13:29:09Z | choch_mss |
| CH-153024311465 | chiusura_nuova | 153024311465 | XAUUSD | SELL | 0.01 | 3776.04 | 3791.22 | 3746.55 | 3791.22 | -13,97 | 2026-12-08T04:15:35Z | 2026-12-08T14:36:01Z | choch_mss |
| CH-153024335320 | chiusura_nuova | 153024335320 | XAUUSD | SELL | 0.01 | 3774 | 3791.21 | 3739.1 | 3791.21 | -15,84 | 2026-12-08T04:22:43Z | 2026-12-08T14:36:01Z | choch_mss |
| CH-153025546784 | chiusura_nuova | 153025546784 | XAUUSD | SELL | 0.01 | 3772.95 | 3792.14 | 3734.36 | 3792.14 | -17,67 | 2026-12-08T08:55:14Z | 2026-12-08T14:36:17Z | choch_mss |
| CH-153023991479 | chiusura_nuova | 153023991479 | XAUUSD | SELL | 0.01 | 3778.13 | 3794.56 | 3743.08 | 3794.56 | -15,12 | 2026-12-08T02:44:01Z | 2026-12-08T14:36:19Z | non attribuita |
| CH-153024057632 | chiusura_nuova | 153024057632 | XAUUSD | SELL | 0.01 | 3780.29 | 3794.56 | 3743.08 | 3794.56 | -13,13 | 2026-12-08T03:00:00Z | 2026-12-08T14:36:19Z | choch_mss |
| CH-153023110064 | chiusura_nuova | 153023110064 | XAUUSD | BUY | 0.01 | 3776.66 | 3756.76 | 3852 | 3756.76 | -18,56 | 2026-12-07T20:30:23Z | 2026-12-08T23:00:01Z | non attribuita |
| CH-153024206765 | chiusura_nuova | 153024206765 | USDJPY | BUY | 0.14 | 160.474 | 160.216 | 160.972 | 160.972 | 39,85 | 2026-12-08T03:44:49Z | 2026-12-09T02:14:40Z | choch_mss |
| CH-153024259708 | chiusura_nuova | 153024259708 | USDJPY | BUY | 0.14 | 160.481 | 160.216 | 160.987 | 160.987 | 40,49 | 2026-12-08T04:01:09Z | 2026-12-09T04:55:07Z | choch_mss |
| CH-153024401317 | chiusura_nuova | 153024401317 | USDJPY | BUY | 0.14 | 160.543 | 160.287 | 161.043 | 161.043 | 40,01 | 2026-12-08T04:38:46Z | 2026-12-09T05:40:47Z | choch_mss |
| CH-153025552942 | chiusura_nuova | 153025552942 | USDJPY | BUY | 0.13 | 160.589 | 160.33 | 161.083 | 161.083 | 36,70 | 2026-12-08T08:56:13Z | 2026-12-09T05:54:01Z | choch_mss |
| CH-153025584297 | chiusura_nuova | 153025584297 | USDJPY | BUY | 0.13 | 160.598 | 160.33 | 161.14 | 161.14 | 40,25 | 2026-12-08T09:02:03Z | 2026-12-09T05:58:25Z | choch_mss |
| CH-153012709387 | chiusura_nuova | 153012709387 | USDJPY | SELL | 0.05 | 160.47 | 161.185 | 159.073 | 161.185 | -20,49 | 2026-12-04T13:39:03Z | 2026-12-09T06:44:59Z | non attribuita |
| AP-153032461579 | apertura_nuova | 153032461579 | XAUUSD | SELL | 0.07 | 3777.96 | 3783.72 | 3766.88 | 3780.21 | -14,50 | 2026-12-09T09:30:04Z | dato non disponibile | premium_discount |
| AP-153032470317 | apertura_nuova | 153032470317 | XAUUSD | SELL | 0.08 | 3779.13 | 3784.49 | 3767.27 | 3779.69 | -4,12 | 2026-12-09T09:31:22Z | dato non disponibile | premium_discount |

## Riquadri di analisi

### CH-153023984999 — XAGUSD — non attribuita — analisi_da_fare=true

Perche' e' andata bene — ticket 153023984999, XAGUSD SELL: da entry 45.889 a chiusura 45.888, P/L netto 0,09 (lordo 0,09, swap 0,00, commissione 0,00) su 0.02 lotti.
Numeri misurati: RR nominale 502, RR realizzato 1, durata 1057 secondi (2026-12-08T02:42:49Z -> 2026-12-08T03:00:26Z).
SL 45.888 / TP 45.387: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 0.50 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.00 (>= 1) e P/L 0,09; mantenere distanza stop 1 point e target 502 point per questo ticket.

### AP-153024073965 — XAUUSD — poc_vah_val — analisi_da_fare=true

Ticket 153024073965, XAUUSD, SELL, 0.02 lotti. | Entry 3782.34 / SL 3792.95 / TP 3776.17, prezzo corrente 3782.67. | Distanze misurate: stop 1061 point, target 617 point; RR nominale 0.582. | P/L non realizzato -0,61; apertura 2026-12-08T03:04:15Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024057735 — XAUUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata in pareggio — ticket 153024057735, XAUUSD BUY: da entry 3780.4 a chiusura 3780.4, P/L netto 0,00 (lordo 0,00, swap 0,00, commissione 0,00) su 0.08 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 412 secondi (2026-12-08T03:00:00Z -> 2026-12-08T03:06:52Z).
SL 3780.4 / TP 3802.3: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 0.50 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### AP-153024105100 — XAGUSD — sweep_liquidita — analisi_da_fare=true

Ticket 153024105100, XAGUSD, SELL, 0.01 lotti. | Entry 45.867 / SL 46.133 / TP 45.305, prezzo corrente 45.895. | Distanze misurate: stop 266 point, target 562 point; RR nominale 2.113. | P/L non realizzato -1,29; apertura 2026-12-08T03:12:47Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024191486 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 153024191486, XAGUSD, BUY, 0.01 lotti. | Entry 46.001 / SL 45.597 / TP 46.791, prezzo corrente 45.989. | Distanze misurate: stop 404 point, target 790 point; RR nominale 1.955. | P/L non realizzato -0,55; apertura 2026-12-08T03:39:43Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024194538 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 153024194538, XAGUSD, BUY, 0.01 lotti. | Entry 46.001 / SL 45.705 / TP 46.599, prezzo corrente 45.983. | Distanze misurate: stop 296 point, target 598 point; RR nominale 2.02. | P/L non realizzato -0,83; apertura 2026-12-08T03:40:35Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024206765 — USDJPY — choch_mss — analisi_da_fare=true

Ticket 153024206765, USDJPY, BUY, 0.14 lotti. | Entry 160.474 / SL 160.216 / TP 160.972, prezzo corrente 160.462. | Distanze misurate: stop 258 point, target 498 point; RR nominale 1.93. | P/L non realizzato -0,96; apertura 2026-12-08T03:44:49Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024234529 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153024234529, XAUUSD, BUY, 0.01 lotti. | Entry 3789.47 / SL 3776.64 / TP 3814.56, prezzo corrente 3789.92. | Distanze misurate: stop 1283 point, target 2509 point; RR nominale 1.956. | P/L non realizzato 0,41; apertura 2026-12-08T03:53:52Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024255898 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 153024255898, XAUUSD, SELL, 0.04 lotti. | Entry 3787.12 / SL 3792.29 / TP 3780.47, prezzo corrente 3787.87. | Distanze misurate: stop 517 point, target 665 point; RR nominale 1.286. | P/L non realizzato -2,76; apertura 2026-12-08T04:00:06Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024259708 — USDJPY — choch_mss — analisi_da_fare=true

Ticket 153024259708, USDJPY, BUY, 0.14 lotti. | Entry 160.481 / SL 160.216 / TP 160.987, prezzo corrente 160.466. | Distanze misurate: stop 265 point, target 506 point; RR nominale 1.909. | P/L non realizzato -1,20; apertura 2026-12-08T04:01:09Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024294843 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153024294843, XAUUSD, SELL, 0.02 lotti. | Entry 3780.03 / SL 3791.25 / TP 3759.06, prezzo corrente 3779.62. | Distanze misurate: stop 1122 point, target 2097 point; RR nominale 1.869. | P/L non realizzato 0,75; apertura 2026-12-08T04:11:12Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024296192 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 153024296192, XAGUSD, SELL, 0.01 lotti. | Entry 45.789 / SL 46.053 / TP 45.279, prezzo corrente 45.797. | Distanze misurate: stop 264 point, target 510 point; RR nominale 1.932. | P/L non realizzato -0,37; apertura 2026-12-08T04:11:35Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024255898 — XAUUSD — premium_discount — analisi_da_fare=true

Perche' e' andata bene — ticket 153024255898, XAUUSD SELL: da entry 3787.12 a chiusura 3780.47, P/L netto 24,47 (lordo 24,47, swap 0,00, commissione 0,00) su 0.04 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 658 secondi (2026-12-08T04:00:06Z -> 2026-12-08T04:11:04Z).
SL 3787.12 / TP 3780.47: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 0.50 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### AP-153024311465 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153024311465, XAUUSD, SELL, 0.01 lotti. | Entry 3776.04 / SL 3791.22 / TP 3746.55, prezzo corrente 3776.66. | Distanze misurate: stop 1518 point, target 2949 point; RR nominale 1.943. | P/L non realizzato -0,57; apertura 2026-12-08T04:15:35Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024234529 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024234529, XAUUSD BUY: da entry 3789.47 a chiusura 3776.64, P/L netto -11,80 (lordo -11,80, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.956, RR realizzato -1, durata 1259 secondi (2026-12-08T03:53:52Z -> 2026-12-08T04:14:51Z).
SL 3776.64 / TP 3814.56: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 6.41 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1283 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153024313802 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 153024313802, XAGUSD, SELL, 0.01 lotti. | Entry 45.701 / SL 46.053 / TP 45.003, prezzo corrente 45.705. | Distanze misurate: stop 352 point, target 698 point; RR nominale 1.983. | P/L non realizzato -0,18; apertura 2026-12-08T04:16:00Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024073965 — XAUUSD — poc_vah_val — analisi_da_fare=true

Perche' e' andata bene — ticket 153024073965, XAUUSD SELL: da entry 3782.34 a chiusura 3776.17, P/L netto 11,35 (lordo 11,35, swap 0,00, commissione 0,00) su 0.02 lotti.
Numeri misurati: RR nominale 0.582, RR realizzato 0.582, durata 4291 secondi (2026-12-08T03:04:15Z -> 2026-12-08T04:15:46Z).
SL 3792.95 / TP 3776.17: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 5.30 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Utile 11,35 ma RR realizzato solo 0.58: il prezzo ha percorso 0.58 volte il rischio iniziale; rivedere la gestione per portare il realizzato verso l'RR nominale 0.58.

### CH-153024194538 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024194538, XAGUSD BUY: da entry 46.001 a chiusura 45.705, P/L netto -13,62 (lordo -13,62, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2.02, RR realizzato -1, durata 2112 secondi (2026-12-08T03:40:35Z -> 2026-12-08T04:15:47Z).
SL 45.705 / TP 46.599: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.48 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (296 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153024335320 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153024335320, XAUUSD, SELL, 0.01 lotti. | Entry 3774 / SL 3791.21 / TP 3739.1, prezzo corrente 3773.91. | Distanze misurate: stop 1721 point, target 3490 point; RR nominale 2.028. | P/L non realizzato 0,08; apertura 2026-12-08T04:22:43Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024401317 — USDJPY — choch_mss — analisi_da_fare=true

Ticket 153024401317, USDJPY, BUY, 0.14 lotti. | Entry 160.543 / SL 160.287 / TP 161.043, prezzo corrente 160.534. | Distanze misurate: stop 256 point, target 500 point; RR nominale 1.953. | P/L non realizzato -0,72; apertura 2026-12-08T04:38:46Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024424418 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 153024424418, XAUUSD, BUY, 0.05 lotti. | Entry 3773.2 / SL 3768.89 / TP 3780.51, prezzo corrente 3771.97. | Distanze misurate: stop 431 point, target 731 point; RR nominale 1.696. | P/L non realizzato -5,66; apertura 2026-12-08T04:45:07Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024449435 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153024449435, XAUUSD, SELL, 0.01 lotti. | Entry 3767.3 / SL 3784.47 / TP 3733.5, prezzo corrente 3767.2. | Distanze misurate: stop 1717 point, target 3380 point; RR nominale 1.969. | P/L non realizzato 0,09; apertura 2026-12-08T04:50:14Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024424418 — XAUUSD — premium_discount — analisi_da_fare=true

Perche' e' andata male — ticket 153024424418, XAUUSD BUY: da entry 3773.2 a chiusura 3768.89, P/L netto -19,84 (lordo -19,84, swap 0,00, commissione 0,00) su 0.05 lotti.
Numeri misurati: RR nominale 1.696, RR realizzato -1, durata 293 secondi (2026-12-08T04:45:07Z -> 2026-12-08T04:50:00Z).
SL 3768.89 / TP 3780.51: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.15 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (431 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024057629 — XAUUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata male — ticket 153024057629, XAUUSD BUY: da entry 3780.48 a chiusura 3768.32, P/L netto -11,20 (lordo -11,20, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.25, RR realizzato -1, durata 6603 secondi (2026-12-08T02:59:59Z -> 2026-12-08T04:50:02Z).
SL 3768.32 / TP 3795.68: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 6.08 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1216 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153024498423 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 153024498423, XAGUSD, BUY, 0.01 lotti. | Entry 45.917 / SL 45.599 / TP 46.487, prezzo corrente 45.959. | Distanze misurate: stop 318 point, target 570 point; RR nominale 1.792. | P/L non realizzato 1,93; apertura 2026-12-08T05:02:02Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024057639 — XAUUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata bene — ticket 153024057639, XAUUSD SELL: da entry 3780.29 a chiusura 3778.92, P/L netto 2,52 (lordo 2,52, swap 0,00, commissione 0,00) su 0.02 lotti.
Numeri misurati: RR nominale 22.879, RR realizzato 1.181, durata 7334 secondi (2026-12-08T03:00:00Z -> 2026-12-08T05:02:14Z).
SL 3779.13 / TP 3753.75: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 0.58 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.18 (>= 1) e P/L 2,52; mantenere distanza stop 116 point e target 2654 point per questo ticket.

### CH-153024294843 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata bene — ticket 153024294843, XAUUSD SELL: da entry 3780.03 a chiusura 3778.92, P/L netto 2,04 (lordo 2,04, swap 0,00, commissione 0,00) su 0.02 lotti.
Numeri misurati: RR nominale 23.3, RR realizzato 1.233, durata 3062 secondi (2026-12-08T04:11:12Z -> 2026-12-08T05:02:14Z).
SL 3779.13 / TP 3759.06: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 0.50 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.23 (>= 1) e P/L 2,04; mantenere distanza stop 90 point e target 2097 point per questo ticket.

### AP-153024534133 — XAGUSD — non attribuita — analisi_da_fare=true

Ticket 153024534133, XAGUSD, SELL, 0.01 lotti. | Entry 45.819 / SL 46.079 / TP 45.299, prezzo corrente 45.827. | Distanze misurate: stop 260 point, target 520 point; RR nominale 2. | P/L non realizzato -0,37; apertura 2026-12-08T05:09:40Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024534142 — XAGUSD — rejection_wick — analisi_da_fare=true

Ticket 153024534142, XAGUSD, SELL, 0.01 lotti. | Entry 45.819 / SL 46.079 / TP 45.299, prezzo corrente 45.825. | Distanze misurate: stop 260 point, target 520 point; RR nominale 2. | P/L non realizzato -0,28; apertura 2026-12-08T05:09:41Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024572754 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 153024572754, XAUUSD, BUY, 0.04 lotti. | Entry 3770.4 / SL 3764.55 / TP 3778.33, prezzo corrente 3770.09. | Distanze misurate: stop 585 point, target 793 point; RR nominale 1.356. | P/L non realizzato -1,14; apertura 2026-12-08T05:19:31Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024609438 — XAUUSD — rejection_wick — analisi_da_fare=true

Ticket 153024609438, XAUUSD, SELL, 0.02 lotti. | Entry 3775.36 / SL 3783.51 / TP 3758.19, prezzo corrente 3777.14. | Distanze misurate: stop 815 point, target 1717 point; RR nominale 2.107. | P/L non realizzato -3,28; apertura 2026-12-08T05:30:28Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024572754 — XAUUSD — premium_discount — analisi_da_fare=true

Perche' e' andata bene — ticket 153024572754, XAUUSD BUY: da entry 3770.4 a chiusura 3778.33, P/L netto 29,19 (lordo 29,19, swap 0,00, commissione 0,00) su 0.04 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 946 secondi (2026-12-08T05:19:31Z -> 2026-12-08T05:35:17Z).
SL 3770.4 / TP 3778.33: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 0.50 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### AP-153024685247 — XAUUSD — rejection_wick — analisi_da_fare=true

Ticket 153024685247, XAUUSD, SELL, 0.05 lotti. | Entry 3779.18 / SL 3783.32 / TP 3770.51, prezzo corrente 3779.03. | Distanze misurate: stop 414 point, target 867 point; RR nominale 2.094. | P/L non realizzato 0,69; apertura 2026-12-08T05:46:48Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024685247 — XAUUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata male — ticket 153024685247, XAUUSD SELL: da entry 3779.18 a chiusura 3783.32, P/L netto -19,05 (lordo -19,05, swap 0,00, commissione 0,00) su 0.05 lotti.
Numeri misurati: RR nominale 2.094, RR realizzato -1, durata 202 secondi (2026-12-08T05:46:48Z -> 2026-12-08T05:50:10Z).
SL 3783.32 / TP 3770.51: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.07 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (414 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024609438 — XAUUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata male — ticket 153024609438, XAUUSD SELL: da entry 3775.36 a chiusura 3783.51, P/L netto -15,00 (lordo -15,00, swap 0,00, commissione 0,00) su 0.02 lotti.
Numeri misurati: RR nominale 2.107, RR realizzato -1, durata 1183 secondi (2026-12-08T05:30:28Z -> 2026-12-08T05:50:11Z).
SL 3783.51 / TP 3758.19: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 4.08 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (815 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153024704643 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153024704643, XAUUSD, BUY, 0.01 lotti. | Entry 3784.7 / SL 3768.01 / TP 3816.01, prezzo corrente 3784.27. | Distanze misurate: stop 1669 point, target 3131 point; RR nominale 1.876. | P/L non realizzato -0,40; apertura 2026-12-08T05:50:52Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024707294 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 153024707294, XAGUSD, BUY, 0.01 lotti. | Entry 45.991 / SL 45.589 / TP 46.945, prezzo corrente 45.989. | Distanze misurate: stop 402 point, target 954 point; RR nominale 2.373. | P/L non realizzato -0,09; apertura 2026-12-08T05:51:09Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024707303 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 153024707303, XAGUSD, BUY, 0.01 lotti. | Entry 45.991 / SL 45.693 / TP 46.737, prezzo corrente 45.989. | Distanze misurate: stop 298 point, target 746 point; RR nominale 2.503. | P/L non realizzato -0,09; apertura 2026-12-08T05:51:10Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024449435 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024449435, XAUUSD SELL: da entry 3767.3 a chiusura 3784.47, P/L netto -15,80 (lordo -15,80, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.969, RR realizzato -1, durata 3632 secondi (2026-12-08T04:50:14Z -> 2026-12-08T05:50:46Z).
SL 3784.47 / TP 3733.5: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 8.58 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1717 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024296192 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024296192, XAGUSD SELL: da entry 45.789 a chiusura 46.053, P/L netto -12,15 (lordo -12,15, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.932, RR realizzato -1, durata 5969 secondi (2026-12-08T04:11:35Z -> 2026-12-08T05:51:04Z).
SL 46.053 / TP 45.279: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.32 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (264 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024313802 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024313802, XAGUSD SELL: da entry 45.701 a chiusura 46.053, P/L netto -16,20 (lordo -16,20, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.983, RR realizzato -1, durata 5704 secondi (2026-12-08T04:16:00Z -> 2026-12-08T05:51:04Z).
SL 46.053 / TP 45.003: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.76 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (352 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153024738590 — USDJPY — choch_mss — analisi_da_fare=true

Ticket 153024738590, USDJPY, BUY, 0.13 lotti. | Entry 160.635 / SL 160.364 / TP 161.165, prezzo corrente 160.623. | Distanze misurate: stop 271 point, target 530 point; RR nominale 1.956. | P/L non realizzato -0,89; apertura 2026-12-08T05:57:51Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024847316 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153024847316, XAUUSD, BUY, 0.01 lotti. | Entry 3786.19 / SL 3772.86 / TP 3811.86, prezzo corrente 3785.05. | Distanze misurate: stop 1333 point, target 2567 point; RR nominale 1.926. | P/L non realizzato -1,05; apertura 2026-12-08T06:24:47Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024852738 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153024852738, XAUUSD, BUY, 0.01 lotti. | Entry 3786.64 / SL 3772.93 / TP 3813.28, prezzo corrente 3785.44. | Distanze misurate: stop 1371 point, target 2664 point; RR nominale 1.943. | P/L non realizzato -1,10; apertura 2026-12-08T06:25:45Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153024936890 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 153024936890, XAUUSD, SELL, 0.05 lotti. | Entry 3784.28 / SL 3788.69 / TP 3778.14, prezzo corrente 3784.54. | Distanze misurate: stop 441 point, target 614 point; RR nominale 1.392. | P/L non realizzato -1,20; apertura 2026-12-08T06:48:27Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024936890 — XAUUSD — premium_discount — analisi_da_fare=true

Perche' e' andata male — ticket 153024936890, XAUUSD SELL: da entry 3784.28 a chiusura 3788.69, P/L netto -20,28 (lordo -20,28, swap 0,00, commissione 0,00) su 0.05 lotti.
Numeri misurati: RR nominale 1.392, RR realizzato -1, durata 488 secondi (2026-12-08T06:48:27Z -> 2026-12-08T06:56:35Z).
SL 3788.69 / TP 3778.14: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.20 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (441 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153025003950 — USDJPY — choch_mss — analisi_da_fare=true

Ticket 153025003950, USDJPY, SELL, 0.14 lotti. | Entry 160.416 / SL 160.662 / TP 159.906, prezzo corrente 160.417. | Distanze misurate: stop 246 point, target 510 point; RR nominale 2.073. | P/L non realizzato -0,08; apertura 2026-12-08T07:04:06Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153025105992 — USDJPY — choch_mss — analisi_da_fare=true

Ticket 153025105992, USDJPY, SELL, 0.12 lotti. | Entry 160.386 / SL 160.662 / TP 159.831, prezzo corrente 160.402. | Distanze misurate: stop 276 point, target 555 point; RR nominale 2.011. | P/L non realizzato -1,10; apertura 2026-12-08T07:27:00Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024738590 — USDJPY — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024738590, USDJPY BUY: da entry 160.635 a chiusura 160.364, P/L netto -20,20 (lordo -20,20, swap 0,00, commissione 0,00) su 0.13 lotti.
Numeri misurati: RR nominale 1.956, RR realizzato -1, durata 5458 secondi (2026-12-08T05:57:51Z -> 2026-12-08T07:28:49Z).
SL 160.364 / TP 161.165: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.35 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (271 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153025147271 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153025147271, XAUUSD, SELL, 0.02 lotti. | Entry 3780.95 / SL 3791.42 / TP 3760.55, prezzo corrente 3781.17. | Distanze misurate: stop 1047 point, target 2040 point; RR nominale 1.948. | P/L non realizzato -0,40; apertura 2026-12-08T07:35:26Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153025197252 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 153025197252, XAGUSD, SELL, 0.01 lotti. | Entry 45.683 / SL 45.973 / TP 45.145, prezzo corrente 45.703. | Distanze misurate: stop 290 point, target 538 point; RR nominale 1.855. | P/L non realizzato -0,92; apertura 2026-12-08T07:44:56Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024707303 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024707303, XAGUSD BUY: da entry 45.991 a chiusura 45.693, P/L netto -13,71 (lordo -13,71, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2.503, RR realizzato -1, durata 6823 secondi (2026-12-08T05:51:10Z -> 2026-12-08T07:44:53Z).
SL 45.693 / TP 46.737: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.49 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (298 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153025514358 — EURUSD — choch_mss — analisi_da_fare=true

Ticket 153025514358, EURUSD, SELL, 0.09 lotti. | Entry 1.08555 / SL 1.088 / TP 1.08047, prezzo corrente 1.08553. | Distanze misurate: stop 245 point, target 508 point; RR nominale 2.073. | P/L non realizzato 0,17; apertura 2026-12-08T08:48:22Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153025546784 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153025546784, XAUUSD, SELL, 0.01 lotti. | Entry 3772.95 / SL 3792.14 / TP 3734.36, prezzo corrente 3774.26. | Distanze misurate: stop 1919 point, target 3859 point; RR nominale 2.011. | P/L non realizzato -1,21; apertura 2026-12-08T08:55:14Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153025546787 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 153025546787, XAUUSD, SELL, 0.01 lotti. | Entry 3772.87 / SL 3785.19 / TP 3748.26, prezzo corrente 3774.26. | Distanze misurate: stop 1232 point, target 2461 point; RR nominale 1.998. | P/L non realizzato -1,28; apertura 2026-12-08T08:55:15Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-153024852738 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024852738, XAUUSD BUY: da entry 3786.64 a chiusura 3772.93, P/L netto -12,63 (lordo -12,63, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.943, RR realizzato -1, durata 8963 secondi (2026-12-08T06:25:45Z -> 2026-12-08T08:55:08Z).
SL 3772.93 / TP 3813.28: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 6.86 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1371 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024847316 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024847316, XAUUSD BUY: da entry 3786.19 a chiusura 3772.86, P/L netto -12,28 (lordo -12,28, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.926, RR realizzato -1, durata 9023 secondi (2026-12-08T06:24:47Z -> 2026-12-08T08:55:10Z).
SL 3772.86 / TP 3811.86: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 6.66 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1333 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153025552942 — USDJPY — choch_mss — analisi_da_fare=true

Ticket 153025552942, USDJPY, BUY, 0.13 lotti. | Entry 160.589 / SL 160.33 / TP 161.083, prezzo corrente 160.581. | Distanze misurate: stop 259 point, target 494 point; RR nominale 1.907. | P/L non realizzato -0,60; apertura 2026-12-08T08:56:13Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153025584297 — USDJPY — choch_mss — analisi_da_fare=true

Ticket 153025584297, USDJPY, BUY, 0.13 lotti. | Entry 160.598 / SL 160.33 / TP 161.14, prezzo corrente 160.594. | Distanze misurate: stop 268 point, target 542 point; RR nominale 2.022. | P/L non realizzato -0,30; apertura 2026-12-08T09:02:03Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-593735326 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 593735326, XAUUSD SELL: da entry 3601.14 a chiusura 3609.07, P/L netto -7,32 (lordo -7,28, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 39 secondi (2026-11-27T02:04:53Z -> 2026-11-27T02:05:32Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-593735328 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 593735328, XAUUSD SELL: da entry 3600.49 a chiusura 3609.07, P/L netto -7,91 (lordo -7,87, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 39 secondi (2026-11-27T02:04:53Z -> 2026-11-27T02:05:32Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-593735329 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 593735329, XAUUSD SELL: da entry 3600.79 a chiusura 3609.03, P/L netto -7,60 (lordo -7,56, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 38 secondi (2026-11-27T02:04:54Z -> 2026-11-27T02:05:32Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-593735330 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 593735330, XAUUSD SELL: da entry 3600.83 a chiusura 3609.07, P/L netto -7,60 (lordo -7,56, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 38 secondi (2026-11-27T02:04:54Z -> 2026-11-27T02:05:32Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-593735331 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 593735331, XAUUSD SELL: da entry 3600.73 a chiusura 3609.03, P/L netto -7,65 (lordo -7,61, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 37 secondi (2026-11-27T02:04:55Z -> 2026-11-27T02:05:32Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-593735332 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 593735332, XAUUSD SELL: da entry 3600.64 a chiusura 3609.03, P/L netto -7,73 (lordo -7,69, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 37 secondi (2026-11-27T02:04:55Z -> 2026-11-27T02:05:32Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-593735334 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 593735334, XAUUSD SELL: da entry 3600.6 a chiusura 3609.07, P/L netto -7,81 (lordo -7,77, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 36 secondi (2026-11-27T02:04:56Z -> 2026-11-27T02:05:32Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-593745432 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata bene — ticket 593745432, XAUUSD BUY: da entry 3611.98 a chiusura 3615.04, P/L netto 5,44 (lordo 5,54, swap 0,00, commissione -0,10) su 0.02 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 30 secondi (2026-11-27T02:21:11Z -> 2026-11-27T02:21:41Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-593778925 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata bene — ticket 593778925, XAUUSD SELL: da entry 3630.58 a chiusura 3627.59, P/L netto 7,97 (lordo 8,11, swap 0,00, commissione -0,14) su 0.03 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 452 secondi (2026-11-27T03:07:40Z -> 2026-11-27T03:15:12Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### CH-594066947 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata bene — ticket 594066947, XAUUSD SELL: da entry 3667.29 a chiusura 3665.8, P/L netto 3,91 (lordo 4,05, swap 0,00, commissione -0,14) su 0.03 lotti.
Numeri misurati: RR nominale dato non disponibile, RR realizzato dato non disponibile, durata 152 secondi (2026-11-27T12:45:45Z -> 2026-11-27T12:48:17Z).
SL dato non disponibile / TP dato non disponibile: SL dato non disponibile; TP dato non disponibile. stop e target non presenti nello snapshot dell'apertura
Cosa correggere — dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione.

### AP-600496322 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 600496322, XAUUSD, SELL, 0.01 lotti. | Entry 3757.83 / SL 3788.78 / TP 3695.66, prezzo corrente 3758.45. | Distanze misurate: stop 3095 point, target 6217 point; RR nominale 2.009. | P/L non realizzato -0,57; apertura 2026-12-08T13:30:39Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600498125 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 600498125, XAGUSD, SELL, 0.01 lotti. | Entry 45.03 / SL 45.775 / TP 43.537, prezzo corrente 45.064. | Distanze misurate: stop 745 point, target 1493 point; RR nominale 2.004. | P/L non realizzato -1,57; apertura 2026-12-08T13:32:27Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600503542 — XAGUSD — sweep_liquidita — analisi_da_fare=true

Ticket 600503542, XAGUSD, BUY, 0.04 lotti. | Entry 45.225 / SL 44.908 / TP 45.733, prezzo corrente 45.17. | Distanze misurate: stop 317 point, target 508 point; RR nominale 1.603. | P/L non realizzato -10,14; apertura 2026-12-08T13:38:30Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600511997 — XAUUSD — rejection_wick — analisi_da_fare=true

Ticket 600511997, XAUUSD, BUY, 0.11 lotti. | Entry 3766.09 / SL 3761.18 / TP 3775.55, prezzo corrente 3764.97. | Distanze misurate: stop 491 point, target 946 point; RR nominale 1.927. | P/L non realizzato -11,35; apertura 2026-12-08T13:50:10Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600521564 — XAUUSD — sweep_liquidita — analisi_da_fare=true

Ticket 600521564, XAUUSD, BUY, 0.04 lotti. | Entry 3768.09 / SL 3756.11 / TP 3768.92, prezzo corrente 3767.23. | Distanze misurate: stop 1198 point, target 83 point; RR nominale 0.069. | P/L non realizzato -3,17; apertura 2026-12-08T14:00:27Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-600521564 — XAUUSD — sweep_liquidita — analisi_da_fare=true

Perche' e' andata bene — ticket 600521564, XAUUSD BUY: da entry 3768.09 a chiusura 3769, P/L netto 3,13 (lordo 3,33, swap 0,00, commissione -0,20) su 0.04 lotti.
Numeri misurati: RR nominale 0.069, RR realizzato 0.076, durata 31 secondi (2026-12-08T14:00:27Z -> 2026-12-08T14:00:58Z).
SL 3756.11 / TP 3768.92: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 5.99 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Utile 3,13 ma RR realizzato solo 0.08: il prezzo ha percorso 0.08 volte il rischio iniziale; rivedere la gestione per portare il realizzato verso l'RR nominale 0.07.

### AP-600524664 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 600524664, XAUUSD, BUY, 0.02 lotti. | Entry 3775.76 / SL 3755.86 / TP 3810.55, prezzo corrente 3773.51. | Distanze misurate: stop 1990 point, target 3479 point; RR nominale 1.748. | P/L non realizzato -4,15; apertura 2026-12-08T14:03:07Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-600511997 — XAUUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata bene — ticket 600511997, XAUUSD BUY: da entry 3766.09 a chiusura 3775.63, P/L netto 95,46 (lordo 96,00, swap 0,00, commissione -0,54) su 0.11 lotti.
Numeri misurati: RR nominale 1.927, RR realizzato 1.943, durata 779 secondi (2026-12-08T13:50:10Z -> 2026-12-08T14:03:09Z).
SL 3761.18 / TP 3775.55: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.46 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.94 (>= 1) e P/L 95,46; mantenere distanza stop 491 point e target 946 point per questo ticket.

### AP-600532253 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 600532253, XAUUSD, SELL, 0.12 lotti. | Entry 3774.39 / SL 3778.44 / TP 3766.91, prezzo corrente 3775.14. | Distanze misurate: stop 405 point, target 748 point; RR nominale 1.847. | P/L non realizzato -8,29; apertura 2026-12-08T14:15:05Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600533305 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 600533305, XAUUSD, BUY, 0.02 lotti. | Entry 3776.54 / SL 3755.88 / TP 3816.33, prezzo corrente 3776.84. | Distanze misurate: stop 2066 point, target 3979 point; RR nominale 1.926. | P/L non realizzato 0,55; apertura 2026-12-08T14:15:54Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600534460 — EURUSD — choch_mss — analisi_da_fare=true

Ticket 600534460, EURUSD, BUY, 0.21 lotti. | Entry 1.08578 / SL 1.08326 / TP 1.09088, prezzo corrente 1.08577. | Distanze misurate: stop 252 point, target 510 point; RR nominale 2.024. | P/L non realizzato -0,19; apertura 2026-12-08T14:16:36Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-600532253 — XAUUSD — premium_discount — analisi_da_fare=true

Perche' e' andata male — ticket 600532253, XAUUSD SELL: da entry 3774.39 a chiusura 3778.64, P/L netto -47,88 (lordo -47,30, swap 0,00, commissione -0,58) su 0.12 lotti.
Numeri misurati: RR nominale 1.847, RR realizzato -1.049, durata 99 secondi (2026-12-08T14:15:05Z -> 2026-12-08T14:16:44Z).
SL 3778.44 / TP 3766.91: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.03 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.05 volte il rischio iniziale in direzione avversa (405 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-600540885 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 600540885, XAUUSD, BUY, 0.02 lotti. | Entry 3779.56 / SL 3761.65 / TP 3816.94, prezzo corrente 3779.86. | Distanze misurate: stop 1791 point, target 3738 point; RR nominale 2.087. | P/L non realizzato 0,55; apertura 2026-12-08T14:25:16Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600544907 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 600544907, XAGUSD, BUY, 0.03 lotti. | Entry 45.333 / SL 44.99 / TP 45.926, prezzo corrente 45.293. | Distanze misurate: stop 343 point, target 593 point; RR nominale 1.729. | P/L non realizzato -5,52; apertura 2026-12-08T14:28:40Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600547619 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 600547619, XAUUSD, BUY, 0.01 lotti. | Entry 3786.1 / SL 3755.32 / TP 3842.98, prezzo corrente 3783.1. | Distanze misurate: stop 3078 point, target 5688 point; RR nominale 1.848. | P/L non realizzato -2,76; apertura 2026-12-08T14:30:06Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600550222 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 600550222, XAGUSD, BUY, 0.03 lotti. | Entry 45.394 / SL 44.99 / TP 46.04, prezzo corrente 45.314. | Distanze misurate: stop 404 point, target 646 point; RR nominale 1.599. | P/L non realizzato -11,05; apertura 2026-12-08T14:31:22Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600556699 — GBPUSD — choch_mss — analisi_da_fare=true

Ticket 600556699, GBPUSD, BUY, 0.17 lotti. | Entry 1.30021 / SL 1.29765 / TP 1.30518, prezzo corrente 1.30013. | Distanze misurate: stop 256 point, target 497 point; RR nominale 1.941. | P/L non realizzato -1,25; apertura 2026-12-08T14:34:32Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-600496322 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600496322, XAUUSD SELL: da entry 3757.83 a chiusura 3789.01, P/L netto -28,94 (lordo -28,90, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale 2.009, RR realizzato -1.007, durata 3830 secondi (2026-12-08T13:30:39Z -> 2026-12-08T14:34:29Z).
SL 3788.78 / TP 3695.66: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 15.48 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.01 volte il rischio iniziale in direzione avversa (3095 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-600559798 — XAUUSD — choch_mss — analisi_da_fare=true

Ticket 600559798, XAUUSD, BUY, 0.01 lotti. | Entry 3791.75 / SL 3763.68 / TP 3839.61, prezzo corrente 3799.98. | Distanze misurate: stop 2807 point, target 4786 point; RR nominale 1.705. | P/L non realizzato 7,57; apertura 2026-12-08T14:36:02Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600560164 — XAGUSD — choch_mss — analisi_da_fare=true

Ticket 600560164, XAGUSD, BUY, 0.02 lotti. | Entry 45.524 / SL 45.023 / TP 46.427, prezzo corrente 45.647. | Distanze misurate: stop 501 point, target 903 point; RR nominale 1.802. | P/L non realizzato 11,32; apertura 2026-12-08T14:36:09Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600565892 — EURUSD — choch_mss — analisi_da_fare=true

Ticket 600565892, EURUSD, BUY, 0.16 lotti. | Entry 1.0867 / SL 1.08326 / TP 1.09343, prezzo corrente 1.08675. | Distanze misurate: stop 344 point, target 673 point; RR nominale 1.956. | P/L non realizzato 0,74; apertura 2026-12-08T14:37:18Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600567489 — XAGUSD — sweep_liquidita — analisi_da_fare=true

Ticket 600567489, XAGUSD, SELL, 0.04 lotti. | Entry 45.491 / SL 45.739 / TP 44.977, prezzo corrente 45.495. | Distanze misurate: stop 248 point, target 514 point; RR nominale 2.073. | P/L non realizzato -0,74; apertura 2026-12-08T14:38:15Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600577642 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 600577642, XAUUSD, BUY, 0.07 lotti. | Entry 3779.85 / SL 3772.24 / TP 3787.34, prezzo corrente 3779.4. | Distanze misurate: stop 761 point, target 749 point; RR nominale 0.984. | P/L non realizzato -2,90; apertura 2026-12-08T14:45:09Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600580505 — XAGUSD — rejection_wick — analisi_da_fare=true

Ticket 600580505, XAGUSD, SELL, 0.02 lotti. | Entry 45.279 / SL 45.729 / TP 44.394, prezzo corrente 45.302. | Distanze misurate: stop 450 point, target 885 point; RR nominale 1.967. | P/L non realizzato -2,12; apertura 2026-12-08T14:47:14Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600583276 — XAGUSD — rejection_wick — analisi_da_fare=true

Ticket 600583276, XAGUSD, SELL, 0.01 lotti. | Entry 45.163 / SL 45.729 / TP 44.076, prezzo corrente 45.185. | Distanze misurate: stop 566 point, target 1087 point; RR nominale 1.92. | P/L non realizzato -1,01; apertura 2026-12-08T14:49:01Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-600577642 — XAUUSD — premium_discount — analisi_da_fare=true

Perche' e' andata male — ticket 600577642, XAUUSD BUY: da entry 3779.85 a chiusura 3772.03, P/L netto -51,11 (lordo -50,77, swap 0,00, commissione -0,34) su 0.07 lotti.
Numeri misurati: RR nominale 0.984, RR realizzato -1.028, durata 234 secondi (2026-12-08T14:45:09Z -> 2026-12-08T14:49:03Z).
SL 3772.24 / TP 3787.34: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 3.81 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.03 volte il rischio iniziale in direzione avversa (761 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-600588637 — XAGUSD — rejection_wick — analisi_da_fare=true

Ticket 600588637, XAGUSD, BUY, 0.03 lotti. | Entry 45.401 / SL 45.072 / TP 45.954, prezzo corrente 45.417. | Distanze misurate: stop 329 point, target 553 point; RR nominale 1.681. | P/L non realizzato 2,21; apertura 2026-12-08T14:52:05Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-600603890 — XAUUSD — rejection_wick — analisi_da_fare=true

Ticket 600603890, XAUUSD, SELL, 0.13 lotti. | Entry 3785.61 / SL 3790.24 / TP 3777.34, prezzo corrente 3786.59. | Distanze misurate: stop 463 point, target 827 point; RR nominale 1.786. | P/L non realizzato -11,74; apertura 2026-12-08T15:02:10Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-600603890 — XAUUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata male — ticket 600603890, XAUUSD SELL: da entry 3785.61 a chiusura 3790.24, P/L netto -56,51 (lordo -55,87, swap 0,00, commissione -0,64) su 0.13 lotti.
Numeri misurati: RR nominale 1.786, RR realizzato -1, durata 123 secondi (2026-12-08T15:02:10Z -> 2026-12-08T15:04:13Z).
SL 3790.24 / TP 3777.34: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.31 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (463 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-600626754 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 600626754, XAUUSD, BUY, 0.1 lotti. | Entry 3776.57 / SL 3771.69 / TP 3782.29, prezzo corrente 3775.54. | Distanze misurate: stop 488 point, target 572 point; RR nominale 1.172. | P/L non realizzato -9,49; apertura 2026-12-08T15:23:23Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### CH-600588637 — XAGUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata male — ticket 600588637, XAGUSD BUY: da entry 45.401 a chiusura 45.069, P/L netto -46,31 (lordo -46,23, swap 0,00, commissione -0,08) su 0.03 lotti.
Numeri misurati: RR nominale 1.681, RR realizzato -1.009, durata 1907 secondi (2026-12-08T14:52:05Z -> 2026-12-08T15:23:52Z).
SL 45.072 / TP 45.954: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.65 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.01 volte il rischio iniziale in direzione avversa (329 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-600560164 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600560164, XAGUSD BUY: da entry 45.524 a chiusura 45.027, P/L netto -46,20 (lordo -46,14, swap 0,00, commissione -0,06) su 0.02 lotti.
Numeri misurati: RR nominale 1.802, RR realizzato -0.992, durata 3046 secondi (2026-12-08T14:36:09Z -> 2026-12-08T15:26:55Z).
SL 45.023 / TP 46.427: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.50 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Perdita -46,20 con RR realizzato -0.99 e stop a 501 point: la chiusura e' avvenuta prima del target (903 point); verificare perche' il movimento si e' fermato a 45.027.

### CH-600544907 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600544907, XAGUSD BUY: da entry 45.333 a chiusura 44.991, P/L netto -47,70 (lordo -47,62, swap 0,00, commissione -0,08) su 0.03 lotti.
Numeri misurati: RR nominale 1.729, RR realizzato -0.997, durata 3542 secondi (2026-12-08T14:28:40Z -> 2026-12-08T15:27:42Z).
SL 44.99 / TP 45.926: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.71 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Perdita -47,70 con RR realizzato -1.00 e stop a 343 point: la chiusura e' avvenuta prima del target (593 point); verificare perche' il movimento si e' fermato a 44.991.

### CH-600550222 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600550222, XAGUSD BUY: da entry 45.394 a chiusura 44.991, P/L netto -56,20 (lordo -56,12, swap 0,00, commissione -0,08) su 0.03 lotti.
Numeri misurati: RR nominale 1.599, RR realizzato -0.998, durata 3380 secondi (2026-12-08T14:31:22Z -> 2026-12-08T15:27:42Z).
SL 44.99 / TP 46.04: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.02 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Perdita -56,20 con RR realizzato -1.00 e stop a 404 point: la chiusura e' avvenuta prima del target (646 point); verificare perche' il movimento si e' fermato a 44.991.

### CH-600626754 — XAUUSD — premium_discount — analisi_da_fare=true

Perche' e' andata male — ticket 600626754, XAUUSD BUY: da entry 3776.57 a chiusura 3771.63, P/L netto -46,34 (lordo -45,86, swap 0,00, commissione -0,48) su 0.1 lotti.
Numeri misurati: RR nominale 1.172, RR realizzato -1.012, durata 555 secondi (2026-12-08T15:23:23Z -> 2026-12-08T15:32:38Z).
SL 3771.69 / TP 3782.29: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.44 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.01 volte il rischio iniziale in direzione avversa (488 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-600567489 — XAGUSD — sweep_liquidita — analisi_da_fare=true

Perche' e' andata bene — ticket 600567489, XAGUSD SELL: da entry 45.491 a chiusura 44.961, P/L netto 96,94 (lordo 97,06, swap 0,00, commissione -0,12) su 0.04 lotti.
Numeri misurati: RR nominale 2.073, RR realizzato 2.137, durata 3486 secondi (2026-12-08T14:38:15Z -> 2026-12-08T15:36:21Z).
SL 45.739 / TP 44.977: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.24 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 2.14 (>= 1) e P/L 96,94; mantenere distanza stop 248 point e target 514 point per questo ticket.

### CH-600559798 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600559798, XAUUSD BUY: da entry 3791.75 a chiusura 3763.56, P/L netto -26,17 (lordo -26,13, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale 1.705, RR realizzato -1.004, durata 19052 secondi (2026-12-08T14:36:02Z -> 2026-12-08T19:53:34Z).
SL 3763.68 / TP 3839.61: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 14.04 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (2807 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-600540885 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600540885, XAUUSD BUY: da entry 3779.56 a chiusura 3761.62, P/L netto -33,36 (lordo -33,26, swap 0,00, commissione -0,10) su 0.02 lotti.
Numeri misurati: RR nominale 2.087, RR realizzato -1.002, durata 20043 secondi (2026-12-08T14:25:16Z -> 2026-12-08T19:59:19Z).
SL 3761.65 / TP 3816.94: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 8.95 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1791 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-600524664 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600524664, XAUUSD BUY: da entry 3775.76 a chiusura 3755.84, P/L netto -37,04 (lordo -36,94, swap 0,00, commissione -0,10) su 0.02 lotti.
Numeri misurati: RR nominale 1.748, RR realizzato -1.001, durata 26218 secondi (2026-12-08T14:03:07Z -> 2026-12-08T21:20:05Z).
SL 3755.86 / TP 3810.55: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 9.95 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1990 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-600533305 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600533305, XAUUSD BUY: da entry 3776.54 a chiusura 3755.84, P/L netto -38,48 (lordo -38,38, swap 0,00, commissione -0,10) su 0.02 lotti.
Numeri misurati: RR nominale 1.926, RR realizzato -1.002, durata 25451 secondi (2026-12-08T14:15:54Z -> 2026-12-08T21:20:05Z).
SL 3755.88 / TP 3816.33: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 10.33 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (2066 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-600547619 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 600547619, XAUUSD BUY: da entry 3786.1 a chiusura 3755.22, P/L netto -28,66 (lordo -28,62, swap 0,00, commissione -0,04) su 0.01 lotti.
Numeri misurati: RR nominale 1.848, RR realizzato -1.003, durata 25509 secondi (2026-12-08T14:30:06Z -> 2026-12-08T21:35:15Z).
SL 3755.32 / TP 3842.98: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 15.39 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (3078 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-600503542 — XAGUSD — sweep_liquidita — analisi_da_fare=true

Perche' e' andata male — ticket 600503542, XAGUSD BUY: da entry 45.225 a chiusura 44.906, P/L netto -61,40 (lordo -59,14, swap -2,14, commissione -0,12) su 0.04 lotti.
Numeri misurati: RR nominale 1.603, RR realizzato -1.006, durata 34552 secondi (2026-12-08T13:38:30Z -> 2026-12-08T23:14:22Z).
SL 44.908 / TP 45.733: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.59 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.01 volte il rischio iniziale in direzione avversa (317 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-600580505 — XAGUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata bene — ticket 600580505, XAGUSD SELL: da entry 45.279 a chiusura 44.35, P/L netto 84,61 (lordo 84,94, swap -0,27, commissione -0,06) su 0.02 lotti.
Numeri misurati: RR nominale 1.967, RR realizzato 2.064, durata 37241 secondi (2026-12-08T14:47:14Z -> 2026-12-09T01:07:55Z).
SL 45.729 / TP 44.394: SL no (chiusura intermedia: percorso intrabar non disponibile); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.25 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 2.06 (>= 1) e P/L 84,61; mantenere distanza stop 450 point e target 885 point per questo ticket.

### CH-153025546787 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153025546787, XAUUSD SELL: da entry 3772.87 a chiusura 3785.19, P/L netto -11,35 (lordo -11,35, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.998, RR realizzato -1, durata 5689 secondi (2026-12-08T08:55:15Z -> 2026-12-08T10:30:04Z).
SL 3785.19 / TP 3748.26: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 6.16 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1232 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024498423 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024498423, XAGUSD BUY: da entry 45.917 a chiusura 45.599, P/L netto -14,65 (lordo -14,65, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.792, RR realizzato -1, durata 20458 secondi (2026-12-08T05:02:02Z -> 2026-12-08T10:43:00Z).
SL 45.599 / TP 46.487: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.59 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (318 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024191486 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024191486, XAGUSD BUY: da entry 46.001 a chiusura 45.597, P/L netto -18,61 (lordo -18,61, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.955, RR realizzato -1, durata 25399 secondi (2026-12-08T03:39:43Z -> 2026-12-08T10:43:02Z).
SL 45.597 / TP 46.791: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.02 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (404 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024707294 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024707294, XAGUSD BUY: da entry 45.991 a chiusura 45.589, P/L netto -18,52 (lordo -18,52, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2.373, RR realizzato -1, durata 17533 secondi (2026-12-08T05:51:09Z -> 2026-12-08T10:43:22Z).
SL 45.589 / TP 46.945: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 2.01 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (402 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024042678 — XAGUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 153024042678, XAGUSD BUY: da entry 45.821 a chiusura 45.549, P/L netto -12,53 (lordo -12,53, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.89, RR realizzato -1, durata 28184 secondi (2026-12-08T02:55:17Z -> 2026-12-08T10:45:01Z).
SL 45.549 / TP 46.335: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.36 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (272 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024057624 — XAGUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata male — ticket 153024057624, XAGUSD BUY: da entry 45.835 a chiusura 45.549, P/L netto -13,18 (lordo -13,18, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.748, RR realizzato -1, durata 27902 secondi (2026-12-08T02:59:59Z -> 2026-12-08T10:45:01Z).
SL 45.549 / TP 46.335: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.43 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (286 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153025003950 — USDJPY — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153025003950, USDJPY SELL: da entry 160.416 a chiusura 160.662, P/L netto -19,78 (lordo -19,78, swap 0,00, commissione 0,00) su 0.14 lotti.
Numeri misurati: RR nominale 2.073, RR realizzato -1, durata 17187 secondi (2026-12-08T07:04:06Z -> 2026-12-08T11:50:33Z).
SL 160.662 / TP 159.906: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.23 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (246 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153025105992 — USDJPY — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153025105992, USDJPY SELL: da entry 160.386 a chiusura 160.662, P/L netto -19,02 (lordo -19,02, swap 0,00, commissione 0,00) su 0.12 lotti.
Numeri misurati: RR nominale 2.011, RR realizzato -1, durata 15813 secondi (2026-12-08T07:27:00Z -> 2026-12-08T11:50:33Z).
SL 160.662 / TP 159.831: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 1.38 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (276 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024057682 — XAGUSD — sweep_liquidita — analisi_da_fare=true

Perche' e' andata bene — ticket 153024057682, XAGUSD SELL: da entry 45.825 a chiusura 45.387, P/L netto 20,21 (lordo 20,21, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.377, RR realizzato 1.377, durata 34250 secondi (2026-12-08T03:00:00Z -> 2026-12-08T12:30:50Z).
SL 46.143 / TP 45.387: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.59 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.38 (>= 1) e P/L 20,21; mantenere distanza stop 318 point e target 438 point per questo ticket.

### CH-153024704643 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024704643, XAUUSD BUY: da entry 3784.7 a chiusura 3768.01, P/L netto -15,40 (lordo -15,40, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.876, RR realizzato -1, durata 24429 secondi (2026-12-08T05:50:52Z -> 2026-12-08T12:38:01Z).
SL 3768.01 / TP 3816.01: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 8.34 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1669 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024105100 — XAGUSD — sweep_liquidita — analisi_da_fare=true

Perche' e' andata bene — ticket 153024105100, XAGUSD SELL: da entry 45.867 a chiusura 45.305, P/L netto 25,91 (lordo 25,91, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2.113, RR realizzato 2.113, durata 35947 secondi (2026-12-08T03:12:47Z -> 2026-12-08T13:11:54Z).
SL 46.133 / TP 45.305: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.33 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 2.11 (>= 1) e P/L 25,91; mantenere distanza stop 266 point e target 562 point per questo ticket.

### CH-153024534133 — XAGUSD — sweep_liquidita — analisi_da_fare=true

Perche' e' andata bene — ticket 153024534133, XAGUSD SELL: da entry 45.819 a chiusura 45.299, P/L netto 23,97 (lordo 23,97, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2, RR realizzato 2, durata 28937 secondi (2026-12-08T05:09:41Z -> 2026-12-08T13:11:58Z).
SL 46.079 / TP 45.299: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.30 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 2.00 (>= 1) e P/L 23,97; mantenere distanza stop 260 point e target 520 point per questo ticket.

### CH-153024534142 — XAGUSD — rejection_wick — analisi_da_fare=true

Perche' e' andata bene — ticket 153024534142, XAGUSD SELL: da entry 45.819 a chiusura 45.299, P/L netto 23,97 (lordo 23,97, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2, RR realizzato 2, durata 28937 secondi (2026-12-08T05:09:41Z -> 2026-12-08T13:11:58Z).
SL 46.079 / TP 45.299: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.30 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 2.00 (>= 1) e P/L 23,97; mantenere distanza stop 260 point e target 520 point per questo ticket.

### CH-153025197252 — XAGUSD — choch_mss — analisi_da_fare=true

Perche' e' andata bene — ticket 153025197252, XAGUSD SELL: da entry 45.683 a chiusura 45.145, P/L netto 24,80 (lordo 24,80, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.855, RR realizzato 1.855, durata 20593 secondi (2026-12-08T07:44:56Z -> 2026-12-08T13:28:09Z).
SL 45.973 / TP 45.145: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.45 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.86 (>= 1) e P/L 24,80; mantenere distanza stop 290 point e target 538 point per questo ticket.

### CH-153025147271 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata bene — ticket 153025147271, XAUUSD SELL: da entry 3780.95 a chiusura 3760.55, P/L netto 37,62 (lordo 37,62, swap 0,00, commissione 0,00) su 0.02 lotti.
Numeri misurati: RR nominale 1.948, RR realizzato 1.948, durata 21223 secondi (2026-12-08T07:35:26Z -> 2026-12-08T13:29:09Z).
SL 3791.42 / TP 3760.55: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 5.24 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.95 (>= 1) e P/L 37,62; mantenere distanza stop 1047 point e target 2040 point per questo ticket.

### CH-153024311465 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024311465, XAUUSD SELL: da entry 3776.04 a chiusura 3791.22, P/L netto -13,97 (lordo -13,97, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 1.943, RR realizzato -1, durata 37226 secondi (2026-12-08T04:15:35Z -> 2026-12-08T14:36:01Z).
SL 3791.22 / TP 3746.55: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 7.59 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1518 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024335320 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024335320, XAUUSD SELL: da entry 3774 a chiusura 3791.21, P/L netto -15,84 (lordo -15,84, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2.028, RR realizzato -1, durata 36798 secondi (2026-12-08T04:22:43Z -> 2026-12-08T14:36:01Z).
SL 3791.21 / TP 3739.1: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 8.61 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1721 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153025546784 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153025546784, XAUUSD SELL: da entry 3772.95 a chiusura 3792.14, P/L netto -17,67 (lordo -17,67, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2.011, RR realizzato -1, durata 20463 secondi (2026-12-08T08:55:14Z -> 2026-12-08T14:36:17Z).
SL 3792.14 / TP 3734.36: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 9.60 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1919 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153023991479 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 153023991479, XAUUSD SELL: da entry 3778.13 a chiusura 3794.56, P/L netto -15,12 (lordo -15,12, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2.133, RR realizzato -1, durata 42738 secondi (2026-12-08T02:44:01Z -> 2026-12-08T14:36:19Z).
SL 3794.56 / TP 3743.08: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 8.21 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1643 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024057632 — XAUUSD — choch_mss — analisi_da_fare=true

Perche' e' andata male — ticket 153024057632, XAUUSD SELL: da entry 3780.29 a chiusura 3794.56, P/L netto -13,13 (lordo -13,13, swap 0,00, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 2.608, RR realizzato -1, durata 41779 secondi (2026-12-08T03:00:00Z -> 2026-12-08T14:36:19Z).
SL 3794.56 / TP 3743.08: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 7.13 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1427 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153023110064 — XAUUSD — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 153023110064, XAUUSD BUY: da entry 3776.66 a chiusura 3756.76, P/L netto -18,56 (lordo -18,32, swap -0,24, commissione 0,00) su 0.01 lotti.
Numeri misurati: RR nominale 3.786, RR realizzato -1, durata 95378 secondi (2026-12-07T20:30:23Z -> 2026-12-08T23:00:01Z).
SL 3756.76 / TP 3852: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 9.95 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (1990 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### CH-153024206765 — USDJPY — choch_mss — analisi_da_fare=true

Perche' e' andata bene — ticket 153024206765, USDJPY BUY: da entry 160.474 a chiusura 160.972, P/L netto 39,85 (lordo 39,86, swap -0,01, commissione 0,00) su 0.14 lotti.
Numeri misurati: RR nominale 1.93, RR realizzato 1.93, durata 80991 secondi (2026-12-08T03:44:49Z -> 2026-12-09T02:14:40Z).
SL 160.216 / TP 160.972: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.29 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.93 (>= 1) e P/L 39,85; mantenere distanza stop 258 point e target 498 point per questo ticket.

### CH-153024259708 — USDJPY — choch_mss — analisi_da_fare=true

Perche' e' andata bene — ticket 153024259708, USDJPY BUY: da entry 160.481 a chiusura 160.987, P/L netto 40,49 (lordo 40,50, swap -0,01, commissione 0,00) su 0.14 lotti.
Numeri misurati: RR nominale 1.909, RR realizzato 1.909, durata 89638 secondi (2026-12-08T04:01:09Z -> 2026-12-09T04:55:07Z).
SL 160.216 / TP 160.987: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.32 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.91 (>= 1) e P/L 40,49; mantenere distanza stop 265 point e target 506 point per questo ticket.

### CH-153024401317 — USDJPY — choch_mss — analisi_da_fare=true

Perche' e' andata bene — ticket 153024401317, USDJPY BUY: da entry 160.543 a chiusura 161.043, P/L netto 40,01 (lordo 40,02, swap -0,01, commissione 0,00) su 0.14 lotti.
Numeri misurati: RR nominale 1.953, RR realizzato 1.953, durata 90121 secondi (2026-12-08T04:38:46Z -> 2026-12-09T05:40:47Z).
SL 160.287 / TP 161.043: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.28 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.95 (>= 1) e P/L 40,01; mantenere distanza stop 256 point e target 500 point per questo ticket.

### CH-153025552942 — USDJPY — choch_mss — analisi_da_fare=true

Perche' e' andata bene — ticket 153025552942, USDJPY BUY: da entry 160.589 a chiusura 161.083, P/L netto 36,70 (lordo 36,71, swap -0,01, commissione 0,00) su 0.13 lotti.
Numeri misurati: RR nominale 1.907, RR realizzato 1.907, durata 75468 secondi (2026-12-08T08:56:13Z -> 2026-12-09T05:54:01Z).
SL 160.33 / TP 161.083: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.29 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 1.91 (>= 1) e P/L 36,70; mantenere distanza stop 259 point e target 494 point per questo ticket.

### CH-153025584297 — USDJPY — choch_mss — analisi_da_fare=true

Perche' e' andata bene — ticket 153025584297, USDJPY BUY: da entry 160.598 a chiusura 161.14, P/L netto 40,25 (lordo 40,26, swap -0,01, commissione 0,00) su 0.13 lotti.
Numeri misurati: RR nominale 2.022, RR realizzato 2.022, durata 75382 secondi (2026-12-08T09:02:03Z -> 2026-12-09T05:58:25Z).
SL 160.33 / TP 161.14: SL no (chiusura intermedia: percorso intrabar non disponibile); TP verosimile (chiusura sul livello). toll 1.34 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Nessuna correzione numerica: RR realizzato 2.02 (>= 1) e P/L 40,25; mantenere distanza stop 268 point e target 542 point per questo ticket.

### CH-153012709387 — USDJPY — non attribuita — analisi_da_fare=true

Perche' e' andata male — ticket 153012709387, USDJPY SELL: da entry 160.47 a chiusura 161.185, P/L netto -20,49 (lordo -20,43, swap -0,06, commissione 0,00) su 0.05 lotti.
Numeri misurati: RR nominale 1.954, RR realizzato -1, durata 407156 secondi (2026-12-04T13:39:03Z -> 2026-12-09T06:44:59Z).
SL 161.185 / TP 159.073: SL verosimile (chiusura sul livello); TP no (chiusura intermedia: percorso intrabar non disponibile). toll 3.58 point (0,5% della distanza entry-stop, minimo 0.5 point); il ponte non fornisce il percorso della candela
Cosa correggere — Il prezzo e' andato 1.00 volte il rischio iniziale in direzione avversa (715 point di stop): verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.

### AP-153032461579 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 153032461579, XAUUSD, SELL, 0.07 lotti. | Entry 3777.96 / SL 3783.72 / TP 3766.88, prezzo corrente 3780.21. | Distanze misurate: stop 576 point, target 1108 point; RR nominale 1.924. | P/L non realizzato -14,50; apertura 2026-12-09T09:30:04Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

### AP-153032470317 — XAUUSD — premium_discount — analisi_da_fare=true

Ticket 153032470317, XAUUSD, SELL, 0.08 lotti. | Entry 3779.13 / SL 3784.49 / TP 3767.27, prezzo corrente 3779.69. | Distanze misurate: stop 536 point, target 1186 point; RR nominale 2.213. | P/L non realizzato -4,12; apertura 2026-12-09T09:31:22Z. | Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.

