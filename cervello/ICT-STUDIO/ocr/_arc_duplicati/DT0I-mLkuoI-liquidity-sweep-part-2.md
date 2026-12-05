# Liquidity Sweep (Parte 2/3) — basi, errore comune, MSS con e senza sweep

Fonte: post Instagram pubblico **@ict** ("Inner Circle Trader" — didattica, non il trader
originale ICT), ID `DT0I-mLkuoI`, carousel da **7 slide** (Parte 2 di una serie da 3:
la copertina è «LIQUIDITY SWEEP (PART : 2/3)» e la chiusura chiede un commento per la
Parte 3).
URL: https://www.instagram.com/p/DT0I-mLkuoI/
Caption (solo per identificare il post): *"If you observe my charts closely, you'll notice
one thing consistently, liquidity is hunted before the BOS. That's often a trap.🚀 Part 3
is going to be crazy🧨 Drop a comment if you're ready for Part 3"* — 9385 "mi piace",
hashtag: #trading #icttrading #ictconcepts #smc #forex #xauusd #bitcoin.

Metodo: **screenshot di ogni slide e lettura diretta dell'immagine** (slide scaricate
dall'embed del post una alla volta tramite il pulsante "Avanti" del carousel). Nessuna
immagine salvata nel repository. 7 slide, carousel completo verificato contando le
immagine distinte caricate dal carousel (7 URL CDN distinti, in ordine di scorrimento).

## Testo delle slide (trascrizione letterale dalle immagini)

### Slide 1 — Copertina
"LIQUIDITY SWEEP / (PART : 2/3)" — @ICT (immagine del cavaliere con spada, stesso stile
della Parte 1).

### Slide 2 — "TABLE OF CONTENTS"
> "Basics of Liquidity
> Common Mistake with Liquidity
> Don't Trade Like This: MSS
> Trade Like This: MSS
> Liquidity Sweep + MSS"

### Slide 3 — "BASICS OF LIQUIDITY"
> "Lack of displacement below the swing low or above the swing high is called as Liquidity
> Sweep."
> "To easily spot liquidity sweep, you need to know what is the direction of order-flow."
> "In a downtrend, liquidity sweeps is usually found upper side of the chart, means that
> above the swing highs points."
> "In a uptrend, liquidity sweeps is usually found lower side of the chart, means that
> below the swing low points."

### Slide 4 — "COMMON MISTAKE WITH LIQUIDITY IS"
> "A lot of traders just trading order-blocks, Fair value gaps, Breaker blocks with no
> logic at all related to the liquidity."

Grafico: Pattern di prezzi con l'etichetta **MSS** su un massimo di struttura, due linee
orizzontali (zona di liquidità) e due bloccolorati (verde sopra = zona di domanda/offerta,
rosa sotto). Nessuno sweep disegnato prima dell'MSS.

### Slide 5 — "DON'T TRADE LIKE THIS" — MSS
> "As we an see, the demand is failed. Why?"
> "Because it has no Liquidity Sweep before the upside market structure shift & pending
> Trendline Liquidity to hunt."

Grafico: stesso setup; la zona di domanda (blocco rosa in basso, con la sigla **s** su una
trendline) viene violata: il prezzo scende attraverso di essa. Il blocco verde della zona
attiva è sopra. Nessuno sweep del minimo prima dell'MSS rialzista.

### Slide 6 — "TRADE LIKE THIS" — MSS
> "As we an see, the demand is holding. Why?"
> "Because it has Clear Liquidity Sweep before to the upside market structure shift."

Grafico: stessa geometria della slide 5, ma con uno **sweep netto del minimo** (la wick
scende sotto il minimo precedente e rientra) prima della risalita; la zona di domanda
(rosa) regge e il prezzo sale nel blocco verde sopra.

### Slide 7 — Chiusura
"FOLLOW @ICT / IF YOU WANT PART 3 LIKE THIS POST & DROP A "🥷" IN COMMENTS" — @ICT.

## Regole operative

1. **Definizione di Liquidity Sweep usata dal post**: *mancanza di displacement* al di
   sotto del minimo di swing (o al di sopra del massimo di swing). Cioè il prezzo buca il
   minimo/massimo **senza spinta (displacement) oltre il livello** — la wick esce, il corpo
   no. È una definizione per **comportamento della candela**, non per semplice tocco del
   livello.
2. **La direzione dello sweep si legge dall'order-flow**: in downtrend gli sweep stanno
   **sopra** i massimi di swing (lato superiore del grafico); in uptrend stanno **sotto** i
   minimi di swing. Lo sweep è dalla parte opposta al trend: il mercato prende liquidità
   sopra per poi scendere, sotto per poi salire.
3. **Regola centrale del post (la sequenza obbligata)**: un **MSS (Market Structure Shift)
   rialzista è operabile solo se PRIMA c'è stato un liquidity sweep del minimo**. La
   slide 5 mostra il caso fallito (MSS senza sweep → la domanda non regge, anzi il trendline
   liquidity pendente resta da cacciare); la slide 6 mostra il caso valido (sweep netto →
   MSS → la domanda tiene).
4. **Errore comune denunciato**: commerciare order block, FVG e breaker block **senza
   nessuna logica di liquidità**. I blocchi da soli non sono un setup: serve il contesto
   di sweep.

## Invalidazioni / cosa scarta

- **MSS senza sweep prima**: è il caso "Don't Trade Like This" — il setup è invalidato a
  priori, anche se il blocco/FVG sembra pulito.
- **Displacement oltre il livello**: se il prezzo non si limita a una wick fuori dal minimo
  ma spinge con corpo oltre, per la definizione del post **non è** uno sweep (è rottura):
  cambia completamente la lettura.
- **Trendline liquidity pendente**: se resta liquidità da cacciare (la trendline della
  slide 5), il movimento non è concluso — la domanda fallisce proprio lì.
- Il post **non** dice in quanti candle misurare il "lack of displacement" (1 candela?
  chiusura? wick/corpo?), né quale timeframe, né quanto deve essere profondo lo sweep.

## Timeframe / sessione

- **Nessun timeframe dichiarato** in tutto il carousel. I concetti (swing high/low, order
  block, MSS) sono presentati in forma generica; le slide 5-6 usano un timeframe corto di pochi
  movimenti, ma senza indicarlo.
- **Nessuna sessione/killzone** nominata: la liquidità è trattata come swing-level
  liquidity, non come liquidity di sessione (PDH/PDL/Asia).
- Per il laboratorio: da agganciare a `killzones-orari-operativi.md` e
  `mappa-liquidita-pdh-pdl-sessioni.md` se si vuole ancorare a una sessione.

## Cosa misurare

1. **Sweep = wick senza displacement**: quantificare la definizione. Su un campione di
   rotture di swing low/high, classificare ogni evento in (a) wick oltre il livello con
   chiusura rientrata (sweep per il post), (b) chiusura oltre il livello (rottura/
   displacement). Misurare la frequenza delle due classi e l'esito successivo: quante
   volte dopo (a) arriva davvero un MSS nella direzione attesa.
2. **MSS con sweep vs senza sweep**: è il test chiave del post. Per ogni MSS rialzista/
   ribassista etichettare se era preceduto da sweep del minimo/massimo e misurare il
   tasso di successo delle due famiglie (atteso: con sweep migliore, ma **da verificare**,
   il post lo asserisce con due soli grafici).
3. **Zona di domanda/offerta dopo sweep**: nelle slide 5-6 la discriminante è se il blocco
   tiene o viene violato. Misurare, sui blocchi già identificati da `order_block_detector()`,
   il tasso di tenuta distinto per blocchi preceduti da sweep.
4. **Sweep vs trendline liquidity**: se la presenza di liquidità pendente (trendline non
   ancora cacciata) peggiora l'esito del setup failed della slide 5.
5. **Lato dello sweep rispetto al trend**: verificare la regola "in downtrend gli sweep
   stanno sopra i massimi, in uptrend sotto i minimi" classificando gli sweep per trend
   prevalente.

## Collegamenti nel repo

- `DT2t9fYElvx-liquidity-sweep-part-1.md` (ocr/) — **la Parte 1 della stessa serie**:
  da leggere insieme, questo post ne è il seguito diretto (stessa grafica, stessa
  numerazione).
- `DTFp6f8koTS-liquidity-sweep-vs-liquidity-run.md`, `liquidity-sweep-vs-liquidity-run.md`
  — la distinzione sweep/run: qui la definizione di sweep è per **assenza di
  displacement**, coerente con il "wick" descritto in quegli appunti.
- `DTht1I3Esat-internal-liquidity-order-block.md`, `DTP2QO4kk66-order-blocks.md`,
  `breaker-blocks-tipi-e-pattern.md` — order block, FVG e breaker block: il post li cita
  esplicitamente come gli strumenti che **da soli non bastano**.
- `come-usare-fvg-bisi-sibi.md` — i "Fair value gaps" citati nella slide 4.
- `DWlz6lSElMp-turtle-soup-liquidity-sweep.md` — lo sweep del minimo/massimo come
  innesco: stessa logica "liquidity hunted before" del caption.
- Nel codice: `order_block_detector()` e i rilevatori di FVG esistono già; **non** esiste
  un rilevatore di "sweep senza displacement" (wick oltre lo swing con chiusura
  rientrata), che è il pezzo mancante per applicare la regola delle slide 5-6.

## Limiti e avvertenze

- Il post **asserisce** la regola con due grafici stilizzati (stessa geometria, esito
  opposto): è una dimostrazione didattica, non un backtest. "The demand is holding/failed"
  non è quantificato.
- La definizione di sweep ("lack of displacement") non è operativa finché non si fissa
  la soglia: wick oltre il livello di quanto? chiusura dove? il post non lo dice.
- Serie incompleta: manca la Parte 3 (il post la promette nei commenti). Se comparirà un
  post «LIQUIDITY SWEEP (PART : 3/3)», va letto come chiusura del ragionamento.
- I grafici sono disegnati ad hoc per la slide: da non trattare come esempi storici reali.