# Aperture LIVE demo — valid_bos_pullback_pb5A (una strategia alla volta)

Aggiornato: **2026-12-09T09:01:14Z** · modalita' **DRY-RUN**.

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
- **Dettaglio fonte:** {"endpoint": "http://127.0.0.1:8000/live/opportunita", "ok": true, "aggiornato_utc": "2026-12-09T09:00:02Z", "conteggio_dichiarato": 30}
- **Verifica DEMO iniziale:** FALLITA — tutto bloccato
- **Controlli conto:** {"login": "1515430247", "server": "FTMO-Demo", "trade_mode": 0, "reale": false, "login_atteso": "10013846026", "server_atteso": "MetaQuotes-Demo", "equity": 9620.31, "balance": 9590.28, "valuta": "EUR"}
- **Motivi blocco:** ["login '1515430247' diverso da quello demo atteso 10013846026", "server 'FTMO-Demo' diverso da quello demo atteso MetaQuotes-Demo"]
- **Blocchi strategia/metodo:** ['val_live_stato.json non leggibile: strategia attiva sconosciuta, tutto bloccato', "pb5_report.md non dichiara piu' 'Scelto: metodo A, tetto stop 50 pip'", "pb5_report.md non dichiara piu' 'TF M15'", "pb5_report.md non dichiara piu' 'sessione Londra 07-16 UTC'", "pb5_report.md non dichiara piu' 'primo ritest'", "pb5_report.md non dichiara piu' 'stop e target struttura'", 'pb5_report.md non dichiara piu\' "0.5% dell\'equity corrente"', "pb5_report.md non dichiara piu' 'una posizione alla volta'", 'pb1_report.md non conferma la regola di ingresso pb1-0586 con tp1modo=app']
- **Chiamate POST:** 0

## Conteggi

| Misura | Valore |
|---|---:|
| segnali_esaminati | 30 |
| formazioni_viste | {'premium_discount': 28, 'displacement': 2} |
| segnali_idonei_metodo_A | 0 |
| candidati_dry_run | 0 |
| aperture_inviate_ora | 0 |
| non_inviati | 30 |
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
| 048584a7ef71 | XAUUSD | M15 | displacement | 2026-12-09T09:00:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; gia' scartata dal monitor: controlli non superati: passo_04; STOP 2222.41 pip OLTRE il tetto di 50 pip del metodo A: NON AP |
| 95b1d085c9bb | XAUUSD | H1 | premium_discount | 2026-12-09T09:00:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'H1' diverso da M15 richiesto dal metodo A; STOP 673.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 2b712df0129e | US500 | M15 | premium_discount | 2026-12-09T09:00:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 286.64 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso |
| fe652f75ee19 | US500 | M30 | premium_discount | 2026-12-09T09:00:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M30' diverso da M15 richiesto dal metodo A; STOP 153.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| 4e76dd808238 | US500 | H1 | premium_discount | 2026-12-09T09:00:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'H1' diverso da M15 richiesto dal metodo A; STOP 153.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 6f38ac962077 | US500 | M5 | premium_discount | 2026-12-09T09:00:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 133.14 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| c9d88613c322 | US30 | M15 | premium_discount | 2026-12-09T08:57:27Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 2154.30 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso; sizing sotto lo |
| 2e8431179e1f | US30 | M5 | premium_discount | 2026-12-09T08:55:31Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 528.57 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 4971f6f4198d | US500 | M15 | premium_discount | 2026-12-09T08:55:31Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 322.36 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso |
| 1177abdfca34 | XAUUSD | M5 | premium_discount | 2026-12-09T08:55:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 318.43 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| f1fb8c516100 | US500 | M5 | premium_discount | 2026-12-09T08:55:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 232.86 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 1f5e02df5096 | US500 | M5 | premium_discount | 2026-12-09T08:50:15Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 204.57 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| f522db9e6fea | XAUUSD | M5 | premium_discount | 2026-12-09T08:50:04Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 282.47 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| b503114afaf9 | US500 | H1 | premium_discount | 2026-12-09T08:49:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'H1' diverso da M15 richiesto dal metodo A; STOP 253.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 5a3294af97f1 | US500 | M5 | premium_discount | 2026-12-09T08:47:33Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 203.86 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| d4d5bfcf29aa | XAUUSD | M15 | displacement | 2026-12-09T08:45:00Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; gia' scartata dal monitor: controlli non superati: passo_04; STOP 1860.37 pip OLTRE il tetto di 50 pip del metodo A: NON AP |
| 2718377c1279 | XAUUSD | M15 | premium_discount | 2026-12-09T08:45:00Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 191.37 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso |
| a5569c62170d | XAUUSD | M5 | premium_discount | 2026-12-09T08:45:00Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 127.03 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| f4de1cf7703e | US500 | M5 | premium_discount | 2026-12-09T08:43:08Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 205.71 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| b7e372dcd4c8 | XAUUSD | M5 | premium_discount | 2026-12-09T08:40:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 348.29 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| c4b79146aa50 | US30 | M5 | premium_discount | 2026-12-09T08:38:04Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 1440.71 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| af75cb95f182 | US500 | M5 | premium_discount | 2026-12-09T08:38:04Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 188.43 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| cf7888d0c346 | XAUUSD | M15 | premium_discount | 2026-12-09T08:37:02Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; STOP 611.51 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il vecchio stop 154 pip non e' ammesso |
| bd0f73c4391d | XAUUSD | M30 | premium_discount | 2026-12-09T08:36:50Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M30' diverso da M15 richiesto dal metodo A; STOP 552.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| 01f9ab11592f | XAUUSD | M5 | premium_discount | 2026-12-09T08:36:05Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 150.29 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 143e402ec1fc | US500 | M30 | premium_discount | 2026-12-09T08:32:28Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M30' diverso da M15 richiesto dal metodo A; STOP 423.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| 891636f5f3ae | US30 | M30 | premium_discount | 2026-12-09T08:32:17Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M30' diverso da M15 richiesto dal metodo A; STOP 2103.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE;  |
| 88a8c7da358a | US30 | H1 | premium_discount | 2026-12-09T08:32:17Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'H1' diverso da M15 richiesto dal metodo A; STOP 2599.00 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |
| b7aefadf31e5 | US500 | M5 | premium_discount | 2026-12-09T08:32:17Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 202.57 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; il |
| 7d992749317a | US30 | M5 | premium_discount | 2026-12-09T08:32:11Z | no | SCARTATO | parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): impossibile verificare M15, primo ritest, stop/target struttura, sessione Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna; metodo_id del metodo A pb5 non dichiarato nel segnale; timeframe 'M5' diverso da M15 richiesto dal metodo A; STOP 1342.86 pip OLTRE il tetto di 50 pip del metodo A: NON APRIRE; i |

## Stato del campione

- **Verdetto:** CAMPIONE INSUFFICIENTE (0/30 trade chiusi con P/L leggibile)
- Il P/L non leggibile non viene mai conteggiato come zero.
