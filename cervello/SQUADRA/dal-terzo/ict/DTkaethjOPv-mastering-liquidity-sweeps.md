<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DTkaethjOPv-mastering-liquidity-sweeps.md. DA RILEGGERE prima di farne una regola. -->

## Concetto  
Liquidity Sweep

## Che cosa dice  
Un liquidity sweep si verifica quando il prezzo si avvicina a un punto di swing (massimo o minimo) e poi inverte immediatamente nella direzione opposta, creando un wick di rispetto. Esiste anche il “liquidity run”, che invece supera lo swing point e continua nella stessa direzione con un body of disrespect. Un Order Flow Sweep si basa su un Fair Value Gap parzialmente riempito: il prezzo riprende la direzione del trend, inverte e spazzola il massimo o il minimo interno all’FVG. Il Candle High/Low Sweep inizia con una prima candela che chiude dentro il gap, seguita da una seconda che toglie il massimo o il minimo della prima e chiude fuori dal gap.

## Timeframe  
non e' nel testo

## Struttura di mercato  
Swing point, Fair Value Gap (FVG), wick of respect, body of disrespect, candela che reagisce all’FVG

## Proposta per renderlo misurabile  
Per riconoscere uno sweep verifica se la candela che tocca lo swing point chiude con un wick di rispetto (il corpo deve rimanere entro lo swing point) e se la candela successiva inverte direzione. Per l’Order Flow Sweep controlla se l’FVG è riempito meno del 50%, se il prezzo riprende la direzione del trend e se infine spazzola il massimo o il minimo creato all’interno del gap.

## Cosa il testo NON dice  
Non specifica timeframe, sessioni, orari, target, stop o dimensioni delle posizioni. Non fornisce soglie numeriche per il riempimento parziale dell’FVG né numero minimo di barre per l’inversione.