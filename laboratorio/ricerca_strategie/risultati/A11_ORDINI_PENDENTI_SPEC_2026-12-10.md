# A11 — Ordini pendenti (SPEC minima) — 10 dicembre 2026

**Blocco A, A11. Stato: NON FATTO (solo infrastruttura ordini esiste).**

## Obiettivo scaletta
- Piazzare ordini pendenti su livelli.
- Se setup perde validità, l'app li toglie da sola (autonomia vera).
- Demo prima del live.

## Infrastruttura esistente
- Ponte ha endpoint ordini (`/order/market`, `/order/pending`, modify/close) e guardie.
- Mancano: lifecycle pendente con condizione di validità, cancellazione autonoma, giornale motivo.

## SPEC minima (proposta, da provare in demo)
1. **Creazione**: ordine pendente registra `id, symbol, setup_id, livello, direzione, invalidazione_prezzo, invalidazione_tempo_utc, invalidazione_news, stato`.
2. **Controllo tick/candela**: se prezzo invalida struttura o bias cambia o scade tempo o news HIGH in finestra proibita => `CANCELLA`.
3. **Azione**: annulla ordine via ponte; se fallisce, riprova con backoff e registra ESITO.
4. **Giornale**: ogni annullamento/keep con motivo leggibile.
5. **Guardrail**: solo demo/permesso esplicito; mai live senza prova.

## Test necessari prima di demo
- Simulazione: invalidazione struttura => cancella.
- Simulazione: scadenza tempo => cancella.
- Simulazione: notizia HIGH => cancella/freeze.
- Nessuna cancellazione se condizione ancora valida.

## Blocco
- Serve scelta owner/CC: quali condizioni di invalidazione sono "ufficiali" per prima versione.