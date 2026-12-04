# FVG Failing? Got the fix for you (le 4 cause di un FVG che fallisce)

Appunti originali (parole mie), letti il 4 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), 7 slide, pubblicato
13 febbraio 2026. **Estrazione per scansione immagine** (screenshot di ogni slide + lettura diretta
dell'immagine): nessuna immagine salvata, nessun caption copiato.

Fonte: https://www.instagram.com/p/DUsyeteEoMA/ — slide 1..7 lette per intero il 4 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «FVG'S FAILING? / HERE'S THE FIX» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENTS: No Context / No Liquidity Sweep / Weak CISD /
  How to Avoid Failed FVG Trades?».
- **Slide 3**: «NO CONTEXT. Your FVGs are not aligned with the right context otherwise you get more
  winners than not.» (grafico: FVG dentro zona evidenziata).
- **Slide 4**: «NO LIQUIDITY SWEEP. Price respects FVGS best after clearing liquidity without that
  the price is attracted to liquidity levels.» (grafico: «No Liquidity Sweep»).
- **Slide 5**: «WEAK CISD. If the move that created the FVG didn't break structure with a clear
  intent, the FVG is weak. Strong displacement confirms smart money interest.»
  Due pannelli: «Lack of Displacement» e «Clear Displacement through the swing high».
- **Slide 6**: «HOW TO AVOID FAILED FVG TRADES? Final step to "Enter the trade on FVG, OB"».
  Etichette in alto: `W` `D` `15m` — Bullish / Bearish. Grafico con `1H (FVG)` e `D (FVG)`.
  Due note: «Liquidity Sweep — Wait for Liquidity Grab, let price take out a key high/low before
  your FVG setup»; «Confirm on LTF — Drop down and confirm with structure shifts before entering.»
- **Slide 7 (chiusura)**: «FOLLOW @ICT / FOR MORE KNOWLEDGE».

## Regole operative (i 4 controlli prima di usare un FVG)

1. **Contesto (context)**: l'FVG deve essere allineato al contesto giusto — direzione/posizione del
   mercato. FVG fuori contesto = più perdenti che vincenti.
2. **Sweep di liquidità prima**: il prezzo rispetta meglio gli FVG **dopo** aver pulito la liquidità.
   Se non c'è stato lo sweep, il prezzo resta attratto dai livelli di liquidità e l'FVG non regge.
3. **CISD / displacement forte**: la gamba che crea l'FVG deve rompere la struttura con intenzione
   chiara (displacement). Displacement forte = interesse dello smart money; FVG debole se la rottura
   è fiacca.
4. **Procedura finale di ingresso**: attendere il *liquidity grab* (il prezzo deve togliere un
   massimo/minimo chiave prima del setup), poi **scendere di timeframe e confermare con uno shift di
   struttura** (structure shift) prima di entrare su FVG/OB.

## Invalidazioni / cosa scarta

- FVG creato **senza** sweep di liquidità → prezzo che ci va solo per prendere liquidità, non per
  reagire.
- FVG generato da una gamba **senza displacement** / senza rottura netta della struttura → FVG debole.
- FVG non allineato al contesto (bias) → scartare.
- Ingresso **senza** conferma sul timeframe basso (structure shift) → non entrare.

## Timeframe

- Il grafico della slide 6 marca esplicitamente `W`, `D`, `15m` per il bias (weekly/daily bullish o
  bearish) e gli FVG su `1H` e su `D`: lettura operativa **bias giornaliero (e settimanale), FVG su
  H1/D, conferma in discesa sul basso timeframe** (il `15m` dell'etichetta). Non è dichiarato un
  numero fisso di candele né un orario di sessione.

## Cosa misurare / come verificarlo

- Per ogni FVG toccato registrare 4 flag: `contesto` (bias allineato sì/no), `sweep_pre` (c'è stato
  un liquidity grab del massimo/minimo chiave prima?), `displacement` (la gamba ha rotto la
  struttura?), `conferma_ltf` (structure shift sul timeframe basso prima dell'ingresso?).
- Metrica proposta: tasso di successo dell'FVG con 0/1/2/3/4 flag rispettati, e quanti «fallimenti»
  si spiegano con l'assenza di ognuno dei 4 fattori. Il punto del post è proprio che l'FVG *toccato*
  non basta: vanno le 4 condizioni.

## Collegamento ai moduli / altri studi

- Liquidity sweep/grab: `liquidity-sweep-and-run.md`, `liquidity-hunt-before-bos.md`,
  `tipi-liquidita-trendline.md`.
- CISD / displacement / shift di struttura: `modelli-multi-timeframe-cisd-reversal-entry.md`,
  `mss-valido-quattro-criteri.md`, `order-block-choch-entry-model.md`.
- Bias per timeframe: `timeframe-alignment-tabella-coppie.md`, `liquidity-daily-bias`
  (`liquidity-traps-e-daily-bias.md`), `weekly-profiles-ict.md`.
- FVG: `quattro-usi-fvg-e-ifvg.md`, `fvg-livelli-fill-ce-iofed.md`, `fvg-setup-bias-premium-discount-m15.md`.
- Grasso nel codice: manca oggi una verifica «sweep avvenuto prima del setup» e una «conferma di
  shift su timeframe basso» prima di validare un segnale FVG; sono entrambi dati già disponibili da
  `swing_points()`/`bos_detector()` e dal liquidity-engine.