# Opportunita' LIVE — monitor ICT in sola lettura

Ultimo aggiornamento: **2026-12-09T09:39:33Z** · cicli: 385 · opportunita' in registro: 27 · errori di fetch: 4

Dati: **una GET di sola lettura** a `http://127.0.0.1:8001/history` per asset, M1 (300 candele) aggregate in M5/M15/M30/H1 senza inventare candele nei buchi. Nessun POST, nessun ordine, nessuna scrittura nell'applicazione in uso.

Ogni blocco qui sotto comprende: i numeri dell'opportunita', il testo **da mostrare accanto al grafico** e la checklist completa dei 22 controlli (`risultati/CHECKLIST-INGRESSO.md`).

## 1. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:10:04Z (barra 2026-12-09T09:10:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3779.36, "range_low": 3769.33, "equilibrio": 3774.345}
- **Entry / SL / TP:** 3778.02 / 3780.28 / 3774.34
- **RR:** 1.63 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1108
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3778.02, stop 3780.28, target 3774.34, RR 1.63. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:10:00Z, chiusura prevista 2026-12-09T09:15:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.46] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.40071 contro 1.56143 di 100 barre prima: rapporto 0.90 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.63 = dichiarato 1.63 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.28 EUR (0.011R): RR dopo costi 1.62 |
| passo_08 | ok | stop 3780.28 dal lato corretto, 225.5 pip = 1.6 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.63 su distanza stop 2.25543 e target 3.675 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1108 x stop 2.25543 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.40071 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3778.02 = chiusura 3778.02 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 2. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:13:12Z (barra 2026-12-09T09:10:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7217.6, "equilibrio": 7221.95}
- **Entry / SL / TP:** 7218.8 / 7216.73 / 7221.95
- **RR:** 1.52 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1209
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · long premium_discount — ingresso 7218.8, stop 7216.73, target 7221.95, RR 1.52. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:10:00Z, chiusura prevista 2026-12-09T09:15:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.02857 contro 1.85714 di 100 barre prima: rapporto 1.09 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.52 = dichiarato 1.52 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.30 EUR (0.012R): RR dopo costi 1.51 |
| passo_08 | ok | stop 7216.73 dal lato corretto, 206.7 pip = 1.0 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.52 su distanza stop 2.06714 e target 3.15 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1209 x stop 2.06714 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.02857 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7218.8 = chiusura 7218.8 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 3. XAUUSD · M15 · displacement

- **Timestamp UTC:** 2026-12-09T09:15:03Z (barra 2026-12-09T09:15:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"barra_partenza_t": 1796805000, "corpo": 17.05, "atr14": 7.683571}
- **Entry / SL / TP:** 3782.52 / 3755.53 / 3836.49
- **RR:** 2.00 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0093
- **Stato:** scartata — controlli non superati: passo_04
- **Confidenza:** media (51/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 19.25 punti su 29; -15 punti per 1 controlli falliti; componente storica assente: 0 trade chiusi attribuiti a «displacement» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "corpo >= 1,5 ATR14"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M15 · long displacement — ingresso 3782.52, stop 3755.53, target 3836.49, RR 2.00. scartata: controlli non superati: passo_04. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:15:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | fallito | tutti i 3 livelli fuori dal range [3750.07, 3784.46] delle barre precedenti: look-ahead, il livello non esiste nei dati |
| passo_05 | ok | ATR14 1.53143 contro 1.575 di 100 barre prima: rapporto 0.97 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger displacement, direzione +1, RR ricalcolato dai livelli 2.00 = dichiarato 2.00 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.02 EUR (0.001R): RR dopo costi 2.00 |
| passo_08 | attenzione | stop a 26.9867 = 17.6 ATR14, oltre il massimo dichiarato di 6 ATR14 |
| passo_09 | ok | RR=2.00 su distanza stop 26.9867 e target 53.9734 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0093 x stop 26.9867 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.53143 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3782.52 = chiusura 3782.52 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 4. XAUUSD · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:15:03Z (barra 2026-12-09T09:15:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3783.69, "range_low": 3757.07, "equilibrio": 3770.38}
- **Entry / SL / TP:** 3782.52 / 3785.23 / 3770.38
- **RR:** 4.49 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0924
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M15 · short premium_discount — ingresso 3782.52, stop 3785.23, target 3770.38, RR 4.49. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:15:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.46] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.53143 contro 1.575 di 100 barre prima: rapporto 0.97 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 4.49 = dichiarato 4.49 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.23 EUR (0.009R): RR dopo costi 4.48 |
| passo_08 | ok | stop 3785.23 dal lato corretto, 270.7 pip = 1.8 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=4.49 su distanza stop 2.70671 e target 12.14 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0924 x stop 2.70671 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.53143 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3782.52 = chiusura 3782.52 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 5. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:15:03Z (barra 2026-12-09T09:15:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3783.69, "range_low": 3771.1, "equilibrio": 3777.395}
- **Entry / SL / TP:** 3782.52 / 3784.64 / 3777.39
- **RR:** 2.42 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1179
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3782.52, stop 3784.64, target 3777.39, RR 2.42. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:15:00Z, chiusura prevista 2026-12-09T09:20:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.46] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.53143 contro 1.575 di 100 barre prima: rapporto 0.97 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 2.42 = dichiarato 2.42 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.29 EUR (0.012R): RR dopo costi 2.41 |
| passo_08 | ok | stop 3784.64 dal lato corretto, 212.0 pip = 1.4 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=2.42 su distanza stop 2.12 e target 5.125 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1179 x stop 2.12 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.53143 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3782.52 = chiusura 3782.52 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 6. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:15:03Z (barra 2026-12-09T09:15:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7217.7, "equilibrio": 7222.0}
- **Entry / SL / TP:** 7219.1 / 7216.91 / 7222
- **RR:** 1.32 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1139
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · long premium_discount — ingresso 7219.1, stop 7216.91, target 7222, RR 1.32. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:15:00Z, chiusura prevista 2026-12-09T09:20:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.9 contro 1.82857 di 100 barre prima: rapporto 1.04 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.32 = dichiarato 1.32 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.28 EUR (0.011R): RR dopo costi 1.31 |
| passo_08 | ok | stop 7216.91 dal lato corretto, 219.4 pip = 1.2 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.32 su distanza stop 2.19429 e target 2.9 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1139 x stop 2.19429 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.9 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7219.1 = chiusura 7219.1 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 7. US30 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:17:25Z (barra 2026-12-09T09:15:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 50601.8, "range_low": 50524.3, "equilibrio": 50563.05}
- **Entry / SL / TP:** 50538.3 / 50519.1 / 50563.1
- **RR:** 1.29 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0131
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M5 · long premium_discount — ingresso 50538.3, stop 50519.1, target 50563.1, RR 1.29. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:15:00Z, chiusura prevista 2026-12-09T09:20:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.8, 50601.8] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 10.6786 contro 10.0357 di 100 barre prima: rapporto 1.06 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.29 = dichiarato 1.29 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.03 EUR (0.001R): RR dopo costi 1.29 |
| passo_08 | ok | stop 50519.1 dal lato corretto, 1915.7 pip = 1.8 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.29 su distanza stop 19.1571 e target 24.75 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0131 x stop 19.1571 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=10.6786 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50538.3 = chiusura 50538.3 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 8. US500 · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:19:42Z (barra 2026-12-09T09:15:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7213.5, "equilibrio": 7219.9}
- **Entry / SL / TP:** 7215.5 / 7212.09 / 7219.9
- **RR:** 1.29 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0733
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M15 · long premium_discount — ingresso 7215.5, stop 7212.09, target 7219.9, RR 1.29. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:15:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.04286 contro 1.80714 di 100 barre prima: rapporto 1.13 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.29 = dichiarato 1.29 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.18 EUR (0.007R): RR dopo costi 1.28 |
| passo_08 | ok | stop 7212.09 dal lato corretto, 340.9 pip = 1.7 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.29 su distanza stop 3.40857 e target 4.4 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0733 x stop 3.40857 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.04286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 60 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7215.5 = chiusura 7215.5 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 9. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:20:15Z (barra 2026-12-09T09:20:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3783.69, "range_low": 3771.1, "equilibrio": 3777.395}
- **Entry / SL / TP:** 3781.36 / 3784.63 / 3777.39
- **RR:** 1.21 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0764
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3781.36, stop 3784.63, target 3777.39, RR 1.21. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:20:00Z, chiusura prevista 2026-12-09T09:25:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.46] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.72857 contro 1.78714 di 100 barre prima: rapporto 0.97 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.21 = dichiarato 1.21 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.19 EUR (0.008R): RR dopo costi 1.20 |
| passo_08 | ok | stop 3784.63 dal lato corretto, 327.3 pip = 1.9 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.21 su distanza stop 3.27329 e target 3.965 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0764 x stop 3.27329 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.72857 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3781.36 = chiusura 3781.36 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 10. US30 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:20:27Z (barra 2026-12-09T09:20:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 50601.8, "range_low": 50528.3, "equilibrio": 50565.05}
- **Entry / SL / TP:** 50528.3 / 50523.3 / 50565.1
- **RR:** 7.41 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0504
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M5 · long premium_discount — ingresso 50528.3, stop 50523.3, target 50565.1, RR 7.41. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:20:00Z, chiusura prevista 2026-12-09T09:25:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.8, 50601.8] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 10.5 contro 10.75 di 100 barre prima: rapporto 0.98 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 7.41 = dichiarato 7.41 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.13 EUR (0.005R): RR dopo costi 7.40 |
| passo_08 | ok | stop 50523.3 dal lato corretto, 495.7 pip = 0.5 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=7.41 su distanza stop 4.95714 e target 36.75 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0504 x stop 4.95714 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=10.5 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50528.3 = chiusura 50528.3 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 11. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:20:57Z (barra 2026-12-09T09:20:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7215.2, "equilibrio": 7220.75}
- **Entry / SL / TP:** 7215.5 / 7214.4 / 7220.75
- **RR:** 4.75 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.2264
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · long premium_discount — ingresso 7215.5, stop 7214.4, target 7220.75, RR 4.75. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:20:00Z, chiusura prevista 2026-12-09T09:25:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.01429 contro 1.85714 di 100 barre prima: rapporto 1.08 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 4.75 = dichiarato 4.75 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.57 EUR (0.023R): RR dopo costi 4.73 |
| passo_08 | ok | stop 7214.4 dal lato corretto, 110.4 pip = 0.5 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=4.75 su distanza stop 1.10429 e target 5.25 |
| passo_10 | ok | rischio 25 EUR = lotti 0.2264 x stop 1.10429 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.01429 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7215.5 = chiusura 7215.5 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 12. XAGUSD · M15 · displacement

- **Timestamp UTC:** 2026-12-09T09:20:57Z (barra 2026-12-09T09:15:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"barra_partenza_t": 1796805000, "corpo": 0.272, "atr14": 0.180929}
- **Entry / SL / TP:** 45.273 / 44.9828 / 45.8534
- **RR:** 2.00 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0187
- **Stato:** scartata — controlli non superati: passo_04
- **Confidenza:** media (51/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 19.25 punti su 29; -15 punti per 1 controlli falliti; componente storica assente: 0 trade chiusi attribuiti a «displacement» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.171 e -0.278)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 3, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "corpo >= 1,5 ATR14"}

**Testo da mostrare accanto al grafico**

> XAGUSD · M15 · long displacement — ingresso 45.273, stop 44.9828, target 45.8534, RR 2.00. scartata: controlli non superati: passo_04. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:15:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | fallito | tutti i 3 livelli fuori dal range [44.855, 45.509] delle barre precedenti: look-ahead, il livello non esiste nei dati |
| passo_05 | ok | ATR14 0.0354286 contro 0.0491429 di 100 barre prima: rapporto 0.72 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger displacement, direzione +1, RR ricalcolato dai livelli 2.00 = dichiarato 2.00 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.89 EUR (0.036R): RR dopo costi 1.96 |
| passo_08 | attenzione | stop a 0.290186 = 8.2 ATR14, oltre il massimo dichiarato di 6 ATR14 |
| passo_09 | ok | RR=2.00 su distanza stop 0.290186 e target 0.580371 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0187 x stop 0.290186 x 4600 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=0.0354286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 45.273 = chiusura 45.273 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 13. US30 · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:24:40Z (barra 2026-12-09T09:15:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 50601.8, "range_low": 50492.3, "equilibrio": 50547.05}
- **Entry / SL / TP:** 50511.8 / 50483.2 / 50547.1
- **RR:** 1.23 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0088
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M15 · long premium_discount — ingresso 50511.8, stop 50483.2, target 50547.1, RR 1.23. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:15:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.8, 50601.8] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 11.5 contro 10.1429 di 100 barre prima: rapporto 1.13 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.23 = dichiarato 1.23 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.02 EUR (0.001R): RR dopo costi 1.23 |
| passo_08 | ok | stop 50483.2 dal lato corretto, 2855.7 pip = 2.5 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.23 su distanza stop 28.5571 e target 35.25 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0088 x stop 28.5571 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=11.5 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 60 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50511.8 = chiusura 50511.8 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 14. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:25:04Z (barra 2026-12-09T09:25:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7212.0, "equilibrio": 7219.15}
- **Entry / SL / TP:** 7212 / 7211.15 / 7219.15
- **RR:** 8.44 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.2951
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · long premium_discount — ingresso 7212, stop 7211.15, target 7219.15, RR 8.44. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:25:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.14286 contro 1.60714 di 100 barre prima: rapporto 1.33 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 8.44 = dichiarato 8.44 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.74 EUR (0.030R): RR dopo costi 8.41 |
| passo_08 | ok | stop 7211.15 dal lato corretto, 84.7 pip = 0.4 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=8.44 su distanza stop 0.847143 e target 7.15 |
| passo_10 | ok | rischio 25 EUR = lotti 0.2951 x stop 0.847143 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.14286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7212 = chiusura 7212 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 15. US30 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:28:12Z (barra 2026-12-09T09:25:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 50601.8, "range_low": 50510.3, "equilibrio": 50556.05}
- **Entry / SL / TP:** 50511.3 / 50505 / 50556.1
- **RR:** 7.11 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0397
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M5 · long premium_discount — ingresso 50511.3, stop 50505, target 50556.1, RR 7.11. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:25:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.8, 50601.8] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 11.6429 contro 10.5714 di 100 barre prima: rapporto 1.10 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 7.11 = dichiarato 7.11 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.10 EUR (0.004R): RR dopo costi 7.11 |
| passo_08 | ok | stop 50505 dal lato corretto, 629.3 pip = 0.5 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=7.11 su distanza stop 6.29286 e target 44.75 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0397 x stop 6.29286 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=11.6429 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50511.3 = chiusura 50511.3 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 16. XAUUSD · M30 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:30:01Z (barra 2026-12-09T09:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3783.69, "range_low": 3750.07, "equilibrio": 3766.88}
- **Entry / SL / TP:** 3778.11 / 3783.72 / 3766.88
- **RR:** 2.00 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0446
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M30 · short premium_discount — ingresso 3778.11, stop 3783.72, target 3766.88, RR 2.00. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:30:00Z, chiusura prevista 2026-12-09T10:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.46] delle 10 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.63929 contro 1.80357 di 100 barre prima: rapporto 0.91 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 2.00 = dichiarato 2.00 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.11 EUR (0.004R): RR dopo costi 2.00 |
| passo_08 | ok | stop 3783.72 dal lato corretto, 561.0 pip = 3.4 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=2.00 su distanza stop 5.61 e target 11.23 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0446 x stop 5.61 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.63929 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3778.11 = chiusura 3778.11 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 17. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:30:01Z (barra 2026-12-09T09:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7207.2, "equilibrio": 7216.75}
- **Entry / SL / TP:** 7211 / 7206.35 / 7216.75
- **RR:** 1.24 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0537
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · long premium_discount — ingresso 7211, stop 7206.35, target 7216.75, RR 1.24. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:30:00Z, chiusura prevista 2026-12-09T09:35:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.26429 contro 1.80714 di 100 barre prima: rapporto 1.25 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.24 = dichiarato 1.24 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.13 EUR (0.005R): RR dopo costi 1.23 |
| passo_08 | ok | stop 7206.35 dal lato corretto, 465.1 pip = 2.1 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.24 su distanza stop 4.65143 e target 5.75 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0537 x stop 4.65143 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.26429 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7211 = chiusura 7211 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 18. XAUUSD · H1 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:30:07Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3784.46, "range_low": 3750.07, "equilibrio": 3767.265}
- **Entry / SL / TP:** 3777.81 / 3784.49 / 3767.26
- **RR:** 1.58 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0374
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.358 e -0.388)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · H1 · short premium_discount — ingresso 3777.81, stop 3784.49, target 3767.26, RR 1.58. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T10:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.46] delle 5 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.64 contro 1.80357 di 100 barre prima: rapporto 0.91 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.58 = dichiarato 1.58 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.09 EUR (0.004R): RR dopo costi 1.58 |
| passo_08 | ok | stop 3784.49 dal lato corretto, 668.0 pip = 4.1 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.58 su distanza stop 6.68 e target 10.545 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0374 x stop 6.68 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.64 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3777.81 = chiusura 3777.81 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 19. XAUUSD · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:30:19Z (barra 2026-12-09T09:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3783.69, "range_low": 3757.07, "equilibrio": 3770.38}
- **Entry / SL / TP:** 3778.64 / 3785.29 / 3770.38
- **RR:** 1.24 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0376
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M15 · short premium_discount — ingresso 3778.64, stop 3785.29, target 3770.38, RR 1.24. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:30:00Z, chiusura prevista 2026-12-09T09:45:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.46] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.69214 contro 1.80357 di 100 barre prima: rapporto 0.94 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.24 = dichiarato 1.24 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.09 EUR (0.004R): RR dopo costi 1.24 |
| passo_08 | ok | stop 3785.29 dal lato corretto, 665.3 pip = 3.9 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.24 su distanza stop 6.65271 e target 8.26 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0376 x stop 6.65271 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.69214 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3778.64 = chiusura 3778.64 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 20. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:33:20Z (barra 2026-12-09T09:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3783.69, "range_low": 3775.63, "equilibrio": 3779.66}
- **Entry / SL / TP:** 3782.41 / 3784.68 / 3779.66
- **RR:** 1.21 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1101
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3782.41, stop 3784.68, target 3779.66, RR 1.21. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:30:00Z, chiusura prevista 2026-12-09T09:35:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.05] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.81786 contro 1.90071 di 100 barre prima: rapporto 0.96 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.21 = dichiarato 1.21 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.28 EUR (0.011R): RR dopo costi 1.20 |
| passo_08 | ok | stop 3784.68 dal lato corretto, 227.1 pip = 1.2 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.21 su distanza stop 2.27114 e target 2.75 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1101 x stop 2.27114 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.81786 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3782.41 = chiusura 3782.41 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 21. US30 · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:35:32Z (barra 2026-12-09T09:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 50601.8, "range_low": 50492.3, "equilibrio": 50547.05}
- **Entry / SL / TP:** 50510.8 / 50483.2 / 50547.1
- **RR:** 1.31 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0091
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M15 · long premium_discount — ingresso 50510.8, stop 50483.2, target 50547.1, RR 1.31. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:30:00Z, chiusura prevista 2026-12-09T09:45:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.8, 50601.8] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 13.5357 contro 10.3214 di 100 barre prima: rapporto 1.31 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.31 = dichiarato 1.31 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.02 EUR (0.001R): RR dopo costi 1.31 |
| passo_08 | ok | stop 50483.2 dal lato corretto, 2757.1 pip = 2.0 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.31 su distanza stop 27.5714 e target 36.25 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0091 x stop 27.5714 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=13.5357 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50510.8 = chiusura 50510.8 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 22. US30 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:35:32Z (barra 2026-12-09T09:35:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 50591.8, "range_low": 50495.8, "equilibrio": 50543.8}
- **Entry / SL / TP:** 50510.8 / 50490.5 / 50543.8
- **RR:** 1.63 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0123
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M5 · long premium_discount — ingresso 50510.8, stop 50490.5, target 50543.8, RR 1.63. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:35:00Z, chiusura prevista 2026-12-09T09:40:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.8, 50601.8] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 13.5357 contro 10.3214 di 100 barre prima: rapporto 1.31 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.63 = dichiarato 1.63 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.03 EUR (0.001R): RR dopo costi 1.63 |
| passo_08 | ok | stop 50490.5 dal lato corretto, 2029.3 pip = 1.5 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.63 su distanza stop 20.2929 e target 33 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0123 x stop 20.2929 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=13.5357 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50510.8 = chiusura 50510.8 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 23. US500 · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:35:32Z (barra 2026-12-09T09:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7207.2, "equilibrio": 7216.75}
- **Entry / SL / TP:** 7210.7 / 7205.68 / 7216.75
- **RR:** 1.20 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0498
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M15 · long premium_discount — ingresso 7210.7, stop 7205.68, target 7216.75, RR 1.20. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:30:00Z, chiusura prevista 2026-12-09T09:45:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.69286 contro 1.67143 di 100 barre prima: rapporto 1.61 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.20 = dichiarato 1.20 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.12 EUR (0.005R): RR dopo costi 1.20 |
| passo_08 | ok | stop 7205.68 dal lato corretto, 502.4 pip = 1.9 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.20 su distanza stop 5.02429 e target 6.05 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0498 x stop 5.02429 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.69286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7210.7 = chiusura 7210.7 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 24. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:35:32Z (barra 2026-12-09T09:35:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7207.2, "equilibrio": 7216.75}
- **Entry / SL / TP:** 7210.7 / 7206.3 / 7216.75
- **RR:** 1.38 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0568
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · long premium_discount — ingresso 7210.7, stop 7206.3, target 7216.75, RR 1.38. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:35:00Z, chiusura prevista 2026-12-09T09:40:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.69286 contro 1.67143 di 100 barre prima: rapporto 1.61 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.38 = dichiarato 1.38 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.14 EUR (0.006R): RR dopo costi 1.37 |
| passo_08 | ok | stop 7206.3 dal lato corretto, 439.9 pip = 1.6 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.38 su distanza stop 4.39857 e target 6.05 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0568 x stop 4.39857 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.69286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7210.7 = chiusura 7210.7 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 25. US500 · M30 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:36:02Z (barra 2026-12-09T09:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7226.3, "range_low": 7205.7, "equilibrio": 7216.0}
- **Entry / SL / TP:** 7209.7 / 7205.67 / 7216
- **RR:** 1.56 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0620
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M30 · long premium_discount — ingresso 7209.7, stop 7205.67, target 7216, RR 1.56. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:30:00Z, chiusura prevista 2026-12-09T10:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7226.3] delle 10 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.49286 contro 1.71429 di 100 barre prima: rapporto 1.45 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.56 = dichiarato 1.56 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.16 EUR (0.006R): RR dopo costi 1.55 |
| passo_08 | ok | stop 7205.67 dal lato corretto, 403.0 pip = 1.6 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.56 su distanza stop 4.03 e target 6.3 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0620 x stop 4.03 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.49286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7209.7 = chiusura 7209.7 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 26. US500 · H1 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:36:02Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"range_high": 7225.5, "range_low": 7205.5, "equilibrio": 7215.5}
- **Entry / SL / TP:** 7209.7 / 7205.47 / 7215.5
- **RR:** 1.37 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0591
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in sconto (sotto il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · H1 · long premium_discount — ingresso 7209.7, stop 7205.47, target 7215.5, RR 1.37. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T10:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.5, 7225.5] delle 5 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.49286 contro 1.71429 di 100 barre prima: rapporto 1.45 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione +1, RR ricalcolato dai livelli 1.37 = dichiarato 1.37 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.15 EUR (0.006R): RR dopo costi 1.36 |
| passo_08 | ok | stop 7205.47 dal lato corretto, 423.0 pip = 1.7 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.37 su distanza stop 4.23 e target 5.8 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0591 x stop 4.23 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.49286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7209.7 = chiusura 7209.7 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 27. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:37:29Z (barra 2026-12-09T09:35:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3783.69, "range_low": 3775.96, "equilibrio": 3779.825}
- **Entry / SL / TP:** 3782.51 / 3784.62 / 3779.82
- **RR:** 1.27 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1185
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 7 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.352 e -0.411)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3782.51, stop 3784.62, target 3779.82, RR 1.27. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:35:00Z, chiusura prevista 2026-12-09T09:40:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3750.07, 3784.05] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.84714 contro 1.84571 di 100 barre prima: rapporto 1.00 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.27 = dichiarato 1.27 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.30 EUR (0.012R): RR dopo costi 1.26 |
| passo_08 | ok | stop 3784.62 dal lato corretto, 211.0 pip = 1.1 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.27 su distanza stop 2.10971 e target 2.685 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1185 x stop 2.10971 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.84714 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3782.51 = chiusura 3782.51 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

---

**Nota finale.** Questi numeri sono osservazioni su dati del conto DEMO e simulazioni con capitale ipotetico di 10.000 EUR: non sono un conto reale, non validano una strategia e non costituiscono un invito a operare.
