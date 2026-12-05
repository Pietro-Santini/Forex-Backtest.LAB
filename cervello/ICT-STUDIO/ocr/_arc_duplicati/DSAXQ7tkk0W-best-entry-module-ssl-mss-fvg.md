# One of the best entry module — SSL + MSS + FVG (modulo di ingresso completo)

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post pubblico della pagina
Instagram **@ict**, ID `DSAXQ7tkk0W`. Metodo: **embed del post (`/p/<id>/embed/captioned/`),
screenshot di ogni slide e lettura diretta dell'immagine**; avanzamento col pulsante
**"Avanti"** del carousel, conferma del numero totale di slide confrontando l'immagine
attiva (URL immagine) a ogni passo. Nessuna immagine salvata nel repo.

Fonte: https://www.instagram.com/p/DSAXQ7tkk0W/ — **8 slide** lette per intero il 5
dicembre 2026 (la navigazione diretta su `/p/<id>/` risponde HTTP 429, metodo alternativo
usato: embed). Caption: «👁️ One of the best entry module - Must Learn. Follow @ict for
real trading knowledge. #ict #trading #icttrading» — 11.044 like, 95 commenti.
Data di pubblicazione: non ricavabile dall'embed (pagine dirette bloccate dal 429).

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «ONE OF THE BEST / ENTRY MODULE» — firma `@ICT`. Immagine:
  figura incappucciata con torcia che sale una scala («CLIMB / AND CLIMB» inciso sui
  gradini), tempesta, grafico in trasparenza.
- **Slide 2**: «SSL / BSL LIQUIDITY GRAB — Wait for price to take out BSL / SSL. / If it
  does not then we have no trade at that time.» Grafico: discesa, minimo, risalita oltre
  il livello del minimo con etichetta **SSL** ( linea tratteggiata ).
- **Slide 3**: «MSS + DISPLACEMENT — Look for a Break in Structure or MSS with displacement
  in the direction of our intended trade.» Grafico: SSL sul minimo, poi rottura del
  massimo intermedio etichettata **MSS** (tratto rosso = direzione del trade).
- **Slide 4**: «FAIR VALUE GAP (FVG) — This is a key point in the model. / After a break in
  structure (MSS), there should be an FVG in a displacement leg.» Grafico: il vuoto +FVG
  evidenziato nella gamba di spostamento dopo l'MSS.
- **Slide 5 (ENTRY MANAGEMENT)**: «ENTRY: On a test of FVG / STOPLOSS: Below the swing low /
  TARGETS: 1:3 RR at least». Grafico con zona FVG (verde chiaro) e zona rischio (rosa).
- **Slide 6 (TRADE EXAMPLE 1)**: «SSL + MSS + FVG Retest + Entry + Target 1:3 RR» — esempio
  su candele reali: SSL (minimi uguali), MSS in salita, FVG, retest, target 1:3.
- **Slide 7 (TRADE EXAMPLE 2)**: «SSL + MSS + FVG Retest + Entry + Target 1:3 RR» — secondo
  esempio, struttura speculare (SSL + MSS in salita, retest sul FVG, target 1:3).
- **Slide 8 (chiusura)**: «FOLLOW @ICT / FOR MORE KNOWLEDGE» — firma `@ICT`.

## Regole esplicite (catena di ingresso)

Ordine obbligatorio dei quattro elementi, tutti necessari:

1. **SSL / BSL liquidity grab** — attendere che il prezzo **spazzi** il livello di
   liquidità (BSL = buy side, SSL = sell side). Se lo sweep non avviene: **nessun trade**.
2. **MSS (Market Structure Shift)** — rottura della struttura (Break in Structure) con
   **displacement** (spostamento/gamba decisa) **nella direzione del trade che vogliamo**.
3. **FVG** — dopo l'MSS ci deve essere un **Fair Value Gap nella gamba di displacement**.
4. **Ingresso sul test (retest) del FVG** — non all'inizio della gamba, al ritorno sul vuoto.

## Invalidazioni

- **Mancata presa di liquidità**: senza sweep di BSL/SSL «we have no trade at that time».
- **Displacement in direzione opposta** a quella del trade: l'MSS va solo nella direzione
  del trade inteso, altrimenti non è il setup.
- **MSS senza FVG** nella gamba di displacement: il modello non è completo (la slide 4
  dice «there should be an FVG»), quindi l'ingresso non ha la sua zona.
- **Ingresso non confermato**: l'entrata è sul *test* del FVG; se il prezzo non ritorna
  sulla zona, non c'è ingresso nel modello.

## Parametri operativi

| Voce | Valore dalla slide |
|---|---|
| Entrata | test dell'FVG (retest) |
| Stop loss | **sotto il minimo dello swing** (swing low) |
| Target | **1:3 R:R minimo** |
| Livello da spazzare | BSL / SSL |
| Conferma struttura | MSS + displacement direzionale |

- **Timeframe e sessione non dichiarati** (nessuna slide: è un modulo tecnico).
- Esempi mostrati su candele con più timeframe combinati (SL a sinistra, MSS al centro,
  target a destra): il modello è presentato come indipendente dal timeframe.

## Cosa misurare / come verificarlo

- **Metriche chiave del setup, in ordine**: (a) sweep di liquidità avvenuto sì/no;
  (b) MSS con corpo chiuso oltre la struttura rotta (displacement); (c) presenza FVG nella
  gamba; (d) ingresso solo al retest; (e) R:R target/stop ≥ 3.
- **Verifica proponibile sul codice**: per ogni segnale generato, contare quanti soddisfano
  *tutti e quattro* i punti in ordine; il filtro "no sweep → no trade" è la regressione più
  importante (un test dedicato: se manca lo sweep, nessuna entrata deve essere prodotta).
- **Stop loss**: testare che lo stop sia calcolato sotto il **minimo dello swing** che
  precede l'MSS, non sotto l'FVG o l'ultima candela.
- **Target**: testare che il primo target sia almeno 3 volte il rischio; segnalare i casi in
  cui il target naturale cade prima di 3R.

## Nota

- Il post non ha nulla di nuovo rispetto ai singoli concetti già studiati (SSL, MSS, FVG,
  retest), ma è il **primo che li mette in catena ordinata** con stop e R:R espliciti: è
  la sintesi operativa utile come test di regressione del nostro generatore di segnali.