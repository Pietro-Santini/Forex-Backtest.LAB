# D1 Bullish CRT Entry Model (sweep della candela daily + conferma M15)

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **7 slide**, pubblicato
**15 luglio 2026** (data da `../_BROWSER_BLOCCO_A.md`). Titolo/caption del post: «D1 Bullish CRT
Entry Model». **Estrazione per scansione immagine**: screenshot di ogni slide (1905x2515 px dalla
pagina embed del post) e lettura del testo dentro l'immagine. Nessuna immagine salvata nel repo,
nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/Da0LWjQCsM1/ — carousel di **7 slide** (il bottone "Avanti" scompare
dopo la settima; la scheda browser precedente ne contava 1), slide 1..7 lette per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «CRT / ENTRY MODEL» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENT
  - Complete Breakdown
  - Wait for the Daily Candle Sweep
  - Bullish Market Structure Confirmation
  - Bullish Trade Setup Example».
- **Slide 3**: «COMPLETE BREAKDOWN
  - Understanding CRT
  - Choosing the Right Timeframe
  - CRT Entry Conditions»
  (grafico: **PREVIOUS DAY LOW TAKEN!!**, **POI**).
- **Slide 4**: «WAIT FOR THE DAILY CANDLE SWEEP
  - The first step is to wait for a daily candle sweep followed by a close within the previous day's
    body.»
  (grafico: **CLOSE INSIDE / PREVIOUS DAY BODY**, **DAILY CANDLE GOT SWEEP**, **POI**).
- **Slide 5**: «BULLISH MARKET STRUCTURE CONFIRMATION
  - Look for a buy entry once the M15 chart confirms a bullish structure shift.»
  (grafico: **DAILY CANDLE GOT SWEEP**, **M15 TIMEFRAME**, **NEXT DAILY CANDLE**).
- **Slide 6**: «BULLISH TRADE SETUP EXAMPLE
  - Enter long after a confirmed M15 bullish structure shift, as illustrated in the chart example.»
  (grafico: **M15 TIMEFRAME**, **MSS**, **FVG**, **POI**).
- **Slide 7 (chiusura)**: «FOLLOW @ICT FOR MORE KNOWLEDGE».

## Regole operative

1. **Modello a due livelli**: il **Daily** decide *quando* (la candela daily spazzata + chiusura dentro
   il corpo del giorno prima), il **M15** decide *l'ingresso* (conferma della struttura).
2. **Passo 1 — lo sweep**: aspettare che la candela daily **spazzi** il minimo (o il livello) del giorno
   precedente: nel disegno «PREVIOUS DAY LOW TAKEN!!» / «DAILY CANDLE GOT SWEEP».
3. **Passo 2 — la chiusura**: dopo lo sweep, la candela daily deve **chiudere dentro il corpo della
   candela del giorno precedente** («close within the previous day's body» / «CLOSE INSIDE/PREVIOUS DAY
   BODY»). Lo sweep **con chiusura fuori** non è il modello: la chiusura dentro il corpo è la prova che
   la spazzata era una trappola, non una continuazione.
4. **Passo 3 — il POI**: sulla zona così definita si marca un **POI** (point of interest) da tenere
   osservato (compare sugli slide 3, 4 e 6).
5. **Passo 4 — conferma su M15**: si cerca l'ingresso long **solo quando il grafico M15 conferma uno
   shift di struttura rialzista** (MSS). Non si entra sul daily, si entra sul M15 **dopo** la conferma.
6. **Passo 5 — l'esempio**: l'ingresso long avviene dopo la conferma M15, con **MSS + FVG** marcati sul
   M15 come zone di lavoro (lo slide 6 mostra MSS, FVG e POI sovrapposti sul timeframe M15).
7. **Solo lato lungo** in questo post: la variante short (sweep del massimo del giorno prima + chiusura
   dentro il corpo + shift ribassista su M15) non è descritta, è solo il rovescio logico.

## Invalidazioni / cosa scarta

- **Nessuno sweep della candela daily** rispetto al giorno precedente: il modello non parte.
- **Sweep con chiusura fuori dal corpo del giorno prima**: la condizione dello slide 4 non è
  soddisfatta — nel caso rialzista, una chiusura sotto il corpo precedente significa rottura, non CRT.
- **Ingresso prima della conferma M15** (shift di struttura): il post è esplicito, «once the M15 chart
  confirms»; un ingresso sul solo sweep daily è anticipato.
- **Conferma M15 senza MSS/FVG** da usare come zona: l'esempio lavora su MSS + FVG, quindi una
  conferma "nuda" non ha zona.
- **POI non identificato**: se non è chiaro quale zona tenere d'occhio dopo lo sweep + chiusura, non
  c'è setup.

## Timeframe / sessione

- **Daily per il segnale** (sweep + chiusura dentro il corpo precedente), **M15 per l'ingresso**
  (shift di struttura). È una delle poche coppie timeframe dichiarate per nome nei post del blocco.
- **Nessuna sessione/killzone** indicata: il modello è legato alla **candela daily**, quindi
  all'apertura/chiusura di giornata (New York), non a un'ora precisa.
- Il riferimento temporale implicito è il **giorno precedente** (previous day), non la settimana.

## Cosa misurare / come verificarlo

- Ricostruire in codice: (1) daily che spazza il minimo del giorno prima, (2) chiusura daily dentro il
  corpo del giorno prima, (3) shift di struttura rialzista su M15 dopo quello sweep. Contare le
  occorrenze complete e la distribuzione oraria.
- Misurare la **regola della chiusura**: quante volte lo sweep avviene ma la chiusura esce dal corpo
  (falso CRT?) e come si comportano quelle giornate — è il test che separa "trappola" da "rottura".
- Misurare la **distanza temporale** tra lo sweep daily e la conferma M15: quante ore, quante
  sessioni, quante volte la conferma arriva il giorno dopo.
- Definire operativamente **MSS su M15**: rottura dell'ultimo swing alto M15 dopo il minimo? Misurare
  con e senza filtro displacement.
- Verificare se il **POI** del modello coincide con l'FVG/OB marcati sull'esempio (slide 6) o è un
  livello diverso: il post non lo definisce a parole.
- Confrontare questa variante "D1 + M15" con le note CRT già in repo (candela daily più corta, CRT
  dentro il corpo).

## Collegamento ai moduli / altri studi

- `../crt-daily-m15-chiusura-nel-corpo.md` — **lo stesso post**, letto in una sessione precedente
  (6 slide dichiarate, qui 7): da aggiornare con rinvio a questo file.
- `../amd-crt-tre-fasi.md`, `../crt-daily-m15-chiusura-nel-corpo.md` — CRT come famiglia di modelli.
- `../mss-valido-quattro-criteri.md`, `../liquidity-imbalance-step-by-step-1min.md` — la conferma su
  M15 (shift di struttura) e il displacement.
- `../fvg-setup-bias-premium-discount-m15.md`, `../quattro-usi-fvg-e-ifvg.md` — l'FVG sul M15.
- `../killzones-orari-operativi.md` — per collegare il "quando" (giorno daily) a un calendario di
  sessione, che questo post non dà.
- `../liquidity-sweep-and-run.md` — lo sweep del giorno prima come primo mattone.

## Limiti di questo appunto

- **7 slide, solo lato rialzista**, senza numeri: nessun orario, nessuno stop, nessun target, nessuna
  dimensione. Il POI e l'MSS non sono definiti a parole.
- Gli slide 3-6 sono grafici didattici con etichette (non dati storici).
- Verifica visiva fatta sugli slide 4 e 5 (quelli con le regole numero/a timeframe); gli altri letti
  con OCR locale e controllati a campione.