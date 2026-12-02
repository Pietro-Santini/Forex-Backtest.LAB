# Studio ICT — CRT applicato a Daily→M15: criterio preciso di chiusura dentro il corpo

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/Da0LWjQCsM1/, titolo vero "D1 Bullish CRT Entry Model" (6 slide),
pubblicato il 15 luglio 2026, letto per intero il 2 dicembre 2026.

## Il modello: CRT (Candle Range Theory) applicato alla coppia Daily→M15

Stesso principio CRT già noto (candela di riferimento che genera Accumulation→Manipulation→
Distribution), qui applicato specificamente alla coppia di timeframe Daily→M15 (coerente con la
tabella delle coppie corrette in `timeframe-alignment-tabella-coppie.md`, dove Daily-1H e non
Daily-M15 era indicata — da notare la discrepanza, il CRT sembra più flessibile della tabella
rigida).

## Elemento nuovo e preciso: il criterio di validazione dello sweep giornaliero

Il punto specifico non ancora visto altrove: "il primo passo è aspettare uno sweep della candela
giornaliera seguito da una chiusura dentro il corpo del giorno precedente" ("close within the
previous day's body"). Nello schema: una candela daily ribassista (rossa) viene seguita da una
candela daily verde la cui chiusura rientra **dentro il corpo** (non solo dentro il range con
stoppino) della candela rossa precedente — criterio più stringente del semplice "sweep del
minimo/massimo del giorno prima" già noto: qui serve anche che la candela successiva richiuda
dentro il **corpo**, non solo dentro l'intero range (corpo+stoppini) della candela precedente.

**Perché serve**: `analista_ict.py` ha `liquidity_sweep()` che probabilmente verifica lo sweep di
un livello (massimo/minimo), ma questo criterio aggiuntivo — "la candela successiva chiude dentro
il CORPO (non il range) della candela sweppata" — è più specifico e non ancora codificato.
Diverso anche dal criterio "chiusura di corpo oltre lo swing" di `fakeout-candle-body-close.md`
(che riguarda la candela che rompe), qui riguarda invece dove richiude la candela SUCCESSIVA
rispetto al corpo di quella precedente.

## Il resto della sequenza (nessuna novità)

Dopo lo sweep validato, si individua il POI (Point of Interest, zona OB/FVG) nella candela
daily di distribuzione, si scende a M15 e si aspetta una conferma di Market Structure Shift
rialzista su quel timeframe prima di entrare — stessa sequenza multi-timeframe sweep→POI→MSS LTF
già nota da `modelli-ingresso-4-ore.md` e `modelli-multi-timeframe-cisd-reversal-entry.md`.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Aggiungere a `liquidity_sweep()` (o come controllo separato) un parametro opzionale che verifichi
non solo che la candela successiva chiuda "dentro il range" della candela sweppata, ma
specificamente **dentro il corpo** di quella candela — un criterio di validazione più stringente
da applicare quando il CRT è usato sul timeframe Daily.
