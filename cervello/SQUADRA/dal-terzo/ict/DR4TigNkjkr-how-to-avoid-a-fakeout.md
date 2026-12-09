<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DR4TigNkjkr-how-to-avoid-a-fakeout.md. DA RILEGGERE prima di farne una regola. -->

## Concetto  
Come evitare un fakeout su un break of structure, attendendo la chiusura del corpo della candela, identificando uno sweep di liquidità e entrando al ritracciamento sull'FVG.

## Che cosa dice  
Molti trader entrano long su una rottura casuale della struttura, ma questa si rivela un falso segnale perché il prezzo inverte completamente. Per evitarlo, bisogna aspettare la chiusura del corpo della candela invece di giudicare mentre è ancora aperta. Se la candela chiude solo con il wick oltre il livello (corpo dentro), si tratta di uno sweep di liquidità, non di una vera rottura. Bisogna guardare a sinistra sul timeframe superiore (es. 4H) per verificare se la liquidità HTF è già stata spazzata. Dopo questo shift, si entra al ritracciamento sull'FVG con target sulla liquidità più vicina.

## Timeframe  
5 minuti per la chiusura del corpo e 4H per il controllo della liquidità HTF a sinistra.

## Struttura di mercato  
- FVG  
- Liquidity (BSL, 4H Liquidity, Equal Lows Liquidity)  
- Candle body close  
- Wick  
- Sweep di liquidità  
- Market Structure Shift

## Proposta per renderlo misurabile  
Una condizione verificabile su candele è: ad un break of structure su 5 minuti, calcolare se il corpo della candela chiude oltre il livello (vera rottura) o solo con il wick superiore (sweep di liquidità). Inoltre, verificare che sul timeframe 4H esista una zona di liquidità già toccata a sinistra del breakout prima di confermare il segnale.

## Cosa il testo NON dice  
Non specifica chei istogrammi o pattern grafici precisi (es. Order Block confermato), né fornisce criteri per distinguere uno sweep da una liquidity run in modo formale. Manca anche la indicazione di una killzone o sessione specifica in cui si applichi la strategia.