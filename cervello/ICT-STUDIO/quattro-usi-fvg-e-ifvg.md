# Studio ICT — Quattro usi del Fair Value Gap e l'Inverse FVG (IFVG)

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeNwfxkknHh/, titolo vero "4 Ways to use FVG" (7 slide), pubblicato
l'8 ottobre 2026, letto per intero il 2 dicembre 2026.

## Premessa: l'FVG è uno strumento dentro una strategia, non la strategia

Il post apre con un avvertimento esplicito: "Smetti di tradare ogni FVG che vedi. Un Fair Value
Gap è uno strumento dentro la tua strategia, non la strategia stessa." Imposta il resto del post
come una classificazione di 4 usi diversi dello stesso oggetto (FVG), invece del solito schema
sweep→FVG→ingresso.

## 1. Draw on Liquidity: l'FVG come calamita per il prezzo

Primo uso: i gap possono diventare "calamite" per il prezzo — si usa la posizione dell'FVG per
anticipare dove il prezzo potrebbe ritracciare o dove si trova una zona di liquidità. Lo schema
mostra due esempi: un FVG rialzista durante un impulso che poi "attira" il prezzo di ritorno
verso il basso, e viceversa. Concettualmente coincide con `fvg_detector()` già esistente —
nessuna novità nel rilevamento, solo nell'interpretazione come "target" invece che come "zona di
ingresso".

## 2. Continuation Models: l'FVG come conferma di continuazione

Secondo uso: "i movimenti forti lasciano gap dietro di sé. Quando quei gap reggono (il prezzo
non li chiude/riempie), confermano la continuazione" del trend. Nello schema, il prezzo rimbalza
esattamente sul bordo superiore dell'FVG e prosegue nella direzione originale — l'FVG funziona
come filtro di conferma che il movimento è ancora valido, non come punto di inversione.

## 3. Refine Entries: l'FVG di timeframe inferiore per precisione d'ingresso

Terzo uso: "Il prezzo ritraccia in un FVG di timeframe inferiore (LTF)? Il tuo setup di ingresso
di precisione potrebbe formarsi." Stessa logica multi-timeframe già nota (cercare un FVG su un
timeframe più basso dentro una zona già identificata sul timeframe superiore) per affinare il
punto di ingresso — nessun elemento nuovo rispetto a `power-of-timeframe-flow.md`.

## 4. Elemento nuovo: Reversal Models — Failed FVG / Inverse FVG (IFVG)

Questo è il contributo originale del post, non ancora documentato nello studio ICT. Un FVG che
viene "disrespected" (il prezzo lo attraversa completamente invece di rispettarlo come zona di
reazione) **non sparisce**: si trasforma in un **Inverse FVG (IFVG)** — la stessa zona di prezzo
cambia polarità e diventa un livello di reazione nella direzione opposta. Didascalia esplicita:
"Gap Disrespected? Watch for the Market to Flip." Nello schema, un FVG ribassista (durante un
movimento discendente) viene attraversato dal basso verso l'alto, e la stessa zona di prezzo
(ora etichettata "IFVG") diventa supporto per la ripresa rialzista successiva.

Questo è concettualmente molto simile al Breaker Block (`breaker-block-definizione-operativa.md`:
OB fallito che cambia ruolo), ma applicato a un FVG invece che a un Order Block: "un FVG fallito
diventa spesso il miglior livello della giornata" (citazione da un commento sotto il post, in
linea con la slide).

**Perché serve**: `analista_ict.py` ha `fvg_detector()` ma **non ha un concetto di IFVG** — non
rileva quando un FVG già individuato viene attraversato completamente dal prezzo e quindi
"capovolto" in un livello di reazione opposto. È una lacuna analoga a quella del Breaker Block,
ma sul Fair Value Gap invece che sull'Order Block.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Scrivere una funzione `inverse_fvg_detector()` che, dato un FVG già rilevato da `fvg_detector()`,
verifichi se il prezzo lo attraversa completamente (lo "disrespecta") e marchi quella stessa
zona come IFVG attivo nella direzione opposta — stesso principio del Breaker Block applicato agli
FVG, riusando la logica di "fallimento e cambio di ruolo" già pianificata per
`breaker_block_detector()` in modo che le due funzioni condividano la stessa base.
