# Confronto decisore Python / browser

Corsa generata il 2026-12-09T09:39:10.759204+00:00 (UTC).

## Come si legge questa pagina (per chi non programma)

Questo file confronta, per ogni segnale di apertura calcolato dal sito, **due giudizi
indipendenti**: quello del browser (cosa e' successo davvero, ha aperto o no l'ordine) e
quello del secondo controllo scritto in Python (cosa avrebbe fatto lui, da solo, con le
sue regole). Serve per vedere se i due si fidano delle stesse cose o no.

- **Data/ora**: quando e' nato il segnale (ora UTC, come nei registri).
- **Asset**: lo strumento (es. XAUUSD, EURUSD).
- **Indicatore**: quale regola/strategia ha generato il segnale.
- **Direzione**: BUY (acquisto) o SELL (vendita).
- **Browser**: se il programma che gira davvero sul sito ha aperto l'ordine oppure no.
- **Python (decisore)**: se il secondo controllo, rifacendo i suoi calcoli, avrebbe
  accettato lo stesso segnale oppure lo avrebbe scartato (e con quale motivo).
- **Coincide**: **si'** quando i due sono d'accordo (entrambi aprono o entrambi scartano);
  **no** quando sono in disaccordo; **non verificabile** quando questo file non e' riuscito
  a collegare con certezza il segnale del decisore a un tentativo del browser (succede
  perche' i due registri non condividono una chiave comune: il collegamento si fa per
  asset + indicatore + orario vicino, e quando questo non basta il file lo dice invece di
  indovinare).
- **Coincide: no** NON significa che qualcosa sia stato fatto male: significa solo che le
  due regole, oggi, non danno lo stesso verdetto su quel segnale. E' materiale per capire
  come perfezionare le regole, non un allarme da solo.

**IMPORTANTE**: questo file e' **di sola lettura**. Non ha mai aperto, chiuso o modificato
nessun ordine: legge solo registri che altri programmi hanno gia' scritto su disco e mette
a confronto i numeri. Se volete cambiare qualcosa (una regola, una soglia), si cambia altrove,
non qui.


**Nessun dato ancora**: non ci sono segnali candidati da confrontare. Il periodo di osservazione non e' iniziato (o non ci sono ancora file nei registri), non e' un errore.

