# Studio ICT — Quattro modelli di trading: Unicorn, Silver Bullet, Power of Three, Turtle Soup

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post
instagram.com/ict/p/DfHsV7bEnDO/ ("ICT Trading Models", 6 slide, pubblicato 30 ottobre 2026)
della pagina Instagram pubblica **@ict** ("Inner Circle Trader" — didattica, non il trader
originale ICT) con Claude in Chrome. **Non sono copie del caption**: è la mia comprensione dei
concetti, riformulata per essere usata da `analista_ict.py`. Nessuna immagine della pagina è
stata salvata qui o altrove nel repository.

Nota: un commento sotto il post (utente `c3.trading`) contesta la definizione di Unicorn Model e
di Power of Three data da ICT in questo post specifico ("that's not what a unicorn model is...
Po3 isn't a trading model"). Riporto comunque la definizione così come presentata nelle slide,
segnalando il disaccordo per completezza — non verificabile da qui quale versione sia più
diffusa nella comunità ICT.

## 1. The ICT Unicorn Model

- Combina due concetti già noti: un **Fair Value Gap (FVG)** e un **Breaker Block (BB)**.
- Quando le due zone si sovrappongono, creano un'area di confluenza.
- Si aspetta che il prezzo ritracci in quella zona di sovrapposizione FVG+BB per considerare un
  potenziale ingresso.

**Perché serve**: `analista_ict.py` non risulta avere ancora un `breaker_block_detector()` (ha
`order_block_detector`, `fvg_detector`, `mitigation_block` secondo i file già raccolti in questa
cartella, ma il Breaker Block come oggetto distinto da Order Block e Mitigation Block non
compare nell'elenco). Da chiarire in una prossima lettura mirata su un post che tratti
specificamente il Breaker Block (distinto da OB e da Mitigation Block) prima di poter dire se
serve un rilevatore nuovo o se è solo nomenclatura diversa per un oggetto già coperto.

## 2. The Silver Bullet Trading Model

- Si concentra su **finestre orarie specifiche** di trading, dove sweep di liquidità e FVG
  possono creare setup intraday.
- Sequenza: aspettare che la liquidità venga presa, identificare l'FVG formatosi durante il
  movimento, cercare un ingresso quando il prezzo ritraccia in quello squilibrio.

**Perché serve**: è la stessa sequenza sweep→FVG→ingresso già vista più volte (vedi
`order-block-choch-entry-model.md`), ma con un vincolo aggiuntivo non ancora discusso altrove in
questa cartella: **finestre orarie specifiche**. La slide non elenca gli orari esatti (servirebbe
un post dedicato "ICT Silver Bullet" per averli con precisione — non ancora letto). Per
`analista_ict.py` questo è lo stesso bisogno già annotato per la sessione asiatica: una funzione
che sappia filtrare le candele per fascia oraria prima di applicare `liquidity_sweep()` e
`fvg_detector()`, non ancora presente.

## 3. The Power of Three Trading Model (Po3 / AMD)

- Tre fasi, nell'ordine:
  1. **Accumulation**: il mercato costruisce un range (lateralità).
  2. **Manipulation**: la liquidità viene spazzata oltre il range (falso movimento).
  3. **Distribution**: il prezzo si espande nella direzione realmente anticipata.
- Riassunto della slide: **Range → Sweep → Expansion**.

**Perché serve**: questo è letteralmente lo stesso modello AMD
(Accumulation-Manipulation-Distribution) già documentato in
`cervello/ICT-STUDIO/sessioni-amd-market-bias.md` e `cervello/ICT-STUDIO/amdx-model-quattro-fasi.md`
(quest'ultimo con una quarta fase, a giudicare dal nome "quattro fasi" — da riverificare in altra
sessione se Po3 a 3 fasi e AMDX a 4 fasi sono davvero la stessa cosa con un passo in più, o varianti
diverse). Conferma indipendente che il nucleo Accumulation→Manipulation→Distribution è centrale e
ricorrente nei contenuti della pagina, non un dettaglio isolato — è il quinto contenuto diverso di
questa cartella che lo descrive (contando AMD, AMDX, Asian Range Strategy, CHoCH e questo).

## 4. The ICT Turtle Soup Model

- Si concentra su **falsi breakout** attorno a livelli di liquidità significativi.
- Quando il prezzo spazza un massimo o un minimo precedente ma **non riesce a continuare**,
  i trader cercano una potenziale inversione supportata da conferma di market structure.
- È quindi, in sostanza, un sweep che fallisce a proseguire (fakeout) seguito da un cambio di
  struttura nella direzione opposta — concettualmente molto vicino al "liquidity sweep +
  MSS" già descritto altrove in questa cartella, ma con l'enfasi specifica sul **fallimento**
  della continuazione come segnale, non solo sullo sweep in sé.

**Perché serve**: `analista_ict.py` ha già `liquidity_sweep()` e `choch_detector()`/`bos_detector()`
separatamente. Il Turtle Soup suggerisce un caso particolare da verificare esplicitamente: sweep
avvenuto → **nessuna** prosecuzione oltre il livello spazzato → rottura di struttura in direzione
opposta. Diverso da un CHoCH generico perché qui l'enfasi è sulla rapidità del rigetto (fakeout),
non solo sulla sequenza sweep→displacement. Potrebbe essere un caso specifico gestito dallo stesso
`setup_sequenziale()` proposto in `liquidity-premium-discount.md` e `order-block-choch-entry-model.md`,
distinguendolo per velocità/ampiezza del rigetto dopo lo sweep — da approfondire quando si
implementerà quella funzione.

## Nota per chi riprende

Il commento `c3.trading` sotto il post contesta sia la definizione di Unicorn Model (dice che
quella mostrata è in realtà AMD, non Unicorn) sia l'affermazione che Po3 sia "un trading model"
a sé stante (dice che Po3 non è un modello di trading). Non ho elementi per stabilire chi abbia
ragione da una sola lettura: se in una sessione futura si legge un altro post @ict dedicato
specificamente a Unicorn Model o a Po3, confrontare le due versioni.
