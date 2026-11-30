# REGISTRO DEI CONFRONTI — la lavagna della squadra

**Regola:** il confronto tra agenti avviene qui, non in chat. Ogni voce è numerata.
Una decisione senza voce qui **non esiste**.

**Formato di una voce**

```text
## C-00N — <titolo breve>
- data (UTC):
- autore:
- tipo: domanda | proposta | decisione | allarme | misura
- numeri a supporto:
- risposta:
- stato: aperta | chiusa
```

**Chi scrive:** chiunque (agente o regista). **Chi chiude:** il regista o il proprietario.

---

## C-001 — Come si dividono i file tra gli agenti

- **data:** 2026-11-30T08:00Z
- **autore:** regista
- **tipo:** decisione
- **numeri a supporto:** oggi nessun file ha due autori; i conflitti passati sono nati da due
  agenti su `app.html` contemporaneamente (v2.2.141-144).
- **risposta:** mappa dei file in `PIANO-STRUTTURALE.md` §3. Un file, un padrone. Chi serve un
  file altrui scrive qui e aspetta. `app.html` ha **un solo agente alla volta**.
- **stato:** chiusa

---

## C-002 — L'automazione ML risulta attiva ma non ha mai girato

- **data:** 2026-11-30T07:59Z
- **autore:** regista
- **tipo:** allarme
- **numeri a supporto:** `automation.list` → `aut_22a9186c0002S0Ej4bIhLkbu55`, `runCount: 0`,
  `lastOutcome: "failed"`, intervallo 10 minuti, tipo `code`. Nessun file `ML_POST_TRADE.md`
  aggiornato da quell'automazione.
- **risposta proposta:** non riattivarla così com'è. Scrivere uno script Python silenzioso con
  selftest (scheda F4.1/F4.6), provarlo a mano, poi creare l'automazione `shell` che lo chiama.
  Nel frattempo resta dichiarata **rotta** nel cruscotto.
- **esito (30/11 08:12Z)**: vecchia automazione messa in pausa; creata `aut_22b82f020001Cc66Nws11V4A3I`
  (`shell`, 10 min). Script eseguito a mano: 91 posizioni analizzate, 0 ordini, `ML_POST_TRADE.md`
  riscritto (397.182 byte).
- **stato:** chiusa

---

## C-003 — L'analista automatico: disegnare o proporre?

- **data:** 2026-11-30T08:02Z
- **autore:** regista
- **tipo:** proposta
- **numeri a supporto:** in 2.2.144 il disegno automatico esiste già per il pannello decisioni
  (rettangoli, frecce, linee, spike, Fibonacci) e si attiva all'apertura; mancano tunnel di
  liquidità, BOS/CHoCH, FVG e Order Block.
- **risposta proposta:** ogni nuovo oggetto disegnato deve avere **motivo e confidenza** nel
  pannello (scheda F2.7), altrimenti è decorazione. Il disegno avviene nell'app; il calcolo può
  essere fatto anche dal ponte/script e passato all'app, ma la prima versione resta dentro
  `app.html` per non introdurre un endpoint nuovo prima del tempo.
- **stato:** aperta

---

## C-004 — Chiusura anticipata in profitto: chi decide

- **data:** 2026-11-30T08:04Z
- **autore:** regista
- **tipo:** domanda al proprietario
- **numeri a supporto:** regola §13 chiede di chiudere in anticipo in profitto quando la
  posizione si invalida; regola §12 vieta di chiudere senza ordine esplicito.
- **risposta proposta:** tre opzioni, da scegliere una:
  1. **Proposta soltanto**: il sistema scrive «chiudere adesso: motivo, profitto attuale,
     struttura rotta» e il proprietario conferma.
  2. **Chiusura automatica solo in demo e solo in profitto**, con journal e tetto giornaliero.
  3. **Chiusura automatica sempre** (sconsigliata finché non ci sono 30 trade misurati).
- **decisione del proprietario (30/11, 09:05Z): opzione 2 — chiusura automatica SOLO in demo e
  SOLO se la posizione è in profitto.** Mai in perdita, mai su conto reale. Ogni chiusura con
  journal (ticket, motivo, profitto al momento, struttura che si è rotta) e con tetto giornaliero.
  Se il conto non è demo (`reale=true` o `trade_mode≠0`) la funzione si rifiuta di agire.
- **stato:** chiusa

---

## C-005 — Ordine di partenza della squadra

- **data:** 2026-11-30T08:06Z
- **autore:** regista
- **tipo:** proposta
- **numeri a supporto:** FASE 0 è finita (file creati). Le fasi 1-2 non toccano gli stessi file:
  la 1 è Python, la 2 è `app.html`.
- **risposta proposta:** partire **in parallelo** con (a) agente bot su F1.4 controllo posizioni e
  (b) agente app su F2.1-F2.5 disegni, mentre il regista sistema il cruscotto e il puntatore in
  `PROGETTO.md`. Nessun altro agente su `app.html` finché F2 non è pubblicata.
- **decisione del proprietario (30/11, 09:05Z): Fase 1 + Fase 2 in parallelo.** Agente bot su
  `laboratorio/ricerca_strategie/` (F1.4 controllo posizioni con chiusura automatica demo-solo-in-profitto,
  F1.7 ML riparato), agente app su `app.html` (F2.1-F2.7 disegni). File separati, nessun conflitto.
- **stato:** chiusa
