# A13/A17 - Campagna OOS Confluence C + regole ICT

Misura su storico replay M1. **Nessun ordine reale. Nessuna modifica a ponte/app/live.**

- Data misura UTC: 2026-12-10
- Script riproducibile: `laboratorio/ricerca_strategie/a13_a17_campagna_oos.py`
- Test script: `laboratorio/ricerca_strategie/a13_a17_campagna_oos_test.py` (5/5 OK)
- Motore: `motore_comune_backtest.py` replay M1, stop-before-target nella stessa candela
- Candidato A13: **Confluence C** = base + sweep A1 (A1+A2: sweep richiesto prima ingresso)
- Split OOS dichiarato: train 2022-2023 / test 2024-2025 (timestamp split 2024-01-01 UTC)

## Limite dati (blocca la riesecuzione piena 4 anni)

Il dataset canonico `dati/candele_M1.npz` (XAUUSD HistData M1 2022-01-02..2025-12-31 UTC) **non è presente** nel repo/macchina in questo stato. 
Presente solo `risultati/magazzino_candele/XAUUSD__M1__feed-8001.npz` (feed 8001, ~98.6k righe ma solo 6 giorni: 2026-12-04 -> 2026-12-10, passi 1s/non-M1 pulito) -> **non idoneo** per OOS/N>=100.

Conseguenza: la campagna piena 4 anni (MSS score / premium-discount) **non è rieseguibile qui** senza il file M1. Lo script è pronto e gira; va rilanciato quando `dati/candele_M1.npz` è disponibile.

## Evidenza già misurata (N>=100, fonte esistente nel repo)

Fonte: `risultati/misura_be_05r_vs_1r_confluence.json` (misura 2025-12-06, dati HistData 4 anni, proxy sessione UTC 07:00-16:00 DST non gestito). Questo copre il confronto **A1+A2 sweep** (A_base senza sweep vs C con sweep A1) sul candidato.

| regola/variante | TF | BE | N | WR% | PF | expectancy_R | expectancy_EUR | PnL EUR | DD% | mesi+/tot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A_base_no_sweep (controllo) | M15 | 1.0R | 1911 | 36.37 | 1.106 | 0.0113 | 0.3697 | 706.55 | 3.47 | 31/48 |
| C_base_piu_sweep_a1 (=A1+A2) | M15 | 1.0R | 1482 | 35.83 | 1.197 | 0.0294 | 0.7918 | 1173.42 | 3.15 | 31/48 |
| A_base_no_sweep (controllo) | M30 | 1.0R | 1191 | 34.17 | 1.079 | -0.0094 | 0.3642 | 433.73 | 4.31 | 27/48 |
| C_base_piu_sweep_a1 (=A1+A2) | M30 | 1.0R | 885 | 36.50 | 1.099 | 0.0285 | 0.5716 | 505.83 | 3.59 | 28/48 |
| A_base_no_sweep (controllo) | H1 | 1.0R | 665 | 36.69 | 1.126 | 0.0395 | 0.8283 | 550.80 | 3.40 | 31/48 |
| C_base_piu_sweep_a1 (=A1+A2) | H1 | 1.0R | 482 | 35.06 | 1.166 | 0.0509 | 1.4792 | 712.96 | 3.66 | 32/48 |

OOS dichiarato A13 (stesso dataset/split, fonte `A13_STRATEGIE_DEFINITIVE_STATO_2026-12-10.md` / `REGOLE_STRATEGIE_CANDIDATE_v1.md`): M15 C train PF 1.298 / test PF 1.100 (split 2022-2023/2024-2025). N test esplicito non riportato nel file; N full M15=1482 (ampio, N>=100).

## Regole A17 da confrontare (stato misura)

| regola | implementazione nello script | misurata 4y OOS qui? | esito/nota |
|---|---|---:|---|
| A1+A2 sweep (sweep richiesto) | C_base_piu_sweep_a1_A2 vs A_base_no_sweep | **SI (full 4y, N>=100)** | C migliora PF/expR/PnL su M15/M30/H1 vs base (full). OOS train/test M15 positivo ma N test non esplicitato. |
| MSS score (score 0-4, valido>=3) | proxy bar-based: sweep + displacement (range>=1.8*mediana50, body>50%, entro 5 barre) + close oltre swing20 + vicino estremo range50 | **NO (manca M1 4y)** | filtro implementato e testato (puro). Atteso: riduce N, potenziale aumento selettività; da misurare. |
| Premium/Discount | long solo discount / short solo premium, range 200 barre, eq 50% | **NO (manca M1 4y)** | filtro implementato e testato (puro). Atteso: riduce N; effetto su PF/expR da misurare. |
| PD + MSS score>=3 | combinazione restrittiva | **NO (manca M1 4y)** | rischio N troppo basso su H1; da misurare. |

## Smoke run eseguito (solo prova tecnica, NON OOS)

Eseguito `a13_a17_campagna_oos.py` su `risultati/magazzino_candele/XAUUSD__M1__feed-8001.npz` (6 giorni, 2026-12-04..10, 98.6k righe). Risultato: N=0-1 per variante (insufficiente). Conferma solo che lo script carica dati, calcola filtri, produce JSON+MD senza errori. **Non usare questi numeri per decisioni.**

## Cosa manca per chiudere A17 come "misurato OOS"

1. Fornire `dati/candele_M1.npz` (XAUUSD M1 2022-2025) e rilanciare `python laboratorio/ricerca_strategie/a13_a17_campagna_oos.py`.
2. Verificare N test OOS >=100 per ogni variante/TF; se N<100 dichiarare insufficiente.
3. Confrontare MSS/PD contro baseline C sullo split TEST 2024-2025 (non solo FULL).
4. Confermare MSS proxy contro modulo live `concetti_ict/mss_quality.py` (serve Contesto/analista_ict) prima di promuovere.
5. Aggiungere walk-forward multi-split (A13 lo richiede).

## File prodotti

- `laboratorio/ricerca_strategie/a13_a17_campagna_oos.py` (script riproducibile)
- `laboratorio/ricerca_strategie/a13_a17_campagna_oos_test.py` (test minimi, 5/5 OK)
- `laboratorio/ricerca_strategie/risultati/A13_A17_CAMPAGNA_OOS_2026-12-10.json` (smoke run, N insufficiente)
- `laboratorio/ricerca_strategie/risultati/A13_A17_CAMPAGNA_OOS_2026-12-10.md` (questo report)
