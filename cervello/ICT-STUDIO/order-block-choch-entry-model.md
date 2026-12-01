# Studio ICT — Order Block, Change of Character (CHoCH) ed Entry Model completo

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto tre post completi della
pagina Instagram pubblica **@ict** ("Inner Circle Trader" — didattica, non il trader originale
ICT) con Claude in Chrome. **Non sono copie dei caption**: sono la mia comprensione dei concetti,
riformulata per essere usata da `analista_ict.py` e dagli altri motori del progetto. Nessuna
immagine della pagina è stata salvata qui o altrove nel repository.

Fonte: instagram.com/ict/p/DfpRjddikKd/ ("Mastering Order Block", 11 slide, 12 novembre 2026),
instagram.com/ict/p/Dfn4YKaEmjc/ ("Mastering Change of Character (CHoCH)", 8 slide, 12 novembre
2026) e instagram.com/ict/p/DfOIXBxkhnu/ ("ICT Concept Entry Model", 9 slide, 2 novembre 2026),
tutti letti per intero il 1 dicembre 2026.

## 1. Order Block: definizione e due tipi

- **Order Block (OB)**: zona di prezzo intorno all'ultima candela opposta (o gruppo di candele)
  prima di un movimento direzionale forte. Non è un concetto isolato: la sua validità dipende da
  market structure, liquidità e displacement insieme.
- **Due tipi**:
  - **Bullish Order Block**: l'ultima candela ribassista (o gruppo) prima di un displacement
    rialzista forte. Diventa potenziale zona di supporto quando il prezzo ritorna lì.
  - **Bearish Order Block**: l'ultima candela rialzista (o gruppo) prima di un displacement
    ribassista forte. Diventa potenziale zona di resistenza quando il prezzo ritorna lì.
- **Lo displacement forte definisce il setup**: nella terminologia ICT, un **CISD** (Change in
  State of Delivery) descrive un potenziale cambio da price delivery rialzista a ribassista (o
  viceversa). Un movimento impulsivo deciso, che si allontana nettamente dalla candela opposta,
  è ciò che dà conferma all'Order Block — un OB senza displacement forte dietro è debole.

## 2. Le quattro confluenze di un Order Block di alta qualità

Secondo la slide dedicata, un OB "di qualità" ha idealmente tutte e quattro:

1. **Liquidity Sweep**: il prezzo ha preso liquidità prima del displacement (coerente con i post
   già coperti su liquidity sweep).
2. **Higher Timeframe Level**: l'OB si allinea con una zona di prezzo importante su un timeframe
   più alto (coerente con la gerarchia timeframe vista in
   `liquidity-gerarchia-timeframe-e-sessione-asiatica.md`).
3. **PD Array Confluence**: l'OB si sovrappone a un FVG o a un Mitigation Block (coerente con
   `cervello/ICT-STUDIO/mitigation-block.md` già presente).
4. **SMT Divergence**: mercati correlati mostrano una divergenza che può rafforzare il bias
   direzionale (es. due coppie forex correlate, o oro vs dollaro).

## 3. Come affinare l'ingresso sull'Order Block: due modelli

Quando un Fair Value Gap si sovrappone a un Order Block, l'area di sovrapposizione diventa una
zona di ingresso più specifica. Due varianti:

- **Wick Entry Model**: si guarda la sovrapposizione fra l'FVG e lo **stoppino** (wick) dell'OB.
  Si aspetta che il prezzo torni lì e confermi la reazione prima di considerare l'ingresso.
- **Body Entry Model**: si guarda la sovrapposizione fra l'FVG e il **corpo** della candela
  dell'OB. Si aspetta il ritracciamento in quella zona di sovrapposizione e una conferma.

La differenza pratica è quanto "stretta" è la zona di ingresso: il wick entry è più aggressivo
(entra prima, zona più ampia includendo lo stoppino), il body entry è più conservativo (zona
ristretta al corpo, aspetta un ritorno più profondo).

**Perché serve (OB + CHoCH)**: `analista_ict.py` ha già `order_block_detector(candele,
displacement_detector(candele))`, quindi il collegamento OB↔displacement è già nella pipeline.
Le quattro confluenze però non risultano ancora verificate esplicitamente insieme: oggi (stando
al confronto già fatto in `liquidity-premium-discount.md`) `confluenze()` guarda la vicinanza fra
oggetti multi-timeframe, ma non sembra controllare in modo specifico "questo OB ha dietro tutte
e quattro le condizioni di qualità" come un punteggio a parte. Idea per il motore: una funzione
`qualita_order_block(ob, sweep, htf_level, fvg_o_mitigation, smt_divergence)` che restituisca un
punteggio 0-4 in base a quante delle quattro confluenze sono soddisfatte, da usare come filtro
prima di proporre un OB come setup.

## 4. Change of Character (CHoCH): le tre condizioni per essere valido

Un CHoCH segna un potenziale cambiamento di struttura di mercato (da bias rialzista a ribassista
o viceversa). Punto centrale della slide: **una rottura di struttura da sola non basta**. Servono
tre conferme, nell'ordine:

1. **Step 1 — Let liquidity get taken**: prima di considerare un CHoCH valido, aspettare che il
   prezzo spazzi un livello di liquidità significativo (sopra uno swing high o sotto uno swing
   low) e che reagisca da un Point of Interest chiave (un Order Block o un FVG).
2. **Step 2 — Confirm the structure break**: dopo lo sweep, cercare un displacement aggressivo
   che rompa in modo deciso il massimo (o minimo) strutturale precedente. Una rottura netta con
   rigetto minimo offre un'evidenza più forte del cambio di struttura rispetto a una rottura
   debole e incerta.
3. **Step 3 — Identify the Fair Value Gap**: il displacement forte attraverso il livello
   precedente lascia spesso un FVG, che fornisce confluenza aggiuntiva e può diventare zona di
   ingresso al ritracciamento.

La sequenza riassunta nella slide stessa: **Liquidity Taken → Displacement → MSS (Market
Structure Shift)**, poi **MSS → Displacement → FVG Formation**.

**Perché serve**: questa è la stessa logica già vista nella sezione 3 di
`liquidity-premium-discount.md` (sweep → MSS → OB), ma qui ICT la chiama esplicitamente "le tre
condizioni per un CHoCH valido" piuttosto che lasciarla implicita — conferma indipendente da una
fonte diversa che l'ordine sweep-prima-poi-rottura-poi-FVG è centrale nel modello, non un
dettaglio. Rafforza la priorità già annotata nel file citato: serve un `setup_sequenziale()` che
verifichi questo ordine causale esplicitamente, perché oggi (a quanto risulta) i rilevatori
(`liquidity_sweep()`, `choch_detector()`, `fvg_detector()`) restano indipendenti.

## 5. ICT Concept Entry Model: il modello di ingresso in 5 passi

Post più generale che mette insieme i pezzi precedenti in un flusso end-to-end, con una premessa
importante: **prima di cercare un ingresso, stabilire l'Higher Timeframe Bias**. Solo una volta
chiara la direzione, seguire il modello a cinque passi:

1. **Liquidity Sweep**: aspettare che il prezzo prenda liquidità (sopra massimi precedenti =
   Buy-Side Liquidity/BSL, sotto minimi precedenti = Sell-Side Liquidity/SSL). Massima enfatizzata
   nella slide: **"No Sweep. No Setup."** — senza spazzamento non c'è base per il setup.
2. **Market Structure Shift**: confermare lo shift direzionale tramite displacement (coerente con
   CHoCH sopra).
3. **Fair Value Gap**: identificare lo squilibrio creato durante il movimento di displacement.
4. **Entry & Stop Loss**: pianificare l'ingresso intorno all'FVG e definire il rischio — per un
   setup long, stop loss sotto lo swing low (SSL); per uno short, stop loss sopra lo swing high
   (BSL). Principio: "Let price come to you. Define your risk before entry."
5. **Profit Target**: una volta confermato l'ingresso, puntare al pool di liquidità opposto
   successivo (Buy-Side o Sell-Side a seconda della direzione), preferendo bersagli "significativi"
   (equal highs/lows, FVG vicini) piuttosto che livelli di prezzo arbitrari — la slide lo dice
   esplicitamente: **"Don't target random prices. Target meaningful levels."**

**Perché serve**: questo post conferma, con parole diverse, esattamente gli stessi 7 passi già
descritti in `liquidity-premium-discount.md` (sezione 3) e la stessa sequenza del CHoCH sopra —
sweep → displacement/MSS → FVG → ingresso → target di liquidità opposta. È la terza fonte
indipendente che descrive questa identica catena causale (le altre due: il post Premium/Discount
già coperto, e il CHoCH di questo stesso blocco). Rende ancora più solida la priorità per il
motore: la sequenza sweep→MSS→FVG/OB→target non è un dettaglio stilistico di un singolo post, è
il nucleo ripetuto di (almeno) quattro contenuti diversi della pagina. La funzione
`setup_sequenziale()` proposta nel file `liquidity-premium-discount.md` resta l'idea prioritaria
per il prossimo passo sul motore ICT, e ora ha anche un dettaglio aggiuntivo da incorporare: il
target non dovrebbe essere "il prossimo swing qualsiasi" ma specificamente il prossimo pool di
liquidità (equal highs/lows o FVG) nella direzione del trade — `analista_ict.py` avrebbe bisogno
di una funzione tipo `prossimo_target_liquidita(prezzo_entry, direzione, oggetti_liquidita)` che
non risulta ancora presente.
