# Studio ICT — SMT Divergence nella sequenza "A+ Trade Setup"

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/Deb61nOkduK/, titolo vero "ICT How To Spot Premium Quality" (7 slide),
pubblicato il 13 ottobre 2026, letto per intero il 1 dicembre 2026.

## 1. La sequenza a 4 passi dell'"A+ Trade Setup"

Il post descrive un setup "qualità premium" come concatenazione di 4 condizioni, tutte
necessarie nell'ordine indicato:

1. **Liquidity Sweep**: il prezzo spazza una liquidità (sopra massimi o sotto minimi), spesso per
   intrappolare i trader dal lato sbagliato prima del vero movimento.
2. **SMT Divergence**: compare una divergenza tra due strumenti correlati (vedi punto 2).
3. **Displacement con MSS + FVG**: un movimento deciso rompe la struttura lasciando un Fair
   Value Gap.
4. **Pull the Trigger**: si entra quando tutti e tre i segnali precedenti sono allineati sullo
   stesso grafico.

Questa è la stessa catena sweep → MSS/displacement → FVG → ingresso già nota al progetto da
`liquidity-premium-discount.md`, con un elemento aggiuntivo intercalato: la SMT Divergence come
filtro di conferma fra lo sweep e il displacement.

## 2. Elemento nuovo: SMT Divergence (Smart Money Technique)

Definizione data nel post: "Succede quando un liquidity sweep appare in due strumenti correlati,
ma uno dei due mostra uno sweep fallito. Sweep + Failed Sweep." Nello schema si vedono due
grafici affiancati (due strumenti correlati, es. due indici o due coppie forex collegate): nel
primo il prezzo rompe chiaramente sotto un minimo precedente (sweep riuscito), nel secondo il
prezzo si ferma poco sopra lo stesso tipo di livello senza romperlo (sweep fallito/mancato). Il
disallineamento fra i due strumenti — uno che spazza la liquidità e l'altro che non ce la fa — è
il segnale di divergenza che rafforza la probabilità di un'inversione imminente su entrambi.

**Perché serve**: questo è un concetto **assente** da `analista_ict.py`. Tutti i rilevatori
attuali (`liquidity_sweep()`, `bos_detector()`, `choch_detector()`, `fvg_detector()`) lavorano su
un singolo strumento/serie storica alla volta. La SMT Divergence richiede per definizione il
confronto **tra due strumenti correlati** nello stesso istante di tempo — una capacità che il
motore non ha: servirebbe poter caricare due serie storiche in parallelo (es. EURUSD e GBPUSD, o
oro e DXY) e confrontare se lo stesso tipo di sweep avviene su entrambe o solo su una.

## 3. Step 3 — conferma: chiusura di corpo oltre lo swing + MSS + FVG insieme

Il post ribadisce, qui come condizione di "Step 3: Confirmation Aligns", che serve "una candela
che chiude con un corpo forte sopra il livello di swing" insieme a MSS e FVG nello stesso punto —
stessa regola già vista in `fakeout-candle-body-close.md` e `mss-valido-quattro-criteri.md`
(chiusura di corpo, non solo stoppino), qui ribadita come terzo tassello della sequenza invece
che come criterio a sé.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Valutare una funzione `smt_divergence(serie_strumento_A, serie_strumento_B, lista_correlazioni)`
che, dato uno sweep rilevato su uno strumento, verifichi se lo stesso tipo di sweep NON si è
verificato nello stesso intervallo su uno strumento correlato (richiede una mappa di coppie
correlate da definire, es. EURUSD/GBPUSD, oro/DXY) — oggi il motore non ha alcuna capacità di
analisi multi-strumento in parallelo, solo mono-strumento.
