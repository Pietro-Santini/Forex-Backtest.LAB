# Liquidity + Imbalance — Step by Step Guide P1 (sequenza: struttura → CHOCH → sweep → imbalance)

Appunti originali (parole mie), letti il 4 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), 7 slide, pubblicato
12 febbraio 2026. **Estrazione per scansione immagine** (screenshot di ogni slide + lettura diretta
dell'immagine): nessuna immagine salvata, nessun caption copiato.

Fonte: https://www.instagram.com/p/DUqNqR-kkUS/ — slide 1..7 lette per intero il 4 dicembre 2026.
Questo è la **Parte 1**: la Parte 2 è un altro post (vedi `liquidity-imbalance-step-by-step-1min.md`,
che finora era un segnaposto proprio perché P1 non era stata letta).

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «LIQUIDITY + IMBALANCE / A STEP BY STEP GUIDE PART 1» — firma `@ICT`.
- **Slide 2**: «LIQUIDITY STRUCTURE» — grafico con due linee orizzontali: **Buy Side Liquidity**
  (sopra i massimi) e **Sell Side Liquidity** (sotto i minimi).
- **Slide 3**: «LIQUIDITY + CHOCH» — stesso schema Buy/Sell Side Liquidity, con la rottura di
  struttura marcata (Change of Character) dopo la presa di liquidità.
- **Slide 4**: «LIQUIDITY + CHOCH + FVG» — Buy Side Liquidity, Sell Side Liquidity e, in alto a
  destra, l'**FVG** che si forma dopo la rottura.
- **Slide 5**: «LIQUIDITY SWEEP» — il prezzo entra nella zona verde (zona di liquidità) e il grafico
  marca il punto di sweep del massimo/minimo chiave.
- **Slide 6**: «TRADE THE IMBALANCE» — zona verde di conferma, FVG su H1 indicato come zona
  operativa da tradare.
- **Slide 7 (chiusura)**: «FOLLOW @ICT / FOR MORE KNOWLEDGE».

## Regole operative (la sequenza in 5 passi)

1. **Mappa la liquidità**: segna **Buy Side Liquidity** (sopra i massimi) e **Sell Side Liquidity**
   (sotto i minimi). È lo scheletro del setup.
2. **Aspetta lo sweep**: il prezzo deve prendere la liquidità da una parte (entrata nella zona),
   non semplicemente avvicinarsi.
3. **Conferma con CHOCH**: dopo lo sweep, la rottura/change of character indica il cambio di
   intenzione. Liquidity + CHOCH = struttura spostata.
4. **Cerca l'imbalance (FVG)**: il vuoto (FVG) lasciato dalla gamba di displacement **dopo** la
   rottura è la zona di valore.
5. **Trade the imbalance**: si opera **dentro l'FVG**, non sul massimo/minimo. L'FVG è dove il
   prezzo torna per essere riempito.

Ordine obbligato: liquidità → sweep → CHOCH → FVG → ingresso nell'FVG. Senza sweep il setup non ha
senso (il prezzo va solo a prendere liquidità), senza CHOCH non c'è conferma, senza FVG non c'è zona
di ingresso.

## Invalidazioni / cosa scarta

- Prezzo che si limita a toccare la linea di liquidità **senza sweep** → nessun setup.
- Rottura di struttura **senza** cambio di carattere (nessun CHOCH) → sequenza non valida.
- FVG che appare **prima** dello sweep/CHOCH (non è il vuoto della gamba di reazione) → non è la
   zona del setup.
- Ingresso fuori dall'FVG (es. al ritocco del vecchio massimo) → fuori regola.
- Il post non indica stop, target, size, né killzone oraria: è una guida di **sequenza**, non di
  esecuzione.

## Timeframe

- Il titolo del grafico del post P2 dichiara un timeframe basso (il post P2 è su **1 minuto**, e un
  commento di follower sotto *questo* post chiede conferma dei «3 minuti»): la lettura corretta è
  **basso timeframe per l'esecuzione**, con liquidità e struttura lette sul timeframe operativo.
  Qui P1 **non stampa alcun timeframe sulle slide**: va quindi confermato in laboratorio.
  Nessun orario di sessione indicato.

## Cosa misurare / come verificarlo

- Ricostruire la sequenza sui dati e contare quante volte, dopo (a) sweep di una linea di liquidità,
  si ottiene (b) un CHOCH e (c) un FVG nella stessa gamba: è la frequenza del pattern completo.
- Separare i casi: sweep **senza** CHOCH, CHOCH **senza** sweep, FVG senza i due precedenti — servono
  a quantificare quanti segnali "finti" produce il mercato.
- Metrica chiave: quante volte il prezzo, entrato nell'FVG della gamba post-CHOCH, torna a riempire
  l'FVG prima di invertire (tocco riuscito) e quante volte sfonda.

## Collegamento ai moduli / altri studi

- Sweep e run: `liquidity-sweep-and-run.md`, `liquidity-hunt-before-bos.md`.
- CHOCH/CISD: `order-block-choch-entry-model.md`, `modelli-multi-timeframe-cisd-reversal-entry.md`.
- Imbalance/FVG: `liquidity-imbalance-step-by-step-1min.md` (Parte 2), `quattro-usi-fvg-e-ifvg.md`,
  `internal-liquidity-order-block.md`, `hidden-order-block-due-fvg.md`.
- Mappa liquidità per sessione: `mappa-liquidita-pdh-pdl-sessioni.md`, `killzones-orari-operativi.md`.
- Grasso nel codice: la sequenza sweep → CHOCH → FVG è esattamente l'ordine con cui concatenare
  `liquidity_engine` → `bos_detector()` → `fvg_detector()`; oggi i tre segnali non sono legati da una
  regola temporale (deve essere la stessa gamba, nell'ordine giusto).