<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DWRNdIxEoGB-lrd-model.md. DA RILEGGERE prima di farne una regola. -->

## Concetto

**LRD Model (Liquidity Raid & Displacement)**

## Che cosa dice

Il modello LRD si basa sull’interazione tra le due tipologie di liquidità: **Buy Side Liquidity** posta sopra i massimi evidenti e **Sell Side Liquidity** sotto i minimi evidenti. Il prezzo genera uno “sweep” o “raid” verso una di queste aree, toccandola con un wick, per poi ribadirre con un **CHOCH** (change of character), ovvero una rottura della struttura di breve nella direzione opposta allo sweep. Questo spinge il prezzo a generare un **FVG** (Fair Value Gap), area in cui si registra un ritorno prima della successiva propulsione verso il target iniziale (intermedio) e infine verso la pool opposta. L’ingresso avviene sul ritorno all’FVG nella direzione del nuovo movimento, con stop posto oltre l’estremo del raid e target suddivisi in fasi.

## Timeframe

non e' nel testo

## Struttura di mercato

- **Buy Side Liquidity** (zona sopra i massimi evidenti)  
- **Sell Side Liquidity** (zona sotto i minimi evidenti)  
- **Riposo/sweep** (wick che spinge oltre la liquidity pool)  
- **CHOCH** (change of character: rottura della struttura di breve)  
- **FVG** (Fair Value Gap, area ombreggiata dove avviene il ritorno per ingresso)  
- **Liquidity Raid** (movimento che sposta il prezzo verso una delle due pool)  
- **Displacement** (spinta successiva che genera il FVG)

## Proposta per renderlo misurabile

Per riconoscere un LRD si potrebbe monitorare: (1) la presenza di un wick che supera con chiarezza la zona di Sell Side o Buy Side Liquidity identificata; (2) la conferma del CHOCH tramite rottura formale della struttura di minimi o massimi su timeframe intermedio; (3) la generazione immediata di un FVG nella direzione del nuovo trend, misurata come spazio non coperto da almeno una candela su un timeframe inferiore; (4) il ritorno dentro tale FVG prima del successivo breakout. Ogniuno di questi step può essere validato con pattern di alitamento/baixamento e volume relativo.

## Cosa il testo NON dice

- Il timeframe specifico su cui operare (LTF/HTF)  
- Quali sessioni geografiche o ore di apertura chiude il modello  
- I criteri quantitativi per determinare la profondità minima del raid (es. 1,5x ATR)  
- La metrica precisa per valutare la qualità del FVG (ampiezza minima in pixel o punti)  
- Quali indicatori (volatility, order flow) completano la conferma oltre i principi base  
- La percentuale di hit rate o la media di R:R per ciascun setup LRD