<!-- scheda proposta dal terzo (FreeLLMAPI), modello nvidia/nemotron-3-ultra-550b-a55b, da DTht1I3Esat-internal-liquidity-order-block.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Internal Liquidity Order Block — tassonomia visiva che distingue Order Block, Breaker Block e Rejection Block.

## Che cosa dice
Il post mostra tramite sette slide una classificazione in tre zone spesso confuse: l'Order Block è l'ultima candela di colore opposto alla gamba successiva; il Breaker Block è la stessa zona dopo che il prezzo l'ha attraversata, cambiando significato da ingresso a rottura consumata; il Rejection Block segna un respingimento del prezzo (sopra o sotto) e racchiude le candele che precedono l'inversione, senza richiedere il colore opposto. Le regole operative specificano le invalidazioni per ciascun tipo, ma non definiscono estensione della zona, stop, target, size, timeframe, sessione o strumento. Il termine "Internal Liquidity" appare nel titolo e nella caption ma non viene spiegato in alcuna slide.

## Timeframe
non è nel testo

## Struttura di mercato
Order Block, Breaker Block, Rejection Block, Internal Liquidity (termine non definito), Fair Value Gap / imbalance (citati nei collegamenti repo come gamba di displacement).

## Proposta per renderlo misurabile
Verificare se uno stesso box soddisfa contemporaneamente le tre definizioni contando le sovrapposizioni: se alte, le slide descrivono la stessa zona con nomi diversi. Confrontare le performance d'ingresso su una zona OB prima della rottura (order block) rispetto a dopo la rottura (breaker block). Quantificare il rapporto ombra/corpo sull'ultima candela dentro il box del rejection block per separare inversioni vere da continuazioni. Testare se la regola "ultima candela di colore opposto" è più predittiva di alternative come candela di massimo volume o ultima di una sequenza di N candele.

## Cosa il testo NON dice
Timeframe, sessione o killzone; estensione del box (corpo pieno, 50%, ombre incluse); stop loss, take profit, size posizione; definizione operativa di "Internal Liquidity"; prove statistiche o backtest; risposta alla domanda sul timeframe nei commenti; spiegazione testuale (solo etichette sui grafici).