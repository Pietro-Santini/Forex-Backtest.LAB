# Internal Liquidity Order Block — Order Block, Breaker Block, Rejection Block

Fonte: post Instagram pubblico **@ict** ("Inner Circle Trader" — didattica, non il trader
originale ICT), ID `DTht1I3Esat`, pubblicato il **15 gennaio 2026** (data letta nel
pannello laterale del post).
URL: https://www.instagram.com/p/DTht1I3Esat/
Caption (solo per identificare il post): *"Internal Liquidity imbalance"*.

Metodo: **screenshot di ogni slide e lettura diretta dell'immagine**. 7 slide,
carousel completo (la slide 8 è identica alla 7: Instagram resta sull'ultima).
Nessuna immagine salvata nel repo.

## Testo delle slide (trascrizione dalle immagini)

### Slide 1 — Copertina
"INTERNAL LIQUIDITY / ORDER BLOCK" — firma `@ICT`.

### Slide 2 — "Order Block" (orientamento ribassista)
Rettangolo con l'etichetta **"Order Block"** e la scritta **"ORDER BLOCK"** sotto il box.
Sopra il box due candele verdi, dentro il box tre candele rosse in discesa. Lo schema è:
l'ultima candela **verde** (opposta) prima della gamba ribassista rossa.

### Slide 3 — "Order Block" (orientamento rialzista)
Rettangolo con l'etichetta **"Order Block"**. Sopra: una candela verde (l'opposta), dentro
il box tre candele verdi in salita. È lo specchio della slide 2: l'ultima candela **rossa**
prima della gamba rialzista verde.

### Slide 4 — "BREAKER BLOCK"
Etichetta **"BREAKER BLOCK"** in alto e **"Breaker Block"** dentro il rettangolo.
La zona è la stessa della slide 3 ma ora "lasciata indietro" dopo la rottura: il box
racchiude la candela di inversione e la gamba successiva che attraversa.

### Slide 5 — "Rejection Block" (zona sopra)
Etichetta **"REJECTION BLOCK"** e **"Rejection Block"** dentro il rettangolo, in cima al
grafico: candela verde sopra il box, tre candele verdi dentro il box poi discesa rossa.
Il box è sopra il punto di rifiuto.

### Slide 6 — "Rejection Block" (zona sotto)
Etichetta **"REJECTION BLOCK"** e **"Rejection Block"** dentro il rettangolo, in basso:
tre candele rosse in discesa, poi un corpo verde sopra il box. È lo specchio della slide 5.

### Slide 7 — Chiusura
"FOLLOW @ICT / FOR MORE KNOWLEDGE".

## Regole operative (la tassonomia delle slide)

Il post distingue **tre zone**, non una. In laboratorio sono spesso confuse in un unico
"order block".

1. **ORDER BLOCK**: il box è l'**ultima candela di colore opposto** alla gamba che segue.
   - Gamba ribassista (rosse) → l'OB è l'ultima candela **verde** prima (slide 2).
   - Gamba rialzista (verdi) → l'OB è l'ultima candela **rossa** prima (slide 3).
   È il concetto base già presente in repo (`order-block-choch-entry-model.md`).
2. **BREAKER BLOCK**: la zona che era Order Block e viene **attraversata** dal prezzo
   (slide 4). Il box rimane dove sta ma il suo significato cambia: da "zona di ingresso"
   diventa "zona di rottura consumata". È la definizione di *breaker* già usata in
   `breaker-blocks-tipi-e-pattern.md`.
3. **REJECTION BLOCK**: la zona che segna un **rifiuto** del prezzo, non una candela di
   partenza (slide 5-6). Il box è sopra (rifiuto rialzista) o sotto (rifiuto ribassista)
   e racchiude le candele che precedono l'inversione. La differenza dall'Order Block è che
   qui non si guarda il "colore opposto" ma il **respingimento**.

## Invalidazioni / cosa scarta

- Un box segnato su una candela dello **stesso colore** della gamba successiva → non è un
  Order Block (la slide richiede il colore opposto).
- Un Breaker Block richiesto **prima** che il prezzo attraversi la zona → se il prezzo non
  ha ancora rotto, è ancora un Order Block, non un breaker.
- Un Rejection Block segnato su una candela che **non respinge** (nessuna inversione
  immediata dopo) → il nome "rejection" perde significato.
- Il post non indica **estensione** della zona (corpo pieno vs 50% vs ombra inclusa),
  né stop, target, size, timeframe, sessione o strumento. Vanno fissati a monte.

## Timeframe / sessione

- **Nessun timeframe dichiarato** nelle slide. Nei commenti sotto il post un follower
  chiede *"What is the time frame used? 3 min"* — e non riceve risposta nel thread
  visibile: il post non lo dice.
- Nessuna killzone o sessione indicata.
- Per il laboratorio: da verificare separatamente (il concetto di "internal" nel titolo
  suggerisce liquidità interna, tipicamente timeframe medio-basso, ma è un'inferenza non
  scritta).

## Cosa misurare

1. **La differenza fra le tre zone è misurabile?** Contare quante volte uno stesso box
   soddisfa contemporaneamente le definizioni di Order Block, Breaker Block e Rejection
   Block. Se la sovrapposizione è alta, le tre slide descrivono la **stessa** zona con tre
   nomi (e il contributo del post è zero); se è bassa, sono tre filtri distinti.
2. **Il breaker conta?** Misurare la performance dell'ingresso su una zona OB **dopo** la
   rottura (breaker) rispetto all'ingresso sulla stessa zona **prima** della rottura
   (order block). È l'unico confronto che dà senso alla slide 4.
3. **Il "respingimento" del rejection block**: quantificare il rapporto ombra/corpo
   sull'ultima candela dentro il box e verificare se la soglia separa i casi che invertono
   da quelli che continuano.
4. **Colore opposto vs altre definizioni**: verificare se "ultima candela di colore opposto"
   è più predittiva di altre definizioni di OB (es. candela di massimo volume, ultima
   candela di una sequenza di N).

## Collegamenti nel repo

- `breaker-blocks-tipi-e-pattern.md` — breaker block, già presente.
- `DU3FqroEuwF-finding-best-order-blocks-in-3-steps.md` — i 3 filtri per selezionare l'OB
  migliore; da incrociare con la tassonomia di questo post.
- `order-block-choch-entry-model.md`, `internal-liquidity-order-block.md`,
  `hidden-order-block-due-fvg.md` — OB interno e OB nascosto, coerenti col titolo.
- `come-usare-fvg-bisi-sibi.md`, `DUlErY2kibh-the-best-fair-value-gap-complete-guide.md` —
  il rapporto FVG/imbalance che compare come gamba di displacement.

## Limiti e avvertenze

- Le slide usano solo **grafici**: nessuna spiegazione testuale, solo etichette. La lettura
  delle regole è ricostruita dai disegni.
- Il termine "Internal Liquidity" compare nel titolo e nella caption ma **non viene definito**
  in nessuna slide: è un termine lasciato sospeso.
- Nessuna prova statistica: è una tassonomia visiva, da verificare sui dati.