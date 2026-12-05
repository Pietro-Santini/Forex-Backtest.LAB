# SSL / BSL Liquidity Grab — il modulo d'ingresso da aspettare

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post pubblico della pagina Instagram
**@ict**, ID `DSAXQ7tkk0W`. Caption del post: «One of the best entry module - Must Learn.»
Metodo: **screenshot di ogni slide + lettura diretta dell'immagine** (nessun caption copiato,
nessuna stringa cercata nel sorgente). Nessuna immagine nel repo.
Nota tecnica: la pagina permalink restituiva HTTP 429 (rate limit); slides lette dalla versione
`/embed/captioned/` dello stesso post, che mostra le stesse immagini.

Fonte: https://www.instagram.com/p/DSAXQ7tkk0W/ — 2 slide lette per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «ONE OF THE BEST ENTRY MODULE» — firma `@ICT`. (Immagine: monaco con
  torcia che sale scale di pietzza, iscritte "CLIMB / AND CLIMB" sui gradini, pioggia, candele in
  trasparenza.)
- **Slide 2 (regola)**: «SSL / BSL LIQUIDITY GRAB
  Wait for price to take out BSL / SSL.

  If it does not then we have no trade at that time.»
  (Grafico: movimento a V, linea tratteggiata orizzontale ethettata **SSL** sotto l'ultimo minimo,
  freccia che scende sotto la linea.)

## Regola operativa (una sola, ma secca)

1. **Aspettare che il prezzo prenda (sfondi) il BSL o l'SSL** — cioè che il massimo/minimo estremo
   venga *ripreso* oltre la linea. Il "liquidity grab" è proprio questo: la rottura oltre il
   Buy/Sell Side Liquidity.
2. **Se la liquidità non viene presa, non c'è trade**: "we have no trade at that time". È una
   regola di **attesa**, non di entrata: niente ingresso "a caso" sul livello.

Invalidazione: il mancato sweep del BSL/SSL invalida il setup in quel momento. Non è detto che il
setup sia morto per sempre: è morto *in quel momento* — la regola è di aspettare, non di annullare.

## Timeframe / sessione

- **Il post non indica nessun timeframe né sessione.** Nessun M15/H1, nessuna killzone nominata.
  Da fissare in laboratorio.
- Nota: il grafico è schematico (tre gambe a V), quindi non è ancorato a un'unità di tempo.

## Cosa misurare / come verificarlo

- Metrica base: quanti setup hanno avuto lo **sweep del BSL/SSL** e quanti no, e il tasso di
  successo prima e dopo lo sweep.
- Verifica della regola dell'attesa: entrare solo dopo lo sweep vs entrare "a caso" (come nella
  slide 1 del post successivo, `DR4TigNkjkr`, che mostra l'errore opposto).
- Misurabile subito con i dati esistenti: per ogni segnale, registrare se il prezzo ha superato
  l'SSL/BSL nell'arco della finestra operativa, e se il trade sarebbe stato preso comunque.

## Collegamento ai moduli / altri studi

- `liquidity-sweep-and-run.md` (sweep + run: stessa idea, con la direzione del run),
  `liquidity-hunt-before-bos.md` (caccia alla liquidità prima del BOS),
  `mss-valido-quattro-criteri.md` (MSS valido),
  `fake-reversals-liquidity-trap-conferme.md`.
- Il post `DR4TigNkjkr` (stesso blocco) mostra esattamente l'errore da evitare: entrare long su un
  BOS casuale senza liquidity grab.
- Traduzione pratica nel codice: prima di qualsiasi ingresso, verificare che il massimo/minimo
  estremo precedente sia stato oltrepassato (equivalente del "sweep").