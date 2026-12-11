# SPEC Ordini Pendenti (P2-3)

Data: 2026-12-11. Stato: SPEC + simulazione shadow. Nessun ordine pendente reale inviato.

## Obiettivo
Permettere ingressi a prezzo (LIMIT/STOP) solo quando la strategia lo prevede, con validazione uguale al market.

## Vincoli non negoziabili
- Nessun ordine reale senza conferma OWNER.
- Solo demo (MetaQuotes-Demo) per eventuale fase automatica; FTMO escluso.
- Passare sempre dal ponte `/order/pending` (guardia apritore unico resta attiva).
- Filtri/attivazione: default OFF (`FBL_PENDING_ORDINI_ATTIVO=0`).
- Lotto minimo per simbolo (indici 0.1, FX/metalli 0.01 come da regole misurate).

## Tipi supportati (fase simulazione)
- BUY_LIMIT / SELL_LIMIT: ingresso migliore del prezzo corrente.
- BUY_STOP / SELL_STOP: breakout.

## Regole di validazione (stesse di market + extra)
- RR coerente con schema strategia (non fisso 1:2 globale).
- Distanza SL/TP/prezzo valida per asset (P0-2 pavimenti).
- Expiry obbligatoria (default 4h, max 24h) per evitare ordini orfani.
- Max ordini pendenti per asset (default 1) e max totali (default 2).
- No pending se news High imminente nella finestra (quando dato disponibile) - solo filtro soft se attivo.
- Commento corto `FBL-PEND-<id>`.

## Simulazione
Dato prezzo corrente e livello pending:
- BUY_LIMIT valido se entry < prezzo_corrente; SELL_LIMIT se entry > prezzo_corrente.
- BUY_STOP se entry > prezzo_corrente; SELL_STOP se entry < prezzo_corrente.
- Calcola RR, distanza, esito `SIM_OK`/`SIM_RIFIUTO` con motivo.

## Fasi
1. SPEC (questo file) - fatto.
2. Simulazione + test - fatto in questo punto.
3. Demo automatica dietro flag OFF + conferma OWNER - NON eseguita.
4. Live - solo conferma OWNER.
