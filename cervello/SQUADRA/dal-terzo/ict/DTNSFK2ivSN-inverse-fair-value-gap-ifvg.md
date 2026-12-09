<!-- scheda proposta dal terzo (FreeLLMAPI), modello nvidia/nemotron-3-ultra-550b-a55b, da DTNSFK2ivSN-inverse-fair-value-gap-ifvg.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Inverse Fair Value Gap (IFVG) / Reverse FVG

## Che cosa dice
L'IFVG è un Fair Value Gap che inizialmente viene violato (disrespect) e che, quando il prezzo torna sulla stessa zona di prezzo, cambia polarità diventando zona di reazione nella direzione opposta. Il post descrive una sequenza obbligatoria in quattro passi: formazione di un FVG che "dovrebbe essere rispettato", sua violazione da parte del prezzo, ritorno del prezzo sulla stessa fascia (che a quel punto si rinomina IFVG), e rispetto della zona con prosecuzione del movimento. La geometria non cambia: è la medesima area di squilibrio riletta dopo il fallimento. L'esempio mostrato è solo rialzista (bearish FVG violato → IFVG rialzista con "Buy Here!" al retest).

## Timeframe
non è nel testo

## Struttura di mercato
FVG (Fair Value Gap), IFVG (Inverse/Reverse FVG), BPR (Balanced Price Range) come sovrapposizione di IFVG e FVG opposto

## Proposta per renderlo misurabile
Si potrebbe rilevare la sequenza completa: (1) formazione di un FVG, (2) chiusura di una candela oltre il bordo opposto del gap (violazione), (3) ritorno del prezzo dentro la fascia originale entro un numero definito di barre, (4) reazione (chiusura oltre il bordo near-side nella direzione opposta alla violazione). La metrica chiave è il tasso di rispetto al ritorno (passo 4 / passo 1), non la sola esistenza della zona.

## Cosa il testo NON dice
Stop loss, target, size, numero di barre per la violazione o per il ritorno, soglia quantitativa per "violates" (corpo vs ombra, percentuale del gap), sessione o killzone, timeframe, strumento, frequenza attesa, conferma se il caso ribassista simmetrico ha stessa affidabilità, gestione del caso in cui il ritorno attraversa di nuovo la zona senza reagire.