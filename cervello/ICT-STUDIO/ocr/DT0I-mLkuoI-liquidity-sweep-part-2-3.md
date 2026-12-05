# Liquidity Sweep (Part 2/3) — la caccia alla liquidità prima del BOS

Fonte: post Instagram pubblico **@ict** ("Inner Circle Trader" — didattica),
ID `DT0I-mLkuoI`, pubblicato il **22 gennaio 2026** (2026-01-22T13:30:10Z).
URL: https://www.instagram.com/p/DT0I-mLkuoI/
Caption (solo per identificare il post): *"If you observe my charts closely, you'll notice
one thing consistently, liquidity is hunted before the BOS. A BOS without a liquidity hunt?
That's often a trap."*

Metodo: **screenshot di ogni slide e lettura diretta dell'immagine** via URL
`/embed/captioned/` (la pagina permalink era rate-limitata con HTTP 429). 7 slide,
carousel completo (verificato: 7 pallini nel DOM, ottavo click impossibile).
Nessuna immagine salvata nel repo.

## Testo delle slide (trascrizione dalle immagini)

### Slide 1 — Copertina
"LIQUIDITY SWEEP / (PART : 2/3)" — firma `@ICT`.

### Slide 2 — Indice
"TABLE OF CONTENTS / Basics of Liquidity / Common Mistake with Liquidity /
Don't Trade Like This: MSS / Trade Like This: MSS / Liquidity Sweep + MSS".

### Slide 3 — "BASICS OF LIQUIDITY"
> "Lack of displacement below the swing low or above the swing high is called as
> Liquidity Sweep."

> "To easily spot liquidity sweep, you need to know what is the direction of order-flow."

> "In a downtrend, liquidity sweeps is usually found upper side of the chart, means that
> above the swing highs points."

> "In an uptrend, liquidity sweeps is usually found lower side of the chart, means that
> below the swing low points."

### Slide 4 — "COMMON MISTAKE WITH LIQUIDITY IS"
> "A lot of traders just trading order-blocks, Fair value gaps, Breaker blocks with no
> logic at all related to the liquidity."

Grafico: candele con etichetta "MSS".

### Slide 5 — "DON'T TRADE LIKE THIS" (MSS)
> "As we an see, the demand is failed. Why ? Because it has no Liquidity Sweep before the
> upside market structure shift & pending Trendline Liquidity to hunt."

Grafico: etichette "MSS" e "S" (sweep mancante), zona domanda violata.

### Slide 6 — "TRADE LIKE THIS" (MSS)
> "As we an see, the demand is holding. Why ? Because it has Clear Liquidity Sweep before
> to the upside market structure shift."

Grafico: etichette "MSS" e "S" (sweep avvenuto), zona domanda che regge.

### Slide 7 — Chiusura
"FOLLOW @ICT / IF YOU WANT PART 3 LIKE THIS POST & DROP A "🥷" IN COMMENTS".

## Regole operative

1. **Definizione di Liquidity Sweep data dal post**: *mancanza di displacement* sotto lo
   swing low o sopra lo swing high. È una definizione per difetto (il segno è l'assenza di
   slancio, non l'ombra): da confrontare con la definizione classica del repo
   ("wick of respect", corpo che non chiude oltre lo swing).
2. **Prerequisito**: per individuare gli sweep serve la **direzione dell'order-flow**.
3. **Dove cercare lo sweep, in base al trend**: in downtrend sopra i swing high; in uptrend
   sotto i swing low (lo sweep è nella zona di liquidità controtrend rispetto all'ordine
   prevalente, dove sono fermi gli stop).
4. **Errore comune da evitare**: tradare order block, FVG o breaker **senza alcuna logica
   di liquidità** collegata.
5. **MSS valido solo con sweep**: un market structure shift senza liquidity sweep prima è
   spesso una trappola ("A BOS without a liquidity hunt? That's often a trap"). Il setup
   "don't trade like this" ha il MSS ma nessuno sweep, inoltre la Trendline Liquidity è
   ancora *pending* (da cacciare).
6. **Setup corretto**: la zona di domanda regge perché prima del MSS rialzista c'è un
   *clear liquidity sweep*.

## Invalidazioni / cosa scarta

- **MSS senza sweep precedente** → setup invalido (la domanda fallisce).
- **Trendline Liquidity ancora pending** (non ancora cacciata) → setup incompleto, non
  entrare.
- **OB / FVG / breaker senza logica di liquidità** → è l'errore comune della slide 4, non
  è un setup.
- Il post non indica stop, target, size, numero di barre, strumento, sessione o timeframe:
  i parametri vanno fissati a monte dal laboratorio.

## Timeframe / sessione

- **Nessun timeframe e nessuna sessione/killzone** dichiarati su nessuna delle 7 slide.
- Il post è il **Part 2/3** di una serie: il Part 3 è annunciato ma non è trattato qui.
- I grafici mostrano candele di medio timeframe, ma non c'è scritta: **da non inferire**.

## Cosa misurare

1. **MSS con sweep vs MSS senza sweep**: frequenza dei due casi e tasso di successo del
   setup dopo il MSS. La tesi del post è che il secondo gruppo sia per lo più trappole.
2. **Resistenza della zona di domanda/offerta** (OB) quando il MSS è preceduto da un clear
   sweep rispetto a quando non lo è: è esattamente il confronto "don't trade like this"
   vs "trade like this".
3. **Trendline Liquidity pending**: quante volte il hunt della trendline si completa prima
   del MSS, e se la sua assenza invalida il setup con la frequenza predicata dalle slide.
4. **Posizione dello sweep rispetto al trend**: verificare la regola downtrend → sopra gli
   swing high, uptrend → sotto gli swing low, e quante volte viene violata.
5. **Definizione per difetto vs wick of respect**: confrontare sui dati quale delle due
   definizioni di sweep separa meglio i casi (la slide 3 usa l'assenza di displacement).

## Collegamenti nel repo

- `liquidity-hunt-before-bos.md` — nota sullo stesso post (DT0I-mLkuoI) creata prima
  dell'OCR: conteneva solo la caption, ora è allineata a questo file.
- `DT2t9fYElvx-liquidity-sweep-part-1.md` — Part 1 della stessa serie.
- `DTkaethjOPv-mastering-liquidity-sweeps.md` — tassonomia dei 4 tipi di sweep (wick of
  respect vs body of disrespect): la definizione della slide 3 qui è diversa e va
  confrontata.
- `DR4TigNkjkr-come-evitare-il-fakeout-bos-casuale.md` — regola negativa sul BOS casuale,
  coerente con la tesi "BOS senza sweep = trappola".
- `DRrdFdOkoWG-mss-valido-vs-invalido-indice.md` — indice su MSS valido/non valido.

## Limiti e avvertenze

- Le slide danno regole qualitative ("clear sweep", "no logic at all"): in laboratorio
  vanno tradotte in condizioni vere/false misurabili.
- Nessuna prova statistica nelle slide: la catena sweep → MSS → ingresso è una proposta
  concettuale, da verificare sui dati prima di usarla come filtro.
- Il caption menziona il "BOS" ma le slide parlano di "MSS": nel repo i due concetti
  convivono, qui il post li usa come sinonemi nel contesto del cambio di struttura.