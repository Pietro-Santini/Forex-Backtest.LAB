# Studio ICT — Liquidity Sweep vs Liquidity Run (OCR slide)

Fonte: post Instagram pubblico **@ict**, ID `DTFp6f8koTS`, 4 gennaio 2026.
URL: https://www.instagram.com/p/DTFp6f8koTS/
Metodo: **OCR su screenshot delle slide** (5 slide lette, carousel completo). Nessuna immagine
salvata nel repository. Trascrizione con parole mie dove il testo è fitto.

## Testo delle slide (trascrizione)

### Slide 1 — Copertina
"LIQUIDITY SWEEP VS LIQUIDITY RUN" — @ICT (immagine-notte con uomo in primo piano).

### Slide 2 — "LIQUIDITY SWEEP EXPLAINED:"
"A liquidity sweep occurs when the price briefly moves beyond previous highs or dips below
past lows, typically forming wicks. This action aims to trigger stop-loss orders and capture
market liquidity. Such moves often lead to sharp price shifts and can create Fair Value Gaps
in the aftermath."
Grafico: rottura a wick sopra un high (freccia), box "FVG" sotto, livello "LS" tratteggiato.

### Slide 3 — "LIQUIDITY RUN MADE SIMPLE:"
"A liquidity run describes a situation where price drives beyond previous resistance or
support levels, breaking through old highs or lows. This aggressive move usually sweeps up
orders waiting at those points, resulting in an overlapping Fair Value Gap (FVG) within the
liquidity run zone."
Grafico: spinta con candele forti verso l'alto, box "Liquidity Run" e box "FVG" sovrapposto.

### Slide 4 — "KEY DIFFERENCE: SWEEPS VS RUNS"
- "Liquidity runs suggest that after price crosses previous high or low points, the trend
  continues with strong momentum in the same direction, extending the move further."
  (grafico: rottura del livello e continuazione rialzista).
- "Liquidity sweeps usually signal a swift price reversal after taking out earlier highs or
  lows, marking a turning point on the chart."
  (grafico: presa del livello e inversione ribassista).

### Slide 5 — Finale
"FOLLOW @ICT FOR MORE KNOWLEDGE".

## Regole (dalle slide)
1. **Sweep**: il prezzo oltrepassa brevemente un high/low precedente formando wick → scopo
   dichiarato: raccogliere stop-loss e liquidità. Conseguenza attesa: spostamento netto e
   creazione di FVG.
2. **Run**: il prezzo sfonda resistenza/supporto con decisione, spazzando gli ordini in
   attesa; l'esito è un FVG sovrapposto dentro la zona di run.
3. **Differenza chiave** ( Slide 4 ): il run = continuazione con momentum nella stessa
   direzione; lo sweep = inversione rapida dopo la presa del livello (turning point).

## Invalidazioni
- Sweep senza inversione: se dopo il wick il prezzo continua nella direzione dello sweep con
  momentum, non è turning point → va trattato come run.
- Run senza FVG/senza chiusure oltre il livello: la "continuazione" non è confermata.
- Presa del livello con solo wick e rientro immediato dentro il range pre-sweep: il segnale
  sweep/reversal perde forza.

## Timeframe / sessione
- Non indicati nelle slide. Le slide sono concettuali (grafici generici senza TF stampato).
- Coerenza con lo studio del repo: multi-TF, con conferma su M5/M15 dopo livelli H1/H4.

## Cosa misurare
- Frequenza con cui, dopo uno sweep di un old high/low, il prezzo inverte davvero
  (sweep) vs continua (run), per timeframe e sessione.
- Quanto spesso lo sweep produce un FVG nei successivi N bar, e se il Fill del FVG
  corrisponde al punto di inversione.
- Distanza della prosecuzione dopo il run (in ATR) quando il run è confermato da chiusura
  oltre il livello.

## Collegamenti moduli esistenti
- `liquidity-sweep-and-run.md` (stesso tema, nota da caption: integrare con questa).
- `draw-on-liquidity-dol.md` (liquidità come bersaglio).
- `fvg-livelli-fill-ce-iofed.md` / `fvg-breaker-block-sell-entry.md` (il FVG creato dallo sweep).
- `fakeout-candle-body-close.md` (filtro wick vs corpo).
- `tipi-liquidita-trendline.md` (tipi di pool spazzati).

## Limiti
- Trascrizione OCR: le grafiche sono descritte a parole; nessun valore numerico stampato.
- Le slide danno definizioni, non una procedura di ingresso: vanno tradotte in regole
  misurabili (close/displacement) prima dell'uso nei test.