# Consolidamento definizioni contraddittorie (ICT)

Data: 2026-12-05. Scopo: evitare che l'analista impari due definizioni incompatibili come se fossero uguali.

## 1) Rejection Block — contraddizione aperta (DA MISURARE)

- **Fonte A (post DTP2QO4kk66, slide 8, lettura OCR):** Rejection Block = il prezzo "move alongside the body of a candle that sweeps the BSL/SSL" (il prezzo corre lungo il **corpo** della candela che prende BSL/SSL). Sequenza: candle body with SSL/BSL taken → price movement respects the candle body.
- **Fonte B (nota interna `order-block-breaker-rejection-confronto.md`):** zona basata sullo **stoppino** (wick) della candela di rifiuto.

**Decisione operativa (per ora):** NON scegliere a intuito. L'analista deve etichettare il pattern come `rejection_block_candidato` e salvare entrambe le evidenze:
- `evidenza_corpo`: il prezzo rispetta il corpo della candela sweep?
- `evidenza_stoppino`: il prezzo rispetta la wick/rejection tail?
- `fonte_post`: ID post.

L'implementazione definitiva va fatta solo dopo misura sui dati (quale delle due definizioni produce esiti migliori/coerenti). Fino ad allora la contraddizione resta esplicita nel record.

## 2) Order Block — definizione "gamba" vs "ultima candela opposta"

- **DTP2QO4kk66:** descrive l'OB come gamba/movimento ("Down Move after which price pushed up" / "Up move after which price pushed down").
- **Implementazione esistente (`order_block_detector()`):** ultima candela opposta prima dello spostamento.

**Decisione operativa:** mantenere la definizione implementata (ultima candela opposta) come `ob_candela`, e aggiungere la lettura "gamba" come `ob_gamba`/contesto quando serve. Non sovrascrivere il detector senza test.

## 3) Glossario acronimi (DSZ2uB0kmvo) — usare solo come elenco termini

- Commenti letti sul post: «Most annotations here are faulty».
- **Decisione operativa:** il file `ocr/DSZ2uB0kmvo-over-100-ict-acronyms.md` è usabile come **indice di nomi/abbreviazioni** da riconoscere nel testo, NON come fonte autorevole di definizioni. Ogni definizione usata in codice deve provenire da un post/regola verificata separatamente.

## 4) DTP2QO4kk66 — refusi originali (non "correggere" il post)

- Slide 3: "Bullish Order block = Up move..." sotto titolo BEARISH → usare titolo/grafico.
- Slide 5 (BEARISH BREAKER): testo dice "Lower High" ma figura etichetta "Lower Low" → incoerenza interna, misurare sui dati.
- Slide 6: sequenza grafico Low → High → Lower Low → Higher High.

Questi sono refusi della fonte originale: vanno annotati, mai nascosti.

## 5) DUnr7ukkoqO — due tabelle timeframe diverse

- Usare la slide 8 (coerente con tabella raccolta a ottobre). Slide 4 resta annotata come divergenza.

## Regola generale

Quando due fonti discordano: **etichetta + evidenza + fonte_post + misura**. Mai scegliere la versione "più comoda" senza dato.