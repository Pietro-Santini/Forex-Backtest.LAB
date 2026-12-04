# Finding the BEST Order Blocks in 3 Steps (order block: 3 criteri di selezione)

Appunti originali (parole mie), letti il 4 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), 6 slide, pubblicato
17 febbraio 2026. **Estrazione per scansione immagine** (screenshot di ogni slide + lettura diretta
dell'immagine): nessuna immagine salvata, nessun caption copiato, nessuna stringa cercata nel
sorgente.

Fonte: https://www.instagram.com/p/DU3FqroEuwF/ — slide 1..6 lette per intero il 4 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «FINDING BEST ORDER BLOCKS / IN 3 STEPS» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENTS
  - Step 1: The Orderblock must be coming from previous PD Array
  - Step 2: The Orderblock leaves behind a Fair Value Gap (FVG)
  - Step 3: There is no higher timeframe Fair Value Gap below/above the Orderblock».
- **Slide 3**: «STEP 1: The Orderblock must be coming from previous PD Array.
  Instead of trading any Orderblock you see on the lower timeframe, look at previous PD Arrays like
  FVGs and trade the Orderblocks that form off of those FVGs.» (grafico: discesa, FVG evidenziato,
  ripartenza dai minimi).
- **Slide 4**: «STEP 2: The Orderblock leaves behind a Fair Value Gap (FVG).
  When an Orderblock leaves behind an FVG once it is created there is a higher chance of the
  Orderblock holding. Looking out for this can help you determine higher probability OBs to trade off
  of.» (grafico: OB rialzista con FVG centrale marcata).
- **Slide 5**: «STEP 3: There is no higher timeframe Fair Value Gap below/above the Orderblock.
  The last step to determining a high probability Orderblock is making sure that there is no FVG
  below/above the Orderblock on a higher timeframe (any timeframe above the timeframe the OB is
  on).» (grafico: «No HTF FVG»).
- **Slide 6 (chiusura)**: «FOLLOW @ICT / FOR MORE KNOWLEDGE».

## Regole operative (i 3 filtri, in ordine)

1. **L'OB deve nascere da una PD Array precedente** (es. un FVG che il mercato ha già lasciato
   aperto). Non si prende qualsiasi Orderblock che compare sul lower timeframe: si prendono solo
   quelli che si formano *a partire da* quella PD array (nel grafico: il ritorno dentro il FVG che
   poi genera l'OB).
2. **L'OB deve lasciarsi dietro un FVG.** Creazione dell'OB + FVG residuo = maggiore probabilità che
   l'OB regga («holding»).
3. **Sull'ordine superiore non deve esserci un FVG sopra/sotto l'OB** (nessun timeframe superiore a
   quello dell'OB). Se esiste, l'OB è penalizzato: c'è un vuoto non riempito che attrae il prezzo.

I tre filtri sono **cumulativi**: l'OB valido è quello che passa tutte e tre le verifiche.

## Invalidazioni / cosa scarta

- OB sul lower timeframe **non** agganciato a una PD array precedente (FVG, OB vecchio,
  premium/discount array) → fuori.
- OB che **non** produce FVG nella sua gamba di creazione → probabilità più bassa.
- OB con un **FVG del timeframe superiore** ancora aperto sopra (in short) o sotto (in long) →
  invalidato come target ad alta probabilità: quel vuoto è prima attrazione.
- Nota: il post non parla di stop loss, di dimensioni, di killzone né di [settore]: qui si parla solo
  di **selezione** dell'OB, non di esecuzione.

## Timeframe

- Il lavoro si fa sul **lower timeframe**, ma il filtro 3 si verifica su **un timeframe superiore
  qualsiasi** («any timeframe above the timeframe the OB is on»): il post non nomina una coppia fissa
  (nessun M15/H1 dichiarato). Resta quindi da fissare in laboratorio la coppia operativa.

## Cosa misurare / come verificarlo

- Per ogni OB rilevato: (a) esiste una PD array precedente sovrapposta alla gamba di creazione?
  (b) la gamba di creazione lascia un FVG? (c) esiste un FVG aperto sul timeframe superiore sopra o
  sotto l'OB?
- Metrica proposta: quanti OB su 100 superano i 3 filtri, e quanto spesso il prezzo torna a testare
  l'OB filtrato (tocco riuscito) rispetto agli OB non filtrati. Misurare separatamente il contributo
  di ciascun filtro (togli un filtro alla volta) per capire quali servono davvero.

## Collegamento ai moduli / altri studi

- PD array e FVG: `dealing-range-pd-array-matrix.md`, `quattro-usi-fvg-e-ifvg.md`,
  `fvg-livelli-fill-ce-iofed.md`.
- Distinzione OB/breaker/mitigation: `order-block-breaker-rejection-confronto.md`,
  `mitigation-block.md`, `hidden-order-block-due-fvg.md`.
- Bias premium/discount come contesto: `liquidity-premium-discount.md`, `fvg-setup-bias-premium-discount-m15.md`.
- Allineamento multi-timeframe: `timeframe-alignment-tabella-coppie.md`, `power-of-timeframe-flow.md`.
- Grasso nel codice: oggi `order_block_detector()` produce l'OB senza alcuno dei 3 filtri; un
  filtro «PD-array di partenza» e un «FVG residuo» sono entrambi derivabili da
  `fvg_detector()` + zona OB, mentre il controllo multi-timeframe richiede un FVG detector girato
  anche sul candle superiore.