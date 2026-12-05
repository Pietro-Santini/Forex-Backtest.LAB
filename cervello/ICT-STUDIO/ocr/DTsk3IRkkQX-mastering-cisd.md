# Mastering CISD — All about CISD

Fonte: post Instagram pubblico **@ict** ("Inner Circle Trader" — didattica),
ID `DTsk3IRkkQX`, pubblicato il **19 gennaio 2026** (2026-01-19T14:59:54Z).
URL: https://www.instagram.com/p/DTsk3IRkkQX/
Caption (solo per identificare il post): *"👁 All about CISD.
Follow @ict For Real Trading knowledge"* — 5701 "mi piace", 27 commenti
(#trading #ict #icttrading #ictconcepts #smc #forex #xauusd #bitcoin).

Metodo: **screenshot di ogni slide e lettura diretta dell'immagine** via URL
`/embed/captioned/`. 7 slide (verificato: 7 pallini nel DOM, il settimo è l'ultimo;
seconda verifica indipendente: 7 indirizzi immagine distinti raccolti scorrendo il
carousel). Nessuna immagine salvata nel repo.

## Testo delle slide (trascrizione dalle immagini)

### Slide 1 — Copertina
"MASTERING / CISD" — firma `@ICT`.

### Slide 2 — "IDENTIFYING VALID CISDS"
> "Bullish CISD > Closure above consecutive down close candles."

> "Bearish CISD > Closure below consecutive up close candles."

> "Pay extra attention to the word "Consecutive""

Grafico: due pannelli con etichette "CISD+" — chiusure sopra/sotto gruppi di candele
consecutive.

### Slide 3 — "FILTERING BAD CISDS"
> "A bearish CISD is invalid if there's no closure below the consecutive up close candles."

> "A bullish CISD is invalid if there's no closure above the consecutive down close candle."

> "Pay extra attention to the word "Consecutive""

Grafico: due pannelli etichettati **"Invalid CISD+"**. Dettaglio operativo letto
dall'immagine: in entrambi i pannelli la wick **sfiora** il gruppo di candele
consecutive, ma la **chiusura non oltrepassa** il gruppo → il CISD è invalido. La
regola riguarda quindi la **chiusura**, non il tocco: una wick oltre il livello non
basta (verificato su entrambi i pannelli della slide).

### Slide 4 — "USING CISDS IN THE MARKET ACCURATELY"
> "CISD is not a pattern."

> "Don't treat CISD like a pattern, you will lose trades and blow your account."

> "Always use CISD in context of the high-timeframes."

### Slide 5 — "CHART EXAMPLES 1"
> "$NQ during New York AM / HTF Bias Aligned / SMT to confirm Manipulation Phase /
> Entry at CISD"

Grafico: etichetta "SMT", zona di squilibrio, movimento ribassista su NQ.

### Slide 6 — "CHART EXAMPLES 2"
> "$NQ during New York AM / HTF Bias Aligned / SMT to confirm Manipulation Phase /
> Entry at CISD"

Grafico: secondo esempio su NQ con order block e distribuzione.

### Slide 7 — Chiusura
"FOLLOW @ICT / FOR MORE KNOWLEDGE".

## Regole operative

1. **CISD valido rialzista (Bullish CISD)**: chiusura **sopra** un gruppo di candele
   consecutive che chiudono in ribasso.
2. **CISD valido ribassista (Bearish CISD)**: chiusura **sotto** un gruppo di candele
   consecutive che chiudono in rialzo.
3. **La parola chiave è "Consecutive"**: le candele del gruppo devono essere consecutive;
   un gruppo interrotto non conta (la slide lo ripete due volte).
4. **Il CISD non è un pattern**: usarlo **nel contesto dei timeframe alti**, mai come
   segnale isolato — il post avverte che trattarlo da pattern fa perdere i trade e
   "soffia" il conto.
5. **Catena operativa degli esempi** (stessa nei due esempi):
   - mercato: **$NQ durante la sessione New York AM**;
   - **HTF Bias allineato** (bias dei timeframe alti);
   - **SMT per confermare la fase di Manipulation**;
   - **ingresso al CISD**.

## Invalidazioni / cosa scarta

- **Bearish CISD senza chiusura sotto le candele consecutive up-close** → invalido.
- **Bullish CISD senza chiusura sopra le candele consecutive down-close** → invalido.
- **Candele non consecutive** → il gruppo non è isolabile, il CISD decade.
- **CISD senza contesto HTF** → uso errato per definizione del post (non è un pattern).
- **CISD senza SMT a confermare la Manipulation** e senza bias HTF allineato → negli
  esempi la catena è completa solo con tutte le conferme.

## Timeframe / sessione

- **Sessione esplicita negli esempi: New York AM** (solo negli esempi su NQ, slide 5-6).
- **Timeframe**: la regola generale richiede il contesto dei **timeframe alti**; nessun
  timeframe specifico (15m/1H/H4) è indicato per l'esecuzione dell'ingresso.

## Cosa misurare

1. **Definizione operativa di "consecutive"**: quante candele consecutive minimo per un
   gruppo valido (1? 2? 3?) — è il parametro chiave, oggi solo qualitativo.
2. **Distanza della chiusura oltre il gruppo**: la chiusura "above/below" quanto deve
   oltrepassare l'ultima candela del gruppo (in % di range o in punti) per contare come
   conferma.
3. **Catena completa vs CISD isolato**: frequenza e tasso di successo del setup quando
   tutte le condizioni degli esempi sono presenti (sessione NY AM, bias HTF allineato,
   SMT sulla Manipulation, ingresso al CISD) rispetto al solo CISD — è il test diretto
   dell'avvertimento "CISD is not a pattern".
4. **Sessione**: verificare se la New York AM produce CISD con esito migliore rispetto
   alle altre sessioni (il post la usa in entrambi gli esempi).
5. **SMT come conferma della Manipulation**: quanto spesso la divergenza SMT anticipa la
   fase di manipulation che il CISD poi conferma.

## Collegamenti nel repo

- `modelli-multi-timeframe-cisd-reversal-entry.md` — contiene già una sezione sul "CISD
  Trading Model" (post DfZxfb_kn9Y): da confrontare con le definizioni di questo post
  (consecutive up/down close candles).
- `DTxk8ieEhKT-smt-smart-money-technique-complete-guide.md` (in `ocr/`) — guida completa
  alla SMT citata dalla catena di esempi.
- `london-open-model.md` — modello d'apertura sulle killzone, stessa famiglia
  "bias + manipulation + ingresso".

## Limiti e avvertenze

- Le slide danno regole qualitative ("consecutive", "closure above"): in laboratorio
  vanno tradotte in conteggi e soglie numeriche.
- I due esempi sono su **NQ in New York AM**: non è detto che la catena valga su tutti gli
  strumenti e sessioni, è un'osservazione da verificare, non una regola dimostrata.
- Nessuno stop, target o size indicato.