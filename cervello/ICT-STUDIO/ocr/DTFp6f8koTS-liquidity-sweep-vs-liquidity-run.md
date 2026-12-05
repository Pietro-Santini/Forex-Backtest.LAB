# Studio ICT — Liquidity Sweep VS Liquidity Run (OCR slide)

Fonte: post Instagram pubblico **@ict**, ID `DTFp6f8koTS`, **4 gennaio 2026**.
URL: https://www.instagram.com/p/DTFp6f8koTS/
Metodo: apertura del carousel dalla griglia del profilo, screenshot di ogni slide e
**lettura diretta dell'immagine**; avanzamento col pulsante **"Avanti"** (Instagram aveva
bloccato la navigazione diretta con HTTP 429). Nessuna immagine salvata nel repository.

Pagina **@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT).
Caption: *"Liquidity sweep VS Liquidity Run"* — *"Follow @ict for Real & Raw Trading
knowledge"* — hashtag `#ict #icttrading #ictconcepts #trading`. 10.500 like al momento
della lettura.

## Testo delle slide (trascrizione integrale)

### Slide 1 — Copertina
"LIQUIDITY SWEEP
VS
LIQUIDITY RUN" — @ICT.

### Slide 2 — "LIQUIDITY SWEEP EXPLAINED:"
"A liquidity sweep occurs when the price briefly moves beyond previous highs or dips
below past lows, typically forming wicks. This action aims to trigger stop-loss orders
and capture market liquidity. Such moves often lead to sharp price shifts and can create
Fair Value Gaps in the aftermath."

Grafico stilizzato: risalita con tre candele verdi, arretramento, box etichettato
**FVG** e linea di livello **LS** (liquidity sweep) sul minimo precedente.

### Slide 3 — "LIQUIDITY RUN MADE SIMPLE:"
"A liquidity run describes a situation where price drives beyond previous resistance or
support levels, breaking through old highs or lows. This aggressive move usually sweeps
up orders waiting at those points, resulting in an overlapping Fair Value Gap (FVG)
within the liquidity zone."

Grafico stilizzato: spinta al rialzo, arretramento e rottura al ribasso con box **FVG**
ed etichetta **Liquidity Run**.

### Slide 4 — "KEY DIFFERENCE: SWEEPS VS RUNS"
- "Liquidity **runs** suggest that after price crosses previous high or low points, the
  trend **continues** with strong momentum **in the same direction**, extending the move
  further."
- "Liquidity **sweeps** usually signal a **swift price reversal** after taking out earlier
  highs or lows, marking a **turning point** on the chart."

### Slide 5 — Finale
"FOLLOW @ICT FOR MORE KNOWLEDGE".

## Regole operative (dalle slide)

1. **Sweep = wick oltre il livello precedente, poi inversione.** Il testo lo lega a
   "typically forming wicks": la componente che oltrepassa il massimo/minimo precedente è
   la **wick**, non il corpo. È la stessa regola già scritta nel repo
   (`liquidity-sweep-vs-liquidity-run.md`, `DTkaethjOPv-mastering-liquidity-sweeps.md`).
2. **Run = corpo che attraversa e continua.** Il run "breaks through old highs or lows"
   e il trend "continues with strong momentum in the same direction": qui è il **corpo**
   a passare il livello, non la wick.
3. **Scopo in entrambi i casi**: "trigger stop-loss orders and capture market liquidity"
   / "sweeps up orders waiting at those points" — la liquidità è il bersaglio, non la
   direzione.
4. **Conseguenza attesa dopo entrambi**: creazione di **FVG** (dopo lo sweep: "can create
   Fair Value Gaps"; nel run: "overlapping FVG within the liquidity zone"). Il post
   collega quindi esplicitamente sweep/run → FVG → ingresso, ma **non dice su quale
   timeframe né in quale direzione entrare**.
5. **Discriminante oggettivo fra i due**: esito dopo lo sfondamento del livello —
   inversione (sweep) vs continuazione (run). È una predizione verificabile: etichettare
   ogni sfondamento di massimo/minimo precedente e contare quanti invertono.

## Invalidazioni / punti deboli del post

- **Zero regole di ingresso**: nessun timeframe, nessuna soglia, nessuno stop, nessuna
  killzone. Il post è definitorio, non operativo.
- **Il testo è circularmente sfumato**: il run è definito "breaking through old highs or
  lows" e lo sweep "moves beyond previous highs or dips below past lows" — la differenza
  lessicale (beyond/beyond) non basta a distinguerli; l'unico criterio dato è il
  **comportamento dopo** (inversione vs continuazione), che èanche ciò che il
  laboratorio dovrà misurare.
- **"Typically forming wicks"** non è una regola: alcuni sweep chiudono col corpo oltre il
  livello. Il post non dice quanto oltrepassare sia "breve".
- **"Overlapping FVG"** nel run non è spiegato: overlapping con cosa (con lo sweep
  precedente? con più FVG nella stessa zona?) resta ambiguo.
- I grafici sono **stilizzati**, non esempi storici reali.
- Le slide 2 e 3 sono speculari (stessa struttura, direzione opposta) — nessun esempio
  numerico.

## Timeframe / sessione

- **Nessun timeframe indicato**, nessuna sessione o killzone nominata. Le uniche
  indicazioni temporali sono i termini "previous highs/lows", "swift price reversal" —
  relativi al timeframe usato, che resta scelta del lettore.
- Nei commenti non compaiono domande sul timeframe (a differenza di altri post): il post
  è puramente definitorio.

Nei commenti (visibili): *"Liquidity sweeps is what I'm comfortable with. Check my
yesterday trade on my story."* (231_ig_999), *"Reversal vs Breakout"* (2iediw2oeiowwjdjdw) —
  conferma che il tema del post è esattamente la distinzione inversione/rottura.

## Cosa misurare

1. **Discriminante wick vs corpo**: per ogni sfondamento di un massimo/minimo precedente,
   misurare la componente oltre il livello wick vs corpo (es. chiusura della candela
   dentro/fuori il livello). È la variabile che il post lascia implicita.
2. **Tasso di inversione dopo sweep** vs **tasso di continuazione dopo run**: la metrica
   centrale, perché il post afferma che sweep → inversione e run → continuazione senza
   numeri.
3. **Frequenza di FVG dopo lo sfondamento**: verificare la promessa "can create Fair Value
   Gaps" e quanto spesso l'FVG è dentro la zona di liquidità.
4. **Confronto con il modulo esistente**: `liquidity-sweep-vs-liquidity-run.md` contiene
   già la distinzione wick/corpo; verificare se le definizioni di questo post aggiungono
   qualcosa oltre alla forma divulgativa.

## Collegamento ai moduli / altri studi

- `liquidity-sweep-vs-liquidity-run.md` (stessa distinzione, già nel repo).
- `DTkaethjOPv-mastering-liquidity-sweeps.md` (tassonomia: sweep, run, order flow sweep,
  candle high/low sweep).
- `come-usare-fvg-bisi-sibi.md`, `fvg-livelli-fill-ce-iofed.md` (l'FVG citato come
  conseguenza).

## Limiti

- Post **divulgativo**: nessun numero, nessuna regola applicativa, grafici stilizzati.
- Utile solo come conferma lessicale della distinzione sweep/run già presente nel repo.