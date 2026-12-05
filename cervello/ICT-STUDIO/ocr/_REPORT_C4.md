# Report OCR — ICT, gruppo C4 (3 post)

Metodo: per ogni post, apertura del carousel su Instagram, **attesa del caricamento**,
screenshot di ogni slide e **lettura diretta dell'immagine**. Avanzamento con
`?img_index=N` e, dove Instagram ha bloccato la navigazione diretta (HTTP 429), avanzamento
con il bottone **"Avanti"** del carousel. Il numero di slide è stato confermato dalla
scomparsa del bottone "Avanti" / dalla ripetizione dell'ultima slide.

Pagina fonte: **@ict** (profilo pubblico "Inner Circle Trader" — didattica, non il trader
originale ICT). Data di lettura di tutte le slide: **4-5 dicembre 2026**.

## Esito

- **Post letti: 3 su 3.**
- **Slide lette: 26** totali — 7 + 7 + 12.
- **Post vuoti / inutilizzabili: 0.** Nessun post vuoto. Una difficoltà tecnica (vedi sotto)
  ha richiesto un metodo alternativo per il terzo post, ma tutte le slide sono state lette.
- **Problema incontrato — rate limit Instagram (HTTP 429).** Dalla slide 9 del secondo post
  in poi, Instagram ha risposto *"La pagina non funziona / HTTP ERROR 429"* a ogni
  navigazione diretta su `/p/<id>/?img_index=N`. Soluzione adottata: apertura del post dalla
  griglia del profilo (`/ict/`, che caricava regolarmente) e avanzamento col bottone
  "Avanti" del carousel. Con questo metodo il terzo post è stato letto per intero (12 slide).
  Il secondo post era già stato completato prima del blocco (7 slide lette, l'ottava
  cattura è risultata identica alla settima = ultima slide).

## Tabella riassuntiva

| ID | Titolo | Slide | Data post | Utilità | File |
|---|---|---|---|---|---|
| DTkaethjOPv | Complete guide Mastering Liquidity sweep | 7 | 16 gen 2026 | ⭐ alta (tassonomia sweep) | `DTkaethjOPv-mastering-liquidity-sweeps.md` |
| DTht1I3Esat | Internal Liquidity imbalance | 7 | 15 gen 2026 | ⭐ alta (3 tipi di zona) | `DTht1I3Esat-internal-liquidity-order-block.md` |
| DTaAqxTEuVX | Imbalance ICT Concepts | 12 | 12 gen 2026 | ⭐ alta (7 zone + soglia 50%) | `DTaAqxTEuVX-imbalance-ict-concepts.md` |

## Le tre cose che cambiano il lavoro in laboratorio

1. **Esistono 4 forme di liquidity sweep, non una.** `DTkaethjOPv` separa il **LIQUIDITY
   SWEEP** (inversione immediata, *wick of respect* — il corpo non chiude oltre lo swing
   point), il **LIQUIDITY RUN** (corpo che attraversa e continua, *body of disrespect* —
   che la slide definisce esplicitamente come il **non**-sweep), l'**ORDER FLOW SWEEP**
   (turtle soup: FVG riempito *parzialmente* → ripresa del trend → inversione che spazza il
   massimo/minimo **dentro** l'FVG) e il **CANDLE HIGH/LOW SWEEP** (prima candela chiude
   dentro il gap, la seconda ne spazza il massimo/minimo e chiude fuori). Il repo ha già
   `liquidity-sweep-vs-liquidity-run.md`: le definizioni coincidono, quindi il confronto
   diretto è immediato e la metrica "wick vs corpo" è il discriminante oggettivo.
2. **Tre zone con tre nomi, da non confondere** (`DTht1I3Esat`): **Order Block** (ultima
   candela di colore opposto alla gamba), **Breaker Block** (la stessa zona *dopo* che il
   prezzo l'ha attraversata), **Rejection Block** (zona di respingimento, non di partenza).
   Il test utile è contare quanto spesso uno stesso box soddisfa tutte e tre le definizioni:
   se la sovrapposizione è alta il post non aggiunge nulla, se è bassa sono tre filtri.
3. **Sette zone di imbalance, non una** (`DTaAqxTEuVX`): FVG (su tre candele), FVG Fail →
   **Inverse FVG** (la zona cambia segno dopo la rottura — la regola più operativa del
   gruppo), **SIBI/BISI** (lo stesso vuoto chiamato col nome della direzione), **GAP**
   (dentro il corpo di una candela, non fra i corpi), **Volume Imbalance** (dentro il corpo
   di una candela singola) e **Consequent Encroachment** con la linea del **50%**. Il 50%
   è l'unica soglia numerica dell'intero gruppo C4.

## Discrepanze / punti aperti trovati nei post originali

- **Nessuno dei 3 post dichiara un timeframe, una sessione o una killzone.** In tutti e
  tre i commenti compaiono follower che chiedono il timeframe (*"Time frame"*,
  *"What is the time frame used? 3 min"*) senza risposta nel thread visibile: la scelta
  operativa resta del laboratorio.
- **`DTaAqxTEuVX` slide 1**: il titolo è scritto "IMBALANCE / ICT **CONEPT**" — refuso
  originale nel post, non un errore di trascrizione.
- **`DTaAqxTEuVX`**: un commentatore segnala che una slide "is technically not possible".
  I grafici sono stilizzati: da non trattare come esempi storici reali.
- **`DTaAqxTEuVX`**: il termine "**encroachment**" non è mai spiegato, la slide mostra solo
  la linea del 50%. Definizione da recuperare altrove.
- **`DTht1I3Esat`**: il titolo e la caption dicono "Internal **Liquidity**" ma nessuna slide
  definisce la liquidità interna: termine lasciato sospeso.

## Stato del repo

- Nessuna immagine aggiunta al repo: gli screenshot sono stati tenuti solo fuori, in
  cartella temporanea (`C:\Users\pietro\AppData\Local\Temp\opencode\ict-ocr\`).
- `INDICE-COMPLETO-GRIGLIA.md` **non toccato**.
- File aggiunti solo dentro `cervello/ICT-STUDIO/ocr/`:
  `DTkaethjOPv-mastering-liquidity-sweeps.md`,
  `DTht1I3Esat-internal-liquidity-order-block.md`,
  `DTaAqxTEuVX-imbalance-ict-concepts.md`, più questo report.

## Proposta di prossima lettura (non eseguita)

- La risposta alle domande dei follower sui timeframe: non arriva dai post, va decisa in
  laboratorio.
- Post sul **Consequent Encroachment** e sul **50%**, che qui non sono spiegati.
- Post sui **multipli FVG** nella stessa zona (domanda nei commenti di `DTaAqxTEuVX`),
  perché il codice oggi produce spesso 2-3 FVG sovrapposti e il post non dice quale usare.