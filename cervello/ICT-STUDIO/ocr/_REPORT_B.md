# Report blocco B — estrazione OCR da screenshot (metodo immagine)

- **Subagent:** blocco B
- **Repo:** C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB
- **Metodo:** apertura post in tab browse, screenshot della slide (clip sul riquadro carousel), lettura dell'immagine, avanzamento col bottone "Avanti" fino a fine carousel.
- **File per post:** `cervello/ICT-STUDIO/ocr/<id-slug>.md`
- **Data inizio:** 4 dic 2026 — **aggiornato:** 5 dic 2026
- **Stato:** IN CORSO — post 1 e 2 completati, dal post 3 in poi bloccato da HTTP 429 di Instagram (rate limit sui permalink /p/).

## Riepilogo

| # | ID post | slug file | slide lette | esito |
|---|---------|-----------|-------------|-------|
| 1 | DWoYrqjEtR- | DWoYrqjEtR-spotting-fake-reversal-propulsion-block.md | 9/9 | ✅ testo completo |
| 2 | DWlz6lSElMp | DWlz6lSElMp-turtle-soup-liquidity-sweep.md | 10/10 | ✅ testo completo |
| 3 | DWjPEOgEsMu | — | 0 | ⛔ 429 Instagram |
| 4 | DWgqUT3ElMi | — | 0 | ⛔ 429 Instagram |
| 5-20 | DWWaIc8ksw8, DWTyUPQknJe, DWRNdIxEoGB, DWOpS6UErsP, DWBwz12klzt, DV_L7sNiofI, DVyT6dXkgdW, DVvvMv-Eu1f, DVtKZiJkkKN, DVqnS99EmrR, DVi3KgUknAb, DVgSZn1Ev0y, DVQ2K62Eg_A, DVOJ9pUkseC, DU8PO_UElU8, DU5qdiPkmh4 | — | 0 | ⏳ da estrarre |

## Post con testo

1. **DWoYrqjEtR-** — "Spotting Fake Reversal" (2 apr, ~1501 like). 9 slide: cover, TOC, Understanding Pullback and Reversal, Trap Trading Explained, Propulsion Block with Displacement (×3 varianti), Propulsion Block Breakdown, CTA. Tema: pullback ≠ reversal, propulsion block, displacement, FVG, trap.
2. **DWlz6lSElMp** — "How to Trade Turtle Soup" (1 apr, ~2029 like). 10 slide: cover, TOC (7 voci), origine nome (libro "The Complete TurtleTrader" di M. W. Covel), Liquidity Run, Liquidity Sweep, LLOD, Order Flow Liquidity Sweeps, PCH/PCL, Candle Science Sweep, CTA. Tema: turtle soup = liquidity sweep, LLOD, PCH/PCL, respect candle.

## Post vuoti

- Nessun post vuoto tra quelli completati (post 1 e 2: tutte le slide contenevano testo/grafici; nessuna icona rotta).
- Nota tecnica: sul post 2 l'ultima slide inizialmente non caricava l'immagine (naturalWidth 0): risolta forzando il reload dell'src; tutte le slide sono state poi lette.

## Problema in corso: HTTP 429

- Dal post 3 (DWjPEOgEsMu) in poi Instagram restituisce HTTP 429 sui permalink `/p/<id>/` (homepage `instagram.com` risponde 200, quindi il canale browse funziona).
- Attese effettuate: 75s, 180s, 300s (10 min totali cumulativi) + visita homepage — il 429 persiste sui /p/.
- Comportamento adottato: attese progressive; appena i /p/ tornano accessibili si prosegue con pause lunghe tra un post e l'altro per non ritornare in limitazione.

## Metodo verificato (per riprendere)

1. Navigare su `https://www.instagram.com/p/<ID>/` (senza `img_index`: non ha effetto sullo slide mostrata).
2. Attendere il caricamento del carousel (eval: almeno una `div._aagv img` con height ≥ 550 e `complete`).
3. Calcolare dinamicamente il clip sull'immagine ATTIVA (quella col centro-x più vicino al centro viewport, height ≥ 550): il layout del modale si sposta tra un post e l'altro (x=474 → x=110/560 nelle prove).
4. Screenshot con `clip` e lettura immagine.
5. Click sul bottone `button[aria-label="Avanti"]` per avanzare; attendere ~1.1s; se `naturalWidth = 0` forzare `src` reload; ricatturare.
6. Fine carousel quando scompare il bottone "Avanti" (count 0).

## Note importanti sul metodo

- `?img_index=N` NON cambia slide: si deve usare il bottone "Avanti".
- Lo zoom CSS su `documentElement` NON ingrandisce il rendering fisico: inutile.
- Il bounding rect funziona solo a zoom neutro (dopo un reset è attendibile; con zoom CSS 1.5 era virtuale e sbagliato).
- Il clip sul viewport cattura i pixel fisici: allineare il clip al rect DOM dinamicamente, MAI usare coordinate fisse tra post diversi.

---
_Estratto il 4-5 dic 2026 da subagent OCR (blocco B, metodo screenshot+lettura immagine)._