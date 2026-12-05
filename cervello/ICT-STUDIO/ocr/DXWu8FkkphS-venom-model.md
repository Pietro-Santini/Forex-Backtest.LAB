# Venom Model — strategia intraday sui fakeout della NY open (post Instagram @ict)

Fonte: `https://www.instagram.com/p/DXWu8FkkphS/` (pagina @ict, 276K follower), pubblicato
**20 aprile 2026** (`time datetime="2026-04-20T13:30:10Z"`, letto «32 settimane» fa il 5 dicembre
2026). Caption: «👁️ ICT Venom Model — Follow @ict for real trading knowledge — #ict #trading
#icttrading #xᴀᴜᴜsᴅ #bitcoin». ~16 commenti.

Carousel di **6 slide**, lette tutte il 5 dicembre 2026 aprendo direttamente le immagini CDN (il
click «Avanti» dell'embed è inaffidabile). Nessuna immagine salvata nel repository, nessun caption
copiato.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «VENOM MODEL — A STEP BY STEP GUIDE» — firma `@ICT` (immagine: serpente
  gigante in una cattedrale).
- **Slide 2 (indice)**: «TABLE OF CONTENT — Venom Model Overview / Understanding the Venom Model /
  How the Model Works / Why It Works».
- **Slide 3**: «VENOM MODEL OVERVIEW — A Complete Step-by-Step Guide» (grafico: due pannelli —
  «London» a sinistra con box azzurro, «New York» a destra con box rosso sopra e verde sotto).
- **Slide 4**: «UNDERSTANDING THE VENOM MODEL — This is an intraday strategy for US indices.
  Built to capture fakeouts during the NY open, followed by sharp reversals.»
- **Slide 5**: «HOW THE MODEL WORKS
  - Identify the 90-minute range between 08:00–09:30 NY time.
  - At the NY open, price takes out the range high or low.
  - A sharp reversal follows in line with the trend.»
  (grafico: segmento «90 min range» 08:00–09:30, poi «Sweep» fuori dal range alle 09:30 e
  inversione).
- **Slide 6**: «WHY IT WORKS — Smart money takes liquidity before moving price in the real
  direction. We capitalize on the reversal for 50–80 ticks.» (grafico: ripetizione del ciclo con
  box verde/rosso e freccia di inversione).

## Regole operative

1. **Ambito**: strategia **intraday per indici USA** (US indices: US30/NAS100/SP500 — il post
   dice «US indices» senza elencarli; in laboratorio va misurato quale lo rispetta meglio).
2. **La finestra**: si costruisce il **range dei 90 minuti fra le 08:00 e le 09:30 ora di New
   York**. Non è la sessione di Londra: è la mezz'ora che chiude prima dell'apertura di Wall
   Street.
3. **Il segnale**: **all'apertura di New York (09:30 NY)** il prezzo **buca il massimo o il minimo
   del range** — è il *fakeout* (sweep della liquidità), non un breakout da seguire.
4. **L'ingresso**: dopo il buco si entra **nella direzione opposta**, sulla **inversione netta**,
   «in linea con il trend» (cioè il trend del giorno/contesto, non del singolo buco).
5. **Obiettivo dichiarato**: **50–80 tick** sull'inversione. È l'unico numero del post e vale come
   ordine di grandezza del movimento atteso, non come target rigido.
6. **Perché funziona (ragionamento del post)**: «smart money takes liquidity before moving price
   in the real direction» — il buco delle 09:30 serve a prendere la liquidità oltre il range, poi
   il prezzo va nella direzione reale. È la logica del liquidity sweep applicata a una finestra
   oraria precisa.
7. **Relazione Londra/NY**: il grafico della slide 3-4 mostra due pannelli distinti («London» e
   «New York»): il range 08:00–09:30 NY è a cavallo fra **chiusura di Londra** (16:00 Londra =
   11:00 NY... attenzione: 08:00–09:30 NY corrisponde a 13:00–14:30 ora di Londra, quindi **non**
   è la chiusura di Londra) e apertura di Wall Street. Il post sembra suggerire che il setup
   nasca dal proseguimento/assestamento del movimento di Londra: il fakeout delle 09:30 NY
   ribalta la direzione presa in quel range. Da misurare, non dare per certo.

## Invalidazioni / cosa scarta

- **Buco senza inversione**: se il prezzo oltrepassa il massimo/minimo del range e prosegue nella
  stessa direzione, il fakeout non si è verificato → nessun ingresso. Il post non dice quanto
  aspettare la conferma: in laboratorio serve una regola (chiusura di candela sotto/sopra il
  livello, o N tick di rientro).
- **Fuori dalla finestra 08:00–09:30 NY**: un range costruito in altre ore non è il modello.
- **Ingresso anticipato**: entrare appena il prezzo buca è l'errore opposto — il post richiede
  l'inversione «sharp», non il tocco.
- **Trend contrario**: «in line with the trend» — se il trend del giorno è opposto alla direzione
  del buco-inversione, il modello non si applica (serve una definizione misurabile di "trend").
- **Strumenti fuori scope**: il post dice «US indices»; su FX/cripto il comportamento delle 09:30
  NY può non ripetersi — da misurare, non estendere per analogia.

## Timeframe / sessione

- **Sessione**: `08:00–09:30 NY time` per il range; ingresso **all'apertura di New York (09:30)**.
- **Timeframe del grafico**: non dichiarato. La logica "90 minuti di range + sweep + inversione" è
  compatibile con M5/M15 intraday; il target in tick (50–80) suggerisce uno strumento molto
  granulare (indici USA, tick piccoli) → timeframe basso. Da misurare.
- **Nessun riferimento alla killzone 10:00–11:00 o ad altre sessioni**: il modello ha una sola
  finestra, dichiarata.

## Cosa misurare / come verificarlo

1. **Frequenza**: su US30/NAS100/SP500, quante volte al giorno il prezzo buca il range 08:00–09:30
   NY all'apertura? Quante di queste si invertono entro N minuti?
2. **Efficacia dell'inversione**: dopo il buco, qual è la distribuzione del movimento a 5, 15, 30,
   60 minuti? Quante volte si raggiungono i 50–80 tick? (Il numero del post è verificabile.)
3. **Il trend come filtro**: definire operativamente il "trend" (es. posizione vs media, o direzione
   del movimento delle ore precedenti) e misurare quanti falsi segnali elimina.
4. **Conferma dell'inversione**: tarare la regola d'ingresso — rientro di X tick, chiusura di
   candela M5 oltre il livello del range, o MSS sul timeframe basso — e confrontarle.
5. **Dipendenza dallo strumento**: ripetere su XAUUSD e su un FX maggiore per vedere se il modello
   regge fuori dagli indici (atteso: no, ma va misurato).
6. **Confronto con `../DT0I-mLkuoI-liquidity-sweep-part-2-3.md` e `../london-open-model.md`**: il
   Venom Model è un caso particolare di sweep con finestra fissa; misurare se la specificità
   08:00–09:30 NY batte il generico "sweep degli estremi del range asiatico/londinese".

## Collegamenti

- `../london-open-model.md` e `../london-killzone-*.md` — la sessione di Londra come contesto.
- `../DT0I-mLkuoI-liquidity-sweep-part-2-3.md`, `../DTFp6f8koTS-liquidity-sweep-vs-liquidity-run.md`
  — la logica di sweep/fakeout.
- `../judas-swing.md` — il falso movimento iniziale di sessione con inversione: stessa famiglia.
- `../DXb-uYtErv3-hidden-order-block.md`, `../DXZT0LlEp_E-suspension-block-bullish-setup.md` — gli
  altri due post della stessa ondata (21-22 aprile 2026), stile identico.

## Limiti di questo appunto

- 6 slide, di cui copertina e indice: il contenuto operativo sta in **3 slide**.
- Nessuno stop loss indicato, nessuna gestione della posizione, nessun esempio numerico su un
  giorno reale.
- «50–80 ticks» è un ordine di grandezza senza riferimento allo strumento (i tick valgono diverso
  su US30 vs NAS100).