# A5 — Mappa "quando funziona cosa" (giorno settimana) — 10 dicembre 2026

**Blocco A, A5 (parziale).** Misura read-only da `STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json` (816 trade chiusi, MetaQuotes demo). 
**Non include** regime volatilità né intra-day completo (quello è in `A2_MISURE_BASELINE_816_2026-12-09.md`). N per cella spesso piccolo: non è regola, è segnale da validare.

## Risultato per asset/giorno (UTC, giorno apertura)

| Asset | Giorno | N | Win | Loss | BE | WR% | P/L |
|---|---|---:|---:|---:|---:|---:|---:|
| EURUSD | Mon | 13 | 5 | 8 | 0 | 38.5 | -35.30 |
| EURUSD | Tue | 12 | 9 | 3 | 0 | 75.0 | 349.10 |
| EURUSD | Thu | 2 | 1 | 1 | 0 | 50.0 | 0.33 |
| EURUSD | Fri | 1 | 0 | 1 | 0 | 0.0 | -25.42 |
| GBPUSD | Mon | 15 | 8 | 7 | 0 | 53.3 | 142.91 |
| GBPUSD | Tue | 16 | 10 | 4 | 2 | 62.5 | 158.48 |
| GBPUSD | Thu | 10 | 0 | 10 | 0 | 0.0 | -217.85 |
| GBPUSD | Fri | 7 | 2 | 5 | 0 | 28.6 | -33.03 |
| USDJPY | Mon | 10 | 5 | 5 | 0 | 50.0 | -185.16 |
| USDJPY | Tue | 25 | 12 | 13 | 0 | 48.0 | 383.95 |
| USDJPY | Wed | 20 | 0 | 20 | 0 | 0.0 | -518.69 |
| USDJPY | Fri | 6 | 0 | 6 | 0 | 0.0 | -130.99 |
| XAGUSD | Mon | 32 | 17 | 15 | 0 | 53.1 | 206.82 |
| XAGUSD | Tue | 38 | 15 | 23 | 0 | 39.5 | -157.04 |
| XAGUSD | Wed | 41 | 10 | 31 | 0 | 24.4 | -483.17 |
| XAGUSD | Thu | 11 | 10 | 1 | 0 | 90.9 | 404.61 |
| XAGUSD | Fri | 28 | 21 | 7 | 0 | 75.0 | 252.16 |
| XAUUSD | Mon | 141 | 65 | 73 | 3 | 46.1 | -593.19 |
| XAUUSD | Tue | 109 | 36 | 72 | 1 | 33.0 | -1048.79 |
| XAUUSD | Wed | 127 | 30 | 97 | 0 | 23.6 | -2073.84 |
| XAUUSD | Thu | 22 | 1 | 21 | 0 | 4.5 | -450.97 |
| XAUUSD | Fri | 123 | 44 | 69 | 10 | 35.8 | -1167.93 |
| XAUUSD | Sun | 7 | 2 | 5 | 0 | 28.6 | -126.03 |

## Lettura prudente
- Celle con N piccolo (EURUSD Thu/Fri, XAUUSD Sun/Thu, ecc.) non sono decisioni.
- Segnali forti ma da confermare: USDJPY Wed 0/20 WR, XAUUSD Wed 30/127 WR 23.6%, GBPUSD Thu 0/10; XAGUSD Thu/Fri positivi.
- Manca regime volatilità e filtro per strategia: senza questi è solo una mappa grezza.

## Serve dopo
- Incrociare con regime volatilità/ATR e con strategia (A1.1/A5 completo).
- Non cablare come blocco definitivo senza conferma fuori campione.