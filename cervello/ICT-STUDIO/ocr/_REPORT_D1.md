# Report OCR — ICT, gruppo D1 (7 post)

Metodo: per ogni post, individuazione nella **griglia del profilo** (`/ict/`, che caricava
regolarmente), apertura del carousel cliccando il link della griglia, screenshot di ogni
slide e **lettura diretta dell'immagine**. Avanzamento con il pulsante **"Avanti"** della
modale; fine del carousel confermata dalla **scomparsa del pulsante "Avanti"** e dal numero
di pallini. Nessuna navigazione diretta su `/p/<id>/?img_index=N` tentata in questa
sessione, per non incorrere nel blocco noto.

Pagina fonte: **@ict** (profilo pubblico "Inner Circle Trader" — didattica, non il trader
originale ICT). Tutte le slide lette il **5 dicembre 2026**.

## Esito

- **Post letti: 7 su 7.**
- **Slide lette: 46** totali — 5 + 10 + 7 + 9 + 1 + 6 + 8. Nessun post vuoto.
- **429 incontrati in questa sessione: 0.** Il metodo griglia + "Avanti" ha funzionato su
  tutti e 7 i post senza un solo errore. Il blocco HTTP 429 sulla navigazione diretta resta
  documentato dai report precedenti (`_REPORT_C1.md`, `_REPORT_C4.md`): anche qui la
  navigazione diretta non è stata usata affatto.
- **Stato dei file: 1 post nuovo, 6 già presenti.** Sei dei sette post erano già trascritti
  nel repo; sono stati **riletti per intero** (tutte le slide, non una a campione) e le
  trascrizioni sono risultate **identiche**. Gli aggiornamenti sono quindi solo i contenuti
  che la prima trascrizione non aveva catturato: caption completa, hashtag, like, e i
  commenti dei follower (domande e critiche).

## Tabella riassuntiva

| ID | Titolo | Slide | Data post | File |
|---|---|---|---|---|
| DTFp6f8koTS | Liquidity sweep VS Liquidity Run | 5 | 4 gen 2026 | `DTFp6f8koTS-liquidity-sweep-vs-liquidity-run.md` (**nuovo**) |
| DTDF6dVEui2 | ICT Weekly Profiles | 10 | 3 gen 2026 | `ict-weekly-profiles.md` (aggiornato) |
| DTA85FUCmFj | Breaker Blocks | 7 | 2 gen 2026 | `breaker-blocks-tipi-e-pattern.md` (aggiornato) |
| DS-kABOkqMO | How to use Fair Value Gaps (FVG) | 9 | 1 gen 2026 | `come-usare-fvg-bisi-sibi.md` (aggiornato) |
| DSqWSAKkjd7 | Merry Christmas (auguri) | 1 | 24 dic 2025 | `post-natalizio-nessun-concetto.md` (aggiornato) |
| DSh3iiNkpXh | London Open Model | 6 | 21 dic 2025 | `london-open-model.md` (aggiornato) |
| DSZ2uB0kmvo | 100+ ICT Acronyms | 8 | 18 dic 2025 | `DSZ2uB0kmvo-over-100-ict-acronyms.md` (aggiornato) |

## Le tre cose che cambiano il lavoro in laboratorio

1. **L'unico post nuovo è quello che conferma una distinzione che il repo ha già.**
   `DTFp6f8koTS` dice in forma divulgativa la stessa cosa di
   `liquidity-sweep-vs-liquidity-run.md` e `DTkaethjOPv`: **sweep = wick oltre il livello
   precedente → inversione; run = corpo che attraversa → continuazione**. Valore aggiunto
   reale: il post rende il criterio **esplicito e misurabile** ("after price crosses
   previous high or low points... swift price reversal" vs "trend continues with strong
   momentum in the same direction"). Il test da fare in laboratorio è etichettare ogni
   sfondamento di massimo/minimo precedente e contare inversione vs continuazione — il repo
   oggi ha la regola, non il numero.
2. **Le caption nominano gli strumenti: oro e bitcoin.** Quasi tutti i post del gruppo
   portano gli hashtag `#xauusd #bitcoin` (col forex): i concetti sono presentati come
   applicabili a XAUUSD e crypto, non solo al FX. Coerente con strumenti su cui il
   laboratorio può misurare.
3. **I lettori chiedono il timeframe e non ottengono risposta.** La domanda compare nei
   commenti di `DTA85FUCmFj` ("Time frame"), `DS-kABOkqMO` e `DSh3iiNkpXh` ("for which
   time frame", "TF"), più quella nuova di questa sessione: *"It's working in ny session
   too?"* (cueva_cam, sul London Open Model). Il timeframe e la validità cross-sessione
   restano **scelta del laboratorio** — ed è esattamente il campo su cui il codice può
   produrre evidenza.

## Discrepanze / punti aperti trovati nei post originali

- **`DTFp6f8koTS`**: definisce sweep e run con lessico quasi identico ("beyond" vs "breaks
  through"); l'unico criterio dato è il comportamento dopo lo sfondamento. "Overlapping FVG"
  nel run non è spiegato (overlapping con cosa?).
- **`DTA85FUCmFj`** (Breaker): refuso originale *"Fair Value **Gab**"* nella slide 6; due
  obiezioni nei commenti — *"How do I distinguish bb mitigation from idm?"* e *"Sounds like
  supply and demand break and retest"* — il post non distingue il breaker da un qualunque
  break-and-retest di zona.
- **`DS-kABOkqMO`** (FVG): la slide 8 conferma il riferimento **H4** per il PD Array
  ("4H FVG"); "imbalance" e "inefficiency" restano usati in modo interscambiabile.
- **`DSZ2uB0kmvo`** (glossario): due critiche nei commenti — *"Most annotations here are
  faulty"* (kaycee0243) e *"These are not ICT acronyms..they've been in trading for years"*
  (its_dru_). Coerente con gli errori interni già segnalati nel file (`OHLC` duplicato,
  `BRK` uguale per bullish/bearish, `MSB`/`MSS`/`BMS`/`SMS` non distinti). Regola d'uso:
  **elenco di termini, non fonte di definizioni**.
- **`DSh3iiNkpXh`** (London Open): anche nel setup bearish il target è la "next **Buy Side**
  Liquidity 2RR": il target non segue la direzione del setup. Da esplicitare nella regola se
  si misura il modello.
- **`DSqWSAKkjd7`**: post di auguri, zero contenuto tecnico (già classificato così).
- **Nessuno dei 7 post dichiara un timeframe operativo o una killzone numerica**, tranne il
  London Open Model (02:00–05:00 EST) e l'esecuzione 15m–1h dei Weekly Profiles.

## Stato del repo

- **Nessuna immagine aggiunta al repo**: gli screenshot sono stati letti a schermo e
  tenuti fuori dal repository.
- `INDICE-COMPLETO-GRIGLIA.md` **non toccato**.
- File scritti solo dentro `cervello/ICT-STUDIO/ocr/`: uno nuovo
  (`DTFp6f8koTS-liquidity-sweep-vs-liquidity-run.md`), sei aggiornati con sole aggiunte
  (verifica, caption, hashtag, commenti) e questo report.
- **Nessun commit, nessun push.**

## Proposta di prossima lettura (non eseguita)

- I post della griglia più recenti del gruppo `Dg*` (4 dicembre 2026 esuccessivi) non erano
  nel perimetro di questo giro: sono la naturale continuazione.
- Le domande senza risposta sui commenti (timeframe, "ny session too?", "bb mitigation vs
  idm") vanno risolte in laboratorio, non nei post.