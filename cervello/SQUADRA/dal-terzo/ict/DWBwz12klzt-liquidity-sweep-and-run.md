<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DWBwz12klzt-liquidity-sweep-and-run.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Liquidity Sweep and Run

## Che cosa dice
Il testo spiega che un Liquidity Sweep prevede la formazione di due Fair Value Gap (FVG): il primo si verifica mentre il prezzo entra nella zona di liquidità, il secondo quando esce, generando uno Sharp Turn (ST) che conferma lo sweep. Al contrario, un Liquidity Run si vera quando il prezzo spinge attraverso le aree di liquidità, con conferma data da un FVG che si sovrappone all'area, segnalando una continuazione e non un inversione. Il comportamento può essere individuato in anticipo osservando l'Offering Fair Value (il prezzo rispetta l'area FVA e si allontana) e il Seeking Liquidity (il prezzo cerca target di liquidità). I trader trap illustrano che dopo la mitigazione della liquidità, un prezzo lento suggerisce accettazione e probabile run, mentre un movimento rapido in direzione opposta indica uno sweep con trappola per i trader.

## Timeframe
Multi-timeframe esplicito: HTF per la direzione e i target (Fair Value Area, liquidity targeting), LTF per vedere sweep/run all'interno dell'area. Timeframe specifici e sessioni non nominati nelle slide.

## Struttura di mercato
Fair Value Gap (FVG), zona di liquidità, Sharp Turn (ST), Offering Fair Value, Seeking Liquidity, trader traps

## Proposta per renderlo misurabile
Per identificare uno sweep, si potrebbe controllare se due FVG consecutivi esistono: il primo che si forma mentre il prezzo entra in una zona (wick chiude al di fuori dell'area precedente) e il secondo che si forma quando il prezzo esce (wick che chiude al di fuori dell'area successiva), con un movimento reversivo netto tra i due. Per il run, verificare se un FVG si sovrappone spatialmente a un'area di liquidità e se il prezzo prosegue in quella stessa direzione senza inversione significativa.

## Cosa il testo NON dice
Dimensioni numeriche per le candele (quanti punti il wick deve coprire), soglie di sovrapposizione tra FVG e area di liquidità, criteri per determinare quando un movimento è "lento" o "rapido", timeframe specifici per HTF e LTF, istrogrammi di sessione che inquadrano questi pattern, e eventuali regole per la gestione trade o i livelli di stop loss.