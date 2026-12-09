<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DXhCK2mkuFf-balanced-price-range-bpr.md. DA RILEGGERE prima di farne una regola. -->

# Scheda Analisi – Balanced Price Range (BPR)

## Concetto  
Balanced Price Range (BPR)

## Che cosa dice  
Il BPR è definito come l’area in cui si sovrappongono un FVG rialzista e uno ribassista, formando una zona “bilanciata” tra domanda e offerta. Questo si verifica quando un IFVG e un FVG si allineano nella stessa regione di prezzo. La procedura per identificarlo richiede due passaggi: individuare entrambi gli FVG di segno opposto e evidenziare l’intersezione tra di essi. Il BPR è indicato come una “PD array” ad alta probabilità, con una checklist di cinque condizioni cumulatives per valutarne l’affidabilità.

## Timeframe  
non e' nel testo

## Struttura di mercato  
- FVG (Fill-Change-Invalid-FVG – differenziato tra FVG rialzista e ribassista)  
- IFVG  
- Liquidity grab  
- Clear market structure shift  
- Targeting opposing liquidity  
- SMT (strumenti correlati)  
- Allineamento con i livelli chiave del timeframe superiore (HTF)

## Proposta per renderlo misurabile  
Una condizione misurabile potrebbe essere il controllo dell’intersezione tra il range di prezzo di un FVG rialzista e quello di un FVG ribassista: si potrebbe definire una zona BPR come l’intervallo di prezzo comune tra i due gap. Inoltre, la checklist potrebbe essere implementata tramite condizioni successive su candele: ad esempio, la verifica del breakout della struttura (market structure shift) e l’arrivo di un liquiidy sweep nella zona BPR appena testata.

## Cosa il testo NON dice  
- Nessun orario di apertura o chiusura specifico per l’ingresso o l’uscita  
- Nessun dettaglio su dove posizionare lo stop loss né sulla dimensione della posizione  
- Nessun chiarimento su come distinguere IFVG da FVG nella pratica operativa  
- Nessun feedback sui risultati storici o sul tasso di successo della checklist  
- Nessuna indicazione su se il BPR venga ricalcolato dinamicamente o se rimanga fisso una volta determinato