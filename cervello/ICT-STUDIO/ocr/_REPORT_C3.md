# Report blocco C3 — 5 post Instagram ICT (lettura slide per screenshot via embed)

Data estrazione: 5 dicembre 2026 (sessione subagente)
Fonte: `cervello/ICT-STUDIO/ocr/` (metodo: screenshot di ogni slide + lettura diretta
dell'immagine, come richiesto). Nessuna immagine salvata nel repo.

## Metodo che aggira il rate limit

- La pagina permalink (`/p/<ID>/?img_index=N`) è bloccata da Instagram con **HTTP 429**
  (rate limit), in modo intermittente.
- Workaround usato e riuscito: la versione **`/embed/captioned/`** dello stesso post,
  che rende le stesse immagini del carousel senza rate-limit.
- **Scoperta tecnica della sessione**: nell'URL embed il parametro `?img_index=N`
  **non cambia la slide** (l'embed mostra sempre la prima). Per avanzare nel carousel
  bisogna **cliccare il pulsante "Avanti"** del carousel, e il pulsante sparisce/diventa
  "Torna indietro" sull'ultima slide — che è anche il segnale di fine carosello.
- **Verifica del conteggio slide**: letti nel DOM i pallini del carousel (classi
  `_acnb`/`_acnf`): il loro numero è la slide totali, quello attivo la posizione. Usato
  per confermare ogni carosello e per scartare gli screenshot artefatti presi dopo
  l'ultima slide.
- Viewport portato a 1300×1900 con screenshot `fullPage` per leggere l'intera slide
  (le slide sono 4:5, nel viewport di default risultano tagliate).

## Esito per post

| # | ID | Slide lette | Contenuto | File | Utilità |
|---|---|---|---|---|---|
| 1 | DT0I-mLkuoI (22 gen 2026) | **7** | Liquidity Sweep Part 2/3: definizione, errore comune (OB/FVG senza logica), confronto "Don't Trade Like This / Trade Like This" (MSS con e senza sweep) | `DT0I-mLkuoI-liquidity-sweep-part-2-3.md` | **Alta — regola operativa** |
| 2 | DTxk8ieEhKT (21 gen 2026) | **8** (non 7) | SMT complete guide: definizione, coppie correlate, bullish/bearish SMT, matrice timeframe | `DTxk8ieEhKT-smt-smart-money-technique-complete-guide.md` | **Alta — regola matrice timeframe** |
| 3 | DTu_eCukjqS (20 gen 2026) | **9** | OLHC & OHLC step by step: candela base, corpo/ombra, timeframe correlation, daily candle, directional vs rejection | `DTu_eCukjqS-olhc-ohlc-step-by-step-guide.md` | Media — didattica base, niente setup |
| 4 | DTsk3IRkkQX (19 gen 2026) | **7** | Mastering CISD: CISD valido (consecutive), filtri invalidanti, "not a pattern", catena HTF bias + SMT + entry | `DTsk3IRkkQX-mastering-cisd.md` | **Alta — regola + invalidazioni** |
| 5 | DTr_XQ6EsqB (19 gen 2026) | **3** | Giveaway libro "The Law of ICT": solo regole di partecipazione | `DTr_XQ6EsqB-giveaway-the-law-of-ict-book.md` | Nulla — promozionale |

## Riassunto numerico

- **Slide lette in totale: 34** (7 + 8 + 9 + 7 + 3). Tutte le slide di tutti e 5 i post:
  nessun post è risultato vuoto o illeggibile; conteggio confermato dai pallini DOM.
- **Post con contenuto operativo utile: 3** — DT0I-mLkuoI, DTxk8ieEhKT, DTsk3IRkkQX.
- **Post solo didattica base: 1** — DTu_eCukjqS (definizioni sulla candela, nessun setup).
- **Post promozionale: 1** — DTr_XQ6EsqB.
- **Post non disponibili: 0.**

## Nota sul conteggio slide di DTxk8ieEhKT

La griglia del repo (`INDICE-COMPLETO-GRIGLIA.md`, non modificata) e
`_BROWSER_BLOCCO_C.md` indicano **7 slide**: il carousel ne ha **8**. L'ottava è una
seconda slide di chiusura con la stessa scritta ("FOLLOW @ICT FOR MORE KNOWLEDGE") ma
grafica diversa dalla settima. Verificato contando i pallini (9 tentativi di click
"Avanti", il nono fallito sull'ultima slide).

## Cosa era già coperto (verifica e aggiornamento)

Controllati prima della scrittura i file esistenti sui due post già annotati:

1. **`cervello/ICT-STUDIO/liquidity-hunt-before-bos.md`** (DT0I-mLkuoI) — esisteva ed era
   **PARZIALE**: conteneva solo le 4 frasi della caption. Ho riletto **tutte le 7 slide**
   e **aggiornato solo con contenuto nuovo** (sezione "Contenuto delle slide", regola
   MSS+sweep, invalidazioni, timeframe). Stato → COMPLETO per DT0I-mLkuoI; resta PARZIALE
   per il post gemello DT2t9fYElvx (13 slide, solo caption).
2. **`cervello/ICT-STUDIO/ohlc-olhc-candle-profiling.md`** (DTu_eCukjqS) — esisteva ed era
   **PARZIALE**: conteneva solo le definizioni OLHC/OHLC della caption. Ho riletto
   **tutte le 9 slide** e **aggiornato solo con contenuto nuovo** (corpo/ombra, timeframe
   correlation, daily candle, directional vs rejection). Stato → COMPLETO.
3. **Nessun file in `ocr/`** esisteva per questi 5 ID prima di questa sessione: i 5 file
   della tabella sopra sono tutti nuovi.
4. Cross-check incrociati: `smt-divergence-a-plus-setup.md` (SMT come passo 2 della A+
   setup), `modelli-multi-timeframe-cisd-reversal-entry.md` (già una sezione CISD da un
   altro post DfZxfb_kn9Y): coerenti con le definizioni lette, riferimenti annotati nei
   file nuovi.

## Vincoli rispettati

- **Nessuna immagine nel repo**: tutti gli screenshot sono stati salvati solo nella
  cartella temporanea di lavoro (`%TEMP%\opencode\ict-c3\`), mai nel repository.
- **`INDICE-COMPLETO-GRIGLIA.md` NON modificato** (la correzione 8-slide di DTxk8ieEhKT
  è annotata solo in questo report e nel file OCR).
- **Nessun commit, nessun push**: il lavoro dell'agente finisce qui.
- I caption sono riportati solo per identificare i post, come negli altri report.

## Sovrapposizione con una sessione parallela (annotazione, file NON toccati)

Durante la sessione una seconda sessione parallela stava leggendo **lo stesso post
DT0I-mLkuoI** (a metà lavoro il tab del browser mi è stato chiuso dall'utente e in
`ocr/` è comparso un file che non avevo creato io):

- `DT0I-mLkuoI-liquidity-sweep-part-2.md` — **creato da un'altra sessione**, non da me.
  Contenuto equivalente al mio (stesse 7 slide, stesse regole) con trascrizioni dei
  grafici leggermente più dettagliate e approfondimenti di collegamento diversi (cita
  `order_block_detector()` e l'assenza di un rilevatore "sweep senza displacement").
- **Lasciato al suo posto e non modificato** (lavoro altrui in corso: cancellarlo
  distruggerebbe il lavoro di un altro agente). Il mio file sullo stesso post è
  `DT0I-mLkuoI-liquidity-sweep-part-2-3.md`: sono due trascrizioni indipendenti delle
  stesse slide, coerenti tra loro (nessuna contraddizione trovata sulle regole).
- Se il proprietario vuole un solo file per post, decidere lui quale tenere: per ora
  restano entrambi.

## Azioni consigliate (per il proprietario)

1. **DTxk8ieEhKT dà la matrice timeframe più pulita del blocco**: ingressi 1–5 min →
   SMT su 15m–1H; bias/trend change → SMT su 4H–Daily; "mai SMT da sola". È un filtro
   misurabile in uno script (conta quante volte il segnale con tutte le conferme batte il
   segnale isolato).
2. **DTsk3IRkkQX dà invalidazioni esplicite** (CISD senza chiusura oltre il gruppo di
   candele consecutive = invalido) e una catena completa da testare: sessione NY AM +
   bias HTF allineato + SMT sulla manipulation + ingresso al CISD.
3. **DT0I-mLkuoI conferma e amplia** la regola "BOS/MSS senza liquidity hunt = trappola":
   ora c'è anche il vincolo della Trendline Liquidity pending. Da integrare con il filtro
   sweep→MSS già discusso in `DR4TigNkjkr`.
4. **DTu_eCukjqS e DTr_XQ6EsqB non producono regole nuove**: il primo è lessicale
   (rejection vs directional), il secondo è promozionale.
5. La Part 3 della serie Liquidity Sweep (DT2t9fYElvx, 13 slide) è l'unico debito
   rimasto su questo filone: letta solo via caption.