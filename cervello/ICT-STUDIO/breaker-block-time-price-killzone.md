# Studio ICT — Breaker Block "alta probabilità": vincolo di Tempo + Prezzo nella Killzone

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DaxqpdtimWz/, titolo vero "One Setup that forms Everyday" (7 slide),
pubblicato il 14 luglio 2026, letto per intero il 2 dicembre 2026.

## Il principio guida: "Best Paired with Time and Price"

Questo post ribadisce lo schema sweep→MSS→FVG già noto (slide "The Setup": prende liquidità
sopra uno swing X, poi rompe al ribasso lasciando un FVG) e poi lo applica specificamente al
Breaker Block con una regola di filtro non ancora vista in questa forma esplicita: "I Breaker
Block ad alta probabilità si trovano dentro le Killzone, sia quella di Londra sia quella di New
York" — cioè il Breaker Block da solo non basta: serve che si formi **dentro una finestra
oraria precisa** (Time) **e** che la struttura di prezzo sia quella giusta (Price).

## Sequenza completa nell'esempio (dentro la New York Killzone)

1. **Inside a Killzone**: dentro la New York Killzone, si cerca un liquidity grab (sweep) sopra
   uno swing.
2. **After the Liquidity Grab**: si aspetta uno shift nella direzione opposta con displacement
   (MSS).
3. **Wait for price to go back into the Breaker Block**: il prezzo deve ritornare e rispettare
   il Breaker Block.
4. **High Probability Breakerblock = Breaker + FVG o BPR**: la condizione di "alta probabilità"
   esplicita in questo post è la sovrapposizione del Breaker con un FVG **oppure** con un BPR
   (Balanced Price Range, già nominato in `fvg-breaker-block-sell-entry.md`) — qui ribadito come
   criterio alternativo (FVG O BPR, non necessariamente entrambi).

**Perché serve**: conferma e specifica ulteriormente i 5 criteri di qualità del Breaker Block già
elencati in `breaker-block-definizione-operativa.md` (che includevano "FVG Overlap/Confluence"),
qui con l'aggiunta esplicita che la confluenza può essere un FVG oppure un BPR, e che la
posizione all'interno di una specifica Killzone (Londra o NY) è condizione necessaria, non solo
preferibile.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Nessuna funzione nuova: rafforzare la futura `breaker_alta_probabilita()` (già proposta in
`breaker-block-definizione-operativa.md`) aggiungendo un controllo esplicito "il Breaker si forma
dentro una finestra Killzone nota (Londra o NY)" come condizione necessaria, e accettare come
confluenza valida sia un FVG sia un BPR sovrapposto, non solo l'FVG.
