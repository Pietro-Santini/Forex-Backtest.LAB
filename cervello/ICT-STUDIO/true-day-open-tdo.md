# Studio ICT — True Day Open (TDO): il livello di apertura a mezzanotte New York

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeRnpcGktJI/, titolo vero "ICT True Day Open" (7 slide), pubblicato
il 9 ottobre 2026, letto per intero il 1 dicembre 2026. Nota: un commentatore (vahan_yeritsyan)
contesta nei commenti che il TDO sia le 00:00 New York, sostenendo che sia le 18:00 New York —
il post stesso definisce esplicitamente TDO come "00:00 New York Open", quindi qui riporto la
definizione data dal post, segnalando il disaccordo nei commenti come incertezza da verificare.

## 1. Definizione: TDO è il prezzo di apertura a mezzanotte New York

Il True Day Open (TDO) è, secondo il post, il prezzo a cui apre la giornata di trading secondo
l'orario di New York (00:00 NY) — un livello di riferimento distinto dall'apertura della sessione
di Londra o da mezzanotte UTC. È descritto come "un livello chiave giornaliero che i trader usano
per inquadrare direzione intraday, bias e possibili setup".

**Perché serve**: `analista_ict.py` non ha oggi un concetto di "apertura del giorno secondo il
fuso orario di New York" distinto dalla semplice apertura della candela daily nel dataset (che
dipende dal fuso orario del broker/dataset usato) — se i dati MT5 del progetto non sono già
allineati a mezzanotte New York, calcolare un TDO corretto richiederebbe convertire l'orario
della serie storica al fuso NY prima di individuare l'apertura giornaliera.

## 2. Perché conta: il prezzo tende ad "allontanarsi" dal TDO e poi tornarci

Regola operativa: "se il prezzo si allontana con decisione dal TDO, tienilo d'occhio come
possibile pull-back (ritorno) più avanti nella sessione". Lo schema mostra un movimento che parte
subito dopo il TDO in una direzione (qui rialzista, triangolo ascendente), raggiunge un massimo,
poi inverte e ritorna verso il livello del TDO. Il TDO funziona quindi sia come riferimento
direzionale iniziale sia come possibile target di ritracciamento successivo.

## 3. TDO come filtro di bias: sweep + reclaim/reject

La slide "TDO as Your Daily Directional Guide" formalizza due pattern specchiati:
- **Bias rialzista**: il prezzo spazza (sweep) sotto il TDO e poi lo "riconquista" tornando sopra
  (Reclaim) → long.
- **Bias ribassista**: il prezzo spazza sopra il TDO e viene respinto tornando sotto (Reject) →
  short.

Questo è lo stesso principio sweep→conferma già noto al progetto (`liquidity_sweep()`), qui
applicato specificamente al livello TDO invece che a uno swing high/low strutturale.

**Perché serve**: nessuna novità nel meccanismo di rilevamento, ma manca al progetto il livello
TDO stesso come riferimento su cui applicare `liquidity_sweep()` — oggi gli sweep vengono
verificati sui massimi/minimi strutturali, non su un livello calendario come l'apertura
giornaliera NY.

## 4. Setup operativo: liquidità prima, FVG/OB/PD Array come conferma, TDO come riferimento

Ultima regola: "Liquidity First. Entry Second. Lascia che il prezzo raid la liquidità sopra o
sotto il TDO, poi usa FVG, OB e PD Array per confermare il setup." Conferma, senza aggiungere
elementi nuovi, la sequenza sweep→conferma→ingresso già nota, con il TDO nel ruolo di livello di
riferimento per individuare quale liquidità (sopra o sotto) sia rilevante quel giorno.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Valutare una funzione `true_day_open(serie_storica, fuso_orario_ny)` che calcoli il prezzo di
apertura della candela corrispondente a mezzanotte New York per ogni giorno della serie storica
(gestendo l'eventuale differenza di fuso tra i dati MT5 e New York, incluso il cambio ora
legale/solare), per poi applicare `liquidity_sweep()` su quel livello specifico invece che solo
sugli swing strutturali — da verificare prima con dati reali se il TDO è effettivamente le 00:00
NY o le 18:00 NY come sostenuto nei commenti, perché la definizione cambia la funzione.
