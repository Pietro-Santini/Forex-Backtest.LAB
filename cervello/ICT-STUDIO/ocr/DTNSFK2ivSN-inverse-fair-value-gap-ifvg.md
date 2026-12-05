# Inverse Fair Value Gap (IFVG) — come identificarlo e come si gira il segno del gap

Fonte: post Instagram pubblico **@ict** ("Inner Circle Trader" — didattica, non il trader
originale ICT), ID `DTNSFK2ivSN`, pubblicato il **7 gennaio 2026** (data letta nel pannello
del post; l'indice del repo conferma `2026-01-07T11:19:21Z`).
URL: https://www.instagram.com/p/DTNSFK2ivSN/
Caption (solo per identificare il post): *"📈 Inverse Fair Value Gap / Follow @ict for Real &
Raw Trading knowledge"* — 4491 "mi piace".

Metodo: **screenshot di ogni slide e lettura diretta dell'immagine**. 8 slide, carousel
completo (dopo l'ottava il pulsante "Avanti" scompare). Nessuna immagine salvata nel
repository.

## Testo delle slide (trascrizione letterale dalle immagini)

### Slide 1 — Copertina
"INVERSE FAIR VALUE GAP (IFVG) / @ICT".

### Slide 2 — Definizione
Titolo: "INVERSE FAIR VALUE GAP (IFVG)" — sottotitolo *"Also called Reverse FVG."*
> "IFVG is a Fair Value Gap that is initially disrespected, but then price comes back to it as
> a reverse FVG."

Grafico: movimento a V; sul minimo la zona etichettata **"IFVG"**.

### Slide 3 — Titolo di sezione
"HOW TO IDENTIFY AN IFVG" (nessun altro testo).

### Slide 4 — Passo 1
"HOW TO IDENTIFY AN IFVG"
> "A bearish FVG is formed that should be respected."

Grafico: due zone etichettate "FVG" su un movimento ribassista; la seconda zona è quella
interessata.

### Slide 5 — Passo 2
"HOW TO IDENTIFY AN IFVG"
> "Price violates that Fair Value Gap."

Grafico: la stessa zona FVG, ora attraversata dal corpo delle candele (il gap viene violato,
non rispettato).

### Slide 6 — Passo 3
"HOW TO IDENTIFY AN IFVG"
> "Once price comes back to that FVG, it is now called IFVG."

Grafico: freccia con **"Buy Here!"** che punta alla zona ormai etichettata "IFVG" (la stessa
zona di prezzo, con polarità invertita).

### Slide 7 — Passo 4
"HOW TO IDENTIFY AN IFVG"
> "Price should respect that IFVG and go higher."

Grafico: dal minimo, il prezzo risale rispettando la zona IFVG.

### Slide 8 — Chiusura
"FOLLOW @ICT / FOR MORE KNOWLEDGE".

## Regole operative (i 4 passi, in ordine)

1. **Formazione dell'FVG "da rispettare"**: un FVG ribassista (nell'esempio) si forma e
   dovrebbe essere rispettato come zona di reazione.
2. **Violazione**: il prezzo **attraversa** quel Fair Value Gap — è il momento in cui
   l'FVG "fallisce". La zona non sparisce.
3. **Ribattezzatura**: quando il prezzo **torna** su quella stessa zona di prezzo, essa si
   chiama **IFVG** (Inverse/Reverse FVG): ha cambiato segno, da resistenza a supporto
   nell'esempio rialzista.
4. **Attesa conferma**: il prezzo *should* rispettare l'IFVG e riprendere la direzione
   ("go higher" nell'esempio). L'ingresso mostrato è sul ritorno del prezzo sulla zona
   ("Buy Here!").

In sintesi: **l'IFVG è lo stesso FVG dopo il fallimento, usato nella direzione opposta**. Il
post non introduce una nuova geometria: rietichetta la zona dopo la violazione.

## Invalidazioni / cosa scarta

- **FVG rispettato al primo tocco**: se il prezzo reagisce sull'FVG prima di attraversarlo,
  non si forma alcun IFVG — il pattern richiede la **violazione** come passo obbligato.
- **Ritorno sulla zona senza rispetto**: se al ritorno (passo 3) il prezzo attraversa di nuovo
  la zona invece di reagire, l'IFVG non ha funzionato: il segno non si è invertito.
- **Direzione attesa mancata**: nell'esempio rialzista il prezzo deve "go higher"; un ritorno
  sotto la zona subito dopo il tocco invalida il setup.
- Il post **non** indica stop, target, size, numero di barre, sessione, strumento o
  timeframe: i parametri vanno fissati a monte in laboratorio.

## Timeframe / sessione

- **Nessun timeframe dichiarato** su nessuna delle 8 slide; nessuna killzone o sessione.
- Nei commenti sotto il post i follower chiedono esattamente questo (*"Which TF?"*) e la
  meccanica (*"Didn't get this IFVG how this FVG, once it got filled"*) — il che conferma che
  il post non risponde: la Sequenza "FVG → violato → ritorno → IFVG" è nelle slide, la
  risposta alle domande no.
- Per il laboratorio: da testare sia come zona singola sia sovrapposta a un FVG opposto
  (BPR), e su entrambi i versi (la slide mostra solo il caso rialzista).

## Cosa misurare

1. **La sequenza completa, non il singolo pezzo.** Misurare quante volte un FVG viene violato
   e poi, al ritorno sulla stessa zona, produce reazione nella direzione opposta. Il
   laboratorio ha già le famiglie `ifvg_sweep` / `ifvg_inv` (nei moduli
   `laboratorio/ricerca_strategie/agente*`): la metrica è il **tasso di rispetto al ritorno**,
   non la sola rilevazione della zona.
2. **Esiti dei 4 passi separatamente.** Contare: (a) quanti FVG si formano, (b) quanti vengono
   violati, (c) quanti violati vengono ri-toccati, (d) quanti ri-toccati reagiscono. La
   catena (d)/(a) è il numero che conta, ed è molto più piccolo di quanto suggerisca il post.
3. **IFVG rialzista vs ribassista.** Il post mostra solo il caso rialzista: verificare se il
   simmetrico ha la stessa frequenza di rispetto.
4. **IFVG vs BPR.** Sovrapposizione fra un IFVG e un FVG opposto nella stessa fascia di prezzo
   (già annotata in `bpr-balanced-price-range.md`): quanto spesso il ritorno sull'IFVG è anche
   un ritorno su un FVG opposto, e se la confluenza alza il tasso di rispetto.
5. **Quanto è "attraversato" l'FVG.** La slide dice "violates" senza soglia: misurare la
   distribuzione di quanto il prezzo OLTREPASSA la zona (corpo vs ombra, percentuale
   dell'altezza del gap) e vedere se una soglia separa i casi che poi funzionano da IFVG.
6. **Distanza temporale fra violazione e ritorno**: quante barre passano in media, e se oltre
   una certa distanza la zona non funziona più.

## Collegamenti nel repo

- `quattro-usi-fvg-e-ifvg.md` — già documenta l'IFVG come "Reversal Model" (FVG disrespected
  → stessa zona con polarità invertita). **Coerente con le slide 2 e 6**: la definizione qui è
  identica; in più questo post aggiunge i **4 passi in sequenza** ("dovrebbe essere rispettato"
  → "violato" → "ritorno = IFVG" → "rispettato e prosegue").
- `entry-models-fvg-ifvg-ob-breaker.md` — l'IFVG come uno dei 4 modelli di ingresso, con
  ingresso al retest dell'IFVG: confermato dalla slide 6 ("Buy Here!" sul ritorno).
- `bpr-balanced-price-range.md` — l'IFVG come metà del BPR: questo post è la base
  definizionale della metà IFVG.
- `DUsyeteEoMA-fvg-failing-ecco-il-rimedio.md` (ocr/) — l'FVG che fallisce: probabile stessa
  meccanica dal lato del "rimedio", da confrontare.
- `bearish-crt-cinque-zone-reazione.md` — "Inversion FVG (IFVG)" come zona di resistenza: stessa
  logica, lato ribassista.
- `DTaAqxTEuVX-imbalance-ict-concepts.md` (ocr/) — "FVG Fail → Inverse FVG" tra le sette zone
  di imbalance: allineamento concettuale.
- `come-usare-fvg-bisi-sibi.md` — FVG/SIBI/BISI: Family di zone da non confondere con l'IFVG.
- Nel codice: famiglie `ifvg` / `ifvg_sweep` / `ifvg_inv` in
  `laboratorio/ricerca_strategie/agente1_ricerca.py`, `agente4_ricerca.py`
  (`gen_ifvg`), `agente21_segnali.py`, `agente23_ricerca.py`, `agente24_ricerca.py` — un
  rilevatore IFVG **esiste già**: il contributo di questo post è la verifica della **sequenza**
  (formazione → violazione → ritorno → reazione), non del disegno.

## Limiti e avvertenze

- Le slide danno la **meccanica**, non le soglie: "initially disrespected", "violates",
  "comes back", "should respect" sono espressioni qualitative da tradurre in numeri.
- Il post non lega l'IFVG a una **sessione** o a un **timeframe**: la scelta operativa resta
  del laboratorio.
- I grafici sono stilizzati: da non trattare come esempi storici reali.
- Nei commenti un follower dichiara di non aver capito il passaggio ("once it got filled"):
  il punto delicato è che la zona **non sparisce** dopo la violazione, cambia nome e segno.