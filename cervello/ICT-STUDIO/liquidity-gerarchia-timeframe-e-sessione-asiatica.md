# Studio ICT — Gerarchia temporale della liquidità e Asian Range Strategy

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto due post completi della
pagina Instagram pubblica **@ict** ("Inner Circle Trader" — didattica, non il trader originale
ICT) con Claude in Chrome. **Non sono copie dei caption**: sono la mia comprensione dei concetti,
riformulata per essere usata da `analista_ict.py` e dagli altri motori del progetto. Nessuna
immagine della pagina è stata salvata qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeQVS42kiJ3/ ("Understanding Liquidity", 9 slide, post fissato in
cima alla griglia, pubblicato 9 ottobre 2026) e instagram.com/ict/p/Df9xtjjimzi/ ("ICT Asian
Range Strategy", 11 slide, pubblicato 20 novembre 2026), entrambi letti per intero il 1 dicembre
2026.

## 1. Il post "Understanding Liquidity" è già coperto, con un'aggiunta

Le prime 9 slide di questo post ripetono quasi parola per parola i concetti già raccolti in
`cervello/ICT-STUDIO/liquidity-premium-discount.md` (sezione 1: swing high/low, range high/low,
equal highs/lows, Internal Range Liquidity = FVG). Non li riscrivo qui. L'unica cosa nuova è la
slide "How to Locate Liquidity" (slide 4), che **aggiunge una gerarchia di timeframe esplicita**
non presente nel file precedente:

- **Monthly Swing Liquidity**
- **Weekly Swing Liquidity**
- **Daily Swing Liquidity**
- **Intraday Swing Liquidity**: specificamente sui timeframe H4, H1, M15, M5
- Range Liquidity
- Equal High & Low Liquidity
- IRL: Internal Range Liquidity (FVG)

L'idea è che la stessa distinzione swing/range/equal/IRL si applica a **ogni timeframe**, e che
uno swing "importante" su weekly pesa di più di uno swing M5: la liquidità non è un concetto
piatto, ha una gerarchia temporale.

**Perché serve**: `analista_ict.py` oggi (da quanto risulta dal confronto già fatto in
`liquidity-premium-discount.md`) gestisce `equal_highs_lows()` e `liquidity_sweep()` per singolo
timeframe passato in input, ma non sembra avere un concetto esplicito di **peso gerarchico** fra
timeframe diversi quando le `confluenze()` multi-timeframe calcolano la sovrapposizione. Questa
slide suggerisce che un livello di liquidità weekly dovrebbe pesare più di uno M5 nello stesso
punto, non solo "essere presente in più timeframe" — è una sfumatura che le confluenze attuali
(a quanto risulta) non catturano ancora.

## 2. ICT Asian Range Strategy (post Df9xtjjimzi, 11 slide)

Un modello operativo specifico basato sulla sessione asiatica, con tre pezzi:

### 2.1 La sessione asiatica come riferimento di bassa volatilità

- Tipicamente la sessione con **minore volatilità** della giornata.
- Coppie valutarie principali citate: EUR/USD, GBP/USD, GBP/JPY.
- Il prezzo tende a sviluppare un **range definito** (massimo e minimo della sessione asiatica,
  5:00 PM–1:00 AM EST secondo la slide) — più stretto rispetto alle sessioni successive.

### 2.2 Perché il massimo e il minimo della sessione asiatica contano

- Sopra il massimo asiatico: stop retail di chi è short + ordini buy-stop → **buy-side
  liquidity**.
- Sotto il minimo asiatico: stop retail di chi è long + ordini sell-stop → **sell-side
  liquidity**.
- Il range asiatico stretto è quindi un "magnete" di liquidità pronta per essere spazzata quando
  arriva la sessione di Londra (più volatile).

### 2.3 Lo spazzamento (liquidity sweep) e il bias di giornata

- Quando la sessione di Londra inizia, il prezzo spesso **spazza** uno dei due estremi del range
  asiatico (sopra il massimo o sotto il minimo) prima di invertire nella direzione opposta.
- Da qui il **market bias**: tre fattori concorrono a stabilirlo —
  1. **Market structure** (la struttura generale: BOS/CHoCH su timeframe più alti).
  2. **Higher-timeframe highs & lows** (dove sono i livelli chiave sopra).
  3. **IRL – ERL** (Internal Range Liquidity vs External Range Liquidity: FVG interni al range
     contro liquidità esterna ai bordi).
- Regola pratica (slide "Bullish vs. Bearish Market Bias"):
  - **Bias rialzista corretto**: il prezzo spazza il **minimo** della sessione asiatica (sweep
    sotto, prendendo sell-side liquidity) e poi sale.
  - **Bias ribassista corretto**: il prezzo spazza il **massimo** della sessione asiatica (sweep
    sopra, prendendo buy-side liquidity) e poi scende.
  - I due casi opposti (spazzare il minimo e poi continuare a scendere, o spazzare il massimo e
    poi continuare a salire) sono marcati come scenari "sbagliati"/non validi nella slide — cioè
    non confermano un bias di inversione, sono semplicemente continuazione senza il sweep che dà
    il segnale.
- Gli esempi grafici (slide "Bearish/Bullish Market Bias Example") mostrano la sequenza completa:
  sessione asiatica (range stretto) → sessione di Londra che manipola/spazza un lato → ingresso
  nella direzione opposta allo sweep.

**Perché serve**: questo è lo stesso schema concettuale di "sweep → inversione" già descritto in
`liquidity-premium-discount.md` (sezione 3, i 7 passi del setup rialzista), ma applicato
specificamente alla sessione asiatica come fonte del "dealing range" invece che a uno swing
high/low generico. `analista_ict.py`, per quanto risulta dal confronto già fatto nel file citato,
non ha ancora un concetto di **sessioni di mercato** (asiatica/Londra/New York) con orari propri:
oggi lavora su swing e range generici su una serie di candele, senza sapere a quale sessione
oraria appartengono. Per implementare questo modello servirebbe prima una funzione che tagli le
candele per sessione (es. `sessione_asiatica(candele, timezone)`) e calcoli il massimo/minimo di
quella finestra oraria, poi applicare `liquidity_sweep()` specificamente su quei due livelli
quando inizia la sessione successiva. Idea coerente con "Da studiare ancora" già annotato nel
file precedente ("Asian Range Strategy (probabile AMD/sessioni)") — confermato: è esattamente
un modello AMD (Accumulation-Manipulation-Distribution) applicato alla sessione asiatica.
