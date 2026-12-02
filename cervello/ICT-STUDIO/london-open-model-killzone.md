# Studio ICT — London Open Model: la Killzone 02:00-05:00 EST dopo il range asiatico

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/Dd6MFlaCtzO/, titolo vero "High Probability London Open Model"
(7 slide), pubblicato il 30 settembre 2026, letto per intero il 2 dicembre 2026.

## 1. Il modello a 5 passi (versione rialzista, speculare per quella ribassista)

1. **Asia Range Forms**: durante la sessione asiatica si forma un range di consolidamento
   (massimo e minimo asiatici).
2. **Stops Get Swept**: all'apertura di Londra, il prezzo spazza la liquidità sotto il minimo
   asiatico (Sellside Liquidity) — lo sweep che intrappola chi ha messo lo stop lì.
3. **Look for Buys Below Daily Open**: si cercano acquisti quando il prezzo è ancora sotto
   l'apertura giornaliera (daily open) — un filtro di posizione simile al True Day Open già
   coperto in `true-day-open-tdo.md`, qui applicato all'apertura daily invece che al TDO a
   mezzanotte NY.
4. **Wait for MSS**: dopo lo sweep, si aspetta un Market Structure Shift che confermi
   l'inversione.
5. **Confirm with SMT**: si conferma con una SMT Divergence (vedi `smt-divergence-a-plus-setup.md`
   per la definizione) — un altro strumento correlato che non spazza la stessa liquidità.
6. **Target Buy-Side Liquidity | 1:2 RR**: target sulla liquidità opposta, con rapporto
   rischio/rendimento minimo 1:2.

Lo schema aggiunge un dettaglio di prezzo nuovo: la zona di ingresso precisa è dove un FVG e un
Breaker Block (concetti già coperti) si sovrappongono subito dopo lo sweep e l'MSS — stessa
confluenza OB/Breaker + FVG già nota, qui applicata specificamente al contesto Asia→Londra.

## 2. Elemento nuovo e preciso: la finestra "London Killzone" 02:00-05:00 EST

Slide "How the Setup Forms" specifica l'orario esatto: "Trading the London Killzone, 02:00-05:00
EST" — e il grafico d'esempio mostra l'apertura di Londra segnata alle "02:00-05:00" con lo sweep
della liquidità sell-side proprio in quella fascia, seguito dal recupero verso il buy-side.

**Perché serve**: conferma e rende più precisa (con orario in EST, non GMT-4 come nel post
precedente sull'H1 sweep) la nozione di sessione operativa — utile come ulteriore riferimento
orario da confrontare con quello già annotato in `h1-high-sweep-candle-range-theory.md` (che
usava GMT-4): i due post usano fusi orari diversi per descrivere orari di mercato, da riconciliare
se si vuole codificare una "killzone Londra" unica nel motore.

## 3. Conferma: la struttura Asia→Londra è lo stesso principio sweep→MSS→target già noto

Nessun elemento strutturale nuovo oltre al punto 2: la sequenza sweep (del range asiatico) →
MSS → conferma SMT → target sulla liquidità opposta è la stessa catena già documentata in
`smt-divergence-a-plus-setup.md`, qui applicata specificamente al passaggio di sessione
Asia→Londra invece che a un contesto generico.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

1. Riconciliare le due finestre orarie di killzone già incontrate negli ultimi post
   (03:05-09:11 GMT-4 per il modello H1, 02:00-05:00 EST per la London Killzone) e verificare se
   sono la stessa fascia espressa in fusi diversi o due regole distinte, prima di codificare un
   filtro orario unico.
2. Valutare `asia_range_sweep_londra()` che individui il range asiatico (massimo/minimo nella
   sessione), verifichi lo sweep di un lato all'apertura di Londra nella finestra sopra indicata,
   e colleghi il risultato a `liquidity_sweep()` e `bos_detector()`/`choch_detector()` già
   esistenti per cercare l'MSS di conferma.
