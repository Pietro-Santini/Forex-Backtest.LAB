# One Setup That Forms Every Day: ICT Breaker Block dentro la Killzone

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **8 slide**, pubblicato
**14 luglio 2026** (data da `../_BROWSER_BLOCCO_A.md`). Titolo/caption del post: «One Setup that forms
Everyday». **Estrazione per scansione immagine**: screenshot di ogni slide (1905x2381 px dalla pagina
embed del post) e lettura del testo dentro l'immagine. Nessuna immagine salvata nel repo, nessun
caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DaxqpdtimWz/ — carousel di **8 slide** (il bottone "Avanti" scompare
dopo l'ottava; la scheda browser precedente ne contava 1), slide 1..8 lette per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «ONE SETUP THAT FORMS EVERY DAY» — firma `@ICT`.
- **Slide 2**: «THE SETUP — This setup happens EVERY SINGLE DAY.» (grafico con etichetta **FVG**).
- **Slide 3**: «ICT BREAKER BLOCK
  - Best Paired with Time and Price.
  - High Probability Breaker Blocks are found inside the Killzones.
  - Either on London KZ or New York KZ.»
  (grafico: etichetta **Breaker**).
- **Slide 4**: «HOW TO IDENTIFY HIGH PROBABILITY BREAKER BLOCK?» (slide di passaggio, solo titolo).
- **Slide 5**: «INSIDE A KILLZONE
  - for example, New York Killzone, look for a liquidity grab.
  - (With Daily Bias Idea)»
  (grafico: etichetta **New York KZ**).
- **Slide 6**: «AFTER THE LIQUIDITY GRAB
  - look for Shift the opposite direction with displacement.»
  (grafico: **Shift**, **New York KZ**).
- **Slide 7**: «WAIT FOR PRICE
  - to go back into the Breaker Block. Price should respect it.
  - High Probability Breakerblock: With FVG, with BPR»
  (grafico: **Break + FVG**, **Shift**, **Sell Here!**, **New York KZ**).
- **Slide 8**: «PRICE SHOULD CONTINUE LOWER.
  - Target the nearest SSL lower.»
  (grafico: **Break + FVG**, **Shift**, **New York KZ**, **Sellside Liquidity**).

## Regole operative

1. **Il breaker block non è un pattern qualsiasi: è un pattern con orario.** Il post lo dice subito —
   «Best Paired with Time and Price» — e fissa la regola: i breaker ad alta probabilità si trovano
   **dentro le killzone**, in particolare **London KZ** o **New York KZ**. Fuori da quelle finestre il
   pattern perde il suo vantaggio.
2. **Serve un'idea di bias daily** prima di entrare: lo slide 5 lo scrive tra parentesi
   («With Daily Bias Idea») — il liquidity grab della killzone va interpretato nella direzione del
   bias, non da solo.
3. **Sequenza in 4 passi, nell'ordine**:
   1. **Liquidity grab** dentro la killzone (es. New York KZ): il prezzo prende la liquidità.
   2. **Shift nella direzione opposta con displacement**: dopo la presa, il mercato si gira con uno
      spostamento deciso (nel disegno: rottura + FVG).
   3. **Attesa del rientro nel breaker block**: non si entra sullo shift, si aspetta che il prezzo
      **torni dentro il breaker block** — «Price should respect it» (il breaker si comporta da
      resistenza/supporto).
   4. **Ingresso sul rispetto del breaker**, con il segnale marcato nel disegno («Sell Here!» nel caso
      corto illustrato).
4. **Filtro di qualità del breaker**: «High Probability Breakerblock: With FVG, with BPR» — il breaker
   utile è quello che **contiene anche un FVG** e meglio ancora **anche un BPR** (balanced price range).
   È un filtro cumulativo a due/tre condizioni, non una lista di alternative.
5. **Target**: il **più vicino SSL** sotto (sell-side liquidity), cioè la liquidità dall'altra parte
   del range — non un target arbitrario. «PRICE SHOULD CONTINUE LOWER» è la conseguenza attesa, non
   una regola.
6. **Casi inverso**: il post disegna il caso corto (sell); la versione long è il rovescio (liquidity
   grab in basso nella killzone, shift rialzista, rientro nel breaker, target il BSL più vicino).
7. «EVERY SINGLE DAY»: l'assicurazione è che il pattern sia frequente (una killzone al giorno), non che
   sia sempre vincente — va misurato.

## Invalidazioni / cosa scarta

- **Breaker block fuori dalle killzone** (o in una killzone diversa da London/New York): il post
  esclude esplicitamente che siano ad alta probabilità.
- **Nessun liquidity grab prima dello shift**: lo shift senza presa di liquidità non è il modello
  («After the liquidity grab, look for shift…»).
- **Shift senza displacement**: serve lo spostamento deciso, non una derivina lenta.
- **Breaker senza FVG**: il filtro «With FVG» manca → il breaker non è di quelli ad alta probabilità.
- **Breaker senza BPR** (se si applica il filtro completo): da scartare o declassare, dato che il post
  indica «with BPR» come caratteristica del breaker ad alta probabilità.
- **Prezzo che non rispetta il breaker al rientro**: se al ritorno nel breaker il prezzo attraversa
  invece di reagire, «Price should respect it» non è verificato → annulla.
- **Ingresso sullo shift senza aspettare il rientro**: il modello chiede esplicitamente di aspettare
  («Wait for price to go back into the Breaker Block»).
- **Target non sul più vicino SSL**: uscita arbitraria fuori modulo.

## Timeframe / sessione

- **Sessione obbligata**: **London Killzone** o **New York Killzone**. È il pezzo centrale del post
  ("Time and Price").
- **Bias daily** come contesto (menzionato, non definito).

Sul timing operativo il post non dà orari; in laboratorio vanno usate le killzone già definite in
`../killzones-orari-operativi.md`.
- **Timeframe dei grafici**: non etichettato (aspetto M15/M5 nei disegni).

## Cosa misurare / come verificarlo

- Definire la catena in codice: (1) dentro London/NY KZ, (2) liquidity grab, (3) shift opposto con
  displacement, (4) rientro nel breaker block, (5) ingresso, (6) target = SSL più vicino.
- **Il test più importante è il filtro killzone**: contare i breaker con e senza la condizione
  "dentro killzone" e confrontare il tasso di rispetto («price should respect it»). Il post lo dà per
  certo; è la prima cosa da verificare sui dati.
- **Filtro cumulativo FVG + BPR**: misurare separatamente "solo FVG", "solo BPR", "FVG+BPR" e "nessuno
  dei due": quante idee sopravvivono a ciascun livello e con che risultato.
- **L'attesa del rientro**: quante volte il prezzo torna nel breaker (ingresso eseguito) e quante
  volte corre via senza tornare. Confrontare con l'ingresso diretto sullo shift.
- **Target sul più vicino SSL**: distanza media in R e hit rate, rispetto a un target fisso (1:2, 1:3).
- Separare London KZ vs New York KZ: quale delle due killzone dà breaker migliori (il post dice
  «either», senza preferenza).

## Collegamento ai moduli / altri studi

- `../breaker-block-definizione-operativa.md`, `../breaker-block-time-price-killzone.md` —
  **questo post è la fonte della seconda nota**: da aggiornare con rinvio a questo file, che ne è la
  prima lettura delle slide.
- `../killzones-orari-operativi.md`, `../london-open-model-killzone.md` — le killzone come filtro.
- `../bpr-balanced-price-range.md` — il secondo filtro di qualità (BPR).
- `../fvg-setup-bias-premium-discount-m15.md`, `../quattro-usi-fvg-e-ifvg.md` — l'FVG dentro il breaker.
- `../liquidity-sweep-and-run.md`, `../liquidity-hunt-before-bos.md` — il liquidity grab come primo passo.
- `../mss-valido-quattro-criteri.md`, `../liquidity-imbalance-step-by-step-1min.md` — lo shift con
  displacement.
- `../liquidity-model-stop-losses.md` — per lo stop (il post non lo dice: va fissato, es. oltre il breaker).

## Limiti di questo appunto

- **8 slide, un solo esempio (corto)**, senza numeri: nessun timeframe, nessuno stop, nessun R,
  nessuna size. L'unico numero è «nearest SSL».
- Lo slide 4 è un titolo senza contenuto («How to identify high probability breaker block?»): la
  risposta è distribuita sugli slide 5-7, non elencata in uno slide.
- Verifica visiva fatta sugli slide 5 e 7 (quelli con le regole operative); gli altri letti con OCR
  locale e controllati a campione.
- «Sell Here!» nel disegno è il punto d'ingresso dell'esempio, non una regola di timing precisa.