# Studio ICT — I livelli di riempimento dell'FVG: Full Fill, CE (50%), IOFED (25%)

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/Dc50bnUClu_/, titolo vero "FVG Fair Value Gap" (8 slide), pubblicato
il 5 settembre 2026, letto per intero il 2 dicembre 2026.

## Elemento nuovo: tre livelli di "riempimento" precisi dentro un FVG

Finora lo studio ICT ha trattato l'FVG come una zona unica. Questo post la suddivide in 3 livelli
percentuali di riempimento, ciascuno con un nome tecnico preciso:

1. **Full Fill (100%)**: il prezzo riempie l'intero FVG, toccandone il bordo più lontano.
2. **CE — Consequent Encroachment (50%)**: il prezzo riempie esattamente metà dell'FVG, il
   "midpoint". È il livello di riempimento minimo che molti trader considerano sufficiente per
   validare una reazione.
3. **IOFED — Institutional Order Flow Entry Drill (25%)**: il prezzo riempie solo un quarto
   dell'FVG prima di reagire — il riempimento più superficiale, segno di un interesse
   istituzionale particolarmente aggressivo (il prezzo "non ha bisogno" di scendere/salire molto
   nel gap prima di ripartire).

**Perché serve**: `analista_ict.py` ha `fvg_detector()` che probabilmente rileva la zona intera
dell'FVG, ma non calcola questi tre livelli percentuali interni (100%, 50%, 25%) come punti di
riferimento distinti per misurare quanto il prezzo è rientrato nel gap prima di reagire. Questo è
utile sia per classificare la "forza" di una reazione (IOFED più forte di CE, più forte di Full
Fill) sia per impostare ingressi a gradini su livelli diversi dentro lo stesso FVG.

## Conferma: FVG + OB e FVG + Breaker come confluenze (nessuna novità)

Le ultime due slide mostrano esempi di prezzo che reagisce alla confluenza fra un Order Block e
il livello CE (50%) di un FVG sovrapposto, e fra un Breaker Block e un FVG — stessa logica di
confluenza OB/Breaker+FVG già nota da `trade-with-the-flow-fibonacci-071.md` e
`london-open-model-killzone.md`, qui con il dettaglio aggiuntivo che il punto preciso di
confluenza è il CE (50%) dell'FVG, non un punto generico dentro la zona.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Estendere `fvg_detector()` con una funzione (o un valore di ritorno aggiuntivo) che calcoli i tre
livelli di riempimento (100% full fill, 50% CE, 25% IOFED) di ogni FVG rilevato, e verifichi a
quale di questi tre livelli il prezzo si è fermato prima di reagire — utile per classificare
automaticamente la "forza" della reazione e per impostare ingressi a gradini sui diversi livelli
invece che su un unico punto dentro il gap.
