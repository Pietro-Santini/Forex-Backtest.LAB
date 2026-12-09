<!-- scheda proposta dal terzo (FreeLLMAPI), modello nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, da DTFp6f8koTS-liquidity-sweep-vs-liquidity-run.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Liquidity Sweep vs Liquidity Run

## Che cosa dice
Il post definisce la sweep come movimento che supera brevemente un massimo o minimo precedente, tipicamente formando una wick, con l'obiettivo di attivare gli stop‑loss e catturare la liquidità, seguito da una rapida inversione. La run indica invece un attraversamento più deciso del livello precedente con il corpo della candela, che spazza gli ordini pendenti e genera un FVG sovrapposto, mantenendo la stessa direzione di trend con forte momentum. La differenza chiave è l'esito: la sweep segnala una inversione veloce, mentre la run indica una continuazione del movimento nella direzione originale.

## Timeframe
non e' nel testo

## Struttura di mercato
liquidità, FVG (Fair Value Gap), livelli di massimo/minimo precedente, wick, corpo candela, ordini (stop‑loss)

## Proposta per renderlo misurabile
Controllare sulla candela se la wick (ombra) o il corpo si estende oltre il livello massimo o minimo precedente, identificando così il tipo di evento. La presenza di una wick che supera il livello indica una possibile sweep, mentre un corpo che lo supera segnala una run. Questa verifica può essere effettuata su qualsiasi timeframe scelto dal trader.

## Cosa il testo NON dice
Il testo non specifica alcun timeframe di riferimento, né indica soglie precise di prezzo, stop‑loss, take‑profit o killzone. Non fornisce regole concrete per l'ingresso, la direzione o la gestione del trade, né definisce la durata della wick o la frequenza di creazione di FVG. Inoltre manca una chiara distinzione temporale tra eventi brevi e prolungati, e non include esempi storici o dati di performance.