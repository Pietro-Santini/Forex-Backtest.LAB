# Imbalance ICT Concepts — FVG, IFVG, Volume Imbalance, Consequent Encroachment

Fonte: post Instagram pubblico **@ict** ("Inner Circle Trader" — didattica, non il trader
originale ICT), ID `DTaAqxTEuVX`, pubblicato il **12 gennaio 2026** (data letta nel
pannello laterale del post).
URL: https://www.instagram.com/p/DTaAqxTEuVX/
Caption (solo per identificare il post): *"Imbalance ICT Concepts"*.

Metodo: **apertura del carousel, screenshot di ogni slide e lettura diretta dell'immagine**
(12 slide, carousel completo: il tasto "Avanti" scompare dopo la slide 12). Nessuna
immagine salvata nel repo.

Nota tecnica: Instagram ha risposto con errore **HTTP 429** (rate limit) su tutte le
navigazioni dirette a `/p/<id>/?img_index=N` per questo post. Il carousel è stato quindi
aperto dalla griglia del profilo e fatto avanzare con il bottone "Avanti" del carousel.

## Testo delle slide (trascrizione dalle immagini)

### Slide 1 — Copertina
"IMBALANCE / ICT CONEPT" (così, con l'errore di battitura originale "CONEPT") — firma
`@ICT`.

### Slide 2 — FVG
Rettangolo con l'etichetta **"FVG"** e la scritta **"Fair Value Gap"** sotto. Tre candele
rosse in salita: il box copre il vuoto fra la prima e la terza candela.

### Slide 3 — FVG (verso opposto)
Rettangolo con l'etichetta **"FVG"** e **"Fair Value Gap"**. Tre candele verdi in discesa:
lo stesso schema, specchiato. Conferma che l'FVG è simmetrico (rialzista/ribassista).

### Slide 4 — "FVG Fail" / "Inverse Fair Value Gap"
Etichetta **"FVG Fail"** in alto dentro il box e **"Inverse Fair Value Gap"** sotto.
Il box è attraversato: dentro ci sono due candlie verdi e una rossa che scende sotto.

### Slide 5 — "FVG Fail" / "Inverse Fair Value Gap" (specchio)
Etichetta **"FVG Fail"** e **"Inverse Fair Value Gap"**. Due candele rosse sopra, una verde
e una rossa che scende. È lo schema inverso della slide 4.

### Slide 6 — SIBI
Etichetta **"Sell Side Imbalance / Buy Side Inefficiency. (SIBI)"** e **"SIBI"** dentro il
box. Due candele rosse in discesa: il box è sopra l'ultima candela rossa.

### Slide 7 — BISI
Etichetta **"Buy Side Imbalance / Sell Side Inefficiency. (BISI)"** e **"BISI"** dentro il
box. Due candele verdi in salita: il box è sopra l'ultima candela verde.

### Slide 8 — "GAP"
Un rettangolo con l'unica etichetta **"GAP"**. Due candele verdi, il box orizzontale
attraversa il corpo della prima: è il **gap** lasciato dalla candela di displacement
(la zona fra apertura e chiusura, non fra i corpi).

### Slide 9 — "VOLUME IMBALANCE"
Etichetta **"VOLUME IMBALANCE"** dentro il box. Una candela verde con il box che ne
attraversa il **corpo** a metà. È il vuoto dentro il corpo di una singola candela.

### Slide 10 — "CONSEQUENT ENCROACHMENT"
Etichetta **"CONSEQUENT ENCROACHMENT"** e **"50%"** con tre linee orizzontali attraverso
il box di equilibrio: la linea mediana è il **50%** della zona. Tre candele verdi sopra il
box, una candela verde dentro.

### Slide 11 — "CONSEQUENT ENCROACHMENT" (specchio)
Stessa struttura, candele rosse, **"50%"** e tre linee attraverso il box.

### Slide 12 — Chiusura
"FOLLOW @ICT / FOR MORE KNOWLEDGE".

## Regole operative (la tassonomia delle slide)

Il post elenca **sette concetti distinti** di imbalance. In laboratorio sono spesso ridotti
a un unico "FVG": il post li separa.

1. **FVG (Fair Value Gap)**: il vuoto **fra tre candele** — il box copre la zona fra la
   prima e la terza candela di una gamba di displacement (slide 2-3). È il concetto base
   già implementato in `fvg_detector()`.
2. **FVG Fail → Inverse Fair Value Gap (IFVG)**: l'FVG viene **attraversato** e non
   trattiene (slide 4-5). Il nome della slide è esplicito: *FVG Fail*. Il box diventa
   **Inverse FVG**, cioè una zona che ora funziona **al contrario** (da supporto a
   resistenza, o viceversa). È la definizione di IFVG.
3. **SIBI — Sell Side Imbalance / Buy Side Inefficiency**: il vuoto lasciato da una gamba
   **ribassista** (slide 6). Il box è sopra l'ultima candela rossa della discesa.
4. **BISI — Buy Side Imbalance / Sell Side Inefficiency**: lo stesso, sulla gamba
   **rialzista** (slide 7). Il box è sopra l'ultima candela verde della salita.
   SIBI e BISI sono la **stessa cosa** dell'FVG chiamata col nome della direzione:
   l'inutilità/l'inefficienza che resta dal lato opposto.
5. **GAP**: il vuoto **dentro il corpo di una candela** (slide 8), fra apertura e chiusura
   della candela di displacement. È più piccolo dell'FVG ed è il segnale più precoce.
6. **VOLUME IMBALANCE**: il vuoto dentro il corpo di una **singola candela**, marcato a
   metà corpo (slide 9). Il box attraversa la candela orizzontalmente.
7. **CONSEQUENT ENCROACHMENT**: la zona di equilibrio con la linea del **50%** (slide
   10-11). L'encroachment è l'entrata del prezzo dentro questa zona; il 50% ne è il
   riferimento centrale. È il livello su cui il prezzo "consegue" — riempie il vuoto fino
   a metà.

## Invalidazioni / cosa scarta

- Un FVG segnato su **due** candele invece di tre → il box non è un FVG (il post lo
  disegna sempre su tre candele).
- Un IFVG richiesto **senza** che il prezzo abbia attraversato l'FVG → se il prezzo non ha
  rotto il vuoto, è ancora un FVG, non un inverse. La slide 4-5 mostra il box **già
  attraversato**.
- SIBI/BISI attribuiti alla gamba sbagliata (SIBI su una gamba rialzista) → la sigla
  dichiara la direzione: invertirla è un errore di nome.
- Un "GAP" segnato fra i corpi di due candele invece che dentro il corpo di una → quello
  è un FVG, non un GAP.
- Consequent Encroachment: senza la linea del **50%** non c'è encroachment; il post lo
  segna in modo esplicito.
- Il post non indica **estensione** delle zone, né stop, target, size, timeframe, sessione
  o strumento.

## Timeframe / sessione

- **Nessun timeframe dichiarato** e **nessuna sessione/killzone** in nessuna delle 12
  slide. Nei commenti un follower chiede *"What if there is alternate FVGs instead of 1
  would there forms 2 or 3 FVGs then wich should be considered right?"* (domanda sui
  multipli FVG, senza risposta nel thread visibile) e un altro nota che una slide "is
  technically not possible" — segno che i grafici sono stilizzati, non esempi reali.
- Per il laboratorio: tutte le zone vanno verificate sui timeframe di lavoro già usati; il
  post non aggiunge vincoli.

## Cosa misurare

1. **I sette concetti sono distinti nei dati?** Contare quante volte uno stesso frame
   soddisfa contemporaneamente FVG, GAP, Volume Imbalance, SIBI/BISI. Se il GAP e il Volume
   Imbalance compaiono **sempre** dentro lo stesso FVG, il post li conta più volte e il
   numero reale di zone distinte è inferiore a sette.
2. **L'IFVG come filtro.** È la regola più operativa del post: un FVG che viene attraversato
   cambia segno. Misurare quante volte il prezzo, dopo aver attraversato un FVG, **torna**
   su quella zona e viene respinto (IFVG valido) rispetto a quante volte la riattraversa
   e continua. Metrica: tasso di rispetto della zona-EX-FVG.
3. **Il 50% del consequent encroachment.** Misurare se il riempimento del vuoto si ferma
   statisticamente al 50% della zona (la linea delle slide) invece che ai bordi. È
   l'unica soglia numerica del post.
4. **Il GAP dentro il corpo vs l'FVG fra tre candele**: quale dei due appare **prima** e
   quale predice meglio il ritorno del prezzo. Il GAP è più stretto, quindi più precoce ma
   più fragile.
5. **Ordinare le zone per tempo**: quante barre separano la comparsa del GAP, del Volume
   Imbalance, dell'FVG e del conseguent encroachment nella stessa gamba. Se l'ordine è
   stabile, dà una sequenza di ingresso.

## Collegamenti nel repo

- `DUlErY2kibh-the-best-fair-value-gap-complete-guide.md`,
  `DUqNqR-kkUS-liquidity-imbalance-step-by-step-p1.md`,
  `DUsyeteEoMA-fvg-failing-ecco-il-rimedio.md` — gli altri post su FVG e imbalance.
- `come-usare-fvg-bisi-sibi.md` — BISI/SIBI, già presente: da confrontare con le slide
  6-7 (il nome è lo stesso).
- `quattro-usi-fvg-e-ifvg.md` — IFVG: da verificare con la definizione "FVG Fail" delle
  slide 4-5.
- `liquidity-imbalance-step-by-step-1min.md` — la Parte 2 della guida liquidity +
  imbalance.
- `breaker-blocks-tipi-e-pattern.md` — breaker, concetto vicino all'IFVG (zona che cambia
  segno dopo la rottura).

## Limiti e avvertenze

- Le slide sono **senza testo**, solo etichette: le regole sono ricostruite dai disegni.
- Il termine "**encroachment**" non è spiegato nelle slide: la slide mostra solo la linea
  del 50%.Va verificato nel repository (potrebbe essere già definito in
  `killzones-orari-operativi.md` o in un altro studio ICT).
- Un commentatore osserva che una delle slide "is technically not possible": i grafici sono
  stilizzati, non esempi reali — da non trattare come casi storici.
- Nessuna prova statistica: è una tassonomia visiva, da verificare sui dati prima di usarla
  come filtro.