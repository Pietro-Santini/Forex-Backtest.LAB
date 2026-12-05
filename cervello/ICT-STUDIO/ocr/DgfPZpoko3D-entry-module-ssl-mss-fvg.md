# Entry Module: SSL + MSS + FVG (uno dei moduli d'ingresso "da imparare")

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **8 slide**, pubblicato
**3 dicembre 2026** (data già registrata in `entry-module-must-learn.md`, presa da Instagram).
**Estrazione per scansione immagine**: screenshot di ogni slide + lettura dell'immagine (sui 1905x2540 px
catturati dalla pagina embed del post). Nessuna immagine salvata nel repo, nessun caption copiato,
nessuna stringa cercata nel sorgente della pagina.

Fonte: https://www.instagram.com/p/DgfPZpoko3D/ — carousel di **8 slide** (verificato: il bottone
"Avanti" scompare dopo l'ottava), slide 1..8 lette per intero il 5 dicembre 2026.
Nota: questo post era già in scheda in `../entry-module-must-learn.md`, ma allora era stato letto
**solo dal mirror testuale** e il contenuto delle slide era risultato illeggibile. Questo file è la
prima lettura vera delle slide.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «ONE OF THE BEST ENTRY MODULE» — firma `@ICT`.
- **Slide 2**: «MSS + DISPLACEMENT
  - Look for a Break in Structure or MSS with displacement in the direction of our intended trade.»
  (grafico: etichette **MSS** e **SSL**).
- **Slide 3**: «FAIR VALUE GAP (FVG)
  - This is a key point in the model.
  - After a break in structure (MSS), there should be an FVG in a displacement leg.»
  (grafico: **MSS**, **SSL**).
- **Slide 4**: «ENTRY MANAGEMENT
  - **ENTRY**: On a test of FVG
  - **STOPLOSS**: Below the swing low
  - **TARGETS**: 1:3 RR at least»
  (grafico: **MSS**, **SSL**, **+FVG** — verifica visiva diretta: il rapporto è «1:3 RR at least», non
  solo «RR at least»).
- **Slide 5**: «TRADE EXAMPLE 1 — SSL + MSS + FVG Retest + Entry + Target 1:3 RR» (grafico: MSS, FVG, SSL).
- **Slide 6**: «TRADE EXAMPLE 2 — SSL + MSS + FVG Retest + Entry + Target 1:3 RR».
- **Slide 7**: «SSL / BSL LIQUIDITY GRAB
  - Wait for price to take out BSL / SSL.
  - If it does not then we have no trade at that time.»
- **Slide 8 (chiusura)**: «FOLLOW @ICT FOR MORE KNOWLEDGE».

## Regole operative

1. **Il modulo è una catena di tre condizioni, nell'ordine**: prima la **liquidità** (prese di
   BSL/SSL, cioè i sell-side/buy-side liquidity sopra/sotto i massimi/minimi precedenti), poi la
   **rottura di struttura (MSS) con displacement**, poi la comparsa di un **FVG**.
2. **Liquidità prima di tutto**: si aspetta che il prezzo «prenda» il BSL o l'SSL. Se il prezzo
   **non** li prende, «we have no trade at that time»: è un **filtro di ingresso**, non un'opzione.
3. **MSS con displacement nella direzione del trade voluto**: la rottura di struttura deve avere
   spostamento (candela/leg di displacement), non una rottura lenta o ritracciata.
4. **Dopo l'MSS deve esserci un FVG dentro la gamba di displacement** (lo slide lo chiama
   «key point in the model»): l'FVG è la **zona di ingresso**, non l'ingresso stesso.
5. **Ingresso**: al **test/ritorno (retest) dell'FVG**, non alla sua prima formazione.
6. **Stop loss**: **sotto il swing low** (nel caso rialzista: sotto il minimo che ha generato la
   struttura), cioè sotto il punto che invaliderebbe l'idea, non a una distanza fissa.
7. **Target**: **almeno 1:3 di rischio/rendimento** (R:R), dichiarato sia sulla slide di gestione sia
   sui due esempi («Target 1:3 RR»).
8. Sequenza esplicita dagli esempi: **SSL → MSS → FVG retest → entry → target 1:3**.

## Invalidazioni / cosa scarta

- **Nessuna presa di liquidità** (BSL/SSL non viene «preso»): nessun trade in quel momento — il post
  lo dice in modo netto, senza alternative.
- **MSS senza displacement**: la rottura di struttura da sola non basta; senza gamba di spostamento
  non c'è l'FVG che il modello richiede.
- **Nessun FVG dopo l'MSS** (o FVG fuori dalla gamba di displacement): la condizione «key point»
  non è soddisfatta, quindi non si entra.
- **Ingresso alla prima formazione dell'FVG** invece che al suo **test/retest**: il modello chiede il
  ritorno sulla zona.
- **Stop sopra/sotto lo swing errato**: lo stop è «below the swing low», quindi uno stop piazzato
  sul minimo interno del ritracciamento viene invalidato dal mercato anche se l'idea è buona.
- R:R **inferiore a 1:3**: il post dice «at least», quindi un'idea con rapporto più basso è fuori
  modulo (in laboratorio va scartata a monte, non aggiustata).

## Timeframe / sessione

- **Nessun timeframe dichiarato** nelle slide: il modulo è presentato come pattern di struttura
  (MSS/SSL/FVG), valido su qualsiasi timeframe, e i grafici non hanno etichette di tempo.
- **Nessuna sessione/killzone** indicata: il post non parla di orario. Da fissare in laboratorio
  (ipotesi da testare, non dal post: applicarlo dentro le killzone note).
- Il modello è **bidirezionale** (BSL/SSL, lato lungo e lato corto) ma gli esempi disegnati sono
  rialzisti.

## Cosa misurare / come verificarlo

- Definire la catena in codice: (1) sweep di un massimo/minimo precedente (BSSL/SSL) → (2) rottura
  di struttura con displacement → (3) FVG dentro la gamba di displacement → (4) ritorno del prezzo
  sull'FVG = ingresso. Contare quante volte la catena si completa per intero in 100 sessioni.
- Misurare il **filtro liquidità**: quante rotture di struttura con FVG capitano **senza** presa di
  BSL/SSL, e quanto rendono — è il test del "no trade at that time".
- Misurare il **ritardo dell'ingresso al retest**: quante volte il prezzo torna sull'FVG, quante
  volte invece corre via (opportunità perse) — è il costo della regola 5.
- Verificare il **1:3**: con stop sotto lo swing low, quanto spesso il target 3R viene raggiunto
  prima dello stop (hit rate) e qual è il payoff effettivo.
- Confrontare «stop sotto lo swing low» con «stop sotto l'intera gamba» e con «stop a X ATR»:
  quanto cambia la dimensione del rischio e quindi il numero di trade ammessi dal rischio fisso.
- Misurare separatamente il caso **FVG non mitigate vs FVG già testate**.

## Collegamento ai moduli / altri studi

- `../entry-module-must-learn.md` — lo stesso post letto prima solo dal mirror testuale: da
  aggiornare con rinvio a questo file.
- `liquidity-sweep-and-run.md`, `fake-reversals-liquidity-trap-conferme.md`, `liquidity-hunt-before-bos.md`
  — la prima condizione (presa di liquidità) e il suo rapporto con la rottura di struttura.
- `fvg-setup-bias-premium-discount-m15.md`, `quattro-usi-fvg-e-ifvg.md`, `fvg-failing-ecco-il-rimedio.md`
  — l'FVG come zona e le sue condizioni di validità.
- `mss-valido-quattro-criteri.md`, `liquidity-imbalance-step-by-step-1min.md` — displacement e
  struttura: il pezzo centrale della catena.
- `breaker-blocks-tipi-e-pattern.md` — l'ordine inverso del mercato (prima struttura, poi
  liquidità): utile per confrontare quale dei due ordini regge sui dati.

## Limiti di questo appunto

- **8 slide, nessuna tabella numerica**: non ci sono soglie, orari, timeframe, simboli o dimensioni.
- I due esempi (slide 5-6) sono disegni didattici, non dati storici: il «1:3» è il target
  dell'esempio, non un risultato misurato.
- Il testo è in inglese e molto sintetico: le regole sopra sono la mia ricostruzione ordinata delle
  frasi letterali delle slide, non un ampliamento.
- La verifica visiva è stata fatta sullo slide 4 (quello con i numeri); gli altri slide sono stati
  letti con OCR locale e controllati a campione.