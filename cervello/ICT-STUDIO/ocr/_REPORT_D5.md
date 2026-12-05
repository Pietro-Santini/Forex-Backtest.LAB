# Report blocco D5 — 3 post Instagram ICT, i più vecchi della pagina (OCR slide)

Data estrazione: 5 dicembre 2026 (sessione subagente)
Fonte: `cervello/ICT-STUDIO/ocr/`
Metodo: **screenshot di ogni slide del carousel e lettura diretta dell'immagine**. Nessuna
immagine salvata nel repo, nessun caption copiato, nessuna stringa cercata nel sorgente.

## Come ho letto le slide (nota tecnica, utile per le prossime missioni)

Ricetta usata: tab a fuoco su `https://www.instagram.com/p/<ID>/embed/captioned/`, attesa,
screenshot, lettura. Nel browser reale del proprietario ha funzionato, con tre accorgimenti
scoperti in corsa:

1. **`keepVisible: true` all'apertura del tab** — senza il tab a fuoco Chrome non renderizza e
   lo screenshot esce bianco. La tab va aperta con `tools.browse.tabs({action:"new", ...,
   keepVisible:true, keepOpen:true})`.
2. **`?img_index=N` sull'embed NON funziona**: l'embed mostra sempre la slide 1, sia navigando
   sia ricaricando. Per avanzare serve **cliccare la freccia "Avanti"**
   (`button[aria-label="Avanti"]`). Il click sintetico (dispatch di pointerdown/mousedown/
   pointerup/mouseup/click con le coordinate del bottone) è l'unico che ha funzionato: il
   click diretto del tool e la pressione di freccia non spostano il carosello.
3. **La lettura dell'indice della slide attiva è inaffidabile**: il dot attivo (`._acnf`) si
   aggiorna in ritardo e a volte "torna indietro". Il segnale robusto è **l'id dell'immagine
   al centro della lista `img.x5yr21d`**: Instagram tiene nel DOM tre immagini
   (precedente / attuale / successiva), quindi la **seconda** è quella mostrata. Con questo
   segnale ho potuto verificare ogni screenshot.
4. **Screenshot `fullPage: true`**: la pagina embed è 1905×~2900 px e contiene l'intera slide
   (4:5) più la caption. Lo screenshot a viewport taglia la parte bassa della slide.
5. **Attenzione alle transizioni**: uno scatto preso troppo presto cattura un frame a metà
   animazione (si vedono due slide sovrapposte). Attendere ~4 s dopo il click.
6. Il carosello si **inceppa sull'ultima slide** (la freccia smette di avanzare). Per l'ultima
   slide è bastato attendere e riscattare: il contenuto era già cambiato.

Nessun contenuto inventato: tutto il testo è trascritto dalle immagini.

## Esito per post

| # | ID | Data | Slide lette | Contenuto | File | Utilità |
|---|---|---|---|---|---|---|
| 1 | DRHE30BEm8Z | 2025-11-16 | **8** | Definizione OB + 2 filtri di validità (sweep liquidità, imbalance/gap) su bullish e bearish + 3 modi di ingresso (Wick/Body/50%) | `DRHE30BEm8Z-ob-order-blocks.md` | **Alta — checklist di validità** |
| 2 | DQ_LtPwjGGj | 2025-11-13 | **9** | I 6 concetti ICT spiegati in testo pieno: Liquidity, Imbalance, Displacement, MSS, Order Block, Premium & Discount | `DQ_LtPwjGGj-must-know-ict-concepts.md` | **Alta — definizioni operative** |
| 3 | DQ2gi9-kgOG | 2025-11-09 | **8** | Tassonomia Order Block / Breaker Block / Rejection Block, ognuna in coppia rialzista/ribassista | `DQ2gi9-kgOG-internal-liquidity-order-block.md` | **Alta — tassonomia** |

## Riassunto numerico

- **Post letti: 3. Slide lette in totale: 25** (8 + 9 + 8).
- **Post con contenuto operativo utile: 3 su 3.** Nessun post vuoto o solo indice.
- **Post non disponibili: 0.** Nessun file OCR preesistente per questi tre ID: tutti e tre i
  file sono nuovi.

## Titoli: due correzioni all'indice del repo

- `DQ_LtPwjGGj` in `INDICE-COMPLETO-GRIGLIA.md` era indicato come
  **"ICT Sessions Base Models" (titolo da verificare)**. Non è quello: la caption è
  *"A Must Know ICT Concepts. Save it!"* e le slide sono i 6 concetti base.
  **"ICT Sessions base models" è un altro post: `DRO85VEjDKT`** (19 nov 2025), già censito
  in `_BROWSER_BLOCCO_D.md`.
- `DRHE30BEm8Z` era "OB Order Blocks (titolo da verificare)": confermato, la copertina dice
  "OB ORDER BLOCKS" e la caption "OB Orderblock".
- `DQ2gi9-kgOG` era "probabile PRIMO post dell'account": non confermabile dall'embed (non
  mostra lo storico dell'account). Resta l'ipotesi.

## Contenuto emerso (in sintesi)

1. **DRHE30BEm8Z — i due filtri dell'OB valido.** Un Order Block è valido solo se
   (a) l'ultima candela di colore opposto **ha spazzato la liquidità** della candela
   precedente e (b) vicino all'OB c'è un **imbalance/gap**. Se uno dei due manca → OB
   invalido. Poi tre ingressi possibili: **wick**, **body**, **50%** della zona, con stop
   oltre la zona. È la prima checklist esplicita di validità trovata finora.
2. **DQ_LtPwjGGj — le definizioni scritte.** L'unico dei tre con frasi complete:
   - *Liquidity*: buy-side = stop-loss dei venditori + buy-stop sopra i massimi;
     sell-side = stop-loss dei compratori + sell-stop sotto i minimi. Si accumula su
     supporti/resistenze, equal highs/lows, livelli psicologici.
   - *Imbalance* = FVG, pattern a **tre candele** con **gap fra la prima e la terza**;
     il prezzo tends a tornarci, le zone sono supporto/resistenza **temporanei**.
   - *Displacement*: candele a corpo grande che si allontano da un livello lasciando FVG;
     mostra chi ha il controllo.
   - *MSS*: rottura di uno **swing high** (rialzista) o **swing low** (ribassista), usata
     come conferma d'ingresso.
   - *Order Block*: cluster di ordini; bearish = ultima candela rialzista prima della
     discesa, bullish = ultima candela ribassista prima della risalita.
   - *Premium/Discount*: Fibonacci sulla struttura, soglia unica **0.50**; sotto = discount
     (si compra), sopra = premium (si vende).
3. **DQ2gi9-kgOG — le tre zone.** OB (colore opposto), Breaker (stessa zona **dopo** la
   rottura), Rejection (zona che **respinge**, sopra o sotto). Direzioni sempre in coppia.
   Il titolo promette "Internal Liquidity" e **nessuna slide la definisce**: è il buco da
   colmare in laboratorio.

## Pattern osservato (utile per le prossime missioni)

- I tre post più vecchi della pagina sono **i più densi di contenuto** degli ultimi blocchi
  letti: 25 slide su 3 post, tutte con regole, nessuna copertina vuota. I blocchi più recenti
  (D1, D2) erano invece pieni di "copertina + indice".
- Conseguenza pratica: **la coda della griglia (@ict, nov 2025) merita di essere letta per
  prima**, non per ultima.
- Il formato "definizione in testo pieno" (`DQ_LtPwjGGj`) è il più trasferibile in regole di
  laboratorio; il formato "solo grafici" (`DQ2gi9-kgOG`, `DTht1I3Esat`) richiede
  interpretazione e va marcato come tale.

## File creati

Tutti in `cervello/ICT-STUDIO/ocr/`:
- `DRHE30BEm8Z-ob-order-blocks.md`
- `DQ_LtPwjGGj-must-know-ict-concepts.md`
- `DQ2gi9-kgOG-internal-liquidity-order-block.md`
- `_REPORT_D5.md` (questo file)

**Non** ho modificato `INDICE-COMPLETO-GRIGLIA.md`, non ho fatto commit né push.

## Azioni consigliate (per il proprietario)

1. **Fondere le due tassonomie OB**: `DQ2gi9-kgOG` e `DTht1I3Esat` descrivono la stessa
   tassonomia (OB / Breaker / Rejection) con due slide in più nel primo (breaker e rejection
   in coppia rialzista/ribassista). Un solo file, con le direzioni esplicite.
2. **Implementare la checklist di `DRHE30BEm8Z`** come filtro del generatore di setup:
   sweep della liquidità + imbalance vicino. È il filtro più concreto emerso finora e ha un
   test naturale (OB che passano entrambi i filtri vs OB che ne passano uno).
3. **Misurare la soglia 0.50 di `DQ_LtPwjGGj`** contro 0.382/0.618/0.705: il post la dà come
   unica, ed è arbitraria.
4. **Verificare il refuso dell'etichetta "Bullish Miss"** sulla slide 6 di `DQ_LtPwjGGj`
   (compare su entrambi i grafici; il secondo dovrebbe essere "Bearish Miss").
5. **Colmare il buco di `DQ2gi9-kgOG`**: il titolo dice "Internal Liquidity" e nessuna slide
   la definisce. Confrontare OB su liquidità interna vs esterna è la misura che il post
   promette e non dà.