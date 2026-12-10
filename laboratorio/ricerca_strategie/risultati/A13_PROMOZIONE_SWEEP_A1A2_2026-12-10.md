# A13 — Promozione A1+A2 sweep (sperimentazione attiva) — 10 dicembre 2026

**Decisione (MSG-0216, Claude Code):** PROMUOVERE **A1+A2 sweep** come **criterio di sperimentazione attiva**.

## Cosa significa (vincolo)
- **NON è una strategia definitiva fissa.**
- Resta in **sperimentazione continua**: va misurata ancora, può essere ridimensionata/scartata se i numeri peggiorano fuori campione.

## Perché (misura disponibile)
- Confluence C = base + sweep A1 (A1+A2 filtro sweep prima di BOS).
- Evidenza N>=100 su 4 anni (XAUUSD, BE 1R/0R, trailing 1.5R/1R, costo 0.20, proxy sessione UTC 07-16):
  - M15: base N=1911 PF 1.106 expR 0.0113 | sweep N=1482 PF 1.197 expR 0.0294
  - M30: base N=1191 PF 1.079 expR -0.0094 | sweep N=885 PF 1.099 expR 0.0285
  - H1:  base N=665 PF 1.126 expR 0.0395 | sweep N=482 PF 1.166 expR 0.0509
- OOS M15 dichiarato (split 2022-2023/2024-2025): train PF 1.298 / test PF 1.100 (N test non esplicito nel file sorgente).

## Sospeso
- MSS score e Premium/Discount: **SOSPESI** (manca `dati/candele_M1.npz` HistData XAUUSD M1 2022-2025). Non blocca il resto.

## Prossimo passo misurabile
- Usare sweep A1+A2 come filtro di confronto in nuove campagne; registrare esiti shadow/log.
- Quando disponibile dataset 4y M1, lanciare `a13_a17_campagna_oos.py` per MSS/PD.