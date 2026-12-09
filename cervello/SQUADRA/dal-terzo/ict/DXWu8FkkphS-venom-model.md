<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DXWu8FkkphS-venom-model.md. DA RILEGGERE prima di farne una regola. -->

Ecco la scheda estratta dal contenuto:

---

# Scheda - Venom Model

## Concetto
Fakeout delle 09:30 NY su range 08:00–09:30 NY

## Che cosa dice
Venom Model è una strategia intraday per indici USA che identifica un range di 90 minuti tra le 08:00 e le 09:30 NY. All'apertura di Wall Street, il prezzo può bucare l'estremo del range in una fase di sweep della liquidità, seguito da una inversione netta nella direzione del trend principale del giorno. L'obiettivo dichiarato è di 50–80 tick sull'inversione.

## Timeframe
08:00–09:30 NY per il range; ingresso all'apertura di New York (09:30). Non è specificato il timeframe del grafico, ma la logica è compatibile con timeframe bassi intra-day.

## Struttura di mercato
- Range di 90 minuti (08:00–09:30 NY)
- Liquidity sweep (fakeout) all'apertura NY
- Inversione netta in linea con il trend
- Relazione con la sessione di Londra (range costruito prima dell'apertura NY)

## Proposta per renderlo misurabile
Per riconoscere il segnale, si potrebbe controllare se la candela di apertura NY (09:30) chiude al di sopra o al di sotto esattamente della candela di massimo/minimo del range 08:00–09:30 NY. Un'ulteriore conferma potrebbe arrivare dalla chiusura di una candela M5 subsequente al di sopra o al di sotto del livello del range, evidenziando l'inversione.

## Cosa il testo NON dice
- Il timeframe esatto del grafico (M5, M15, eccetera)
- Regole precise per confermare l'inversione (quanto attendere, che tipo di pattern tecnico)
- Come si definisce operativamente "il trend" per filtrare le segnali
- Un esempio pratico o backtest su un giorno reale
- Una specifica per lo stop loss e la gestione della posizione