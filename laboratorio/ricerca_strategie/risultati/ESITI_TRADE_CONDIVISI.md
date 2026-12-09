# ESITI TRADE CONDIVISI — file unico

Generato il 2026-12-09T09:01:10.227530+00:00. **0 trade chiusi** su conto demo. Questo è il file da leggere per capire vincite, perdite e motivazioni; è anche leggibile dagli altri agenti del progetto tramite `ESITI_TRADE_CONDIVISI.json`.

> ⚠️ **QUESTO FILE NON È UNA MISURA.** Le sorgenti non c'erano o erano vuote, quindi il numero di trade qui sopra NON significa «nessuna operazione»: significa «non misurato». Motivi:

> - SORGENTE MANCANTE: uscita1_posizioni_chiuse.json non esiste, quindi questo file NON e' una misura: e' l'assenza di una misura. Non leggere 'conteggio_trade' come 'zero trade'. Causa tipica: il terminale MT5 e' collegato a un conto diverso da quello su cui sono state eseguite le operazioni, quindi i passi che producono uscita1_posizioni_chiuse.json non trovano storico.
> - SORGENTE MANCANTE: uscita2_regole.json non esiste, quindi questo file NON e' una misura: e' l'assenza di una misura. Non leggere 'conteggio_trade' come 'zero trade'. Causa tipica: il terminale MT5 e' collegato a un conto diverso da quello su cui sono state eseguite le operazioni, quindi i passi che producono uscita2_regole.json non trovano storico.

## Regole

- Solo conto demo, nessun ordine inviato da questo file.
- Ogni dato mancante è dichiarato «dato non disponibile»: nessun valore inventato.
- Le zone di liquidità e le conferme ICT sono **ricostruite post-hoc** dalle candele M1: sono proxy dichiarati, non motivi ufficiali del broker.
- L'RR iniziale è affidabile solo quando indicato; controllare il campo `rr_affidabilita`.

## Riepilogo misurato


## Dettaglio per trade

## Apprendimento continuo condiviso con le altre intelligenze

- Generato: 2026-12-09T09:01:04Z.
- Dichiarazione: Sola lettura: nessun ordine, nessuna modifica di stop/target, nessuna chiusura, nessuna pubblicazione. Ogni dato mancante è dichiarato..
- Apprendimento: {'campione_chiuse': 0, 'campione_tutte_righe': 0, 'escluse_aperte': 0, 'pnl_netto_medio_eur': 'dato non disponibile', 'win_rate_pct': 'dato non disponibile', 'sl_count': 0, 'tp_count': 0, 'frequenza_sl_pct': 'dato non disponibile', 'frequenza_sl_campione': 0, 'regole_uscita2': [], 'regola_migliore_dichiarata': None, 'classifica_tecniche_mercato1': {}, 'regimi_mercato2': {}, 'per_asset_direzione_sessione': {}, 'nota_guardia_esito': 'win rate e campione calcolati solo su righe chiuse; le APERTE sono escluse dal denominatore'}.

- Per gli agenti: Questo file è uno snapshot: rileggere le fonti e rieseguire `python laboratorio/ricerca_strategie/ml_post_trade.py`; se la firma delle fonti non cambia il file non viene riscritto.
- Per gli agenti: Usare `snapshot.firma_sorgenti` per capire se i numeri sono aggiornati; non fidarsi dell'orario del file se la firma è vecchia.
- Per gli agenti: Le motivazioni di apertura sono attribuzioni con prezzi coerenti oppure ricostruzioni dichiarate: controllare sempre `strategia.fonte_attribuzione` prima di usarle.
- Per gli agenti: Le analisi M1/M5/M15 usano solo candele reali lette dal ponte. Eventi, MFE/MAE e validazione sono misurati fino alla chiusura; i campi `*_post_mortem` e `barre_dopo_chiusura` descrivono cosa è accaduto dopo, senza influenzare le proposte di stop/TP.
- Per gli agenti: La stima di finire a SL è una frequenza su trade chiusi, non una previsione: leggere sempre `campione` e `livello`.
- Per gli agenti: Nessun numero in questo file è un ordine: il proprietario decide; questo modulo non scrive su /order, non modifica stop/target e non chiude posizioni.
- Per gli agenti: Per aggiungere una nuova prova, aggiungere un caso a `--selftest` e misurare il comportamento, non cercare una stringa nel sorgente.
- Limite: Campione di trade chiusi breve (fine novembre 2026): le frequenze sono descrittive, non statisticamente robuste.
- Limite: SL/TP dei trade chiusi non sono esposti dallo storico: dove presenti sono ultimi valori noti o proxy dichiarati, non i valori iniziali.
- Limite: OPPORTUNITA_LIVE.json copre una finestra limitata: per molte posizioni la strategia resta 'dato non disponibile'.
- Limite: I costi sono il modello dichiarato del progetto (1 pip/lato + 1,50 EUR/lotto per lato), non il costo effettivo del broker.
- Limite: Molti trade chiusi sono durati meno di 3 minuti: la finestra post-mortem di 60 barre M1 serve proprio a vedere cosa è accaduto dopo; `barre_dopo_chiusura` dichiara quante barre sono successive all'uscita.
- Limite: Le classifiche mercato1_* e i regimi mercato2_* sono studi pregressi con data dichiarata, non misure prese in questa corsa.
- Limite: Nessun orario del broker viene mostrato come orario delle candele: si usa quanto restituisce /history con `utc_offset_seconds_applied` dichiarato.

## Indicazioni per gli altri agenti

- Usare 'classifica_validazione' e 'ragioni' per capire perché un trade ha vinto o perso.
- Non usare 'rr_iniziale_stimato' senza controllare 'rr_affidabilita'.
- Confrontare 'esito_se_be' e 'esito_se_stop_profit' prima di proporre lo spostamento dello stop.
- Aggiornare questo file con esiti reali dopo ogni chiusura, non con deduzioni.

## Limiti dichiarati

- SORGENTE MANCANTE: uscita1_posizioni_chiuse.json non esiste, quindi questo file NON e' una misura: e' l'assenza di una misura. Non leggere 'conteggio_trade' come 'zero trade'. Causa tipica: il terminale MT5 e' collegato a un conto diverso da quello su cui sono state eseguite le operazioni, quindi i passi che producono uscita1_posizioni_chiuse.json non trovano storico.
- SORGENTE MANCANTE: uscita2_regole.json non esiste, quindi questo file NON e' una misura: e' l'assenza di una misura. Non leggere 'conteggio_trade' come 'zero trade'. Causa tipica: il terminale MT5 e' collegato a un conto diverso da quello su cui sono state eseguite le operazioni, quindi i passi che producono uscita2_regole.json non trovano storico.
