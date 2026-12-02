# Studio ICT — Weekly Expansion e il modello "Tuesday Low"

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeYDpTHEqBH/, titolo vero "ICT Weekly Expansion" (8 slide), pubblicato
l'11 ottobre 2026, letto per intero il 1 dicembre 2026.

## 1. Il framework base: 3 settimane come "candela" di contesto (W1-W2-W3)

Il post apre con uno schema a 3 "candele" settimanali (W1 rosso piccolo, W2 verde grande, W3
rosso grande) che rappresentano il range di riferimento su cui applicare premium/discount — la
stessa logica già nota (`liquidity-premium-discount.md`), qui applicata esplicitamente a tre
settimane consecutive invece che a un singolo movimento. La zona verde (sopra la metà) è premium,
sotto è discount, con lo stesso criterio al 50%.

## 2. Elemento già noto in forma più dettagliata: i livelli oltre il 50%

La slide "Locate the Discount PD Array" elenca più livelli dentro la zona discount:
50%/+OB, 62%/+RB (Rejection Block, già visto in `dealing-range-pd-array-matrix.md`), 71%, 79%.
Conferma, senza aggiungere nulla di nuovo, i livelli Fibonacci oltre il 50% già documentati in
`trade-with-the-flow-fibonacci-071.md` (qui compare anche il 79%, non ancora visto altrove) e la
gerarchia dei PD Array a 50/62% vista nel post sul Dealing Range.

## 3. Elemento nuovo: il modello "Tuesday Low" — martedì come giorno chiave della settimana

Questo è il contributo centrale e originale del post. Lo schema mostra, su un esempio settimanale
reale (Lunedì-Venerdì): il minimo della settimana ("Monday Low SSL" nello schema, ma il nome del
modello è "Tuesday Low") si forma entro il martedì, poi il prezzo si muove al rialzo riequilibrando
("rebalancing") il PD Array settimanale sul timeframe giornaliero, con lunedì e martedì che
restano sotto il massimo della settimana precedente e mercoledì-giovedì-venerdì che espandono
sopra. La didascalia esplicita: "Price rebalancing weekly PD array on daily tf" — cioè il modello
descrive **in quale punto della settimana tipicamente si forma l'estremo** da cui parte
l'espansione settimanale, utile per anticipare la direzione invece di scoprirla a posteriori.

**Perché serve**: `analista_ict.py` non ha oggi alcuna nozione di "giorno della settimana" come
variabile nei rilevatori — nessuna funzione verifica se un minimo/massimo settimanale ricorre più
spesso di lunedì o martedì (il "Tuesday Low" è un pattern statistico/stagionale, non una
struttura di prezzo come FVG o OB). Sarebbe un'analisi distinta, su base calendario, mai fatta
finora nel motore.

## 4. Daily Bias → Weekly Narrative: come il bias giornaliero si inserisce nella settimana

Lo schema "Week open / Week close / Week high / Week low" mostra come i bias giornalieri
(sequenza di candele rosse/verdi) si sommano a formare la narrativa della settimana, con il
minimo della settimana segnato "monday low ssl" (liquidità sotto il minimo del lunedì) come punto
di riferimento. Conferma, in forma più visiva, il principio multi-timeframe top-down già coperto
da `power-of-timeframe-flow.md` (qui applicato al rapporto Daily→Weekly invece che
Daily→4H→1H→15M).

## 5. H8 Structure → Weekly Direction, H4 Setup Refinement

Le ultime due slide ripetono lo stesso principio di raffinamento multi-timeframe (H8 per la
direzione settimanale, H4 per il setup preciso), con il dettaglio operativo che il "Tuesday
open" sull'H4 è un livello di riferimento per capire se il prezzo sta sopra o sotto l'apertura
del giorno chiave. Nessun elemento nuovo oltre a quanto già descritto sopra.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Valutare, come analisi statistica separata dai rilevatori strutturali esistenti, una funzione
`giorno_minimo_massimo_settimanale(storico_settimane)` che calcoli su dati storici reali (non su
un singolo esempio) la distribuzione per giorno della settimana degli estremi settimanali —
per verificare se il "Tuesday Low" descritto nel post è effettivamente un pattern ricorrente sui
dati del broker MT5 usati dal progetto, o solo un esempio isolato scelto per l'illustrazione.
