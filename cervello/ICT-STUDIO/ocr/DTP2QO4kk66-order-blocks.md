# Order Blocks — famiglia completa: OB, Breaker, Mitigation, Reclaimed, Rejection, Propulsion

Fonte: post Instagram pubblico **@ict** ("Inner Circle Trader" — didattica, non il trader
originale ICT), ID `DTP2QO4kk66`, pubblicato l'**8 gennaio 2026** (data letta nel pannello
del post; l'indice del repo conferma `2026-01-08T11:13:54Z`).
URL: https://www.instagram.com/p/DTP2QO4kk66/
Caption (solo per identificare il post): *"👁️ Order Blocks / Follow @ict for real trading
knowledge"* — 3549 "mi piace".

Metodo: **screenshot di ogni slide e lettura diretta dell'immagine**. 11 slide, carousel
completo (dopo l'undicesima il pulsante "Avanti" scompare). Nessuna immagine salvata nel
repository.

## Testo delle slide (trascrizione letterale dalle immagini)

### Slide 1 — Copertina
"ORDER BLOCKS / @ICT" — stessa grafica dei post del ciclo (il "Peaky Blinders" con la spada).

### Slide 2 — "BULLISH ORDERBLOCK"
Key Points:
> "Bullish Order block = Down move after which price pushed up."
> "A lot of market and limit orders are concentrated around the orderblock hence there should
> be a fast reaction from it."
> "Mean Threshold that is 50 percent of the total range of the orderblock should be
> respected."

Grafico: gamba di discesa, poi gamba di rialzo; zona grigia orizzontale sull'area del minimo
con la linea **"Mean Threshold"** a metà.

### Slide 3 — "BEARISH ORDERBLOCK"
Key Points:
> "Bullish Order block = Up move after which price pushed down."
> "A lot of market and limit orders are concentrated around the orderblock hence there should
> be a fast reaction from it."
> "Mean Threshold that is 50 percent of the total range of the orderblock should be
> respected."

Grafico: simmetrico — gamba di salita poi discesa, "Mean Threshold" a metà della zona.
**Refuso originale**: il primo bullet dice "Bullish" in una slide intitolata BEARISH (la
regola descritta è correttamente quella ribassista).

### Slide 4 — "BULLISH BREAKER"
Key Points:
> "Key Elements = Low - High - Lower Low - Higher High"
> "The lower low indicates a stop run and the higher high indicates strength in price action"

Grafico: quattro etichette in sequenza — Low, High, Lower Low, Higher High — con la zona
grigia (l'ex Order Block) tra il Low e il Lower Low.

### Slide 5 — "BEARISH BREAKER"
Key Points:
> "Key Elements = High - Low - Higher High - Lower High"
> "The higher high indicates a stop run and the lower low indicates weakness in price action"

Grafico: sequenza simmetrica — High, Low, Higher High, Lower High — con la zona grigia.

### Slide 6 — "BULLISH MITIGATION BLOCK"
Key Points:
> "Mitigation Blocks are formed when SSL isn't taken."
> "Price Forms a Higher High and then comes to fill the liquidity void. Possible entries here."
> "Difference between breaker and mitigation block."

Grafico: Low, High, Lower Low, Higher High con la zona grigia (stesso disegno del bullish
breaker, senza l'indicazione dello stop run).

### Slide 7 — "BEARISH MITIGATION BLOCK"
Key Points:
> "Bearish Mitigation Blocks are formed when BSL isn't taken."
> "Price Forms a Lower High and then comes to fill the liquidity void. Possible entries here."
> "Difference between breaker and mitigation block."

Grafico: High, Lower High, Low, Lower Low con la zona grigia.

### Slide 8 — "RECLAIMED ORDERBLOCK"
Key Points:
> "Reclaimed Orderblocks are used for Executions."
> "When Price has taken out a Higher Timeframe Orderblock then you can wait for the nearest
> orderblock reclaim to enter a trade."
> "Doesn't work good in isolation."

Grafico: due bande orizzontali sovrapposte — quella grigia etichettata **"Reclaimed
OrderBlock"** e quella rosa/rossa etichettata **"HTF Orderblock"**; il prezzo rompe la banda
inferiore (HTF) e poi ritorna a "rivendicare" la banda superiore.

### Slide 9 — "REJECTION BLOCK"
Key Points:
> "Bearish Rejection Blocks = Price runs the body of the candle and takes BSL."
> "Bullish Rejection Blocks = Price runs down the body of the candle and takes SSL."

Grafico: due mini-schema etichettati "Bearish" e "Bearish" (il secondo è il caso rialzista:
**ripetizione probabile della scritta originale**, refuso della slide, non errore di
trascrizione).

### Slide 10 — "PROPULSION BLOCK"
Key Points:
> "Propulsion Block is a block that has previously traded into ob and is now acting as
> support/resistance for price."
> "There should be a fast reaction from Propulsion block and the mean threshold should be
> respected."

Grafico: trend rialzista, zona grigia etichettata "Propulsion Block" e, sotto, l'area
etichettata "OB+" (l'Order Block originario).

### Slide 11 — Chiusura
"FOLLOW @ICT / FOR MORE KNOWLEDGE".

## Regole operative (la famiglia dei blocchi in 6 oggetti)

Il post è una **tassonomia dei blocchi**, non una checklist: sei oggetti con confini dichiarati.

1. **ORDER BLOCK (OB)** — ridefinito come **gamba**, non come candela singola: *rialzista =
   discesa dopo cui il prezzo risale; ribassista = salita dopo cui il prezzo ridiscende*. Nel
   laboratorio `order_block_detector()` marca invece l'**ultima candela di colore opposto**:
   la slide descrive un box più grande (tutta la gamba). Da verificare quale dei due box
   funziona meglio.
2. **MEAN THRESHOLD (regola numerica nuova)** — la soglia è il **50% del range totale
   dell'OB** e "should be respected". È l'unica soglia numerica dell'intero post: il prezzo
   deve reagire entro quella metà, non attraversarla. Da tradurre in: ingresso/validità solo
   se la reazione avviene sopra (OB rialzista) o sotto (OB ribassista) la metà del range.
3. **Reazione rapida** — "there should be a fast reaction from it": il blocco vale solo se il
   prezzo reagisce in fretta. Da metriizzare come "reazione entro N barre dal tocco".
4. **BREAKER BLOCK** — sequenza obbligata di 4 elementi. *Bullish*: **Low → High → Lower Low →
   Higher High**, dove il *lower low* è lo **stop run** e l'*higher high* è la **forza**.
   *Bearish*: **High → Low → Higher High → Lower High**, dove l'*higher high* è lo stop run e
   il *lower low* la debolezza. Il breaker è l'OB **dopo** che il prezzo lo ha attraversato
   spazzando la liquidità.
   **Nota del 5 dicembre 2026 (rilettura della slide 5):** il bullet dice alla lettera
   «Key Elements = High - Low - Higher High - Lower High», ma il **grafico etichetta
   l'ultimo estremo «Lower Low»** e il secondo bullet parla di «the lower low indicates
   weakness»: la slide è **internamente incoerente fra testo e figure** (lo stesso difetto
   degli altri refusi del carousel). La scelta operativa fra «Lower High» e «Lower Low»
   va decisa **misurando sui dati** quali sequenze producono inversione, non correggendo
   il post a intuito.
5. **MITIGATION BLOCK** — stessa forma del breaker ma **lo stop run non c'è**: si forma
   *"when SSL isn't taken"* (rialzista) / *"when BSL isn't taken"* (ribassista). Il prezzo fa
   l'*higher high* (o *lower high*) e poi torna a **riempire il liquidity void**; lì i
   possibili ingressi. La discriminante Breaker vs Mitigation è quindi **la liquidità oltre lo
   swing è stata presa o no**.
6. **RECLAIMED ORDER BLOCK** — livello di **esecuzione**, non di analisi: prima il prezzo deve
   aver rotto un **OB di timeframe superiore**, poi si entra al **reclaim dell'OB più vicino**.
  Avvertenza esplicita: *"doesn't work good in isolation"* — non è un segnale autonomo.
7. **REJECTION BLOCK** — definito dal **corpo** della candela, non dallo stoppino: *bearish =
   il prezzo corre lungo il corpo della candela e prende la BSL; bullish = corre giù lungo il
   corpo e prende la SSL*. È l'opposto della definizione "wick-based" già annotata in
   `order-block-breaker-rejection-confronto.md`: **discrepanza da misurare**.
8. **PROPULSION BLOCK** — un blocco **già scambiato** come OB che ora agisce da
   supporto/resistenza (secondo tocco). Vale la stessa regola: reazione rapida + mean
   threshold rispettata.

## Invalidazioni / cosa scarta

- **Mean threshold violata**: chiusura oltre il 50% del range dell'OB → il blocco non è
  rispettato, setup scaduto.
- **Nessuna reazione rapida** dal blocco → non è un blocco operativo (la slide la tratta come
  condizione, non come speranza).
- **Breaker senza stop run**: se il *lower low* (o l'*higher high*) che spazza la liquidità
  non c'è, il pattern è un Mitigation, non un Breaker — e vale il contrario.
- **Mitigation con liquidità presa**: se SSL/BSL viene preso, il caso ricade nella definizione
  di Breaker (le slide 6-7 lo dicono indirettamente con "differenza tra breaker e mitigation").
- **Reclaimed OB usato da solo**: la slide esclude l'uso isolato — senza prima la rottura di un
  OB HTF non c'è setup.
- **Rejection Block**: se il prezzo prende la liquidità con l'**ombra** invece che con il
  **corpo**, la definizione della slide 9 non è soddisfatta.
- Il post **non** indica stop, target, size, numero di barre, sessione, strumento o timeframe:
  i parametri vanno fissati a monte in laboratorio.

## Timeframe / sessione

- **Nessun timeframe dichiarato** su nessuna delle 11 slide, e nessuna killzone o sessione.
- Nei commenti sotto il post i follower chiedono esattamente questo: *"Sorry but which
  timeframe do you use when looking for these thresholds, if you are using trading view"* —
  conferma che il post non lo dice. Un altro chiede *"Can you explain more about rejection
  block?"*: anche quel pezzo resta non spiegato dall'autore nel thread visibile.
- Per il laboratorio: la definizione dell'OB come **gamba** richiede swing riconoscibili, quindi
  da testare sui timeframe medi/alti (≥ H1); il reclaim e il propulsion hanno senso anche su
  timeframe inferiori dentro una zona HTF.

## Cosa misurare

1. **OB-gamba vs OB-candela.** Ridisegnare lo stesso setup con i due box (gamba intera come
   dice la slide vs ultima candela opposta come fa `order_block_detector()`) e confrontare
   tasso di rispetto e reazione: è la differenza definizionale più grande del post.
2. **Mean Threshold al 50%.** Misurare, su campione lungo, quante volte il prezzo **rispetta**
   la metà del range dell'OB (reazione prima di attraversarla) e quante volte la attraversa e
   prosegue — separatamente per rialzisti/ribassisti e per ampiezza dell'OB. È la regola
   numerica da tradurre in soglia di ingresso.
3. **Reazione rapida**: distribuzione del numero di barre tra il tocco dell'OB e la reazione;
   fissare la soglia N oltre la quale il blocco è "scaduto".
4. **Frequenza della sequenza Breaker** (Low→High→Lower Low→Higher High e il simmetrico):
   quanto spesso ricorre e con quale esito; quanto spesso lo *stop run* (lower low / higher
   high) manca nei casi che il laboratorio marca oggi come breaker.
5. **Mitigation vs Breaker**: contare quanti OB falliti diventano breaker (liquidità presa) e
   quanti mitigation (liquidità non presa) — la slide dice che la differenza è esattamente
   questa, misurabile come vero/falso.
6. **Reclaimed OB**: tasso di successo dell'ingresso dopo "rottura di OB HTF + reclaim OB
   vicino", e quanto peggiora **senza confluenza** (la slide anticipa che da solo non
   funziona: verificarlo numerandolo).
7. **Propulsion Block (secondo tocco)**: quante volte un OB già testato una volta regge al
   secondo tocco rispetto al primo — se il secondo tocco è più affidabile, il propulsion è un
   filtro, non una zona nuova.
8. **Rejection Block corpo vs stoppino**: classificare le reazioni in "corpo attraverso la
   liquidità" (definizione del post) e "ombra attraverso la liquidità" (definizione già nel
   repo) e confrontare i due insiemi.

## Collegamenti nel repo

- `order-block-breaker-rejection-confronto.md` — confronto visivo OB/Breaker/Rejection già
  presente: la definizione di Rejection Block qui è **contraria** (corpo vs stoppino), da
  riconciliare.
- `breaker-block-definizione-operativa.md`, `mitigation-block.md` — le distinzioni
  Breaker/Mitigation già annotate: le slide 4-7 le confermano con la sequenza a 4 elementi e
  la regola "SSL/BSL non preso".
- `DWoYrqjEtR-spotting-fake-reversal-propulsion-block.md` (ocr/) — Propulsion Block: da
  confrontare con la definizione "blocco già scambiato" della slide 10.
- `dealing-range-pd-array-matrix.md` — la gerarchia delle PD array (breaker, mitigation,
  rejection nelle liste premium/discount): questo post è la fonte delle definizioni.
- `entry-models-fvg-ifvg-ob-breaker.md` — i 4 modelli di ingresso: qui la stessa famiglia con
  reclaimed e propulsion in più.
- `bearish-crt-cinque-zone-reazione.md` — Rejection Block e Breaker come zone di reazione.
- `DU3FqroEuwF-finding-best-order-blocks-in-3-steps.md`, `DTht1I3Esat-internal-liquidity-order-block.md`
  (ocr/) — altri due post sugli Order Block: stessa famiglia, definizioni da allineare.
- `DTaAqxTEuVX-imbalance-ict-concepts.md` (ocr/) — l'altra soglia numerica del ciclo (50% del
  Consequent Encroachment): la mean threshold è il secondo uso del 50%.

## Limiti e avvertenze

- Le slide danno **definizioni**, non soglie numeriche (tranne il 50%). "Fast reaction",
  "nearest orderblock", "should be respected" sono qualitative: vanno tradotte in numeri.
- Il post non lega i blocchi a una **sessione** o a un **timeframe**: la scelta operativa
  resta del laboratorio.
- I grafici sono stilizzati: da non trattare come esempi storici reali.
- Refusi originali conservati: "Bullish Order block" nella slide Bearish (slide 3), doppia
  etichetta "Bearish" nella slide 9.