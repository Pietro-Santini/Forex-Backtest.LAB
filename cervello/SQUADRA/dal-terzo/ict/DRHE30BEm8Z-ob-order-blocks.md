<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DRHE30BEm8Z-ob-order-blocks.md. DA RILEGGERE prima di farne una regola. -->

```markdown
|**Concetto**|**Che cosa dice**|**Timeframe**|**Struttura di mercato**|**Proposta per renderlo misurabile**|**Cos'è mancante**|
|---|---|---|---|---|---|

## Concetto
Order Blocks (OB)

## Che cosa dice
Gli Order Blocks sono aree di mercato caratterizzate da un elevato numero di ordini limite, che generano reazioni significative quando il prezzo vi raggiunge. Per valutare la validità di un OB bianchi o rossi, sono richiesti due filtri: la presenza di un movimento che "spazza" la liquidità della candela precedente e l'esistenza di uno squilibrio locale (gap) vicino all'Order Block. Diverse strategie di ingresso sono proposte: sull'ombra, sul corpo o al 50% della zona dell'OB, con stop loss collocato oltre la zona stessa.

## Timeframe
non e' nel testo

## Struttura di mercato
liquidita', order block, FVG (imbalance/gap)

## Proposta per renderlo misurabile
Per validare un Order Block, verificare che l'ultima candela di colore opposto abbia interamente coperto (swee) l'intero rango di prezzo della candela precedente e che esiste uno squilibrio visibile (gap) immediatamente adiacente all'Order Block stesso. Si potrebbe misurare questi criteri controllando la presenza di un gap di almeno uno zero point tra le estremità delle due ultime candele opposte e la sovrapposizione totale del rango (high-low) della candela corrente rispetto a quello della precedente.

## Cosa il testo NON dice
quanto debba essere esteso lo sweep (un intero swing? una singola candela?); quanto vicino debba essere lo squilibrio/gap rispetto all'OB; se venga considerata l'apertura o chiusura della candela opposta; se servono conferme aggiuntive come Break of Structure o Confirmed Order Block; se gli OB validi vengono consumati in direzione opposta o nella stessa direzione del segnale.
```