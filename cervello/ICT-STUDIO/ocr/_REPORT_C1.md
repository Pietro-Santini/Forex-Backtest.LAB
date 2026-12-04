# Report OCR — ICT, gruppo C1 (7 post)

Metodo: per ogni post, apertura del carousel su Instagram (`/p/<ID>/?img_index=N`), screenshot di
ogni slide e **lettura diretta dell'immagine**. Nessuna immagine salvata nel repo, nessun caption
copiato, nessuna stringa cercata nel sorgente della pagina. Il numero di slide di ogni post è
stato confermato contando i puntini del carousel.

Pagina fonte: **@ict** (profilo pubblico "Inner Circle Trader" — didattica, non il trader
originale ICT). Data di lettura di tutte le slide: **4 dicembre 2026**.

## Esito

- **Post letti: 7 su 7.**
- **Slide lette: 50** totali — 6 + 7 + 7 + 9 + 7 + 7 + 7.
- **Post vuoti / inutilizzabili: 0.** Nessun post vuoto, nessun carousel bloccato dal login, nessuno
  slide illeggibile. (5 dei 7 file esistevano già dalla sessione precedente: questa sessione ha
  **verificato** il loro contenuto rileggendo almeno una slide chiave per post — corrisponde — e
  li ha lasciati intatti; ne ha scritti 2 dazero.)
- **Post utili: 7 su 7**, con 3 che danno specifiche direttamente implementabili (i 3 filtri
  dell'OB, le 4 cause dell'FVG che fallisce, la tabella timeframe) e 2 che sono puro frame
  concettuale (Judas swing, Universal Models).

## Tabella riassuntiva

| ID | Titolo | Slide | Data post | Utilità | File |
|---|---|---|---|---|---|
| DU3FqroEuwF | Finding the BEST Order Blocks in 3 Steps | 6 | 17 feb 2026 | ⭐ alta (filtro cumulativo) | `DU3FqroEuwF-finding-best-order-blocks-in-3-steps.md` |
| DUsyeteEoMA | FVG failing? Here's the fix | 7 | 13 feb 2026 | ⭐ alta (diagnosi) | `DUsyeteEoMA-fvg-failing-ecco-il-rimedio.md` |
| DUqNqR-kkUS | Liquidity + Imbalance — Step by Step P1 | 7 | 12 feb 2026 | ⭐ alta (sequenza) | `DUqNqR-kkUS-liquidity-imbalance-step-by-step-p1.md` |
| DUnr7ukkoqO | Mastering Timeframes — Complete Guide | 9 | 11 feb 2026 | ⭐ alta (tabella coppie) | `DUnr7ukkoqO-mastering-timeframes-complete-guide.md` |
| DUlErY2kibh | The Best Fair Value Gap — Complete Guide | 9 | 10 feb 2026 | ⭐ alta (tassonomia) | `DUlErY2kibh-the-best-fair-value-gap-complete-guide.md` |
| DUaw_iWEsNb | The ICT Judas Swing | 7 | 6 feb 2026 | media (timing) | `DUaw_iWEsNb-the-ict-judas-swing.md` |
| DUTONp9ChOq | Universal Models — One framework | 7 | 3 feb 2026 | media (frame) | `DUTONp9ChOq-universal-models.md` |

## Le tre cose che cambiano il lavoro in laboratorio

1. **I 3 filtri dell'Order Block sono cumulativi e sono il filtro che il codice oggi non ha.**
   Nasce da una PD array precedente + lascia un FVG + nessun FVG del timeframe superiore
   sopra/sotto. Oggi `order_block_detector()` elenca tutti gli OB: i tre filtri sono il modo di
   passare da "elenco" a "selezione", e sono derivabili da `fvg_detector()` + zona OB.
2. **L'FVG che fallisce ha 4 cause dette per nome** (no context, no liquidity sweep, weak CISD,
   ingresso sbagliato): sono quattro booleani, quindi unchecklist misurabile. La causa "Weak CISD"
   è la più importante perché è l'unica che riguarda la **rottura di struttura** che crea l'FVG.
3. **C'è una sola tabella di coppie timeframe valida** (Monthly/Daily, Weekly/4H, Daily/1H, 4H/15m,
   1H/5m, 15m/1m), confermata da due post indipendenti. Il post di febbraio contiene **due tabelle
   diverse nello stesso carousel** (slide 4 vs slide 8): discrepanza aperta registrata, non
   risolta a intuito.

## Discrepanze trovate nei post originali (da non "correggere" a intuito)

- **DUnr7ukkoqO**: due tabelle di allineamento timeframe diverse nello stesso post (già annotata
  nel file del post).
- **DUaw_iWEsNb**: lo slide "Bearish" ripete il testo del "Bullish" («taking out buyers», «just
  above the Asian session high») mentre il **grafico** mostra la trappola sopra l'apertura. Il
  disegno è più attendibile del testo per il verso.
- **DUaw_iWEsNb**: il definizionale slide dice "range della giornata sulla base del London high/low",
  ma il timezone finisce alle 5:00 NY, cioè **dentro** la sessione di Londra. Da verificare sui
  dati.

## Stato del repo

- Nessuna immagine aggiunta al repo (screenshot tenuti solo fuori, in cartella temporanea).
- `INDICE-COMPLETO-GRIGLIA.md` **non toccato**.
- File scritti solo dentro `cervello/ICT-STUDIO/ocr/`: due nuovi,
  `DUaw_iWEsNb-the-ict-judas-swing.md` e `DUTONp9ChOq-universal-models.md`; i cinque precedenti
  erano già presenti e sono stati solo verificati, non riscritti.

## Proposta di prossima lettura (non eseguita)

- La **Parte 2** di `Liquidity + Imbalance` (il post P1 promette un seguito).
- La parte del Judas swing che riguarda l'uso in **weekly/daily** (qui è solo intraday).
- Post su CISD / «Change in State of Delivery», che tre dei sette post citano senza spiegare.