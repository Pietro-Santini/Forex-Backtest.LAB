# Studio ICT — MSS valido vs invalido: i quattro criteri di verifica

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeefoHjkiZ6/, titolo vero "ICT MSS Valid vs Invalid Setup" (12 slide),
pubblicato il 14 ottobre 2026, letto per intero il 1 dicembre 2026.

## L'idea centrale: un MSS non è valido solo perché il prezzo ha rotto un livello

Il post definisce MSS (Market Structure Shift) come "uno spostamento nella direzione del
mercato" (bullish→bearish o viceversa), ma avverte: "non ogni rottura di struttura è valida —
impara a distinguere il vero cambio dal rumore". Propone quattro coppie di criteri, ciascuna con
un esempio valido e uno invalido a confronto diretto sullo stesso tipo di grafico.

## 1. Posizione: a un key level di timeframe superiore (vs. "in mezzo al nulla")

Un MSS è valido solo se avviene in corrispondenza di uno swing point, Order Block, FVG o altro
PD Array di timeframe superiore (HTF). Se lo shift di struttura avviene lontano da un livello
HTF ("a random area, no key level"), è invalido: "la location rende valido l'MSS" — senza un
livello di riferimento di rango superiore, lo shift "non ha il contesto necessario per la
conferma" e nello schema il prezzo che rompe in zona senza livello fallisce subito dopo.

**Perché serve**: coperto concettualmente da `premium_discount_detector()` e dai livelli HTF già
individuati da `order_block_detector()`/`fvg_detector()`, ma `analista_ict.py` non collega
esplicitamente "il punto dove avviene l'MSS cade su un livello HTF già noto" come condizione di
validità — oggi `choch_detector()`/`bos_detector()` non verificano la posizione rispetto ai
livelli superiori.

## 2. Sequenza: liquidità presa PRIMA dello shift (vs. nessuno sweep)

Regola esplicita: "Liquidity First. Structure Shift Second." Un MSS valido appare solo dopo che
il prezzo ha spazzato (swept) una liquidità; se lo shift avviene senza alcun sweep precedente, è
invalido. Stesso principio sweep-prima-del-break già confermato in altri post, qui ribadito come
condizione secca di validità/invalidità, non solo come probabilità più alta.

**Perché serve**: nessuna novità — confermato da `liquidity_sweep()` già collegato alla sequenza
sweep→MSS in `liquidity-premium-discount.md`.

## 3. Conferma di chiusura: corpo candela oltre lo swing (vs. solo stoppino)

Stesso principio già visto in `fakeout-candle-body-close.md`: un MSS rialzista è valido solo se
una candela **chiude** (corpo, non stoppino) sopra lo swing high precedente; ribassista, sotto lo
swing low. Un wick che oltrepassa il livello senza una chiusura di corpo oltre non conta come
MSS valido.

**Perché serve**: nessuna novità concettuale rispetto a `fakeout-candle-body-close.md` — qui la
stessa regola è applicata specificamente alla validazione dell'MSS invece che del liquidity sweep.

## 4. Elemento nuovo: la formazione di un FVG come prova di "momentum" dietro lo shift

Questo è il punto non ancora documentato altrove nello studio: un MSS valido deve lasciare dietro
di sé un **Fair Value Gap**, perché l'FVG dimostra che il movimento aveva "momentum" reale dietro
la rottura di struttura ("A valid MSS should create a Fair Value Gap, showing strength behind
the structural break"). Se lo shift avviene senza che si formi un FVG, è un segnale debole: la
rottura non aveva abbastanza spinta dietro, quindi va trattato con sospetto anche se gli altri
tre criteri sono soddisfatti.

**Perché serve**: `analista_ict.py` ha `fvg_detector()` e `choch_detector()`/`bos_detector()`
come funzioni separate, ma non verifica se un FVG si forma **esattamente nel punto dello shift di
struttura** come condizione di validazione dell'MSS stesso. Questo è il tassello mancante più
specifico di questo post.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Scrivere una funzione `mss_valido(swing_shift, livelli_htf, sweep_precedente, chiusura_corpo,
fvg_nello_shift)` che applichi questi 4 controlli insieme (posizione su livello HTF, sweep
precedente, chiusura di corpo oltre lo swing, FVG formato nello shift) prima di accettare un
CHoCH/BOS rilevato come "MSS confermato" — unendo i rilevatori già esistenti invece di trattare
lo shift come valido sulla sola base della rottura del livello.
