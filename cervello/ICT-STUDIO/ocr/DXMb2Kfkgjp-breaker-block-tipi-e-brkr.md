# ICT Breaker Block: concept, tipi (single/double pass), BRKR(-)/BRKR(+), setup bear e bull

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **9 slide**, pubblicato
**16 aprile 2026** (data da `../_BROWSER_BLOCCO_A.md`). Titolo/caption del post: «ICT Breaker Blocks
Simple yet Powerful». **Estrazione per scansione immagine**: screenshot di ogni slide e lettura del
testo dentro l'immagine (verifica visiva su tutte e 9 le slide + OCR locale). Nessuna immagine salvata
nel repo, nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DXMb2Kfkgjp/ — carousel di **9 slide** (il bottone "Avanti" scompare
dopo la nona; la scheda browser precedente ne contava 1 perché il testo era nelle immagini),
slide 1..9 lette per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «ICT BREAKER BLOCK» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENT
  - ICT Breaker Block Concept
  - Breaker Types
  - Bearish Breaker Block
  - BRKR
  - Bullish Breaker Block».
- **Slide 3**: «ICT BREAKER BLOCK CONCEPT — Everything You Need To Know» (grafico con etichetta
  **Breaker Block**).
- **Slide 4**: «BREAKER TYPES» — due pannelli:
  1. **Single Pass Breaker** (un solo passaggio: il breaker formato con un attraversamento);
  2. **Double Pass Breaker** (due passaggi, con il punto marcato sul secondo).
- **Slide 5**: «BEARISH BREAKER BLOCK» (grafico: **Stop Run**, **Swing Low**, due livelli
  **HTF Key Level**, **Bearish Breaker Block**).
- **Slide 6**: «BRKR» (grafico: **HTF Key Level** in alto, **Stop Loss**, **BRKR(-)**, **Entry**,
  **Target**, **BRKR(+)**, **HTF Key Level** in basso — la notazione meno/più indica il breaker
  ribassista/rialzista).
- **Slide 7**: «BULLISH BREAKER BLOCK» (grafico: **Swing High**, **Stop Run**, **Key Level**,
  **HTF Key Level**, **Bullish Breaker Block**).
- **Slide 8**: diagramma BRKR completo: **BRKR(-)** con **Target**, **BRKR(+)** con **Entry** e
  **Stop Loss**, delimitati da **HTF Key Level** sopra e sotto.
- **Slide 9 (chiusura)**: «FOLLOW @ICT FOR MORE KNOWLEDGE».

## Regole operative

1. **Notazione**: **BRKR(-)** = breaker **ribassista**, **BRKR(+)** = breaker **rialzista**. È la
   convenzione usata sugli slide 6 e 8.
2. **Anatomia (dai grafici)**: il breaker block nasce da uno **Stop Run** (la corsa che prende gli
   stop) contro un **Key Level** / **HTF Key Level**; il livello così rotto e superato diventa il
   breaker, che poi funge da zona di reazione al ritorno del prezzo.
3. **Caso ribassista (slide 5)**: si forma uno **swing low** (con stop run sotto), il prezzo rompe un
   **livello HTF**, e il blocco che resta («Bearish Breaker Block») è la zona da cui il prezzo torna a
   scendere. Il disegno mostra i due **HTF Key Level** (quello superiore, rotto, e quello inferiore,
   obiettivo).
4. **Caso rialzista (slide 7)**: lo specchio — **swing high** con stop run sopra, rottura del
   **Key Level**, e il «Bullish Breaker Block» come zona di ripartenza.
5. **Gestione (slide 6 e 8)**: attorno al breaker ci sono tre riferimenti espliciti:
   - **Stop Loss** sopra/sotto il breaker (nel disegno il breaker è attraversato: è il rischio);
   - **Entry** sul breaker (BRKR(+) nell'esempio rialzista);
   - **Target** dalla parte opposta, sull'altro **HTF Key Level** (BRKR(-) come zona target nel
     disegno).
   Quindi: **ingresso sul breaker, stop dall'altro lato, target sul livello HTF opposto** — non target
   arbitrari.
6. **Tipologia (slide 4)**, la regola di qualità del post:
   - **Single Pass Breaker** = un solo passaggio attraverso il livello;
   - **Double Pass Breaker** = due passaggi (il livello viene rotto, rioccupato e rotto di nuovo).
   Il post **non dice quale dei due sia migliore**: li elenca come tipi. Da verificare sui dati.
7. «Simple yet Powerful» (dal caption): il valore del post è la **semplicità** — pochi elementi
   (stop run, livello HTF, breaker) e una gestione legata ai livelli.

## Invalidazioni / cosa scarta

- **Breaker lontano da un livello HTF/key level**: nei disegni il breaker è sempre agganciato a un
  livello; senza quel riferimento manca il contesto.
- **Stop run assente**: il breaker nasce da una corsa contro gli stop; senza stop run non c'è il
  modello così come disegnato.
- **Ingresso non sul breaker**: la gestione degli slide 6 e 8 mette l'**Entry** sul breaker.
- **Stop dallo stesso lato del target**: lo stop e il target devono essere sui lati opposti del
  breaker (nel disegno: stop sopra BRKR(+) e target su BRKR(-), o viceversa).
- **Target non sull'HTF Key Level opposto**: uscita arbitraria fuori modulo.
- **Livello HTF non identificato**: senza i due livelli (quello rotto e quello opposto) manca sia il
  filtro sia il target.

## Timeframe / sessione

- **Nessun timeframe operativo dichiarato**; l'unico riferimento è **HTF** (Higher TimeFrame Key
  Level), cioè il breaker lavora su un timeframe e il livello chiave viene da uno superiore.
- **Nessuna sessione/killzone** in questo post (a differenza del post `DaxqpdtimWz`, che invece
  impone London/NY KZ per i breaker ad alta probabilità): qui il filtro è il **livello HTF**, non
  l'orario. Le due letture vanno confrontate in laboratorio.

## Cosa misurare / come verificarlo

1. **Tradurre BRKR(-)/BRKR(+)** in codice: breaker ribassista e rialzista come zone, e verificare
   quante zone si formano per timeframe.
2. **Single Pass vs Double Pass**: il confronto centrale che questo post abilita e non risolve —
   contare i due tipi e misurare il tasso di rispetto della zona. È un test pulito con etichetta certa.
3. **Il filtro livello HTF**: misurarne il peso (quanti breaker restano se si richiede un livello HTF
   nelle vicinanze?).
4. **La gestione a tre livelli**: ingresso sul breaker, stop dall'altro lato, target sull'HTF Key Level
   opposto. Misurare la distanza media in R fra ingresso→target e ingresso→stop (il rapporto che il
   disegno implica).
5. **Stop attraverso il breaker**: nel disegno lo stop è messo dall'altro lato del breaker, quindi la
   dimensione del rischio è grande: misurare quante volte lo stop viene preso prima del target (è il
   costo di questa gestione).
6. **Confronto con il breaker block "in killzone"** (`ocr/DaxqpdtimWz-breaker-block-in-killzone.md`):
   stesso pattern con filtro sessione invece del filtro HTF — quale filtro seleziona meglio?

## Collegamento ai moduli / altri studi

- `../breaker-block-definizione-operativa.md`, `../breaker-block-time-price-killzone.md` — le note già
  esistenti sul breaker block: **questo post è una delle fonti**, da aggiornare con rinvio a questo file.
- `ocr/DaxqpdtimWz-breaker-block-in-killzone.md` — il breaker block nelle killzone (stesso pattern,
  filtro diverso + FVG/BPR).
- `ocr/breaker-blocks-tipi-e-pattern.md` — tassonomia dei tipi: da verificare se copre già
  single/double pass.
- `../liquidity-sweep-and-run.md`, `../liquidity-hunt-before-bos.md`, `../liquidity-model-stop-losses.md`
  — lo stop run, la liquidità e lo stop.
- `../liquidity-premium-discount.md`, `../bpr-balanced-price-range.md` — i livelli HTF/key level come
  zona di riferimento.
- `../mitigation-block.md` — l'OB "classico" da cui il breaker si distingue.

## Limiti di questo appunto

- **9 slide quasi tutte grafici**: il testo è solo in copertina, indice e nei due slide titolo; le
  regole operative vanno lette dai disegni (etichette Stop Run, Swing Low/High, HTF Key Level, Stop
  Loss, Entry, Target, BRKR±).
- Il post **non sceglie** fra Single Pass e Double Pass e **non quantifica** nulla (nessun timeframe,
  nessun R, nessuna size).
- Verifica visiva fatta su tutte e 9 le slide (immagini lette direttamente) con OCR locale a supporto.