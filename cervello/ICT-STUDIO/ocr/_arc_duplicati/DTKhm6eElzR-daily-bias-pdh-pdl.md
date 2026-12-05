# Daily Bias: definizione, metodo in 3 passi con PDH/PDL, tipi di bias

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), 8 slide, pubblicato
**6 gennaio 2026** (data verificata: `taken_at` 2026-01-06 e alt-text delle immagini
"Photo by Inner Circle Trader on January 06, 2026").
**Estrazione per scansione immagine** (screenshot di ogni slide + lettura diretta dell'immagine):
nessuna immagine salvata nel repo, nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DTKhm6eElzR/ — carousel di **8 slide** (verificato:
`carousel_media_count` = 8 e 8 puntini), slide 1..8 lette per intero il 5 dicembre 2026.
Titolo del caption: «👁️ Daily Bias — Follow @ict For Real Trading knowledge».

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «DAILY BIAS» — firma `@ICT`.
- **Slide 2 — WHAT IS DAILY BIAS & HOW IT HELPS ?**:
  «- Daily bias is the expected direction (Bullish/Bearish) of the market for the day based on
    key levels and market structure.
   - Daily bias helps to decide the direction for next day.
   - This build the discipline to stick to one direction.
   - This is well back-tested method which is more accurate than any other bias deciding method.
   - This method can be failed too.
   - Its more likely to help in catching the trades in the direction of trend & momentum.»
- **Slide 3 — HOW TO DECIDE DAILY-BIAS / Step 1**:
  «To find daily bias, start by marking the PDH & PDL, These levels helps you see where price
  might go next, whether it's likely to move up, down or it will stay in range.»
  Grafico: candela giornaliera con linea superiore «PDH» e linea inferiore «PDL».
- **Slide 4 — HOW TO DECIDE DAILY-BIAS / Step 2**:
  «After marking the PDH & PDL, wait to see where the current candle closes.
   If it closes above the high, the bias is bullish, and the next candle may target the PDH.
   Entry can be found only if price opens next day and goes down in opening session, and again
   crosses the same day open >>>»
  Grafico: chiusura sopra il massimo precedente, etichette «PDH (Target)» e «Close Above Previous
  High».
- **Slide 5 — HOW TO DECIDE DAILY-BIAS / Step 3**:
  «When price breaks above the PDH but closes back below PDH, this is called as sweep & it
  usually means the bias is bearish.
   Entry can be found only if price opens next day and goes down in opening session, and again
   crosses the same day open >>>»
  Grafico: rottura sopra PDH e chiusura sotto, etichette «Close Below PDH with Sweep»,
  «Find Entry», «PDL (Target)», «Next Candle is Bearish».
- **Slide 6 — TYPES OF BULLISH DAILY BIAS**:
  «If any pattern of first 2 pattern forms at day end, we plan & trade bullish trades only on
  next day.»
  Tre pannelli: **Bullish Bias**, **Bullish Reversal**, **Consolidation / No Clear Bias**.
- **Slide 7 — TYPES OF BEARISH DAILY BIAS** (stesso testo guida):
  «If any pattern of first 2 pattern forms at day end, we plan & trade bearish trades only on
  next day.»
  Tre pannelli: **Bearish Bias**, **Bearish Reversal**, **No Consolidation / No Clear Bias**.
- **Slide 8 (chiusura)**: «FOLLOW @ICT / FOR MORE KNOWLEDGE».

Nota: gli slide 6 e 7 dicono entrambi "first 2 pattern" ma disegnano tre configurazioni: la
terza («Consolidation / No Clear Bias» nel bull, «No Consolidation / No Clear Bias» nel bear) è
appunto il caso in cui **non** si fa nulla.

## Regole operative

1. **Il daily bias è una direzione attesa per il giorno**, stabilita dai **livelli chiave**
   (PDH/PDL) e dalla **struttura di mercato**. Serve a decidere la direzione del giorno
   successivo e a imporre la disciplina di **una sola direzione**.
2. **Passo 1 — segnare PDH e PDL** (massimo e minimo del giorno precedente). Sono i riferimenti
   che dicono dove può andare il prezzo: su, giù, o in range.
3. **Passo 2 — bias rialzista**: la **candela corrente chiude sopra il massimo precedente**
   (sopra il PDH). La candela successiva può puntare al PDH. L'ingresso si cerca **solo** se il
   giorno dopo il prezzo **apre, scende durante la sessione di apertura e poi attraversa di
   nuovo l'apertura dello stesso giorno** (reclaim dell'open).
4. **Passo 3 — sweep ribassista**: il prezzo **rompe sopra il PDH ma richiude sotto**. Quello è
   uno **sweep** e di solito significa **bias ribassista**. L'ingresso si cerca solo se il
   giorno dopo il prezzo **apre, scende nella sessione di apertura e attraversa di nuovo
   l'open** → obiettivo **PDL**.
5. **Tipologie**: il bias si classifica in *Bias* (plain), *Reversal* e *No Clear Bias* /
   *Consolidation*. Se a fine giornata si forma una delle prime due configurazioni, il giorno
   dopo si **pianificano e operano solo** trade in quella direzione.
6. Il post è onesto sul limite: **il metodo può fallire** («This method can be failed too»); il
   suo vantaggio dichiarato è prendere i trade nella direzione di **trend e momentum**.

## Invalidazioni / cosa scarta

- Chiusura **né sopra il PDH né con sweep sotto il PDH** (range/consolidazione) → nessun bias,
  nessun piano: il post lo nomina esplicitamente («No Clear Bias»).
- Sweep **con chiusura sopra il PDH** (rottura confermata, non rifiutata): non è lo sweep
  ribassista dello slide 5.
- Ingresso **senza** la sequenza del giorno dopo: apertura → discesa nella **sessione di
  apertura** → attraversamento dell'open dello stesso giorno. Senza quel percorso l'ingresso
  non è previsto.
- Il post **non** indica simboli, timeframe operativo, orari precisi (dice solo "opening
  session"), dimensione, stop, numero di trade.

## Timeframe / sessione

- **Daily**: il bias si calcola su candele giornaliere e PDH/PDL (livelli del giorno prima);
  le grafiche sono candele giornaliere.
- **Sessione**: l'unico riferimento temporale è **"opening session"** del giorno successivo, che
  condiziona l'ingresso. Non è nominato un orario né una killzone (New York? Londra? aperta del
  simbolo?) — da fissare in laboratorio.
- Da verificare sui dati: cosa sia esattamente la "opening session" (prime 30 minuti? prima
  candela oraria? fino alla prima ora?) e cosa conti come "attraversa di nuovo l'open"
  (tocco del livello di apertura o chiusura sopra).

## Cosa misurare / come verificarlo

- **Frequenza dei tre esiti**: su N giorni, quanti chiudono sopra il massimo precedente (bias
  bull), quanti fanno sweep sotto il PDH (bias bear), quanti restano in range.
- **Validità del bias**: dopo un bias bull/bear, il giorno successivo raggiunge il target
  indicato (PDH in bull, PDL in bear)? Misurare il tasso e la distanza media.
- **La sequenza di ingresso**: filtrare solo i giorni in cui si apre, si scende nella sessione di
  apertura e si riattraversa l'open, e misurare il risultato — è il filtro che il post impone.
- **Sweep vs rottura pulita**: quante volte la rottura del PDH con richiusura sotto è davvero
  seguita da ribasso verso il PDL, contro quante volte il prezzo riprende a salire (falso sweep).
- **Confronto con il "no clear bias"**: verificare che nei giorni di consolidazione il tasso di
  errore sia più alto (il post lo sottintende escludendoli).

## Collegamento ai moduli / altri studi

- PDH/PDL e sessioni: `mappa-liquidita-pdh-pdl-sessioni.md`, `killzones-orari-operativi.md`,
  `sessioni-amd-market-bias.md`.
- Sweep e falsi movimenti: `liquidity-sweep-and-run.md`, `liquidity-hunt-before-bos.md`,
  `fakeout-candle-body-close.md`, `fake-reversals-liquidity-trap-conferme.md`.
- Riconquista dell'apertura: `true-day-open-tdo.md`, `crt-daily-m15-chiusura-nel-corpo.md`,
  `judas-swing.md`, `DUaw_iWEsNb-the-ict-judas-swing.md`.
- Bias e trend: `liquidity-traps-e-daily-bias.md`, `liquidity-premium-discount.md`,
  `weekly-profiles-ict.md`.
- Grasso nel codice: `pdh/pdl` e "chiusura sopra/sotto il massimo del giorno precedente" sono
  calcolabili da dati daily già presenti; manca invece il concetto di **sweep** (rottura con
  richiusura dietro il livello) e la sequenza di ingresso del giorno dopo
  (open → ritracciamento nella sessione di apertura → superamento dell'open).