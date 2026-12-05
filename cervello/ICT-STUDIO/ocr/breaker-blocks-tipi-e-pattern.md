# Studio ICT — Breaker Blocks: tipi e pattern (OCR slide)

Fonte: post Instagram pubblico **@ict**, ID `DTA85FUCmFj`, 2 gennaio 2026.
URL: https://www.instagram.com/p/DTA85FUCmFj/
Metodo: **OCR su screenshot delle slide** (7 slide, carousel completo). Nessuna immagine nel repo.

**Ri-verifica del 5 dicembre 2026**: tutte e 7 le slide rilette una a una dalla griglia del
profilo (avanzando con "Avanti", navigazione diretta bloccata con HTTP 429). Testo
**confermato identico** alla trascrizione. Aggiunte di questa rilettura:

- **Refuso originale slide 6**: "Fair Value **Gab**" (il post scrive *Gab*, non *Gap*) —
  refuso del post, non della trascrizione.
- **Domande/obbiezioni nei commenti** (utili come limite del post):
  - *"How do I distinguish bb mitigation from idm?"* (bio.evanase) — il post non spiega la
    differenza fra **mitigation del breaker** e **inducement**: resta un punto aperto.
  - *"Sounds like supply and demand break and retest"* (its_dru_) — un follower legge il
    breaker come classico break-and-retest di zona domanda/offerta: il post non dice cosa
    distingua il breaker da una qualsiasi continuation.
  - *"Time frame"* (_ayub_20_01) — ennesima richiesta di timeframe, senza risposta.
- 5.064 like al momento della rilettura.

## Testo delle slide (trascrizione)

### Slide 1 — Copertina
"BREAKER BLOCKS" — @ICT.

### Slide 2 — "BREAKER BLOCK TYPES"
"a Breaker Block (BB) is an invalidated Order Block and signals market structure shift from
bullish to bearish or vice versa."
Grafico: order block invalidato (cerchio) → Breaker Block evidenziato con freccia.

### Slide 3 — "BREAKER BLOCK TYPES"
Confronto **BULLISH BREAKER BLOCK** vs **BEARISH BREAKER BLOCK** (due schemi affiancati con
la zona breaker evidenziata su ciascuno).

### Slide 4 — "BULLISH BREAKER BLOCK"
"To spot a bullish Breaker Block look for the following pattern: a low (L), followed by a
high (H), followed by a lower low (LL), followed by a higher high (HH)."
Grafico: Low → High → Lower Low (con "Liquidity Grab") → Higher High; zona breaker sopra.

### Slide 5 — "BEARISH BREAKER BLOCK"
"To spot a bearish Breaker Block look for the following pattern: a high (H), followed by a
low (L), followed by a higher high (HH), followed by a lower low (LL)."
Grafico: High → Low → Higher High (Liquidity Grab) → Higher Low; zona breaker sotto.

### Slide 6 — "HIGH PROBABILITY SETUP"
"The ICT Unicorn is a high-probability trading setup that requires a Fair Value Gap (FVG)
that overlaps a Breaker Block (BB)."
Grafico: bullish breaker block + bullish FVG sovrapposti (zone sovrapposte evidenziate).

### Slide 7 — Finale
"FOLLOW @ICT FOR MORE KNOWLEDGE".

## Regole (dalle slide)
1. **Definizione**: il Breaker Block è un Order Block invalidato; segnala cambio di
   struttura da rialzista a ribassista o viceversa.
2. **Pattern bullish**: L → H → LL → HH (la LL è spesso un liquidity grab).
3. **Pattern bearish**: H → L → HH → LL (la HH è spesso un liquidity grab).
4. **Setup ad alta probabilità**: FVG che si sovrappone al Breaker Block (modello "Unicorn").

## Invalidazioni
- Order Block non invalidato (nessun cambio di struttura) → non è breaker.
- Pattern incompleto (manca la sequenza L-H-LL-HH o H-L-HH-LL) → setup non valido.
- Nessuna sovrapposizione FVG+BB → il setup "Unicorn" non si configura; il breaker da solo
  ha probabilità inferiore.

## Timeframe / sessione
- Non indicati nelle slide. Pattern di struttura applicabile multi-TF; nel repo lo Unicorn
  è studiato su M15/H1. La sovrapposizione va cercata sul TF operativo.

## Cosa misurare
- Frequenza della sequenza L-H-LL-HH (e speculare) e quanta volta il ritorno sulla zona
  breaker produce inversione.
- Tasso di successo dell'ingresso Unicorn (FVG dentro BB) vs ingresso sul breaker generico.
- Distanza tipica del ritest del breaker dopo il cambio di struttura (in ATR).

## Collegamenti moduli esistenti
- `breaker-block-definizione-operativa.md` (definizione operativa del breaker).
- `breaker-block-time-price-killzone.md` (breaker in killzone).
- `quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md` (Unicorn).
- `quattro-usi-fvg-e-ifvg.md` (ruolo del FVG).
- `order-block-breaker-rejection-confronto.md` (OB vs breaker).
- `order-block-choch-entry-model.md` (cambio di struttura come trigger).

## Limiti
- Le slide mostrano schemi stilizzati: la sequenza di high/low va formalizzata su dati
  (swing detection) prima di poterla contare.
- Nessuna indicazione su stop/target nelle slide.