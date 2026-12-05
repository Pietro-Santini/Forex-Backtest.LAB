# OLHC & OHLC — Step by Step Guide (profilazione della candela)

Fonte: post Instagram pubblico **@ict** ("Inner Circle Trader" — didattica),
ID `DTu_eCukjqS`, pubblicato il **20 gennaio 2026** (2026-01-20T13:30:53Z).
URL: https://www.instagram.com/p/DTu_eCukjqS/
Caption (solo per identificare il post): *"OLHC & OHLC 👽. Save for later!
OLHC: Open Low High Close (Bullish Candle)
OHLC: Open High Low Close (Bearish Candle)
Follow @ict For Real Trading knowledge"* — 4308 "mi piace", 15 commenti.

Metodo: **screenshot di ogni slide e lettura diretta dell'immagine** via URL
`/embed/captioned/`. **9 slide** (verificato: 9 pallini nel DOM, il nono è l'ultimo;
seconda verifica indipendente: 9 indirizzi immagine distinti raccolti scorrendo il
carousel). Nessuna immagine salvata nel repo.

## Testo delle slide (trascrizione dalle immagini)

### Slide 1 — Copertina
"ICT / OLHC & OHLC / STEP BY STEP GUIDE" — firma `@ICT`.

### Slide 2 — "FIRST YOU HAVE TO UNDERSTAND CANDLESTICKS"
> "Candlesticks show the price fluctuation in the selected time frame"

> "There are four things on a candle: The opening price / The closing price / The highest
> price / The lowest price"

> "You can read candles on different time frames: 5M Graph = 1 candle per 5 minutes /
> 4H Graph = 1 candle per 4 hours / 1D Graph = 1 candle per Day"

Grafico: candela rialzista e candela ribassista affiancate.

### Slide 3 — "WICKS AND BODIES"
> "Bodies are opens and closes. Wicks are highs and lows."

Grafico: candela rialzista (Close / Open / Low, High sul wick) e candela ribassista
(Open / Close / Low, High sul wick) con etichette "Wick" e "Body".

### Slide 4 — "TIMEFRAME CORRELATION"
> "Every piece of price action can be summed up by a single candle on a higher timeframe"

Grafico: candela **1Hr** (Open, High, Close, Low) che contiene il movimento **3Min**.

### Slide 5 — "THE DAILY CANDLE"
> "Try to look at the daily candle throughout the day to get an idea about where price is
> compared to the open, low and high"

Grafico: candela **Daily** con dentro il movimento **15m**.

### Slide 6 — "THE DAILY CANDLE"
> "This applies for both bullish and bearish candles. This is a rejection candle:"

Grafico: candela daily ribassista — prezzo respinto dal massimo, chiusura sul minimo.

### Slide 7 — "TAKE A LOOK AT THE DIFFERENCE"
> "between the price action of a Directional Candle and a Rejection Candle"

Grafico: due pannelli daily ("Directional Candlesticks" e "Rejection Candlesticks"),
entrambi con il movimento 15m dentro.

### Slide 8 — "DIRECTIONAL CANDLES & REJECTION CANDLES"
> "Directional Candlesticks often come in groups and Rejection Candlesticks of mark the
> end of an expansionary move" (il "of" è un refuso della slide originale, verificato
> sull'immagine).

Grafico: due pannelli — a sinistra **"Directional Candlesticks"**, una scala di sole
candele verdi una dentro l'altra; a destra **"Rejection Candlesticks"**, candele verdi e
rosse con ombre lunghe a entrambi i lati.

### Slide 9 — Chiusura
"FOLLOW @ICT / FOR MORE KNOWLEDGE".

## Regole operative

1. **Definizioni base**: la candela ha 4 elementi — apertura, chiusura, massimo, minimo.
   **Corpo = apertura e chiusura; ombra (wick) = massimo e minimo**.
2. **OLHC vs OHLC** (definizione **esplicita nella caption**, non un'inferenza):
   «OLHC: Open Low High Close (Bullish Candle)» e «OHLC: Open High Low Close (Bearish
   Candle)». Il nome descrive l'**ordine con cui il prezzo visita i livelli** dentro la
   candela: rialzista = prima il minimo, poi il massimo; ribassista = prima il massimo,
   poi il minimo.
3. **Correlazione tra timeframe**: ogni frammento di price action è riassunto da una
   singola candela sul timeframe superiore (3Min dentro una 1Hr).
4. **Uso della daily candle**: guardarla durante il giorno per sapere dove si trova il
   prezzo rispetto a **open, low e high** della giornata.
5. **Rejection candle**: vale sia per le rialziste sia per le ribassiste; il segno è il
   rifiuto da un estremo con chiusura all'estremo opposto.
6. **Directional vs Rejection**: le candele direzionali arrivano **in gruppi**; le candele
   di rifiuto **segnano la fine di un movimento espansivo**.

## Invalidazioni / cosa scarta

- **Candela di rifiuto senza rifiuto evidente** (chiusura non all'estremo opposto) → la
  regola della slide 6 non si applica.
- **Lettura della daily candle senza il riferimento a open/low/high** → si perde il senso
  della regola della slide 5.
- Il post **non** collega le candele a ingressi, stop o target: è una guida di lettura,
  non un setup. Nessuna regola operativa di entrata/uscita da estrarre.

## Timeframe / sessione

- Matrice esplicita nelle slide: **5M** = 1 candela ogni 5 minuti; **4H** = 1 candela ogni
  4 ore; **1D** = 1 candela al giorno. Esempi su **1Hr** (con dentro 3Min) e **Daily**
  (con dentro 15m).
- **Nessuna sessione/killzone** indicata (la daily copre il giorno intero).

## Cosa misurare

1. **Posizione del prezzo dentro la daily**: durante la giornata, quanto spesso il prezzo
   chiude sopra/sotto l'open daily, e in quale parte del range daily (open→high, open→low)
   si concentrano le chiusure.
2. **Frequenza delle rejection candle daily**: quante daily ribassiste/rialziste sono
   candele di rifiuto (ombra dominante a un estremo + chiusura all'estremo opposto) e se
   la loro comparsa segna davvero la fine del movimento espansivo (ipotesi della slide 8).
3. **Gruppi di candele direzionali**: misurare la lunghezza dei gruppi di candele
   direzionali (15m o 1H) prima che compaia una rejection — verificare se la rejection
   arriva dopo un numero caratteristico di candele.
4. **Aggregazione tra timeframe**: quante candele 15m servono in media per formare una
   daily (coerenza della "timeframe correlation" della slide 4 sui dati reali).
5. **OLHC vs OHLC come filtro**: se l'ordine dei livelli (Low-High vs High-Low) sulla
   candela di setup discrimina meglio della semplice direzione rialzista/ribassista.

## Collegamenti nel repo

- `ohlc-olhc-candle-profiling.md` — nota sullo stesso post (DTu_eCukjqS) creata prima
  dell'OCR: conteneva solo le definizioni della caption, ora è allineata a questo file.
- `DUBA5bDkuNS-candle-range-theory-crt.md` — CRT e range della candela: stessa famiglia
  di lettura della candela daily.
- `london-open-model.md` — uso pratico della candela giornaliera nelle killzone.

## Limiti e avvertenze

- Le slide sono **didattica di base sulla candela**: definizioni, non un modello di
  ingresso. Il valore per il laboratorio è lessicale (corpo/ombra, rejection vs
  directional).
- "Rejection candle" non è definita con una soglia numerica (quanto deve essere lunga
  l'ombra, dove deve chiudere): in laboratorio va tradotta in percentuale di range.