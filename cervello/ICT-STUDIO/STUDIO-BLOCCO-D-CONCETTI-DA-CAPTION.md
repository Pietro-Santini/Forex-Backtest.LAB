# Studio — Blocco D: concetti dichiarati dalle caption (da verificare con OCR)

Fonte: raccolta browser del 2026-12-04 sui 21 post del Blocco D (vedi `_BROWSER_BLOCCO_D.md`).
Stato: **bozza onesta**. Questo file NON inventa il contenuto delle slide: registra solo ciò che è dichiarato nelle caption/DOM e cosa serve estrarre.

## Perché questo file esiste
Le slide dei post sono grafiche (alt generico, nessun testo leggibile nel DOM). Quindi le definizioni/regole operative non sono state estratte. Qui fissiamo le domande da chiudere quando si farà OCR.

## Concetti / temi da approfondire (con fonte post)

1. **Liquidity Sweep vs Liquidity Run** (DTFp6f8koTS, 2026-01-04, 5 slide)
   - Da chiarire via OCR: differenza operativa, trigger, cosa invalida lo sweep vs run, esempi grafici.

2. **ICT Weekly Profiles** (DTDF6dVEui2, 2026-01-03, 10 slide)
   - Da chiarire: quali profili settimanali, condizioni, relazione con OHLC settimanale.

3. **Breaker Blocks** (DTA85FUCmFj, 2026-01-02, 7 slide)
   - Da chiarire: definizione, formazione, differenza vs order block/mitigation block, entry/invalidation.

4. **Fair Value Gap (FVG) — uso** (DS-kABOkqMO 2026-01-01, 9 slide; DSJSMLdkj6A 2025-12-12, 10 slide)
   - Da chiarire: regole di utilizzo, timeframe, conferme, quando evitare. Nota: due post sullo stesso tema (uno "how to use", uno "FVG").

5. **London Open Model** (DSh3iiNkpXh, 2025-12-21, 6 slide)
   - Da chiarire: finestra oraria, sequenza, condizioni di validità.

6. **ICT Acronyms (100+)** (DSZ2uB0kmvo, 2025-12-18, 8 slide)
   - Da chiarire: lista acronimi e significati (OCR necessario; utile per glossario).

7. **Best Trading Models** (DSSt7Pfkuah, 2025-12-15, 7 slide)
   - Da chiarire: quali modelli elencati e criteri di selezione.

8. **Entry module** (DSAXQ7tkk0W, 2025-12-08, 8 slide)
   - Da chiarire: quale modulo di entrata, regole step-by-step.

9. **How to avoid a fakeout** (DR4TigNkjkr, 2025-12-05, 10 slide)
   - Da chiarire: criteri per distinguere fakeout da movimento valido.

10. **Liquidity Grab vs Market Structure Shift (MSS)** (DRy2WwDkrKh, 2025-12-03, 10 slide)
11. **Valid vs Invalid MSS** (DRrdFdOkoWG, 2025-11-30, 7 slide)
    - Da chiarire: criteri di validità MSS, conferme, cosa rende un MSS invalido.

12. **AMD model (Accumulation/Manipulation/Distribution)** (DRmrfYrkoMm, 2025-11-28, 6 slide)
    - Da chiarire: struttura AMD, segnali per fase, legame con sessioni/liquidity.

13. **5 ICT Setup for life** (DRej-XpkoHn, 2025-11-25, 11 slide)
    - Da chiarire: quali 5 setup e regole minime per ciascuno.

14. **ICT Unicorn model** (DRZc7ghEs99, 2025-11-23, 8 slide)
    - Da chiarire: definizione unicorn (combinazione breaker/FVG?), condizioni. Nota commenti: possibile errore colori candele in una slide (da verificare visivamente).

15. **Internal Liquidity imbalance** (DRUqWYKkjMZ, 2025-11-21, 11 slide)
16. **Internal Liquidity Orderblock** (DQ2gi9-kgOG, 2025-11-09, 8 slide)
    - Da chiarire: differenza tra "internal liquidity imbalance" e "internal liquidity orderblock"; relazione con liquidity interna/esterna.

17. **ICT Sessions base models** (DRO85VEjDKT, 2025-11-19, 6 slide)
    - Da chiarire: quali modelli base per sessione (Asia/Londra/NY?).

18. **Orderblock (OB)** (DRHE30BEm8Z, 2025-11-16, 8 slide)
    - Da chiarire: definizione/validazione OB. Nota commenti: utenti segnalano possibile errore slide 6/8 (da verificare).

19. **Must Know ICT Concepts (lista)** (DQ_LtPwjGGj, 2025-11-13, 9 slide)
    - Dichiarati in caption: Liquidity, Imbalance, Displacement, Market Structure Shift (MSS), Order Block (OB), Premium and Discount (PD ARRAY). Utile come mappa di copertura.

## Prossimo passo (non eseguito)
- Eseguire OCR sulle slide originali dei post elencati e trasformare ogni voce in studio con: definizione, regola operativa, invalidazione, esempio, fonte slide.
- Non copiare testo/caption intere; estrarre solo regole verificabili.
