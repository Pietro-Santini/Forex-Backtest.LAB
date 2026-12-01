# Studio ICT — Modelli di ingresso sul timeframe a 4 ore (4H Entry Module e H4 Reversal)

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero due post della
pagina Instagram pubblica **@ict** con Claude in Chrome. **Non sono copie dei caption**: sono la
mia comprensione dei concetti, riformulata per essere usata da `analista_ict.py`. Nessuna
immagine della pagina è stata salvata qui o altrove nel repository.

Fonte: instagram.com/ict/p/De-rjdAEjaY/, post "ICT 4 Hour Entry Module" (7 slide, pubblicato
27 ottobre) e instagram.com/ict/p/De9ZL3Ckvqc/, post "ICT H4 Reversals" (4 slide, pubblicato
26 ottobre), entrambi letti per intero il 1 dicembre 2026.

Questi due post descrivono **lo stesso schema** — usare la candela a 4 ore come riferimento
("baseline") e scendere su timeframe più basso per l'ingresso — con due tagli diversi: il primo
ribassista con più dettaglio sul target, il secondo rialzista con 5 passi espliciti.

## 1. L'idea di fondo: la "4H Baseline"

- Si marca il massimo e il minimo della candela a 4 ore corrente **prima** di scendere a
  analizzare il timeframe più basso (M5 nei grafici di esempio).
- Quella candela a 4 ore diventa il riferimento ("baseline") rispetto a cui si misura il
  movimento sui timeframe inferiori: il range della 4H è il "contenitore" dentro cui cercare la
  storia che si sta formando.

**Perché serve**: `analista_ict.py` lavora già su più timeframe (la pipeline multi-tf esiste, vedi
`confluenze()` in `liquidity-premium-discount.md`), ma non ha un concetto esplicito di
"usare l'ultima candela H4 come range di riferimento per filtrare i segnali M5/M15" — oggi i
timeframe vengono analizzati in parallelo e confrontati solo per vicinanza spaziale degli oggetti,
non con una gerarchia esplicita "il range H4 contiene/filtra l'M5".

## 2. La sequenza in 5 passi (versione rialzista, dal post "H4 Reversals")

1. **Identify the H4 low**: segna il minimo della candela H4 precedente.
2. **Wait for the sweep**: aspetta che il prezzo vada a spazzare la liquidità sotto quel minimo.
3. **Mark the POI**: individua il Point of Interest (zona di interesse: nei grafici è un Order
   Block o FVG) creato nell'area dello sweep.
4. **Shift to M5**: scendi sul timeframe M5 e aspetta un Market Structure Shift rialzista.
5. **Execute the setup**: cerca l'ingresso in acquisto sul POI dopo la conferma rialzista.

Il grafico d'esempio mostra la candela H4 ribassista (la liquidità presa) seguita da una piccola
candela rialzista e poi la vera H4 rialzista — un esempio concreto del concetto di "falso
movimento poi vero movimento" già visto nel Judas Swing (`judas-swing.md`) ma qui applicato
esplicitamente su scala H4→M5 invece che su base oraria di sessione.

## 3. La versione ribassista (post "4 Hour Entry Module")

Stessa struttura, direzione opposta:
- Spot the Sweep, Wait for the Break → il prezzo spazza la liquidità sopra lo swing low locale
  precedente e rompe la struttura al ribasso sul timeframe inferiore (M5 nell'esempio).
- Map the Downside Target → il bersaglio mostrato è l'estensione di Fibonacci 1.618 dal
  movimento, non un semplice livello di liquidità — primo caso in questo studio in cui un target
  è definito via Fibonacci invece che via liquidità/equal highs-lows.
- See the Setup in Action → l'ultima slide didattica mostra il ritorno del prezzo nel "punto di
  interesse" (qui chiamato genericamente POI, senza specificare se OB o FVG) prima della
  continuazione ribassista.

**Perché serve**: il target via estensione di Fibonacci 1.618 è un elemento nuovo non coperto da
nessun rilevatore in `analista_ict.py` (che oggi calcola bersagli solo tramite liquidità/equal
highs-lows, mai tramite proiezioni geometriche) — da tenere a mente come possibile estensione
futura ma di priorità bassa, perché il post lo mostra come un esempio tra gli altri, non come
regola fissa del modello.

## Nota su terminologia condivisa

Entrambi i post usano "POI" (Point of Interest) come termine ombrello per "la zona dove si vuole
entrare", senza sempre specificare se è un Order Block, un FVG o un Breaker Block — coerente con
l'uso già visto in `fvg-breaker-block-sell-entry.md`. Conferma che POI è un termine generico di
ICT, non un oggetto specifico da modellare a parte in `analista_ict.py`.
