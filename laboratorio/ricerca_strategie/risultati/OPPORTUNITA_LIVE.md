# Opportunita' LIVE — monitor ICT in sola lettura

Ultimo aggiornamento: **2026-12-09T09:02:21Z** · cicli: 13 · opportunita' in registro: 30 · errori di fetch: 4

Dati: **una GET di sola lettura** a `http://127.0.0.1:8001/history` per asset, M1 (300 candele) aggregate in M5/M15/M30/H1 senza inventare candele nei buchi. Nessun POST, nessun ordine, nessuna scrittura nell'applicazione in uso.

Ogni blocco qui sotto comprende: i numeri dell'opportunita', il testo **da mostrare accanto al grafico** e la checklist completa dei 22 controlli (`risultati/CHECKLIST-INGRESSO.md`).

## 1. US500 · M30 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:32:28Z (barra 2026-12-09T08:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7225.45, "range_low": 7205.65, "equilibrio": 7215.55}
- **Entry / SL / TP:** 7221.25 / 7225.48 / 7215.55
- **RR:** 1.35 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0591
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M30 · short premium_discount — ingresso 7221.25, stop 7225.48, target 7215.55, RR 1.35. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:30:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 10 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.01429 contro 1.60714 di 100 barre prima: rapporto 1.25 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.35 = dichiarato 1.35 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.15 EUR (0.006R): RR dopo costi 1.34 |
| passo_08 | ok | stop 7225.48 dal lato corretto, 423.0 pip = 2.1 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.35 su distanza stop 4.23 e target 5.7 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0591 x stop 4.23 x 100 EUR per 1,00 di prezzo |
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
| modalita_live | ok | entrata 7221.25 = chiusura 7221.25 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 2. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:36:05Z (barra 2026-12-09T08:35:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3766.74, "range_low": 3756.97, "equilibrio": 3761.855}
- **Entry / SL / TP:** 3766.29 / 3767.79 / 3761.86
- **RR:** 2.95 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1663
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3766.29, stop 3767.79, target 3761.86, RR 2.95. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:35:00Z, chiusura prevista 2026-12-09T08:40:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.995 contro 1.42429 di 100 barre prima: rapporto 1.40 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 2.95 = dichiarato 2.95 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.42 EUR (0.017R): RR dopo costi 2.93 |
| passo_08 | ok | stop 3767.79 dal lato corretto, 150.3 pip = 0.8 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=2.95 su distanza stop 1.50286 e target 4.435 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1663 x stop 1.50286 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.995 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3766.29 = chiusura 3766.29 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 3. XAUUSD · M30 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:36:50Z (barra 2026-12-09T08:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3774.2, "range_low": 3749.87, "equilibrio": 3762.035}
- **Entry / SL / TP:** 3768.71 / 3774.23 / 3762.03
- **RR:** 1.21 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0453
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M30 · short premium_discount — ingresso 3768.71, stop 3774.23, target 3762.03, RR 1.21. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:30:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 10 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.20143 contro 1.42429 di 100 barre prima: rapporto 1.55 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.21 = dichiarato 1.21 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.11 EUR (0.005R): RR dopo costi 1.21 |
| passo_08 | ok | stop 3774.23 dal lato corretto, 552.0 pip = 2.5 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.21 su distanza stop 5.52 e target 6.675 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0453 x stop 5.52 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.20143 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3768.71 = chiusura 3768.71 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 4. XAUUSD · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:37:02Z (barra 2026-12-09T08:30:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3774.2, "range_low": 3749.87, "equilibrio": 3762.035}
- **Entry / SL / TP:** 3769.79 / 3775.91 / 3762.03
- **RR:** 1.27 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0409
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M15 · short premium_discount — ingresso 3769.79, stop 3775.91, target 3762.03, RR 1.27. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:30:00Z, chiusura prevista 2026-12-09T08:45:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.16286 contro 1.38857 di 100 barre prima: rapporto 1.56 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.27 = dichiarato 1.27 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.10 EUR (0.004R): RR dopo costi 1.27 |
| passo_08 | ok | stop 3775.91 dal lato corretto, 611.5 pip = 2.8 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.27 su distanza stop 6.11514 e target 7.755 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0409 x stop 6.11514 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.16286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3769.79 = chiusura 3769.79 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 5. US30 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:38:04Z (barra 2026-12-09T08:35:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 50553.9, "range_low": 50491.9, "equilibrio": 50522.9}
- **Entry / SL / TP:** 50544.9 / 50559.3 / 50522.9
- **RR:** 1.53 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0174
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M5 · short premium_discount — ingresso 50544.9, stop 50559.3, target 50522.9, RR 1.53. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:35:00Z, chiusura prevista 2026-12-09T08:40:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.3, 50569.9] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 11.3571 contro 7.785 di 100 barre prima: rapporto 1.46 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.53 = dichiarato 1.53 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.04 EUR (0.002R): RR dopo costi 1.53 |
| passo_08 | ok | stop 50559.3 dal lato corretto, 1440.7 pip = 1.3 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.53 su distanza stop 14.4071 e target 22 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0174 x stop 14.4071 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=11.3571 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50544.9 = chiusura 50544.9 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 6. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:38:04Z (barra 2026-12-09T08:35:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7221.65, "range_low": 7213.45, "equilibrio": 7217.55}
- **Entry / SL / TP:** 7220.65 / 7222.53 / 7217.55
- **RR:** 1.65 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1327
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · short premium_discount — ingresso 7220.65, stop 7222.53, target 7217.55, RR 1.65. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:35:00Z, chiusura prevista 2026-12-09T08:40:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.81429 contro 1.51786 di 100 barre prima: rapporto 1.20 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.65 = dichiarato 1.65 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.33 EUR (0.013R): RR dopo costi 1.64 |
| passo_08 | ok | stop 7222.53 dal lato corretto, 188.4 pip = 1.0 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.65 su distanza stop 1.88429 e target 3.1 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1327 x stop 1.88429 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.81429 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7220.65 = chiusura 7220.65 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 7. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:40:02Z (barra 2026-12-09T08:40:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3772.02, "range_low": 3756.97, "equilibrio": 3764.495}
- **Entry / SL / TP:** 3769.62 / 3773.1 / 3764.49
- **RR:** 1.47 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0718
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3769.62, stop 3773.1, target 3764.49, RR 1.47. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:40:00Z, chiusura prevista 2026-12-09T08:45:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.09071 contro 1.32714 di 100 barre prima: rapporto 1.58 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.47 = dichiarato 1.47 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.18 EUR (0.007R): RR dopo costi 1.46 |
| passo_08 | ok | stop 3773.1 dal lato corretto, 348.3 pip = 1.7 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.47 su distanza stop 3.48286 e target 5.125 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0718 x stop 3.48286 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.09071 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3769.62 = chiusura 3769.62 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 8. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:43:08Z (barra 2026-12-09T08:40:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7221.65, "range_low": 7214.15, "equilibrio": 7217.9}
- **Entry / SL / TP:** 7220.45 / 7222.51 / 7217.9
- **RR:** 1.24 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1215
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · short premium_discount — ingresso 7220.45, stop 7222.51, target 7217.9, RR 1.24. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:40:00Z, chiusura prevista 2026-12-09T08:45:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.8 contro 1.81429 di 100 barre prima: rapporto 0.99 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.24 = dichiarato 1.24 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.30 EUR (0.012R): RR dopo costi 1.23 |
| passo_08 | ok | stop 7222.51 dal lato corretto, 205.7 pip = 1.1 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.24 su distanza stop 2.05714 e target 2.55 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1215 x stop 2.05714 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.8 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7220.45 = chiusura 7220.45 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 9. XAUUSD · M15 · displacement

- **Timestamp UTC:** 2026-12-09T08:45:00Z (barra 2026-12-09T08:45:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"barra_partenza_t": 1796805000, "corpo": 16.93, "atr14": 8.218571}
- **Entry / SL / TP:** 3773.93 / 3755.33 / 3811.14
- **RR:** 2.00 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0134
- **Stato:** scartata — controlli non superati: passo_04
- **Confidenza:** media (51/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 19.25 punti su 29; -15 punti per 1 controlli falliti; componente storica assente: 0 trade chiusi attribuiti a «displacement» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "corpo >= 1,5 ATR14"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M15 · long displacement — ingresso 3773.93, stop 3755.33, target 3811.14, RR 2.00. scartata: controlli non superati: passo_04. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:45:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | fallito | tutti i 3 livelli fuori dal range [3749.87, 3784.33] delle barre precedenti: look-ahead, il livello non esiste nei dati |
| passo_05 | ok | ATR14 2.15071 contro 1.55 di 100 barre prima: rapporto 1.39 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger displacement, direzione +1, RR ricalcolato dai livelli 2.00 = dichiarato 2.00 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.03 EUR (0.001R): RR dopo costi 2.00 |
| passo_08 | attenzione | stop a 18.6037 = 8.7 ATR14, oltre il massimo dichiarato di 6 ATR14 |
| passo_09 | ok | RR=2.00 su distanza stop 18.6037 e target 37.2074 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0134 x stop 18.6037 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.15071 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3773.93 = chiusura 3773.93 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 10. XAUUSD · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:45:00Z (barra 2026-12-09T08:45:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3774.2, "range_low": 3756.66, "equilibrio": 3765.43}
- **Entry / SL / TP:** 3773.93 / 3775.84 / 3765.43
- **RR:** 4.44 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1306
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M15 · short premium_discount — ingresso 3773.93, stop 3775.84, target 3765.43, RR 4.44. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:45:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.15071 contro 1.55 di 100 barre prima: rapporto 1.39 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 4.44 = dichiarato 4.44 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.33 EUR (0.013R): RR dopo costi 4.43 |
| passo_08 | ok | stop 3775.84 dal lato corretto, 191.4 pip = 0.9 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=4.44 su distanza stop 1.91371 e target 8.5 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1306 x stop 1.91371 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.15071 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3773.93 = chiusura 3773.93 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 11. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:45:00Z (barra 2026-12-09T08:45:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3774.16, "range_low": 3756.97, "equilibrio": 3765.565}
- **Entry / SL / TP:** 3773.93 / 3775.2 / 3765.57
- **RR:** 6.59 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1968
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3773.93, stop 3775.2, target 3765.57, RR 6.59. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:45:00Z, chiusura prevista 2026-12-09T08:50:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 2.15071 contro 1.55 di 100 barre prima: rapporto 1.39 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 6.59 = dichiarato 6.59 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.49 EUR (0.020R): RR dopo costi 6.57 |
| passo_08 | ok | stop 3775.2 dal lato corretto, 127.0 pip = 0.6 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=6.59 su distanza stop 1.27029 e target 8.365 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1968 x stop 1.27029 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=2.15071 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3773.93 = chiusura 3773.93 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 12. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:47:33Z (barra 2026-12-09T08:45:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7221.65, "range_low": 7214.15, "equilibrio": 7217.9}
- **Entry / SL / TP:** 7220.45 / 7222.49 / 7217.9
- **RR:** 1.25 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1226
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · short premium_discount — ingresso 7220.45, stop 7222.49, target 7217.9, RR 1.25. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:45:00Z, chiusura prevista 2026-12-09T08:50:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.6 contro 1.70714 di 100 barre prima: rapporto 0.94 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.25 = dichiarato 1.25 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.31 EUR (0.012R): RR dopo costi 1.24 |
| passo_08 | ok | stop 7222.49 dal lato corretto, 203.9 pip = 1.3 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.25 su distanza stop 2.03857 e target 2.55 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1226 x stop 2.03857 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.6 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7220.45 = chiusura 7220.45 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 13. US500 · H1 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:49:02Z (barra 2026-12-09T08:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7225.45, "range_low": 7205.4, "equilibrio": 7215.425}
- **Entry / SL / TP:** 7222.95 / 7225.48 / 7215.43
- **RR:** 2.97 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0988
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · H1 · short premium_discount — ingresso 7222.95, stop 7225.48, target 7215.43, RR 2.97. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:00:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 5 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.62857 contro 2.05 di 100 barre prima: rapporto 0.79 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 2.97 = dichiarato 2.97 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.25 EUR (0.010R): RR dopo costi 2.96 |
| passo_08 | ok | stop 7225.48 dal lato corretto, 253.0 pip = 1.6 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=2.97 su distanza stop 2.53 e target 7.525 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0988 x stop 2.53 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.62857 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 60 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7222.95 = chiusura 7222.95 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 14. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:50:04Z (barra 2026-12-09T08:50:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3774.67, "range_low": 3756.97, "equilibrio": 3765.82}
- **Entry / SL / TP:** 3772.87 / 3775.69 / 3765.82
- **RR:** 2.50 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0885
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3772.87, stop 3775.69, target 3765.82, RR 2.50. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:50:00Z, chiusura prevista 2026-12-09T08:55:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.53643 contro 1.71071 di 100 barre prima: rapporto 0.90 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 2.50 = dichiarato 2.50 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.22 EUR (0.009R): RR dopo costi 2.49 |
| passo_08 | ok | stop 3775.69 dal lato corretto, 282.5 pip = 1.8 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=2.50 su distanza stop 2.82471 e target 7.05 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0885 x stop 2.82471 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.53643 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3772.87 = chiusura 3772.87 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 15. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:50:15Z (barra 2026-12-09T08:50:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7223.15, "range_low": 7214.15, "equilibrio": 7218.65}
- **Entry / SL / TP:** 7221.95 / 7224 / 7218.65
- **RR:** 1.61 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1222
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · short premium_discount — ingresso 7221.95, stop 7224, target 7218.65, RR 1.61. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:50:00Z, chiusura prevista 2026-12-09T08:55:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.70714 contro 2.08571 di 100 barre prima: rapporto 0.82 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.61 = dichiarato 1.61 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.31 EUR (0.012R): RR dopo costi 1.60 |
| passo_08 | ok | stop 7224 dal lato corretto, 204.6 pip = 1.2 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.61 su distanza stop 2.04571 e target 3.3 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1222 x stop 2.04571 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.70714 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7221.95 = chiusura 7221.95 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 16. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:55:02Z (barra 2026-12-09T08:55:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3775.69, "range_low": 3756.97, "equilibrio": 3766.33}
- **Entry / SL / TP:** 3773.49 / 3776.67 / 3766.33
- **RR:** 2.25 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0785
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.373)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3773.49, stop 3776.67, target 3766.33, RR 2.25. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:55:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.51357 contro 1.87786 di 100 barre prima: rapporto 0.81 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 2.25 = dichiarato 2.25 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.20 EUR (0.008R): RR dopo costi 2.24 |
| passo_08 | ok | stop 3776.67 dal lato corretto, 318.4 pip = 2.1 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=2.25 su distanza stop 3.18429 e target 7.16 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0785 x stop 3.18429 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.51357 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3773.49 = chiusura 3773.49 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 17. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:55:02Z (barra 2026-12-09T08:55:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7223.15, "range_low": 7214.15, "equilibrio": 7218.65}
- **Entry / SL / TP:** 7221.65 / 7223.98 / 7218.65
- **RR:** 1.29 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1074
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · short premium_discount — ingresso 7221.65, stop 7223.98, target 7218.65, RR 1.29. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:55:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.70714 contro 2.08571 di 100 barre prima: rapporto 0.82 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.29 = dichiarato 1.29 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.27 EUR (0.011R): RR dopo costi 1.28 |
| passo_08 | ok | stop 7223.98 dal lato corretto, 232.9 pip = 1.4 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.29 su distanza stop 2.32857 e target 3 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1074 x stop 2.32857 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.70714 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7221.65 = chiusura 7221.65 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 18. US30 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:55:31Z (barra 2026-12-09T08:55:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 50553.9, "range_low": 50512.9, "equilibrio": 50533.4}
- **Entry / SL / TP:** 50553.9 / 50559.2 / 50533.4
- **RR:** 3.88 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0473
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M5 · short premium_discount — ingresso 50553.9, stop 50559.2, target 50533.4, RR 3.88. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:55:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.3, 50569.9] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 10.9714 contro 12.4321 di 100 barre prima: rapporto 0.88 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 3.88 = dichiarato 3.88 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.12 EUR (0.005R): RR dopo costi 3.88 |
| passo_08 | ok | stop 50559.2 dal lato corretto, 528.6 pip = 0.5 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=3.88 su distanza stop 5.28571 e target 20.5 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0473 x stop 5.28571 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=10.9714 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50553.9 = chiusura 50553.9 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 19. US500 · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:55:31Z (barra 2026-12-09T08:45:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7225.45, "range_low": 7213.45, "equilibrio": 7219.45}
- **Entry / SL / TP:** 7223.65 / 7226.87 / 7219.45
- **RR:** 1.30 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0776
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M15 · short premium_discount — ingresso 7223.65, stop 7226.87, target 7219.45, RR 1.30. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:45:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.87857 contro 2.08571 di 100 barre prima: rapporto 0.90 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.30 = dichiarato 1.30 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.19 EUR (0.008R): RR dopo costi 1.29 |
| passo_08 | ok | stop 7226.87 dal lato corretto, 322.4 pip = 1.7 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.30 su distanza stop 3.22357 e target 4.2 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0776 x stop 3.22357 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.87857 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7223.65 = chiusura 7223.65 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 20. US30 · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T08:57:27Z (barra 2026-12-09T08:45:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 50569.9, "range_low": 50491.9, "equilibrio": 50530.9}
- **Entry / SL / TP:** 50556.9 / 50578.4 / 50530.9
- **RR:** 1.21 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0116
- **Stato:** osservata — RR sotto soglia 1,5
- **Confidenza:** media (73/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 21.25 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M15 · short premium_discount — ingresso 50556.9, stop 50578.4, target 50530.9, RR 1.21. osservata: RR sotto soglia 1,5. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T08:45:00Z, chiusura prevista 2026-12-09T09:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50448.3, 50569.9] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 10.65 contro 12.7536 di 100 barre prima: rapporto 0.84 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.21 = dichiarato 1.21 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.03 EUR (0.001R): RR dopo costi 1.21 |
| passo_08 | ok | stop 50578.4 dal lato corretto, 2154.3 pip = 2.0 ATR14 (minimo 25 pip) |
| passo_09 | attenzione | RR=1.21 su distanza stop 21.543 e target 26 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0116 x stop 21.543 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=10.65 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50556.9 = chiusura 50556.9 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 21. XAUUSD · M15 · displacement

- **Timestamp UTC:** 2026-12-09T09:00:02Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** long
- **Livelli chiave:** {"barra_partenza_t": 1796805000, "corpo": 16.93, "atr14": 7.820714}
- **Entry / SL / TP:** 3777.63 / 3755.41 / 3822.08
- **RR:** 2.00 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0112
- **Stato:** scartata — controlli non superati: passo_04
- **Confidenza:** media (51/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 19.25 punti su 29; -15 punti per 1 controlli falliti; componente storica assente: 0 trade chiusi attribuiti a «displacement» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.368)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "corpo >= 1,5 ATR14"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M15 · long displacement — ingresso 3777.63, stop 3755.41, target 3822.08, RR 2.00. scartata: controlli non superati: passo_04. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T09:15:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | fallito | tutti i 3 livelli fuori dal range [3749.87, 3784.33] delle barre precedenti: look-ahead, il livello non esiste nei dati |
| passo_05 | ok | ATR14 1.8 contro 1.83571 di 100 barre prima: rapporto 0.98 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger displacement, direzione +1, RR ricalcolato dai livelli 2.00 = dichiarato 2.00 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.03 EUR (0.001R): RR dopo costi 2.00 |
| passo_08 | attenzione | stop a 22.2241 = 12.3 ATR14, oltre il massimo dichiarato di 6 ATR14 |
| passo_09 | ok | RR=2.00 su distanza stop 22.2241 e target 44.4483 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0112 x stop 22.2241 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.8 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3777.63 = chiusura 3777.63 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 22. XAUUSD · H1 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:00:02Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3784.33, "range_low": 3749.87, "equilibrio": 3767.1}
- **Entry / SL / TP:** 3777.63 / 3784.36 / 3767.1
- **RR:** 1.56 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0371
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.315 e -0.368)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · H1 · short premium_discount — ingresso 3777.63, stop 3784.36, target 3767.1, RR 1.56. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T10:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 5 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.8 contro 1.83571 di 100 barre prima: rapporto 0.98 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.56 = dichiarato 1.56 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.09 EUR (0.004R): RR dopo costi 1.56 |
| passo_08 | ok | stop 3784.36 dal lato corretto, 673.0 pip = 3.7 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.56 su distanza stop 6.73 e target 10.53 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0371 x stop 6.73 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.8 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3777.63 = chiusura 3777.63 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 23. US500 · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:00:02Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7225.45, "range_low": 7213.45, "equilibrio": 7219.45}
- **Entry / SL / TP:** 7223.95 / 7226.82 / 7219.45
- **RR:** 1.57 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0872
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M15 · short premium_discount — ingresso 7223.95, stop 7226.82, target 7219.45, RR 1.57. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T09:15:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.85 contro 2.03571 di 100 barre prima: rapporto 0.91 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 1.57 = dichiarato 1.57 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.22 EUR (0.009R): RR dopo costi 1.56 |
| passo_08 | ok | stop 7226.82 dal lato corretto, 286.6 pip = 1.5 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=1.57 su distanza stop 2.86643 e target 4.5 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0872 x stop 2.86643 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.85 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7223.95 = chiusura 7223.95 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 24. US500 · M30 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:00:02Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7225.45, "range_low": 7205.65, "equilibrio": 7215.55}
- **Entry / SL / TP:** 7223.95 / 7225.48 / 7215.55
- **RR:** 5.49 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1634
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M30 · short premium_discount — ingresso 7223.95, stop 7225.48, target 7215.55, RR 5.49. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 10 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.85 contro 2.03571 di 100 barre prima: rapporto 0.91 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 5.49 = dichiarato 5.49 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.41 EUR (0.016R): RR dopo costi 5.47 |
| passo_08 | ok | stop 7225.48 dal lato corretto, 153.0 pip = 0.8 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=5.49 su distanza stop 1.53 e target 8.4 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1634 x stop 1.53 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.85 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7223.95 = chiusura 7223.95 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 25. US500 · H1 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:00:02Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7225.45, "range_low": 7205.4, "equilibrio": 7215.425}
- **Entry / SL / TP:** 7223.95 / 7225.48 / 7215.43
- **RR:** 5.57 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1634
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · H1 · short premium_discount — ingresso 7223.95, stop 7225.48, target 7215.43, RR 5.57. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T10:00:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 5 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.85 contro 2.03571 di 100 barre prima: rapporto 0.91 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 5.57 = dichiarato 5.57 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.41 EUR (0.016R): RR dopo costi 5.55 |
| passo_08 | ok | stop 7225.48 dal lato corretto, 153.0 pip = 0.8 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=5.57 su distanza stop 1.53 e target 8.525 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1634 x stop 1.53 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.85 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7223.95 = chiusura 7223.95 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 26. US500 · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:00:02Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 7224.45, "range_low": 7215.95, "equilibrio": 7220.2}
- **Entry / SL / TP:** 7223.95 / 7225.28 / 7220.2
- **RR:** 2.82 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1878
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY neutro: nessuna modifica al punteggio (mossa DXY sotto la soglia di forza)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US500&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US500 · M5 · short premium_discount — ingresso 7223.95, stop 7225.28, target 7220.2, RR 2.82. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T09:05:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [7205.4, 7225.45] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.85 contro 2.03571 di 100 barre prima: rapporto 0.91 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 2.82 = dichiarato 2.82 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.47 EUR (0.019R): RR dopo costi 2.80 |
| passo_08 | ok | stop 7225.28 dal lato corretto, 133.1 pip = 0.7 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=2.82 su distanza stop 1.33143 e target 3.75 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1878 x stop 1.33143 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.85 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 7223.95 = chiusura 7223.95 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 27. XAUUSD · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:01:08Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3777.28, "range_low": 3756.97, "equilibrio": 3767.125}
- **Entry / SL / TP:** 3776.66 / 3778.87 / 3767.12
- **RR:** 4.32 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1133
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.358 e -0.388)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M15 · short premium_discount — ingresso 3776.66, stop 3778.87, target 3767.12, RR 4.32. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T09:15:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.83286 contro 1.81857 di 100 barre prima: rapporto 1.01 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 4.32 = dichiarato 4.32 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.28 EUR (0.011R): RR dopo costi 4.31 |
| passo_08 | ok | stop 3778.87 dal lato corretto, 220.6 pip = 1.2 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=4.32 su distanza stop 2.20614 e target 9.535 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1133 x stop 2.20614 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.83286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3776.66 = chiusura 3776.66 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 28. XAUUSD · M30 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:01:08Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3777.28, "range_low": 3749.87, "equilibrio": 3763.575}
- **Entry / SL / TP:** 3776.66 / 3777.31 / 3763.57
- **RR:** 20.13 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.3846
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.358 e -0.388)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M30 · short premium_discount — ingresso 3776.66, stop 3777.31, target 3763.57, RR 20.13. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T09:30:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 10 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.83286 contro 1.81857 di 100 barre prima: rapporto 1.01 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 20.13 = dichiarato 20.13 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.96 EUR (0.038R): RR dopo costi 20.09 |
| passo_08 | ok | stop 3777.31 dal lato corretto, 65.0 pip = 0.4 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=20.13 su distanza stop 0.65 e target 13.085 |
| passo_10 | ok | rischio 25 EUR = lotti 0.3846 x stop 0.65 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.83286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3776.66 = chiusura 3776.66 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 29. XAUUSD · M5 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:01:08Z (barra 2026-12-09T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 3777.28, "range_low": 3756.97, "equilibrio": 3767.125}
- **Entry / SL / TP:** 3776.66 / 3778.34 / 3767.12
- **RR:** 5.69 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.1491
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (segno non stabile: meta' +0.358 e -0.388)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> XAUUSD · M5 · short premium_discount — ingresso 3776.66, stop 3778.34, target 3767.12, RR 5.69. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-09T09:00:00Z, chiusura prevista 2026-12-09T09:05:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [3749.87, 3784.33] delle 60 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 1.83286 contro 1.81857 di 100 barre prima: rapporto 1.01 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 5.69 = dichiarato 5.69 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.37 EUR (0.015R): RR dopo costi 5.68 |
| passo_08 | ok | stop 3778.34 dal lato corretto, 167.7 pip = 0.9 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=5.69 su distanza stop 1.67686 e target 9.535 |
| passo_10 | ok | rischio 25 EUR = lotti 0.1491 x stop 1.67686 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=1.83286 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 61 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 3776.66 = chiusura 3776.66 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

## 30. US30 · M15 · premium_discount

- **Timestamp UTC:** 2026-12-09T09:01:39Z (barra 2026-12-08T09:00:00Z, in formazione)
- **Sessione:** Londra (08:00-17:00 UTC)
- **Direzione:** short
- **Livelli chiave:** {"range_high": 50562.0, "range_low": 50463.0, "equilibrio": 50512.5}
- **Entry / SL / TP:** 50562 / 50568.7 / 50512.5
- **RR:** 7.40 · **Rischio ipotetico:** 25 EUR · **Lotti ipotetici:** 0.0374
- **Stato:** osservata — presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Confidenza:** alta (78/100) — 18 controlli misurati su 22 dichiarati, peso misurato 25 su 29 punti-peso: 22.75 punti su 29; componente storica assente: 6 trade chiusi attribuiti a «premium_discount» in C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\risultati\ML_POST_TRADE.json: sotto il campione minimo dichiarato (20), la componente storica vale 0 e non entra nel punteggio; DXY non disponibile: nessuna modifica al punteggio (nessun indice dollaro ne' proxy con dati freschi)
- **Provenienza dati:** {"dati": "GET /history (ponte DEMO, sola lettura)", "url": "http://127.0.0.1:8001/history?symbol=US30&timeframe=M1&count=300", "utc_offset_seconds_applied": 7200, "digits": 2, "candele_m1_ricevute": 300, "candele_m1_scartate": 0, "candele_m1_valide": 300, "formazione_via": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "moduli": "regole semplici dichiarate (import agente7 fallito: FileNotFoundError)", "dettaglio": "prezzo in premio (sopra il 50% del range)"}

**Testo da mostrare accanto al grafico**

> US30 · M15 · short premium_discount — ingresso 50562, stop 50568.7, target 50512.5, RR 7.40. osservata: presenti controlli da confermare: passo_02, passo_03, tf_M15. Solo osservazione: nessun ordine inviato.

**Checklist — 22 controlli**

| controllo | esito | nota |
|---|---|---|
| passo_01 | ok | GET /history, utc_offset_seconds_applied=7200; timestamp UTC crescenti=True; nessuna candela inventata nei buchi |
| passo_02 | attenzione | barra in formazione (live): prezzo provvisorio; barra 2026-12-08T09:00:00Z, chiusura prevista 2026-12-08T09:15:00Z |
| passo_03 | attenzione | sessione Londra (08:00-17:00 UTC) fuori la fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| passo_04 | ok | 3 livelli dentro il range [50409, 50562] delle 20 barre prima della barra di segnale: nessun look-ahead |
| passo_05 | ok | ATR14 12.4643 contro 8.21429 di 100 barre prima: rapporto 1.52 dentro la fascia 0.5-2.5 |
| passo_06 | ok | trigger premium_discount, direzione -1, RR ricalcolato dai livelli 7.40 = dichiarato 7.40 |
| passo_07 | ok | costi 1 pip + 1.50 EUR/lotto = 0.09 EUR (0.004R): RR dopo costi 7.40 |
| passo_08 | ok | stop 50568.7 dal lato corretto, 669.3 pip = 0.5 ATR14 (minimo 25 pip) |
| passo_09 | ok | RR=7.40 su distanza stop 6.69286 e target 49.5 |
| passo_10 | ok | rischio 25 EUR = lotti 0.0374 x stop 6.69286 x 100 EUR per 1,00 di prezzo |
| passo_11 | non_verificabile | nessun accesso al conto: posizioni ed esposizione non leggibili |
| passo_12 | non_verificabile | equity e limiti 5%/10% non leggibili in sola lettura |
| passo_13 | ok | nessuna condizione di stop rilevata su 300 candele: offset 7200, timestamp crescenti, nessun duplicato, ATR14=12.4643 |
| passo_14 | ok | voce completa: 13 campi obbligatori presenti; scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json |
| passo_15 | non_verificabile | nessuna posizione reale: BE, trailing e quote non applicabili |
| tf_M1 | ok | 300 candele M1 nella finestra |
| tf_M5 | ok | 60 barre M5 aggregate |
| tf_M15 | attenzione | sessione Londra (08:00-17:00 UTC); fascia dichiarata Londra 08-17 / New York 13-22 UTC |
| tf_M30 | ok | 11 barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile |
| tf_H1 | ok | 6 barre H1, tutte multipli di 3600 secondi e 300 M1 aggregate: 60 minuti veri |
| modalita_replay | non_applicabile | il monitor osserva solo la barra in formazione |
| modalita_live | ok | entrata 50562 = chiusura 50562 della barra in formazione, aggiornata a ogni M1; nessun ordine inviato |

---

**Nota finale.** Questi numeri sono osservazioni su dati del conto DEMO e simulazioni con capitale ipotetico di 10.000 EUR: non sono un conto reale, non validano una strategia e non costituiscono un invito a operare.
