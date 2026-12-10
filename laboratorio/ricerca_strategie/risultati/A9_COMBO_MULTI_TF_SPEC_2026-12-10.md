# A9 — Combo multi-timeframe (SPEC minima) — 10 dicembre 2026

**Blocco A, A9. Stato: NON_FATTO (nessuna combo misurata fuori campione).**

## Obiettivo scaletta
- Quadro alto TF (H4/H1) dà direzione.
- Quadro basso TF (M15/M5) dà ingresso.
- Se i due dicono cose opposte => `ATTENDI`, non indovinare.
- Ogni combo misurata fuori campione (N>=100).

## Combo candidate (da misurare, non regole definitive)
1. **Sweep+FVG+Displacement** (già in REGOLE_STRATEGIE_CANDIDATE_v1) — allineamento: H1 bias/sessione, M15 setup, M5 conferma displacement.
2. **BOS+pullback** — H1 struttura, M15 BOS, M5 pullback/OB.
3. **Liquidity raid+reversal** — H4/H1 zona liquidità, M15 sweep, M5 conferma chiusura opposta.

## Scheda minima per ogni combo
- nome, timeframe alto/basso
- condizione ingresso (tutte vere)
- invalidazione (una vera => no trade)
- TP/SL iniziali (regola)
- quando ATTENDI
- metrica: N, WR, PF, MFE/MAE, fuori campione

## Blocco
- Serve esecuzione backtest/walk-forward per combo (N>=100) e cablaggio nel arbitro A2 come `ATTENDI` su conflitto. 

## Nota sicurezza
- Non cablare in live senza prova fuori campione e banco.