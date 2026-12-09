<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DTaAqxTEuVX-imbalance-ict-concepts.md. DA RILEGGERE prima di farne una regola. -->

# Scheda Concetto ICT — Imbalance Concepts

## Concetto
FVG (Fair Value Gap)

## Che cosa dice
Il post presenta sette concetti distinti di imbalance nel trading ICT. L'FVG è definito come il vuoto fra tre candele consecutive, con un box che copre la zona tra la prima e la terza candela. Quando l'FVG viene attraversato e non trattiene, si chiama Inverse Fair Value Gap (IFVG). Vengono inoltre descritti SIBI (Sell Side Imbalance / Buy Side Inefficiency), BISI (Buy Side Imbalance / Sell Side Inefficiency), GAP, VOLUME IMBALANCE e CONSEQUENT ENCROACHMENT, ognuno con diverse caratteristiche e condizioni di formazione.

## Timeframe
non e' nel testo

## Struttura di mercato
- FVG (Fair Value Gap)
- IFVG (Inverse Fair Value Gap)
- SIBI (Sell Side Imbalance / Buy Side Inefficiency)
- BISI (Buy Side Imbalance / Sell Side Inefficiency)
- GAP
- VOLUME IMBALANCE
- CONSEQUENT ENCROACHMENT

## Proposta per renderlo misurabile
Per identificare un FVG valido, si potrebbe controllare se esiste una zona non coperta fra il minimo massimo (o massimo minimo) della prima e terza candela di una sequenza di tre candele consecutive nella stessa direzione del prezzo. Per l'IFVG, si verificherebbe se il prezzo ha successivamente attraversato e rientratto in quella zona, confermando il reversal. Per il CONSEQUENT ENCROACHMENT, si potrebbe misurare se il prezzo si è fermato intorno al 50% della zona di equilibrio originale.

## Cosa il testo NON dice
- Il post non specifica timeframe di applicazione né sessioni di mercato
- Non fornisce indicazioni su estensione delle zone, stop loss o target
- Non spiega in dettaglio il concetto di "encroachment" né come si calcola esattamente il 50%
- Non fornisce esempi reali o prove statistiche dei concetti presentati
- Non chiarisce come gestire la presenza di multipli FVG contemporanei nello stesso timeframe