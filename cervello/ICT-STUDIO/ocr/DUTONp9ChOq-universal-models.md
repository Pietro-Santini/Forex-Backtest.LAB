# Universal Models — One framework, all market conditions (IRL/ERL: continuation, retracement, reversal)

Appunti originali (parole mie), letti il 4 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), 7 slide, pubblicato
3 febbraio 2026. **Estrazione per scansione immagine** (screenshot di ogni slide + lettura diretta
dell'immagine): nessuna immagine salvata, nessun caption copiato, nessuna stringa cercata nel
sorgente.

Fonte: https://www.instagram.com/p/DUTONp9ChOq/ — carousel di **7 slide** (verificato: 7 puntini),
slide 1..7 lette per intero il 4 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «UNIVERSAL MODELS / ONE FRAMEWORK. / ALL MARKET CONDITIONS.» — firma
  `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENTS — MXMs are POP & the Universal models
  - IRL > ERL = Continuation
  - ERL > IRL = Retracement
  - ERL > ERL = Reversal».
- **Slide 3**: «MXMS / POP DRIVEN — MXMs = Market eXtension Models. They are POP-driven and
  universal. Works across sessions, pairs, and timeframes.»
- **Slide 4**: «IRL -> ERL — Price expands from Internal Range Liquidity to External Range
  Liquidity. 📈 Continuation» — grafico con «ERL» in alto, «IRL» in basso: il prezzo sale dall'IRL
  (interiora del range) all'ERL (esterno, il target).
- **Slide 5**: «ERL -> IRL — Price reacts from External Range Liquidity back to Internal.
  🔄 Retracement» — grafico con «ERL» in alto, «IRL» in basso, reazione dall'esterno verso
  l'interno.
- **Slide 6**: «ERL -> ERL — Price fails to continue and shifts structure. ↪️ Reversal» — grafico
  con «Range High» e «Range Low» segnati: rottura dell'ERL alto, ripudio, e il prezzo torna al
  Range Low.
- **Slide 7 (chiusura)**: «FOLLOW @ICT / FOR MORE KNOWLEDGE».

## Regole operative

1. **Il frame è POP (Premium/Discount, "Premium-Discount Array") + i livelli IRL/ERL**:
   - **IRL (Internal Range Liquidity)**: liquidità **dentro** il range.
   - **ERL (External Range Liquidity)**: liquidità **fuori** dal range (i massimi/minimi esterni,
     l'equal highs/lows oltre il range).
   - I **MXM (Market eXtension Models)** sono i modelli che descrivono come il prezzo si muove tra
     questi livelli; sono *POP-driven* (premium/discount) e valgono su tutte le sessioni, coppie e
     timeframe.
2. **I tre modelli universali**, in ordine:
   - **IRL → ERL = Continuation**: il prezzo parte dalla liquidità interna del range e **espande**
     fino alla liquidità esterna. È il modello di continuazione (la gamba nella direzione del bias).
   - **ERL → IRL = Retracement**: il prezzo reagisce dalla liquidità esterna (ha preso i soldi
     fuori dal range) e torna dentro, verso la liquidità interna. È il ritracciamento.
   - **ERL → ERL = Reversal**: il prezzo arriva sull'ERL, **non riesce a continuare**, cambia
     struttura e attraversa il range verso l'ERL opposto. È l'inversione.
3. La direzione di ogni modello si legge con il premium/discount: la continuazione va verso il
   discount (se il bias è rialzista) e prende l'ERL oltre il range; il retracement riporta dal
   premium verso la metà/IL interno.
4. **La regola invariante (dal caption)**: «If you're not inside a model, you're not in a trade» —
   fuori da uno dei tre modelli non si entra. «Discipline beats emotion. Structure beats impulse.»
   «Trade the model. Respect the structure. Stay consistent.»
5. Il caption dichiara lo scopo: Universal Models semplificano la price action e danno chiarezza
   dove gli altri vedono rumore.

## Invalidazioni / cosa scarta

- Prezzo che si muove **senza** passare da un livello di liquidità (IRL o ERL): non è un modello,
  quindi nessun ingresso (regola «not inside a model, not in a trade»).
- **ERL → ERL mancato**: il prezzo tocca l'ERL ma **non** cambia struttura → non è reversal; se poi
  continua, era una continuazione (IRL→ERL) e va riclassificato. Misurare gli errori di
  classificazione.
- Modello letto sul timeframe sbagliato: il post dice esplicitamente che i modelli sono validi su
  più timeframe, ma **non** dice quale usare — va fissato in laboratorio.
- Il post non indica stop, target, size, numero di candele o killzone: è il **frame di
  classificazione**, non l'esecuzione.

## Timeframe / sessione

- «Works across sessions, pairs, and timeframes» — **nessuna combinazione raccomandata**, nessuna
  sessione indicata. Da fissare in laboratorio (probabilmente allineato alla catena dello studio
  `timeframe-alignment-tabella-coppie.md`).
- Tutti e tre i modelli sono descritti sul grafico Intraday (aspetto M15/H1).

## Cosa misurare / come verificarlo

- **Classificatore prima di tutto**: contrassegnare ogni sessione/giornata con uno dei tre modelli
  (IRL→ERL, ERL→IRL, ERL→ERL) e misurare quante giornate restano **non classificate**: se sono
  molte, il frame copre poco.
- Misurare per ogni modello: quanto spesso il movimento arriva **davvero** al livello previsto
  (ERL raggiunto per la continuazione, IRL raggiunto per il ritracciamento, ERL opposto per
  l'inversione).
- Misurare l'inversione specificamente: dopo il tocco dell'ERL, quanto spesso arriva il cambio di
  struttura e quanto tempo ci mette (questo è il trigger del reversal).
- Confrontare i tre modelli su diverse coppie di timeframe: il numero di falsi ERL→ERL (mancata
  inversione) è la metrica che distingue il buon timeframe.
- Metrica di disciplina: quanti ingressi si perdono imponendo «dentro un modello» rispetto a un
  ingresso su qualsiasi segnale (mi aspetto molte meno operazioni e meno rumore).

## Collegamento ai moduli / altri studi

- Premium/discount e PD array: `liquidity-premium-discount.md`, `dealing-range-pd-array-matrix.md`.
- Sessioni/profili: `ict-weekly-profiles.md`.
- Multi-timeframe: `timeframe-alignment-tabella-coppie.md`, `power-of-timeframe-flow.md`.
- Struttura e inversioni: `mss-valido-quattro-criteri.md`.
- Grasso nel codice: `dealing_range()`/zone premium-discount esistono; il pezzo che manca è la
  **classificazione IRL/ERL** della gamba corrente e il serializzatore «modello corrente» su cui
  poi applicare la regola «dentro un modello o niente trade».