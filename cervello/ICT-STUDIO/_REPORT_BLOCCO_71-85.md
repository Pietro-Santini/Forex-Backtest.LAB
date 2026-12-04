# Report blocco #71-#85 — ICT Studio

Data: 2026-12-04 (estrazione da subagente)
Fonte: fetch testuale via `https://r.jina.ai/http://www.instagram.com/p/<ID>/`
Vincoli rispettati: nessuna caption/immagine copiata; solo appunti originali riformulati. Nessuna modifica a `INDICE-COMPLETO-GRIGLIA.md`. Nessun codice Python/app toccato.

## Limite generale
I post Instagram sono caroselli/video: il fetch testuale espone titolo/caption e commenti, **non** il contenuto delle slide/immagini. Dove il concetto non è deducibile in modo sicuro dal solo testo, lo stato è segnato come GENERICO/PARZIALE e non è stato inventato contenuto.

## Tabella

| ID | Stato | File | Nota |
|---|---|---|---|
| DW6aM1Lkm-h | COPERTO/GENERICO | — | "Master ICT Liquidity Like a Pro" (2026-04-09). Tema liquidità già coperto da più file (`liquidity-*`, `mappa-liquidita-*`, `dealing-range-*`). Slide non leggibili; nessun concetto nuovo estraibile dal testo. |
| DW31bMNEvE- | GENERICO | — | "Setups that forms everyday" (2026-04-08). Titolo generico, nessun concetto specifico estraibile dal solo testo; slide non leggibili. |
| DW1QoYOkrRT | NON-ICT (base) | — | "Understanding Pips" (2026-04-07). Concetto base forex (pips), non un concetto ICT operativo per `analista_ict.py`. Nessun file studio creato. |
| DWyr4M4knqK | COPERTO | — | "How to find the best orderblock" (2026-04-06). Order Block già ampiamente coperto (`order-block-choch-entry-model.md`, `order-block-breaker-rejection-confronto.md`, `breaker-block-*`, ecc.). Nessun dettaglio nuovo dal testo. |
| DWq9Z_Lkj8u | PARZIALE | — | "5 Secrets to trade Gold (XAU/USD) like a PRO" (2026-04-03). Titolo indica 5 punti su XAUUSD, ma contenuto reale nelle slide (non leggibili). Non creato file per evitare invenzione. |
| DWoYrqjEtR- | NUOVO | `cervello/ICT-STUDIO/fake-reversals-liquidity-trap-conferme.md` | "Spot fake reversals" (2026-04-02). Estratta checklist operativa (trappola liquidità, shift debole, assenza displacement) dal concetto dichiarato; limiti segnati. |
| DWlz6lSElMp | COPERTO | — | "How to Trade Turtle Soup" (2026-04-01). Turtle Soup già coperto in `quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md`. |
| DWjPEOgEsMu | NUOVO | `cervello/ICT-STUDIO/killzones-orari-operativi.md` | "ICT Killzones" (2026-03-31). Nota sulle killzone come filtro temporale; orari esatti non presenti nel testo (slide non leggibili). |
| DWgqUT3ElMi | COPERTO | — | "Master Turtle Soup Part 1" (2026-03-30). Stesso concetto Turtle Soup già coperto (`quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md`). |
| DWWaIc8ksw8 | COPERTO | — | "Internal Liquidity Order Block" (2026-03-26). Tema già trattato in `order-block-breaker-rejection-confronto.md` (fonte diversa ma stesso titolo/tema). Nessun elemento nuovo dal testo. |
| DWTyUPQknJe | COPERTO | — | "CRT- Candle Range Theory..." (2026-03-25). CRT già coperto (`crt-daily-m15-chiusura-nel-corpo.md`, `h1-high-sweep-candle-range-theory.md`, `amd-crt-tre-fasi.md`, ecc.). |
| DWRNdIxEoGB | NUOVO | `cervello/ICT-STUDIO/lrd-liquidity-raid-displacement.md` | "ICT LRD Model (Liquidity Raid & Displacement)" (~2026-03-25). Modellato come sequenza raid→displacement; collegato a note esistenti (CISD/CRT). Dettagli slide non leggibili. |
| DWOpS6UErsP | NUOVO (parziale) | `cervello/ICT-STUDIO/weekly-profiles-ict.md` | "ICT Weekly Profiles" (2026-03-23). Concetto inquadrato; i profili specifici sono nelle slide non leggibili. Da completare con rilettura visiva. |
| DWBwz12klzt | NUOVO (parziale) | `cervello/ICT-STUDIO/liquidity-sweep-and-run.md` | "ICT Liquidity Sweep and Run!" (2026-03-18). Distinzione sweep-and-run vs sweep-and-reversal; slide non leggibili, conferme numeriche assenti. |
| DV_L7sNiofI | DUPLICATO | `cervello/ICT-STUDIO/killzones-orari-operativi.md` | "ICT Kill Zones" (2026-03-17). Stesso tema di DWjPEOgEsMu (#78); trattato nello stesso file studio. |

## Esito
- Post esaminati: 15
- Nuovi file studio: 5
- Coperti/duplicati/generici/non-ICT: 10
- File indice non modificato: `INDICE-COMPLETO-GRIGLIA.md` (intatto)

## Raccomandazione
Per i post marcati GENERICO/PARZIALE (soprattutto #71, #72, #75, #83, #84) serve una rilettura delle slide/immagini (browser/loggato o export immagini) per estrarre regole operative concrete; il fetch testuale non basta.
