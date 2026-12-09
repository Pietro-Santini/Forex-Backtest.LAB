# ML POST TRADE — comprensione aperture/chiusure

> Sola lettura: nessun ordine, nessuna modifica di stop/target, nessuna chiusura, nessuna pubblicazione. Ogni dato mancante è dichiarato.

- **Schema**: `ml-post-trade-1`
- **Generato**: 2026-12-09T09:36:30Z
- **Firma sorgenti**: `8ab4551bc01c5e6a6c29b79358907b797f86eaec92dfb19b077389ebccdc78cd`
- **Idempotenza**: fonti cambiate
- **Posizioni analizzate**: 75 (aperte 13, chiuse recenti 62, finestra 7 giorni)
- **Strategia nota**: 70 / 75
- **Conto**: 10013846026.00 / MetaQuotes-Demo — demo: True (demo confermata: login=10013846026, server=MetaQuotes-Demo, trade_mode=0, reale=false)
- **Ordini inviati da questo modulo**: 0

## Snapshot dichiarato

| fonte | stato | byte | sha256 (12) | offset UTC applicato |
|---|---|---:|---|---|
| ESITI_TRADE_CONDIVISI.json | ok | 5138 | 419c67e39ef0 | — |
| OPPORTUNITA_LIVE.json | ok | 219506 | 920dbc433e63 | — |
| REGISTRO_TRADE_LIVE.json | ok | 5989346 | bf213a85f936 | — |
| uscita2_regole.json | assente | 0 | dato non dis | — |
| controllo_posizioni_eventi_2026-12-08.json | ok | 20120680 | c4ac584991ca | — |
| controllo_posizioni_eventi_2026-12-09.json | ok | 480204 | c5f1a19adfd6 | — |
| GET /positions | ok | 2403 | a7edfb2f04ea | — |
| GET /account | ok | 243 | 6ab59e4531ab | — |
| GET /account_history | ok | 171967 | 506dcfd93387 | — |
| GET /history EURUSD M1 | ok | 981586 | 6b7a63a7ab19 | 7200 |
| GET /history EURUSD M5 | ok | 197913 | 7f1e6a932d89 | 7200 |
| GET /history EURUSD M15 | ok | 198936 | cd6874c4e8e6 | 7200 |
| GET /history GBPUSD M1 | ok | 1025096 | 744957ee508d | 7200 |
| GET /history GBPUSD M5 | ok | 206549 | 76eb4c338487 | 7200 |
| GET /history GBPUSD M15 | ok | 206822 | 3dfbd9f751b3 | 7200 |
| GET /history XAUUSD M1 | ok | 975668 | 28c560b949ea | 7200 |
| GET /history XAUUSD M5 | ok | 196394 | 32aa211ca002 | 7200 |
| GET /history XAUUSD M15 | ok | 197294 | 006385650e43 | 7200 |

Le candele sono state lette con GET e usate così come restituite: nessuna candela inventata, nessun riempimento dei buchi, nessun fuso ricalcolato a mano.

## Apprendimento (statistiche descrittive)

- Trade chiusi nel campione: **0**; P/L netto medio **dato non disponibile EUR**; win rate **dato non disponibile%**; SL **0**, TP **0**; frequenza SL **dato non disponibile%**.
- Regole dichiarate in `uscita2_regole.json`:

| id | condizione | trade | P/L medio EUR | win rate % |
|---|---|---:|---:|---:|

## Posizioni

### 153032470317 — XAUUSD SELL — APERTA

- **Lotti**: 0.0800 — **entry**: 3779.13 — **SL**: 3784.49 — **TP**: 3767.27 — **P/L EUR**: -16.57
- **Apertura**: 2026-12-09T09:31:22.499000Z — **Chiusura**: dato non disponibile — **Fonte**: GET /positions
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-09T09:30:07Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: Londra (08-13 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 5 | no | no | no | 1 | 0.00 | 0.70 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 1 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile: barre sufficienti non disponibili | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile: barre sufficienti non disponibili | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-09T09:33:00Z superiore 2.27 (1.37 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 5.36 price / 39.45 EUR; RR dopo costi attuale: 2.181; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.7R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.7R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0526087, "costo_eur": 0.3872, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.24, "commissione_price": 0.0326087, "pip_size_usato": 0.01, "valore_unita_eur_usato": 7.36}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.7R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.7R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": -16.57, "prezzo_corrente": 3781.38, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

### 153032461579 — XAUUSD SELL — APERTA

- **Lotti**: 0.0700 — **entry**: 3777.96 — **SL**: 3783.72 — **TP**: 3766.88 — **P/L EUR**: -22.04
- **Apertura**: 2026-12-09T09:30:04.128000Z — **Chiusura**: dato non disponibile — **Fonte**: GET /positions
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-09T09:30:01Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: Londra (08-13 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 6 | no | no | no | 1 | 0.00 | 0.85 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 1 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile: barre sufficienti non disponibili | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile: barre sufficienti non disponibili | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-09T09:33:00Z superiore 2.27 (1.30 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 5.76 price / 37.09 EUR; RR dopo costi attuale: 1.897; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.85R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3784.3 — MAE massima misurata 0.85R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.725
- Costi dichiarati: {"costo_price": 0.0526087, "costo_eur": 0.3388, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.21, "commissione_price": 0.0326087, "pip_size_usato": 0.01, "valore_unita_eur_usato": 6.44}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.85R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.85R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": -22.04, "prezzo_corrente": 3781.38, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

### 600626754 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.1000 — **entry**: 3775.81 — **SL**: 3771.69 — **TP**: 3782.28 — **P/L EUR**: -46.34
- **Apertura**: 2026-12-08T15:23:21Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-08T15:23:15Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | sì | sì | 0 | 1.45 | 1.71 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M5 | 20 | no | no | no | 0 | 1.63 | 1.98 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 10 | no | no | no | 0 | 1.63 | 1.98 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 4.11743 price / 411.74 EUR; RR dopo costi attuale: 1.558; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.98R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3766.64 — MAE massima misurata 1.98R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3782.51 — escursione favorevole massima misurata 1.63R, oltre il target attuale
- RR dopo costi con stop proposto: 0.702
- Costi dichiarati: {"costo_price": 0.023, "costo_eur": 2.3, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.3, "commissione_price": 0.003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1'] | MAE massima fino alla chiusura: 1.98R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.98R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3771.63, "pnl_netto_eur": -46.34, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 9.25, "r_realizzato": -1.0514, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) rottura di struttura avversa misurata su M1 MAE massima 1.98R prima della chiusura

### 600603890 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.1300 — **entry**: 3785.94 — **SL**: 3790.24 — **TP**: 3777.34 — **P/L EUR**: -56.51
- **Apertura**: 2026-12-08T15:02:09Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T15:02:03Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 3.99 | 1.28 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 20 | no | no | no | 0 | 3.99 | 1.00 | non regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M15 | 10 | no | no | no | 0 | 4.25 | 0.00 | regge | TP=True / SL=False | TP=True / SL=False | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 4.3 price / 430.0 EUR; RR dopo costi attuale: 1.983; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.28R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3792.53 — MAE massima misurata 1.28R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3767.67 — escursione favorevole massima misurata 4.25R, oltre il target attuale
- RR dopo costi con stop proposto: 1.297
- Costi dichiarati: {"costo_price": 0.0239, "costo_eur": 2.39, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.39, "commissione_price": 0.0039, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 1.28R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.28R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3790.24, "pnl_netto_eur": -56.51, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 2.05, "r_realizzato": -1.1469, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3790.24 e' stato toccato MAE massima 1.28R prima della chiusura

### 600588637 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0300 — **entry**: 45.37 — **SL**: 45.07 — **TP**: 45.95 — **P/L EUR**: -46.31
- **Apertura**: 2026-12-08T14:52:04Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T14:51:55Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.294 price / 1352.4 EUR; RR dopo costi attuale: 1.809; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02001957, "costo_eur": 92.09, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.09, "commissione_price": 1.957e-05, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.069, "pnl_netto_eur": -46.31, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 31.78, "r_realizzato": -1.2028, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 45.07 e' stato toccato

### 600583276 — XAGUSD SELL — APERTA

- **Lotti**: 0.0100 — **entry**: 45.18 — **SL**: 45.73 — **TP**: 44.08 — **P/L EUR**: -5.57
- **Apertura**: 2026-12-08T14:49:00Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T14:48:51Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.551 price / 2534.6 EUR; RR dopo costi attuale: 1.895; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": -5.57, "prezzo_corrente": 45.169, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: dato non disponibile: nessun timeframe con barre sufficienti

### 600580505 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0200 — **entry**: 45.28 — **SL**: 45.73 — **TP**: 44.39 — **P/L EUR**: 84.61
- **Apertura**: 2026-12-08T14:47:12Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T14:46:59Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.445 price / 2047.0 EUR; RR dopo costi attuale: 1.871; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02001304, "costo_eur": 92.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 1.304e-05, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 44.35, "pnl_netto_eur": 84.61, "motivo_broker": "successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)", "motivo_chiusura": "successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 620.68, "r_realizzato": 2.0437, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)

### 600577642 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0700 — **entry**: 3777.28 — **SL**: 3772.24 — **TP**: 3787.34 — **P/L EUR**: -51.11
- **Apertura**: 2026-12-08T14:45:08Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-08T14:44:59Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 0 | 2.81 | 1.68 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 20 | no | no | no | 0 | 2.81 | 1.68 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 10 | no | no | no | 0 | 2.81 | 1.91 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 5.04457 price / 504.46 EUR; RR dopo costi attuale: 1.98; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.91R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3766.41 — MAE massima misurata 1.91R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3791.45 — escursione favorevole massima misurata 2.81R, oltre il target attuale
- RR dopo costi con stop proposto: 0.921
- Costi dichiarati: {"costo_price": 0.0221, "costo_eur": 2.21, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.21, "commissione_price": 0.0021, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 1.91R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.91R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3772.03, "pnl_netto_eur": -51.11, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 3.9, "r_realizzato": -1.073, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) MAE massima 1.91R prima della chiusura

### 600567489 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0400 — **entry**: 45.48 — **SL**: 45.74 — **TP**: 44.98 — **P/L EUR**: 96.94
- **Apertura**: 2026-12-08T14:38:14Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: sweep_liquidita (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: sweep_liquidita; rilevato alle 2026-12-08T14:38:07Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: sweep di liquidità, zona toccata, liquidità pari/pregressa
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.254 price / 1168.4 EUR; RR dopo costi attuale: 1.781; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02002609, "costo_eur": 92.12, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.12, "commissione_price": 2.609e-05, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 44.961, "pnl_netto_eur": 96.94, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 58.1, "r_realizzato": 2.2044, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 44.98 e' stato raggiunto

### 600565892 — EURUSD BUY — APERTA

- **Lotti**: 0.1600 — **entry**: 1.09 — **SL**: 1.08 — **TP**: 1.09 — **P/L EUR**: -0.88
- **Apertura**: 2026-12-08T14:37:17Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:37:10Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | sì | sì | 1 | 0.01 | 0.66 | non regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 0.27 | 0.66 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 0.27 | 0.66 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M1 2026-12-08T14:57:00Z superiore 0.0 (1.06 ATR); M5 2026-12-08T14:55:00Z superiore 0.0 (1.13 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.00339 price / 311.88 EUR; RR dopo costi attuale: 1.829; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.66R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.66R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.00020522, "costo_eur": 18.88, "componenti": {"slippage_price_2_pip": 0.0002, "commissione_eur_2_x_1_50_per_lotto": 0.48, "commissione_price": 5.22e-06, "pip_size_usato": 0.0001, "valore_unita_eur_usato": 92000.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1'] | MAE massima fino alla chiusura: 0.66R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.66R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": -0.88, "prezzo_corrente": 1.08667, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: non regge (misurato mentre la posizione era aperta)

### 600560164 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0200 — **entry**: 45.49 — **SL**: 45.02 — **TP**: 46.43 — **P/L EUR**: -46.20
- **Apertura**: 2026-12-08T14:36:08Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:36:01Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.468 price / 2152.8 EUR; RR dopo costi attuale: 1.877; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02001304, "costo_eur": 92.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 1.304e-05, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.027, "pnl_netto_eur": -46.2, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 50.77, "r_realizzato": -1.1234, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 45.02 e' stato toccato

### 600559798 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3788.99 — **SL**: 3763.68 — **TP**: 3839.61 — **P/L EUR**: -26.17
- **Apertura**: 2026-12-08T14:36:01Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:35:55Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 5 | 0.36 | 0.80 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | no | no | 0 | 0.10 | 0.80 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 0 | 0.10 | 0.84 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-08T15:11:00Z inferiore 2.56 (1.28 ATR); M1 2026-12-08T15:33:00Z inferiore 2.52 (1.26 ATR); M1 2026-12-08T15:36:00Z inferiore 2.08 (1.04 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 25.31 price / 2531.0 EUR; RR dopo costi attuale: 1.998; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.84R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3761.34 — MAE massima misurata 0.84R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.829
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.84R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.84R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3763.56, "pnl_netto_eur": -26.17, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 317.53, "r_realizzato": -0.9682, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) MAE massima 0.84R prima della chiusura

### 600556699 — GBPUSD BUY — APERTA

- **Lotti**: 0.1700 — **entry**: 1.30 — **SL**: 1.30 — **TP**: 1.31 — **P/L EUR**: 36.14
- **Apertura**: 2026-12-08T14:34:31Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:34:24Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | sì | sì | 1 | 0.12 | 0.78 | non regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | sì | no | 0 | 0.41 | 0.78 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 0.41 | 0.78 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M1 2026-12-08T14:39:00Z inferiore 0.0 (1.21 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.00251 price / 293.67 EUR; RR dopo costi attuale: 1.774; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.78R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.78R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.00020436, "costo_eur": 23.91, "componenti": {"slippage_price_2_pip": 0.0002, "commissione_eur_2_x_1_50_per_lotto": 0.51, "commissione_price": 4.36e-06, "pip_size_usato": 0.0001, "valore_unita_eur_usato": 117000.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1'] | MAE massima fino alla chiusura: 0.78R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.78R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": 36.14, "prezzo_corrente": 1.30015, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: non regge (misurato mentre la posizione era aperta)

### 600550222 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0300 — **entry**: 45.34 — **SL**: 44.99 — **TP**: 46.04 — **P/L EUR**: -56.20
- **Apertura**: 2026-12-08T14:31:21Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:31:16Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.35 price / 1610.0 EUR; RR dopo costi attuale: 1.838; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02001957, "costo_eur": 92.09, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.09, "commissione_price": 1.957e-05, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 44.991, "pnl_netto_eur": -56.2, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 56.33, "r_realizzato": -1.1669, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 44.99 e' stato toccato

### 600547619 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3784.54 — **SL**: 3755.32 — **TP**: 3842.98 — **P/L EUR**: -28.66
- **Apertura**: 2026-12-08T14:30:05Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:30:03Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 8 | 0.58 | 0.45 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 0.58 | 0.54 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 0 | 0.24 | 0.58 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-08T15:11:00Z inferiore 2.56 (1.52 ATR); M1 2026-12-08T15:04:00Z superiore 2.07 (1.23 ATR); M1 2026-12-08T14:44:00Z superiore 2.02 (1.20 ATR); M5 2026-12-08T14:35:00Z superiore 13.25 (2.87 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 29.22 price / 2922.0 EUR; RR dopo costi attuale: 1.998; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.58R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.58R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.58R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.58R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3755.22, "pnl_netto_eur": -28.66, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 425.15, "r_realizzato": -0.9566, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) MAE massima 0.58R prima della chiusura

### 600544907 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0300 — **entry**: 45.30 — **SL**: 44.99 — **TP**: 45.93 — **P/L EUR**: -47.70
- **Apertura**: 2026-12-08T14:28:39Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:28:32Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.312 price / 1435.2 EUR; RR dopo costi attuale: 1.819; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02001957, "costo_eur": 92.09, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.09, "commissione_price": 1.957e-05, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 44.991, "pnl_netto_eur": -47.7, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 59.03, "r_realizzato": -1.156, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 44.99 e' stato toccato

### 600540885 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0200 — **entry**: 3780.08 — **SL**: 3761.65 — **TP**: 3816.94 — **P/L EUR**: -33.36
- **Apertura**: 2026-12-08T14:25:15Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:25:07Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 9 | 1.16 | 0.47 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 1.16 | 0.61 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 1.16 | 0.67 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)
- **Ombre/spike rilevate**: M1 2026-12-08T15:11:00Z inferiore 2.56 (1.47 ATR); M1 2026-12-08T15:04:00Z superiore 2.07 (1.19 ATR); M1 2026-12-08T14:44:00Z superiore 2.02 (1.16 ATR); M5 2026-12-08T14:35:00Z superiore 13.25 (2.92 ATR); M15 2026-12-08T14:30:00Z superiore 17.69 (1.69 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 18.43 price / 1843.0 EUR; RR dopo costi attuale: 1.997; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.67R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.67R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: target a 3794.82 — MFE massima misurata 1.16R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0206, "costo_eur": 2.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 0.0006, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.67R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.67R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3761.62, "pnl_netto_eur": -33.36, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 334.05, "r_realizzato": -0.9515, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) MAE massima 0.67R prima della chiusura

### 600534460 — EURUSD BUY — APERTA

- **Lotti**: 0.2100 — **entry**: 1.09 — **SL**: 1.08 — **TP**: 1.09 — **P/L EUR**: 16.62
- **Apertura**: 2026-12-08T14:16:35Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:16:30Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 3 | 0.39 | 0.46 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 2 | 0.67 | 0.55 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 0.69 | 0.55 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-08T14:57:00Z superiore 0.0 (1.24 ATR); M1 2026-12-08T14:52:00Z inferiore 0.0 (1.17 ATR); M1 2026-12-08T14:21:00Z superiore 0.0 (1.10 ATR); M5 2026-12-08T14:55:00Z superiore 0.0 (1.29 ATR); M5 2026-12-08T14:30:00Z inferiore 0.0 (1.03 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.00254 price / 233.68 EUR; RR dopo costi attuale: 1.774; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.55R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.55R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.00020685, "costo_eur": 19.03, "componenti": {"slippage_price_2_pip": 0.0002, "commissione_eur_2_x_1_50_per_lotto": 0.63, "commissione_price": 6.85e-06, "pip_size_usato": 0.0001, "valore_unita_eur_usato": 92000.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.55R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.55R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": 16.62, "prezzo_corrente": 1.08578, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

### 600533305 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0200 — **entry**: 3776.03 — **SL**: 3755.88 — **TP**: 3816.33 — **P/L EUR**: -38.48
- **Apertura**: 2026-12-08T14:15:53Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:15:46Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 4 | 1.26 | 0.23 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 1.26 | 0.36 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 1.26 | 0.41 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)
- **Ombre/spike rilevate**: M1 2026-12-08T15:11:00Z inferiore 2.56 (1.31 ATR); M1 2026-12-08T15:04:00Z superiore 2.07 (1.06 ATR); M1 2026-12-08T14:44:00Z superiore 2.02 (1.03 ATR); M5 2026-12-08T14:35:00Z superiore 13.25 (2.71 ATR); M15 2026-12-08T14:30:00Z superiore 17.69 (1.69 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 20.15 price / 2015.0 EUR; RR dopo costi attuale: 1.997; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.41R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.41R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: target a 3792.15 — MFE massima misurata 1.26R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0206, "costo_eur": 2.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 0.0006, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.41R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.41R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3755.84, "pnl_netto_eur": -38.48, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 424.18, "r_realizzato": -0.9483, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) MAE massima 0.41R prima della chiusura

### 600532253 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.1200 — **entry**: 3774.40 — **SL**: 3778.44 — **TP**: 3766.91 — **P/L EUR**: -47.88
- **Apertura**: 2026-12-08T14:15:04Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-08T14:15:02Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | sì | sì | 4 | 0.73 | 6.70 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M5 | 20 | no | sì | sì | 1 | 1.39 | 6.70 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M15 | 10 | no | sì | no | 1 | 1.67 | 6.70 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M1 2026-12-08T15:11:00Z inferiore 2.56 (1.31 ATR); M1 2026-12-08T15:04:00Z superiore 2.07 (1.06 ATR); M1 2026-12-08T14:44:00Z superiore 2.02 (1.03 ATR); M5 2026-12-08T14:35:00Z superiore 13.25 (2.71 ATR); M15 2026-12-08T14:30:00Z superiore 17.69 (1.69 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 4.03986 price / 403.99 EUR; RR dopo costi attuale: 1.839; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 6.7R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3802.48 — MAE massima misurata 6.7R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: target a 3771.17 — MFE massima misurata 1.67R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 0.266
- Costi dichiarati: {"costo_price": 0.0236, "costo_eur": 2.36, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.36, "commissione_price": 0.0036, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1', 'M5'] | MAE massima fino alla chiusura: 6.7R | MAE massima includendo le barre dopo la chiusura (solo informativa): 6.7R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3778.64, "pnl_netto_eur": -47.88, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 1.65, "r_realizzato": -0.9804, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) rottura di struttura avversa misurata su M1, M5 MAE massima 6.7R prima della chiusura

### 600524664 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0200 — **entry**: 3774.09 — **SL**: 3755.86 — **TP**: 3810.55 — **P/L EUR**: -37.04
- **Apertura**: 2026-12-08T14:03:06Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T14:02:59Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 1.50 | 0.25 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 1.50 | 0.29 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 1.50 | 0.29 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)
- **Ombre/spike rilevate**: M5 2026-12-08T14:35:00Z superiore 13.25 (2.38 ATR); M15 2026-12-08T14:30:00Z superiore 17.69 (1.81 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 18.23 price / 1823.0 EUR; RR dopo costi attuale: 1.997; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: stop a 3764.98 — MAE massima misurata 0.29R (soglia dichiarata 0,4R) e validazione regge (escursione favorevole >= 1R prima della chiusura)
- Stop più largo: non applicabile — MAE massima 0.29R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: target a 3788.67 — MFE massima misurata 1.5R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0206, "costo_eur": 2.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 0.0006, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.29R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.29R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3755.84, "pnl_netto_eur": -37.04, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 436.97, "r_realizzato": -0.9537, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3755.86 e' stato toccato MAE massima 0.29R prima della chiusura

### 600521564 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0400 — **entry**: 3760.38 — **SL**: 3756.11 — **TP**: 3768.92 — **P/L EUR**: 3.13
- **Apertura**: 2026-12-08T14:00:25Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: sweep_liquidita (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: sweep_liquidita; rilevato alle 2026-12-08T13:31:04Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: sweep di liquidità, zona toccata, liquidità pari/pregressa
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 1 | 9.62 | 0.00 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 9.62 | 0.00 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 9.62 | 0.00 | regge | TP=True / SL=False | TP=True / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)
- **Ombre/spike rilevate**: M1 2026-12-08T14:06:00Z superiore 2.16 (1.00 ATR); M5 2026-12-08T14:35:00Z superiore 13.25 (2.38 ATR); M15 2026-12-08T14:30:00Z superiore 17.69 (1.81 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 4.27 price / 427.0 EUR; RR dopo costi attuale: 1.985; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: stop a 3758.24 — MAE massima misurata 0.0R (soglia dichiarata 0,4R) e validazione regge (escursione favorevole >= 1R prima della chiusura)
- Stop più largo: non applicabile — MAE massima 0.0R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3801.47 — escursione favorevole massima misurata 9.62R, oltre il target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0212, "costo_eur": 2.12, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.12, "commissione_price": 0.0012, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.0R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.0R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3769.0, "pnl_netto_eur": 3.13, "motivo_broker": "successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)", "motivo_chiusura": "successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 0.52, "r_realizzato": 0.0668, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato) MAE massima 0.0R prima della chiusura

### 600511997 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.1100 — **entry**: 3765.97 — **SL**: 3761.18 — **TP**: 3775.55 — **P/L EUR**: 95.46
- **Apertura**: 2026-12-08T13:50:08Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T13:50:07Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 1 | 7.41 | 0.13 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 7.41 | 0.00 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 7.41 | 0.00 | regge | TP=True / SL=False | TP=True / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)
- **Ombre/spike rilevate**: M1 2026-12-08T14:00:00Z inferiore 2.79 (1.29 ATR); M5 2026-12-08T14:35:00Z superiore 13.25 (2.41 ATR); M15 2026-12-08T14:30:00Z superiore 17.69 (1.85 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 4.79 price / 479.0 EUR; RR dopo costi attuale: 1.985; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: stop a 3763.57 — MAE massima misurata 0.13R (soglia dichiarata 0,4R) e validazione regge (escursione favorevole >= 1R prima della chiusura)
- Stop più largo: non applicabile — MAE massima 0.13R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3801.47 — escursione favorevole massima misurata 7.41R, oltre il target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0233, "costo_eur": 2.33, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.33, "commissione_price": 0.0033, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.13R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.13R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3775.63, "pnl_netto_eur": 95.46, "motivo_broker": "successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)", "motivo_chiusura": "successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 12.98, "r_realizzato": 1.9371, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato) MAE massima 0.13R prima della chiusura

### 600503542 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0400 — **entry**: 45.18 — **SL**: 44.91 — **TP**: 45.73 — **P/L EUR**: -61.40
- **Apertura**: 2026-12-08T13:38:29Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: sweep_liquidita (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: sweep_liquidita; rilevato alle 2026-12-08T13:38:25Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: sweep di liquidità, zona toccata, liquidità pari/pregressa
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.275 price / 1265.0 EUR; RR dopo costi attuale: 1.796; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02002609, "costo_eur": 92.12, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.12, "commissione_price": 2.609e-05, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 44.906, "pnl_netto_eur": -61.4, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 575.87, "r_realizzato": -1.264, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 44.91 e' stato toccato

### 600498125 — XAGUSD SELL — APERTA

- **Lotti**: 0.0100 — **entry**: 45.03 — **SL**: 45.77 — **TP**: 43.54 — **P/L EUR**: -11.69
- **Apertura**: 2026-12-08T13:32:26Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T13:32:19Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.746 price / 3431.6 EUR; RR dopo costi attuale: 1.922; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": -11.69, "prezzo_corrente": 45.027, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: dato non disponibile: nessun timeframe con barre sufficienti

### 600496322 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3757.74 — **SL**: 3788.78 — **TP**: 3695.66 — **P/L EUR**: -28.94
- **Apertura**: 2026-12-08T13:30:37Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T13:30:33Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | sì | sì | 2 | 0.02 | 0.91 | non regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | sì | sì | 1 | 0.00 | 1.41 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M15 | 10 | no | sì | no | 1 | 0.00 | 1.41 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M1 2026-12-08T14:00:00Z inferiore 2.79 (1.33 ATR); M1 2026-12-08T14:06:00Z superiore 2.16 (1.03 ATR); M5 2026-12-08T14:35:00Z superiore 13.25 (3.00 ATR); M15 2026-12-08T14:30:00Z superiore 17.69 (2.12 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 31.04 price / 3104.0 EUR; RR dopo costi attuale: 1.998; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.41R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3809.23 — MAE massima misurata 1.41R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.205
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1', 'M5'] | MAE massima fino alla chiusura: 1.41R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.41R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3789.01, "pnl_netto_eur": -28.94, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 63.83, "r_realizzato": -0.9348, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) rottura di struttura avversa misurata su M1, M5 MAE massima 1.41R prima della chiusura

### 153025584297 — USDJPY BUY — CHIUSA

- **Lotti**: 0.1300 — **entry**: 160.60 — **SL**: 160.33 — **TP**: 161.14 — **P/L EUR**: 40.25
- **Apertura**: 2026-12-08T09:02:02Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T09:01:59Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Londra (08-13 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.268 price / 169.64 EUR; RR dopo costi attuale: 1.806; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02061611, "costo_eur": 13.05, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.39, "commissione_price": 0.00061611, "pip_size_usato": 0.01, "valore_unita_eur_usato": 633.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 161.14, "pnl_netto_eur": 40.25, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 1256.37, "r_realizzato": 1.8527, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 161.140 e' stato raggiunto

### 153025552942 — USDJPY BUY — CHIUSA

- **Lotti**: 0.1300 — **entry**: 160.59 — **SL**: 160.33 — **TP**: 161.08 — **P/L EUR**: 36.70
- **Apertura**: 2026-12-08T08:56:12Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T08:56:00Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Londra (08-13 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.259 price / 163.95 EUR; RR dopo costi attuale: 1.693; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02061611, "costo_eur": 13.05, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.39, "commissione_price": 0.00061611, "pip_size_usato": 0.01, "valore_unita_eur_usato": 633.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 161.083, "pnl_netto_eur": 36.7, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 1257.8, "r_realizzato": 1.749, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 161.083 e' stato raggiunto

### 153025546784 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3772.95 — **SL**: 3792.14 — **TP**: 3734.36 — **P/L EUR**: -17.67
- **Apertura**: 2026-12-08T08:55:14Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T08:55:12Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Londra (08-13 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 0.04 | 0.55 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 0.04 | 0.66 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 0.04 | 0.76 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M5 2026-12-08T09:00:00Z superiore 4.61 (1.09 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 19.19 price / 1919.0 EUR; RR dopo costi attuale: 2.008; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.76R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.76R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.76R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.76R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3792.14, "pnl_netto_eur": -17.67, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 341.05, "r_realizzato": -0.9208, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3792.14 e' stato toccato MAE massima 0.76R prima della chiusura

### 153025546787 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3772.87 — **SL**: 3785.19 — **TP**: 3748.26 — **P/L EUR**: -11.35
- **Apertura**: 2026-12-08T08:55:14Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T08:55:12Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Londra (08-13 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 0.06 | 0.86 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 0.06 | 1.03 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M15 | 10 | sì | no | no | 0 | 0.06 | 1.19 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M5 2026-12-08T09:00:00Z superiore 4.61 (1.09 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 12.32 price / 1232.0 EUR; RR dopo costi attuale: 1.993; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.19R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3790.56 — MAE massima misurata 1.19R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.388
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 1.19R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.19R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3785.19, "pnl_netto_eur": -11.35, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 94.82, "r_realizzato": -0.9273, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3785.19 e' stato toccato MAE massima 1.19R prima della chiusura

### 153025514358 — EURUSD SELL — APERTA

- **Lotti**: 0.0900 — **entry**: 1.09 — **SL**: 1.09 — **TP**: 1.08 — **P/L EUR**: -7.62
- **Apertura**: 2026-12-08T08:48:22.095000Z — **Chiusura**: dato non disponibile — **Fonte**: GET /positions
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T08:48:15Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Londra (08-13 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 1 | 0.38 | 0.05 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 0 | 0.38 | 0.12 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 0.38 | 0.13 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-08T09:23:00Z superiore 0.00014 (1.00 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.00245 price / 20.31 EUR; RR dopo costi attuale: 1.807; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.13R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.13R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.00023257, "costo_eur": 1.9281, "componenti": {"slippage_price_2_pip": 0.0002, "commissione_eur_2_x_1_50_per_lotto": 0.27, "commissione_price": 3.257e-05, "pip_size_usato": 0.0001, "valore_unita_eur_usato": 8290.73}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.13R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.13R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": -7.62, "prezzo_corrente": 1.08646, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

### 153025197252 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.68 — **SL**: 45.97 — **TP**: 45.15 — **P/L EUR**: 24.80
- **Apertura**: 2026-12-08T07:44:55Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T07:44:50Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.29 price / 1334.0 EUR; RR dopo costi attuale: 1.671; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.145, "pnl_netto_eur": 24.8, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 343.22, "r_realizzato": 1.872, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 45.15 e' stato raggiunto

### 153025147271 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0200 — **entry**: 3780.95 — **SL**: 3791.42 — **TP**: 3760.55 — **P/L EUR**: 37.62
- **Apertura**: 2026-12-08T07:35:25Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T07:35:20Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 4 | 0.72 | 0.38 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 2 | 0.84 | 0.38 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 0 | 0.84 | 0.38 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-08T08:26:00Z inferiore 1.9 (1.28 ATR); M1 2026-12-08T08:31:00Z superiore 1.85 (1.24 ATR); M1 2026-12-08T08:16:00Z superiore 1.82 (1.22 ATR); M5 2026-12-08T09:00:00Z superiore 4.61 (1.27 ATR); M5 2026-12-08T08:30:00Z superiore 3.73 (1.03 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 10.47 price / 1047.0 EUR; RR dopo costi attuale: 1.943; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.38R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.38R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: target a 3772.57 — MFE massima misurata 0.84R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0206, "costo_eur": 2.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 0.0006, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.38R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.38R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3760.55, "pnl_netto_eur": 37.62, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 353.72, "r_realizzato": 1.7966, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 3760.55 e' stato raggiunto MAE massima 0.38R prima della chiusura

### 153025105992 — USDJPY SELL — CHIUSA

- **Lotti**: 0.1200 — **entry**: 160.39 — **SL**: 160.66 — **TP**: 159.83 — **P/L EUR**: -19.02
- **Apertura**: 2026-12-08T07:26:59Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T07:26:55Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.276 price / 174.71 EUR; RR dopo costi attuale: 1.802; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02056872, "costo_eur": 13.02, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.36, "commissione_price": 0.00056872, "pip_size_usato": 0.01, "valore_unita_eur_usato": 633.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 160.662, "pnl_netto_eur": -19.02, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 263.55, "r_realizzato": -0.9072, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 160.662 e' stato toccato

### 153025003950 — USDJPY SELL — CHIUSA

- **Lotti**: 0.1400 — **entry**: 160.42 — **SL**: 160.66 — **TP**: 159.91 — **P/L EUR**: -19.78
- **Apertura**: 2026-12-08T07:04:06Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T07:04:03Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.246 price / 155.72 EUR; RR dopo costi attuale: 1.835; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02066351, "costo_eur": 13.08, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.42, "commissione_price": 0.00066351, "pip_size_usato": 0.01, "valore_unita_eur_usato": 633.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 160.662, "pnl_netto_eur": -19.78, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 286.45, "r_realizzato": -0.9073, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 160.662 e' stato toccato

### 153024936890 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0500 — **entry**: 3784.28 — **SL**: 3788.69 — **TP**: 3778.14 — **P/L EUR**: -20.28
- **Apertura**: 2026-12-08T06:48:26Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-08T06:48:22Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | sì | sì | 1 | 1.98 | 1.46 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 20 | no | sì | sì | 0 | 2.47 | 1.46 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 10 | no | sì | no | 0 | 2.76 | 1.46 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M1 2026-12-08T07:25:00Z inferiore 1.78 (1.05 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 4.40514 price / 440.51 EUR; RR dopo costi attuale: 1.383; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.46R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3791.81 — MAE massima misurata 1.46R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3772.12 — escursione favorevole massima misurata 2.76R, oltre il target attuale
- RR dopo costi con stop proposto: 0.811
- Costi dichiarati: {"costo_price": 0.0215, "costo_eur": 2.15, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.15, "commissione_price": 0.0015, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1', 'M5'] | MAE massima fino alla chiusura: 1.46R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.46R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3788.69, "pnl_netto_eur": -20.28, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 8.13, "r_realizzato": -0.9207, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3788.69 e' stato toccato rottura di struttura avversa misurata su M1, M5 MAE massima 1.46R prima della chiusura

### 153024852738 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3786.64 — **SL**: 3772.93 — **TP**: 3813.28 — **P/L EUR**: -12.63
- **Apertura**: 2026-12-08T06:25:44Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T06:25:39Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 1 | 0.30 | 0.37 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 0 | 0.30 | 0.97 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 0.30 | 1.03 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M1 2026-12-08T07:25:00Z inferiore 1.78 (1.05 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 13.71 price / 1371.0 EUR; RR dopo costi attuale: 1.939; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.03R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3769.09 — MAE massima misurata 1.03R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.515
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 1.03R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.03R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3772.93, "pnl_netto_eur": -12.63, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 149.38, "r_realizzato": -0.9321, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3772.93 e' stato toccato MAE massima 1.03R prima della chiusura

### 153024847316 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3786.19 — **SL**: 3772.86 — **TP**: 3811.86 — **P/L EUR**: -12.28
- **Apertura**: 2026-12-08T06:24:46Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T06:24:42Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 0.34 | 0.34 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 0 | 0.34 | 0.96 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 0.34 | 1.03 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 13.33 price / 1333.0 EUR; RR dopo costi attuale: 1.921; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.03R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3769.19 — MAE massima misurata 1.03R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.507
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 1.03R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.03R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3772.86, "pnl_netto_eur": -12.28, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 150.38, "r_realizzato": -0.9317, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3772.86 e' stato toccato MAE massima 1.03R prima della chiusura

### 153024738590 — USDJPY BUY — CHIUSA

- **Lotti**: 0.1300 — **entry**: 160.63 — **SL**: 160.36 — **TP**: 161.16 — **P/L EUR**: -20.20
- **Apertura**: 2026-12-08T05:57:50Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T05:57:46Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.271 price / 171.54 EUR; RR dopo costi attuale: 1.747; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02061611, "costo_eur": 13.05, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.39, "commissione_price": 0.00061611, "pip_size_usato": 0.01, "valore_unita_eur_usato": 633.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 160.364, "pnl_netto_eur": -20.2, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 90.97, "r_realizzato": -0.9228, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 160.364 e' stato toccato

### 153024707294 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.99 — **SL**: 45.59 — **TP**: 46.95 — **P/L EUR**: -18.52
- **Apertura**: 2026-12-08T05:51:09Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T05:51:02Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.402 price / 1849.2 EUR; RR dopo costi attuale: 2.213; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.589, "pnl_netto_eur": -18.52, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 292.22, "r_realizzato": -1.0167, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 45.59 e' stato toccato

### 153024707303 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.99 — **SL**: 45.69 — **TP**: 46.74 — **P/L EUR**: -13.71
- **Apertura**: 2026-12-08T05:51:09Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T05:51:02Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.298 price / 1370.8 EUR; RR dopo costi attuale: 2.283; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.693, "pnl_netto_eur": -13.71, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 113.72, "r_realizzato": -1.0207, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 45.69 e' stato toccato

### 153024704643 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3784.70 — **SL**: 3768.01 — **TP**: 3816.01 — **P/L EUR**: -15.40
- **Apertura**: 2026-12-08T05:50:51Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T05:50:44Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 0.15 | 0.44 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 0 | 0.36 | 0.44 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 0.36 | 0.68 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 16.69 price / 1669.0 EUR; RR dopo costi attuale: 1.872; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.68R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.68R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.68R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.68R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3768.01, "pnl_netto_eur": -15.4, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 407.15, "r_realizzato": -0.9311, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3768.01 e' stato toccato MAE massima 0.68R prima della chiusura

### 153024685247 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0500 — **entry**: 3779.18 — **SL**: 3783.32 — **TP**: 3770.51 — **P/L EUR**: -19.05
- **Apertura**: 2026-12-08T05:46:47Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T05:46:43Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | sì | sì | 0 | 0.60 | 1.93 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M5 | 20 | no | sì | no | 0 | 0.43 | 2.79 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M15 | 10 | no | sì | no | 0 | 1.40 | 2.79 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 4.14 price / 414.0 EUR; RR dopo costi attuale: 2.078; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 2.79R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3791.74 — MAE massima misurata 2.79R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: target a 3775.87 — MFE massima misurata 1.4R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 0.687
- Costi dichiarati: {"costo_price": 0.0215, "costo_eur": 2.15, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.15, "commissione_price": 0.0015, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1'] | MAE massima fino alla chiusura: 2.79R | MAE massima includendo le barre dopo la chiusura (solo informativa): 2.79R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3783.32, "pnl_netto_eur": -19.05, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 3.37, "r_realizzato": -0.9431, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3783.32 e' stato toccato rottura di struttura avversa misurata su M1 MAE massima 2.79R prima della chiusura

### 153024609438 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0200 — **entry**: 3775.36 — **SL**: 3783.51 — **TP**: 3758.19 — **P/L EUR**: -15.00
- **Apertura**: 2026-12-08T05:30:27Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T05:30:24Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | sì | sì | 0 | 0.18 | 1.45 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M5 | 20 | no | sì | no | 0 | 0.18 | 1.88 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M15 | 10 | no | sì | no | 0 | 0.24 | 1.88 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 8.15 price / 815.0 EUR; RR dopo costi attuale: 2.099; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.88R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3792.75 — MAE massima misurata 1.88R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 0.985
- Costi dichiarati: {"costo_price": 0.0206, "costo_eur": 2.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 0.0006, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1'] | MAE massima fino alla chiusura: 1.88R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.88R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3783.51, "pnl_netto_eur": -15.0, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 19.72, "r_realizzato": -0.9202, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3783.51 e' stato toccato rottura di struttura avversa misurata su M1 MAE massima 1.88R prima della chiusura

### 153024572754 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0400 — **entry**: 3770.40 — **SL**: 3764.55 — **TP**: 3778.33 — **P/L EUR**: 29.19
- **Apertura**: 2026-12-08T05:19:30Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-08T05:19:27Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 2.64 | 0.22 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M5 | 20 | no | no | no | 0 | 3.11 | 0.22 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M15 | 10 | sì | no | no | 0 | 3.47 | 0.00 | regge | TP=True / SL=False | TP=True / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 5.84986 price / 584.99 EUR; RR dopo costi attuale: 1.347; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: stop a 3767.48 — MAE massima misurata 0.22R (soglia dichiarata 0,4R) e validazione regge (escursione favorevole >= 1R prima della chiusura)
- Stop più largo: non applicabile — MAE massima 0.22R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3790.71 — escursione favorevole massima misurata 3.47R, oltre il target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0212, "costo_eur": 2.12, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.12, "commissione_price": 0.0012, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.22R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.22R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3778.33, "pnl_netto_eur": 29.19, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 15.77, "r_realizzato": 1.2962, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 3778.33 e' stato raggiunto MAE massima 0.22R prima della chiusura

### 153024534133 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.82 — **SL**: 46.08 — **TP**: 45.30 — **P/L EUR**: 23.97
- **Apertura**: 2026-12-08T05:09:40Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: sweep_liquidita (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: sweep_liquidita; rilevato alle 2026-12-08T05:09:38Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: sweep di liquidità, zona toccata, liquidità pari/pregressa
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.26 price / 1196.0 EUR; RR dopo costi attuale: 1.786; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.299, "pnl_netto_eur": 23.97, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 482.28, "r_realizzato": 2.0042, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 45.30 e' stato raggiunto

### 153024534142 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.82 — **SL**: 46.08 — **TP**: 45.30 — **P/L EUR**: 23.97
- **Apertura**: 2026-12-08T05:09:40Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T05:09:38Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.26 price / 1196.0 EUR; RR dopo costi attuale: 1.786; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.299, "pnl_netto_eur": 23.97, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 482.28, "r_realizzato": 2.0042, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 45.30 e' stato raggiunto

### 153024498423 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.92 — **SL**: 45.60 — **TP**: 46.49 — **P/L EUR**: -14.65
- **Apertura**: 2026-12-08T05:02:01Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T05:01:54Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.318 price / 1462.8 EUR; RR dopo costi attuale: 1.627; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.599, "pnl_netto_eur": -14.65, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 340.97, "r_realizzato": -1.0143, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 45.60 e' stato toccato

### 153024449435 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3767.30 — **SL**: 3784.47 — **TP**: 3733.50 — **P/L EUR**: -15.80
- **Apertura**: 2026-12-08T04:50:13Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T04:50:08Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 3 | 0.01 | 1.02 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M5 | 20 | no | no | no | 0 | 0.00 | 1.16 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M15 | 10 | no | no | no | 0 | 0.00 | 1.36 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M1 2026-12-08T05:19:00Z inferiore 2.42 (1.58 ATR); M1 2026-12-08T05:32:00Z inferiore 1.55 (1.01 ATR); M1 2026-12-08T05:40:00Z inferiore 1.54 (1.00 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 17.17 price / 1717.0 EUR; RR dopo costi attuale: 1.965; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.36R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3795.0 — MAE massima misurata 1.36R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.219
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 1.36R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.36R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3784.47, "pnl_netto_eur": -15.8, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 60.53, "r_realizzato": -0.9112, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3784.47 e' stato toccato MAE massima 1.36R prima della chiusura

### 153024424418 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0500 — **entry**: 3773.20 — **SL**: 3768.89 — **TP**: 3780.51 — **P/L EUR**: -19.84
- **Apertura**: 2026-12-08T04:45:06Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-08T04:45:02Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | sì | sì | 3 | 2.38 | 1.59 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 20 | no | sì | no | 0 | 3.24 | 1.59 | non regge | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 10 | no | no | no | 0 | 4.06 | 0.95 | regge | TP=True / SL=False | TP=True / SL=False | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M1 2026-12-08T05:19:00Z inferiore 2.42 (1.58 ATR); M1 2026-12-08T05:32:00Z inferiore 1.55 (1.01 ATR); M1 2026-12-08T05:40:00Z inferiore 1.54 (1.00 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 4.31171 price / 431.17 EUR; RR dopo costi attuale: 1.681; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.59R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3765.25 — MAE massima misurata 1.59R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3790.71 — escursione favorevole massima misurata 4.06R, oltre il target attuale
- RR dopo costi con stop proposto: 0.914
- Costi dichiarati: {"costo_price": 0.0215, "costo_eur": 2.15, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.15, "commissione_price": 0.0015, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1'] | MAE massima fino alla chiusura: 1.59R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.59R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3768.89, "pnl_netto_eur": -19.84, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 4.88, "r_realizzato": -0.9535, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3768.89 e' stato toccato rottura di struttura avversa misurata su M1 MAE massima 1.59R prima della chiusura

### 153024401317 — USDJPY BUY — CHIUSA

- **Lotti**: 0.1400 — **entry**: 160.54 — **SL**: 160.29 — **TP**: 161.04 — **P/L EUR**: 40.01
- **Apertura**: 2026-12-08T04:38:45Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T04:38:40Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.256 price / 162.05 EUR; RR dopo costi attuale: 1.733; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02066351, "costo_eur": 13.08, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.42, "commissione_price": 0.00066351, "pip_size_usato": 0.01, "valore_unita_eur_usato": 633.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 161.043, "pnl_netto_eur": 40.01, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 1502.02, "r_realizzato": 1.7987, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 161.043 e' stato raggiunto

### 153024335320 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3774.00 — **SL**: 3791.21 — **TP**: 3739.10 — **P/L EUR**: -15.84
- **Apertura**: 2026-12-08T04:22:42Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T04:22:41Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 1 | 0.45 | 0.55 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 0 | 0.45 | 0.69 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 0.45 | 0.85 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-08T05:19:00Z inferiore 2.42 (1.55 ATR); M15 2026-12-08T05:00:00Z superiore 7.41 (1.08 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 17.21 price / 1721.0 EUR; RR dopo costi attuale: 2.024; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.85R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3792.87 — MAE massima misurata 0.85R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.846
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.85R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.85R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3791.21, "pnl_netto_eur": -15.84, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 613.3, "r_realizzato": -0.9204, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3791.21 e' stato toccato MAE massima 0.85R prima della chiusura

### 153024313802 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.70 — **SL**: 46.05 — **TP**: 45.00 — **P/L EUR**: -16.20
- **Apertura**: 2026-12-08T04:15:58Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T04:15:56Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.352 price / 1619.2 EUR; RR dopo costi attuale: 1.823; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 46.053, "pnl_netto_eur": -16.2, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 95.07, "r_realizzato": -1.012, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 46.05 e' stato toccato

### 153024311465 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3776.04 — **SL**: 3791.22 — **TP**: 3746.55 — **P/L EUR**: -13.97
- **Apertura**: 2026-12-08T04:15:34Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T04:15:33Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 0.64 | 0.49 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 0 | 0.64 | 0.64 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 0.64 | 0.83 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M15 2026-12-08T05:00:00Z superiore 7.41 (1.08 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 15.18 price / 1518.0 EUR; RR dopo costi attuale: 1.939; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.83R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3792.36 — MAE massima misurata 0.83R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.803
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.83R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.83R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3791.22, "pnl_netto_eur": -13.97, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 620.43, "r_realizzato": -0.9326, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3791.22 e' stato toccato MAE massima 0.83R prima della chiusura

### 153024296192 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.79 — **SL**: 46.05 — **TP**: 45.28 — **P/L EUR**: -12.15
- **Apertura**: 2026-12-08T04:11:35Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T04:11:31Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.264 price / 1214.4 EUR; RR dopo costi attuale: 1.725; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 46.053, "pnl_netto_eur": -12.15, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 99.48, "r_realizzato": -1.0005, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 46.05 e' stato toccato

### 153024294843 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0200 — **entry**: 3780.03 — **SL**: 3791.25 — **TP**: 3759.06 — **P/L EUR**: 2.04
- **Apertura**: 2026-12-08T04:11:11Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T04:11:02Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 1.22 | 0.31 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 0 | 1.22 | 0.52 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 1.22 | 0.64 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)
- **Ombre/spike rilevate**: M15 2026-12-08T05:00:00Z superiore 7.41 (1.04 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 11.22 price / 1122.0 EUR; RR dopo costi attuale: 1.864; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.64R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.64R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: target a 3771.05 — MFE massima misurata 1.22R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0206, "costo_eur": 2.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 0.0006, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.64R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.64R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3778.92, "pnl_netto_eur": 2.04, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 51.03, "r_realizzato": 0.0911, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) MAE massima 0.64R prima della chiusura

### 153024259708 — USDJPY BUY — CHIUSA

- **Lotti**: 0.1400 — **entry**: 160.48 — **SL**: 160.22 — **TP**: 160.99 — **P/L EUR**: 40.49
- **Apertura**: 2026-12-08T04:01:08Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T04:01:04Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.265 price / 167.74 EUR; RR dopo costi attuale: 1.699; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02066351, "costo_eur": 13.08, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.42, "commissione_price": 0.00066351, "pip_size_usato": 0.01, "valore_unita_eur_usato": 633.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 160.987, "pnl_netto_eur": 40.49, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 1493.97, "r_realizzato": 1.7709, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 160.987 e' stato raggiunto

### 153024255898 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0400 — **entry**: 3787.12 — **SL**: 3792.29 — **TP**: 3780.47 — **P/L EUR**: 24.47
- **Apertura**: 2026-12-08T04:00:06Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: premium_discount (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: premium_discount; rilevato alle 2026-12-08T04:00:01Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: premium/discount, zona di valore
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 0 | 4.02 | 0.20 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M5 | 20 | sì | no | no | 0 | 4.02 | 0.00 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M15 | 10 | sì | no | no | 1 | 4.02 | 0.01 | regge | TP=True / SL=False | TP=True / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)
- **Ombre/spike rilevate**: M15 2026-12-08T05:00:00Z superiore 7.41 (1.04 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 5.17171 price / 517.17 EUR; RR dopo costi attuale: 1.277; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: stop a 3789.71 — MAE massima misurata 0.2R (soglia dichiarata 0,4R) e validazione regge (escursione favorevole >= 1R prima della chiusura)
- Stop più largo: non applicabile — MAE massima 0.2R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3766.33 — escursione favorevole massima misurata 4.02R, oltre il target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0212, "costo_eur": 2.12, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.12, "commissione_price": 0.0012, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.2R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.2R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3780.47, "pnl_netto_eur": 24.47, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 10.97, "r_realizzato": 1.1829, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 3780.47 e' stato raggiunto MAE massima 0.2R prima della chiusura

### 153024234529 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3789.47 — **SL**: 3776.64 — **TP**: 3814.56 — **P/L EUR**: -11.80
- **Apertura**: 2026-12-08T03:53:52Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T03:53:49Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | sì | sì | 0 | 0.07 | 1.80 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M5 | 20 | no | sì | sì | 0 | 0.00 | 1.80 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M15 | 10 | no | no | no | 1 | 0.00 | 1.80 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)
- **Ombre/spike rilevate**: M15 2026-12-08T05:00:00Z superiore 7.41 (1.04 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 12.83 price / 1283.0 EUR; RR dopo costi attuale: 1.951; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.8R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3763.12 — MAE massima misurata 1.8R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 0.951
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: ['M1', 'M5'] | MAE massima fino alla chiusura: 1.8R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.8R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3776.64, "pnl_netto_eur": -11.8, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 20.98, "r_realizzato": -0.9335, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3776.64 e' stato toccato rottura di struttura avversa misurata su M1, M5 MAE massima 1.8R prima della chiusura

### 153024206765 — USDJPY BUY — CHIUSA

- **Lotti**: 0.1400 — **entry**: 160.47 — **SL**: 160.22 — **TP**: 160.97 — **P/L EUR**: 39.85
- **Apertura**: 2026-12-08T03:44:48Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T03:44:46Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.258 price / 163.31 EUR; RR dopo costi attuale: 1.713; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02066351, "costo_eur": 13.08, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.42, "commissione_price": 0.00066351, "pip_size_usato": 0.01, "valore_unita_eur_usato": 633.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 160.972, "pnl_netto_eur": 39.85, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 1349.85, "r_realizzato": 1.7844, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 160.972 e' stato raggiunto

### 153024194538 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 46.00 — **SL**: 45.70 — **TP**: 46.60 — **P/L EUR**: -13.62
- **Apertura**: 2026-12-08T03:40:34Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T03:40:29Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.296 price / 1361.6 EUR; RR dopo costi attuale: 1.829; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.705, "pnl_netto_eur": -13.62, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 35.18, "r_realizzato": -1.0281, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 45.70 e' stato toccato

### 153024191486 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 46.00 — **SL**: 45.60 — **TP**: 46.79 — **P/L EUR**: -18.61
- **Apertura**: 2026-12-08T03:39:43Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T03:39:37Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.404 price / 1858.4 EUR; RR dopo costi attuale: 1.816; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.597, "pnl_netto_eur": -18.61, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 423.32, "r_realizzato": -1.0165, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 45.60 e' stato toccato

### 153024105100 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.87 — **SL**: 46.13 — **TP**: 45.30 — **P/L EUR**: 25.91
- **Apertura**: 2026-12-08T03:12:47Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: sweep_liquidita (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: sweep_liquidita; rilevato alle 2026-12-08T02:43:00Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: sweep di liquidità, zona toccata, liquidità pari/pregressa
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.266 price / 1223.6 EUR; RR dopo costi attuale: 1.895; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.305, "pnl_netto_eur": 25.91, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 599.12, "r_realizzato": 2.1175, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 45.30 e' stato raggiunto

### 153024073965 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0200 — **entry**: 3782.34 — **SL**: 3792.95 — **TP**: 3776.17 — **P/L EUR**: 11.35
- **Apertura**: 2026-12-08T03:04:15Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: poc_vah_val (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: poc_vah_val; rilevato alle 2026-12-08T02:34:13Z; confidenza dichiarata: "alta"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: POC/VAH/VAL, value area, premium/discount
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 0 | 0.44 | 0.75 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | no | no | 0 | 1.10 | 0.75 | regge | TP=True / SL=False | TP=True / SL=False | 0 |
| M15 | 10 | no | no | no | 0 | 1.51 | 0.75 | regge | TP=True / SL=False | TP=True / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 10.61434 price / 1061.43 EUR; RR dopo costi attuale: 0.578; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.75R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.75R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: dato non disponibile — target già toccato: non misurabile se fosse stato più vicino
- TP più lontano: target a 3766.33 — escursione favorevole massima misurata 1.51R, oltre il target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0206, "costo_eur": 2.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 0.0006, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.75R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.75R | stop già a break-even: False | target toccato prima della chiusura: True | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3776.17, "pnl_netto_eur": 11.35, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 71.52, "r_realizzato": 0.5347, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 3776.17 e' stato raggiunto MAE massima 0.75R prima della chiusura

### 153024057624 — XAGUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.84 — **SL**: 45.55 — **TP**: 46.34 — **P/L EUR**: -13.18
- **Apertura**: 2026-12-08T02:59:59Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T02:55:05Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.286 price / 1315.6 EUR; RR dopo costi attuale: 1.569; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.549, "pnl_netto_eur": -13.18, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 465.03, "r_realizzato": -1.0233, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 45.55 e' stato toccato

### 153024057629 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3780.48 — **SL**: 3768.32 — **TP**: 3795.68 — **P/L EUR**: -11.20
- **Apertura**: 2026-12-08T02:59:59Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T02:52:25Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 0 | 0.81 | 0.23 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | no | no | 0 | 0.81 | 0.81 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 0 | 0.81 | 1.16 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 12.16 price / 1216.0 EUR; RR dopo costi attuale: 1.246; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 1.16R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3763.29 — MAE massima misurata 1.16R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: target a 3790.21 — MFE massima misurata 0.81R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 0.882
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 1.16R | MAE massima includendo le barre dopo la chiusura (solo informativa): 1.16R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3768.32, "pnl_netto_eur": -11.2, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 110.05, "r_realizzato": -0.9326, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3768.32 e' stato toccato MAE massima 1.16R prima della chiusura

### 153024057632 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 3780.29 — **SL**: 3794.56 — **TP**: 3743.08 — **P/L EUR**: -13.13
- **Apertura**: 2026-12-08T02:59:59Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: choch_mss (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: choch_mss; rilevato alle 2026-12-08T02:43:46Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ChoCH, MSS, rottura di struttura
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 0 | 0.18 | 0.70 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | no | no | 0 | 0.67 | 0.70 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 0 | 0.98 | 0.70 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 14.27 price / 1427.0 EUR; RR dopo costi attuale: 2.602; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.7R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.7R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: target a 3768.87 — MFE massima misurata 0.98R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0203, "costo_eur": 2.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0003, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.7R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.7R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3794.56, "pnl_netto_eur": -13.13, "motivo_broker": "SL", "motivo_chiusura": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 696.32, "r_realizzato": -0.9227, "stop_toccato": true, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a SL: il livello registro 3794.56 e' stato toccato MAE massima 0.7R prima della chiusura

### 153024057639 — XAUUSD SELL — CHIUSA

- **Lotti**: 0.0200 — **entry**: 3780.29 — **SL**: 3792.06 — **TP**: 3753.75 — **P/L EUR**: 2.52
- **Apertura**: 2026-12-08T02:59:59Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T02:43:00Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 0 | 0.22 | 0.85 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | no | no | 0 | 0.82 | 0.85 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 0 | 1.19 | 0.85 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: regge (escursione favorevole >= 1R prima della chiusura)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 11.77 price / 1177.0 EUR; RR dopo costi attuale: 2.249; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.85R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3793.27 — MAE massima misurata 0.85R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: target a 3770.87 — MFE massima misurata 1.19R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 2.04
- Costi dichiarati: {"costo_price": 0.0206, "costo_eur": 2.06, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.06, "commissione_price": 0.0006, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.85R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.85R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3778.92, "pnl_netto_eur": 2.52, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 122.23, "r_realizzato": 0.1074, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) MAE massima 0.85R prima della chiusura

### 153024057682 — XAGUSD SELL — CHIUSA

- **Lotti**: 0.0100 — **entry**: 45.83 — **SL**: 46.14 — **TP**: 45.39 — **P/L EUR**: 20.21
- **Apertura**: 2026-12-08T02:59:59Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: sweep_liquidita (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: sweep_liquidita; rilevato alle 2026-12-08T02:42:38Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: sweep di liquidità, zona toccata, liquidità pari/pregressa
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M5 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |
| M15 | 0 | dato non disponibile | dato non disponibile | dato non disponibile | 0 | dato non disponibile | dato non disponibile | dato non disponibile | TP=True / SL=True | TP=True / SL=True | 0 |

- **Validazione globale**: dato non disponibile: nessun timeframe con barre sufficienti

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.318 price / 1462.8 EUR; RR dopo costi attuale: 1.237; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — dati insufficienti
- Stop più largo: non applicabile — dati insufficienti
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.02000652, "costo_eur": 92.03, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 6.52e-06, "pip_size_usato": 0.01, "valore_unita_eur_usato": 4600.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: dato non disponibileR | MAE massima includendo le barre dopo la chiusura (solo informativa): dato non disponibileR | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 45.387, "pnl_netto_eur": 20.21, "motivo_broker": "TP", "motivo_chiusura": "successo: target raggiunto, il deal di chiusura riporta il motivo TP", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 570.83, "r_realizzato": 1.3992, "stop_toccato": false, "target_toccato": true, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura a TP: il target 45.39 e' stato raggiunto

### 153024057735 — XAUUSD BUY — CHIUSA

- **Lotti**: 0.0800 — **entry**: 3780.40 — **SL**: 3777.43 — **TP**: 3802.30 — **P/L EUR**: 0.00
- **Apertura**: 2026-12-08T02:59:59Z — **Chiusura**: dato non disponibile — **Fonte**: REGISTRO_TRADE_LIVE.json
- **Strategia**: rejection_wick (REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi))
- **Perché aperta**: segnale registrato: rejection_wick; rilevato alle 2026-12-08T02:31:59Z; confidenza dichiarata: "media"; fonte: REGISTRO_TRADE_LIVE.json (ticket esatto, tentativi)
- **Concetti ICT/strutture**: ombra di rifiuto, spike, zona toccata
- **Sessione**: Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 0 | 3.34 | 0.91 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | no | no | 0 | 3.34 | 3.27 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |
| M15 | 10 | no | no | no | 0 | 3.34 | 4.74 | non regge | TP=False / SL=True | TP=False / SL=True | 0 |

- **Validazione globale**: non regge (misurato mentre la posizione era aperta)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 2.97 price / 297.0 EUR; RR dopo costi attuale: 7.311; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 4.74R > 0,4R: stringere esporrebbe a stop
- Stop più largo: stop a 3765.59 — MAE massima misurata 4.74R (soglia dichiarata 0,8R) + 0,25R di margine
- TP più vicino: target a 3782.78 — MFE massima misurata 3.34R, target attuale non toccato; soglia 0,8R dichiarata
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: 1.475
- Costi dichiarati: {"costo_price": 0.0224, "costo_eur": 2.24, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.24, "commissione_price": 0.0024, "pip_size_usato": 0.01, "valore_unita_eur_usato": 100.0}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 4.74R | MAE massima includendo le barre dopo la chiusura (solo informativa): 4.74R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "CHIUSA", "uscita": 3780.4, "pnl_netto_eur": 0.0, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "motivo_chiusura": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "esito_dichiarato": null, "rr_affidabilita": "calcolato da P/L e rischio dichiarato", "durata_minuti": 6.85, "r_realizzato": 0.0, "stop_toccato": false, "target_toccato": false, "classifica_validazione": null, "ragioni": null}
- **Lezione appresa**: chiusura manuale/broker: fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato) MAE massima 4.74R prima della chiusura

### 153020065828 — XAUUSD SELL — APERTA

- **Lotti**: 0.0100 — **entry**: 3756.95 — **SL**: 3817.00 — **TP**: 3666.00 — **P/L EUR**: -22.57
- **Apertura**: 2026-12-07T12:29:41.330000Z — **Chiusura**: dato non disponibile — **Fonte**: GET /positions
- **Strategia**: dato non disponibile (dato non disponibile)
- **Perché aperta**: dato non disponibile: nessuna opportunità con asset/direzione/prezzi coerenti nei 180 minuti precedenti l'apertura
- **Concetti ICT/strutture**: dato non disponibile: strategia non attribuita
- **Sessione**: Londra (08-13 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 3 | 0.05 | 0.17 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 1 | 0.10 | 0.21 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | sì | no | no | 3 | 0.10 | 0.54 | regge | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-07T13:00:00Z inferiore 4.98 (1.87 ATR); M1 2026-12-07T13:02:00Z inferiore 3.19 (1.20 ATR); M1 2026-12-07T13:01:00Z inferiore 2.8 (1.05 ATR); M5 2026-12-07T13:55:00Z superiore 4.93 (1.00 ATR); M15 2026-12-07T12:30:00Z superiore 8.99 (1.28 ATR); M15 2026-12-07T13:45:00Z superiore 7.62 (1.09 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 60.05 price / 55.25 EUR; RR dopo costi attuale: 1.512; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.54R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.54R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.0526087, "costo_eur": 0.0484, "componenti": {"slippage_price_2_pip": 0.02, "commissione_eur_2_x_1_50_per_lotto": 0.03, "commissione_price": 0.0326087, "pip_size_usato": 0.01, "valore_unita_eur_usato": 0.92}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.54R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.54R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": -22.569999999999997, "prezzo_corrente": 3781.38, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

### 153012709307 — GBPUSD BUY — APERTA

- **Lotti**: 0.0300 — **entry**: 1.30 — **SL**: 1.29 — **TP**: 1.31 — **P/L EUR**: 5.38
- **Apertura**: 2026-12-04T13:39:02.924000Z — **Chiusura**: dato non disponibile — **Fonte**: GET /positions
- **Strategia**: dato non disponibile (dato non disponibile)
- **Perché aperta**: dato non disponibile: nessuna opportunità con asset/direzione/prezzi coerenti nei 180 minuti precedenti l'apertura
- **Concetti ICT/strutture**: dato non disponibile: strategia non attribuita
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 6 | 0.04 | 0.39 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | no | no | 4 | 0.04 | 0.39 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 1 | 0.00 | 0.39 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-04T13:41:00Z superiore 0.00041 (1.61 ATR); M1 2026-12-04T13:43:00Z inferiore 0.00035 (1.37 ATR); M1 2026-12-04T14:03:00Z inferiore 0.00031 (1.22 ATR); M5 2026-12-04T13:40:00Z inferiore 0.00084 (1.87 ATR); M5 2026-12-04T14:00:00Z superiore 0.00063 (1.40 ATR); M5 2026-12-04T14:55:00Z inferiore 0.00048 (1.07 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.00761 price / 21.02 EUR; RR dopo costi attuale: 1.632; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.39R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.39R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.00023259, "costo_eur": 0.6424, "componenti": {"slippage_price_2_pip": 0.0002, "commissione_eur_2_x_1_50_per_lotto": 0.09, "commissione_price": 3.259e-05, "pip_size_usato": 0.0001, "valore_unita_eur_usato": 2761.82}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.39R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.39R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": 5.38, "prezzo_corrente": 1.30258, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

### 153012709233 — EURUSD BUY — APERTA

- **Lotti**: 0.0400 — **entry**: 1.09 — **SL**: 1.08 — **TP**: 1.09 — **P/L EUR**: 4.11
- **Apertura**: 2026-12-04T13:39:02.729000Z — **Chiusura**: dato non disponibile — **Fonte**: GET /positions
- **Strategia**: dato non disponibile (dato non disponibile)
- **Perché aperta**: dato non disponibile: nessuna opportunità con asset/direzione/prezzi coerenti nei 180 minuti precedenti l'apertura
- **Concetti ICT/strutture**: dato non disponibile: strategia non attribuita
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | no | no | no | 4 | 0.08 | 0.76 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | no | no | no | 5 | 0.08 | 0.76 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 1 | 0.00 | 0.76 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-04T14:00:00Z superiore 0.00034 (1.55 ATR); M1 2026-12-04T13:41:00Z superiore 0.0003 (1.36 ATR); M1 2026-12-04T14:03:00Z inferiore 0.00026 (1.18 ATR); M5 2026-12-04T14:45:00Z inferiore 0.00055 (1.64 ATR); M5 2026-12-04T14:30:00Z superiore 0.00051 (1.52 ATR); M5 2026-12-04T14:00:00Z superiore 0.00049 (1.46 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.00456 price / 8.75 EUR; RR dopo costi attuale: 1.677; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.76R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.76R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.00026256, "costo_eur": 0.5036, "componenti": {"slippage_price_2_pip": 0.0002, "commissione_eur_2_x_1_50_per_lotto": 0.12, "commissione_price": 6.256e-05, "pip_size_usato": 0.0001, "valore_unita_eur_usato": 1918.2}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.76R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.76R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": 4.11, "prezzo_corrente": 1.08643, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

### 153012488029 — GBPUSD BUY — APERTA

- **Lotti**: 0.0800 — **entry**: 1.30 — **SL**: 1.30 — **TP**: 1.30 — **P/L EUR**: 23.75
- **Apertura**: 2026-12-04T13:31:19.656000Z — **Chiusura**: dato non disponibile — **Fonte**: GET /positions
- **Strategia**: dato non disponibile (dato non disponibile)
- **Perché aperta**: dato non disponibile: nessuna opportunità con asset/direzione/prezzi coerenti nei 180 minuti precedenti l'apertura
- **Concetti ICT/strutture**: dato non disponibile: strategia non attribuita
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 12 | 0.54 | 0.44 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 6 | 0.54 | 0.44 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 1 | 0.31 | 0.44 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-04T13:38:00Z superiore 0.00075 (3.49 ATR); M1 2026-12-04T13:32:00Z superiore 0.00067 (3.12 ATR); M1 2026-12-04T13:33:00Z superiore 0.00047 (2.19 ATR); M5 2026-12-04T13:35:00Z inferiore 0.00085 (1.89 ATR); M5 2026-12-04T13:40:00Z inferiore 0.00084 (1.87 ATR); M5 2026-12-04T14:00:00Z superiore 0.00063 (1.40 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.00381 price / 28.06 EUR; RR dopo costi attuale: 1.323; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.44R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.44R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.00023259, "costo_eur": 1.713, "componenti": {"slippage_price_2_pip": 0.0002, "commissione_eur_2_x_1_50_per_lotto": 0.24, "commissione_price": 3.259e-05, "pip_size_usato": 0.0001, "valore_unita_eur_usato": 7364.85}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.44R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.44R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": 23.75, "prezzo_corrente": 1.30258, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

### 153012483751 — EURUSD BUY — APERTA

- **Lotti**: 0.0800 — **entry**: 1.08 — **SL**: 1.08 — **TP**: 1.09 — **P/L EUR**: 14.06
- **Apertura**: 2026-12-04T13:31:16.105000Z — **Chiusura**: dato non disponibile — **Fonte**: GET /positions
- **Strategia**: dato non disponibile (dato non disponibile)
- **Perché aperta**: dato non disponibile: nessuna opportunità con asset/direzione/prezzi coerenti nei 180 minuti precedenti l'apertura
- **Concetti ICT/strutture**: dato non disponibile: strategia non attribuita
- **Sessione**: New York (13-23 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker))

#### Analisi post-apertura per timeframe

| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|
| M1 | 60 | sì | no | no | 19 | 0.39 | 0.71 | regge | TP=False / SL=False | TP=False / SL=False | 0 |
| M5 | 20 | sì | no | no | 6 | 0.39 | 0.71 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |
| M15 | 10 | no | no | no | 1 | 0.15 | 0.71 | inconclusivo | TP=False / SL=False | TP=False / SL=False | 0 |

- **Validazione globale**: inconclusivo
- **Ombre/spike rilevate**: M1 2026-12-04T13:38:00Z superiore 0.00056 (3.29 ATR); M1 2026-12-04T13:32:00Z superiore 0.00049 (2.88 ATR); M1 2026-12-04T13:33:00Z superiore 0.00039 (2.29 ATR); M5 2026-12-04T13:35:00Z inferiore 0.00087 (2.60 ATR); M5 2026-12-04T14:45:00Z inferiore 0.00055 (1.64 ATR); M5 2026-12-04T14:30:00Z superiore 0.00051 (1.52 ATR)

#### Proposte numeriche (nessun ordine)

- Rischio iniziale: 0.00377 price / 14.47 EUR; RR dopo costi attuale: 1.239; stop già a BE: False
- Riferimento per R: per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)
- Stop più stretto: non applicabile — MAE massima misurata 0.71R > 0,4R: stringere esporrebbe a stop
- Stop più largo: non applicabile — MAE massima 0.71R < 0,8R: allargare aumenterebbe il rischio senza misura
- TP più vicino: non applicabile — dati insufficienti
- TP più lontano: non applicabile — MFE misurata non superiore al target attuale
- RR dopo costi con stop proposto: dato non disponibile
- Costi dichiarati: {"costo_price": 0.00026254, "costo_eur": 1.0076, "componenti": {"slippage_price_2_pip": 0.0002, "commissione_eur_2_x_1_50_per_lotto": 0.24, "commissione_price": 6.254e-05, "pip_size_usato": 0.0001, "valore_unita_eur_usato": 3837.85}, "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; non e' il costo reale del broker"}
- Rischio di finire a SL (frequenza storica, **non previsione**): dato non disponibile — campione 0, livello dato non disponibile — campione globale troppo piccolo
- Sessione: dato non disponibile — "dato non disponibile"
- Confronto chiusura anticipata: ChoCH avverso mentre la posizione era aperta: nessuno | MAE massima fino alla chiusura: 0.71R | MAE massima includendo le barre dopo la chiusura (solo informativa): 0.71R | stop già a break-even: False | target toccato prima della chiusura: False | esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato

- **Esito reale**: {"stato": "APERTA", "pnl_non_realizzato_eur": 14.06, "prezzo_corrente": 1.08643, "motivo_broker": "dato non disponibile"}
- **Lezione appresa**: posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato validazione strutturale al momento dello snapshot: inconclusivo

## No-Wick — studio dei tre TP e confronto con i sei doppioni

> Studio simultaneo su posizioni aperte e chiuse, in sola lettura. Ogni numero è ricalcolato da /account_history, /positions e /history; nessun valore è inventato.

- **Snapshot**: 2026-12-09T09:36:29Z — firma fonti `8ab4551bc01c5e6a6c29b79358907b797f86eaec92dfb19b077389ebccdc78cd` (include `/account_history`).
- **Fonti**: GET `/positions`, `/account`, `/account_history`, `/history` (M1/M5/M15, offset 7200); SL/TP dei vincenti e SL dei perdenti misurati dal proprietario.
- **Campione**: 3 vincenti, 6 perdenti, 0 posizioni aperte come controcampione. Nessun nuovo ciclo inseguito: una sola lettura.

### I tre TP vincenti

| ticket | entry | SL | TP | lotti | dist.SL | dist.TP | RR nom. | RR dopo costi | rischio EUR | margine EUR/lotto | minuti | P/L EUR |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 152982204958 | 3663.26 | 3660.40 | 3671.47 | 0.13 | 2.86 | 8.21 | 2.87 | 2.80 | 34.06 | 752.00 | 23.08 | 97.76 |
| 152982205102 | 3663.60 | 3660.69 | 3670.78 | 0.14 | 2.91 | 7.18 | 2.47 | 2.41 | 37.32 | 657.64 | 22.57 | 92.07 |
| 152982205595 | 3663.49 | 3660.41 | 3671.45 | 0.13 | 3.08 | 7.96 | 2.58 | 2.52 | 36.67 | 729.08 | 22.88 | 94.78 |

- **Ticket 152982204958** — aperto 2026-11-30T03:42:02Z, chiuso 2026-11-30T04:05:07Z, sessione Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker)).
  - M1: barre 60; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=8.71/1.52; TP=True SL=False.
  - M5: barre 20; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=8.77/1.52; TP=True SL=False.
  - M15: barre 10; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=8.77/1.52; TP=True SL=False.
  - Ultima barra M15 prima dell'entry: {"tf": "M15", "utc": "2026-11-30T03:30:00Z", "open": 3668.59, "high": 3670.12, "low": 3661.58, "close": 3663.54, "body_price": 5.05, "upper_wick_price": 1.53, "lower_wick_price": 1.96, "tick_volume": 4166}; posizione ingresso nel range: 0.197.
- **Ticket 152982205102** — aperto 2026-11-30T03:42:04Z, chiuso 2026-11-30T04:04:38Z, sessione Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker)).
  - M1: barre 60; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=7.42/1.86; TP=True SL=False.
  - M5: barre 20; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=7.42/1.86; TP=True SL=False.
  - M15: barre 10; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=8.43/1.86; TP=True SL=False.
  - Ultima barra M15 prima dell'entry: {"tf": "M15", "utc": "2026-11-30T03:30:00Z", "open": 3668.59, "high": 3670.12, "low": 3661.58, "close": 3663.54, "body_price": 5.05, "upper_wick_price": 1.53, "lower_wick_price": 1.96, "tick_volume": 4166}; posizione ingresso nel range: 0.237.
- **Ticket 152982205595** — aperto 2026-11-30T03:42:14Z, chiuso 2026-11-30T04:05:07Z, sessione Tokyo (00-08 UTC) (stimata da orario UTC con convenzione dichiarata (non ora broker)).
  - M1: barre 60; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=8.48/1.75; TP=True SL=False.
  - M5: barre 20; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=8.54/1.75; TP=True SL=False.
  - M15: barre 10; liquidità target=non rilevato; ombre/spike=0; rotture=non rilevato; MFE/MAE=8.54/1.75; TP=True SL=False.
  - Ultima barra M15 prima dell'entry: {"tf": "M15", "utc": "2026-11-30T03:30:00Z", "open": 3668.59, "high": 3670.12, "low": 3661.58, "close": 3663.54, "body_price": 5.05, "upper_wick_price": 1.53, "lower_wick_price": 1.96, "tick_volume": 4166}; posizione ingresso nel range: 0.224.

### I sei doppioni perdenti

| ticket | entry | uscita=SL | lotti | dist.SL | rischio EUR | margine EUR/lotto | minuti | P/L EUR | posiz.range M15 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 152982106003 | 3674.04 | 3669.87 | 0.11 | 4.17 | 42.03 | -382.09 | 7.72 | -42.03 | 0.642 |
| 152982106429 | 3674.14 | 3669.87 | 0.11 | 4.27 | 43.04 | -391.27 | 7.67 | -43.04 | 0.652 |
| 152982109706 | 3675.16 | 3669.87 | 0.08 | 5.29 | 38.78 | -484.75 | 6.63 | -38.78 | 0.754 |
| 152982132691 | 3672.61 | 3669.87 | 0.16 | 2.74 | 40.17 | -251.06 | 0.80 | -40.17 | 0.500 |
| 152982132768 | 3672.79 | 3669.87 | 0.16 | 2.92 | 42.81 | -267.56 | 0.78 | -42.81 | 0.517 |
| 152982133286 | 3672.46 | 3669.87 | 0.18 | 2.59 | 42.72 | -237.33 | 0.70 | -42.72 | 0.485 |

### Differenze misurate

- I tre vincenti sono entrati fra 3663.26 e 3663.6 (media 3663.45); i sei perdenti fra 3672.46 e 3675.16 (media 3673.533): differenza media 10.083 USD più in basso per i vincenti.
- Ultima barra M15 prima degli ingressi perdenti: {"tf": "M15", "utc": "2026-11-30T03:15:00Z", "open": 3672.88, "high": 3677.63, "low": 3667.6, "close": 3668.59, "body_price": 4.29, "upper_wick_price": 4.75, "lower_wick_price": 0.99, "tick_volume": 5171}
- Dopo gli ingressi vincenti l'escursione avversa massima misurata su M1 e' 1.86 USD (non un prezzo assoluto); la distanza residua dallo stop e' 1.05-1.34 USD: gli stop non sono stati toccati prima dei TP.
- I sei perdenti avevano SL comune 3669.87 e sono stati chiusi tutti alle 2026-11-30T03:26:55Z: tempo medio 4.05 minuti.
- Correlazioni misurate su 9 trade: non dimostrano causalità e non sostituiscono una validazione fuori campione.

### Controcampione — posizioni SELL aperte

| ticket | entry | SL | TP | lotti | P/L EUR | dist.SL | RR dopo costi | MAE M1 USD | posiz.range M15 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|

### Proposte per le entrate successive (numeri a supporto)

- **fascia_di_prezzo_preferita**: {"regola": "BUY XAUUSD solo con ingresso non più alto della fascia misurata dei tre TP e nella parte bassa dell'ultima barra M15 disponibile prima dell'ingresso", "fascia_misurata_price": "3663.26 - 3663.6", "posizione_media_range_m15_vincitori": 0.219, "posizione_media_range_m15_perdenti": 0.592, "soglia_consigliata": "posizione nel range M15 non superiore a 0.219 (media misurata dei vincenti, quarto inferiore); i perdenti erano a 0.592 (oltre la metà)"}
- **distanza_stop_consigliata**: {"regola": "distanza stop ≥ max(MAE massima misurata prima del TP + 0,50 USD, distanza media dei vincenti)", "mae_massima_vincitori_price": 1.86, "distanza_media_stop_vincitori_price": 2.95, "valore_consigliato_price": 2.95}
- **rr_target**: {"rr_nominale_vincitori": [2.871, 2.467, 2.584], "rr_dopo_costi_vincitori": [2.801, 2.406, 2.524], "soglia_consigliata_dopo_costi": 2.406, "nota": "soglia pari al peggiore dei tre vincenti, non una media ottimistica"}
- **regola_anti_doppioni**: {"misurato": "6 ticket perdenti in 7.02 minuti, ingressi fra 3672.46 e 3675.16 (ampiezza 2.7 USD), SL comune 3669.87", "proposta": "al massimo un ingresso per asset/direzione in 15 minuti quando gli ingressi distano meno di 3 USD", "nota": "i tre vincenti erano anch'essi tre ticket in 12 secondi ma con ingressi entro 0,34 USD e in fascia bassa: il numero di ticket da solo non spiega l'esito; il fix dell'app è in corso e NON è stato toccato"}
- **quando_non_aprire**: Non aprire BUY se l'ultima barra M15 prima dell'ingresso ha ombra superiore maggiore del corpo e il prezzo è nella metà alta del range (misurato: upper wick 4.75 > body 4.29; perdenti a posizione 0.592 del range).; Non aprire SELL controcampione se l'ultima barra M15 è in discount e le M1 hanno appena fatto un nuovo minimo seguito da recupero: i SELL aperti a  sono in perdita dopo che il massimo M1 è salito a dato non disponibile.

### Limiti dello studio No-Wick

- Campione di 9 trade chiusi (3 vincenti + 6 doppioni) più 2 posizioni aperte: non è una validazione fuori campione.
- SL dei tre vincenti e dei sei perdenti e TP dei vincenti sono valori misurati dal proprietario; entry, uscita, lotti, P/L e orari vengono da GET /account_history.
- Il proprietario ha indicato chiusure dei vincenti alle 04:44Z e dei perdenti alle 03:40:15Z; GET /account_history restituisce rispettivamente 04:04:38-04:05:07Z e 03:26:55Z: si riportano i valori misurati sull'endpoint e si dichiara la discrepanza.
- Correlazioni su prezzo, range M15 e ombre sono misurate, ma non provano causalità.
- Nessun ordine, nessuna modifica di stop/target, nessuna chiusura: il fix anti-doppioni dell'app è in corso e non è stato toccato.

## Osservazioni condivise per le altre intelligenze

Vocabolario di stato e campi da usare nei prossimi trade (nessun campo è un ordine):

| campo | significato |
|---|---|
| `no_wick.vincitori[].distanza_entry_sl_price` | prezzo entry meno SL (XAUUSD, USD/oz) |
| `no_wick.vincitori[].distanza_entry_tp_price` | TP meno entry |
| `no_wick.vincitori[].rr_nominale` | distanza TP / distanza SL |
| `no_wick.vincitori[].rr_dopo_costi` | RR con 1 pip/lato e 1,50 EUR/lotto per lato |
| `no_wick.vincitori[].rischio_eur` | distanza SL × valore EUR di 1.00 di prezzo |
| `no_wick.vincitori[].margine_eur_per_lotto` | P/L diviso lotti |
| `no_wick.vincitori[].permaneza_minuti` | timeClose meno timeOpen in minuti |
| `no_wick.vincitori[].candele.M1|M5|M15` | liquidità, ombre/spike, rotture e MFE/MAE fino alla chiusura |
| `no_wick.vincitori[].posizione_ingresso_nel_range_m15` | 0=minimo, 1=massimo dell'ultima barra M15 prima dell'ingresso; negativo = sotto il minimo |
| `no_wick.confronto.differenza_entry_media_price` | entry media perdenti meno entry media vincenti |
| `no_wick.confronto.differenza_pl_totale_eur` | P/L totale vincenti meno P/L totale perdenti |
| `no_wick.controcampione[]` | posizioni SELL aperte lette da /positions, con le stesse misure |
| `no_wick.proposte` | numeri calcolati dal campione; nessun ordine inviato |

- Usare `no_wick.campione` e `no_wick.limiti` prima di citare qualsiasi numero: il campione è di 9 trade.
- Per aggiornare: rileggere le fonti, rieseguire il modulo; con firma identica i file non vengono riscritti.

## Schema esplicito

| campo | significato |
|---|---|
| `schema` | identificativo del formato, non della versione dell'app |
| `no_wick` | studio dei tre TP e dei sei doppioni: metriche per ticket, confronto misurato, controcampione aperto e proposte numeriche |
| `snapshot` | firma SHA-256 di tutte le fonti, verifica demo, offset UTC dichiarati dal ponte, elenco fonti |
| `apprendimento` | statistiche descrittive su trade chiusi e regole dichiarate da uscita2/mercato1/mercato2 |
| `posizioni[].strategia` | formazione attribuita da opportunità/registro con prezzi coerenti, altrimenti 'dato non disponibile' |
| `posizioni[].perche_aperta` | motivazione, concetti ICT, sessione e relativa fonte |
| `posizioni[].analisi_post_apertura.per_timeframe` | M1/M5/M15: liquidità, ombre/spike, rotture, MFE/MAE entro la chiusura (campi senza suffisso) e post-mortem (campi *_post_mortem), validazione, barre dopo la chiusura |
| `posizioni[].proposte_miglioramento` | numeri calcolati da MFE/MAE entro la chiusura e costi dichiarati; `riferimento_R` dice quale SL/TP è stato usato; nessun ordine |
| `posizioni[].proposte_miglioramento.stima_rischio_fine_a_sl` | frequenza storica SL su campione dichiarato, non previsione |
| `posizioni[].esito_reale` | esito del broker per le chiuse; P/L non realizzato per le aperte |
| `posizioni[].lezione_appresa` | frasi collegiate a misure presenti nel record |
| `indicazioni_per_altri_agenti` | come rileggere e aggiornare il file senza inventare dati |

## INDICAZIONI PER ALTRI AGENTI

- Questo file è uno snapshot: rileggere le fonti e rieseguire `python laboratorio/ricerca_strategie/ml_post_trade.py`; se la firma delle fonti non cambia il file non viene riscritto.
- Usare `snapshot.firma_sorgenti` per capire se i numeri sono aggiornati; non fidarsi dell'orario del file se la firma è vecchia.
- Le motivazioni di apertura sono attribuzioni con prezzi coerenti oppure ricostruzioni dichiarate: controllare sempre `strategia.fonte_attribuzione` prima di usarle.
- Le analisi M1/M5/M15 usano solo candele reali lette dal ponte. Eventi, MFE/MAE e validazione sono misurati fino alla chiusura; i campi `*_post_mortem` e `barre_dopo_chiusura` descrivono cosa è accaduto dopo, senza influenzare le proposte di stop/TP.
- La stima di finire a SL è una frequenza su trade chiusi, non una previsione: leggere sempre `campione` e `livello`.
- Nessun numero in questo file è un ordine: il proprietario decide; questo modulo non scrive su /order, non modifica stop/target e non chiude posizioni.
- Per aggiungere una nuova prova, aggiungere un caso a `--selftest` e misurare il comportamento, non cercare una stringa nel sorgente.

## Limiti dichiarati

- Campione di trade chiusi breve (fine novembre 2026): le frequenze sono descrittive, non statisticamente robuste.
- SL/TP dei trade chiusi non sono esposti dallo storico: dove presenti sono ultimi valori noti o proxy dichiarati, non i valori iniziali.
- OPPORTUNITA_LIVE.json copre una finestra limitata: per molte posizioni la strategia resta 'dato non disponibile'.
- I costi sono il modello dichiarato del progetto (1 pip/lato + 1,50 EUR/lotto per lato), non il costo effettivo del broker.
- Molti trade chiusi sono durati meno di 3 minuti: la finestra post-mortem di 60 barre M1 serve proprio a vedere cosa è accaduto dopo; `barre_dopo_chiusura` dichiara quante barre sono successive all'uscita.
- Le classifiche mercato1_* e i regimi mercato2_* sono studi pregressi con data dichiarata, non misure prese in questa corsa.
- Nessun orario del broker viene mostrato come orario delle candele: si usa quanto restituisce /history con `utc_offset_seconds_applied` dichiarato.
