# Studio ICT — Come evitare un fakeout: chiusura di corpo candela

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeqFQ0WAR4r/, titolo vero "How to Avoid a Fakeout" (11 slide),
pubblicato il 18 ottobre 2026, letto per intero il 1 dicembre 2026. Questo post era segnato come
"da studiare" nelle note precedenti (`liquidity-premium-discount.md`) ed è ora letto per intero.

## 1. L'errore tipico: entrare su una rottura di struttura "a caso"

Il post parte mostrando l'errore comune: molti trader entrano long non appena il prezzo rompe una
struttura verso l'alto dentro un Fair Value Gap, senza aspettare altro. Il grafico mostra che
quella rottura è spesso un "Forced Buy" — un movimento che sembra una rottura valida ma che forza
l'entrata — e il prezzo poi inverte completamente, intrappolando chi è entrato subito.

## 2. La causa: la candela non ha ancora chiuso

Il punto centrale del post è temporale, non solo grafico: la rottura osservata in tempo reale
(ad esempio con la candela ancora aperta, "1:24 min left to close" nello schema) non è
confermata. Serve aspettare la **chiusura del corpo della candela** (non solo dello stoppino) sul
timeframe scelto — nello schema il confronto è tra guardare la rottura a metà formazione di una
candela da 5 minuti e guardarla a candela da 5 minuti già chiusa: nel secondo caso si vede che la
"rottura" in realtà si chiude di nuovo dentro il range, rivelandosi un rifiuto (wick) e non una
vera rottura.

## 3. Come si presenta un vero liquidity sweep (vs un breakout valido)

Quando la candela chiude con uno stoppino lungo oltre il livello di liquidità (BSL, Sell-Side
Liquidity) ma il **corpo** chiude di nuovo dentro il range, quello è un segnale di rifiuto —
un liquidity sweep, non una rottura di struttura da seguire nella direzione dello sweep.

## 4. La sequenza operativa completa per evitare il fakeout

1. **Guarda a sinistra del grafico**: identifica se il livello appena toccato è una liquidità di
   timeframe superiore (nell'esempio, liquidità 4H) — un livello "importante" ha più probabilità
   di generare un vero rifiuto piuttosto che un passaggio continuo.
2. **Aspetta il Market Structure Shift**: dopo il rifiuto (sweep) sulla liquidità di timeframe
   superiore, serve una rottura di struttura nella direzione opposta allo sweep (qui ribassista,
   dopo uno sweep di liquidità sopra i massimi) — è il punto segnato "SELL HERE" nello schema.
3. **Entra al ritracciamento in un FVG**: non si entra subito sulla rottura, ma si aspetta che il
   prezzo ritracci dentro il Fair Value Gap lasciato dal movimento di rottura, puntando alla
   liquidità più vicina come target.
4. **Take profit sul target di liquidità**: nello schema finale, il target è la liquidità
   opposta (Equal Lows), confermando che tutta la logica — sweep, MSS, FVG, target — è la stessa
   sequenza a 7 passi già documentata in `liquidity-premium-discount.md`, qui applicata a un
   livello di timeframe superiore (4H) per spiegare perché conviene aspettare la chiusura di
   corpo candela prima di agire.

**Perché serve**: `analista_ict.py` non ha oggi una verifica esplicita di **chiusura di corpo
candela** come condizione per confermare uno sweep o un MSS — i rilevatori (`liquidity_sweep()`,
`bos_detector()`, `choch_detector()`) lavorano sui massimi/minimi e sulle chiusure delle candele
già presenti nella serie storica (quindi già "chiuse" per definizione, visto che il motore non
opera su candele in formazione in tempo reale). Il punto di questo post diventa rilevante solo se
in futuro il motore venisse esteso a operare anche su dati intrabar (candela ancora aperta): oggi
non c'è un rischio di fakeout da "candela non chiusa" perché il motore analizza solo barre
storiche complete. Da tenere a mente se si aggiungesse un flusso "live" sull'ultima candela in
formazione.

## Da studiare ancora

Confermata la sequenza sweep → MSS → FVG → target già nota; la novità specifica di questo post è
il criterio "corpo candela chiuso, non solo stoppino" per validare lo sweep, rilevante soprattutto
per un eventuale uso in tempo reale.
