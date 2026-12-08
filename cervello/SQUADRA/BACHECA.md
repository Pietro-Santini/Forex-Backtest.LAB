# BACHECA DELLA SQUADRA — stato dei task

> Generata da `python cervello/SQUADRA/strumenti/squadra.py bacheca`.
> **Non modificare a mano**: la fonte di verità è `BOARD.json`.

**Aggiornato:** 2026-12-08T09:26Z

**Legenda stato:** `da_fare` · `in_corso` · `fatto` (in attesa della verifica di CC) · `terminato` (verificato da CC) · `bloccato`  
**Legenda owner:** OC = OpenCode · CC = Claude Code · OWNER = proprietario  
**Legenda sforzo:** S = ≤1 giorno · M = 2-3 giorni · L = 4+ giorni (stima persona)

## P0 — primi 30 giorni

| ID | Attività | Sforzo | Owner | Stato | Dipende da |
|---|---|---|---|---|---|
| P0-1 | Misura esiti per causa e contesto (asset, TF, sessione, RR, pip/ATR, motivo chiusura, durata, MFE/MAE se presenti, news, profilo) + report/CSV + lista trade 'pochi pip' | M (2.0 gg) | OC | da_fare | — |
| P0-2 | Calibrare le soglie minime A2 per classe di asset (spread + ATR) invece del 20 pip unico | S (1.5 gg) | CC | da_fare | P0-1 |
| P0-3 | Profili rischio LIBERO e PROP separati e cablati (FTMO + Upcomers, two step standard, no swing; libero 1%, prop 0,5-1%) | M (3.0 gg) | CC | fatto | P0-1 |
| P0-4 | Arbitro decisionale spiegabile: APRI / NON APRI / ATTENDI con fattori e motivo sempre registrati | M (3.0 gg) | CC | da_fare | P0-1 |
| P0-5 | Baseline WR/PF congelata + backtest walk-forward delle regole candidate (out-of-sample, campione >= 100) | L (5.0 gg) | OC | da_fare | P0-1 |
| P0-6 | Loop di apprendimento chiuso con guardrail, versione e rollback | L (4.0 gg) | OC | da_fare | P0-5 |
| P0-7 | Squadra OC+CC operativa: regole, board, caselle, strumento e test | S (0.5 gg) | OC | da_fare | — |

## P1 — 30-90 giorni

| ID | Attività | Sforzo | Owner | Stato | Dipende da |
|---|---|---|---|---|---|
| P1-1 | Gerarchia indicatori: primari, conferme, veto, senza esclusi e senza ridondanze | M (3.0 gg) | CC | da_fare | P0-4 |
| P1-2 | Timing, sessioni e momentum: mappa 'quando funziona cosa' per asset, con orari H24 verificati | M (3.0 gg) | OC | da_fare | P0-1 |
| P1-3 | News strategiche pre e post su impatto Medium e High (non solo blocco) | M (3.0 gg) | CC | da_fare | P0-4 |
| P1-4 | Validare le uscite: BE, stop-profit, trailing su struttura, invalidazione e chiusura anticipata | S (2.0 gg) | CC | da_fare | P0-1 |
| P1-5 | Contesto macro giornaliero e settimanale con le fonti disponibili (veto o riduzione rischio) | M (3.0 gg) | OC | da_fare | P0-3 |
| P1-6 | Combo multi-TF: allineamento HTF/LTF, conferme, invalidazioni, RR; volume/imbalance solo con dati reali | L (5.0 gg) | CC | da_fare | P0-5 |
| P1-7 | Doppio regime validato end-to-end nel percorso live (ordini, blocchi, margine, giornale) | M (3.0 gg) | CC | da_fare | P0-3, P0-4 |

## P2 — 90+ giorni

| ID | Attività | Sforzo | Owner | Stato | Dipende da |
|---|---|---|---|---|---|
| P2-1 | Concentrazioni di volumi (POC/VAH/VAL) nelle decisioni, dopo studio di correlazione con gli esiti | M (3.0 gg) | OC | da_fare | P1-6 |
| P2-2 | Footprint: copertura tick per asset/orario, feature (delta, assorbimento, sbilanciamenti) e apprendimento | L (6.0 gg) | CC | da_fare | P2-1 |
| P2-3 | Ordini pendenti: SPEC, simulazione, demo automatica, poi live solo con conferma OWNER | L (5.0 gg) | CC | da_fare | P0-3, P0-4 |
| P2-4 | 3-5 strategie definitive, ognuna con tesi, contesto, invalidazione e indicatori costruiti e testati | L (5.0 gg) | OC | da_fare | P0-5, P1-6 |
| P2-5 | Squadra di valutatori indipendenti + arbitro con log dei disaccordi (dialogo = record versionati) | M (4.0 gg) | CC | da_fare | P0-4 |
| P2-6 | Heatmap/DOM e volume profile usati nelle decisioni dove il dato reale esiste | M (3.0 gg) | OC | da_fare | P2-1 |

## C — pulizia e riordino

| ID | Attività | Sforzo | Owner | Stato | Dipende da |
|---|---|---|---|---|---|
| C-1 | Inventario file: percorso, dimensione, ultima modifica, tracciato, referenziato dal collaudo | S (0.5 gg) | OC | da_fare | — |
| C-2 | Proposta keep/archive/delete con motivazione per ogni gruppo | S (0.5 gg) | OC | da_fare | C-1 |
| C-3 | Archivio in laboratorio/ricerca_strategie/archivio/, gitignore per output/temp, verifica collaudo | M (1.5 gg) | OC | da_fare | C-2 |

---

Totale: **23 task** · da_fare 22 · in_corso 0 · fatto 1 · terminato 0 · bloccato 0
