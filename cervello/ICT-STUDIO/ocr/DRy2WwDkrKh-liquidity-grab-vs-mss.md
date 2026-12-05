# Liquidity grab VS Market Structure Shift (MSS) — displacement come discriminante

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post pubblico della pagina
Instagram **@ict**, ID `DRy2WwDkrKh`. Metodo: **embed del post (`/p/<id>/embed/captioned/`)**,
raccolta dell'URL dell'immagine di ogni slide (10/10, confermate dagli indicatori del
carousel) e **apertura diretta di ogni immagine + lettura**. Nessuna immagine salvata nel
repo. La navigazione diretta su `/p/<id>/` risponde HTTP 429: non usata.

Fonte: https://www.instagram.com/p/DRy2WwDkrKh/ — **10 slide** lette per intero il 5
dicembre 2026. Caption: «👁️ Liquidity grab VS Market structure shift [MSS] - Comments
Whats next post you want. Follow @ict for real & raw trading knowledge. #ict #trading
#smc bitcoin xauusd trader» — 5.695 like, 27 commenti.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «LIQUIDITY GRAB / VS / MARKET / STRUCTURE SHIFT» — firma `@ICT`.
  Immagine: figura in piedi con la spada, altri guerrieri sullo sfondo, grafico.
- **Slide 2 (indice)**: «TABLE OF CONTENT — Displacement / Market Structure Shift (MSS) /
  Liquidity Grab / How to Spot».
- **Slide 3 (domanda)**: «WHAT'S THE DIFFERENCE BETWEEN LIQUIDITY GRAB AND MARKET
  STRUCTURE SHIFT?»
- **Slide 4 (Displacement)**: «THE ANSWER IS... DISPLACEMENT — Displacement is an
  aggressive move with full bodied candles. / This can form in a single candle or in
  multiple candles. / Generally, displacement candle(s) have FVG present.» Grafico con
  etichetta «Shift» su un movimento deciso in corpo.
- **Slide 5 (MSS)**: «MARKET STRUCTURE SHIFT (MSS) — When displacement occurs over or
  below a swing high or low, a market structure shift occurs. / It's also called Choch
  (Change of Character), Shift.»
- **Slide 6 (Esempio MSS)**: «EXAMPLE:» — grafico con «With Displacement!» e «Shift».
- **Slide 7 (Liquidity Grab)**: «LIQUIDITY GRAB — When there is lack of displacement over
  or below a swing high or low, a liquidity grab occurs. / It's also called liquidity
  sweep, judas swing, manipulation.»
- **Slide 8 (Esempio grab)**: «EXAMPLE:» — grafico con «No Displacement!» e «Liquidity Grab».
- **Slide 9 (How to spot)**: «HOW TO SPOT:» — grafico con **✗** sui massimi/minimi spazzati
  *senza* displacement e **✓** sugli shift *con* displacement (la parte bassa e l'ultimo
  livello a destra hanno la spunta).
- **Slide 10 (chiusura)**: «FOLLOW @ICT / FOR MORE KNOWLEDGE».

## Regole esplicite

- **Displacement** = movimento aggressivo a **corpo pieno** (*full bodied candles*), in una
  o più candele; generalmente porta con sé un **FVG**.
- **Liquidity grab** = liquidità spazzata (sopra un massimo o sotto un minimo di swing)
  **SENZA displacement**. Sinonimi dati dalla slide: *liquidity sweep*, *judas swing*,
  *manipulation*.
- **Market Structure Shift (MSS)** = spazzata *CON* displacement. Sinonimi: *CHoCH*
  (Change of Character), *Shift*.
- **Come riconoscerli** (slide 9): nei punti in cui il prezzo spazza un massimo/minimo senza
  corpo deciso → **✗** (grab, da non trattare come rottura); dove c'è corpo pieno che
  attraversa il livello → **✓** (MSS).

## Invalidazioni

- **Senza displacement, niente MSS**: uno swing high/low spazzato «con mancanza di
  displacement» è un *grab*, non un cambio di struttura.
- **MSS richiesto oltre/sotto lo swing**: lo shift vale solo se lo spostamento avviene
  **over or below a swing high or low**.
- Il caso opposto: candele a **corpo pieno** che attraversano lo swing point = MSS (nel
  grafico della slide 9 è il **✓**); solo wick o corpi piccoli = grab (nel grafico è **✗**).

## Timeframe / sessione

- **Nessun timeframe o sessione dichiarati**: il post è definitorio, senza parametri
  operativi (è la raccolta delle definizioni, non una strategia).

## Cosa misurare / come verificarlo

- **Regola pratica già presente nel repo**: `liquidity-sweep-vs-liquidity-run.md` separa
  sweep (wick) e run (corpo). Qui la distinzione è la stessa, ma articolata in **tre nomi
  con una causa sola**: displacement → MSS; assenza di displacement → grab. Test: per ogni
  spike di prezzo oltre uno swing point, classificare *grab* oppure *MSS* misurando il
  rapporto corpo/ombra della(s) candela(e) che attraversano e verificando la presenza di un
  FVG nella gamba.
- **Metrica proposta**: percentuale di spazzate di swing in cui il corpo chiude oltre il
  livello (→ MSS) vs wick-only (→ grab). È lo stesso discriminante del test antidefakeout di
  `DR4TigNkjkr-how-to-avoid-a-fakeout.md`, quindi i due file si possono misurare con un
  unico contatore.
- **Coerenza con il resto dello studio**: il file `liquidity-sweep-vs-liquidity-run.md` usa
  *wick of respect* / *body of disrespect*: qui i termini sono *displacement* (corpo pieno)
  e *lack of displacement*. Definizioni allineate, da usare come lessico unico nel codice.

## Nota

- Questo post è la **definizione ufficiale dei termini**, utile come glossario da mettere in
  testa al laboratorio: il codice dovrebbe usare *grab* solo per assenza di displacement e
  *MSS* solo con displacement.