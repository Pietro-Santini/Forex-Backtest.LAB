# Aperture LIVE demo — valid_bos_pullback_pb5A (una strategia alla volta)

Aggiornato: **2026-12-09T09:37:18Z** · modalita' **DRY-RUN**.

**Fonte unica della strategia attiva:** `risultati/val_live_stato.json` (`coda[0]` e `prossima_strategia`).

Metodo: **pb5 A** — primo ritest M15 in Londra 07-16 UTC, stop e target struttura, tetto stop 50 pip, rischio 0,50% equity, una posizione per segnale, nessun BE. Il vecchio pb1-0586 a lotti fissi e stop 154 pip NON e' usato.

Regola: conto **DEMO** verificato in sola lettura; in DRY-RUN **zero POST**. Nessun ordine reale, nessuna chiusura, nessuna modifica ad app/ponte.

## Strategia attiva (da val_live_stato.json)


## Parametri metodo A applicati

| Parametro | Valore |
|---|---|
| tf | M15 |
| metodo | A |
| sessione | londra |
| sessione_utc_da | 7 |
| sessione_utc_a | 16 |
| primo_ritest | True |
| stop_tipo | struttura |
| target_tipo | struttura |
| tp1modo | app |
| cap_stop_pip | 50.0 |
| rischio_pct | 0.5 |
| gestione | nessuna |
| lotti_fissi | False |

## Corsa

- **Fonte segnali:** GET /live/opportunita (ok:true)
- **Dettaglio fonte:** {"endpoint": "http://127.0.0.1:8000/live/opportunita", "ok": true, "aggiornato_utc": "2026-12-09T09:36:02Z", "conteggio_dichiarato": 29}
- **Verifica DEMO iniziale:** OK
- **Controlli conto:** {"login": "10013846026", "server": "MetaQuotes-Demo", "trade_mode": 0, "reale": false, "login_atteso": "10013846026", "server_atteso": "MetaQuotes-Demo", "equity": 4616.88, "balance": 4650.96, "valuta": "EUR"}
- **Motivi blocco:** nessuno
- **Blocchi strategia/metodo:** ['val_live_stato.json non leggibile: strategia attiva sconosciuta, tutto bloccato', "pb5_report.md non dichiara piu' 'Scelto: metodo A, tetto stop 50 pip'", "pb5_report.md non dichiara piu' 'TF M15'", "pb5_report.md non dichiara piu' 'sessione Londra 07-16 UTC'", "pb5_report.md non dichiara piu' 'primo ritest'", "pb5_report.md non dichiara piu' 'stop e target struttura'", 'pb5_report.md non dichiara piu\' "0.5% dell\'equity corrente"', "pb5_report.md non dichiara piu' 'una posizione alla volta'", 'pb1_report.md non conferma la regola di ingresso pb1-0586 con tp1modo=app']
- **Chiamate POST:** 0

## Conteggi

| Misura | Valore |
|---|---:|
| segnali_esaminati | 29 |
| formazioni_viste | {'premium_discount': 27, 'displacement': 2} |
| segnali_idonei_metodo_A | 0 |
| candidati_dry_run | 0 |
| aperture_inviate_ora | 0 |
| non_inviati | 29 |
| aperture_totali_registro | 0 |
| posizioni_aperte_strategia | 0 |
| slot_disponibili | 5 |
| trade_chiusi_con_pl | 0 |
| trade_chiusi_requisito | 30 |
| esiti_aggiornati | 0 |
| pl_non_leggibili | 0 |
| chiamate_post | 0 |

## Aperture registrate

Nessuna apertura: zero ticket registrati in questa corsa.

## Segnali esaminati e motivi

| ID segnale | Asset | TF | Formazione | Ora UTC | Idoneo A | Esito | Motivo |
|---|---|---|---|---|---|---|---|
| 67d6e5b9bb66 | US500 | M30 | premium_discount | 2026-12-09T09:36:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M30' diverso da M15 richiesto dal metodo A; STOP 403.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| 1ef46e4f6b80 | US500 | H1 | premium_discount | 2026-12-09T09:36:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'H1' diverso da M15 richiesto dal metodo A; STOP 423.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 2e1a54cf254e | US30 | M15 | premium_discount | 2026-12-09T09:35:32Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 2757.14 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso; sizing sotto lo |
| 3275424c439f | US30 | M5 | premium_discount | 2026-12-09T09:35:32Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 2029.29 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| 8efcb0074d7e | US500 | M15 | premium_discount | 2026-12-09T09:35:32Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 502.43 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso; sizing sotto lot |
| 80acf9631b99 | US500 | M5 | premium_discount | 2026-12-09T09:35:32Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 439.86 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| e74b482d23a7 | XAUUSD | M5 | premium_discount | 2026-12-09T09:33:20Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 227.11 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| d850c8561872 | XAUUSD | M15 | premium_discount | 2026-12-09T09:30:19Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 665.27 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso |
| 1e88db1a5050 | XAUUSD | H1 | premium_discount | 2026-12-09T09:30:07Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'H1' diverso da M15 richiesto dal metodo A; STOP 668.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 12e6f6a39c68 | XAUUSD | M30 | premium_discount | 2026-12-09T09:30:01Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M30' diverso da M15 richiesto dal metodo A; STOP 561.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| c08a56b1e9ad | US500 | M5 | premium_discount | 2026-12-09T09:30:01Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 465.14 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| b3175f0337d4 | US30 | M5 | premium_discount | 2026-12-09T09:28:12Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 629.29 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| a8ebbff691ab | US500 | M5 | premium_discount | 2026-12-09T09:25:04Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 84.71 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il  |
| 3bcff800f01e | US30 | M15 | premium_discount | 2026-12-09T09:24:40Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 2855.71 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso; sizing sotto lo |
| 504b39c5e386 | US500 | M5 | premium_discount | 2026-12-09T09:20:57Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 110.43 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 693253729ee4 | XAGUSD | M15 | displacement | 2026-12-09T09:20:57Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; gia' scartata dal monitor: controlli non superati: passo_04 |
| ac6c3c21544a | US30 | M5 | premium_discount | 2026-12-09T09:20:27Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 495.71 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| b28bd13f5f08 | XAUUSD | M5 | premium_discount | 2026-12-09T09:20:15Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 327.33 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 1985245b959e | US500 | M15 | premium_discount | 2026-12-09T09:19:42Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 340.86 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso; sizing sotto lot |
| 61f5462e9505 | US30 | M5 | premium_discount | 2026-12-09T09:17:25Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 1915.71 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| fe12137d1872 | XAUUSD | M15 | displacement | 2026-12-09T09:15:03Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; gia' scartata dal monitor: controlli non superati: passo_04; STOP 2698.67 pip OLTRE il tetto di 50 pip del metodo A: NON AP |
| 29b0c21693c2 | XAUUSD | M15 | premium_discount | 2026-12-09T09:15:03Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 270.67 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso |
| aec90316a1ca | XAUUSD | M5 | premium_discount | 2026-12-09T09:15:03Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 212.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 781cc3c65609 | US500 | M5 | premium_discount | 2026-12-09T09:15:03Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 219.43 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| f6dec4247dca | US500 | M5 | premium_discount | 2026-12-09T09:13:12Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 206.71 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 7558f9911376 | XAUUSD | M5 | premium_discount | 2026-12-09T09:10:04Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 225.54 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| e243f94b351e | US30 | M30 | premium_discount | 2026-12-09T09:07:49Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M30' diverso da M15 richiesto dal metodo A; STOP 103.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| 8774f5f7a214 | US30 | H1 | premium_discount | 2026-12-09T09:07:49Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'H1' diverso da M15 richiesto dal metodo A; STOP 103.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| f18743aa7447 | US30 | M15 | premium_discount | 2026-12-09T09:07:32Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 877.14 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso; sizing sotto lot |

## Stato del campione

- **Verdetto:** CAMPIONE INSUFFICIENTE (0/30 trade chiusi con P/L leggibile)
- Il P/L non leggibile non viene mai conteggiato come zero.
