# A16 — Squadra di agenti valutatori (processo minimo) — 10 dicembre 2026

**Blocco A, A16. Stato: NON FATTO (nessun giro registrato).**

## Obiettivo scaletta
Due valutatori leggono lo stesso asset/TF con criteri dichiarati e danno parere scritto. Arbitro (A2) confronta e decide con motivazione registrata.

## Processo minimo (da eseguire e registrare)
1. **Input fisso**: asset, TF, finestra candele, snapshot news, spread/costi, conto.
2. **Valutatore A (struttura/ICT)**: bias, livello chiave, invalidazione, setup sì/no/attendi, motivo.
3. **Valutatore B (rischio/contesto)**: sessione, news, RR, costi, MFE/MAE storico simile, sì/no/attendi, motivo.
4. **Arbitro**: usa `arbitro_apertura.py` + regole A2; produce `APRI/NON_APRIRE/ATTENDI` e motivo.
5. **Registro**: salvare JSON/MD con input, 2 pareri, decisione, esito reale.

## Formato record (minimo)
```json
{
  "ts_utc": "...",
  "asset": "XAUUSD",
  "tf": "M15",
  "valutatore_struttura": {"decisione": "ATTENDI", "motivo": "..."},
  "valutatore_rischio": {"decisione": "NON_APRIRE", "motivo": "..."},
  "arbitro": {"decisione": "NON_APRIRE", "motivo": "..."},
  "esito_reale": null
}
```

## Criterio "fatto"
- almeno 1 giro reale registrato con disaccordo tra valutatori e decisione arbitrata tracciabile.

## Blocco
- Serve esecuzione reale/registrata (non solo spec). Si può fare in demo con subagenti.