# Studio ICT — I 3 tipi di liquidità: Old High/Low, Trendline, Equal High/Low

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DdkOBv9ioX8/, titolo vero "Types of ICT liquidity" (7 slide),
pubblicato il 22 settembre 2026, letto per intero il 2 dicembre 2026.

## Tipo 1: Old High & Low Liquidity (già noto)

Liquidità sotto i minimi precedenti o sopra i massimi precedenti — gli stop loss dei trader che
hanno comprato/venduto su quei livelli. Coperto da `liquidity_sweep()` ed `equal_highs_lows()` —
nessuna novità.

## Tipo 2: Elemento nuovo — Trendline Liquidity

Questo è il contributo originale del post. Si forma quando il prezzo disegna una diagonale (una
linea di tendenza) collegando una sequenza di massimi decrescenti o minimi crescenti. Lungo
quella diagonale si accumula liquidità (gli stop di chi fa trading seguendo la trendline con
stop appena oltre di essa), e quando il prezzo rompe la trendline con decisione (candela gialla
nello schema) quella liquidità viene spazzata. Due varianti speculari: una trendline ribassista
(che collega massimi decrescenti) la cui rottura verso l'alto spazza liquidità sopra di essa; una
trendline rialzista (che collega minimi crescenti) la cui rottura verso il basso spazza liquidità
sotto di essa.

**Perché serve**: `analista_ict.py` non ha oggi un rilevatore di liquidità legata a una
**trendline dinamica** — i rilevatori esistenti (`liquidity_sweep()`, `equal_highs_lows()`)
lavorano su livelli orizzontali fissi (massimi/minimi storici), non su una linea diagonale che
cambia valore nel tempo seguendo una sequenza di pivot. Servirebbe prima una funzione che
disegni/calcoli la trendline (collegando almeno due pivot nella stessa direzione) e poi verifichi
quando il prezzo la rompe, trattando quella rottura come uno sweep di liquidità.

## Tipo 3: Equal High & Low Liquidity (già noto)

Doppi massimi o doppi minimi allo stesso livello di prezzo, che accumulano liquidità concentrata
in un punto preciso (più "pulita" della old high/low liquidity perché il livello è toccato più
volte). Coperto da `equal_highs_lows()` — nessuna novità.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Scrivere `trendline_liquidity_detector()`: identificare almeno 2-3 pivot consecutivi nella stessa
direzione (massimi decrescenti o minimi crescenti, da `swing_points()` già esistente), calcolare
la linea diagonale che li collega, e verificare quando il prezzo rompe quella linea con
displacement — trattando la rottura come un possibile sweep di liquidità "diagonale", da
aggiungere come terzo tipo accanto ai livelli orizzontali già coperti da `liquidity_sweep()` ed
`equal_highs_lows()`.

## Nota di collegamento

Il post instagram.com/ict/p/Dcvvh3IEcN9/ (stesso titolo "Types of ICT liquidity", pubblicato
l'1 settembre 2026, letto il 2 dicembre 2026) è un duplicato quasi identico di questo post:
stessa tabella dei contenuti (Type 1 Previous Highs & Lows, Type 2 Trendline Liquidity, Type 3
Equal Highs & Lows), nessun elemento nuovo da aggiungere.
