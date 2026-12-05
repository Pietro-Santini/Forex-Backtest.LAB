# Studio ICT — London Open Model (OCR slide)

Fonte: post Instagram pubblico **@ict**, ID `DSh3iiNkpXh`, 21 dicembre 2025.
URL: https://www.instagram.com/p/DSh3iiNkpXh/
Metodo: **OCR su screenshot delle slide** (6 slide, carousel completo). Nessuna immagine nel repo.

**Ri-verifica del 5 dicembre 2026**: tutte e 6 le slide rilette una a una dalla griglia del
profilo (avanzando con "Avanti", navigazione diretta bloccata con HTTP 429). Testo
**confermato identico** alla trascrizione. Aggiunte di questa rilettura:

- **Caption completa**: *"London Open Model"* — *"Follow @ict for real trading knowledge"* —
  hashtag `#ict #trading #icttrading #xauusd #bitcoin`.
- **Domande nei commenti** (limiti del post che restano aperti):
  - *"for which time frame"* (piyush_warke) e *"TF"* (harishjoshi1804) — richiesta di
    timeframe, mai chiarita: il modello è presentato senza TF di esecuzione.
  - *"It's working in ny session too ?"* (cueva_cam) — domanda se il modello valga anche in
    sessione NY; le slide parlano solo della killzone di Londra. Da verificare in
    laboratorio (è un test naturale: rieseguire il modello su NY open).
- **Osservazione confermata**: anche nel setup **bearish** il target è la *"next Buy Side
  Liquidity 2RR"* (slide 3): il target non segue la direzione del setup, ma è il liquidity
  pool opposto più vicino — coerente con la logica "il prezzo cerca liquidità", ma va
  esplicitato nella regola.
- 11.100 like al momento della rilettura.

## Testo delle slide (trascrizione)

### Slide 1 — Copertina
"LONDON OPEN MODEL" — @ICT.

### Slide 2 — "LONDON OPEN BULLISH SETUP"
- Asia consolidation
- Stop hunt
- Buy below daily opening price
- Market Structure Shift
- SMT
- Targeting next Buy Side Liquidity 2RR
Grafico:Buy Side Liquidity sopra, Sell Side Liquidity con "SMT" sotto, zona "FVG"/"Breaker".

### Slide 3 — "LONDON OPEN BEARISH SETUP"
- Asia consolidation
- Stop hunt
- Sell above daily opening price
- Market Structure Shift / CISD
- SMT
- Targeting next Buy Side Liquidity 2RR
Grafico: Buy Side Liquidity con "SMT", "FVG"/"Breaker", Sell Side Liquidity sotto.

### Slide 4 — "CHART EXAMPLE" — Bullish Setup Example in London open killzone
Finestra **02:00 – 05:00 EST**. Grafico con "FVG", "Breaker", "SMT", "London Open 02:00-05:00".

### Slide 5 — "CHART EXAMPLE" — Bearish Setup Example in London open killzone
Stessa finestra 02:00 – 05:00 EST, con "SMT", "FVG", "Breaker".

### Slide 6 — Finale
"FOLLOW @ICT FOR MORE KNOWLEDGE".

## Regole (dalle slide)
1. **Contesto**: range asiatico in consolidamento (Asia consolidation).
2. **Trigger**: stop hunt nella killzone di Londra (02:00–05:00 EST).
3. **Direzione bullish**: comprare **sotto il prezzo di apertura daily** (buy below daily
   opening price) dopo MSS. Direzione bearish: vendere **sopra** l'apertura daily
   (sell above daily opening price).
4. **Conferme**: Market Structure Shift (MSS) / CISD, SMT (divergenza tra strumenti
   correlati), ingresso su FVG/Breaker.
5. **Target**: prossima liquidità buy side, rapporto 2R ("2RR").

## Invalidazioni
- Range asiatico non in consolidamento (trend già in corso): il contesto cade.
- Nessuno stop hunt nella killzone: setup mancante.
- Ingresso sopra/sotto l'apertura daily nel verso sbagliato (long sopra l'apertura, short
  sotto): viola la regola delle slide.
- MSS/SMT non confermati → nessun ingresso; senza target di liquidità 2RR, R:R non garantito.

## Timeframe / sessione
- Killzone London Open: **02:00 – 05:00 EST** (dalle slide 4-5); attenzione al fuso: nel
  repo le killzone sono annotate in orario locale/sessione.
- Riferimento daily (apertura) + esecuzione intraday (grafici M15/M5 negli esempi).

## Cosa misurare
- Frequenza di stop hunt + MSS nella killzone London Open con range asiatico contratto.
- Percentuale di raggiungimento del target buy-side liquidity con 2R vs stop colpito.
- Contributo del filtro SMT: quanti setup hanno conferma SMT e se cambia la percentuale.
- Quanto conta il filtro "sotto/sopra apertura daily" (buy below / sell above daily open).

## Collegamenti moduli esistenti
- `london-open-model-killzone.md` (stesso modello).
- `killzones-orari-operativi.md` (finestre orarie).
- `sessioni-amd-market-bias.md` (sessione asiatica come consolidamento).
- `mss-valido-quattro-criteri.md` (MSS come conferma).
- `modelli-multi-timeframe-cisd-reversal-entry.md` (CISD).
- `smt-divergence-a-plus-setup.md` (SMT).
- `mappa-liquidita-pdh-pdl-sessioni.md` (liquidità di riferimento).
- `entry-module-must-learn.md` (FVG/Breaker come modulo d'ingresso).

## Limiti
- "2RR" è lasciato ambiguo nelle slide (2R risk-reward): da verificare se intende 2R fisso.
- Le slide non specificano il TF dell'apertura daily in uso (NY midnight vs altro).