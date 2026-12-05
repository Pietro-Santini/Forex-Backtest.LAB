# The Best Reversal Patterns (setup rialzista e ribassista: sweep + CISD/OB)

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **6 slide**, pubblicato
**27 aprile 2026** (data da `../_BROWSER_BLOCCO_A.md`). Titolo/caption del post: «ICT The Best Reversal
Patterns». **Estrazione per scansione immagine**: screenshot di ogni slide (1905x2540 px dalla pagina
embed del post) e lettura del testo dentro l'immagine. Nessuna immagine salvata nel repo, nessun
caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DXo3c-NEmgM/ — carousel di **6 slide** (il bottone "Avanti" scompare
dopo la sesta; la scheda browser precedente ne contava 1), slide 1..6 lette per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «THE BEST REVERSAL PATTERNS» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENT
  - Top Reversal Patterns Every Trader Should Know
  - Bearish Reversal Setup
  - Bullish Reversal Setup».
- **Slide 3**: «BULLISH REVERSAL SETUP
  - Price moves into a discount zone where buying interest exists.
  - Creates a short-term swing low near the level.
  - Liquidity below that low gets taken.
  - Price then shifts direction and closes above prior bearish candles.
  - That zone becomes support and drives price upward.»
  (grafico: **CISD/OB**, **Discount Array**).
- **Slide 4**: «BEARISH REVERSAL SETUP
  - Price moves into a premium zone where selling interest exists.
  - Creates a short-term swing high near the level.
  - Liquidity above that high gets taken.
  - Price then shifts direction and closes below prior bullish candles.
  - That zone becomes resistance and pushes price downward.»
  (grafico: **Premium Area**, **CISD/OB**).
- **Slide 5**: «TOP REVERSAL PATTERNS EVERY TRADER SHOULD KNOW
  - Simple, powerful, and built to catch reversals early.»
  (grafico: **Sweep**, **Discount Array**, **CISD/OB** — lo schema completo: discesa in un'area di
  sconto, sweep del minimo, risalita che chiude sopra le candele ribassiste, zona CISD/OB).
- **Slide 6 (chiusura)**: «FOLLOW @ICT FOR MORE KNOWLEDGE».

## Regole operative

1. **Il pattern è il ribaltamento speculare di uno schema unico**: zona scontata/premium → swing →
   presa di liquidità → cambio di direzione con chiusura oltre le candele precedenti → la zona
   diventata supporto/resistenza spinge il prezzo. Bull e bear sono la stessa regola letta al contrario.
2. **Prima condizione: la zona**. Rialzista: prezzo in una **discount zone** («dove esiste interesse
   d'acquisto»). Ribassista: prezzo in una **premium zone** («dove esiste interesse di vendita»).
   Non è un ritracciamento qualsiasi: è premium/discount (già collegato in
   `../liquidity-premium-discount.md`).
3. **Seconda condizione: lo swing**. Nella zona si forma uno **swing low di breve termine** (o swing
   high nel caso bear): è il punto attorno a cui si raccoglierà la liquidità.
4. **Terza condizione: la liquidità**. La liquidità **sotto quel minimo** viene **presa** («Liquidity
   below that low gets taken», nel grafico: **Sweep**). È lo step che distingue il reversal dal
   semplice ritracciamento.
5. **Quarta condizione: la conferma di cambio di stato**. Il prezzo **gira e chiude sopra le candele
   ribassiste precedenti** (nel bear: sotto le candele rialziste). È il CISD — il post lo sintetizza
   nell'etichetta **CISD/OB** sul grafico.
6. **La zona che resta è CISD/OB**: diventa il **supporto** (bear: resistenza) che «spinge» il prezzo
   nella nuova direzione — è la zona d'ingresso/gestione, non un livello da attraversare.
7. **Caratteristica dichiarata**: «simple, powerful, and built to catch reversals early» — il modello
   è pensato per prendere il rovesciamento presto, quindi **il rischio è l'ingresso anticipato**.

## Invalidazioni / cosa scarta

- **Prezzo fuori da discount/premium**: senza la zona, manca la condizione 1 (un reversal a metà range
  non è il pattern).
- **Nessuno swing di breve termine nella zona**: niente swing, niente liquido da prendere.
- **Liquidità sotto il minimo non presa**: il modello richiede lo sweep; se il prezzo gira senza
  prendere la liquidità, non è il pattern descritto.
- **Nessuna chiusura oltre le candele precedenti**: la conferma CISD manca → non è avvenuto il cambio
  di stato.
- **Rottura della zona CISD/OB dopo l'ingresso**: se il supporto (o la resistenza) costruito dal
  pattern non regge, l'ipotesi di reversal cade (il post la dà per buona: «becomes support and drives
  price upward», quindi va misurato quanto regge).

## Timeframe / sessione

- **Nessun timeframe dichiarato** e **nessuna sessione/killzone**: il pattern è definito da zone
  (premium/discount), swing, liquidità e chiusure — non dal tempo. I grafici non hanno etichette.
- I concetti di «discount/premium» rimandano a un range di riferimento (dealing range) che il post
  non definisce: in laboratorio va agganciato al range usato dagli altri studi (daily/asian range).

## Cosa misurare / come verificarlo

- Ricostruire la catena in codice: (1) prezzo in discount (o premium), (2) swing di breve termine,
  (3) sweep della liquidità sotto/sopra quello swing, (4) chiusura oltre le candele precedenti di
  segno opposto, (5) zona CISD/OB. Contare le catene complete.
- **Il test della conferma**: quante volte la chiusura oltre le candele precedenti anticipa davvero il
  reversal, e quante volte è un falso (prezzo che chiude oltre e poi continua). È il pezzo più
  misurabile del post.
- **Lo sweep è necessario?** Confrontare i setup con sweep rispetto a quelli senza sweep ma con la
  stessa sequenza di chiusure: quanto conta la liquidità.
- **La zona tiene?** Dopo l'ingresso sulla zona CISD/OB, misurare quanto spesso il prezzo torna a
  romperla (falso reversal) e con che profondità.
- Separare bull e bear: simmetria reale o uno dei due lati è più affidabile (il post li presenta
  identici).
- Definire il «range» per premium/discount e misurare la sensibilità del pattern a quella scelta.

## Collegamento ai moduli / altri studi

- `../liquidity-premium-discount.md` — **questo post è referenziato lì** (sequenza
  premium/discount → sweep → shift → CISD/OB): da aggiornare con rinvio a questo file, che ne è la
  prima lettura delle slide.
- `../liquidity-sweep-and-run.md`, `../fake-reversals-liquidity-trap-conferme.md` — lo sweep e la sua
  conferma.
- `../mss-valido-quattro-criteri.md`, `../liquidity-imbalance-step-by-step-1min.md` — il cambio di
  stato (CISD) e i suoi criteri.
- `../bpr-balanced-price-range.md`, `../breaker-block-definizione-operativa.md` — l'OB dentro la zona.
- `../entry-module-must-learn.md` (e `ocr/DgfPZpoko3D-entry-module-ssl-mss-fvg.md`) — la stessa
  famiglia «liquidità → shift → FVG», con l'FVG esplicito.
- `../judas-swing.md` — il falso movimento notturno come generatore di liquidità da prendere.

## Limiti di questo appunto

- **6 slide, nessun numero**: nessun timeframe, orario, stop, target, size. Gli unici riferimenti
  quantitativi qualitativi sono «discount/premium» e «short-term swing».
- Il post **non nomina** i pattern (dice «the best reversal patterns» ma non fa un elenco): i
  "pattern" sono i due setup descritti, non una lista di formazioni.
- Lo slide 5 è di sintesi (grafico + una riga): non aggiunge regole oltre a quelle degli slide 3-4.
- Verifica visiva fatta sullo slide 5 (controllo che non contenesse un elenco mancante) e sugli slide
  3-4; gli altri letti con OCR locale e controllati a campione.