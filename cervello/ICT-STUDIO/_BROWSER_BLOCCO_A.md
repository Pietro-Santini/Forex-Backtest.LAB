# Blocco A — raccolta browser (Instagram @ict)

- Data raccolta: 2026-12-04 (sessione browser OpenCode, tab Instagram loggato)
- Metodo: navigazione diretta su ogni post, conferma URL, estrazione caption/time/alt DOM, scorrimento slide con `ArrowRight` finché l'URL restava sullo stesso post.
- Limite: il testo dei contenuti è quasi sempre dentro le immagini; gli `alt` Instagram sono generici. **Per le slide con solo alt generico serve OCR/screenshot manuale per estrarre regole operative.** Nessuna immagine salvata.

## Tabella post

| # | ID | URL | Data/ora (ISO) | Titolo/caption (riformulata dal DOM) | Slide | Note contenuto (DOM/alt) |
|---|---|---|---|---|---:|---|
| 1 | DgiB69CkgXe | https://www.instagram.com/p/DgiB69CkgXe/ | 2026-12-04T15:30:06Z (4 dic 2026) | "The Trading Model for 2027" (nuovo modello/guida di trading per il 2027) | 6 | Alt generici (poster/spada/rivista/testo; grafico rivista/poster; B/N poster/rivista; poster/testo). Testo solo in immagine, OCR necessario. |
| 2 | DgfPZpoko3D | https://www.instagram.com/p/DgfPZpoko3D/ | 2026-12-03T13:30:04Z (3 dic 2026) | "ICT One of the best entry module - Must Learn" (modulo di entry ritenuto fondamentale) | 2 | Alt generici (poster/spada/notte/testo; poster/testo). Tema vicino a `entry-module-must-learn.md`. Testo solo in immagine, OCR necessario. |
| 3 | Da2xhMpimp7 | https://www.instagram.com/p/Da2xhMpimp7/ | 2026-07-16T13:42:42Z (16 lug 2026) | "The cheat code you would need!" (riassunto/cheat code operativo) | 1 | Alt solo "Photo by Inner Circle Trader on July 16, 2026". Testo solo in immagine, OCR necessario. |
| 4 | Da0LWjQCsM1 | https://www.instagram.com/p/Da0LWjQCsM1/ | 2026-07-15T13:30:05Z (15 lug 2026) | "D1 Bullish CRT Entry Model" (modello di entry CRT rialzista su D1) | 1 | Alt generico data-only. Concetto CRT presente in repo ma variante "D1 Bullish CRT Entry Model" da verificare. Testo solo in immagine, OCR necessario. |
| 5 | DaxqpdtimWz | https://www.instagram.com/p/DaxqpdtimWz/ | 2026-07-14T14:06:27Z (14 lug 2026) | "One Setup that forms Everyday" (setup che si forma quotidianamente) | 1 | Alt generico data-only. Testo solo in immagine, OCR necessario. |
| 6 | DXo3c-NEmgM | https://www.instagram.com/p/DXo3c-NEmgM/ | 2026-04-27T14:30:59Z (27 apr 2026) | "ICT The Best Reversal Patterns" (pattern di reversal preferiti) | 1 | Alt generico data-only. Testo solo in immagine, OCR necessario. |
| 7 | DXhCK2mkuFf | https://www.instagram.com/p/DXhCK2mkuFf/ | 2026-04-24T13:30:11Z (24 apr 2026) | "ICT BPR stands as one of the most high-probability PD arrays" (BPR come PD array ad alta probabilità) | 1 | Alt generico data-only. Tema già coperto da `bpr-balanced-price-range.md`. Testo solo in immagine, OCR necessario. |
| 8 | DXedWG_EvOo | https://www.instagram.com/p/DXedWG_EvOo/ | 2026-04-23T13:30:16Z (23 apr 2026) | "ICT Mastering swing points is a game changer" (importanza dei swing point) | 1 | Alt generico data-only. Possibile concetto non isolato in file dedicato; contenuto non estraibile dal DOM. Testo solo in immagine, OCR necessario. |
| 9 | DXb-uYtErv3 | https://www.instagram.com/p/DXb-uYtErv3/ | 2026-04-22T14:24:23Z (22 apr 2026) | "ICT Try this advanced Order Block method on XAUUSD" (metodo OB avanzato applicato a XAUUSD) | 1 | Alt generico data-only. Tema OB già presente in vari file. Testo solo in immagine, OCR necessario. |
| 10 | DXZT0LlEp_E | https://www.instagram.com/p/DXZT0LlEp_E/ | 2026-04-21T13:30:04Z (21 apr 2026) | "ICT Suspension Block (Bullish Setup)" (Suspension Block, setup rialzista) | 1 | Alt generico data-only. **Nome concetto non presente nei file esistenti** (vedi nota). Testo solo in immagine, OCR necessario. |
| 11 | DXWu8FkkphS | https://www.instagram.com/p/DXWu8FkkphS/ | 2026-04-20T13:30:10Z (20 apr 2026) | "ICT Venom Model" (modello "Venom") | 1 | Alt generico data-only. **Nome concetto non presente nei file esistenti** (vedi nota). Testo solo in immagine, OCR necessario. |
| 12 | DXPAiMnEjLn | https://www.instagram.com/p/DXPAiMnEjLn/ | 2026-04-17T13:30:14Z (17 apr 2026) | "Core ICT Trading Models" (panoramica modelli core ICT) | 1 | Alt generico data-only. Probabile elenco/riassunto. Testo solo in immagine, OCR necessario. |
| 13 | DXMb2Kfkgjp | https://www.instagram.com/p/DXMb2Kfkgjp/ | 2026-04-16T13:30:09Z (16 apr 2026) | "ICT Breaker Blocks Simple yet Powerful" (breaker block) | 1 | Alt generico data-only. Tema già coperto (`breaker-block-*.md`). Testo solo in immagine, OCR necessario. |
| 14 | DXJ29YXEoOM | https://www.instagram.com/p/DXJ29YXEoOM/ | 2026-04-15T13:30:07Z (15 apr 2026) | "ICT 4H Liquidity Sweep + 5M Structure Shift High-Probability Setup, Targeting 4H High" (sweep liquidità 4H + shift struttura 5M, target 4H high) | 1 | Alt generico data-only. Setup specifico multi-TF (4H/5M) potenzialmente non descritto come singolo modello file. Testo solo in immagine, OCR necessario. |
| 15 | DXHSLUxkpio | https://www.instagram.com/p/DXHSLUxkpio/ | 2026-04-14T13:30:08Z (14 apr 2026) | "ICT Asia Liquidity Sweep" (sweep liquidità Asia) | 1 | Alt generico data-only. Tema vicino a `asian-range-strategy.md` / `liquidity-gerarchia-timeframe-e-sessione-asiatica.md`. Testo solo in immagine, OCR necessario. |
| 16 | DXEtcYREhy9 | https://www.instagram.com/p/DXEtcYREhy9/ | 2026-04-13T13:30:11Z (13 apr 2026) | "ICT Understanding Power of 3 (PO3)" (Power of 3) | 1 | Alt generico data-only. **Nome concetto non presente nei file esistenti** (vedi nota). Testo solo in immagine, OCR necessario. |
| 17 | DW8_DEoEgLq | https://www.instagram.com/p/DW8_DEoEgLq/ | 2026-04-10T13:30:11Z (10 apr 2026) | "ICT How to avoid Fakeout Like a Pro" (evitare fakeout) | 1 | Alt generico data-only. Tema vicino a `fakeout-candle-body-close.md` / `fake-reversals-liquidity-trap-conferme.md`. Testo solo in immagine, OCR necessario. |
| 18 | DW6aM1Lkm-h | https://www.instagram.com/p/DW6aM1Lkm-h/ | 2026-04-09T13:30:06Z (9 apr 2026) | "ICT Master ICT Liquidity Like a Pro" (liquidità) | 1 | Alt generico data-only. Tema generico liquidità, già ampiamente coperto. Testo solo in immagine, OCR necessario. |
| 19 | DW31bMNEvE- | https://www.instagram.com/p/DW31bMNEvE-/ | 2026-04-08T13:30:07Z (8 apr 2026) | "ICT Setups that forms everyday" (setup giornalieri) | 1 | Alt generico data-only. Testo solo in immagine, OCR necessario. |
| 20 | DW1QoYOkrRT | https://www.instagram.com/p/DW1QoYOkrRT/ | 2026-04-07T13:30:17Z (7 apr 2026) | "ICT Understanding Pips" (pips, concetto base) | 1 | Alt generico data-only. Contenuto base (non modello ICT specifico). Testo solo in immagine, OCR necessario. |
| 21 | DWyr4M4knqK | https://www.instagram.com/p/DWyr4M4knqK/ | 2026-04-06T13:30:20Z (6 apr 2026) | "How to find the best orderblock" (selezione order block) | 1 | Alt generico data-only. Tema OB già presente. Testo solo in immagine, OCR necessario. |
| 22 | DWq9Z_Lkj8u | https://www.instagram.com/p/DWq9Z_Lkj8u/ | 2026-04-03T13:30:17Z (3 apr 2026) | "5 Secrets to trade Gold (XAU/USD) like a PRO" (5 consigli per XAUUSD) | 1 | Alt generico data-only. Lista/consigli, contenuto non estraibile dal DOM. Testo solo in immagine, OCR necessario. |

## Post nuovi (richiesti esplicitamente)
- `DgiB69CkgXe` — "The Trading Model for 2027" (2026-12-04, 6 slide, testo in immagine).
- `DgfPZpoko3D` — "ICT One of the best entry module - Must Learn" (2026-12-03, 2 slide, testo in immagine).

## Concetti potenzialmente nuovi / da confermare (rispetto ai file già presenti)
- **Suspension Block (Bullish Setup)** — `DXZT0LlEp_E`: nome non trovato tra i file esistenti. Regole operative non leggibili dal DOM (immagine). Nota parziale creata.
- **Venom Model** — `DXWu8FkkphS`: nome non trovato tra i file esistenti. Regole non leggibili dal DOM. Nota parziale creata.
- **Power of 3 (PO3)** — `DXEtcYREhy9`: nome non trovato tra i file esistenti. Regole non leggibili dal DOM. Nota parziale creata.
- **The Trading Model for 2027** — `DgiB69CkgXe`: post recente, titolo non mappato a file esistente. Regole non leggibili dal DOM. Nota parziale creata.
- **D1 Bullish CRT Entry Model** — `Da0LWjQCsM1`: CRT esiste già, ma questa variante D1 "entry model" andrebbe confrontata con i file CRT esistenti tramite OCR.
- **4H Liquidity Sweep + 5M Structure Shift (target 4H High)** — `DXJ29YXEoOM`: combinazione TF specifica; utile confronto con file liquidity/MSS esistenti dopo OCR.
- **Swing points** — `DXedWG_EvOo`: tema possibile ma regole non estraibili dal DOM.

## Limitazioni / cosa manca
- Nessun testo delle slide estratto (Instagram espone solo alt generici). Per ottenere regole reali serve OCR delle immagini di ogni slide.
- Nessuna immagine scaricata (come richiesto).
- Caption completa non copiata: riportata solo riformulazione breve del titolo/tema visibile nel DOM.
- I commenti non sono stati riportati (solo alcuni frammenti visibili incidentalmente; nessun valore operativo).
- `INDICE-COMPLETO-GRIGLIA.md` non modificato.
