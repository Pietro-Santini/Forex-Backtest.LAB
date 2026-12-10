# PROPOSTA P1-4 — far restare visibile l'`actual` di una notizia (10 dicembre 2026)

**Stato: proposta. Nessuna modifica fatta ad `app.html`.** La scelta spetta a CC/proprietario.

Richiesta del proprietario (testuale): «dobbiamo estrapolare il dato actual ancora e farlo
rimanere visibile all'interno del programma». Oggi l'actual si vede **solo** dentro il popup che
si apre cliccando sul pallino (`openNewsEventModal`, riga 52864; riga actual riga 52889), e la
cache in localStorage **non va toccata** (banco verde che richiede il TTL di 10 minuti).

## Mappa misurata (dove le notizie si vedono oggi)

Tre punti, e solo tre (misurato, nessun altro):

1. **Pallino sul grafico** — `draw()` righe 32897-32961. Usa `date`, `impact`, `country`;
   `title` non entra nel disegno, `actual` non compare in nessuna di quelle righe.
2. **Targhetta al passaggio mouse** — `drawNewsHoverPreview()` riga 34919, chiamata da `draw()`
   righe 32968-32972 (solo con crosshair attivo). Riceve gli oggetti evento INTERI e stampa
   `paese • gravità` e `ev.title`. Nessun actual/forecast/previous.
3. **Popup al click** — `openNewsEventModal()` riga 52864 (evento singolo) e
   `openNewsClusterModal()` riga 52931 (cluster: solo colore, bandiera, ora, titolo).

**Misura chiave**: dentro `newsDotHitRects` (riga 32957) finisce l'oggetto evento intero, con
`title`, `forecast`, `previous`, `actual`. Quindi il valore, quando c'è, è già in memoria nel
punto esatto dove servirebbe disegnarlo: nessun fetch nel disegno.

**Dove nasce l'actual oggi**: dal ponte `/news/actual` (`fblNewsActualCarica` riga 52826 →
`fblNewsActualAggiornaRiga` riga 52855) e l'unico chiamante è il popup (contati: 1 chiamante
ciascuno). La tubatura esiste già ed è spenta.

## Due modi per renderlo visibile stabilmente (proposta, non decisione)

### Opzione A — riempire l'actual quando arriva il feed, e mostrarlo nella targhetta

- In `refreshNewsFeed()` (riga 54929), subito dopo `notizieArchivioAggiungi(newsEvents)`
  (riga 54943): un ciclo limitato che, per gli eventi **High/Medium già usciti e senza
  `actual`**, chiama le funzioni già esistenti `fblNewsActualDeveChiedere` +
  `fblNewsActualCarica` e scrive il risultato su `ev.actual`. L'evento del feed è lo stesso
  oggetto che finisce in `newsGrafico` e dentro `newsDotHitRects`.
- In `drawNewsHoverPreview()` (riga 34919) una riga in più: `lines.push('Actual: …')` letta
  da `ev.actual`, sincrona, zero fetch nel disegno.

**Pro**: 2 funzioni toccate invece di una nuova; il popup passa da «in attesa dalla fonte
ufficiale…» al valore vero senza seconda richiesta; il valore scende nell'archivio
(`notizieArchivioSalva` riga 55022, `act` già gestito in `notizieVoce` 55088 e
`notizieArchivioAggiungi` 55116) e risale al riavvio (righe 55148-55152): quindi **resta**.
**Contro**: tocca il feed e il disegno (le due strade più battute); con un prefetch largo si
consuma quota ponte.

### Opzione B — chiedere l'actual solo quando serve (al passaggio mouse)

- Nella targhetta, se `ev.actual` manca e l'evento è High/Medium già uscito, chiamare
  `fblNewsActualCarica(ev)` e ridisegnare la targhetta quando arriva (la cache da 10 minuti
  già protegge dalle richieste ripetute).

**Pro**: nessun consumo di quota se l'utente non passa il mouse sopra; zero cambi al feed.
**Contro**: al primo passaggio il valore non c'è (la targhetta nasce senza actual e si aggiorna
dopo); è un «aggiornamento al passaggio», meno «stabile» di A.

## Le due cautele misurate, da chiarire prima di scrivere codice

1. **Quota ponte**: `/news/actual` ha una quota giornaliera (`bridge.py` `_news_actual_quota`,
   provata da `laboratorio/ponte/test_news_actual.py`: «25 fallimenti non devono consumare
   niente», «una sola richiesta riuscita = una sola consumata»). Il prefetch dell'opzione A va
   quindi **limitato**: cosa propongo io — solo gli eventi che stanno nella finestra visibile del
   grafico, e comunque un tetto (es. 3 eventi per refresh), più il ritardo naturale del feed.
2. **Fetch senza timeout**: `fblNewsActualCarica` (riga 52838) usa `fetch` grezzo, senza
   timeout. Con il ponte spento la promessa resta appesa in `fblNewsActualInVolo` e il valore non
   arriva in quel giro. Non blocca `draw()`, ma andrebbe detto nel progetto (o sistemato,
   usando `fetchMt5WithTimeout` come fa `/news` a riga 54936).

## Cosa NON propongo

- Costruire una tabella notizie: non esiste ed è un progetto a parte (correzione del
  proprietario, R16, stato APERTO).
- Toccare la cache dell'actual e il suo TTL: c'è un banco verde che la richiede com'è.
