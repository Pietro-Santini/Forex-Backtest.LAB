# Mastering Liquidity Sweeps — Complete Guide (le 4 forme dello sweep)

Appunti originali (parole mie), letti il 4 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), ID `DTkaethjOPv`,
pubblicato **16 gennaio 2026** (data letta nel pannello del post: "16 gennaio").
**Estrazione per scansione immagine**: screenshot di ogni slide + lettura diretta dell'immagine.
Nessuna immagine salvata nel repo, nessun caption copiato.

Fonte: https://www.instagram.com/p/DTkaethjOPv/
Titolo del post (caption): *"Complete guide Mastering Liquidity sweep"* — hashtag
`#trading #ict #charts #forex fx xauusd bitcoin trader icttrading ictconcepts`.
Carousel: **7 slide**, lette tutte il 4 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

### Slide 1 — Copertina
"COMPLETE GUIDE / MASTERING / LIQUIDITY SWEEPS" — firma `@ICT`.

### Slide 2 — Ricerca (nessun testo, solo grafico)
Quattro candele verdi e tre rosse dentro una **zona grigia orizzontale** con una linea tratteggiata
sotto: è lo schema base del livello di liquidità che viene preso. Nessuna etichetta, nessuna
scritta. Serve come esempio visivo introduttivo di "liquidità attaccata".

### Slide 3 — "LIQUIDITY SWEEP"
> "A liquidity sweep occurs when we trade to a swing point and then immediately reverse in the
> other direction creating a wick of respect."

Grafico: "Swing High" sulla cima, "Liquidity Sweep" sul movimento che sfonda il massimo con
un'ombra e poi inverte con candele rosse verso il basso.

### Slide 4 — "LIQUIDITY RUN"
> "A liquidity run occurs when price trades through a swing point and continues in the same
> direction creating a body of disrespect."

Grafico: "Swing High" superato con una gamba rialzista che **continua** nella stessa direzione
(label "Liquidity Run") — corpi pieni, non ombre.

### Slide 5 — "ORDER FLOW SWEEP"
> "This is the most typical form of a 'turtle soup' setup. In this case, a Fair Value Gap (FVG)
> gets partially filled, then price moves in the direction of the prevailing trend before
> reversing back to sweep the high or low created within the FVG."

Grafico: etichetta "fvg" sul vuoto; una candela attraversa la zona e poi inverte.

### Slide 6 — "CANDLE HIGH / LOW SWEEP"
> "This occurs when the first candle that reacts off the FVG closes within the gap. The next
> candle then takes out the high or low of the first candle before continuing in the direction
> of the trend. Typically, it closes outside the FVG."

Grafico: "FVG" su una zona orizzontale con piccole candele, prima la reazione dentro il gap,
poi la rottura del massimo/minimo della prima candela.

### Slide 7 — Chiusura
"FOLLOW @ICT / FOR MORE KNOWLEDGE".

## Regole operative (la tassonomia delle slide)

Il post è una **tassonomia**, non una checklist: separa in 4 casi ciò che in laboratorio oggi
è un unico "sweep".

1. **LIQUIDITY SWEEP (il caso base)**: il prezzo arriva allo swing point, poi **inverte subito**
   nella direzione opposta. Il segno distintivo è il **wick of respect** — l'ombra, non il corpo.
   Regola dura: **il corpo non deve chiudere oltre lo swing point**; se chiude, non è uno sweep.
2. **LIQUIDITY RUN**: il prezzo attraversa lo swing point e **continua nella stessa direzione**.
   Segno distintivo: **body of disrespect** — corpi pieni. È il caso opposto allo sweep ed è il
   modo in cui lo slide dice "questo NON è uno sweep": se c'è run, non c'è sweep.
3. **ORDER FLOW SWEEP** (il «turtle soup» classico): sequenza obbligata in 4 passi —
   (a) l'FVG viene **riempito solo parzialmente**, (b) il prezzo riprende la **direzione del trend
   prevalente**, (c) poi **inverte**, (d) e va a spazzare il **massimo o minimo creato dentro
   l'FVG**. Lo sweep è quindi *interno* all'FVG, non sul vecchio swing point esterno.
4. **CANDLE HIGH / LOW SWEEP**: (a) la **prima candela** che reagisce sull'FVG **chiude dentro
   il gap**; (b) la **seconda candela** spazza via il massimo o il minimo della prima; (c)
   normalmente la candela **chiude fuori dall'FVG**. Condizione forte (vera/falsa, misurabile):
   "prima candela chiude dentro il gap" + "seconda candela prende il massimo/minimo della
   prima" + "chiusura fuori dal gap".

## Invalidazioni / cosa scarta

- **Corpo oltre lo swing point** → è un *liquidity run*, non uno sweep: il caso 1 decade.
- Nessuna **inversione immediata** dopo il tocco dello swing point → non è uno sweep.
- FVG **completamente** riempito prima del movimento di ritorno → l'Order Flow Sweep richiede il
  riempimento **parziale**: con riempimento totale la regola della slide 5 cade.
- Nell'Order Flow Sweep, se l'inversione **non** spazza il massimo/minimo interno all'FVG → il
  pattern non è completo.
- Nel Candle High/Low Sweep: la seconda candela che **non** prende il massimo/minimo della
  prima, o che chiude **dentro** il gap, → tipicità dichiarata violata.
- Il post non indica **stop, target, size, numero di barre, sessione, strumento, né timeframe**
  su nessuna slide: è un manuale di classificazione, quindi per il laboratorio vanno fissati i
  parametri a monte.

## Timeframe / sessione

- **Nessun timeframe dichiarato** su nessuna delle 7 slide, e **nessuna killzone o sessione**.
- Il grafico della slide 3/4 usa candele di medio timeframe (corpi lunghi, ombre definite), ma
  non c'è scritta: **da non inferire**.
- Nei commenti sotto il post due follower chiedono esattamente questo: *"Time frame"* e *"Make
  one example vedio"* — il che conferma che il post non lo dice e che non è un dato noto.
- Per il laboratorio: da testare separatamente sui timeframe ≥ H1 (dove lo "swing point" è
  riconoscibile in modo stabile) e sui bassi timeframe (dove l'FVG è più frequente ma più
  rumoroso).

## Cosa misurare

1. **La frequenza dei 4 casi.** Contare, su un campione lungo, quante volte un tocco di swing
   point produce (a) sweep con inversione immediata (wick of respect), (b) run (body of
   disrespect), (c) Order Flow Sweep con FVG parzialmente riempito, (d) Candle High/Low Sweep.
   La slide 4 esiste proprio per dire che (b) **non** è (a): la metrica separata è il punto.
2. **Il discriminante wick vs corpo.** Misurare la distribuzione del rapporto
   ombra/corpo sulla candela che tocca lo swing point, e trovare la soglia che separa i casi
   (a) e (b). È la regola più oggettiva delle slide.
3. **Riempimento parziale vs totale dell'FVG** nei casi Order Flow: quanti FVG vengono riempiti
   < 50% e poi producono l'inversione con sweep interno. Ipotesi da verificare: il riempimento
   parziale è la condizione che rende il pattern, non un dettaglio.
4. **La chiusura della seconda candela fuori dal gap** (caso 4): quanto spesso accade e se
   predice meglio della sola "presa del massimo/minimo della prima candela".
5. **Direzione del trend prevalente**: nel caso Order Flow la slide richiede che il prezzo riprenda
   il trend prima di invertire — misurare quanti setup rispettano quell'ordine (riempimento →
   ripresa del trend → inversione) rispetto a quelli che invertono subito.

## Collegamenti nel repo

- `liquidity-sweep-vs-liquidity-run.md` — lo stesso tema sweep vs run, già presente: da
  confrontare con le definizioni delle slide 3-4 (sono coerenti: wick of respect vs body of
  disrespect).
- `internal-liquidity-order-block.md`, `hidden-order-block-due-fvg.md` — liquidità interna e
  rapporto OB/FVG, il terreno dei casi 3 e 4.
- `breaker-blocks-tipi-e-pattern.md`, `DU3FqroEuwF-finding-best-order-blocks-in-3-steps.md` —
  Order Block eBreaker Block, citati indirettamente dal caso «turtle soup».
- `london-open-model.md`, `liquidity-sweep-and-run.md` — lo stop hunt della killzone di Londra
  come applicazione del caso 1.

## Limiti e avvertenze

- Le slide danno **definizioni**, non soglie numeriche. "Partially filled", "immediately
  reverse", "typically closes outside" sono espressioni qualitative: in laboratorio vanno
  tradotte in numeri (es. riempimento < 50% dell'altezza del gap; inversione entro N barre).
- Il post non lega gli sweep a una **sessione** o a un **timeframe**: la scelta operativa resta
  del laboratorio.
- Nessuna prova statistica nelle slide: le 4 categorie sono una proposta concettuale, da
  verificare sui dati prima di usarla come filtro.