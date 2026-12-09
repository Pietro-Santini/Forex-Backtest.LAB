<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DUaw_iWEsNb-the-ict-judas-swing.md. DA RILEGGERE prima di farne una regola. -->

## Concetto  
Judas Swing (movimento falso che inganna i trader)

## Che cosa dice  
Il Judas swing è un movimento di prezzo manipolato creato da un market maker per trappolare gli altri trader. Esso si verifica nell’intervallo temporale fissato dalle 00:00 alle 05:00 New York Time, dove forma il massimo o il minimo del giorno. In questa finestra, il prezzo inverte la sua direzione e utilizza il displacement aggressivo per rilanciarsi, dopo aver tradito l’attendimento iniziale. L’ingresso richiesto avviene soltanto dopo la comparsa di un FVG, senza stop di vendita.

## Timeframe  
00:00–05:00 New York Time

## Struttura di mercato  
- Falsa rottura dell’apertura (o del massimo/minimo della sessione asiatica per la versione rialzista, sopra l’apertura per la ribassista)  
- Inversione all’interno della finestra temporale  
- Formazione del massimo/minimo giornaliero  
- Displacement aggressivo  
- Riferimento al livello di Londra come base del range  
- Attendenza di un FVG per l’ingresso  
- Assenza di stop di vendita

## Proposta per renderlo misurabile  
Una condizione misurabile potrebbe essere la rottura della candela di apertura o del massimo/minimo asiatico all’interno della finestra 00:00–05:00 NY, seguita da un ritracciamento che forma un minimo o massimo giornaliero in quella stessa finestra e successivamente da un FVG nella direzione opposta al primo movimento. Si potrebbe controllare se la candela chiude al di sotto (bull) o al di sopra (bear) dell’apertura, con un range giornaliero che si forma entro 5 ore.

## Cosa il testo NON dice  
Non specifica timeframe operativi, dimensioni di posizione, stop loss, take profit, né i simboli di mercato su cui applicare la strategia. Non fornisce criteri precisi per riconoscere un FVG né modalità per la gestione del trade.