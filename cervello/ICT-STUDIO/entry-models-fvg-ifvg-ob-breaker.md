# Studio ICT — I 4 modelli di ingresso (FVG, IFVG, Order Block, Breaker Block)

Appunti originali (parole mie), letti il 1 dicembre 2026 da due post della pagina Instagram
pubblica **@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT):

- "Top 4 ICT Entry Models" (8 slide, pubblicato 10 novembre 2026) —
  instagram.com/ict/p/DfkBIb8ioEz/
- "High-Probability Order Block" (13 slide, pubblicato 4 novembre 2026) —
  instagram.com/ict/p/DfUkaSLEaiy/

Nessuna immagine salvata, nessun caption copiato.

## 1. I quattro modelli di ingresso messi a confronto (post "Top 4 ICT Entry Models")

Il post presenta FVG, IFVG, Order Block e Breaker Block non come semplici zone da disegnare, ma
come **quattro ricette operative** separate, ciascuna con la propria sequenza, il proprio punto
di ingresso preciso e la propria conferma:

1. **Fair Value Gap Model**: Strong Move → FVG si forma → il prezzo ritraccia → conferma d'ingresso.
   - **Entry**: al 50% del FVG oppure sull'intero gap ("50% FVG or Full Gap").
   - **Conferma**: Market Structure Shift su timeframe inferiore.
   - **Confluenza**: bias di timeframe superiore + liquidity sweep.
   - Motto del post: "Don't Chase the Move. Trade the Retracement."

2. **Inversion FVG (IFVG) Model**: un FVG fallisce (il prezzo lo attraversa del tutto) → la
   struttura cambia → nello stesso punto si forma un IFVG, che ora funziona da **supporto/
   resistenza invertito** rispetto al ruolo originale del FVG → il prezzo lo ritesta.
   - **Entry**: sul retest dell'IFVG o alla chiusura di conferma.
   - **Conferma**: Market Structure Shift + displacement pulito.
   - **Confluenza**: liquidity sweep.
   - Motto: "When the Gap Fails, Watch the Flip."

3. **Order Block Entry Model**: Strong Move → si identifica l'Order Block → il prezzo ritraccia →
   conferma d'ingresso.
   - **Entry**: all'apertura dell'OB oppure al suo livello 50% ("OB Open or 50% Level") — questo è
     più preciso della definizione generica "ultima candela opposta al displacement" già annotata
     in `liquidity-premium-discount.md`.
   - **Conferma**: struttura sul timeframe inferiore.
   - **Confluenza**: OB "fresco" (non ancora testato) + displacement forte.
   - Motto: "Find the Origin. Wait for the Return."

4. **Breaker Block Model**: un Order Block fallisce (il prezzo lo attraversa) → la struttura
   cambia (MSS) → si identifica il Breaker Block nello stesso punto → il prezzo lo ritesta.
   - **Entry**: sul retest del Breaker Block con rigetto (rejection).
   - **Conferma**: Market Structure Shift.
   - **Confluenza**: liquidity sweep + contesto di timeframe superiore.
   - Motto: "Old Support Becomes Resistance. Old Resistance Becomes Support."
   - **Definizione utile**: il Breaker Block è quindi, come l'IFVG, un oggetto che nasce dal
     **fallimento** di un altro oggetto (l'Order Block) seguito da un cambio di struttura — stessa
     logica concettuale dell'IFVG ma applicata all'Order Block invece che al FVG.

## 2. Dieci regole pratiche sull'Order Block (post "High-Probability Order Block")

Questo post approfondisce solo il modello Order Block, con 10 punti che aggiungono dettagli non
presenti altrove:

1. **Buy the Discount, not the Premium**: individuare il dealing range, segnare l'equilibrio al
   50%, e cercare Order Block rialzisti solo sotto quel livello (stesso principio di
   `liquidity-premium-discount.md`, qui applicato come filtro esplicito per scegliere quale OB
   considerare).
2. **La zona giusta cambia tutto**: non ogni Order Block ribassista merita attenzione — solo
   quelli che si formano in zona Premium (e simmetricamente i rialzisti in zona Discount),
   aspettando poi la conferma della reazione.
3. **Trova l'origine del movimento**: identificare l'OB "responsabile" del displacement (quello
   da cui è partito il movimento forte), segnarne i confini, aspettare il retest, osservare la
   reazione.
4. **Lo sweep costruisce il setup**: prima di fidarsi di un Order Block, cercare che ci sia stata
   una presa di liquidità precedente — uno sweep prima dell'OB aggiunge contesto e rafforza la
   narrativa del trade (non è un dettaglio opzionale, è una condizione che rende l'OB più
   affidabile).
5. **L'FVG rivela lo slancio**: un Fair Value Gap pulito formatosi durante lo stesso displacement
   forte che ha creato l'OB aggiunge confluenza al setup.
6. **Niente slancio, niente convinzione**: un Order Block di qualità deve essere supportato da un
   displacement forte — sequenza: Order Block → espansione aggressiva → potenziale retest. Un OB
   senza movimento deciso dopo non è affidabile.
7. **Il potere della confluenza**: quando l'Order Block (zona di reazione) e l'FVG (zona di
   squilibrio) coincidono nello stesso punto, il setup guadagna conferma aggiuntiva.
8. **Una zona, due motivi**: stessa idea del punto 7, ribadita — l'OB segna il livello strutturale,
   l'FVG aggiunge la confluenza di squilibrio; insieme creano un'area di potenziale rigetto più
   solida di uno dei due singolarmente.
9. **Non tradare alla cieca il timeframe inferiore**: prima di fidarsi di un OB su timeframe
   basso, verificare che sia allineato con la struttura più ampia — timeframe superiore per la
   direzione, timeframe inferiore per la precisione d'ingresso.
10. **La posizione viene prima dell'esecuzione**: un Order Block è più significativo quando si
    forma in corrispondenza di un livello chiave di timeframe superiore; senza quel contesto, anche
    un setup che sembra pulito sul grafico può fallire.

**Nota**: in questo post compaiono le etichette `CRT` e `KILL ZONE` sui grafici accanto all'OB,
ma senza spiegarle di nuovo (il CRT era già descritto in dettaglio in altri post letti da altri
blocchi di questo studio); qui vengono solo segnalate come contesto visivo, non come regola
nuova.

## Perché serve — confronto con `analista_ict.py`

- `order_block_detector(candele, displacement)` oggi individua l'Order Block come "ultima candela
  opposta al displacement", senza calcolare un punto di ingresso preciso al suo interno: i due
  post qui sopra danno due regole di entry puntuali mai annotate prima — **50% del livello** (sia
  per il FVG sia per l'OB) oppure l'**apertura della zona**. Oggi il motore si limita a produrre
  l'oggetto OB/FVG come intervallo, senza calcolarne il punto medio come livello di ingresso
  operativo.
- `ifvg_detector(candele, fvg_lista)` esiste già, ma non esiste un **Breaker Block detector**: il
  concetto "OB che fallisce + MSS + stesso ruolo invertito" applicato all'Order Block (anziché al
  FVG) non ha ancora un rilevatore equivalente a `ifvg_detector()`.
- Il punto 4 (lo sweep prima dell'OB rafforza il setup) e il punto 9 (non fidarsi del timeframe
  basso senza contesto HTF) sono esattamente il tipo di controllo che manca ancora alla "catena"
  sequenziale già annotata come idea aperta in `liquidity-premium-discount.md`
  (`setup_sequenziale()`): qui vengono enunciati come criteri espliciti di qualità del setup, utili
  per dare un punteggio di affidabilità a un Order Block invece di trattarli tutti allo stesso
  modo.

## Idea per il motore ICT (non ancora implementata)

1. Aggiungere a `order_block_detector()` e a `fvg_detector()` un campo `entry_50` (punto medio
   della zona) oltre ai confini già calcolati, per avere un livello di ingresso operativo pronto
   all'uso.
2. Scrivere un `breaker_block_detector()` sul modello di `ifvg_detector()`: cerca un Order Block
   "mitigato/fallito" (prezzo che lo attraversa del tutto) seguito da un `bos_detector()`/
   `choch_detector()` nello stesso punto, e lo riclassifica come Breaker Block con ruolo invertito.
