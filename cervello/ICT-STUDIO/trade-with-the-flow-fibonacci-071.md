# Studio ICT — Trade with the Flow: ingresso al ritracciamento 0.71

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeiW3CjkjTq/, titolo vero "Trade with the Flow" (7 slide), pubblicato
il 15 ottobre 2026, letto per intero il 1 dicembre 2026.

## 1. L'idea centrale: seguire il trend di timeframe superiore e scalare dentro

Il messaggio di apertura ("Follow the Trend: Follow H4 Direction and Scale In") imposta il resto
del post: non si cerca un'inversione, si cerca di entrare nella direzione del trend di timeframe
superiore (qui H4) dopo un ritracciamento, aggiungendo posizione (scale in) sul pullback.

## 2. Trovare la direzione dalla sequenza di massimi/minimi

Stessa logica già vista altrove: Lower High + Lower Low = direzione ribassista, Higher High +
Higher Low = direzione rialzista. Qui il punto chiave è che questa lettura va fatta sul
**timeframe superiore** (H4) prima di cercare l'ingresso su timeframe più basso.

**Perché serve**: coperto da `swing_points()`/`bos_detector()`/`choch_detector()` — nessuna
novità sul rilevamento in sé, ma conferma l'importanza dell'analisi multi-timeframe (il progetto
ha già `confluenze()` per incrociare più timeframe).

## 3. Aspettare che la liquidità venga presa PRIMA del possibile reversal

Principio ribadito esplicitamente come regola d'ordine: "Liquidity First. Reversal Second." Il
prezzo deve prima fare un sweep sopra i massimi (o sotto i minimi), e solo dopo un displacement
deciso che rompe il livello precedente conta come conferma del possibile cambio/continuazione.

**Perché serve**: conferma, senza novità, la sequenza sweep → break già nota da
`liquidity-premium-discount.md`.

## 4. L'elemento nuovo: il livello di ritracciamento Fibonacci 0.71 per l'ingresso

Questa è la parte più operativa e specifica del post, non ancora vista in altri appunti dello
studio ICT:

1. Disegna il Fibonacci dal massimo al minimo (o viceversa) del movimento impulsivo appena
   confermato dal break di struttura.
2. Verifica la confluenza: dentro quel movimento deve esserci un Order Block **e** un FVG
   sovrapposti (non uno dei due soltanto).
3. Imposta l'ordine di ingresso a limite esattamente al **ritracciamento 0.71** del Fibonacci —
   non "nella zona", ma a un livello percentuale preciso che deve cadere dentro la confluenza
   OB+FVG.

Lo schema finale mostra visivamente la sovrapposizione: il livello "key level" segna l'inizio del
movimento, la zona "order block" (grigia) e la fascia rossa (0.71–1) si sovrappongono, e il punto
di ingresso è dove il livello 0.71 attraversa quella fascia.

**Perché serve**: `analista_ict.py` ha `order_block_detector()`, `fvg_detector()` e
`premium_discount_detector()` (che usa il 50% come equilibrio), **ma non calcola livelli di
ritracciamento Fibonacci** (es. 0.618, 0.71, 0.79 — i livelli "ICT-style" oltre il 50%). Questo è
un elemento mancante rispetto a questo post: oggi il motore sa dire "siamo in discount/premium"
(sopra o sotto il 50%) ma non "siamo esattamente al livello 0.71 del movimento", che è il
criterio di ingresso preciso descritto qui.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Valutare una funzione `fibonacci_retracement(candele, swing_alto, swing_basso)` che calcoli i
livelli percentuali del movimento (almeno 0.618 e 0.71, i più citati nei post ICT letti finora) e
una condizione che verifichi se quel livello cade dentro una zona di confluenza OB+FVG già
rilevata — per avvicinare il motore a un criterio di ingresso con la stessa precisione descritta
in questo post, invece del solo controllo premium/discount al 50%.

## Nota di collegamento

Il post instagram.com/ict/p/DeZWB8bEv0x/ ("Understanding Liquidity Sweep Setup", 8 slide,
pubblicato il 12 ottobre 2026, letto il 1 dicembre 2026) descrive esattamente la stessa sequenza
a 4 passi già documentata qui: Find the Liquidity → Confirm the MSS → Align OB + FVG + Fibonacci
→ Execute at 0.71. Lo schema del post (sweep di liquidità, MSS, Order Block + FVG sovrapposti,
ingresso al ritracciamento 0.71) è identico nella struttura a quanto già descritto sopra —
nessun elemento nuovo da aggiungere, confermata solo la ricorrenza di questo preciso schema di
ingresso nella pagina.

Il post instagram.com/ict/p/Da2xhMpimp7/ ("The cheat code you would need!", 6 slide, pubblicato
il 16 luglio 2026, letto il 2 dicembre 2026) descrive lo stesso schema a 4 passi: Spot the Trend
(BOS) → Wait for the Trap (sweep del low seguito da rottura dell'high opposto) → Ride the Move
(Fibonacci dal low all'high, ingresso limite al ritracciamento 0.71 dentro la confluenza FVG+OB)
— stessa sequenza e stesso livello 0.71 già documentati sopra, nessun elemento nuovo.
