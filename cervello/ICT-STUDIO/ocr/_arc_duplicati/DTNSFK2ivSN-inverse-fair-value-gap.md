# Inverse Fair Value Gap (IFVG): definizione e tre criteri di identificazione

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), 8 slide, pubblicato
**7 gennaio 2026** (data verificata: `taken_at` 2026-01-07 e alt-text delle immagini
"Photo by Inner Circle Trader on January 07, 2026").
**Estrazione per scansione immagine** (screenshot di ogni slide + lettura diretta dell'immagine):
nessuna immagine salvata nel repo, nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DTNSFK2ivSN/ — carousel di **8 slide** (verificato:
`carousel_media_count` = 8 e 8 puntini), slide 1..8 lette per intero il 5 dicembre 2026.
Titolo del caption: «📊 Inverse Fair Value Gap — Follow @ict for Real & Raw Trading knowledge».

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «INVERSE FAIR VALUE GAP (IFVG)» — firma `@ICT`.
- **Slide 2 — INVERSE FAIR VALUE GAP (IFVG)**, sottotitolo «Also called Reverse FVG.»:
  «IFVG is a Fair Value Gap that is initially disrespected, but then price comes back to it as a
  reverse FVG.»
  Grafico: discesa con FVG rialzista, zona grigia etichettata «IFVG» più in basso.
- **Slide 3 (titolo-di-sezione)**: «HOW TO IDENTIFY AN IFVG» — firma `@ICT`, nessun testo
  teorico.
- **Slide 4 — HOW TO IDENTIFY AN IFVG**, sottotitolo «A bearish FVG is formed that should be
  respected.»: due FVG in sequenza su una discesa, entrambi etichettati «FVG».
- **Slide 5 — HOW TO IDENTIFY AN IFVG**, sottotitolo «Price violates that Fair Value Gap.»:
  il prezzo attraversa e chiude dentro/al di sotto del secondo FVG.
- **Slide 6 — HOW TO IDENTIFY AN IFVG**, sottotitolo «Once price comes back to that FVG, it is
  now called IFVG.»: ritorno dentro la zona grigia etichettata «IFVG» con la freccia
  «Buy Here!».
- **Slide 7 — HOW TO IDENTIFY AN IFVG**, sottotitolo «Price should respect that IFVG and go
  higher.»: risalita che rispetta la zona IFVG (to ripreso al rialzo).
- **Slide 8 (chiusura)**: «FOLLOW @ICT / FOR MORE KNOWLEDGE».

## Regole operative (la sequenza in 4 passi, uno per slide)

1. **Si forma un FVG che "dovrebbe essere rispettato"** (nello slide 4: FVG ribassisti in
   discesa). È il punto di partenza: un imbalance normale.
2. **Il prezzo lo viola** (slide 5): attraversa il vuoto e chiude dall'altra parte. Da questo
   momento il livello **non è più un FVG valido**.
3. **Il ritorno trasforma il livello in IFVG** (slide 6): quando il prezzo torna su quel FVG
   violato, la zona si chiama **Inverse FVG / Reverse FVG** e diventa la zona operativa
   («Buy Here!» nello slide 6).
4. **L'IFVG deve essere rispettato e il prezzo deve proseguire** nella direzione attesa
   (slide 7: «go higher»). Il ritorno tocca la zona e riparte.

Quindi: **FVG → violazione → ritorno sul FVG violato = IFVG → reazione**. La direzione attesa
è opposta a quella del "dovrebbe essere rispettato" iniziale: un FVG ribassista violato al rialzo
diventa un IFVG rialzista (caso del carousel).

## Invalidazioni / cosa scarta

- FVG **mai violato**: resta un FVG normale, non diventa IFVG. L'ingresso «Buy Here» non ha
  ragion d'essere.
- Violazione **senza ritorno**: se il prezzo non torna sulla zona, non c'è segnale (si aspetta,
  non si anticipa).
- Ritorno che **non produce reazione** (il prezzo attraversa di nuovo l'IFVG): l'ipotesi di
  rispetto cade; il post la dà per esito atteso ma non garantito.
- Il post **non** indica simboli, timeframe operativo, orari/sessione, dimensione, stop, target,
  numero di trade: è una definizione + un criterio di identificazione.

## Timeframe / sessione

- **Nessun timeframe dichiarato** e **nessuna sessione/killzone** nominata. Le grafiche sono
  candele senza asse temporale; nessuna coppia (lower/upper) indicata.
- Da fissare in laboratorio: su quale timeframe cercare l'IFVG, e se la "violazione" vada misurata
  sulla chiusura di candela o sul semplice tocco del livello.

## Cosa misurare / come verificarlo

- Definire operativamente i tre eventi e contare le occorrenze:
  (a) FVG formato, (b) chiusura oltre il bordo opposto del FVG (violazione),
  (c) ritorno sul bordo originario.
- Metrica proposta: su 100 FVG violati, quanti producono reazione al ritorno entro N barre
  (l'IFVG "rispettato") e quanti vengono attraversati di nuovo.
- Separare rialzista/ribassista: il caso del carousel è un FVG ribassista violato al rialzo;
  misurare se lo speculare si comporta allo stesso modo.
- Misurare **quanto deve avanzare** il prezzo dentro l'IFVG perché il segnale sia valido (to
  del bordo? metà zona? chiusura nella zona?) — il post dice solo «comes back».

## Collegamento ai moduli / altri studi

- FVG e IFVG: `quattro-usi-fvg-e-ifvg.md` (che già cita l'IFVG), `fvg-livelli-fill-ce-iofed.md`,
  `come-usare-fvg-bisi-sibi.md`, `fvg-setup-bias-premium-discount-m15.md`,
  `DUlErY2kibh-the-best-fair-value-gap-complete-guide.md`.
- Violazioni di livello e falsi movimenti: `liquidity-sweep-and-run.md`,
  `fake-reversals-liquidity-trap-conferme.md`, `true-day-open-tdo.md`.
- Grasso nel codice: oggi `fvg_detector()` elenca gli FVG ma non tiene traccia della
  **violazione** (chiusura oltre il bordo opposto). Aggiungere un flag "violato" e un flag
  "ritorno dopo violazione" è il pezzo che trasforma l'elenco FVG in segnale IFVG.