<!-- scheda proposta dal terzo (FreeLLMAPI), modello openai/gpt-oss-20b, da DRy2WwDkrKh-liquidity-grab-vs-mss.md. DA RILEGGERE prima di farne una regola. -->

## Concetto  
Liquidity Grab vs Market Structure Shift (MSS) – displacement discriminant

## Che cosa dice  
Il testo distingue due reazioni del mercato a un livello di swing. Quando il prezzo attraversa un swing high o low con un movimento aggressivo, caratterizzato da candele a corpo pieno e spesso accompagnato da un Fair Value Gap (FVG), si parla di Market Structure Shift (MSS), sinonimo di Choch o Shift. Se invece il livello è spazzato senza che il prezzo muova una candela a corpo pieno – cioè solo wick o piccoli corpi – si parla di Liquidity Grab, anche definito liquidity sweep, judas swing o manipulation. La distinzione si basa sul fatto che la “spazzata” con displacement produce un MSS, mentre la spazzata senza displacement produce un grab.

## Timeframe  
non e' nel testo

## Struttura di mercato  
- displacement (movimento aggressivo a corpo pieno)  
- FVG presente nella candela o nelle candele di displacement  
- swing high o swing low che viene spazzato  
- corpo pieno vs wick o piccoli corpi

## Proposta per renderlo misurabile  
Si potrebbe controllare, per ogni spike che attraversa un swing high/low, se la candela (o le candele) che attraversa la zona è a corpo pieno (lunghezza del corpo superiore alla metà della lunghezza della candela) e se è presente un FVG. Se entrambe le condizioni sono vere → classificare l’evento come MSS. Se invece la candela ha solo wick o un corpo molto piccolo (meno di metà) e non c’è displacement → classificare come Liquidity Grab.

## Cosa il testo NON dice  
Non specifica un timeframe, una sessione di mercato, i criteri quantitativi per definire un “corpo pieno”, l’esatta metodologia per individuare un FVG, né indica eventuali parametri numerici per la distanza tra lo swing e l’evento di spazzata.