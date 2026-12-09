<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DXedWG_EvOo-swing-points-key-levels.md. DA RILEGGERE prima di farne una regola. -->

## Concetto

Swing Points (Key Levels)

## Che cosa dice

Swing points sono indicatori fondamentali per identificare trend, struttura e inversioni del mercato. Si riconoscono osservando tre candele consecutive; per gli swing high la candela centrale deve avere un massimo superiore rispetto alle altre due, per gli swing low deve avere un minimo inferiore. Questi livelli formano range all'interno dei quali il prezzo si muove, e indicano potenziali spostamenti di direzione.

## Timeframe

non e' nel testo

## Struttura di mercato

candele (tre sequenze consecutive), high/low di candele, key levels

## Proposta per renderlo misurabile

Per riconoscere uno swing high bisogna verificare che il massimo della candela 2 superi i massimi delle candele 1 e 3; per uno swing low che il minimo della candela 2 sia inferiore ai minimi delle candele 1 e 3. Si potrebbe implementare un filtro che conti le occorrenze di ciascun tipo di swing point e ne valuti la frequenza di ritorno.

## Cosa il testo NON dice

Manca la specificazione di un timeframe operativo, non vengono indicati confini temporali per la definizione (es. sessioni di trading), non ci sono indicazioni su eventuali confirmation indicators o filtri aggiuntivi per ridurre il rumore, e non vengono spiegate strategie concrete per l'uso degli swing point in contesti di ingresso o gestione del trade.