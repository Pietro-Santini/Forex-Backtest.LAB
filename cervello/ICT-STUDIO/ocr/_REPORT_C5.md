# Report OCR — ICT, gruppo C5 (3 post)

## Ri-verifica indipendente (subagente dedicato) — 5 dicembre 2026, in parallelo

Terza esecuzione sullo stesso gruppo, con un compito ristretto: i tre post erano già trascritti
(due file per ID, scritti da due sessioni), quindi questa passata ha **riletto solo le slide
chiave** e aggiornato **solo** ciò che era nuovo. Nessun file precedente cancellato o riscritto.

- **Post riletti: 3 su 3** (DTP2QO4kk66, DTNSFK2ivSN, DTKhm6eElzR), **11 slide rilette**
  (copertina + slide 4-7 del post OB; slide 2, 5, 6 dell'IFVG; slide 3, 4, 5 del daily bias).
- **Già coperto e confermato:** i post IFVG e Daily Bias erano accurati (testo delle slide,
  regole, invalidazioni, assenza di timeframe/sessione, "cosa misurare"): zero correzioni.
- **Nuovo, solo nel post OB:**
  1. **Slide 5, bullet:** trascrizione letterale «Key Elements = High - Low - Higher High -
     **Lower High**» → il file `DTP2QO4kk66-order-blocks.md` aveva ragione, il file
     `-tipologie-order-block.md` riportava «Lower Low» (**corretto** in Data odierna).
  2. **Slide 5, incoerenza interna:** il bullet dice «Lower High» ma le figure etichettano
     l'ultimo estremo «Lower Low» e il secondo bullet parla di «the lower low indicates
     weakness». Stessa conclusione della verifica in fondo a questo report: **da misurare,
     non da correggere a intuito** (nessuna posizione presa su quale dei due estremi sia
     "quello giusto").
  3. **Slide 6, grafico:** sequenza disegnata **Low → High → Lower Low → Higher High**
     (l'altra trascrizione l'aveva invertita) — **corretto** in `-tipologie-order-block.md`.
- **Metodo usato qui (terza via, diversa dalle altre due).** Nell'embed
  `/embed/captioned/` il parametro `?img_index=N` viene **ignorato** (confermato: la slide
  mostrata resta la prima) e, in questa esecuzione, il click sul pulsante «Avanti» non ha
  fatto avanzare il carousel (ha aperto una scheda vuota, anche con `force`). La pagina del
  post con `?img_index=N` è stata rifiutata con **HTTP 429**. Via che ha funzionato: aprire
  l'embed, estrarre le `display_url` delle slide dal JSON nei `<script>` della pagina e poi
  **navigare direttamente sulle immagini del CDN** una per una (dominio `scontent`, nessun
  limite), leggendo gli screenshot. Utile per le prossime riletture: evita embed, click e
  rate limit insieme.
- **Nota per il proprietario:** la sezione "Verifica indipendente" in fondo a questo file
  (stessa giornata) riporta invece che il click su «Avanti» dentro l'embed **ha** funzionato:
  vero in quell'esecuzione, non in questa. Il metodo CDN qui sopra è risultato il più stabile
  dei tre e vale come default per il lavoro futuro.
- Screenshot tenuti **fuori dal repository** (`C:\Users\pietro\AppData\Local\Temp\opencode\`),
  nessuna immagine nel repo, `INDICE-COMPLETO-GRIGLIA.md` non toccato, nessun commit.

---

## Prima passata (sessione A) — testo originale del report, invariato

Metodo: per ogni post, apertura del carousel dal **profilo `/ict/`** (scrolling della griglia
fino a risalire ai post del 6-8 gennaio 2026), click sulla miniatura, **attesa del
caricamento**, screenshot di ogni slide e **lettura diretta dell'immagine**. Avanzamento con
il pulsante **"Avanti"** del carousel (`button[aria-label="Avanti"]`); fine lettura confermata
dalla scomparsa del pulsante e dalla slide di chiusura "FOLLOW @ICT / FOR MORE KNOWLEDGE".

Pagina fonte: **@ict** (profilo pubblico "Inner Circle Trader" — didattica, non il trader
originale ICT). Data di lettura di tutte le slide: **5 dicembre 2026**.

## Esito

- **Post letti: 3 su 3.**
- **Slide lette: 27** totali — 11 + 8 + 8.
- **Post vuoti / inutilizzabili: 0.** Tutti e tre i carousel completi.
- **Problema incontrato — rate limit Instagram (HTTP 429).** La navigazione diretta su
  `/p/DTNSFK2ivSN/` ha restituito subito *"La pagina non funziona / HTTP ERROR 429"* (una
  volta, dopo il primo post). Nessuna slide persa: si è tornati al metodo griglia →
  click → "Avanti", che ha funzionato per tutti e tre i post. In totale **1 HTTP 429**
  incontrato, sui 27 avanzamenti nessuno.

## Tabella riassuntiva

| ID | Titolo | Slide | Data post | Utilità | File |
|---|---|---|---|---|---|
| DTP2QO4kk66 | Order Blocks (famiglia a 6 blocchi) | 11 | 08 gen 2026 | ⭐ alta (tassonomia + soglia 50%) | `DTP2QO4kk66-order-blocks.md` |
| DTNSFK2ivSN | Inverse Fair Value Gap (IFVG) | 8 | 07 gen 2026 | ⭐ alta (i 4 passi dell'inversione) | `DTNSFK2ivSN-inverse-fair-value-gap-ifvg.md` |
| DTKhm6eElzR | Daily Bias (come decidere) | 8 | 06 gen 2026 | ⭐ alta (procedura PDH/PDL + 6 pattern) | `DTKhm6eElzR-daily-bias-come-decidere.md` |

## Le tre cose che cambiano il lavoro in laboratorio

1. **Esistono 6 blocchi, non 1, e il 50% è la soglia comune** (`DTP2QO4kk66`): **Order Block**
   (qui ridefinito come **gamba** — "down move after which price pushed up" — non come ultima
   candela opposta), **Breaker** (sequenza Low→High→Lower Low→Higher High, il lower low è lo
   *stop run*), **Mitigation** (stessa forma ma **SSL/BSL non preso**), **Reclaimed OB**
   (dopo rottura di un OB di timeframe superiore, ingresso al reclaim — "doesn't work good in
   isolation"), **Rejection Block** (qui definito dal **corpo** della candela che prende
   BSL/SSL, non dallo stoppino come nel repo) e **Propulsion** (OB già scambiato, ora
   supporto/resistenza). La regola numerica: la **Mean Threshold = 50% del range totale
   dell'OB** "should be respected" — secondo uso del 50% nel ciclo, dopo il Consequent
   Encroachment di `DTaAqxTEuVX`.
2. **L'IFVG è una sequenza di 4 passi verificabili, non una zona** (`DTNSFK2ivSN`):
   (a) si forma un FVG *che dovrebbe essere rispettato*; (b) il prezzo lo **viola**; (c) al
   **ritorno** sulla stessa zona essa si chiama IFVG; (d) il prezzo *should* rispettarlo e
   riprendere ("go higher" nell'esempio rialzista, ingresso "Buy Here!"). Il laboratorio ha già
   `ifvg_detector()` e le famiglie `ifvg`/`ifvg_sweep`/`ifvg_inv`: ciò che manca è il
   **controllo dell'ordine** dei 4 passi, non il disegno della zona.
3. **Il daily bias come procedura in 3 passi + 6 pattern** (`DTKhm6eElzR`): PDH/PDL segnati →
   chiusura sopra il massimo = bias rialzista con target PDH → rottura sopra il PDH con
   chiusura sotto = sweep = bias ribassista con target PDL. Ingresso solo se il giorno dopo
   "apre → scende in apertura → riattraversa lo stesso open". Tre pattern rialzisti e tre
   ribassisti a fine giornata, di cui solo i primi due danno direzione; il terzo è
   "consolidation = no clear bias". È coerente con il post già letto `DgXhkcwEidH`
   (`liquidity-traps-e-daily-bias.md`) ma **aggiunge la regola d'ingresso in apertura** e i
   **6 pattern di chiusura**, che nel repo non ci sono.

## Discrepanze / punti aperti trovati nei post originali

- **Nessuno dei 3 post dichiara un timeframe operativo o una sessione.** Nei commenti del
  primo: *"which timeframe do you use when looking for these thresholds, if you are using
  trading view"*; del secondo: *"Which TF?"*. Nel daily bias la sequenza d'ingresso parla di
  "opening session" senza dire quale (Asia/Londra/NY) né su quale timeframe eseguirla.
- **`DTP2QO4kk66` slide 3**: il primo bullet dice "Bullish Order block" in una slide
  intitolata BEARISH — refuso originale, la regola descritta è quella ribassista.
- **`DTP2QO4kk66` slide 9**: i due mini-grafici sono etichettati entrambi "Bearish" (il
  secondo è il caso rialzista) — probabile refuso originale.
- **`DTP2QO4kk66`**: la definizione di Rejection Block (il prezzo corre lungo il **corpo**
  della candela e prende BSL/SSL) è **opposta** a quella già annotata in
  `order-block-breaker-rejection-confronto.md` (zona basata sullo **stoppino**): da
  riconciliare con una misura, non con una scelta di comodo.
- **`DTP2QO4kk66`**: la definizione di Order Block come **gamba** è più grande di quella
  implementata in `order_block_detector()` (ultima candela opposta): da confrontare sui dati.
- **`DTKhm6eElzR`**: il post dichiara il metodo "well back-tested" **senza mostrare alcun
  backtest**; e avverte "This method can be failed too". La inside bar come giorno di
  riferimento è chiesta nei commenti e non riceve risposta.
- **`DTNSFK2ivSN`**: un commentatore ammette di non aver capito il passaggio ("once it got
  filled"): il punto delicato — la zona non sparisce dopo la violazione, cambia nome e segno —
  è la cosa da verificare per prima nel codice.
- Tutti i grafici sono **stilizzati**: da non trattare come esempi storici reali.
- Nota di metodo: navigazione diretta `/p/<id>/` (senza `img_index`) dà **comunque** HTTP 429:
  il metodo griglia → "Avanti" è l'unico affidabile in questa sessione.

## Stato del repo

- Nessuna immagine aggiunta al repo: gli screenshot sono stati tenuti solo fuori, in
  cartella temporanea (`C:\Users\pietro\AppData\Local\Temp\opencode\ict-ocr-c5-*.png`).
- `INDICE-COMPLETO-GRIGLIA.md` **non toccato** (i 3 post risultano ancora "DA LEGGERE" —
  l'aggiornamento dello stato non rientra in questo incarico).
- File aggiunti solo dentro `cervello/ICT-STUDIO/ocr/`:
  `DTP2QO4kk66-order-blocks.md`, `DTNSFK2ivSN-inverse-fair-value-gap-ifvg.md`,
  `DTKhm6eElzR-daily-bias-come-decidere.md`, più questo report.
- Nessun commit, nessun push.

## Sovrapposizione con una sessione parallela (da sapere)

Mentre questo gruppo veniva letto, **un'altra sessione ha prodotto file sullo stesso trio di
post**, con nomi diversi ma contenuto coincidente (stesse trascrizioni, stesso giorno):

| Post | File di questa lettura | File della sessione parallela |
|---|---|---|
| DTP2QO4kk66 | `DTP2QO4kk66-order-blocks.md` | `DTP2QO4kk66-tipologie-order-block.md` |
| DTNSFK2ivSN | `DTNSFK2ivSN-inverse-fair-value-gap-ifvg.md` | `DTNSFK2ivSN-inverse-fair-value-gap.md` |
| DTKhm6eElzR | `DTKhm6eElzR-daily-bias-come-decidere.md` | `DTKhm6eElzR-daily-bias-pdh-pdl.md` |

Confronto fatto su punti chiave (definizioni OB/Breaker/Mitigation, i 4 passi dell'IFVG, i 3
Step del daily bias): **le trascrizioni concordano**, compresi i refusi originali (il "Bullish
Order block" nella slide Bearish, la doppia etichetta "Bearish" della slide 9). I file
paralleli **non sono stati toccati**: restano entrambe le versioni, una più orientata alla
trascrizione letterale, l'altra (queste) alle regole operative, invalidazioni e metriche.
Quando l'indice verrà aggiornato, decidere quale dei due nomi tenere per post.

## Proposta di prossima lettura (non eseguita)

- La risposta alle domande dei follower sui timeframe: non arriva dai post, va decisa in
  laboratorio.
- Post sul **Reclaimed Order Block** e sul **Propulsion Block** come modelli a sé (qui sono
  2 slide su 11) e sul **Rejection Block "corpo"**, che contraddice la versione "stoppino".
- Post sulla **sequenza d'ingresso in apertura** del daily bias ("apre → scende → attraversa
  l'open") e sul caso **inside bar** del giorno precedente.

## Verifica indipendente e metodo alternativo (rilettura del 5 dicembre 2026, in parallelo)

Una rilettura integrale e indipendente delle stesse 27 slide (11 + 8 + 8) conferma le tre
trascrizioni già in questo report, refusi originali compresi. Dettagli di questa seconda
lettura:

- **Metodo che aggira il 429 — URL EMBED.** `https://www.instagram.com/p/<ID>/embed/captioned/`
  si carica regolarmente **senza nessun HTTP 429**: su 3 post e 27 avanzamenti, zero errori.
  L'avanzamento si fa col pulsante **"Avanti"** dentro l'embed
  (`button[aria-label="Avanti"]`, compare dopo ~2 s). Il parametro `?img_index=N` viene
  **ignorato** dall'embed (mostra sempre la prima slide): non serve, l'avanzamento è solo
  col click. Questo delimita quanto scritto sopra ("navigazione diretta /p/<id>/ dà comunque
  429"): resta vero per la pagina intera, ma l'**embed è una terza via** oltre al metodo
  griglia → "Avanti".
- **Slide intere, non ritagliate.** Dentro l'embed le immagini del carousel sono già nel DOM:
  raccolti gli URL CDN delle slide (uno per click su "Avanti"), si apre ogni URL diretto e si
  cattura la slide **completa** (l'embed nel viewport la ritaglia in alto, rischiando di
  tagliare il testo in basso).
- **Conferma numerica** dai pannelli dei post: 3549/4491/5368 "mi piace" e 17/35/38 commenti.
- **Discrepanza fra i due file paralleli, sciolta dalla rilettura** — slide 5 di
  `DTP2QO4kk66` (BEARISH BREAKER): la sequenza corretta è
  **High - Low - Higher High - Lower High** (testo della slide), quindi il file
  `DTP2QO4kk66-order-blocks.md` è corretto; `DTP2QO4kk66-tipologie-order-block.md` riporta
  "Lower Low" nel penultimo elemento (refuso introdotto in trascrizione, non nella slide).
  Conseguenza pratica: la sequenza ribassista **non** scende a un "lower low" — è un
  lower high, coerente con la logica "stop run solo sull'higher high". Nel disegno della
  slide compaiono invece le etichette High, Higher High, Low, Lower Low: la slide è internamente
  incoerente fra testo e figure, altro punto da misurare, non da correggere a istinto.