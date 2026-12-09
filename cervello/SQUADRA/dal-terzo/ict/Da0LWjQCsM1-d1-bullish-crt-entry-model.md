<!-- scheda proposta dal terzo (FreeLLMAPI), modello nvidia/nemotron-3-ultra-550b-a55b, da Da0LWjQCsM1-d1-bullish-crt-entry-model.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
D1 Bullish CRT Entry Model (sweep della candela daily + conferma M15)

## Che cosa dice
Il modello opera su due livelli: il timeframe daily fornisce il segnale di "quando" attraverso uno sweep del minimo del giorno precedente seguito da una chiusura all'interno del corpo della candela precedente, segnando un POI; il timeframe M15 fornisce l'ingresso effettivo solo dopo la conferma di uno shift di struttura rialzista (MSS), idealmente accompagnato da un FVG. L'ingresso long avviene esclusivamente dopo questa conferma M15, non sullo sweep daily. La variante short non è descritta nel post.

## Timeframe
Daily per il segnale (sweep + chiusura dentro il corpo precedente), M15 per l'ingresso (shift di struttura)

## Struttura di mercato
Minimo del giorno precedente (liquidità), sweep della candela daily, chiusura dentro il corpo della candela precedente, POI, MSS su M15, FVG su M15

## Proposta per renderlo misurabile
Verificare su dati storici: (1) low della candela daily < low del giorno precedente; (2) close della candela daily compreso tra open e close del giorno precedente; (3) su M15, dopo il minimo dello sweep daily, rottura dell'ultimo swing high M15 (MSS) con eventuale presenza di FVG nella zona del POI; contare occorrenze complete e distribuzione temporale tra sweep daily e conferma M15.

## Cosa il testo NON dice
Nessun orario di sessione/killzone, nessuno stop loss, nessun target, nessuna size di posizione, definizione operativa di MSS su M15 (quale swing, displacement richiesto), definizione a parole del POI (se coincida con FVG/OB o sia livello diverso), statistiche di win rate o expectancy, variante short descritta, regole per gestire casi in cui la conferma M15 arrivi il giorno successivo.