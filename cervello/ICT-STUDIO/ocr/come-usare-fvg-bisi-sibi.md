# Studio ICT — How to use Fair Value Gaps (FVG): BISI/SIBI (OCR slide)

Fonte: post Instagram pubblico **@ict**, ID `DS-kABOkqMO`, 1 gennaio 2026.
URL: https://www.instagram.com/p/DS-kABOkqMO/
Metodo: **OCR su screenshot delle slide** (9 slide, carousel completo). Nessuna immagine nel repo.

**Ri-verifica del 5 dicembre 2026**: tutte e 9 le slide rilette una a una dalla griglia del
profilo (avanzando con "Avanti", navigazione diretta bloccata con HTTP 429). Testo
**confermato identico** alla trascrizione. Aggiunte di questa rilettura:

- **Caption completa**: *"How to use Fair Value Gap"* — *"Follow @ict for real and raw
  trading knowledge"* — hashtag `#ict #icttrading #xauusd #bitcoin` (strumenti nominati:
  **XAUUSD e bitcoin**, coerenti con gli altri post del gruppo).
- **Slide 8, grafico**: l'FVG-PD Array è etichettato esplicitamente **"4H FVG"** — il TF del
  PD Array usato negli esempi è H4 (conferma del riferimento HTF = 4H, oltre al "HTF FVG"
  generico della slide 7).
- **Domanda nei commenti** (f_619_18_25): *"what's the best way for forex trading "instant
  ac" vs "funded ac" .....?"* — il post non risponde; la distinzione fra conto istantaneo e
  conto finanziato è fuori scope dai contenuti.
- 8.033 like al momento della rilettura.

## Testo delle slide (trascrizione)

### Slide 1 — Copertina
"HOW TO USE FAIR VALUE GAPS (FVG)" — @ICT.

### Slide 2 — "HOW TO USE FAIR VALUE GAPS"
"Before we discuss the different ways on how to use a FVG, we will go over the anatomy of
the FVG, what it is, and why it forms.
There are two types of Fair Value Gaps (FVG):
BISI = Buyside Imbalance Sellside Inefficiency
SIBI = Sellside Imbalance Buyside Inefficiency".

### Slide 3 — "A BULLISH FVG IS A BISI."
"A FVG is made up of 3 consecutive candlesticks. In a BISI, it starts with the high of
candle #1 which will be the FVG low and ends with the low of candle #3 which is the FVG High.
A Bullish FVG gets created when the low of candle #3 doesn't overlap the high of candle #1.
This happens when there is a displacement in price from candle #2.
It is called a Buyside Imbalance Sellside Inefficiency (BISI) because during candle number 2
there is only buyside offered to the market so there's a Buyside Imbalance and because
there's no sellside being offered there's a Sellside Inefficiency."
Grafico: candele 1-2-3, zona "BISI" con "FVG High" e "FVG Low".

### Slide 4 — "A BEARISH FVG IS A SIBI."
"A SIBI starts at the low of candle #1 which is the FVG High and ends with the high of
candle #3 which is the FVG Low. A Bearish FVG is created when the high of candle #3 doesn't
overlap the low of candle #1. This happens from the displacement of candle #2.
It is called a Sellside Imbalance Buyside Inefficiency (SIBI) because during candle number 2
there is only sellside offered to the market so there's a Sellside Imbalance and because
there is no buyside being offered there's a Buyside Inefficiency."

### Slide 5 — "NOW THAT YOU UNDERSTAND"
"what a Fair Value Gap is, Let's discuss the 3 different ways on how to use the FVG:
1. Entry Model
2. Draw On Liquidity (DOL)
3. Point of Interest (POI) / PD Array".

### Slide 6 — "1. ENTRY MODEL"
"Use the FVG as an Entry Model but this FVG is only valid if there has been a raid on
liquidity or POI & a market structure shift. You need both a raid + mss before an entry on
the FVG. The FVG is typically created from a raid + displacement when mss occurred. BISI or
SIBI ex:".

### Slide 7 — "2. DRAW ON LIQUIDITY (DOL)"
"Use the FVG as a Draw on Liquidity. Algorithm draws price towards liquidity & imbalances in
the market based on time. HTF FVGs will act as a magnet so price can get rebalanced. BISIs
will be the DOL for short positions & SIBIs will be the DOL for long positions."
Grafico: "FVG (SIBI)" e "FVG (DOL)" come magneti.

### Slide 8 — "3. POI / PD ARRAY"
"Use the FVG as a HTF Point of Interest / PD array where price could potentially reverse if
there is a market structure shift after raiding the FVG. Wait for price to reach the FVG as
a POI / PD Array (raid) then look for a MSS before entering the trade."
Grafico: "4H FVG" come PD Array, con "MSS" dopo il raid.

### Slide 9 — Finale
"FOLLOW @ICT FOR MORE KNOWLEDGE".

## Regole (dalle slide)
1. **Anatomia**: FVG = 3 candele consecutive. BISI: da high di #1 (FVG low) a low di #3
   (FVG high); nasce da displacement in #2 senza overlap low#3/high#1.
   SIBI: da low di #1 (FVG high) a high di #3 (FVG low); displacement in #2 senza overlap.
2. **Uso 1 — Entry Model**: l'FVG è valido solo con **raid su liquidità/POI + MSS**
   (servono entrambi prima di entrare).
3. **Uso 2 — DOL**: l'FVG è un magnete; i BISI sono DOL per short, i SIBI per long.
   Gli FVG su HTF attraggono il prezzo per il riequilibrio.
4. **Uso 3 — POI/PD Array**: l'FVG HTF è il livello dove il prezzo può invertire; si
   attende il raid sull'FVG, poi un MSS, poi l'ingresso.

## Invalidazioni
- FVG "valido" senza raid+MSS: l'entry model non è confermato (da slide 6).
- Dopo il raid sull'FVG-POI senza MSS: nessun ingresso (da slide 8).
- Sovrapposizione low#3/high#1 (o high#3/low#1): il gap non si forma → non c'è FVG.
- Utilizzo del BISI/SIBI invertito (BISI come DOL long invece che short): errore di
   direzionalità.

## Timeframe / sessione
- Non indicati. Le slide distinguono esplicitamente FVG **HTF** (POI/PD Array, magnete) e
  FVG sul TF operativo (entry). Coerenza con il repo: PD Array su H4/Daily, esecuzione M15/H1.

## Cosa misurare
- Frequenza di FVG (BISI/SIBI) per TF e quante volte vengono riempiti (Fill) entro N bar.
- Hit-rate dell'ingresso su FVG quando sono presenti raid + MSS, vs FVG senza raid/MSS.
- Efficacia del BISI come DOL short e del SIBI come DOL long (quanto spesso il prezzo torna
  sull'FVG).
- Tempo medio di raggiungimento di un FVG HTF (il "magnet effect").

## Collegamenti moduli esistenti
- `fvg-livelli-fill-ce-iofed.md` (fill, CE/IOFED).
- `quattro-usi-fvg-e-ifvg.md` (usi dell'FVG).
- `draw-on-liquidity-dol.md` (uso 2).
- `dealing-range-pd-array-matrix.md` (POI/PD Array).
- `mss-valido-quattro-criteri.md` (MSS come conferma).
- `fvg-setup-bias-premium-discount-m15.md` (bias + FVG).
- `fvg-breaker-block-sell-entry.md` (ingresso FVG+breaker).

## Limiti
- Le slide non danno la definizione delle tre candele in termini di swing/algoritmo: la
  detection del displacement va formalizzata prima di contare gli FVG.
- "Inefficiency" vs "imbalance" sono usati in modo interscambiabile nelle slide; nel repo
  vengono distinti (`internal-liquidity-order-block.md`, `liquidity-imbalance-step-by-step-1min.md`).
</li>