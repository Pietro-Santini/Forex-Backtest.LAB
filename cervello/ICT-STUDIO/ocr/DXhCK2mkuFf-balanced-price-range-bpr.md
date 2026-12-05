# Balanced Price Range (BPR): definizione, come si trova, checklist di probabilità

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **8 slide**, pubblicato
**24 aprile 2026** (data da `../_BROWSER_BLOCCO_A.md`). Titolo/caption del post: «ICT BPR stands as one
of the most high-probability PD arrays». **Estrazione per scansione immagine**: screenshot di ogni
slide (1905x2540 px dalla pagina embed del post) e lettura del testo dentro l'immagine. Nessuna
immagine salvata nel repo, nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DXhCK2mkuFf/ — carousel di **8 slide** (il bottone "Avanti" scompare
dopo l'ottava; la scheda browser precedente ne contava 1), slide 1..8 lette per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «BALANCED PRICE RANGE» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENT
  - Understanding Balanced Price Range
  - How to Identify BPR
  - High-Probability BPR Conditions
  - Bullish BPR setup
  - Bearish BPR Setup».
- **Slide 3**: «UNDERSTANDING BALANCED PRICE RANGE
  - BPR is the area where a bullish and bearish FVG overlap, forming a balanced zone.
  - It occurs when an IFVG and FVG align in the same price region.»
  (grafico con etichetta **BPR**).
- **Slide 4**: «HOW TO IDENTIFY BPR
  - How to Find a BPR:
  - Locate both bullish and bearish FVGs
  - Highlight the overlapping area between them».
- **Slide 5**: «HIGH PROBABILITY BPR CONDITIONS
  - High-Probability BPR Checklist:
  - Alignment with HTF key levels
  - Liquidity grab at that level
  - Clear market structure shift
  - Targeting opposing liquidity
  - SMT as extra confirmation».
- **Slide 6**: «BULLISH BPR SETUP» — **solo grafico** (nessun testo oltre al titolo): legenda
  **Bearish FVG / Bullish FVG / BPR** e le tre zone sovrapposte, con la risalita successiva.
- **Slide 7**: «BEARISH BPR SETUP» — **solo grafico**: legenda **Bullish FVG / Bearish FVG / BPR**,
  sovrapposizione delle due aree e la discesa successiva.
- **Slide 8 (chiusura)**: «FOLLOW @ICT FOR MORE KNOWLEDGE».

## Regole operative

1. **Definizione**: il BPR è la **zona di sovrapposizione fra un FVG rialzista e uno ribassista** — una
   zona "bilanciata" (balanced) fra domanda e offerta. Lo slide 3 lo esprime in due modi: «a bullish
   and bearish FVG overlap» e «an IFVG and FVG align in the same price region».
2. **Come si trova (procedura in due passi)**: (1) individuare **entrambi** gli FVG, rialzista e
   ribassista; (2) **evidenziare l'area in cui si sovrappongono**. Non è un livello calcolato: è
   un'intersezione.
3. **Il BPR è una PD array** (il caption lo dice «one of the most high-probability PD arrays»), cioè
   una zona di prezzo dove ci si aspetta reazione, non un segnale.
4. **Checklist di alta probabilità (5 voci, cumulative)** — tutte e cinque, non alternative:
   1. **Allineamento con i livelli chiave dell'HTF** (higher timeframe);
   2. **Liquidity grab a quel livello**;
   3. **Clear market structure shift** (cambio di struttura netto);
   4. **Targeting opposing liquidity** (il movimento successivo deve puntare alla liquidità opposta);
   5. **SMT come conferma extra** (divergenza fra strumenti correlati).
5. **Setup rialzista** (slide 6, solo disegno): dopo la sovrapposizione, il BPR funge da zona di
   ripartenza rialzista (nel disegno il prezzo risale dall'area BPR).
6. **Setup ribassista** (slide 7, solo disegno): il rovescio — il BPR è la zona da cui riparte la
   discesa.
7. I due setup sono **grafici**: il post non descrive a parole l'ingresso, lo stop o il target; la
   regola operativa è tutta nella checklist dello slide 5.

## Invalidazioni / cosa scarta

- **Un FVG solo** (rialzista o ribassista, non entrambi): senza sovrapposizione non esiste il BPR.
- **Sovrapposizione senza allineamento ai livelli HTF**: la prima voce della checklist manca → non è
   BPR ad alta probabilità.
- **Nessun liquidity grab al livello**: seconda voce mancante.
- **Nessun cambio di struttura chiaro** (shift poco netto): terza voce mancante.
- **Movimento che non punta alla liquidità opposta**: il modello richiede il «targeting opposing
   liquidity».
- **SMT assente**: il post lo mette come **conferma extra**, quindi è l'unica voce che si può
   eventualmente trascurare (da verificare quanto pesa).
- **BPR già consumato/testato**: non dichiarato dal post, ma conseguenza logica del concetto di zona
   (da misurare).

## Timeframe / sessione

- **Nessun timeframe operativo dichiarato**: l'unico riferimento temporale è **HTF** (i livelli chiave
  del timeframe superiore) all'interno della checklist.
- **Nessuna sessione/killzone** in questo post (a differenza del post sul breaker block, che invece
  la richiede): il BPR è presentato come pattern di prezzo, non legato all'orario. Da testare se
  l'aggiunta del filtro sessione migliori il risultato (non è indicato qui).
- Gli FVG vanno cercati sullo stesso timeframe (o su timeframe allineati), ma il post non lo specifica.

## Cosa misurare / come verificarlo

1. **Il nucleo misurabile è l'intersezione**: dati due FVG (rialzista e ribassista) sullo stesso
   timeframe, calcolare la zona di sovrapposizione. Implementarla è semplice (intervalli di prezzo);
   la parte delicata è definire gli FVG (tre candele, displacement) in modo stabile.
2. **La checklist a 5 voci è un filtro cumulativo**: attivare le voci una alla volta e misurare quante
   idee sopravvivono e con che risultato a ogni livello (0 → 5 voci). Il posto di «SMT» va misurato
   per ultimo perché è dichiarato "extra".
3. **Il peso di ciascuna voce**: quale delle cinque elimina più falsi positivi? Misurabile confrontando
   i tassi di reazione sulla zona.
4. **IFVG vs FVG**: lo slide 3 parla di «IFVG and FVG align». Verificare se la combinazione utile è
   «IFVG+FVG» o indifferentemente «due FVG di segno opposto», come dice invece la definizione.
5. **Zona vs livello**: il BPR è un'area. Misurare se conviene trattarla come area (ingresso dentro)
   oppure ridurla a un livello (estremo, equità, metà) — il post non lo dice.
6. **Reazione alla zona**: quante volte il prezzo, tornando sul BPR, reagisce invece di attraversare
   (è il test del "alta probabilità").

## Collegamento ai moduli / altri studi

- `../bpr-balanced-price-range.md` — **questo post è la fonte di quella nota**: da aggiornare con
  rinvio a questo file, che ne è la prima lettura delle slide (e conferma la definizione
  "sovrapposizione FVG rialzista + ribassista").
- `../fvg-livelli-fill-ce-iofed.md`, `../fvg-setup-bias-premium-discount-m15.md`,
  `../quattro-usi-fvg-e-ifvg.md` — gli FVG e gli IFVG, materia prima del BPR.
- `../mss-valido-quattro-criteri.md`, `../liquidity-imbalance-step-by-step-1min.md` — il «clear market
  structure shift» della checklist.
- `../liquidity-model-stop-losses.md`, `../liquidity-sweep-and-run.md` — il «liquidity grab at that
  level» e il «targeting opposing liquidity».
- `../smt-*` (se presente) — la quinta voce (SMT).
- `../xliquidity-premium-discount.md` — il BPR come PD array: la gerarchia delle zone di prezzo.

## Limiti di questo appunto

- **8 slide, metà grafici**: gli slide 6 e 7 (i due setup) non hanno testo, solo disegni. Nessuna
  regola d'ingresso, stop, target o size è scritta a parole.
- La definizione usa due formulazioni leggermente diverse («bullish and bearish FVG overlap» /
  «IFVG and FVG align»): la differenza è segnalata, non risolta.
- Verifica visiva fatta sugli slide 6 e 7 (per confermare che non contenessero testo) e sullo slide 5;
  gli altri letti con OCR locale e controllati a campione.