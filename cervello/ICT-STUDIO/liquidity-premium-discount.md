# Studio ICT — Liquidity e Premium/Discount

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto due post completi della
pagina Instagram pubblica **@ict** ("Inner Circle Trader" — didattica, non il trader originale
ICT) con Claude in Chrome. **Non sono copie dei caption**: sono la mia comprensione dei concetti,
riformulata per essere usata da `analista_ict.py` e dagli altri motori del progetto. Nessuna
immagine della pagina è stata salvata qui o altrove nel repository.

Fonte: instagram.com/ict, post "Understanding Liquidity" (9 slide) e "ICT Premium / Discount
Liquidity Sweep Setup" (10 slide), entrambi letti per intero il 1 dicembre 2026.

## Nota di collegamento (swing points, regola a 3 candele)

Il post instagram.com/ict/p/DXedWG_EvOo/ ("ICT Mastering swing points is a game changer", 8
slide, pubblicato il 23 aprile 2026, letto il 2 dicembre 2026) copre solo le fondamenta: uno
swing high/low si identifica con una sequenza di 3 candele (si guarda ai massimi delle 3 per uno
swing high, ai minimi per uno swing low) — stessa regola fractal già implementata da
`swing_points()`. Nessun elemento nuovo rispetto a quanto già coperto qui e nel resto dello
studio.

## 1. I tipi di liquidità (dove il mercato "va a prendere" gli stop)

- **Swing High / Swing Low Liquidity**: sopra uno swing high ci sono gli stop di chi è short e
  gli ordini di chi vuole comprare breakout; sotto uno swing low, il simmetrico per i long.
- **Range High / Low Liquidity**: stessa idea applicata ai massimi/minimi di un range laterale
  (non un singolo swing, ma i bordi di una fascia di prezzo che si ripete).
- **Equal Highs / Equal Lows**: quando il prezzo tocca due o più volte (quasi) lo stesso livello,
  lì si accumula liquidità concentrata — un bersaglio più "pulito" di un singolo swing perché il
  mercato tende a volerlo raggiungere prima di invertire.
- **Internal Range Liquidity (IRL) = FVG**: a differenza delle precedenti (liquidità "esterna",
  fuori dal range), il Fair Value Gap è liquidità **interna** al range: una zona di squilibrio tra
  compratori e venditori lasciata da un movimento rapido, che il prezzo tende a tornare a
  "riempire" prima di proseguire.

**Perché serve**: `analista_ict.py` ha già `equal_highs_lows()` e `liquidity_sweep()` — questa
distinzione (esterna vs interna/FVG) conferma che la logica attuale è nella direzione giusta, ma
non distingue ancora esplicitamente range high/low da swing high/low come due famiglie separate
di liquidità "esterna" — oggi tratta solo gli swing.

## 2. Il modello Premium / Discount (dove cercare l'ingresso, non solo la direzione)

- Si definisce prima un **dealing range**: uno swing high e uno swing low significativi che
  delimitano il range di trading corrente.
- Il punto medio del range (**equilibrium**, 50%) divide il range in due metà:
  - **Premium** (sopra il 50%): prezzo relativamente "caro" — zona dove cercare vendite.
  - **Discount** (sotto il 50%): prezzo relativamente "economico" — zona dove cercare acquisti.
- La regola pratica: in un modello rialzista si cerca l'ingresso **in discount**, mai in
  premium; nel modello ribassista, il contrario.

**Perché serve**: `analista_ict.py` ha già `premium_discount_detector()` con la stessa identica
definizione (equilibrio = (max_h + min_l) / 2) — confermato corretto dal confronto con la fonte.

## 3. La sequenza completa di un setup rialzista (i 7 passi, in ordine)

Questa è la parte più preziosa: non i concetti isolati, ma **l'ordine esatto** in cui ICT li mette
insieme per decidere un ingresso. Tradotta e riassunta con parole mie:

1. **Definisci il dealing range**: individua uno swing high e uno swing low significativi.
2. **Identifica premium e discount**: calcola il 50% del range; in un modello rialzista l'area
   di interesse è la metà discount.
3. **Individua la sell-side liquidity**: equal lows o swing low significativi dentro la zona
   discount — sono il bersaglio probabile del prezzo prima di girare.
4. **Aspetta lo spazzamento (liquidity sweep)**: il prezzo deve scendere SOTTO quel livello di
   liquidità — un movimento rapido sotto i minimi seguito da un rifiuto è il segnale di una
   possibile inversione rialzista. Non si entra solo perché il prezzo è "in discount": serve lo
   sweep.
5. **Conferma il cambio di struttura rialzista (bullish MSS)**: dopo lo sweep, serve un
   displacement (movimento deciso) che rompa chiaramente sopra il precedente massimo minore
   (lower high) — quella rottura è il Market Structure Shift.
6. **Individua l'Order Block rialzista**: l'ultima candela ribassista prima del displacement che
   ha causato l'MSS. Quella candela segna la zona di possibile ingresso quando il prezzo
   ritraccia.
7. **Esegui e gestisci**: aspetta la conferma rialzista sul ritracciamento nell'Order Block prima
   di considerare l'ingresso vero e proprio; poi gestisci il trade.

## Nota di collegamento

Il post instagram.com/ict/p/DbIxwDBijIq/ ("The Premium and Discount", 9 slide, pubblicato il 23
luglio 2026, letto il 2 dicembre 2026) ripete la stessa definizione base di Dealing Range,
Equilibrium (50%), Premium e Discount già descritta qui, con la stessa regola "non vendere in
discount, non comprare in premium" — nessun elemento nuovo da aggiungere.

Il post instagram.com/ict/p/DXo3c-NEmgM/ ("ICT The Best Reversal Patterns", 5 slide, pubblicato
il 27 aprile 2026, letto il 2 dicembre 2026) descrive la stessa sequenza (prezzo entra in
premium/discount, forma uno swing locale, sweep di quello swing, shift con chiusura oltre le
candele precedenti, la zona CISD/OB diventa supporto/resistenza) già coperta sopra — nessun
elemento nuovo.

**Perché serve — confronto diretto con `analista_ict.py`**: la pipeline di `analizza_asset()`
chiama già, nell'ordine giusto in termini di dati disponibili, `liquidity_sweep()` →
`fvg_detector()`/`ifvg_detector()` → `order_block_detector(candele, displacement_detector(candele))`
→ `bos_detector()` → `choch_detector()` → `displacement_detector()` → `premium_discount_detector()`.
Tutti i pezzi singoli esistono e sembrano corretti nella definizione. **Quello che NON esiste
ancora è la CATENA**: oggi ogni rilevatore produce la sua lista di oggetti indipendentemente, ma
nessun codice verifica che accadano nell'ordine giusto (prima il sweep, poi l'MSS nella direzione
opposta allo sweep, poi l'OB appena prima del displacement che ha causato quell'MSS) per
costruire un **setup completo e sequenziale** come quello descritto sopra. Le `confluenze()`
odierne guardano se più timeframe hanno oggetti vicini nello stesso punto, non se la sequenza
causale (sweep → MSS → OB) è rispettata.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Scrivere un rilevatore nuovo, es. `setup_sequenziale()`, che prende gli oggetti già calcolati
(liquidity_sweep, bos/choch, order_block) di un timeframe e verifica che siano concatenati nel
tempo nell'ordine dei 7 passi sopra, producendo un oggetto "setup A+" solo quando la sequenza
completa è rispettata — questo è probabilmente il pezzo che renderebbe l'analista capace di dire
"questa è un'opportunità A+" invece di limitarsi a elencare oggetti sparsi.

## Da studiare ancora (prossima sessione)

Letti solo 2 post su 139. Restano da leggere almeno: "The Rejection Block Trading", "How to Spot
an A+ Setup", "Asian Range Strategy" (probabile AMD/sessioni), "Liquidity & Inducement", "How to
Avoid a Fakeout", "ICT Daily Bias" — e cercare esplicitamente post su Order Block "puro", IFVG,
AMD (Accumulation-Manipulation-Distribution), visti solo di sfuggita nella griglia ma non ancora
aperti e letti per intero.
