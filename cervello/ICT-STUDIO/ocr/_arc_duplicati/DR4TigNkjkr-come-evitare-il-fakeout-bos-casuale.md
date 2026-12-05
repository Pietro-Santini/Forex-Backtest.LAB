# Come evitare il fakeout — l'errore del BOS casuale

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post pubblico della pagina Instagram
**@ict**, ID `DR4TigNkjkr`. Caption del post: «How to avoid a fakeout».
Metodo: **screenshot di ogni slide + lettura diretta dell'immagine** (nessun caption copiato,
nessuna stringa cercata nel sorgente). Nessuna immagine nel repo.
Nota tecnica: la pagina permalink restituiva HTTP 429 (rate limit); slides lette dalla versione
`/embed/captioned/` dello stesso post, che mostra le stesse immagini.

Fonte: https://www.instagram.com/p/DR4TigNkjkr/ — 2 slide lette per intero il 5 dicembre 2026.

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «AVOID FAKEOUT» — firma `@ICT`. (Immagine: uomo in cappotto e cappello
  che guarda un drago/creatura tra le nuvole, candele in trasparenza.)
- **Slide 2 (l'errore da evitare)**: «MOST TRADERS
  ENTER long at a RANDOM Break of Structure»
  (Grafico: candele verso l'alto, rettangolo **FVG** in grigio, rettangolo verde chiaro =
  guadagno teorico, rettangolo rosa = perdita, freccia con «Forced Buy» che punta allo stop.)

## Cosa significa (regola negativa)

Il post **non** dice come entrare: dice come si sbaglia. La regola si ricostruisce per negazione:

1. **Entrare long su un BOS "casuale" (random)** è l'errore. "Random" = un Break of Structure che
   non è qualificato: nessun liquidity grab prima, nessun FVG lasciato indietro, nessun ordine
   superiore che lo conferma.
2. Nel grafico: il prezzo sale, crea un FVG, poi ritraccia **dentro** il FVG. L'ingresso forzato
   lì ("Forced Buy") viene poi coperto: il rettangolo rosa (perdita) è molto più grande del
   rettangolo verde (guadagno atteso). Il rischio è sproporzionato.
3. Invalidazione implicita: se il BOS non ha alle spalle una qualifica (sweep della liquidità,
   FVG, displacement), l'ingresso è un fakeout.

## Timeframe / sessione

- **Nessun timeframe né sessione indicati.** Il grafico è schematico, senza scale. Da fissare in
  laboratorio.

## Cosa misurare / come verificarlo

- Metrica centrale: **rapporto rischio/rendimento degli ingressi su BOS non qualificato** vs
  quelli su BOS qualificato (sweep + FVG + displacement).
- Definizione operativa di "BOS casuale" da testare: BOS senza sweep del BSL/SSL nei N periodi
  precedenti, oppure BOS senza FVG lasciato nella gamba.
- Con i dati esistenti: per ogni ingresso long/short etichettare (a) c'era sweep prima? (b) c'era
  FVG? (c) c'era displacement? e misurare win-rate e R medio per ciascuna combinazione.

## Collegamento ai moduli / altri studi

- È l'opposto esatto di `DSAXQ7tkk0W-ssl-bsl-liquidity-grab-entry-module.md` (stesso blocco, stessa
  data): quello dice "aspetta lo sweep", questo dice "se non lo fai, ecco il fakeout".
- `fakeout-candle-body-close.md` (fakeout sulla chiusura della candela),
  `order-block-choch-entry-model.md` (BOS vs CHoCH),
  `liquidity-imbalance-step-by-step-1min.md`.
- Traduzione pratica: un ingresso ammesso solo se passa il filtro "BOS qualificato" — sweep +
  FVG + direzione allineata al bias del timeframe superiore.