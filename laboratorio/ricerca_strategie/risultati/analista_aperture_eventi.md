# Analista automatico — aperture demo su punti confermati

Solo demo. Ogni evento ha motivo numerico e stratagemma di dedup (regola 12).

| UTC | Asset | TF | Azione | Direzione | Entry | Stop | Target | RR | RR costi | Motivo | Esito |
|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|
| 2026-12-09T09:02:13Z | EURUSD | M1 | in_attesa | - | - | - | - | - | - | IN ATTESA DI CONFERMA: FVG 1.08634-1.08645 toccata, conferma non ancora arrivata (chiusura sopra la zona manca) | nessun ordine |
| 2026-12-09T09:02:13Z | GBPUSD | M1 | scartato | SELL | 1.30227 | 1.3023 | 1.30221 | 2.00 | 0.00 | BOS ribassista confermato; Order Block (close come approssimazione dell'apertura) 1.30245-1.30262 toccata e superata; SCARTATO: A2_RIFIUTATO (distanza): dist_pip=0.3000, soglia=20.00, asset=GBPUSD, comment=A2 iniziale | nessun ordine |
| 2026-12-09T09:02:13Z | XAUUSD | M1 | scartato | BUY | 3776.5 | 3776.339 | 3776.822 | 2.00 | 1.67 | BOS rialzista confermato; FVG 3774.73-3775.88 toccata e superata; SCARTATO: A2_RIFIUTATO (distanza): dist_pip=16.1000, soglia=20.00, asset=XAUUSD, comment=A2 iniziale | nessun ordine |
| 2026-12-09T09:02:13Z | US30 | M1 | scartato | BUY | 50597.3 | 50585.299 | 50621.302 | 2.00 | 2.00 | BOS rialzista confermato; FVG 50573.3-50580.3 toccata e superata; SCARTATO: stop 1200.10 pip > 50.0 pip | nessun ordine |
