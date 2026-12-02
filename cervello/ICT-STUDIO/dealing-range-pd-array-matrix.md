# Studio ICT — Dealing Range e la matrice completa dei PD Array

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeaogS2EdTl/, titolo vero "ICT Dealing Range" (9 slide), pubblicato
il 12 ottobre 2026, letto per intero il 1 dicembre 2026.

## 1. Dealing Range: definizione e come si rinnova

Un Dealing Range è l'intervallo di prezzo tra due estremi (Old High e Old Low) dentro cui si
applica la divisione Premium (sopra il 50%) / Discount (sotto il 50%). La regola di rinnovo: "una
volta che entrambi i lati della liquidità sono stati presi e il prezzo mostra un displacement
forte, si forma un nuovo Dealing Range" — cioè il range non è fisso, si ridisegna ogni volta che
sia il lato buy-side sia il lato sell-side di liquidità sono stati consumati e segue un movimento
deciso. Questo è lo stesso principio di premium/discount già coperto in
`liquidity-premium-discount.md`, qui con l'aggiunta esplicita della regola di **rinnovo** del
range (quando ridisegnarlo, non solo come dividerlo).

**Perché serve**: `analista_ict.py` ha `premium_discount_detector()` che presumibilmente lavora
su un range dato, ma non è chiaro se aggiorni automaticamente gli estremi del range quando
entrambi i lati di liquidità vengono presi — questa è la condizione esplicita di "nuovo range"
descritta qui.

## 2. Elemento nuovo più importante: la Matrice completa dei PD Array per lato

Il post elenca, per la prima volta in modo esaustivo, **sette tipi di PD Array per lato** del
Dealing Range, in ordine di importanza decrescente dal bordo verso l'equilibrio (0.5):

**Lato Premium** (sopra 0.5, usati per vendere): 1) Old Highs, 2) Rejection Block,
3) Bearish Order Block, 4) Fair Value Gap, 5) Liquidity Void, 6) Bearish Breaker,
7) Bearish Mitigation Block.

**Lato Discount** (sotto 0.5, usati per comprare): gli stessi sette, speculari: 1) Old Lows,
2) Rejection Block, 3) Bullish Order Block, 4) Fair Value Gap, 5) Liquidity Void,
6) Bullish Breaker, 7) Bullish Mitigation Block.

Il punto chiave: "Ogni PD Array ha un livello di importanza diverso, creando potenziali barriere
per il prezzo lungo il range. Il range dà il contesto, la matrice dà la precisione" — cioè non
tutti i livelli dentro premium/discount sono equivalenti: ci sono 7 "fermate" gerarchiche
possibili, e un trader deve sapere quale livello specifico (non solo "siamo in discount") sta
per reagire.

**Perché serve**: questo è il contributo più rilevante del post rispetto al motore attuale.
`analista_ict.py` ha già rilevatori per alcuni di questi elementi singolarmente
(`order_block_detector()`, `fvg_detector()`) ma **non ha affatto**: Rejection Block come concetto
a sé, Liquidity Void, Breaker (lacuna già nota da `sette-fondamenta-ict.md`), e Mitigation Block
(coperto a parte in `mitigation-block.md`, ma non collegato qui a una gerarchia ordinata). Manca
soprattutto una **lista ordinata per priorità** che dica quale PD Array controllare per primo
quando il prezzo entra in una zona premium/discount.

## 3. Setup pratico: ingresso sul FVG dentro la zona Discount/Premium

L'esempio "Bullish Setup Breakdown" mostra il caso concreto: il prezzo entra in Discount, rispetta
(reagisce su) un Fair Value Gap presente in quella metà del range, e da lì riparte verso l'alto.
Conferma, senza novità aggiuntiva, la sequenza FVG-in-discount già nota.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

1. Scrivere `rejection_block_detector()` e `liquidity_void_detector()`, oggi assenti, per
   completare la lista dei 7 PD Array citati.
2. Valutare una funzione `pd_array_matrix(range_corrente)` che, dato un Dealing Range aggiornato,
   restituisca l'elenco ordinato per priorità dei PD Array presenti in quel range (sui due lati),
   invece di controllare i singoli rilevatori in modo isolato — per rispondere alla domanda "qual
   è il prossimo livello che il prezzo probabilmente rispetterà" invece di "siamo sopra o sotto il
   50%".
3. Aggiungere un `aggiorna_dealing_range()` che ridisegni gli estremi del range quando entrambi i
   lati di liquidità sono stati presi con displacement forte (regola di rinnovo vista al punto 1).
