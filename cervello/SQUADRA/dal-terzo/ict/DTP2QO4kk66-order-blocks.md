<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DTP2QO4kk66-order-blocks.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Order Blocks di famiglia completa (OB, Breaker, Mitigation, Reclaimed, Rejection, Propulsion).

## Che cosa dice
Il post introduce una tassonomia di sei tipi di blocchi ordine. Gli Order Block (OB) vengono definiti come "gamba" di prezzo che precede un movimento opposto (rizzale=discesa seguita da rialzo, ribassista=salita seguita da discesa). Ogni blocco deve rispettare una Mean Threshold al 50% del suo range e mostrare una reazione veloce. I Breaker Block sono formati da una sequenza obbligata di quattro elementi (es. Bullish: Low→High→Lower Low→Higher High) in cui lo stop run indica la presenza di liquidità. I Mitigation Block condividono la stessa struttura ma si formano quando la liquidità non è stata presa (SSL/BSL non toccata). I Reclaimed Order Block servono per esecuzioni successive alla rottura di un OB di timeframe superiore. I Rejection Block si distinguono per il fatto che il prezzo corra lungo il corpo della candela prendendo la liquidità. I Propulsion Block sono OB già scambiati che ora agiscono da supporto/resistenza.

## Timeframe
non e' nel testo

## Struttura di mercato
Order Block (OB), Mean Threshold, stop run, Higher Timeframe (HTF), SSL (Stop Loss Level), BSL (Breakout/Sell Level), candela (corpo vs wick), liquidità.

## Proposta per renderlo misurabile
Per identificare un Bullish Order Block, si potrebbe controllare se l'ultima candela di colore ribassista precede una forte spinta rialzista, e se il prezzo successivo toccasse la zona entro la metà superiore del range dell'OB. Per i Breaker Block, verificare se la sequenza Low→High→Lower Low→Higher High si presenta con un Lower Low che interrompa la struttura e un Higher High che segnali la forza. Per i Mitigation, controllare se la sequenza segue il medesimo schema ma manca l'elemento di stop run (nessun Lower Low o Higher High che spazzi la liquidità).

## Cosa il testo NON dice
Manca la definizione precisa del tempo di reazione ("fast reaction"), non vengono specificati gli strumenti o le sessioni di mercato, non e' indicato un timeframe operativo, non forniscono regole per lo stop loss né per il take profit, e non spiegano come distinguere in pratica un OB verificabile da una zona di supporto/resistenza comune.