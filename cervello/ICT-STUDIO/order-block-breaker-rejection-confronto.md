# Studio ICT — Order Block vs Breaker Block vs Rejection Block: confronto visivo diretto

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/Dc_GeblEaKn/, titolo vero "Internal Liquidity Order Block" (7 slide),
pubblicato il 7 settembre 2026, letto per intero il 2 dicembre 2026. Nonostante il titolo citi
"Internal Liquidity", il contenuto effettivo del carosello è un confronto visivo diretto fra tre
zone di reazione già note, ciascuna definita con lo schema più chiaro visto finora nello studio.

## 1. Order Block (conferma, nessuna novità)

Definizione visiva: l'ultima candela opposta (qui una candela verde) prima di un movimento
deciso (displacement) nella direzione contraria. La zona dell'Order Block è il corpo/range di
quella singola candela. Coerente con `order_block_detector()` già esistente.

## 2. Breaker Block: schema a 2 esempi che chiarisce la "larghezza" della zona

Il post mostra due varianti dello stesso Breaker Block con larghezza diversa della zona
rettangolare: nel primo esempio il rettangolo del Breaker copre solo la candela OB originale, nel
secondo copre un'area leggermente più ampia includendo parte del movimento di rottura. Conferma
la definizione già completa in `breaker-block-definizione-operativa.md` (OB fallito +
capovolgimento di ruolo), qui senza aggiungere elementi nuovi ma con un chiarimento visivo utile:
il bordo del Breaker Block può estendersi leggermente oltre il corpo della candela OB originale,
non è un confine sempre identico all'OB di partenza.

## 3. Elemento nuovo e ben definito: Rejection Block

Questo è il contributo più utile del post: una definizione visiva precisa del **Rejection
Block**, già citato in altri appunti (`dealing-range-pd-array-matrix.md`,
`breaker-block-definizione-operativa.md`) ma mai definito con uno schema chiaro finora. Dallo
schema: il Rejection Block è la zona compresa tra lo **stoppino** più lontano di una candela (o
gruppo di candele) e il **corpo** della stessa candela, nel punto in cui il prezzo viene
respinto con decisione prima di invertire. A differenza dell'Order Block (definito dal corpo
dell'ultima candela opposta prima del movimento), il Rejection Block è definito dall'escursione
dello **stoppino** — cioè cattura il range tra il massimo/minimo estremo toccato e il punto dove
il prezzo si è "tirato indietro" lasciando una lunga ombra.

**Perché serve**: questa è la specifica mancante segnalata in due file precedenti.
`analista_ict.py` non ha un `rejection_block_detector()`: a differenza di `order_block_detector()`
(che lavora sul corpo della candela), questo richiederebbe identificare candele con uno stoppino
proporzionalmente lungo rispetto al corpo, nel punto di un'inversione, e marcare la zona tra
l'estremo dello stoppino e il bordo del corpo come zona di reazione.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Scrivere `rejection_block_detector()`: cercare candele (o piccoli gruppi di candele) con rapporto
stoppino/corpo elevato in corrispondenza di uno swing high/low, e definire la zona di reazione
come l'intervallo tra l'estremo dello stoppino e il bordo più vicino del corpo — da tenere
distinto da `order_block_detector()` (che usa il corpo intero dell'ultima candela opposta) perché
cattura un fenomeno di prezzo diverso (rifiuto rapido con stoppino lungo, non semplice ultima
candela opposta prima del movimento).
