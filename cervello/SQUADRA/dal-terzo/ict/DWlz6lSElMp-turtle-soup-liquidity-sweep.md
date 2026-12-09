<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DWlz6lSElMp-turtle-soup-liquidity-sweep.md. DA RILEGGERE prima di farne una regola. -->

## Concetto

Turtle Soup (liquidity sweep).

## Che cosa dice

Il Turtle Soup è un concetto derivato da "The Complete TurtleTrader" di Michael Covel, che descrive la situazione in cui i trend trader vengono "swept" (i loro stop loss vengono colpiti) quando il prezzo supera un swing high o low per poi invertire immediatamente la direzione. Questo fenomeno si chiama anche "fake-out" o "stop hunt" perché raccoglie le liquidità presenti negli stop loss dei trader e li intrappola, creando un setup di reversal. Esistono due forme principali: il Candle Science Sweep (attraverso PCH/PCL) e l'Order Flow Sweep (attraverso FVG), entrambi analizzabili attraverso due prospettive: il rispetto della candela e l'analisi degli order flow leg.

## Timeframe

non e' nel testo

## Struttura di mercato

liquidita', swing high/low (LLOD), FVG, Previous Candle High (PCH), Previous Candle Low (PCL), order flow, sessione, respect candle.

## Proposta per renderlo misurabile

Per riconoscere un Turtle Soup, si potrebbe controllare se una rottura dello swing (LLOD) o di una candela precedente (PCH/PCL) è immediatamente seguita da un cambiamento di direzione del prezzo, con chiusura nella candela successiva al di sopra o al di sotto del livello interrotto. La condizione chiave è la presenza di un movimento di ritracciamento rapido che confermi la falsità della rottura, indicando una possibile raccolta di stop loss.

## Cosa il testo NON dice

Manca la specificazione del timeframe di conferma, ad esempio se lo sweep debba essere confermato su un timeframe superiore; non viene chiarito il numero minimo di candele che separano la rottura dall'inversione; non è indicato un valore percentuale o distanza minima per considerare valido uno sweep; non viene definita una soglia precisa per la distanza tra l'LLOD e il rispetto successivo della zona di sweep.