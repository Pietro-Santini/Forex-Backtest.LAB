# Studio ICT — Modelli multi-timeframe: H4 Reversal, CISD, Top 4 Entry Models

Appunti originali (parole mie), letti il 1 dicembre 2026 dalla pagina Instagram pubblica **@ict**
("Inner Circle Trader" — didattica) con Claude in Chrome. Non sono copie dei caption. Nessuna
immagine della pagina è stata salvata qui o altrove nel repository.

Fonte 1: post "ICT 4-Hour Reversal Entry" (post DfqdE9wktkg, 6 slide), letto per intero il 1
dicembre 2026.

Fonte 2: post "The CISD Trading Model" (post DfZxfb_kn9Y, 6 slide), letto per intero il 1 dicembre
2026.

Fonte 3: post "Top 4 ICT Entry Models" (post DfkBIb8ioEz, 7 slide), letto per intero il 1 dicembre
2026.

Nota aggiunta il 1 dicembre 2026 (seconda sessione): il post "ICT H4 Reversals" (post
De9ZL3Ckvqc, 4 slide, 26 ottobre 2026) descrive lo STESSO modello della sezione 1 qui sotto, con
nomi dei passi leggermente diversi ma identica sequenza causale: STEP 1 identifica il minimo (o
massimo) della candela H4 precedente; STEP 2 aspetta che il prezzo spazzi quel livello
(liquidity raid); STEP 3 individua il POI formato dallo sweep; STEP 4 scende al timeframe M5 e
aspetta un Market Structure Shift rialzista (o ribassista); STEP 5 esegue l'ingresso sul POI dopo
la conferma M5. Un commento sotto quel post nota giustamente "it's basically CRT" — stessa
osservazione già fatta qui sotto. Nessun dettaglio realmente nuovo da aggiungere: i due post sono
varianti dello stesso contenuto (H4 Sweep → M5 Structure Shift → Entry al POI).

## 1. Il modello H4 Reversal Entry: CRT applicato a due soli timeframe (H4 → M5)

È una versione più semplice e specifica del "CRT" (Candle Range Theory) già annotato in
`SPEC-ANALISTA-ICT.md`, qui applicata a una coppia fissa di timeframe:

1. **Aspetta lo sweep del massimo H4 precedente**: il prezzo deve rompere sopra il massimo della
   candela H4 precedente, individuando così il **POI** (Point Of Interest) — la zona su cui si
   baserà l'ingresso.
2. **Passa al grafico M5**: dopo lo sweep sul massimo H4, si scende di timeframe per cercare
   conferma più fine.
3. **Aspetta che si sviluppi struttura ribassista su M5**: solo quando il M5 forma una struttura
   ribassista propria (non basta lo sweep HTF da solo) si individua il possibile punto di vendita
   vicino al POI.
4. **Sequenza riassunta dal post stesso**: `H4 Sweep > M5 Bearish Structure > Entry Confirmation`.
5. **L'esempio completo**: il prezzo si avvicina al POI H4, mostra comportamento ribassista, poi
   — dopo la conferma sul timeframe inferiore — un displacement deciso verso il basso realizza il
   movimento atteso.

**Perché serve**: è il primo post letto finora che dichiara ESPLICITAMENTE una coppia di
timeframe fissa e nominata per il CRT (H4 come livello, M5 come conferma), mentre
`SPEC-ANALISTA-ICT.md` registrava il CRT come concetto generico "D1/H4 e inferiore" senza una
coppia specifica. Conferma che la combinazione `session_high_low`/`prev_day_high_low` (H4 è
coperto nel motore come aggregazione da M1) + `bos`/`choch` su M5 è la strada giusta per
implementare un CRT H4→M5 dedicato, ma oggi `analista_ict.py` non ha un rilevatore che leghi
esplicitamente "sweep su un timeframe" a "struttura di conferma su un timeframe specifico e più
basso" — stessa lacuna del "setup sequenziale" già annotata, qui con la coppia di timeframe
dichiarata nelle slide invece che generica.

## 2. Il modello CISD (Change in State of Delivery)

Concetto nuovo rispetto a tutti i file precedenti: un nome e un acronimo specifici (**CISD**) per
descrivere il cambio di direzione del "modo in cui il prezzo viene consegnato" fra due
timeframe, con una sequenza a 4 passi:

1. **Identifica il livello chiave sul timeframe superiore (HTF)**: sull'HTF si forma prima una
   candela C1, poi una candela C2 che spazza sotto il minimo di C1 e raggiunge uno swing/livello
   chiave significativo.
2. **Passa al timeframe inferiore (LTF)**: la candela HTF C2 contiene al suo interno un'intera
   sequenza di movimenti di prezzo sul timeframe inferiore; si osserva come il prezzo si avvicina
   e reagisce allo stesso livello chiave, ma visto "con lente di ingrandimento".
3. **Aspetta la conferma CISD**: sul LTF, il prezzo spazza lo stesso livello, iniziano a formarsi
   candele di rifiuto, e il prezzo cambia direzione — quel cambio di direzione è il CISD vero e
   proprio. Una volta confermato il CISD, il movimento appena descritto sul LTF **spiega** come si
   è formata la candela C2 sull'HTF.
4. **Aspetta l'espansione**: una volta formato il CISD, il prezzo può espandersi con decisione
   nella nuova direzione a partire dal livello chiave.

Riassunto dato dal post stesso: `HTF Location > LTF Reaction > CISD > Expansion`.

**Perché serve**: il concetto di "candela HTF come contenitore di un'intera sequenza LTF" non era
ancora stato annotato esplicitamente nei file precedenti, anche se è implicito nel modo in cui
`analista_ict.py` già aggrega le barre H1/H4/D1 dalle M1 reali (dichiarando `origine` e copertura
effettiva, come registrato in `SPEC-ANALISTA-ICT.md`, sezione 4). Il CISD stesso, come
meccanismo, è la stessa cosa già coperta da `bos`/`choch` (rottura della struttura dopo uno
sweep) — qui applicata esplicitamente attraverso due timeframe annidati invece che su un solo
timeframe. Non introduce una regola numerica nuova: nessuna soglia di range o tolleranza è
dichiarata nelle slide.

## 3. "Top 4 ICT Entry Models": FVG, IFVG, Order Block e Breaker Block messi a confronto

Questo post riassume in una tabella sintetica quattro modelli di ingresso già tutti verificati
singolarmente nei file precedenti, ma qui per la prima volta messi fianco a fianco con la STESSA
struttura a tre righe (Entry / Confirmation / Confluence) per ciascuno — utile per capire cosa
li accomuna e cosa li distingue:

| Modello | Sequenza | Entry | Confirmation | Confluence |
|---|---|---|---|---|
| Fair Value Gap | Strong Move → FVG Forms → Price Retraces → Entry Confirmation | 50% del FVG o gap pieno | MSS sul timeframe inferiore | Bias HTF + liquidity sweep |
| Inversion FVG (IFVG) | FVG Fails → Structure Shifts → IFVG Forms → Price Retests | Retest dell'IFVG o chiusura confermata | MSS + displacement pulito | Liquidity sweep |
| Order Block | Strong Move → OB Identified → Price Retraces → Entry Confirmation | Apertura dell'OB o livello 50% | Struttura del timeframe inferiore | OB "fresco" + displacement forte |
| Breaker Block | OB Fails → MSS Forms → Breaker Identified → Price Retests | Retest del breaker + rifiuto | Market Structure Shift | Liquidity sweep + contesto HTF |

Frase di sintesi del post: "Old Support Becomes Resistance. Old Resistance Becomes Support" per
il Breaker Block — la stessa definizione già annotata in `SPEC-ANALISTA-ICT.md` ("un Order Block
fallito che poi fa da supporto/resistenza"), qui con la sequenza esplicita a 4 passi
`OB Fails > MSS Forms > Breaker Identified > Price Retests`.

**Perché serve**: conferma — con una fonte indipendente — che tutti e quattro i concetti (FVG,
IFVG, Order Block, Breaker Block) condividono la STESSA forma generale di sequenza (evento
strutturale → ritracciamento → conferma su timeframe inferiore → confluenza con liquidità/bias),
cambiando solo l'oggetto di riferimento. Questo rafforza ulteriormente, con una terza fonte
indipendente dopo i due file precedenti, che il pezzo mancante in `analista_ict.py` non sono i
singoli rilevatori (tutti già implementati e verificati) ma un livello di orchestrazione comune
che, per qualunque oggetto strutturale rilevato, verifichi la stessa forma a 4 tappe
(evento → ritracciamento → conferma LTF → confluenza) prima di dichiarare un setup completo. Il
Breaker Block, in particolare, conferma che non serve un oggetto separato: la logica di
inversione è già coperta concettualmente da `ifvg` più la coppia OB/MSS, come già annotato in
`SPEC-ANALISTA-ICT.md`.

## Collegamento con gli altri file di appunti

- Il modello H4 Reversal Entry e il modello CISD sono entrambi varianti più specifiche della
  stessa idea di fondo già annotata più volte: sweep su un livello (timeframe più alto) seguito
  da conferma strutturale su un timeframe più basso, prima di cercare l'ingresso.
- La tabella dei "Top 4 Entry Models" conferma trasversalmente la sequenza a 7 passi già descritta
  in `liquidity-premium-discount.md` e in `liquidity-traps-e-daily-bias.md`, generalizzandola a
  quattro oggetti diversi invece di uno solo.

## Da studiare ancora (prossima sessione)

Non ancora letti da questa sessione (verificato per identificativo del post, non solo per
titolo): "Order Block (OB)" come post dedicato, "Change of Character (CHoCH)" come post dedicato,
"The Inversion FVG Model" come post dedicato (qui visto solo nel riassunto di "Top 4 ICT Entry
Models"), e tutti i post sotto la riga "ORDER BLOCK (OB)" nella griglia del profilo, non ancora
scorsi da questo blocco di lavoro.
