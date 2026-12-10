# A6 — Macroeconomia giornaliera/settimanale (stato) — 10 dicembre 2026

**Blocco A, A6. Stato: NON FATTO come quadro operativo.**

## Cosa esiste
- `laboratorio/ricerca_strategie/dxy_conferma.py` (+ test) — conferma DXY (non blocco). Misura su DXY reale.
- News ForexFactory/bridge (`/news`) disponibili (A10), ma copertura 12 giorni limitata (misurato in A2/P1-3).
- `volumetria_live.py` / footprint non danno macro.

## Cosa manca (criterio A6)
- Quadro macro giornaliero/settimanale aggiornabile (DXY, tassi, rischio-on/off) con data del dato.
- Regola esplicita per asset: quando la macro blocca o riduce rischio.
- Verifica a posteriori: giorni macro "pesanti" vs P/L per asset.

## Prossimo passo misurabile (sicuro)
1. Definire formato report giornaliero (JSON/MD) con campi: data_utc, fonte, dxy_direzione, eventi_high_oggi, regime_rischio, regola_applicata, decisione_rischio.
2. Popolarlo in sola lettura da fonti già presenti (DXY + news) senza bloccare il bot; poi confrontare con esiti.
3. Solo dopo N sufficiente collegare veto/riduzione rischio.

## Blocco
- Nessuna fonte tassi/COT/calendario macro completo già integrata oltre news/DXY. Serve scelta fonte (owner/CC).