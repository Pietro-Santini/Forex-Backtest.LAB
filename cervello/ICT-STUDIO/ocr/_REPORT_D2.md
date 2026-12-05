# Report blocco D2 — 7 post Instagram ICT (lettura slide per screenshot)

Data estrazione: 4-5 dicembre 2026 (sessione subagente)
Fonte: `cervello/ICT-STUDIO/ocr/` (metodo: screenshot + lettura immagine, come richiesto)
Metodo: screenshot di ogni slide del carousel e lettura diretta dell'immagine. Nessuna immagine
salvata nel repo, nessun caption copiato, nessuna stringa cercata nel sorgente.

## Come ho letto le slide (nota tecnica)

- La pagina permalink (`/p/<ID>/?img_index=N`) è stata bloccata da Instagram con **HTTP 429**
  (rate limit) durante la sessione, in modo intermittente.
- Workaround usato e riuscito: la versione **`/embed/captioned/`** dello stesso post, che rende
  le stesse immagini del carousel. Da lì ho estratto le slide e le ho lette con screenshot.
- Nessun contenuto inventato: dove il post conteneva solo l'indice, è scritto "nessuna regola".

## Esito per post

| # | ID | Slide lette | Contenuto | File | Utilità |
|---|---|---|---|---|---|
| 1 | DSSt7Pfkuah | 3 | Copertina "TRADING MODELS" + indice (Unicorn, Silver Bullet, Power of Three, Turtle Soup) + rimando "Liquidity + Imbalance P3" | `DSSt7Pfkuah-best-trading-models.md` | Bassa — solo indice |
| 2 | DSJSMLdkj6A | 2 | Copertina "FAIR VALUE GAP (FVG)" + indice 7 voci (Full fill, CE, IOFED, High probability FVG, High low sweep, FVG+OB, FVG+Breaker) | `DSJSMLdkj6A-fair-value-gap-fvg-indice.md` | Bassa — solo indice |
| 3 | DSAXQ7tkk0W | 2 | Copertina + **regola esplicita**: SSL/BSL liquidity grab, aspettare lo sweep, altrimenti no trade | `DSAXQ7tkk0W-ssl-bsl-liquidity-grab-entry-module.md` | **Alta — regola operativa** |
| 4 | DR4TigNkjkr | 2 | Copertina "AVOID FAKEOUT" + errore: entrare long su BOS casuale, R sproporzionato | `DR4TigNkjkr-come-evitare-il-fakeout-bos-casuale.md` | **Alta — regola negativa** |
| 5 | DRy2WwDkrKh | 2 | Copertina + indice (Displacement, MSS, Liquidity Grab, How to Spot) | `DRy2WwDkrKh-liquidity-grab-vs-mss-indice.md` | Bassa — solo indice |
| 6 | DRrdFdOkoWG | 2 | Copertina + indice (In-valid Setup, Valid Setup, Recommended Setup) | `DRrdFdOkoWG-mss-valido-vs-invalido-indice.md` | Bassa — solo indice |
| 7 | DRmrfYrkoMm | 2 | Copertina + indice (Accumulation, Manipulation, Distribution) | `DRmrfYrkoMm-ict-amd-accumulation-manipulation-distribution-indice.md` | Bassa — solo indice |

## Riassunto numerico

- **Slide lette in totale: 15** (3 + 2 + 2 + 2 + 2 + 2 + 2). Tutte le slide di tutti e 7 i post:
  nessun post è risultato vuoto o illeggibile.
- **Post con contenuto operativo utile: 2** — `DSAXQ7tkk0W` (regola dell'attesa dello sweep) e
  `DR4TigNkjkr` (regola negativa contro il BOS casuale).
- **Post vuoti / solo indice: 5** — DSSt7Pfkuah, DSJSMLdkj6A, DRy2WwDkrKh, DRrdFdOkoWG,
  DRmrfYrkoMm (copertina + table of contents + rimando, nessuna regola).
- **Post non disponibili: 0.**

## Pattern osservato (utile per le prossime missioni)

Questa pagina (@ict) ha due formati ricorrenti:
1. **Copertina + indice + rimando** (5 post su 7 di questo blocco): nessuna metrica estraibile,
   solo conferma dei nomi dei modelli.
2. **Copertina + una regola** (2 post su 7): è il formato che produce contenuto misurabile.

Per i prossimi blocchi conviene quindi cercare i post con caption brevi e diretti
("Must Learn", "How to avoid...") piuttosto che quelli con "Table of content".

## File creati

Tutti in `cervello/ICT-STUDIO/ocr/`:
- `DSSt7Pfkuah-best-trading-models.md`
- `DSJSMLdkj6A-fair-value-gap-fvg-indice.md`
- `DSAXQ7tkk0W-ssl-bsl-liquidity-grab-entry-module.md`
- `DR4TigNkjkr-come-evitare-il-fakeout-bos-casuale.md`
- `DRy2WwDkrKh-liquidity-grab-vs-mss-indice.md`
- `DRrdFdOkoWG-mss-valido-vs-invalido-indice.md`
- `DRmrfYrkoMm-ict-amd-accumulation-manipulation-distribution-indice.md`
- `_REPORT_D2.md` (questo file)

Non ho modificato `INDICE-COMPLETO-GRIGLIA.md`.

## Azioni consigliate (per il proprietario)

1. I due post utili definiscono un filtro unico e già misurabile: **ingresso ammesso solo dopo lo
   sweep del BSL/SSL, con FVG e displacement**. È il filtro da implementare e testare per primo.
2. `DRrdFdOkoWG` è la conferma che `mss-valido-quattro-criteri.md` merita di essere verificato e
   completato (il post promette valido/non valido/raccomandato).
3. `DRmrfYrkoMm` e `DRy2WwDkrKh` rimandano a `sessioni-amd-market-bias.md`,
   `amd-crt-tre-fasi.md` e `mss-valido-quattro-criteri.md`: sono i file da controllare.