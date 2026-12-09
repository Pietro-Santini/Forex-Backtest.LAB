# P0-1 — Report esiti per causa e contesto (misura)

- Generato: 2026-12-08 09:22:03Z
- Script: `laboratorio/ricerca_strategie/analisi_esiti_contesto.py`
- Sorgente: `ML_POST_TRADE.json` (posizioni CHIUSA: **20**)

## Campo per campo (cosa c'è e cosa no)

| Campo richiesto P0-1 | Stato nei dati ML | Note |
|---|---|---|
| asset | presente | — |
| TF | **non disponibile** | Q1.4: ricavare da ponte MT5 (fonte affidabile). Non inferire. |
| sessione | presente | campo `sessione` (es. Tokyo/Londra/NY/overlap). |
| RR (nominale e realizzato) | parziale | nominale da entry/sl/tp; realizzato da `r_multiple/rr_realizzato/r` se presenti. |
| distanza entry-SL/TP in pip e in ATR | pip: presente/calcolabile | ATR: **non disponibile** nei record ML. |
| motivo chiusura | presente | `motivo_chiusura` + `motivo_chiusura_normalizzato`. |
| durata | presente | `durata_minuti` (numerico quando disponibile). |
| MFE/MAE | **non disponibile** | nessun campo trovato in ML_POST_TRADE. |
| news flag | **non disponibile** | nessun campo trovato in ML_POST_TRADE. |
| profilo (libero/prop) | **non disponibile** | non tracciato nei record ML attuali. |

## Output prodotti

- CSV: `P0_1_ESITI_CHIUSI_CONTESTO.csv` (20 righe, chiusi).
- Lista trade “pochi pip”: `P0_1_TRADE_POCHI_PIP.md` (definizione: `sl_pip < 20.0`, soglia A2 attuale).

## Sintesi “pochi pip” (SL < 20 pip, regola A2 attuale)

- **0** trade su **20** chiusi hanno SL calcolabile < 20.0 pip.

Nessun trade con SL < 20.0 pip (sui chiusi con SL calcolabile).

## Note oneste

- Questo è una **MISURA** (non una cura). I numeri dipendono dalla qualità dei record ML.
- MFE/MAE, TF affidabile, news flag e profilo **non esistono** nei dati attuali: servono fonti/record aggiuntivi.
- La soglia 20 pip è la regola A2 attuale; P0-2 la renderà per classe di asset (spread + ATR).
