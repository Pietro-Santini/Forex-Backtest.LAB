<!-- scheda proposta dal terzo (FreeLLMAPI), modello qwen/qwen3.8-27b, da DQ_LtPwjGGj-a-must-know-ict-concepts.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Mini-glossario ICT: Liquidity, Imbalance, Displacement, MSS, Order Block, Premium/Discount

## Che cosa dice
Il testo definisce i concetti fondativi di ICT: la liquidità come motore del prezzo (buy-side sopra i massimi, sell-side sotto i minimi), l'imbalance visualizzato come Fair Value Gap (FVG) a tre candele, e il displacement come movimento impetuoso che lascia gap. Viene spiegato il Market Structure Shift (MSS) quale rottura di swing high o low per confermare un cambio di trend, e l'Order Block (OB) come ultima candela opposta prima di un forte movimento. Infine, vengono identificati le zone premium e discount usando la retrazione di Fibonacci al 50%, per operare a favore del trend.

## Timeframe
non e' nel testo

## Struttura di mercato
Liquidità (buy-side, sell-side, equal highs/lows), Fair Value Gap (FVG), Displacement, Market Structure Shift (swing high/low), Order Block (ultime candele consecutive), Zone Premium e Discount (Fibonacci 0,50).

## Proposta per renderlo misurabile
Si potrebbe simulare una condizione che verifica: 1) presenza di un livello di equal highs lows; 2) successiva rottura con candela a corpo large che lascia un FVG (gap tra wick di candela 1 e 3); 3) formazione di un MSS (rottura del precedente swing) prima di cercare un OB (ultima candela in direzione opposta). La proposta è validata solo se questi elementi si susseguono temporalmente sulla serie di candele esaminate.

## Cosa il testo NON dice
Non specifica il timeframe da utilizzare, non indica sessioni o killzone, non definisce parametricamente cosa sia un movimento "forte" per l'OB o il displacement, non fornisce regole di invalidazione se lo schema viene violato, non quantifica la distanza di validità della liquidità o la dimensione minima del corpo candela richiesto.