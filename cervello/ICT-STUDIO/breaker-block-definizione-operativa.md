# Studio ICT — Breaker Block: definizione operativa completa (colma una lacuna già nota)

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DePC73bkiKQ/, titolo vero "Understanding Breaker Block" (6 slide),
pubblicato l'8 ottobre 2026, letto per intero il 1 dicembre 2026.

**Importante**: questo post è il più dettagliato finora letto sul Breaker Block, un rilevatore
già segnalato come mancante in `sette-fondamenta-ict.md` e in
`dealing-range-pd-array-matrix.md`. Qui la definizione si allarga con un processo operativo a 3
passi e 5 criteri di qualità, sufficienti per scrivere la specifica di un
`breaker_block_detector()`.

## 1. Definizione base (conferma quanto già noto)

"Un Breaker Block è un Order Block che è fallito, poi si è capovolto (flipped). Appare spesso
dopo uno shift strutturale e diventa una zona di reazione importante per il prezzo." Le due
varianti speculari: Bullish OB che fallisce → Bearish Breaker; Bearish OB che fallisce →
Bullish Breaker. Conferma la formula "OB fallito + BOS + retest = Breaker" già annotata in
`sette-fondamenta-ict.md`, qui con un processo a 3 passi più dettagliato (punto 2).

## 2. Elemento nuovo: il processo a 3 passi "Spotting the Breaker"

Questa è la sequenza operativa esplicita per riconoscerlo, slide per slide:

1. **Step 1 — identificare l'Order Block che fallirà**: si parte da un Order Block normale (nello
   schema, un Bearish OB già individuato con `order_block_detector()`).
2. **Step 2 — l'OB "fallisce"**: il prezzo rompe attraverso quell'Order Block invece di
   rispettarlo (nello schema, "Bearish order block gets fail here, now it will act as breaker
   block for bullish prices") — cioè il fallimento è definito come: il prezzo *supera* l'OB
   invece di reagire su di esso, e da quel momento l'OB cambia ruolo.
3. **Step 3 — il retest conferma il Breaker**: il prezzo torna indietro e tocca ("taps in") la
   stessa zona dell'ex-OB, ora Breaker, e da lì riparte nella nuova direzione ("now price has
   tapped in it and pumped up" nello schema).

**Perché serve**: questa è la specifica mancante per scrivere `breaker_block_detector()`. In
termini di pseudocodice: dato un Order Block rilevato da `order_block_detector()`, verificare
che (a) il prezzo lo attraversi completamente (fallimento, non semplice tocco), (b) segua un
Break of Structure nella direzione opposta all'OB originale, (c) il prezzo ritorni poi su quella
stessa zona di prezzo (retest) prima di proseguire — i tre controlli vanno fatti **in sequenza
temporale**, non come condizioni indipendenti.

## 3. Elemento nuovo: 5 criteri di "alta probabilità" per un Breaker

La slide "High-Probability Breaker Criteria" elenca condizioni aggiuntive che rendono un Breaker
più affidabile (non solo "esiste", ma "vale la pena tradarlo"):

1. **Higher Timeframe Key Level**: il Breaker si forma in corrispondenza di un livello di
   timeframe superiore (stessa idea vista in `mss-valido-quattro-criteri.md` per l'MSS).
2. **Liquidity Sweep al Key Level**: prima del fallimento dell'OB, c'è stato uno sweep di
   liquidità proprio su quel livello HTF.
3. **Clear Market Structure Shift**: il fallimento dell'OB è accompagnato da un MSS netto, non
   ambiguo.
4. **FVG Overlap / Confluence**: un Fair Value Gap si sovrappone alla zona del Breaker (stessa
   logica di confluenza OB+FVG già vista in `trade-with-the-flow-fibonacci-071.md`).
5. **Opposing Liquidity as the Target**: il target del trade è la liquidità opposta (es. Buy Side
   Liquidity se il Breaker è bullish), coerente con la regola generale "target = prossimo pool di
   liquidità" già nota.

**Perché serve**: questi 5 criteri sono esattamente il tipo di filtro di qualità che il motore
dovrebbe applicare DOPO aver rilevato un Breaker grezzo con la logica del punto 2, per distinguere
un Breaker "da manuale" da uno marginale — un secondo livello di filtro, non un rilevatore a sé.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

1. Scrivere `breaker_block_detector()` seguendo la sequenza a 3 passi del punto 2: OB rilevato →
   fallimento (attraversamento completo + BOS opposto) → retest della stessa zona. Usare come
   base `order_block_detector()` e `bos_detector()` già esistenti, aggiungendo la logica di
   "fallimento e capovolgimento di ruolo" che oggi manca.
2. Aggiungere sopra il rilevatore grezzo un filtro di qualità `breaker_alta_probabilita()` che
   applichi i 5 criteri del punto 3 (livello HTF, sweep precedente, MSS netto, FVG in
   sovrapposizione, liquidità opposta come target) per classificare i Breaker rilevati in
   "alta probabilità" vs "marginali", invece di trattarli tutti allo stesso modo.
