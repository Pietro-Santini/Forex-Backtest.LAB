# Trading Cheatcode: Spot the Trend → Wait for the Trap → Ride the Move

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **6 slide**, pubblicato
**16 luglio 2026** (data da `../_BROWSER_BLOCCO_A.md`). Titolo/caption del post: «The cheat code you
would need!». **Estrazione per scansione immagine**: screenshot di ogni slide (1905x2540 px dalla
pagina embed del post) e lettura del testo dentro l'immagine. Nessuna immagine salvata nel repo,
nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/Da2xhMpimp7/ — carousel di **6 slide** (il bottone "Avanti"
scompare dopo la sesta; la scheda browser precedente ne contava 1 perché vedeva una sola slide alla
volta), slide 1..6 lette per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «TRADING CHEATCODE» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENT
  - Trading Cheat Code
  - Spot the Trend
  - Wait for the Trap
  - Ride the Move».
- **Slide 3**: «SPOT THE TREND
  - Start with Trend Identification
  - Bullish Market = Higher Highs, Higher Lows
  - Bearish Market = Lower Highs, Lower Lows»
  (grafico: etichette **High**, **BOS**, **Bearish**, **High**, **Low**).
- **Slide 4**: «WAIT FOR THE TRAP
  - Watch price sweep the latest low.
  - Enter only after an aggressive move takes out the high.»
  (grafico: **High**, **BOS**, **Break of high**, **Sweep of low**, **Low**).
- **Slide 5**: «RIDE THE MOVE
  - Check for a Fair Value Gap and Order Block.
  - Draw Fibonacci from the low to the high.
  - Set your limit order at the 0.71 retracement.»
  (grafico: freccia **CHEATCODE**, **High**, **Break of high**, **FVG**, **BOS**, **Sweep of low**,
  **Low**, e la scala del Fibonacci con **0** in alto, **1** in basso e **0.71** sul livello
  d'ingresso — verificato a occhio sull'immagine).
- **Slide 6 (chiusura)**: «FOLLOW @ICT FOR MORE KNOWLEDGE».

## Regole operative

1. **Ordine obbligatorio in tre passi**, ed è il "cheat code": (1) identificare il trend, (2) aspettare
   la **trappola** (sweep), (3) cavalcare il movimento con un ingresso su ritracciamento.
2. **Spot the trend**: bullish = higher highs e higher lows; bearish = lower highs e lower lows. Il
   trend si stabilisce **prima** di qualsiasi ingresso (nessun ingresso contro-trend nel post).
3. **Wait for the trap**: si aspetta che il prezzo **spazzi l'ultimo minimo** («sweep the latest low»)
   — cioè prenda la liquidità sotto lo swing precedente. Lo sweep **è il segnale di preparazione**,
   non l'ingresso.
4. **Conferma**: si entra **solo dopo** che una **mossa aggressiva «prende» il massimo** («takes out
   the high»), cioè dopo la rottura rialzista con displacement. Lo sweep del minimo + la rottura del
   massimo sono la coppia che definisce la trappola.
5. **Ride the move**: sulla rottura si cercano **FVG e Order Block** (la zona), poi si misura il
   ritracciamento **dal minimo al massimo** con Fibonacci e si piazza un **ordine limite al 0.71**.
6. **Ingresso quindi al ritracciamento 0.71 dentro la zona FVG/OB**, non alla rottura: il 0.71 è il
   livello del "cheat code" (nel disegno il punto 0.71 del Fibonacci cade dentro l'FVG).
7. L'ingresso è **ribaltabile** per il lato corto (sweep dell'ultimo massimo, rottura del minimo),
   ma il post disegna e descrive solo il caso rialzista.

## Invalidazioni / cosa scarta

- **Nessuno sweep dell'ultimo minimo**: senza trappola non c'è setup («wait for», non "se capita").
- **Sweep senza rottura aggressiva del massimo**: se dopo lo sweep il prezzo non «prende» il massimo
  con decisione, non si entra — è il filtro centrale dello slide 4.
- **Rottura del massimo senza FVG/OB da cui calcolare il rientro**: manca la zona, manca l'ingresso.
- **Ingresso alla rottura invece che al 0.71**: il post richiede l'ordine **limite** al ritracciamento,
  quindi un ingresso a mercato sulla rottura è fuori modulo.
- **Ritracciamento oltre 0.71** (cioè prezzo che torna indietro troppo): se il 0.71 viene superato senza
  reazione, la logica del limite viene meno (il post non dice dove mettere lo stop: va fissato in
  laboratorio).
- **Trend non identificato o rotto**: se la struttura daily/HTF non è più di higher highs/higher lows,
  l'ipotesi di partenza cade.

## Timeframe / sessione

- **Nessun timeframe dichiarato** nelle slide: il pattern è descritto con alto/basso/BOS/FVG e un
  ritracciamento, ma i grafici non hanno etichette di tempo. Da fissare in laboratorio (ipotesi:
  alto/basso sul timeframe operativo, BOS e FVG su un timeframe inferiore).
- **Nessuna sessione/killzone** indicata: il post non parla di orario.
- Lo strumento del Fibonacci è misurato **dal low allo high della gamba** (dal minimo spazzato al
  massimo rotto), non da livelli arbitrari.

## Cosa misurare / come verificarlo

- Ricostruire la catena in codice: (1) trend con higher highs/lows (o l'inverso), (2) sweep dell'ultimo
  minimo, (3) rottura del massimo con displacement, (4) FVG/OB sulla gamba, (5) ingresso al ritracciamento
  0.71 di quella gamba. Contare quante catene complete in 100 sessioni.
- **Il numero da verificare è 0.71**: testare 0.62 / 0.705 / 0.71 / 0.786 e vedere quale livello,
  dentro la zona FVG/OB, dà il miglior rapporto riempimento/risultato. Qui il post è preciso (0.71),
  ma va misurato sui dati.
- Misurare **quanto spesso il limite a 0.71 viene eseguito**: se il prezzo non torna, il modulo non
  produce trade (costo di opportunità). Confrontare con l'ingresso alla rottura.
- Separare i casi in cui lo sweep del minimo **prende anche il minimo precedente** (doppia liquidità)
  da quelli in cui prende solo l'ultimo: il post dice "latest low", quindi il filtro andrebbe applicato
  come detto.
- Misurare la **distanza BOS→FVG**: quante volte l'FVG utile si forma subito dopo il BOS e quante
  volte è troppo lontano per rientrare al 0.71.

## Collegamento ai moduli / altri studi

- `../trade-with-the-flow-fibonacci-071.md` — nota già esistente sullo **stesso post** (stesso schema
  BOS → sweep → FVG+OB + ritracciamento 0.71): da aggiornare con rinvio a questo file, che è la prima
  lettura vera delle slide.
- `liquidity-sweep-and-run.md`, `liquidity-hunt-before-bos.md`, `fake-reversals-liquidity-trap-conferme.md`
  — lo sweep come trappola e la sua relazione con la rottura.
- `fvg-setup-bias-premium-discount-m15.md`, `quattro-usi-fvg-e-ifvg.md` — l'FVG come zona d'ingresso.
- `../bpr-balanced-price-range.md`, `../breaker-block-definizione-operativa.md` — order block e PD array.
- `liquidity-premium-discount.md` — il ritracciamento 0.71 sta nel blocco discount: il collegamento
  concettuale tra Fibonacci e premium/discount è già tracciato lì.

## Limiti di questo appunto

- **6 slide, nessun numero oltre allo 0.71**: nessun timeframe, orario, stop, target o dimensione.
- Il grafico dello slide 5 è didattico: i livelli 0/0.71/1 sono disegnati, non misurati su dati reali.
- Verifica visiva fatta sullo slide 5 (quello con il numero 0.71); gli altri slide sono stati letti con
  OCR locale e controllati a campione.
- Il post non dice dove mettere lo stop: la regola «0.71 + stop» non è sua, andrà decisa in laboratorio.