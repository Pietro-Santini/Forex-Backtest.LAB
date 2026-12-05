# Tipologie di Order Block: OB, Breaker, Mitigation, Reclaimed, Rejection, Propulsion

> **Verifica del 5 dicembre 2026 (seconda passata, slide 4-7 rilette una per una dalle immagini
> originali del carousel).** Due correzioni rispetto alla prima trascrizione, entrambe sulle slide
> Breaker/Mitigation: (1) lo slide 5 dice nel bullet «Key Elements = High - Low - Higher High -
> **Lower High**» (la prima passata aveva scritto «Lower Low»); (2) lo slide 6 disegna la sequenza
> Low → High → **Lower Low** → Higher High (la prima passata l'aveva invertita). Le correzioni
> sono annotate direttamente sotto, nelle voci delle slide 5 e 6. Resto del file invariato.

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), 11 slide, pubblicato
**8 gennaio 2026** (data verificata: `taken_at` 2026-01-08 e alt-text delle immagini
"Photo by Inner Circle Trader on January 08, 2026").
**Estrazione per scansione immagine** (screenshot di ogni slide + lettura diretta dell'immagine):
nessuna immagine salvata nel repo, nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DTP2QO4kk66/ — carousel di **11 slide** (verificato:
`carousel_media_count` = 11 e 11 puntini), slide 1..11 lette per intero il 5 dicembre 2026.
Titolo del caption: «📈 Order Blocks — Follow @ict for Real & Raw Trading knowledge».

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «ORDER BLOCKS» — firma `@ICT`.
- **Slide 2 — BULLISH ORDERBLOCK** — *Key Points*:
  «- Bullish Order block = Down move after which price pushed up.
   - A lot of market and limit orders are concentrated around the orderblock hence there should
     be a fast reaction from it.
   - Mean Threshold that is 50 percent of the total range of the orderblock should be
     respected.»
  Grafico: gamba di discesa, ultima candela ribassista chiusa in verde (l'OB), zona grigia con
  la linea «Mean Threshold» al centro, poi risalita.
- **Slide 3 — BEARISH ORDERBLOCK** — *Key Points*: il **primo bullet ripete per errore quello
  dello slide 2** («Bullish Order block = Up move after which price pushed down»), mentre gli
  altri due bullet sono identici (ordini concentrati + reazione veloce; Mean Threshold 50%).
  Grafico: gamba di rialzo, ultima candela rialzista chiusa in rosso (l'OB), zona grigia con
  «Mean Threshold», poi ribasso.
- **Slide 4 — BULLISH BREAKER** — *Key Points*:
  «- Key Elements = Low - High - Lower Low - Higher High
   - The lower low indicates a stop run and the higher high indicates strength in price action.»
  Grafico: Low → High → Lower Low → Higher High, zona grigia a metà.
- **Slide 5 — BEARISH BREAKER** — *Key Points* (trascrizione corretta il 5 dicembre 2026):
  «- Key Elements = High - Low - Higher High - **Lower High**
   - The higher high indicates a stop run and the lower low indicates weakness in price
     action.»
  Grafico: etichette High, Higher High, Low, **Lower Low** (l'ultimo estremo in basso).
  **Discrepanza interna al post** (come gli altri refusi del carousel): il bullet dice
  «Lower High» ma il grafico etichetta l'ultimo estremo «Lower Low», e anche il secondo
  bullet parla di «lower low» come debolezza. La slide è **internamente incoerente fra
  testo e figure**: la scelta operativa fra «Lower High» e «Lower Low» va decisa
  **misurando sui dati** quali sequenze producono inversione, non correggendo il post a
  intuito.
- **Slide 6 — BULLISH MITIGATION BLOCK** — *Key Points*:
  «- Mitigation Blocks are formed when SSL isn't taken.
   - Price Forms a Higher High and then comes to fill the liquidity void. Possible entries here.
   - Difference between breaker and mitigation block.»
  Grafico (corretto il 5 dicembre 2026): Low → High → **Lower Low** → Higher High, zona
  grigia sul rialzo finale (la sequenza era stata invertita nella prima trascrizione).
- **Slide 7 — BEARISH MITIGATION BLOCK** — *Key Points*:
  «- Bearish Mitigation Blocks are formed when BSL isn't taken.
   - Price Forms a Lower High and then comes to fill the liquidity void. Possible entries here.
   - Difference between breaker and mitigation block.»
  Grafico: High → Lower High → Low → Lower Low.
- **Slide 8 — RECLAIMED ORDERBLOCK** — *Key Points*:
  «- Reclaimed Orderblocks are used for Executions.
   - When Price has taken out a Higher Timeframe Orderblock then you can wait for the nearest
     orderblock reclaim to enter the trade.
   - Doesn't work good in isolation.»
  Grafico: una fascia rossa etichettata «HTF Orderblock», poi una zona grigia etichettata
  «Reclaimed Order Block» sopra, con freccia di risalita.
- **Slide 9 — REJECTION BLOCK** — *Key Points*:
  «- Bearish Rejection Blocks = Price runs the body of the candle and takes BSL.
   - Bullish Rejection Blocks = Price runs down the body of the candle and takes SSL.»
  Grafico: due pannelli «Bearish» / «Bearish».
- **Slide 10 — PROPULSION BLOCK** — *Key Points*:
  «- Propulsion Block is a block that has previously traded into ob and is now acting as
     support/resistance for price.
   - There should be a fast reaction from the Propulsion block and the mean threshold should
     be respected.»
  Grafico: zona grigia etichettata «Propulsion Block» con «OB+» alla base.
- **Slide 11 (chiusura)**: «FOLLOW @ICT / FOR MORE MORE KNOWLEDGE» («FOR MORE KNOWLEDGE»).

## Regole operative

1. **L'Order Block è l'ultima candela che chiude contro il movimento che poi si sviluppa**:
   rialzista = discesa → spinta su; ribassista = rialzo → spinta giù. In quella candela si
   concentrano ordini mercato e limite, quindi ci si aspetta una **reazione rapida**.
2. **Mean Threshold al 50% del range dell'OB**: il livello a metà dell'order block è la soglia
   da rispettare. Regola operativa: se il prezzo attraversa il 50% e chiude oltre, l'OB è
   debole/consumato; finché resta dentro la metà superiore (OB rialzista) o inferiore
   (OB ribassista), la reazione è valida.
3. **Breaker** = sequenza di 4 estremi con un ruolo preciso:
   - *Bullish*: **Low → High → Lower Low → Higher High**. Il Lower Low è la **caccia agli stop**
     (stop run), l'Higher High è la **forza** del movimento.
   - *Bearish*: **High → Low → Higher High → Lower Low**. L'Higher High è la caccia agli stop,
     il Lower Low è la **debolezza**.
   Quindi un breaker è un OB fallito "ribaltato": la zona che prima era supporto/resistenza
   cambia ruolo.
4. **Mitigation Block** = nasce quando la liquidità da un lato **non** viene presa:
   - *Bullish* (SSL non preso): il prezzo forma Higher High e torna a riempire il **vuoto di
     liquidità** → possibili ingressi lì.
   - *Bearish* (BSL non preso): Lower High → ritorno a riempire il vuoto → possibili ingressi lì.
   In pratica: il mitigation block sta **dentro** al range della gamba, non al suo estremo.
5. **Reclaimed Orderblock** = livello di **esecuzione**, non di analisi: si attende che il
   prezzo rompa un OB del **timeframe superiore** e poi si entra sul **reclaim** (ritorno e
   ripresa) dell'OB più vicino. Il post stesso avvisa: **non funziona bene da solo**.
6. **Rejection Block** = candela il cui **corpo** viene percorso e la liquidità dall'altro lato
   viene presa:
   - *Ribassista*: il prezzo corre nel corpo della candela e prende **BSL**.
   - *Rialzista*: il prezzo corre in basso nel corpo e prende **SSL**.
7. **Propulsion Block** = un OB **precedentemente già testato** che ora funziona da
   supporto/resistenza; anche qui serve reazione rapida e rispetto della Mean Threshold.

## Invalidazioni / cosa scarta

- OB attraversato oltre il **50% del proprio range** (Mean Threshold non rispettata) → il
  livello perde significato.
- Mitigation block **con** la liquidità già presa (SSL in un bull, BSL in un bear): viene meno
  la condizione di formazione.
- Reclaimed OB senza rottura preventiva di un OB del timeframe superiore → il segnale non esiste.
- Reclaimed OB usato **da solo** (il post lo esclude): senza conferma di struttura/livello è
  rumore.
- Rejection block senza **presa di liquidità** dal lato opposto al corpo → non è rejection.
- Il post **non** indica simboli, timeframe operativo, orari/sessione, dimensione, stop, target,
  numero di trade: è una tassonomia di zone, non un piano di esecuzione.

## Timeframe / sessione

- **Nessun timeframe dichiarato** in tutto il carousel. L'unico riferimento gerarchico è
  "Higher Timeframe Orderblock" nello slide 8 (il reclaim va letto contro un timeframe
  superiore), senza dire quale coppia usare.
- **Nessuna sessione/killzone** nominata. Le grafiche sono candele senza asse temporale.
- Da fissare in laboratorio: la coppia (lower/upper) su cui leggere OB, breaker, mitigation,
  reclaimed, propulsion, e se il Mean Threshold vada misurato sul corpo o sul range completo
  della candela.

## Cosa misurare / come verificarlo

- **Mean Threshold 50%**: per ogni OB toccato, misurare quante volte il prezzo reagisce prima
  del 50% e quante volte attraversa e chiude oltre. È la regola più facilmente codificabile
  (un confronto di prezzo con la metà del range dell'OB).
- **Reaction speed**: dopo l'ingresso nella zona, misurare il tempo alla prima reazione
  significativa (il post chiede "fast reaction" senza quantificarla: da definire la soglia,
  es. N barre).
- **Breaker vs Mitigation**: contare le occorrenze in cui la sequenza Low→High→Lower Low→
  Higher High (o lo speculare) è seguita da inversione, e separare i casi in cui la liquidità
  è stata presa o no: è il criterio che il post usa per distinguerli.
- **Reclaimed OB**: filtrando solo i casi con rottura di un OB HTF precedente, misurare il
  tasso di successo del reclaim più vicino vs. reclaim non preceduti da rottura HTF.
- **Rejection block**: quante candele "corpo percorso + liquidità presa" producono inversione
  entro N barre.

## Collegamento ai moduli / altri studi

- OB e filtri: `DU3FqroEuwF-finding-best-order-blocks-in-3-steps.md`,
  `breaker-blocks-tipi-e-pattern.md`, `order-block-breaker-rejection-confronto.md`,
  `mitigation-block.md`, `hidden-order-block-due-fvg.md`.
- FVG / vuoti di liquidità: `quattro-usi-fvg-e-ifvg.md`, `fvg-livelli-fill-ce-iofed.md`,
  `come-usare-fvg-bisi-sibi.md`, `DUlErY2kibh-the-best-fair-value-gap-complete-guide.md`.
- Liquidità e stop run: `liquidity-sweep-and-run.md`, `liquidity-hunt-before-bos.md`,
  `liquidity-traps-e-daily-bias.md`.
- Multi-timeframe: `timeframe-alignment-tabella-coppie.md`, `power-of-timeframe-flow.md`,
  `modelli-ingresso-4-ore.md`.
- Concetto mancante nel codice di oggi: il **Mean Threshold al 50% del range dell'OB** non
  esiste in `order_block_detector()`; è però una riga (metà fra high e low dell'OB). Anche la
  distinzione breaker/mitigation/reclaimed/propulsion non è codificata: sono tutte derivabili
  da sequenze di estremi + confronto con un OB del timeframe superiore.