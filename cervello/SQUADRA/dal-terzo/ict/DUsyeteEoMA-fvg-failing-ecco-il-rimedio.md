<!-- scheda proposta dal terzo (FreeLLMAPI), modello nvidia/nemotron-3-ultra-550b-a55b, da DUsyeteEoMA-fvg-failing-ecco-il-rimedio.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Le quattro cause principali per cui un Fair Value Gap (FVG) fallisce e la procedura per evitarne l'utilizzo operativo errato.

## Che cosa dice
Il testo spiega che un FVG toccato dal prezzo non è sufficiente per generare un trade valido: serve che l'FVG sia allineato al contesto direzionale corretto (bias), che sia preceduto da uno sweep di liquidità su un massimo o minimo chiave, e che la gamba che lo ha creato mostri un displacement forte (CISD) con rottura netta della struttura. Solo dopo aver verificato queste tre condizioni si deve scendere su un timeframe inferiore per confermare l'ingresso attraverso uno shift di struttura (structure shift) prima di entrare su FVG o Order Block.

## Timeframe
Bias su Weekly (W) e Daily (D), FVG su 1H e Daily (D), conferma operativa su 15m (timeframe basso).

## Struttura di mercato
FVG, liquidità (liquidity sweep/grab), struttura di mercato (swing high/low, break of structure), displacement/CISD, Order Block (OB), structure shift su timeframe basso, bias/contesto (bullish/bearish).

## Proposta per renderlo misurabile
Si potrebbe etichettare ogni FVG toccato con quattro flag booleani: `context_aligned` (bias W/D coerente con la direzione dell'FVG), `liquidity_swept_before` (presenza di un liquidity grab su swing chiave precedente alla formazione dell'FVG), `strong_displacement` (la gamba generatrice rompe la struttura con candle di displacement chiare), `ltf_structure_shift` (avvenuto change of character / MSS sul 15m prima dell'ingresso). La proposta è misurare il tasso di successo raggruppando per numero di flag rispettati (0–4).

## Cosa il testo NON dice
Non definisce regole quantitative per "displacement forte" (es. numero/tipo di candele, estensione in tick/ATR), né criteri oggettivi per "contesto allineato" (come derivare il bias W/D in modo algoritmico). Non specifica quali swing high/low qualificano come "key high/low" per lo sweep, né la definizione esatta di "structure shift" sul 15m (quanti candle, rottura di quale swing). Non dà parametri di invalidazione temporale (entro quante candele l'FVG va preso) né di risk management (stop, target, R:R).