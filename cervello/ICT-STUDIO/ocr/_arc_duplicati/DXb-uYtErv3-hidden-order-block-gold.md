# Hidden Order Block: lo spazio fra due FVG consecutivi (metodo su XAUUSD)

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **8 slide**, pubblicato
**22 aprile 2026** (data da `../_BROWSER_BLOCCO_A.md`). Titolo/caption del post: «ICT Try this advanced
Order Block method on XAUUSD»; la copertina del carousel dice **GOLD TRADING STRATEGY** (verificato a
occhio: l'OCR locale leggeva "GO D"). **Estrazione per scansione immagine**: screenshot di ogni slide
(1905x2540 px dalla pagina embed del post) e lettura del testo dentro l'immagine. Nessuna immagine
salvata nel repo, nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DXb-uYtErv3/ — carousel di **8 slide** (la nona ripete la ottava:
sono 8; la scheda browser precedente ne contava 1 perché il testo era nelle immagini), slide 1..8 lette
per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «GOLD TRADING STRATEGY» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENT
  - Hidden Order Block Concept
  - Zone Between Two FVGs
  - Is Hidden OB Where Orders Sit?
  - Do Unfilled FVGs Act as Hidden OB?
  - Best Timeframes to Use
  - Lower Timeframe Refinement».
- **Slide 3**: «HIDDEN ORDER BLOCK CONCEPT
  - Finding a Hidden Order Block:
  - Look for a strong impulsive move up
  - Ensure two back-to-back FVGs are formed
  - These conditions together confirm a hidden Order Block».
- **Slide 4**: «ZONE BETWEEN TWO FVGS
  - A hidden Order Block forms in the space between two back-to-back FVGs.
  - To learn the logic and secrets behind using it, swipe ahead.»
  (grafico con etichetta **Hidden Orderblock**).
- **Slide 5**: «IS HIDDEN OB WHERE ORDERS SIT?
  - Observing the candles in this hidden Order Block, the first bearish candle sets a high, followed by
    the second bearish candle forming a lower low.
  - This shows price dropped before expanding higher.
  - That area is where hidden Order Block unfilled orders exist.»
  (grafico: **Hidden Orderblock**).
- **Slide 6**: «DO UNFILLED FVGS ACT AS HIDDEN OB?
  - As price approaches the hidden Order Block, it tends to react without completely filling the FVG.
  - Sometimes, the FVG remains untouched because the hidden OB causes an early reaction.»
- **Slide 7**: «BEST TIMEFRAMES TO USE
  - Optimal Timeframes for Hidden OB: 1H, 30M
  - Use lower timeframes to refine entries and confirm setups.»
  (grafico: **FVG**, **Hidden Orderblock between 2 back-to-back FVG's**, **FVG**).
- **Slide 8 (chiusura)**: «FOLLOW @ICT FOR MORE KNOWLEDGE».

## Regole operative

1. **Definizione**: l'hidden order block è lo **spazio fra due FVG consecutivi** (two back-to-back
   FVGs) creati da una **mossa impulsiva forte**. Non è una candela né un livello: è l'**intervallo fra
   due gap**.
2. **Condizioni (tre, cumulative, dallo slide 3)**:
   1. una **mossa impulsiva forte verso l'alto** (nel caso rialzista descritto);
   2. **due FVG consecutivi** formati in quella gamba;
   3. le due condizioni **insieme** confermano l'hidden order block — uno solo dei due elementi non
      basta.
3. **Perché "nascosto"**: l'order block classico è una candela; questo non si vede come candela, è
   nell'**intervallo fra i due FVG** — quindi va cercato fra le aree, non fra le candele.
4. **Dove stanno gli ordini (slide 5)**: dentro l'hidden OB, la **prima candela ribassista fissa il
   massimo**, la **seconda candela ribassista forma un minimo più basso**. Questa coppia mostra che il
   prezzo è **sceso prima di espandersi di nuovo verso l'alto**, e quell'area è dove stanno gli ordini
   non eseguiti dell'hidden OB. È la descrizione più operativa di tutto il post.
5. **Comportamento atteso al ritorno (slide 6)**: quando il prezzo torna verso l'hidden OB tende a
   **reagire senza riempire completamente l'FVG**. A volte l'FVG resta **intatto** perché l'hidden OB
   provoca una **reazione anticipata**. Conseguenza operativa: l'ingresso va messo **prima** che l'FVG
   venga riempito del tutto.
6. **Timeframe ottimali (dichiarati)**: **1H** e **30M**. Poi: usare i timeframe inferiori per
   **raffinare l'ingresso e confermare** i setup (è la sesta voce dell'indice, coperta dall'ultima
   riga dello slide 7 — non c'è uno slide dedicato).
7. **Strumento del post**: l'oro (caption "on XAUUSD"). Il metodo non è presentato come specifico
   dell'oro, ma è su oro che viene applicato.

## Invalidazioni / cosa scarta

- **Un FVG solo** (o due FVG non consecutivi): senza la coppia non c'è hidden OB.
- **Gamba senza impulso forte**: la prima condizione manca → la zona fra i due FVG non è un hidden OB.
- **Reazione solo dopo il riempimento completo dell'FVG**: il post dice che la reazione arriva **senza**
  riempire l'FVG; se il mercato attraversa e riempie tutto, il comportamento atteso non c'è.
- **Ingresso dopo il riempimento**: consequenza del punto precedente — l'ingresso ritardato perde la
  logica della "reazione anticipata".
- **Timeframe diversi da 1H/30M**: sono quelli dichiarati ottimali; usarne altri è una variante da
  testare, non la regola.
- **Struttura della coppia di candele assente** (la prima ribassista non fissa il massimo / la seconda
  non fa il minimo più basso): manca la prova che "price dropped before expanding higher".

## Timeframe / sessione

- **1H e 30M** come timeframe operativi dichiarati; i timeframe inferiori solo per rifinire e confermare.
- **Nessuna sessione/killzone** in questo post: l'oro è molto sensibile alla sessione di Londra/New
  York, ma il post non lo dice. Da testare in laboratorio (ipotesi, non regola del post).
- Il modello è descritto per il lato **rialzista** (impulso su, due FVG, reazione al ritorno); il lato
  corto è il rovescio (non descritto).

## Cosa misurare / come verificarlo

1. **Definire in codice "due FVG consecutivi"**: è la parte delicata (gap sovrapposti? adiacenti?
  toccanti?). Implementare le varianti e misurare quante zone producono.
2. **La regola della coppia di candele** (slide 5): prima candela ribassista = massimo dell'area,
  seconda = minimo più basso. È un criterio verificabile oggettivamente: contare quante zone lo
  soddisfano.
3. **Il comportamento "non riempie l'FVG"**: misurare, sui ritorni del prezzo, quanti finiscono con
  reazione prima del riempimento completo e quanti attraversano. È il test centrale del post.
4. **Il ritardo d'ingresso**: sull'FVG lasciato intatto, dove conviene entrare (estremo, equità, metà)?
  Il post dice "non riempie", quindi l'ingresso va messo all'inizio della zona: misurare il riempimento
  medio.
5. **1H/30M vs altri**: confrontare il tasso di reazione della zona su 1H e 30M rispetto a M15/H4, per
  confermare o smentire la scelta del post.
6. **Raffinamento sul timeframe inferiore**: misurare se l'ingresso rifinito su M5/M15 dentro la zona
  migliora il risultato rispetto all'ingresso "a zona" (è la sesta voce dell'indice, non sviluppata).

## Collegamento ai moduli / altri studi

- `../hidden-order-block-due-fvg.md` — **questo post è la fonte di quella nota**: da aggiornare con
  rinvio a questo file, che ne è la prima lettura delle slide (e conferma la definizione "spazio fra
  due FVG consecutivi").
- `../fvg-livelli-fill-ce-iofed.md`, `../fvg-setup-bias-premium-discount-m15.md`,
  `../quattro-usi-fvg-e-ifvg.md` — gli FVG, materia prima dell'hidden OB.
- `../bpr-balanced-price-range.md` e `ocr/DXhCK2mkuFf-balanced-price-range-bpr.md` — parente stretto:
  anche il BPR è una **sovrapposizione di due aree di squilibrio** (ma fra due FVG di segno opposto,
  non fra due FVG consecutivi). Confrontare le due definizioni è utile: sono due modi diversi di
  combinare gli squilibri.
- `../breaker-block-definizione-operativa.md`, `../mitigation-block.md` — l'OB "classico" da cui
  l'hidden OB si distingue.
- `../mss-valido-quattro-criteri.md` — l'MSS come contesto (il post non lo nomina, ma l'impulso forte
  è la stessa idea).

## Limiti di questo appunto

- **8 slide, un solo lato (rialzista)**, senza numeri oltre ai timeframe (1H/30M): nessuno stop, nessun
  target, nessuna size, nessuna sessione.
- La sesta voce dell'indice («Lower Timeframe Refinement») **non ha uno slide proprio**: è coperta da
  una riga dello slide 7 — discrepanza interna del post, registrata.
- Verifica visiva fatta sulla copertina (slide 1, titolo "GOLD TRADING STRATEGY" letto a occhio) e
  sugli slide 5 e 7; gli altri letti con OCR locale e controllati a campione.