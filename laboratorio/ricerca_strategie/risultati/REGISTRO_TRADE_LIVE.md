# Registro trade LIVE — esecutore DEMO

Ultimo aggiornamento: **2026-12-09T09:39:30Z** · modalita' **LIVE**.

Regola: conto **DEMO** verificato in sola lettura; in DRY-RUN **nessuna POST**. Ogni riga e' un tentativo, non per forza un ordine.

## Parametri dichiarati

| Parametro | Valore |
|---|---|
| Rischio per trade | 1.00% dell'equity |
| **Tetto posizioni demo aperte PER ASSET (regola attiva)** | **10** |
| **Una posizione per strategia/asset (regola §12)** | ATTIVA |
| Campi scaletta TP ammessi | tps / scaletta / scaletta_tp_targets / tp1,tp2,... |
| Freno tecnico globale (configurabile) | 100 |
| Tetto ordini al giorno | 0 |
| RR minimo | 1.5 |
| Distanza minima stop | 3.0 pip |
| Scarto massimo segnale-vivo | 1.00% |
| **Soglia di confidenza** | **70/100** (FBL_SOGLIA_CONFIDENZA, default 70: la confidenza del monitor satura a 95/100, quindi la soglia e' cio' che rende il punteggio un filtro) |
| Variabile invio | FBL_ORDINI_DEMO=1 → LIVE |
| Soglia letta da | default del modulo |

## Conto verificato

- **login:** 10013846026
- **server:** MetaQuotes-Demo
- **trade_mode:** 0
- **reale:** False
- **login_atteso:** 10013846026
- **server_atteso:** MetaQuotes-Demo
- **login_autorizzati:** ['10013846026', '1515430247']
- **server_autorizzati:** ['MetaQuotes-Demo', 'FTMO-Demo']
- **equity:** 4629.85
- **valuta:** EUR
- **Verifica:** OK — DEMO

## Statistiche

| Misura | Valore |
|---|---:|
| opportunita_lette | 20 |
| duplicate_rimosse | 7 |
| gia_registrate | 1527 |
| righe_in_registro | 1527 |
| posizioni_aperte_prima | 8 |
| slot_disponibili | 92 |
| candidate_strutturali | 150 |
| candidate_eseguibili | 70 |
| scartate | 1329 |
| dry_run | 0 |
| inviate | 70 |
| non_inviate | 128 |
| pronto_invio | 0 |
| rifiutate_ponte | 0 |
| soglia_confidenza | 70.0 |
| righe_da_giornale | 0 |
| motore_apprendimento_attivo | 1384 |
| rifiutate_tetto_asset | 60 |
| rifiutate_una_posizione_strategia | 0 |
| rifiutate_segnale_ricalcolato | 10 |
| rifiutate_scaletta_non_dichiarata | 0 |
| riprezzate | 0 |
| sizing_medio_lotti | 0.048429 |
| rischio_totale_euro | 1858.6202 |
| rischio_totale_percentuale_equity | 40.1443 |
| equity_conto_euro | 4629.85 |
| chiamate_post | 0 |

### Motivi di scarto

| Motivo | Quante |
|---|---:|
| stop troppo vicino | 669 |
| BLOCCO DI SICUREZZA | 506 |
| sizing sotto lotto minimo (0.1) | 73 |
| NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) | 51 |
| gia' scartata dal monitor | 46 |
| NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14 | 12 |
| NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04 | 10 |
| NON INVIATO — segnale ricalcolato | 10 |
| NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05 | 10 |
| confidenza 67/100 sotto la soglia 70 | 9 |
| NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) | 9 |
| NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06 | 8 |
| confidenza 68/100 sotto la soglia 70 | 6 |
| NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T03 | 5 |
| NON INVIATO — notizia High «RBA Press Conference» (AUD) alle 2026-12-08T04 | 4 |
| NON INVIATO - cervello(blocco_drawdown) | 3 |
| RR 1.26 sotto la soglia 1.5 | 2 |
| RR 1.44 sotto la soglia 1.5 | 2 |
| RR 1.41 sotto la soglia 1.5 | 2 |
| NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T02 | 2 |
| RR 1.21 sotto la soglia 1.5 | 2 |
| RR 1.33 sotto la soglia 1.5 | 2 |
| NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T14 | 2 |
| RR 1.40 sotto la soglia 1.5 | 1 |
| RR 1.42 sotto la soglia 1.5 | 1 |
| RR 1.39 sotto la soglia 1.5 | 1 |
| NON INVIATO — notizia High «RBA Rate Statement» (AUD) alle 2026-12-08T03 | 1 |
| RR 1.29 sotto la soglia 1.5 | 1 |
| RR 1.37 sotto la soglia 1.5 | 1 |
| sizing sotto lotto minimo (0.01) | 1 |
| RR 1.23 sotto la soglia 1.5 | 1 |
| stop/target non piu' coerenti col prezzo vivo 7238.75 per un LONG | 1 |
| RR 1.20 sotto la soglia 1.5 | 1 |
| stop/target non piu' coerenti col prezzo vivo 7229.25 per un LONG | 1 |
| NON INVIATO - challenge | 1 |

## Posizioni aperte per asset (GET /positions)

Totale posizioni demo aperte: **8**. Regola del proprietario: massimo **10** posizioni per asset diverso; il freno globale (100) e' solo tecnico e non blocca prima di quello per asset.

| Asset | Aperte | Stato |
|---|---:|---|
| EURUSD | 3 | libero |
| GBPUSD | 2 | libero |
| XAUUSD | 3 | libero |

## Prova interna del tetto per asset

Esito: **OK** — posizioni finte: {'XAUUSD': 10}.

- Caso A (XAUUSD con 5 aperte): NON INVIATO — NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) — superata: True
- Caso B (EURUSD con 5 XAUUSD aperte): PRONTO_INVIO — filtri superati: RR 2.00, distanza stop 25.0 pip, confidenza 80/100 (soglia 70), scarto 0.00%, lotti 0.4300 per 98.90 EUR (1.00% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — superata: True
- Caso C (confidenza 60/100, soglia 70.0): SCARTATO — confidenza 60/100 sotto la soglia 70 — superata: True

## Tentativi

| # | Opportunita' | Esito | Segnale → vivo | Scarto | Lotti | Rischio EUR | Motivo |
|---:|---|---|---|---:|---:|---:|---|
| 1 | XAUUSD · M5 · rejection_wick · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0926% sotto pavimento 0.10% (350.00 pip su XAUUSD) |
| 2 | US500 · M15 · sweep_liquidita · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0712% sotto pavimento 0.10% (515.00 pip su US500) |
| 3 | US30 · M15 · sweep_liquidita · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0421% sotto pavimento 0.10% (2120.00 pip su US30) |
| 4 | US500 · M5 · sweep_liquidita · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0502% sotto pavimento 0.10% (363.00 pip su US500) |
| 5 | US30 · M5 · sweep_liquidita · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0301% sotto pavimento 0.10% (1518.00 pip su US30) |
| 6 | US30 · H1 · premium_discount · 2026-12-08T02:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0536% sotto pavimento 0.10% (2703.00 pip su US30) |
| 7 | US30 · M5 · choch_mss · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 8 | US500 · M15 · choch_mss · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 9 | US500 · M5 · choch_mss · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 10 | XAGUSD · M15 · rejection_wick · 2026-12-08T02:45:00Z | **INVIATO** | 45.811 → 45.829 | 0.04% | 0.0100 | 12.88 | filtri superati: RR 2.00, distanza stop 26.2 pip, confidenza 72/100 (soglia 70), scarto 0.04%, lotti 0.0100 per 12.88 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 11 | XAUUSD · M5 · displacement · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 12 | US30 · M5 · premium_discount · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0120% sotto pavimento 0.10% (605.00 pip su US30) |
| 13 | US500 · M5 · premium_discount · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0166% sotto pavimento 0.10% (119.86 pip su US500) |
| 14 | XAGUSD · M5 · displacement · 2026-12-08T02:55:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 15 | XAUUSD · M15 · rejection_wick · 2026-12-08T02:45:00Z | **INVIATO** | 3777.44 → 3780.33 | 0.08% | 0.0100 | 12.01 | filtri superati: RR 2.00, distanza stop 912.0 pip, confidenza 72/100 (soglia 70), scarto 0.08%, lotti 0.0100 per 12.01 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 16 | US30 · M30 · premium_discount · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0447% sotto pavimento 0.10% (2253.00 pip su US30) |
| 17 | XAUUSD · M5 · rejection_wick · 2026-12-08T02:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0657% sotto pavimento 0.10% (248.00 pip su XAUUSD) |
| 18 | XAUUSD · M5 · premium_discount · 2026-12-08T02:50:00Z | **SCARTATO** |  | — | — | — | RR 1.26 sotto la soglia 1.5 |
| 19 | XAUUSD · M5 · poc_vah_val · 2026-12-08T02:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0695% sotto pavimento 0.10% (262.31 pip su XAUUSD) |
| 20 | XAUUSD · M5 · displacement · 2026-12-08T02:50:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 21 | US30 · M15 · poc_vah_val · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0195% sotto pavimento 0.10% (983.54 pip su US30) |
| 22 | US30 · M5 · poc_vah_val · 2026-12-08T02:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0104% sotto pavimento 0.10% (522.05 pip su US30) |
| 23 | US500 · M5 · premium_discount · 2026-12-08T02:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0519% sotto pavimento 0.10% (375.29 pip su US500) |
| 24 | XAGUSD · M5 · displacement · 2026-12-08T02:50:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 25 | US500 · M15 · premium_discount · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0759% sotto pavimento 0.10% (549.00 pip su US500) |
| 26 | US30 · M5 · premium_discount · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0269% sotto pavimento 0.10% (1356.43 pip su US30) |
| 27 | US500 · M15 · rejection_wick · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0534% sotto pavimento 0.10% (386.00 pip su US500) |
| 28 | XAUUSD · M5 · poc_vah_val · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0621% sotto pavimento 0.10% (234.19 pip su XAUUSD) |
| 29 | XAGUSD · H1 · rejection_wick · 2026-12-08T02:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 30 | US30 · M15 · rejection_wick · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0356% sotto pavimento 0.10% (1793.00 pip su US30) |
| 31 | XAUUSD · M5 · choch_mss · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 32 | XAUUSD · M5 · displacement · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 33 | XAUUSD · M5 · premium_discount · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0665% sotto pavimento 0.10% (251.23 pip su XAUUSD) |
| 34 | XAGUSD · M5 · displacement · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 35 | US30 · H1 · rejection_wick · 2026-12-08T02:00:00Z | **SCARTATO** | 50365 → 50402 | 0.07% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.015622 con rischio obiettivo 23.48 EUR; nessun ordine inviato |
| 36 | XAUUSD · M5 · choch_mss · 2026-12-08T02:40:00Z | **INVIATO** | 3777.4 → 3780.33 | 0.08% | 0.0100 | 14.23 | filtri superati: RR 2.00, distanza stop 1716.0 pip, confidenza 71/100 (soglia 70), scarto 0.08%, lotti 0.0100 per 14.23 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 37 | XAUUSD · M15 · rejection_wick · 2026-12-08T02:30:00Z | **INVIATO** | 3779.29 → 3780.33 | 0.03% | 0.0200 | 23.46 | filtri superati: RR 2.00, distanza stop 1277.0 pip, confidenza 72/100 (soglia 70), scarto 0.03%, lotti 0.0200 per 23.46 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 38 | XAGUSD · M15 · sweep_liquidita · 2026-12-08T02:30:00Z | **INVIATO** | 45.891 → 45.829 | 0.14% | 0.0100 | 14.44 | filtri superati: RR 2.00, distanza stop 25.2 pip, confidenza 70/100 (soglia 70), scarto 0.14%, lotti 0.0100 per 14.44 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 39 | XAGUSD · M15 · rejection_wick · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 40 | US30 · M5 · rejection_wick · 2026-12-08T02:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0319% sotto pavimento 0.10% (1607.00 pip su US30) |
| 41 | US500 · M5 · premium_discount · 2026-12-08T02:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0547% sotto pavimento 0.10% (395.43 pip su US500) |
| 42 | US500 · M5 · rejection_wick · 2026-12-08T02:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0295% sotto pavimento 0.10% (213.00 pip su US500) |
| 43 | XAUUSD · M5 · rejection_wick · 2026-12-08T02:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0533% sotto pavimento 0.10% (202.00 pip su XAUUSD) |
| 44 | XAUUSD · M5 · poc_vah_val · 2026-12-08T02:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0505% sotto pavimento 0.10% (191.23 pip su XAUUSD) |
| 45 | XAUUSD · M5 · premium_discount · 2026-12-08T02:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0761% sotto pavimento 0.10% (288.39 pip su XAUUSD) |
| 46 | US30 · M5 · displacement · 2026-12-08T02:40:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 47 | US500 · M5 · displacement · 2026-12-08T02:40:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 48 | US30 · M5 · order_block · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0115% sotto pavimento 0.10% (579.29 pip su US30) |
| 49 | US500 · M5 · sweep_liquidita · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0555% sotto pavimento 0.10% (401.00 pip su US500) |
| 50 | US500 · H1 · premium_discount · 2026-12-08T02:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0101% sotto pavimento 0.10% (73.00 pip su US500) |
| 51 | XAGUSD · M5 · choch_mss · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 52 | US500 · M15 · choch_mss · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 53 | US500 · M5 · choch_mss · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 54 | XAUUSD · M5 · poc_vah_val · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0532% sotto pavimento 0.10% (201.74 pip su XAUUSD) |
| 55 | US500 · M30 · sweep_liquidita · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0115% sotto pavimento 0.10% (83.00 pip su US500) |
| 56 | US30 · M5 · rejection_wick · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0180% sotto pavimento 0.10% (909.00 pip su US30) |
| 57 | US500 · M5 · rejection_wick · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0257% sotto pavimento 0.10% (186.00 pip su US500) |
| 58 | US30 · M5 · displacement · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 59 | US500 · M5 · displacement · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 60 | US500 · M5 · premium_discount · 2026-12-08T02:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0493% sotto pavimento 0.10% (356.14 pip su US500) |
| 61 | XAGUSD · M15 · choch_mss · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 62 | XAUUSD · M15 · premium_discount · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | RR 1.44 sotto la soglia 1.5 |
| 63 | XAUUSD · H1 · premium_discount · 2026-12-08T02:00:00Z | **SCARTATO** |  | — | — | — | RR 1.40 sotto la soglia 1.5 |
| 64 | XAUUSD · M5 · poc_vah_val · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0665% sotto pavimento 0.10% (251.93 pip su XAUUSD) |
| 65 | XAUUSD · H1 · rejection_wick · 2026-12-08T02:00:00Z | **INVIATO** | 3785.72 → 3780.33 | 0.14% | 0.0800 | 23.20 | filtri superati: RR 2.00, distanza stop 829.0 pip, confidenza 72/100 (soglia 70), scarto 0.14%, lotti 0.0800 per 23.20 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 66 | US500 · M15 · rejection_wick · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0629% sotto pavimento 0.10% (455.00 pip su US500) |
| 67 | US30 · M5 · order_block · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0194% sotto pavimento 0.10% (979.29 pip su US30) |
| 68 | US30 · M15 · rejection_wick · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0434% sotto pavimento 0.10% (2186.00 pip su US30) |
| 69 | USDJPY · M15 · choch_mss · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | confidenza 67/100 sotto la soglia 70 |
| 70 | US30 · M5 · displacement · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 71 | US500 · M15 · premium_discount · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0585% sotto pavimento 0.10% (422.86 pip su US500) |
| 72 | US500 · M5 · displacement · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 73 | US500 · M15 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0716% sotto pavimento 0.10% (517.86 pip su US500) |
| 74 | XAUUSD · M15 · rejection_wick · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0667% sotto pavimento 0.10% (252.00 pip su XAUUSD) |
| 75 | US500 · M15 · rejection_wick · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0383% sotto pavimento 0.10% (277.00 pip su US500) |
| 76 | US30 · M30 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0407% sotto pavimento 0.10% (2053.00 pip su US30) |
| 77 | XAGUSD · H1 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | RR 1.41 sotto la soglia 1.5 |
| 78 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0546% sotto pavimento 0.10% (206.59 pip su XAUUSD) |
| 79 | US30 · M15 · rejection_wick · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0288% sotto pavimento 0.10% (1450.00 pip su US30) |
| 80 | XAUUSD · M15 · poc_vah_val · 2026-12-08T02:30:00Z | **INVIATO** | 3788.82 → 3782.34 | 0.17% | 0.0200 | 21.23 | filtri superati: RR 3.06, distanza stop 413.4 pip, confidenza 78/100 (soglia 70), scarto 0.17%, lotti 0.0200 per 21.23 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 81 | US500 · M5 · premium_discount · 2026-12-08T03:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0315% sotto pavimento 0.10% (228.00 pip su US500) |
| 82 | US30 · M5 · rejection_wick · 2026-12-08T03:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0140% sotto pavimento 0.10% (703.00 pip su US30) |
| 83 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0609% sotto pavimento 0.10% (230.46 pip su XAUUSD) |
| 84 | US500 · M5 · equal_highs · 2026-12-08T03:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0247% sotto pavimento 0.10% (179.00 pip su US500) |
| 85 | US500 · M15 · sweep_liquidita · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0786% sotto pavimento 0.10% (568.00 pip su US500) |
| 86 | US30 · M5 · poc_vah_val · 2026-12-08T03:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0187% sotto pavimento 0.10% (944.20 pip su US30) |
| 87 | US500 · M5 · poc_vah_val · 2026-12-08T03:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0165% sotto pavimento 0.10% (119.70 pip su US500) |
| 88 | US500 · M15 · poc_vah_val · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0326% sotto pavimento 0.10% (235.59 pip su US500) |
| 89 | US30 · M5 · poc_vah_val · 2026-12-08T03:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0130% sotto pavimento 0.10% (655.68 pip su US30) |
| 90 | US30 · M5 · rejection_wick · 2026-12-08T03:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0138% sotto pavimento 0.10% (696.00 pip su US30) |
| 91 | XAUUSD · M5 · rejection_wick · 2026-12-08T03:10:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T02:59:59Z (ticket 153024057735): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 92 | US500 · M5 · poc_vah_val · 2026-12-08T03:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0290% sotto pavimento 0.10% (209.84 pip su US500) |
| 93 | US500 · M5 · equal_highs · 2026-12-08T03:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0596% sotto pavimento 0.10% (430.71 pip su US500) |
| 94 | US500 · M5 · rejection_wick · 2026-12-08T03:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0458% sotto pavimento 0.10% (331.00 pip su US500) |
| 95 | XAGUSD · M30 · sweep_liquidita · 2026-12-08T02:30:00Z | **INVIATO** | 45.857 → 45.867 | 0.02% | 0.0100 | 12.24 | filtri superati: RR 2.00, distanza stop 27.6 pip, confidenza 70/100 (soglia 70), scarto 0.02%, lotti 0.0100 per 12.24 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 96 | XAGUSD · M30 · rejection_wick · 2026-12-08T02:30:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 97 | US30 · M15 · poc_vah_val · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0177% sotto pavimento 0.10% (891.40 pip su US30) |
| 98 | XAUUSD · M15 · rejection_wick · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0611% sotto pavimento 0.10% (231.00 pip su XAUUSD) |
| 99 | US500 · M15 · equal_highs · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0823% sotto pavimento 0.10% (595.43 pip su US500) |
| 100 | XAUUSD · M15 · premium_discount · 2026-12-08T02:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T02:59:59Z (ticket 153024057735): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 101 | US500 · M15 · premium_discount · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0796% sotto pavimento 0.10% (575.43 pip su US500) |
| 102 | XAUUSD · M5 · premium_discount · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0901% sotto pavimento 0.10% (340.96 pip su XAUUSD) |
| 103 | US500 · M5 · poc_vah_val · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0275% sotto pavimento 0.10% (198.70 pip su US500) |
| 104 | US30 · M15 · rejection_wick · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0295% sotto pavimento 0.10% (1487.00 pip su US30) |
| 105 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0564% sotto pavimento 0.10% (213.46 pip su XAUUSD) |
| 106 | US30 · M15 · premium_discount · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0476% sotto pavimento 0.10% (2399.29 pip su US30) |
| 107 | XAUUSD · M30 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | RR 1.21 sotto la soglia 1.5 |
| 108 | US500 · M15 · rejection_wick · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0590% sotto pavimento 0.10% (427.00 pip su US500) |
| 109 | US30 · M15 · premium_discount · 2026-12-08T02:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0456% sotto pavimento 0.10% (2299.29 pip su US30) |
| 110 | XAUUSD · M5 · premium_discount · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0737% sotto pavimento 0.10% (278.96 pip su XAUUSD) |
| 111 | US500 · M5 · poc_vah_val · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0155% sotto pavimento 0.10% (112.41 pip su US500) |
| 112 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0455% sotto pavimento 0.10% (172.21 pip su XAUUSD) |
| 113 | US500 · M5 · equal_highs · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0435% sotto pavimento 0.10% (314.57 pip su US500) |
| 114 | US500 · M5 · rejection_wick · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0324% sotto pavimento 0.10% (234.00 pip su US500) |
| 115 | XAUUSD · M5 · rejection_wick · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0922% sotto pavimento 0.10% (349.00 pip su XAUUSD) |
| 116 | US30 · M5 · rejection_wick · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0234% sotto pavimento 0.10% (1177.00 pip su US30) |
| 117 | US500 · M5 · premium_discount · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0233% sotto pavimento 0.10% (168.29 pip su US500) |
| 118 | US30 · M5 · premium_discount · 2026-12-08T03:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0244% sotto pavimento 0.10% (1230.71 pip su US30) |
| 119 | XAUUSD · M5 · rejection_wick · 2026-12-08T03:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0394% sotto pavimento 0.10% (149.00 pip su XAUUSD) |
| 120 | US500 · M5 · premium_discount · 2026-12-08T03:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0225% sotto pavimento 0.10% (162.71 pip su US500) |
| 121 | XAUUSD · M5 · premium_discount · 2026-12-08T03:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0724% sotto pavimento 0.10% (273.89 pip su XAUUSD) |
| 122 | US500 · M5 · rejection_wick · 2026-12-08T03:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0672% sotto pavimento 0.10% (486.00 pip su US500) |
| 123 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0615% sotto pavimento 0.10% (232.84 pip su XAUUSD) |
| 124 | US500 · M5 · poc_vah_val · 2026-12-08T03:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0257% sotto pavimento 0.10% (185.98 pip su US500) |
| 125 | XAUUSD · M30 · premium_discount · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | RR 1.42 sotto la soglia 1.5 |
| 126 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0404% sotto pavimento 0.10% (153.09 pip su XAUUSD) |
| 127 | US30 · M15 · rejection_wick · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0234% sotto pavimento 0.10% (1181.00 pip su US30) |
| 128 | US30 · M15 · premium_discount · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0343% sotto pavimento 0.10% (1731.43 pip su US30) |
| 129 | US500 · M15 · premium_discount · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0468% sotto pavimento 0.10% (338.29 pip su US500) |
| 130 | US500 · M30 · equal_highs · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0239% sotto pavimento 0.10% (173.00 pip su US500) |
| 131 | US500 · M5 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0321% sotto pavimento 0.10% (231.86 pip su US500) |
| 132 | XAUUSD · M15 · rejection_wick · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0861% sotto pavimento 0.10% (326.00 pip su XAUUSD) |
| 133 | US500 · H1 · rejection_wick · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0737% sotto pavimento 0.10% (533.00 pip su US500) |
| 134 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0798% sotto pavimento 0.10% (302.00 pip su XAUUSD) |
| 135 | US500 · M5 · poc_vah_val · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0138% sotto pavimento 0.10% (99.98 pip su US500) |
| 136 | XAGUSD · H1 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | RR 1.39 sotto la soglia 1.5 |
| 137 | US500 · H1 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0267% sotto pavimento 0.10% (193.00 pip su US500) |
| 138 | XAUUSD · M15 · poc_vah_val · 2026-12-08T03:00:00Z | **NON INVIATO** | 3785.14 → 3784.59 | 0.01% | 0.0500 | 21.68 | NON INVIATO — notizia High «RBA Rate Statement» (AUD) alle 2026-12-08T03:30:00Z, fra 0.62 minuti: dentro la finestra di 5 minuti prima/dopo un evento High (pannello /impostazioni-bot (sessioni.notizieHighMinuti)) |
| 139 | US30 · H1 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0546% sotto pavimento 0.10% (2753.00 pip su US30) |
| 140 | US30 · H1 · rejection_wick · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0794% sotto pavimento 0.10% (4003.00 pip su US30) |
| 141 | US30 · M15 · choch_mss · 2026-12-08T03:30:00Z | **SCARTATO** | 50421.5 → 50420 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002336 con rischio obiettivo 23.35 EUR; nessun ordine inviato |
| 142 | US30 · M30 · sweep_liquidita · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0040% sotto pavimento 0.10% (203.00 pip su US30) |
| 143 | US500 · M30 · sweep_liquidita · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0115% sotto pavimento 0.10% (83.00 pip su US500) |
| 144 | US500 · M15 · choch_mss · 2026-12-08T03:30:00Z | **SCARTATO** | 7235.4 → 7235.1 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.009536 con rischio obiettivo 23.36 EUR; nessun ordine inviato |
| 145 | US30 · M5 · premium_discount · 2026-12-08T03:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0255% sotto pavimento 0.10% (1286.43 pip su US30) |
| 146 | US500 · M5 · rejection_wick · 2026-12-08T03:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0272% sotto pavimento 0.10% (197.00 pip su US500) |
| 147 | US500 · M5 · premium_discount · 2026-12-08T03:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0259% sotto pavimento 0.10% (187.43 pip su US500) |
| 148 | XAUUSD · M5 · rejection_wick · 2026-12-08T03:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0843% sotto pavimento 0.10% (319.00 pip su XAUUSD) |
| 149 | US30 · M5 · rejection_wick · 2026-12-08T03:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0206% sotto pavimento 0.10% (1041.00 pip su US30) |
| 150 | US30 · M5 · choch_mss · 2026-12-08T03:35:00Z | **SCARTATO** | 50428 → 50428.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003919 con rischio obiettivo 23.33 EUR; nessun ordine inviato |
| 151 | US500 · M5 · choch_mss · 2026-12-08T03:35:00Z | **SCARTATO** | 7235.8 → 7235.8 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.026851 con rischio obiettivo 23.33 EUR; nessun ordine inviato |
| 152 | XAUUSD · M5 · premium_discount · 2026-12-08T03:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0703% sotto pavimento 0.10% (266.26 pip su XAUUSD) |
| 153 | US30 · M5 · poc_vah_val · 2026-12-08T03:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0105% sotto pavimento 0.10% (531.76 pip su US30) |
| 154 | XAGUSD · M5 · choch_mss · 2026-12-08T03:35:00Z | **INVIATO** | 45.995 → 45.995 | 0.00% | 0.0100 | 18.31 | filtri superati: RR 2.00, distanza stop 39.8 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 18.31 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 155 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0596% sotto pavimento 0.10% (225.82 pip su XAUUSD) |
| 156 | XAUUSD · M5 · premium_discount · 2026-12-08T03:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0716% sotto pavimento 0.10% (271.31 pip su XAUUSD) |
| 157 | US30 · M5 · poc_vah_val · 2026-12-08T03:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0118% sotto pavimento 0.10% (593.90 pip su US30) |
| 158 | US30 · M5 · premium_discount · 2026-12-08T03:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0107% sotto pavimento 0.10% (537.86 pip su US30) |
| 159 | US500 · M5 · choch_mss · 2026-12-08T03:40:00Z | **SCARTATO** | 7240.6 → 7240.3 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.017629 con rischio obiettivo 23.29 EUR; nessun ordine inviato |
| 160 | US500 · M5 · premium_discount · 2026-12-08T03:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0113% sotto pavimento 0.10% (81.71 pip su US500) |
| 161 | US500 · M5 · sweep_liquidita · 2026-12-08T03:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0293% sotto pavimento 0.10% (212.00 pip su US500) |
| 162 | XAUUSD · M5 · rejection_wick · 2026-12-08T03:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0655% sotto pavimento 0.10% (248.00 pip su XAUUSD) |
| 163 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0527% sotto pavimento 0.10% (199.49 pip su XAUUSD) |
| 164 | US30 · M5 · rejection_wick · 2026-12-08T03:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0167% sotto pavimento 0.10% (843.00 pip su US30) |
| 165 | XAGUSD · M5 · choch_mss · 2026-12-08T03:40:00Z | **INVIATO** | 46.003 → 45.993 | 0.02% | 0.0100 | 13.25 | filtri superati: RR 2.00, distanza stop 29.8 pip, confidenza 78/100 (soglia 70), scarto 0.02%, lotti 0.0100 per 13.25 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 166 | USDJPY · M15 · choch_mss · 2026-12-08T03:30:00Z | **INVIATO** | 160.468 → 160.468 | 0.00% | 0.1400 | 22.33 | filtri superati: RR 2.00, distanza stop 25.2 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1400 per 22.33 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 167 | US30 · M15 · premium_discount · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0538% sotto pavimento 0.10% (2714.29 pip su US30) |
| 168 | US500 · M15 · rejection_wick · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0271% sotto pavimento 0.10% (196.00 pip su US500) |
| 169 | US500 · M5 · equal_highs · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0580% sotto pavimento 0.10% (419.57 pip su US500) |
| 170 | US500 · M5 · premium_discount · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0310% sotto pavimento 0.10% (224.00 pip su US500) |
| 171 | US30 · M15 · rejection_wick · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0201% sotto pavimento 0.10% (1016.00 pip su US30) |
| 172 | US500 · M15 · premium_discount · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0716% sotto pavimento 0.10% (518.29 pip su US500) |
| 173 | US30 · M5 · premium_discount · 2026-12-08T03:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0323% sotto pavimento 0.10% (1628.57 pip su US30) |
| 174 | XAUUSD · H1 · premium_discount · 2026-12-08T03:00:00Z | **SCARTATO** |  | — | — | — | RR 1.29 sotto la soglia 1.5 |
| 175 | XAUUSD · M15 · premium_discount · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | RR 1.33 sotto la soglia 1.5 |
| 176 | XAUUSD · M5 · choch_mss · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | confidenza 68/100 sotto la soglia 70 |
| 177 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0376% sotto pavimento 0.10% (142.37 pip su XAUUSD) |
| 178 | XAGUSD · M5 · choch_mss · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | confidenza 68/100 sotto la soglia 70 |
| 179 | US500 · M5 · premium_discount · 2026-12-08T03:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0293% sotto pavimento 0.10% (212.00 pip su US500) |
| 180 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0517% sotto pavimento 0.10% (195.92 pip su XAUUSD) |
| 181 | XAUUSD · M5 · premium_discount · 2026-12-08T03:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0525% sotto pavimento 0.10% (198.90 pip su XAUUSD) |
| 182 | XAUUSD · M5 · rejection_wick · 2026-12-08T03:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0644% sotto pavimento 0.10% (244.00 pip su XAUUSD) |
| 183 | US30 · M5 · poc_vah_val · 2026-12-08T03:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0100% sotto pavimento 0.10% (506.28 pip su US30) |
| 184 | XAUUSD · M5 · choch_mss · 2026-12-08T03:50:00Z | **INVIATO** | 3789.28 → 3789.28 | 0.00% | 0.0100 | 12.64 | filtri superati: RR 2.00, distanza stop 1264.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 12.64 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 185 | XAUUSD · M5 · poc_vah_val · 2026-12-08T03:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0434% sotto pavimento 0.10% (164.55 pip su XAUUSD) |
| 186 | US30 · M5 · rejection_wick · 2026-12-08T03:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0114% sotto pavimento 0.10% (575.00 pip su US30) |
| 187 | US500 · M5 · rejection_wick · 2026-12-08T03:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0268% sotto pavimento 0.10% (194.00 pip su US500) |
| 188 | US30 · M5 · poc_vah_val · 2026-12-08T03:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0104% sotto pavimento 0.10% (521.99 pip su US30) |
| 189 | XAUUSD · M15 · premium_discount · 2026-12-08T04:00:00Z | **INVIATO** | 3788.41 → 3787.12 | 0.03% | 0.0400 | 20.69 | filtri superati: RR 2.05, distanza stop 388.2 pip, confidenza 78/100 (soglia 70), scarto 0.03%, lotti 0.0400 per 20.69 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 190 | US30 · M30 · premium_discount · 2026-12-08T04:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0467% sotto pavimento 0.10% (2353.00 pip su US30) |
| 191 | US500 · M30 · premium_discount · 2026-12-08T04:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0875% sotto pavimento 0.10% (633.00 pip su US500) |
| 192 | US500 · M5 · premium_discount · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0278% sotto pavimento 0.10% (201.14 pip su US500) |
| 193 | US500 · M15 · equal_highs · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0592% sotto pavimento 0.10% (428.29 pip su US500) |
| 194 | XAUUSD · M5 · premium_discount · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0512% sotto pavimento 0.10% (193.99 pip su XAUUSD) |
| 195 | US500 · M15 · rejection_wick · 2026-12-08T04:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0281% sotto pavimento 0.10% (203.00 pip su US500) |
| 196 | USDJPY · M15 · choch_mss · 2026-12-08T04:00:00Z | **INVIATO** | 160.473 → 160.474 | 0.00% | 0.1400 | 22.86 | filtri superati: RR 2.00, distanza stop 25.7 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1400 per 22.86 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 197 | US30 · M5 · sweep_liquidita · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0287% sotto pavimento 0.10% (1445.00 pip su US30) |
| 198 | US30 · M15 · sweep_liquidita · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0456% sotto pavimento 0.10% (2301.00 pip su US30) |
| 199 | US30 · M15 · rejection_wick · 2026-12-08T04:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0344% sotto pavimento 0.10% (1733.00 pip su US30) |
| 200 | US500 · M5 · sweep_liquidita · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0322% sotto pavimento 0.10% (233.00 pip su US500) |
| 201 | US500 · M15 · sweep_liquidita · 2026-12-08T03:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0553% sotto pavimento 0.10% (400.00 pip su US500) |
| 202 | XAUUSD · M5 · premium_discount · 2026-12-08T04:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0562% sotto pavimento 0.10% (212.80 pip su XAUUSD) |
| 203 | XAUUSD · M5 · premium_discount · 2026-12-08T04:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0374% sotto pavimento 0.10% (141.53 pip su XAUUSD) |
| 204 | US30 · M5 · premium_discount · 2026-12-08T04:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0146% sotto pavimento 0.10% (733.57 pip su US30) |
| 205 | XAUUSD · M5 · rejection_wick · 2026-12-08T04:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0383% sotto pavimento 0.10% (145.00 pip su XAUUSD) |
| 206 | US30 · M5 · rejection_wick · 2026-12-08T04:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0156% sotto pavimento 0.10% (786.00 pip su US30) |
| 207 | US500 · M5 · premium_discount · 2026-12-08T04:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0283% sotto pavimento 0.10% (204.71 pip su US500) |
| 208 | XAUUSD · M5 · premium_discount · 2026-12-08T04:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0326% sotto pavimento 0.10% (123.26 pip su XAUUSD) |
| 209 | US30 · M5 · premium_discount · 2026-12-08T04:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0094% sotto pavimento 0.10% (474.29 pip su US30) |
| 210 | US500 · M5 · premium_discount · 2026-12-08T04:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0181% sotto pavimento 0.10% (131.29 pip su US500) |
| 211 | US30 · M5 · rejection_wick · 2026-12-08T04:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0114% sotto pavimento 0.10% (575.00 pip su US30) |
| 212 | XAUUSD · M5 · rejection_wick · 2026-12-08T04:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0397% sotto pavimento 0.10% (150.00 pip su XAUUSD) |
| 213 | US500 · M5 · rejection_wick · 2026-12-08T04:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0167% sotto pavimento 0.10% (121.00 pip su US500) |
| 214 | XAUUSD · M5 · choch_mss · 2026-12-08T04:10:00Z | **INVIATO** | 3780.52 → 3780.05 | 0.01% | 0.0200 | 22.40 | filtri superati: RR 2.00, distanza stop 1073.0 pip, confidenza 73/100 (soglia 70), scarto 0.01%, lotti 0.0200 per 22.40 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 215 | XAGUSD · M5 · choch_mss · 2026-12-08T04:10:00Z | **INVIATO** | 45.795 → 45.789 | 0.01% | 0.0100 | 12.14 | filtri superati: RR 2.00, distanza stop 25.8 pip, confidenza 73/100 (soglia 70), scarto 0.01%, lotti 0.0100 per 12.14 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 216 | US500 · M5 · premium_discount · 2026-12-08T04:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0274% sotto pavimento 0.10% (198.14 pip su US500) |
| 217 | XAUUSD · M5 · poc_vah_val · 2026-12-08T04:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T03:53:52Z (ticket 153024234529): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 218 | XAUUSD · M5 · premium_discount · 2026-12-08T04:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T03:53:52Z (ticket 153024234529): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 219 | XAUUSD · M15 · rejection_wick · 2026-12-08T04:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T03:53:52Z (ticket 153024234529): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 220 | US30 · M15 · premium_discount · 2026-12-08T04:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0441% sotto pavimento 0.10% (2222.14 pip su US30) |
| 221 | XAUUSD · M5 · choch_mss · 2026-12-08T04:15:00Z | **INVIATO** | 3776.33 → 3776.24 | 0.00% | 0.0100 | 14.98 | filtri superati: RR 2.00, distanza stop 1489.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 14.98 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 222 | XAGUSD · M5 · choch_mss · 2026-12-08T04:15:00Z | **INVIATO** | 45.703 → 45.705 | 0.00% | 0.0100 | 16.01 | filtri superati: RR 2.00, distanza stop 35.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 16.01 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 223 | US500 · M5 · premium_discount · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0449% sotto pavimento 0.10% (325.29 pip su US500) |
| 224 | US30 · M15 · rejection_wick · 2026-12-08T04:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0262% sotto pavimento 0.10% (1322.00 pip su US30) |
| 225 | XAUUSD · M5 · premium_discount · 2026-12-08T03:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0537% sotto pavimento 0.10% (203.56 pip su XAUUSD) |
| 226 | US500 · M15 · rejection_wick · 2026-12-08T04:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0564% sotto pavimento 0.10% (408.00 pip su US500) |
| 227 | XAUUSD · M5 · premium_discount · 2026-12-08T04:20:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T03:53:52Z (ticket 153024234529): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 228 | US30 · M5 · premium_discount · 2026-12-08T04:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0078% sotto pavimento 0.10% (395.71 pip su US30) |
| 229 | XAUUSD · M5 · rejection_wick · 2026-12-08T04:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0408% sotto pavimento 0.10% (154.00 pip su XAUUSD) |
| 230 | XAUUSD · M5 · poc_vah_val · 2026-12-08T04:20:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T03:53:52Z (ticket 153024234529): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 231 | US500 · M5 · premium_discount · 2026-12-08T04:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0248% sotto pavimento 0.10% (179.86 pip su US500) |
| 232 | US30 · M15 · choch_mss · 2026-12-08T04:15:00Z | **SCARTATO** | 50446 → 50446 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.001882 con rischio obiettivo 23.52 EUR; nessun ordine inviato |
| 233 | US30 · M5 · choch_mss · 2026-12-08T04:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0796% sotto pavimento 0.10% (4013.00 pip su US30) |
| 234 | US30 · M30 · sweep_liquidita · 2026-12-08T04:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0090% sotto pavimento 0.10% (453.00 pip su US30) |
| 235 | XAUUSD · M5 · choch_mss · 2026-12-08T04:20:00Z | **INVIATO** | 3773.84 → 3774 | 0.00% | 0.0100 | 17.21 | filtri superati: RR 2.00, distanza stop 1737.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 17.21 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 236 | US30 · M5 · sweep_liquidita · 2026-12-08T04:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0240% sotto pavimento 0.10% (1213.00 pip su US30) |
| 237 | US500 · M5 · rejection_wick · 2026-12-08T04:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0456% sotto pavimento 0.10% (330.00 pip su US500) |
| 238 | XAUUSD · M5 · premium_discount · 2026-12-08T04:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0218% sotto pavimento 0.10% (82.33 pip su XAUUSD) |
| 239 | US30 · M5 · premium_discount · 2026-12-08T04:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0176% sotto pavimento 0.10% (889.29 pip su US30) |
| 240 | XAUUSD · M5 · choch_mss · 2026-12-08T04:25:00Z | **NON INVIATO** | 3773.08 → 3772.87 | 0.01% | 0.0100 | 18.28 | NON INVIATO — notizia High «RBA Press Conference» (AUD) alle 2026-12-08T04:30:00Z, fra 4.86 minuti: dentro la finestra di 5 minuti prima/dopo un evento High (pannello /impostazioni-bot (sessioni.notizieHighMinuti)) |
| 241 | XAGUSD · M5 · choch_mss · 2026-12-08T04:25:00Z | **SCARTATO** |  | — | — | — | confidenza 68/100 sotto la soglia 70 |
| 242 | US500 · M5 · premium_discount · 2026-12-08T04:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0229% sotto pavimento 0.10% (165.43 pip su US500) |
| 243 | US30 · M5 · choch_mss · 2026-12-08T04:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0802% sotto pavimento 0.10% (4048.00 pip su US30) |
| 244 | US30 · M5 · sweep_liquidita · 2026-12-08T04:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0178% sotto pavimento 0.10% (900.00 pip su US30) |
| 245 | US500 · M5 · rejection_wick · 2026-12-08T04:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0269% sotto pavimento 0.10% (195.00 pip su US500) |
| 246 | US500 · M15 · premium_discount · 2026-12-08T04:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0406% sotto pavimento 0.10% (293.71 pip su US500) |
| 247 | XAUUSD · M5 · rejection_wick · 2026-12-08T04:25:00Z | **NON INVIATO** | 3773.77 → 3774.13 | 0.01% | 0.0500 | 21.50 | NON INVIATO — notizia High «RBA Press Conference» (AUD) alle 2026-12-08T04:30:00Z, fra 0.5 minuti: dentro la finestra di 5 minuti prima/dopo un evento High (pannello /impostazioni-bot (sessioni.notizieHighMinuti)) |
| 248 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T04:25:00Z | **NON INVIATO** | 3774.16 → 3773.93 | 0.01% | 0.0500 | 20.55 | NON INVIATO — notizia High «RBA Press Conference» (AUD) alle 2026-12-08T04:30:00Z, fra 0.4 minuti: dentro la finestra di 5 minuti prima/dopo un evento High (pannello /impostazioni-bot (sessioni.notizieHighMinuti)) |
| 249 | USDJPY · M15 · choch_mss · 2026-12-08T04:15:00Z | **NON INVIATO** | 160.487 → 160.489 | 0.00% | 0.1300 | 22.47 | NON INVIATO — notizia High «RBA Press Conference» (AUD) alle 2026-12-08T04:30:00Z, fra 0.01 minuti: dentro la finestra di 5 minuti prima/dopo un evento High (pannello /impostazioni-bot (sessioni.notizieHighMinuti)) |
| 250 | US500 · M15 · rejection_wick · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0302% sotto pavimento 0.10% (219.00 pip su US500) |
| 251 | US500 · H1 · premium_discount · 2026-12-08T04:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0115% sotto pavimento 0.10% (83.00 pip su US500) |
| 252 | XAUUSD · M15 · premium_discount · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | RR 1.44 sotto la soglia 1.5 |
| 253 | US30 · M15 · choch_mss · 2026-12-08T04:30:00Z | **SCARTATO** | 50461.5 → 50461 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.001692 con rischio obiettivo 23.63 EUR; nessun ordine inviato |
| 254 | US500 · M15 · premium_discount · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0385% sotto pavimento 0.10% (278.86 pip su US500) |
| 255 | US30 · M15 · premium_discount · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0131% sotto pavimento 0.10% (660.71 pip su US30) |
| 256 | XAUUSD · M15 · rejection_wick · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0938% sotto pavimento 0.10% (354.00 pip su XAUUSD) |
| 257 | US30 · M15 · rejection_wick · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 258 | US30 · M30 · sweep_liquidita · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0129% sotto pavimento 0.10% (653.00 pip su US30) |
| 259 | US500 · M30 · sweep_liquidita · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0073% sotto pavimento 0.10% (53.00 pip su US500) |
| 260 | US500 · M15 · choch_mss · 2026-12-08T04:30:00Z | **SCARTATO** | 7241.2 → 7241.6 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.009257 con rischio obiettivo 23.44 EUR; nessun ordine inviato |
| 261 | US30 · M5 · premium_discount · 2026-12-08T04:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0138% sotto pavimento 0.10% (698.57 pip su US30) |
| 262 | US500 · M5 · premium_discount · 2026-12-08T04:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0265% sotto pavimento 0.10% (191.57 pip su US500) |
| 263 | XAUUSD · M5 · rejection_wick · 2026-12-08T04:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0794% sotto pavimento 0.10% (300.00 pip su XAUUSD) |
| 264 | US500 · M5 · rejection_wick · 2026-12-08T04:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0349% sotto pavimento 0.10% (253.00 pip su US500) |
| 265 | USDJPY · M15 · choch_mss · 2026-12-08T04:30:00Z | **INVIATO** | 160.539 → 160.538 | 0.00% | 0.1400 | 22.24 | filtri superati: RR 2.00, distanza stop 25.2 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1400 per 22.24 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 266 | US30 · M5 · premium_discount · 2026-12-08T04:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0274% sotto pavimento 0.10% (1384.29 pip su US30) |
| 267 | US500 · M5 · equal_highs · 2026-12-08T04:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0261% sotto pavimento 0.10% (188.86 pip su US500) |
| 268 | US500 · M5 · premium_discount · 2026-12-08T04:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0261% sotto pavimento 0.10% (188.86 pip su US500) |
| 269 | US500 · M5 · rejection_wick · 2026-12-08T04:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0192% sotto pavimento 0.10% (139.00 pip su US500) |
| 270 | XAUUSD · M5 · rejection_wick · 2026-12-08T04:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0458% sotto pavimento 0.10% (173.00 pip su XAUUSD) |
| 271 | XAUUSD · M15 · premium_discount · 2026-12-08T04:45:00Z | **INVIATO** | 3772.99 → 3773.05 | 0.00% | 0.0500 | 20.81 | filtri superati: RR 1.83, distanza stop 410.2 pip, confidenza 78/100 (soglia 70), scarto 0.00%, lotti 0.0500 per 20.81 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 272 | US30 · M15 · premium_discount · 2026-12-08T04:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0364% sotto pavimento 0.10% (1835.71 pip su US30) |
| 273 | US500 · M15 · premium_discount · 2026-12-08T04:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0337% sotto pavimento 0.10% (244.14 pip su US500) |
| 274 | US500 · M5 · equal_highs · 2026-12-08T04:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0223% sotto pavimento 0.10% (161.14 pip su US500) |
| 275 | XAUUSD · M15 · premium_discount · 2026-12-08T04:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 276 | US30 · M15 · rejection_wick · 2026-12-08T04:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0215% sotto pavimento 0.10% (1087.00 pip su US30) |
| 277 | XAUUSD · M15 · choch_mss · 2026-12-08T04:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 278 | US500 · M15 · rejection_wick · 2026-12-08T04:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0435% sotto pavimento 0.10% (315.00 pip su US500) |
| 279 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T04:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 280 | US500 · M15 · choch_mss · 2026-12-08T04:45:00Z | **SCARTATO** | 7242.6 → 7242.6 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.013653 con rischio obiettivo 23.59 EUR; nessun ordine inviato |
| 281 | US30 · M5 · sweep_liquidita · 2026-12-08T04:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0164% sotto pavimento 0.10% (830.00 pip su US30) |
| 282 | XAUUSD · H1 · premium_discount · 2026-12-08T04:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 283 | XAUUSD · M5 · choch_mss · 2026-12-08T04:50:00Z | **INVIATO** | 3767.48 → 3767.13 | 0.01% | 0.0100 | 17.34 | filtri superati: RR 2.00, distanza stop 1699.0 pip, confidenza 73/100 (soglia 70), scarto 0.01%, lotti 0.0100 per 17.34 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 284 | US30 · M5 · premium_discount · 2026-12-08T04:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0190% sotto pavimento 0.10% (957.86 pip su US30) |
| 285 | US500 · M5 · premium_discount · 2026-12-08T04:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0264% sotto pavimento 0.10% (191.14 pip su US500) |
| 286 | XAUUSD · M5 · rejection_wick · 2026-12-08T04:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 287 | XAUUSD · M5 · premium_discount · 2026-12-08T04:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 288 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T04:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 289 | US30 · M15 · choch_mss · 2026-12-08T04:45:00Z | **SCARTATO** | 50468.5 → 50468.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.001931 con rischio obiettivo 23.49 EUR; nessun ordine inviato |
| 290 | US30 · M5 · choch_mss · 2026-12-08T04:50:00Z | **SCARTATO** | 50468.5 → 50468.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003777 con rischio obiettivo 23.49 EUR; nessun ordine inviato |
| 291 | US500 · M5 · choch_mss · 2026-12-08T04:50:00Z | **SCARTATO** | 7243.8 → 7243.8 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.019855 con rischio obiettivo 23.49 EUR; nessun ordine inviato |
| 292 | US30 · M5 · premium_discount · 2026-12-08T04:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0061% sotto pavimento 0.10% (305.71 pip su US30) |
| 293 | US500 · M5 · premium_discount · 2026-12-08T04:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0163% sotto pavimento 0.10% (117.71 pip su US500) |
| 294 | US30 · M5 · sweep_liquidita · 2026-12-08T04:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0121% sotto pavimento 0.10% (610.00 pip su US30) |
| 295 | XAUUSD · M5 · rejection_wick · 2026-12-08T04:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0533% sotto pavimento 0.10% (201.00 pip su XAUUSD) |
| 296 | US500 · M5 · rejection_wick · 2026-12-08T04:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0359% sotto pavimento 0.10% (260.00 pip su US500) |
| 297 | US30 · M5 · rejection_wick · 2026-12-08T04:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0191% sotto pavimento 0.10% (966.00 pip su US30) |
| 298 | US30 · M5 · choch_mss · 2026-12-08T04:55:00Z | **SCARTATO** | 50475 → 50474 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003466 con rischio obiettivo 23.46 EUR; nessun ordine inviato |
| 299 | XAUUSD · M15 · rejection_wick · 2026-12-08T04:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 300 | US500 · M5 · choch_mss · 2026-12-08T04:55:00Z | **SCARTATO** | 7244.6 → 7244.6 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.018521 con rischio obiettivo 23.36 EUR; nessun ordine inviato |
| 301 | US30 · M15 · premium_discount · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0191% sotto pavimento 0.10% (962.86 pip su US30) |
| 302 | US500 · M15 · premium_discount · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0399% sotto pavimento 0.10% (289.00 pip su US500) |
| 303 | US500 · M30 · sweep_liquidita · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0101% sotto pavimento 0.10% (73.00 pip su US500) |
| 304 | US30 · M15 · choch_mss · 2026-12-08T05:00:00Z | **SCARTATO** | 50480 → 50482 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.001765 con rischio obiettivo 23.33 EUR; nessun ordine inviato |
| 305 | US500 · M15 · choch_mss · 2026-12-08T05:00:00Z | **SCARTATO** | 7245.8 → 7246.2 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.011212 con rischio obiettivo 23.33 EUR; nessun ordine inviato |
| 306 | XAUUSD · M15 · rejection_wick · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0853% sotto pavimento 0.10% (322.00 pip su XAUUSD) |
| 307 | US30 · M30 · premium_discount · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0020% sotto pavimento 0.10% (103.00 pip su US30) |
| 308 | US30 · M30 · sweep_liquidita · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0119% sotto pavimento 0.10% (603.00 pip su US30) |
| 309 | US30 · M15 · rejection_wick · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 310 | XAGUSD · M5 · choch_mss · 2026-12-08T05:00:00Z | **INVIATO** | 45.895 → 45.913 | 0.04% | 0.0100 | 14.44 | filtri superati: RR 2.00, distanza stop 29.6 pip, confidenza 73/100 (soglia 70), scarto 0.04%, lotti 0.0100 per 14.44 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 311 | US30 · M5 · sweep_liquidita · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0271% sotto pavimento 0.10% (1369.00 pip su US30) |
| 312 | XAUUSD · M5 · premium_discount · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0758% sotto pavimento 0.10% (286.36 pip su XAUUSD) |
| 313 | US30 · M15 · sweep_liquidita · 2026-12-08T04:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0392% sotto pavimento 0.10% (1977.00 pip su US30) |
| 314 | XAUUSD · M5 · choch_mss · 2026-12-08T05:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 315 | XAUUSD · M5 · rejection_wick · 2026-12-08T05:05:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 316 | US500 · M5 · rejection_wick · 2026-12-08T05:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0333% sotto pavimento 0.10% (241.00 pip su US500) |
| 317 | XAGUSD · M15 · sweep_liquidita · 2026-12-08T05:00:00Z | **INVIATO** | 45.819 → 45.819 | 0.00% | 0.0100 | 11.96 | filtri superati: RR 2.00, distanza stop 26.0 pip, confidenza 78/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 11.96 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 318 | XAGUSD · M15 · rejection_wick · 2026-12-08T05:00:00Z | **INVIATO** | 45.819 → 45.819 | 0.00% | 0.0100 | 11.96 | filtri superati: RR 2.00, distanza stop 26.0 pip, confidenza 78/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 11.96 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 319 | US500 · M5 · rejection_wick · 2026-12-08T05:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0119% sotto pavimento 0.10% (86.00 pip su US500) |
| 320 | XAUUSD · M5 · rejection_wick · 2026-12-08T05:10:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 321 | XAUUSD · M30 · premium_discount · 2026-12-08T05:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 322 | US500 · M5 · premium_discount · 2026-12-08T05:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0319% sotto pavimento 0.10% (231.00 pip su US500) |
| 323 | US500 · M15 · premium_discount · 2026-12-08T05:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0327% sotto pavimento 0.10% (236.71 pip su US500) |
| 324 | US30 · M5 · premium_discount · 2026-12-08T04:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0231% sotto pavimento 0.10% (1166.43 pip su US30) |
| 325 | XAUUSD · M5 · premium_discount · 2026-12-08T04:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T04:45:06Z (ticket 153024424418): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misu |
| 326 | US30 · M15 · premium_discount · 2026-12-08T05:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0420% sotto pavimento 0.10% (2122.14 pip su US30) |
| 327 | US30 · M15 · rejection_wick · 2026-12-08T05:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0163% sotto pavimento 0.10% (822.00 pip su US30) |
| 328 | US500 · M15 · rejection_wick · 2026-12-08T05:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0272% sotto pavimento 0.10% (197.00 pip su US500) |
| 329 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T04:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia sweep_liquidita/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 330 | US30 · M15 · sweep_liquidita · 2026-12-08T04:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0310% sotto pavimento 0.10% (1563.00 pip su US30) |
| 331 | XAUUSD · M15 · premium_discount · 2026-12-08T05:15:00Z | **INVIATO** | 3769.98 → 3770.18 | 0.01% | 0.0400 | 22.52 | filtri superati: RR 1.54, distanza stop 543.0 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.0400 per 22.52 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 332 | US500 · M5 · premium_discount · 2026-12-08T05:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0163% sotto pavimento 0.10% (118.14 pip su US500) |
| 333 | US30 · M5 · rejection_wick · 2026-12-08T05:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0135% sotto pavimento 0.10% (684.00 pip su US30) |
| 334 | XAUUSD · M5 · rejection_wick · 2026-12-08T05:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0851% sotto pavimento 0.10% (321.00 pip su XAUUSD) |
| 335 | US30 · M5 · premium_discount · 2026-12-08T05:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0186% sotto pavimento 0.10% (940.00 pip su US30) |
| 336 | US500 · M5 · rejection_wick · 2026-12-08T05:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0219% sotto pavimento 0.10% (159.00 pip su US500) |
| 337 | XAUUSD · M5 · premium_discount · 2026-12-08T05:20:00Z | **SCARTATO** |  | — | — | — | RR 1.37 sotto la soglia 1.5 |
| 338 | XAUUSD · M5 · premium_discount · 2026-12-08T05:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0557% sotto pavimento 0.10% (210.00 pip su XAUUSD) |
| 339 | US500 · M5 · rejection_wick · 2026-12-08T05:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0219% sotto pavimento 0.10% (159.00 pip su US500) |
| 340 | XAUUSD · M5 · rejection_wick · 2026-12-08T05:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0615% sotto pavimento 0.10% (232.00 pip su XAUUSD) |
| 341 | US30 · M5 · rejection_wick · 2026-12-08T05:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0177% sotto pavimento 0.10% (891.00 pip su US30) |
| 342 | XAUUSD · M15 · rejection_wick · 2026-12-08T05:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0795% sotto pavimento 0.10% (300.00 pip su XAUUSD) |
| 343 | US30 · M15 · premium_discount · 2026-12-08T05:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0293% sotto pavimento 0.10% (1478.57 pip su US30) |
| 344 | US500 · M15 · premium_discount · 2026-12-08T05:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0469% sotto pavimento 0.10% (340.14 pip su US500) |
| 345 | US500 · M5 · premium_discount · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0148% sotto pavimento 0.10% (107.43 pip su US500) |
| 346 | US500 · M15 · sweep_liquidita · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0849% sotto pavimento 0.10% (615.00 pip su US500) |
| 347 | US30 · M15 · rejection_wick · 2026-12-08T05:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0224% sotto pavimento 0.10% (1131.00 pip su US30) |
| 348 | US500 · M15 · rejection_wick · 2026-12-08T05:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0304% sotto pavimento 0.10% (220.00 pip su US500) |
| 349 | XAUUSD · H1 · rejection_wick · 2026-12-08T05:00:00Z | **INVIATO** | 3775.07 → 3775.36 | 0.01% | 0.0200 | 16.30 | filtri superati: RR 2.00, distanza stop 844.0 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.0200 per 16.30 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 350 | US30 · M5 · sweep_liquidita · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0219% sotto pavimento 0.10% (1107.00 pip su US30) |
| 351 | US30 · H1 · premium_discount · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0030% sotto pavimento 0.10% (153.00 pip su US30) |
| 352 | US500 · H1 · premium_discount · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0073% sotto pavimento 0.10% (53.00 pip su US500) |
| 353 | US30 · M15 · sweep_liquidita · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0573% sotto pavimento 0.10% (2894.00 pip su US30) |
| 354 | US30 · H1 · rejection_wick · 2026-12-08T05:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0377% sotto pavimento 0.10% (1903.00 pip su US30) |
| 355 | US500 · M5 · premium_discount · 2026-12-08T05:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0141% sotto pavimento 0.10% (102.43 pip su US500) |
| 356 | US500 · M5 · rejection_wick · 2026-12-08T05:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0121% sotto pavimento 0.10% (88.00 pip su US500) |
| 357 | XAUUSD · M5 · rejection_wick · 2026-12-08T05:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0548% sotto pavimento 0.10% (207.00 pip su XAUUSD) |
| 358 | XAUUSD · M5 · premium_discount · 2026-12-08T05:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0782% sotto pavimento 0.10% (295.64 pip su XAUUSD) |
| 359 | US30 · M5 · rejection_wick · 2026-12-08T05:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0121% sotto pavimento 0.10% (611.00 pip su US30) |
| 360 | US30 · M5 · premium_discount · 2026-12-08T05:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0142% sotto pavimento 0.10% (718.57 pip su US30) |
| 361 | XAGUSD · H1 · rejection_wick · 2026-12-08T05:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 362 | US30 · M5 · premium_discount · 2026-12-08T05:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0120% sotto pavimento 0.10% (603.57 pip su US30) |
| 363 | US500 · M5 · rejection_wick · 2026-12-08T05:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0218% sotto pavimento 0.10% (158.00 pip su US500) |
| 364 | XAUUSD · M5 · rejection_wick · 2026-12-08T05:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0855% sotto pavimento 0.10% (323.00 pip su XAUUSD) |
| 365 | XAUUSD · M5 · premium_discount · 2026-12-08T05:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0537% sotto pavimento 0.10% (203.01 pip su XAUUSD) |
| 366 | US500 · M5 · premium_discount · 2026-12-08T05:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0152% sotto pavimento 0.10% (109.86 pip su US500) |
| 367 | US30 · M5 · rejection_wick · 2026-12-08T05:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0171% sotto pavimento 0.10% (863.00 pip su US30) |
| 368 | XAUUSD · M5 · premium_discount · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0446% sotto pavimento 0.10% (168.61 pip su XAUUSD) |
| 369 | US30 · M15 · premium_discount · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0263% sotto pavimento 0.10% (1326.43 pip su US30) |
| 370 | US500 · M15 · premium_discount · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0355% sotto pavimento 0.10% (257.43 pip su US500) |
| 371 | US500 · M5 · equal_highs · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0259% sotto pavimento 0.10% (187.86 pip su US500) |
| 372 | US30 · M5 · equal_highs · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0080% sotto pavimento 0.10% (405.00 pip su US30) |
| 373 | US500 · M15 · rejection_wick · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0217% sotto pavimento 0.10% (157.00 pip su US500) |
| 374 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0942% sotto pavimento 0.10% (356.00 pip su XAUUSD) |
| 375 | XAUUSD · M15 · rejection_wick · 2026-12-08T05:45:00Z | **INVIATO** | 3779.05 → 3779.28 | 0.01% | 0.0500 | 20.20 | filtri superati: RR 2.00, distanza stop 427.0 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.0500 per 20.20 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 376 | US500 · M30 · sweep_liquidita · 2026-12-08T05:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0115% sotto pavimento 0.10% (83.00 pip su US500) |
| 377 | US30 · M15 · choch_mss · 2026-12-08T05:45:00Z | **SCARTATO** | 50497.5 → 50499.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002366 con rischio obiettivo 23.41 EUR; nessun ordine inviato |
| 378 | US500 · M15 · choch_mss · 2026-12-08T05:45:00Z | **SCARTATO** | 7248.8 → 7248.9 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.013219 con rischio obiettivo 23.41 EUR; nessun ordine inviato |
| 379 | US500 · M5 · premium_discount · 2026-12-08T05:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0181% sotto pavimento 0.10% (131.14 pip su US500) |
| 380 | US30 · M5 · premium_discount · 2026-12-08T05:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0133% sotto pavimento 0.10% (670.71 pip su US30) |
| 381 | XAUUSD · M5 · choch_mss · 2026-12-08T05:50:00Z | **INVIATO** | 3784.01 → 3784.55 | 0.01% | 0.0100 | 16.54 | filtri superati: RR 2.00, distanza stop 1600.0 pip, confidenza 73/100 (soglia 70), scarto 0.01%, lotti 0.0100 per 16.54 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 382 | US30 · M5 · rejection_wick · 2026-12-08T05:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0123% sotto pavimento 0.10% (622.00 pip su US30) |
| 383 | US30 · M5 · choch_mss · 2026-12-08T05:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0936% sotto pavimento 0.10% (4727.00 pip su US30) |
| 384 | US500 · M5 · choch_mss · 2026-12-08T05:50:00Z | **SCARTATO** | 7250.2 → 7250.6 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.029454 con rischio obiettivo 23.03 EUR; nessun ordine inviato |
| 385 | XAUUSD · M30 · premium_discount · 2026-12-08T05:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 386 | XAGUSD · M15 · choch_mss · 2026-12-08T05:45:00Z | **INVIATO** | 46.041 → 45.985 | 0.12% | 0.0100 | 18.22 | filtri superati: RR 2.00, distanza stop 45.2 pip, confidenza 73/100 (soglia 70), scarto 0.12%, lotti 0.0100 per 18.22 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 387 | XAGUSD · M5 · choch_mss · 2026-12-08T05:50:00Z | **INVIATO** | 46.041 → 45.985 | 0.12% | 0.0100 | 13.43 | filtri superati: RR 2.00, distanza stop 34.8 pip, confidenza 78/100 (soglia 70), scarto 0.12%, lotti 0.0100 per 13.43 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 388 | US500 · M5 · sweep_liquidita · 2026-12-08T05:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0321% sotto pavimento 0.10% (233.00 pip su US500) |
| 389 | XAUUSD · M5 · premium_discount · 2026-12-08T05:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 390 | US30 · M5 · premium_discount · 2026-12-08T05:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0110% sotto pavimento 0.10% (553.57 pip su US30) |
| 391 | US500 · M5 · premium_discount · 2026-12-08T05:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0217% sotto pavimento 0.10% (157.00 pip su US500) |
| 392 | XAUUSD · M5 · premium_discount · 2026-12-08T05:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 393 | US30 · M5 · choch_mss · 2026-12-08T05:55:00Z | **SCARTATO** | 50510 → 50509 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.004339 con rischio obiettivo 23.04 EUR; nessun ordine inviato |
| 394 | XAUUSD · M5 · rejection_wick · 2026-12-08T05:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 395 | US30 · M5 · sweep_liquidita · 2026-12-08T05:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0170% sotto pavimento 0.10% (860.00 pip su US30) |
| 396 | US30 · M5 · rejection_wick · 2026-12-08T05:55:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 397 | US500 · M5 · rejection_wick · 2026-12-08T05:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0247% sotto pavimento 0.10% (179.00 pip su US500) |
| 398 | USDJPY · M15 · choch_mss · 2026-12-08T05:45:00Z | **INVIATO** | 160.631 → 160.63 | 0.00% | 0.1300 | 21.89 | filtri superati: RR 2.00, distanza stop 26.7 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1300 per 21.89 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 399 | US30 · M15 · premium_discount · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0322% sotto pavimento 0.10% (1627.14 pip su US30) |
| 400 | US500 · M15 · premium_discount · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0409% sotto pavimento 0.10% (296.29 pip su US500) |
| 401 | US500 · M5 · equal_highs · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0340% sotto pavimento 0.10% (246.43 pip su US500) |
| 402 | XAUUSD · M15 · rejection_wick · 2026-12-08T06:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 403 | US30 · M15 · rejection_wick · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0174% sotto pavimento 0.10% (877.00 pip su US30) |
| 404 | US500 · M15 · rejection_wick · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0286% sotto pavimento 0.10% (207.00 pip su US500) |
| 405 | XAUUSD · M5 · rejection_wick · 2026-12-08T06:05:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 406 | US500 · M5 · equal_highs · 2026-12-08T06:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0356% sotto pavimento 0.10% (257.71 pip su US500) |
| 407 | US500 · M5 · premium_discount · 2026-12-08T06:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0220% sotto pavimento 0.10% (159.14 pip su US500) |
| 408 | US30 · M5 · premium_discount · 2026-12-08T06:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0175% sotto pavimento 0.10% (884.29 pip su US30) |
| 409 | XAUUSD · M15 · premium_discount · 2026-12-08T06:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 410 | US500 · M5 · equal_highs · 2026-12-08T06:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0350% sotto pavimento 0.10% (253.43 pip su US500) |
| 411 | XAUUSD · M5 · rejection_wick · 2026-12-08T06:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0917% sotto pavimento 0.10% (347.00 pip su XAUUSD) |
| 412 | US30 · M5 · rejection_wick · 2026-12-08T06:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0200% sotto pavimento 0.10% (1010.00 pip su US30) |
| 413 | US500 · M5 · rejection_wick · 2026-12-08T06:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0255% sotto pavimento 0.10% (185.00 pip su US500) |
| 414 | XAUUSD · M5 · premium_discount · 2026-12-08T06:10:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 415 | US500 · M5 · premium_discount · 2026-12-08T06:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0175% sotto pavimento 0.10% (126.71 pip su US500) |
| 416 | XAUUSD · M15 · premium_discount · 2026-12-08T06:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 417 | US30 · M15 · premium_discount · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0221% sotto pavimento 0.10% (1118.57 pip su US30) |
| 418 | US500 · M15 · premium_discount · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0274% sotto pavimento 0.10% (198.86 pip su US500) |
| 419 | US500 · M5 · equal_highs · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0212% sotto pavimento 0.10% (153.71 pip su US500) |
| 420 | US500 · M5 · premium_discount · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0151% sotto pavimento 0.10% (109.71 pip su US500) |
| 421 | XAUUSD · M15 · premium_discount · 2026-12-08T05:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T05:46:47Z (ticket 153024685247): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 422 | US30 · M5 · premium_discount · 2026-12-08T05:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0080% sotto pavimento 0.10% (405.00 pip su US30) |
| 423 | XAUUSD · M15 · rejection_wick · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0679% sotto pavimento 0.10% (257.00 pip su XAUUSD) |
| 424 | US500 · M15 · rejection_wick · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0388% sotto pavimento 0.10% (281.00 pip su US500) |
| 425 | XAUUSD · M5 · rejection_wick · 2026-12-08T06:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0381% sotto pavimento 0.10% (144.00 pip su XAUUSD) |
| 426 | US500 · M5 · equal_highs · 2026-12-08T06:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0207% sotto pavimento 0.10% (150.29 pip su US500) |
| 427 | US500 · M5 · rejection_wick · 2026-12-08T06:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0166% sotto pavimento 0.10% (120.00 pip su US500) |
| 428 | US30 · M15 · rejection_wick · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0233% sotto pavimento 0.10% (1177.00 pip su US30) |
| 429 | US30 · M5 · premium_discount · 2026-12-08T06:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0118% sotto pavimento 0.10% (597.86 pip su US30) |
| 430 | XAUUSD · M5 · premium_discount · 2026-12-08T06:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0452% sotto pavimento 0.10% (170.90 pip su XAUUSD) |
| 431 | US30 · M15 · choch_mss · 2026-12-08T06:15:00Z | **SCARTATO** | 50511 → 50510.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002154 con rischio obiettivo 22.91 EUR; nessun ordine inviato |
| 432 | US30 · M5 · choch_mss · 2026-12-08T06:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0753% sotto pavimento 0.10% (3803.00 pip su US30) |
| 433 | US30 · M30 · sweep_liquidita · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0030% sotto pavimento 0.10% (153.00 pip su US30) |
| 434 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T06:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0587% sotto pavimento 0.10% (222.00 pip su XAUUSD) |
| 435 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0941% sotto pavimento 0.10% (356.00 pip su XAUUSD) |
| 436 | US30 · M15 · sweep_liquidita · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0255% sotto pavimento 0.10% (1289.00 pip su US30) |
| 437 | US30 · M5 · sweep_liquidita · 2026-12-08T06:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0209% sotto pavimento 0.10% (1057.00 pip su US30) |
| 438 | XAUUSD · M5 · choch_mss · 2026-12-08T06:20:00Z | **INVIATO** | 3785.86 → 3786.04 | 0.00% | 0.0100 | 13.18 | filtri superati: RR 2.00, distanza stop 1300.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 13.18 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 439 | XAUUSD · M5 · premium_discount · 2026-12-08T06:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0354% sotto pavimento 0.10% (133.84 pip su XAUUSD) |
| 440 | US30 · M5 · premium_discount · 2026-12-08T06:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0069% sotto pavimento 0.10% (346.43 pip su US30) |
| 441 | US500 · M5 · equal_highs · 2026-12-08T06:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0288% sotto pavimento 0.10% (208.71 pip su US500) |
| 442 | XAUUSD · M5 · rejection_wick · 2026-12-08T06:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0468% sotto pavimento 0.10% (177.00 pip su XAUUSD) |
| 443 | US30 · M5 · choch_mss · 2026-12-08T06:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0742% sotto pavimento 0.10% (3748.00 pip su US30) |
| 444 | XAUUSD · M5 · choch_mss · 2026-12-08T06:25:00Z | **INVIATO** | 3786.38 → 3786.48 | 0.00% | 0.0100 | 13.55 | filtri superati: RR 2.00, distanza stop 1345.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 13.55 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 445 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T06:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0695% sotto pavimento 0.10% (263.00 pip su XAUUSD) |
| 446 | US500 · M5 · premium_discount · 2026-12-08T06:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0138% sotto pavimento 0.10% (100.14 pip su US500) |
| 447 | US500 · M15 · choch_mss · 2026-12-08T06:15:00Z | **SCARTATO** | 7251.1 → 7251.1 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.011693 con rischio obiettivo 22.84 EUR; nessun ordine inviato |
| 448 | US500 · M5 · choch_mss · 2026-12-08T06:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0870% sotto pavimento 0.10% (631.00 pip su US500) |
| 449 | US500 · M30 · sweep_liquidita · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0170% sotto pavimento 0.10% (123.00 pip su US500) |
| 450 | XAUUSD · M15 · rejection_wick · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0518% sotto pavimento 0.10% (196.00 pip su XAUUSD) |
| 451 | XAUUSD · M15 · premium_discount · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0626% sotto pavimento 0.10% (237.09 pip su XAUUSD) |
| 452 | US30 · M15 · premium_discount · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0290% sotto pavimento 0.10% (1466.43 pip su US30) |
| 453 | US500 · M30 · premium_discount · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0211% sotto pavimento 0.10% (153.00 pip su US500) |
| 454 | US500 · H1 · premium_discount · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0101% sotto pavimento 0.10% (73.00 pip su US500) |
| 455 | US500 · M15 · rejection_wick · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0229% sotto pavimento 0.10% (166.00 pip su US500) |
| 456 | US30 · M15 · rejection_wick · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0212% sotto pavimento 0.10% (1071.00 pip su US30) |
| 457 | XAUUSD · M5 · rejection_wick · 2026-12-08T06:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0291% sotto pavimento 0.10% (110.00 pip su XAUUSD) |
| 458 | US500 · M5 · rejection_wick · 2026-12-08T06:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0119% sotto pavimento 0.10% (86.00 pip su US500) |
| 459 | US30 · M5 · premium_discount · 2026-12-08T06:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0139% sotto pavimento 0.10% (703.57 pip su US30) |
| 460 | US500 · M5 · premium_discount · 2026-12-08T06:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0163% sotto pavimento 0.10% (118.00 pip su US500) |
| 461 | US30 · M30 · sweep_liquidita · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0070% sotto pavimento 0.10% (353.00 pip su US30) |
| 462 | XAUUSD · M30 · premium_discount · 2026-12-08T06:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia premium_discount/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 463 | US30 · M5 · sweep_liquidita · 2026-12-08T06:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0141% sotto pavimento 0.10% (711.00 pip su US30) |
| 464 | XAUUSD · M5 · premium_discount · 2026-12-08T06:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0629% sotto pavimento 0.10% (238.13 pip su XAUUSD) |
| 465 | US30 · M5 · rejection_wick · 2026-12-08T06:35:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 466 | US500 · H1 · rejection_wick · 2026-12-08T06:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0446% sotto pavimento 0.10% (323.00 pip su US500) |
| 467 | XAUUSD · M5 · rejection_wick · 2026-12-08T06:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0288% sotto pavimento 0.10% (109.00 pip su XAUUSD) |
| 468 | US30 · M5 · premium_discount · 2026-12-08T06:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0172% sotto pavimento 0.10% (867.86 pip su US30) |
| 469 | XAUUSD · H1 · premium_discount · 2026-12-08T06:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia premium_discount/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 470 | US30 · M15 · premium_discount · 2026-12-08T06:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0130% sotto pavimento 0.10% (656.43 pip su US30) |
| 471 | US500 · M5 · premium_discount · 2026-12-08T06:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0174% sotto pavimento 0.10% (126.14 pip su US500) |
| 472 | XAUUSD · M5 · premium_discount · 2026-12-08T06:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia premium_discount/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 473 | XAUUSD · M15 · rejection_wick · 2026-12-08T06:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0724% sotto pavimento 0.10% (274.00 pip su XAUUSD) |
| 474 | US30 · M15 · rejection_wick · 2026-12-08T06:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0180% sotto pavimento 0.10% (910.00 pip su US30) |
| 475 | US30 · M5 · equal_highs · 2026-12-08T06:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0053% sotto pavimento 0.10% (269.29 pip su US30) |
| 476 | US500 · M15 · premium_discount · 2026-12-08T06:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0292% sotto pavimento 0.10% (211.43 pip su US500) |
| 477 | US30 · M15 · choch_mss · 2026-12-08T06:45:00Z | **SCARTATO** | 50529 → 50529 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002571 con rischio obiettivo 22.79 EUR; nessun ordine inviato |
| 478 | XAUUSD · M5 · premium_discount · 2026-12-08T06:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0328% sotto pavimento 0.10% (123.89 pip su XAUUSD) |
| 479 | US500 · M15 · rejection_wick · 2026-12-08T06:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0306% sotto pavimento 0.10% (222.00 pip su US500) |
| 480 | XAUUSD · M15 · premium_discount · 2026-12-08T06:45:00Z | **INVIATO** | 3784.59 → 3784.28 | 0.01% | 0.0500 | 22.03 | filtri superati: RR 1.58, distanza stop 409.5 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.0500 per 22.03 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 481 | XAUUSD · M5 · rejection_wick · 2026-12-08T06:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 482 | US30 · M5 · premium_discount · 2026-12-08T06:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0102% sotto pavimento 0.10% (517.14 pip su US30) |
| 483 | US500 · M5 · rejection_wick · 2026-12-08T06:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0103% sotto pavimento 0.10% (75.00 pip su US500) |
| 484 | US500 · M5 · equal_highs · 2026-12-08T06:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0228% sotto pavimento 0.10% (165.43 pip su US500) |
| 485 | US30 · M5 · sweep_liquidita · 2026-12-08T06:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0163% sotto pavimento 0.10% (824.00 pip su US30) |
| 486 | US30 · M5 · rejection_wick · 2026-12-08T06:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0134% sotto pavimento 0.10% (675.00 pip su US30) |
| 487 | US30 · M5 · choch_mss · 2026-12-08T06:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0955% sotto pavimento 0.10% (4827.00 pip su US30) |
| 488 | US500 · M5 · premium_discount · 2026-12-08T06:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0093% sotto pavimento 0.10% (67.29 pip su US500) |
| 489 | US500 · M15 · choch_mss · 2026-12-08T06:45:00Z | **SCARTATO** | 7252.1 → 7252.8 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.015236 con rischio obiettivo 22.75 EUR; nessun ordine inviato |
| 490 | US500 · M5 · choch_mss · 2026-12-08T06:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0754% sotto pavimento 0.10% (547.00 pip su US500) |
| 491 | XAUUSD · M5 · premium_discount · 2026-12-08T06:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 492 | US500 · M30 · sweep_liquidita · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0183% sotto pavimento 0.10% (133.00 pip su US500) |
| 493 | XAUUSD · M5 · premium_discount · 2026-12-08T06:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 494 | US30 · M5 · premium_discount · 2026-12-08T06:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0052% sotto pavimento 0.10% (265.00 pip su US30) |
| 495 | US30 · M5 · choch_mss · 2026-12-08T06:55:00Z | **SCARTATO** | 50545 → 50545.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003942 con rischio obiettivo 22.74 EUR; nessun ordine inviato |
| 496 | US30 · M5 · rejection_wick · 2026-12-08T06:55:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 497 | US500 · M5 · rejection_wick · 2026-12-08T06:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0171% sotto pavimento 0.10% (124.00 pip su US500) |
| 498 | US500 · M5 · premium_discount · 2026-12-08T06:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0159% sotto pavimento 0.10% (115.29 pip su US500) |
| 499 | XAUUSD · M5 · rejection_wick · 2026-12-08T06:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 500 | XAUUSD · M15 · choch_mss · 2026-12-08T06:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 501 | XAUUSD · M5 · choch_mss · 2026-12-08T06:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 502 | US500 · M5 · choch_mss · 2026-12-08T06:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0822% sotto pavimento 0.10% (596.00 pip su US500) |
| 503 | US500 · M5 · sweep_liquidita · 2026-12-08T06:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0230% sotto pavimento 0.10% (167.00 pip su US500) |
| 504 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T06:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06:48:26Z (ticket 153024936890): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 505 | US30 · M5 · sweep_liquidita · 2026-12-08T06:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0353% sotto pavimento 0.10% (1784.00 pip su US30) |
| 506 | XAUUSD · M15 · premium_discount · 2026-12-08T07:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06:48:26Z (ticket 153024936890): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 507 | US30 · M15 · premium_discount · 2026-12-08T07:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0386% sotto pavimento 0.10% (1950.71 pip su US30) |
| 508 | US500 · M15 · premium_discount · 2026-12-08T07:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0254% sotto pavimento 0.10% (184.57 pip su US500) |
| 509 | US30 · M5 · premium_discount · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0160% sotto pavimento 0.10% (806.43 pip su US30) |
| 510 | US500 · M15 · premium_discount · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0271% sotto pavimento 0.10% (196.29 pip su US500) |
| 511 | US500 · M15 · rejection_wick · 2026-12-08T07:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0171% sotto pavimento 0.10% (124.00 pip su US500) |
| 512 | US30 · M15 · rejection_wick · 2026-12-08T07:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0159% sotto pavimento 0.10% (804.00 pip su US30) |
| 513 | US500 · M5 · premium_discount · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0137% sotto pavimento 0.10% (99.00 pip su US500) |
| 514 | US500 · M5 · equal_lows · 2026-12-08T07:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0273% sotto pavimento 0.10% (197.86 pip su US500) |
| 515 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T07:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06:48:26Z (ticket 153024936890): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 516 | XAUUSD · M15 · choch_mss · 2026-12-08T07:00:00Z | **SCARTATO** | 3789.46 → 3789.23 | 0.01% | — | — | sizing sotto lotto minimo (0.01): lotti grezzi 0.009272 con rischio obiettivo 22.67 EUR; nessun ordine inviato |
| 517 | USDJPY · M15 · choch_mss · 2026-12-08T07:00:00Z | **INVIATO** | 160.41 → 160.416 | 0.00% | 0.1400 | 21.80 | filtri superati: RR 2.00, distanza stop 25.2 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1400 per 21.80 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 518 | XAUUSD · M5 · premium_discount · 2026-12-08T07:05:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06:48:26Z (ticket 153024936890): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 519 | US30 · M5 · rejection_wick · 2026-12-08T07:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0154% sotto pavimento 0.10% (777.00 pip su US30) |
| 520 | US500 · M5 · rejection_wick · 2026-12-08T07:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0148% sotto pavimento 0.10% (107.00 pip su US500) |
| 521 | XAUUSD · M5 · rejection_wick · 2026-12-08T07:05:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06:48:26Z (ticket 153024936890): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 522 | US30 · M5 · premium_discount · 2026-12-08T07:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0217% sotto pavimento 0.10% (1095.71 pip su US30) |
| 523 | XAUUSD · M15 · rejection_wick · 2026-12-08T07:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06:48:26Z (ticket 153024936890): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 524 | US30 · M15 · sweep_liquidita · 2026-12-08T06:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0253% sotto pavimento 0.10% (1280.00 pip su US30) |
| 525 | US500 · M5 · premium_discount · 2026-12-08T07:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0167% sotto pavimento 0.10% (121.00 pip su US500) |
| 526 | US30 · M5 · sweep_liquidita · 2026-12-08T07:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0160% sotto pavimento 0.10% (807.00 pip su US30) |
| 527 | US500 · M5 · sweep_liquidita · 2026-12-08T07:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0196% sotto pavimento 0.10% (142.00 pip su US500) |
| 528 | US30 · M5 · premium_discount · 2026-12-08T07:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0136% sotto pavimento 0.10% (686.43 pip su US30) |
| 529 | US500 · M5 · displacement · 2026-12-08T07:10:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 530 | US500 · M5 · premium_discount · 2026-12-08T07:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0108% sotto pavimento 0.10% (78.29 pip su US500) |
| 531 | US500 · M5 · order_block · 2026-12-08T07:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0068% sotto pavimento 0.10% (49.29 pip su US500) |
| 532 | XAUUSD · M5 · rejection_wick · 2026-12-08T07:10:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06:48:26Z (ticket 153024936890): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 533 | US30 · M5 · sweep_liquidita · 2026-12-08T07:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0157% sotto pavimento 0.10% (795.00 pip su US30) |
| 534 | US30 · M5 · rejection_wick · 2026-12-08T07:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0157% sotto pavimento 0.10% (795.00 pip su US30) |
| 535 | US500 · M5 · sweep_liquidita · 2026-12-08T07:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0192% sotto pavimento 0.10% (139.00 pip su US500) |
| 536 | US30 · M5 · choch_mss · 2026-12-08T07:10:00Z | **SCARTATO** | 50497.5 → 50496.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003703 con rischio obiettivo 22.63 EUR; nessun ordine inviato |
| 537 | US30 · M15 · displacement · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 538 | US30 · M15 · premium_discount · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0354% sotto pavimento 0.10% (1788.57 pip su US30) |
| 539 | US500 · M5 · displacement · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 540 | US500 · M15 · rejection_wick · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0182% sotto pavimento 0.10% (132.00 pip su US500) |
| 541 | US30 · M15 · rejection_wick · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0177% sotto pavimento 0.10% (892.00 pip su US30) |
| 542 | US500 · M5 · premium_discount · 2026-12-08T06:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0121% sotto pavimento 0.10% (87.71 pip su US500) |
| 543 | US500 · M5 · order_block · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0108% sotto pavimento 0.10% (78.57 pip su US500) |
| 544 | US500 · M5 · premium_discount · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0164% sotto pavimento 0.10% (119.14 pip su US500) |
| 545 | US500 · M5 · choch_mss · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0869% sotto pavimento 0.10% (630.00 pip su US500) |
| 546 | XAUUSD · M15 · rejection_wick · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0763% sotto pavimento 0.10% (289.00 pip su XAUUSD) |
| 547 | US500 · M5 · sweep_liquidita · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0179% sotto pavimento 0.10% (130.00 pip su US500) |
| 548 | US30 · M5 · choch_mss · 2026-12-08T07:15:00Z | **SCARTATO** | 50492.5 → 50491.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003431 con rischio obiettivo 22.64 EUR; nessun ordine inviato |
| 549 | US30 · M5 · sweep_liquidita · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0198% sotto pavimento 0.10% (1002.00 pip su US30) |
| 550 | XAUUSD · M15 · premium_discount · 2026-12-08T07:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T06:48:26Z (ticket 153024936890): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della mis |
| 551 | US500 · M5 · rejection_wick · 2026-12-08T07:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0121% sotto pavimento 0.10% (88.00 pip su US500) |
| 552 | US500 · M5 · displacement · 2026-12-08T07:20:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 553 | US500 · M5 · order_block · 2026-12-08T07:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0109% sotto pavimento 0.10% (79.14 pip su US500) |
| 554 | US30 · M5 · rejection_wick · 2026-12-08T07:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0189% sotto pavimento 0.10% (954.00 pip su US30) |
| 555 | US30 · M5 · premium_discount · 2026-12-08T07:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0279% sotto pavimento 0.10% (1407.14 pip su US30) |
| 556 | US500 · M5 · premium_discount · 2026-12-08T07:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0222% sotto pavimento 0.10% (160.86 pip su US500) |
| 557 | US30 · M5 · choch_mss · 2026-12-08T07:20:00Z | **SCARTATO** | 50489.5 → 50489.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003319 con rischio obiettivo 22.64 EUR; nessun ordine inviato |
| 558 | XAUUSD · M5 · rejection_wick · 2026-12-08T07:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0797% sotto pavimento 0.10% (302.00 pip su XAUUSD) |
| 559 | US30 · M5 · sweep_liquidita · 2026-12-08T07:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0213% sotto pavimento 0.10% (1078.00 pip su US30) |
| 560 | US30 · M5 · premium_discount · 2026-12-08T07:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0301% sotto pavimento 0.10% (1522.14 pip su US30) |
| 561 | XAUUSD · M5 · premium_discount · 2026-12-08T07:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0405% sotto pavimento 0.10% (153.19 pip su XAUUSD) |
| 562 | USDJPY · M15 · choch_mss · 2026-12-08T07:15:00Z | **INVIATO** | 160.385 → 160.386 | 0.00% | 0.1200 | 20.96 | filtri superati: RR 2.00, distanza stop 27.7 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1200 per 20.96 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 563 | XAUUSD · M5 · premium_discount · 2026-12-08T07:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0242% sotto pavimento 0.10% (91.37 pip su XAUUSD) |
| 564 | US30 · M15 · displacement · 2026-12-08T07:30:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 565 | US500 · M30 · premium_discount · 2026-12-08T07:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0418% sotto pavimento 0.10% (303.00 pip su US500) |
| 566 | XAUUSD · H1 · premium_discount · 2026-12-08T07:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia premium_discount/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 567 | US500 · H1 · premium_discount · 2026-12-08T07:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0487% sotto pavimento 0.10% (353.00 pip su US500) |
| 568 | XAUUSD · M15 · rejection_wick · 2026-12-08T07:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0674% sotto pavimento 0.10% (255.00 pip su XAUUSD) |
| 569 | US30 · M15 · rejection_wick · 2026-12-08T07:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0209% sotto pavimento 0.10% (1058.00 pip su US30) |
| 570 | US500 · M15 · rejection_wick · 2026-12-08T07:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0250% sotto pavimento 0.10% (181.00 pip su US500) |
| 571 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T07:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0608% sotto pavimento 0.10% (230.00 pip su XAUUSD) |
| 572 | XAUUSD · M30 · sweep_liquidita · 2026-12-08T07:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia sweep_liquidita/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 573 | US30 · M15 · premium_discount · 2026-12-08T07:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0340% sotto pavimento 0.10% (1718.57 pip su US30) |
| 574 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T07:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia sweep_liquidita/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 575 | US30 · M5 · premium_discount · 2026-12-08T07:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0184% sotto pavimento 0.10% (927.86 pip su US30) |
| 576 | XAUUSD · M5 · premium_discount · 2026-12-08T07:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0571% sotto pavimento 0.10% (216.14 pip su XAUUSD) |
| 577 | XAUUSD · M5 · choch_mss · 2026-12-08T07:35:00Z | **INVIATO** | 3781.13 → 3780.95 | 0.00% | 0.0200 | 20.94 | filtri superati: RR 2.00, distanza stop 1029.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0200 per 20.94 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 578 | US500 · M5 · premium_discount · 2026-12-08T07:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0182% sotto pavimento 0.10% (131.71 pip su US500) |
| 579 | US30 · M5 · rejection_wick · 2026-12-08T07:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0205% sotto pavimento 0.10% (1036.00 pip su US30) |
| 580 | XAGUSD · M15 · choch_mss · 2026-12-08T07:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 581 | XAGUSD · M5 · choch_mss · 2026-12-08T07:35:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 582 | XAUUSD · M5 · premium_discount · 2026-12-08T07:40:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 583 | US30 · M5 · premium_discount · 2026-12-08T07:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0114% sotto pavimento 0.10% (575.71 pip su US30) |
| 584 | US30 · M5 · sweep_liquidita · 2026-12-08T07:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0145% sotto pavimento 0.10% (730.00 pip su US30) |
| 585 | US30 · M5 · rejection_wick · 2026-12-08T07:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0145% sotto pavimento 0.10% (730.00 pip su US30) |
| 586 | US500 · M5 · rejection_wick · 2026-12-08T07:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0168% sotto pavimento 0.10% (122.00 pip su US500) |
| 587 | XAUUSD · M5 · choch_mss · 2026-12-08T07:40:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 588 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T07:40:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 589 | XAUUSD · M5 · rejection_wick · 2026-12-08T07:40:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 590 | XAGUSD · M5 · choch_mss · 2026-12-08T07:40:00Z | **INVIATO** | 45.697 → 45.685 | 0.03% | 0.0100 | 13.25 | filtri superati: RR 2.00, distanza stop 27.6 pip, confidenza 73/100 (soglia 70), scarto 0.03%, lotti 0.0100 per 13.25 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 591 | XAUUSD · M15 · premium_discount · 2026-12-08T07:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 592 | US30 · M15 · displacement · 2026-12-08T07:45:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 593 | US30 · M15 · premium_discount · 2026-12-08T07:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0263% sotto pavimento 0.10% (1327.14 pip su US30) |
| 594 | XAGUSD · M15 · choch_mss · 2026-12-08T07:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 595 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T07:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 596 | US500 · M15 · rejection_wick · 2026-12-08T07:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0272% sotto pavimento 0.10% (197.00 pip su US500) |
| 597 | US500 · M15 · premium_discount · 2026-12-08T07:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0283% sotto pavimento 0.10% (205.29 pip su US500) |
| 598 | US500 · M5 · premium_discount · 2026-12-08T07:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0143% sotto pavimento 0.10% (104.00 pip su US500) |
| 599 | US30 · H1 · premium_discount · 2026-12-08T07:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0832% sotto pavimento 0.10% (4203.00 pip su US30) |
| 600 | US500 · H1 · rejection_wick · 2026-12-08T07:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0694% sotto pavimento 0.10% (503.00 pip su US500) |
| 601 | XAUUSD · M5 · premium_discount · 2026-12-08T07:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 602 | US30 · M5 · premium_discount · 2026-12-08T07:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0130% sotto pavimento 0.10% (656.43 pip su US30) |
| 603 | XAUUSD · M15 · rejection_wick · 2026-12-08T07:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 604 | XAUUSD · M5 · choch_mss · 2026-12-08T07:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 605 | XAUUSD · M5 · premium_discount · 2026-12-08T07:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 606 | US30 · M5 · premium_discount · 2026-12-08T07:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0076% sotto pavimento 0.10% (385.00 pip su US30) |
| 607 | US500 · M5 · premium_discount · 2026-12-08T07:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0145% sotto pavimento 0.10% (105.00 pip su US500) |
| 608 | US30 · M5 · sweep_liquidita · 2026-12-08T07:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0217% sotto pavimento 0.10% (1094.00 pip su US30) |
| 609 | US30 · M15 · rejection_wick · 2026-12-08T07:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0626% sotto pavimento 0.10% (3163.00 pip su US30) |
| 610 | XAUUSD · M5 · premium_discount · 2026-12-08T07:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 611 | XAUUSD · M5 · rejection_wick · 2026-12-08T07:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 612 | US30 · M5 · rejection_wick · 2026-12-08T07:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0181% sotto pavimento 0.10% (915.00 pip su US30) |
| 613 | XAUUSD · M5 · choch_mss · 2026-12-08T07:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 614 | XAGUSD · M5 · choch_mss · 2026-12-08T07:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 615 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T07:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 616 | US500 · M5 · premium_discount · 2026-12-08T07:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0150% sotto pavimento 0.10% (108.86 pip su US500) |
| 617 | US30 · M5 · premium_discount · 2026-12-08T07:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0145% sotto pavimento 0.10% (730.71 pip su US30) |
| 618 | XAUUSD · M5 · premium_discount · 2026-12-08T08:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 619 | US30 · M15 · premium_discount · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0188% sotto pavimento 0.10% (950.71 pip su US30) |
| 620 | US500 · M30 · premium_discount · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0252% sotto pavimento 0.10% (183.00 pip su US500) |
| 621 | XAUUSD · M15 · premium_discount · 2026-12-08T07:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 622 | US500 · M5 · sweep_liquidita · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0258% sotto pavimento 0.10% (187.00 pip su US500) |
| 623 | XAUUSD · M15 · rejection_wick · 2026-12-08T08:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 624 | US500 · M15 · rejection_wick · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0498% sotto pavimento 0.10% (361.00 pip su US500) |
| 625 | US500 · M15 · premium_discount · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0186% sotto pavimento 0.10% (135.00 pip su US500) |
| 626 | US30 · M15 · rejection_wick · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0560% sotto pavimento 0.10% (2827.00 pip su US30) |
| 627 | US30 · M5 · premium_discount · 2026-12-08T08:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0133% sotto pavimento 0.10% (670.71 pip su US30) |
| 628 | US500 · M5 · premium_discount · 2026-12-08T08:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0154% sotto pavimento 0.10% (111.43 pip su US500) |
| 629 | US30 · M5 · choch_mss · 2026-12-08T08:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0768% sotto pavimento 0.10% (3878.00 pip su US30) |
| 630 | US500 · M5 · choch_mss · 2026-12-08T08:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0983% sotto pavimento 0.10% (712.00 pip su US500) |
| 631 | US30 · M15 · choch_mss · 2026-12-08T08:00:00Z | **SCARTATO** | 50469.5 → 50468 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002444 con rischio obiettivo 22.49 EUR; nessun ordine inviato |
| 632 | XAGUSD · M15 · choch_mss · 2026-12-08T08:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 633 | XAGUSD · M5 · choch_mss · 2026-12-08T08:05:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 634 | US30 · M15 · sweep_liquidita · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0685% sotto pavimento 0.10% (3460.00 pip su US30) |
| 635 | US30 · M5 · sweep_liquidita · 2026-12-08T08:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0655% sotto pavimento 0.10% (3305.00 pip su US30) |
| 636 | US500 · M15 · sweep_liquidita · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0717% sotto pavimento 0.10% (520.00 pip su US500) |
| 637 | US500 · M5 · sweep_liquidita · 2026-12-08T08:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0684% sotto pavimento 0.10% (496.00 pip su US500) |
| 638 | US30 · M5 · rejection_wick · 2026-12-08T08:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0675% sotto pavimento 0.10% (3409.00 pip su US30) |
| 639 | US500 · M5 · rejection_wick · 2026-12-08T08:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0753% sotto pavimento 0.10% (546.00 pip su US500) |
| 640 | US30 · M5 · rejection_wick · 2026-12-08T08:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0128% sotto pavimento 0.10% (645.00 pip su US30) |
| 641 | XAUUSD · M5 · rejection_wick · 2026-12-08T08:10:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 642 | XAGUSD · M5 · choch_mss · 2026-12-08T08:10:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 643 | US500 · M5 · rejection_wick · 2026-12-08T08:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0310% sotto pavimento 0.10% (225.00 pip su US500) |
| 644 | US30 · M5 · premium_discount · 2026-12-08T08:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0222% sotto pavimento 0.10% (1121.43 pip su US30) |
| 645 | US500 · M5 · premium_discount · 2026-12-08T08:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0301% sotto pavimento 0.10% (218.57 pip su US500) |
| 646 | XAUUSD · M15 · rejection_wick · 2026-12-08T08:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 647 | US500 · M15 · rejection_wick · 2026-12-08T08:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0252% sotto pavimento 0.10% (183.00 pip su US500) |
| 648 | US30 · M5 · premium_discount · 2026-12-08T08:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0240% sotto pavimento 0.10% (1212.14 pip su US30) |
| 649 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T07:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 650 | US30 · M5 · sweep_liquidita · 2026-12-08T08:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0242% sotto pavimento 0.10% (1221.00 pip su US30) |
| 651 | XAUUSD · M5 · premium_discount · 2026-12-08T08:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 652 | US30 · H1 · premium_discount · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0713% sotto pavimento 0.10% (3603.00 pip su US30) |
| 653 | US30 · M5 · choch_mss · 2026-12-08T08:15:00Z | **SCARTATO** | 50518.5 → 50518 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003807 con rischio obiettivo 22.55 EUR; nessun ordine inviato |
| 654 | US500 · M5 · premium_discount · 2026-12-08T08:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0299% sotto pavimento 0.10% (216.86 pip su US500) |
| 655 | US30 · M5 · premium_discount · 2026-12-08T08:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0159% sotto pavimento 0.10% (805.00 pip su US30) |
| 656 | XAUUSD · M5 · rejection_wick · 2026-12-08T08:20:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 657 | US30 · M5 · choch_mss · 2026-12-08T08:20:00Z | **SCARTATO** | 50525 → 50521.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003604 con rischio obiettivo 22.55 EUR; nessun ordine inviato |
| 658 | US30 · M5 · rejection_wick · 2026-12-08T08:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0199% sotto pavimento 0.10% (1006.00 pip su US30) |
| 659 | US500 · M5 · rejection_wick · 2026-12-08T08:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0185% sotto pavimento 0.10% (134.00 pip su US500) |
| 660 | XAUUSD · M5 · premium_discount · 2026-12-08T08:20:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 661 | US30 · M5 · sweep_liquidita · 2026-12-08T08:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0259% sotto pavimento 0.10% (1310.00 pip su US30) |
| 662 | US500 · M5 · premium_discount · 2026-12-08T08:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0302% sotto pavimento 0.10% (219.00 pip su US500) |
| 663 | US30 · M5 · premium_discount · 2026-12-08T08:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0190% sotto pavimento 0.10% (960.71 pip su US30) |
| 664 | XAUUSD · M5 · rejection_wick · 2026-12-08T08:25:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 665 | US500 · M5 · rejection_wick · 2026-12-08T08:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0539% sotto pavimento 0.10% (391.00 pip su US500) |
| 666 | US500 · M5 · premium_discount · 2026-12-08T08:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0277% sotto pavimento 0.10% (201.14 pip su US500) |
| 667 | US30 · M5 · rejection_wick · 2026-12-08T08:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0442% sotto pavimento 0.10% (2235.00 pip su US30) |
| 668 | US30 · M30 · premium_discount · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0347% sotto pavimento 0.10% (1753.00 pip su US30) |
| 669 | US500 · M5 · premium_discount · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0148% sotto pavimento 0.10% (107.14 pip su US500) |
| 670 | XAUUSD · M15 · rejection_wick · 2026-12-08T08:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 671 | US500 · H1 · premium_discount · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0597% sotto pavimento 0.10% (433.00 pip su US500) |
| 672 | US30 · M5 · premium_discount · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0359% sotto pavimento 0.10% (1815.71 pip su US30) |
| 673 | US500 · M15 · rejection_wick · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0392% sotto pavimento 0.10% (284.00 pip su US500) |
| 674 | XAUUSD · H1 · rejection_wick · 2026-12-08T08:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 675 | US500 · H1 · rejection_wick · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0970% sotto pavimento 0.10% (703.00 pip su US500) |
| 676 | XAUUSD · M5 · premium_discount · 2026-12-08T08:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 677 | XAGUSD · H1 · rejection_wick · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 678 | XAGUSD · M5 · choch_mss · 2026-12-08T08:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAGUSD, aperte=10) |
| 679 | US30 · M15 · rejection_wick · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0387% sotto pavimento 0.10% (1954.00 pip su US30) |
| 680 | US500 · M15 · premium_discount · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0297% sotto pavimento 0.10% (215.57 pip su US500) |
| 681 | US30 · M5 · choch_mss · 2026-12-08T08:30:00Z | **SCARTATO** | 50541.5 → 50540.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002744 con rischio obiettivo 22.47 EUR; nessun ordine inviato |
| 682 | US30 · M5 · sweep_liquidita · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0325% sotto pavimento 0.10% (1641.00 pip su US30) |
| 683 | US30 · M5 · premium_discount · 2026-12-08T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0262% sotto pavimento 0.10% (1322.86 pip su US30) |
| 684 | US500 · M5 · premium_discount · 2026-12-08T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0289% sotto pavimento 0.10% (209.29 pip su US500) |
| 685 | US30 · M5 · choch_mss · 2026-12-08T08:35:00Z | **SCARTATO** | 50546 → 50542 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002695 con rischio obiettivo 22.46 EUR; nessun ordine inviato |
| 686 | US500 · M5 · sweep_liquidita · 2026-12-08T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0279% sotto pavimento 0.10% (202.00 pip su US500) |
| 687 | US30 · M5 · sweep_liquidita · 2026-12-08T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0195% sotto pavimento 0.10% (985.00 pip su US30) |
| 688 | XAUUSD · M5 · rejection_wick · 2026-12-08T08:35:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 689 | US500 · M5 · choch_mss · 2026-12-08T08:35:00Z | **SCARTATO** | 7253.3 → 7253.3 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.021984 con rischio obiettivo 22.47 EUR; nessun ordine inviato |
| 690 | US30 · M5 · rejection_wick · 2026-12-08T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0394% sotto pavimento 0.10% (1991.00 pip su US30) |
| 691 | US500 · M5 · rejection_wick · 2026-12-08T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0403% sotto pavimento 0.10% (292.00 pip su US500) |
| 692 | XAUUSD · M5 · rejection_wick · 2026-12-08T08:40:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 693 | US30 · M5 · rejection_wick · 2026-12-08T08:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0185% sotto pavimento 0.10% (937.00 pip su US30) |
| 694 | US500 · M5 · rejection_wick · 2026-12-08T08:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0193% sotto pavimento 0.10% (140.00 pip su US500) |
| 695 | US30 · M15 · rejection_wick · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0184% sotto pavimento 0.10% (927.00 pip su US30) |
| 696 | US500 · M15 · equal_highs · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0529% sotto pavimento 0.10% (383.86 pip su US500) |
| 697 | US30 · M15 · premium_discount · 2026-12-08T08:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0442% sotto pavimento 0.10% (2232.86 pip su US30) |
| 698 | XAUUSD · M15 · rejection_wick · 2026-12-08T08:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 699 | US500 · M15 · premium_discount · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0352% sotto pavimento 0.10% (255.57 pip su US500) |
| 700 | XAUUSD · M5 · premium_discount · 2026-12-08T08:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 701 | US500 · M15 · choch_mss · 2026-12-08T08:45:00Z | **SCARTATO** | 7254.1 → 7254.1 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.020130 con rischio obiettivo 22.50 EUR; nessun ordine inviato |
| 702 | US500 · M30 · sweep_liquidita · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0142% sotto pavimento 0.10% (103.00 pip su US500) |
| 703 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T08:45:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 704 | US30 · M15 · premium_discount · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0427% sotto pavimento 0.10% (2155.71 pip su US30) |
| 705 | US500 · M15 · premium_discount · 2026-12-08T08:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0329% sotto pavimento 0.10% (238.71 pip su US500) |
| 706 | EURUSD · M15 · choch_mss · 2026-12-08T08:45:00Z | **INVIATO** | 1.08549 → 1.08554 | 0.00% | 0.0900 | 20.37 | filtri superati: RR 2.00, distanza stop 25.1 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0900 per 20.37 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 707 | US30 · H1 · premium_discount · 2026-12-08T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0604% sotto pavimento 0.10% (3053.00 pip su US30) |
| 708 | US500 · M15 · sweep_liquidita · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0426% sotto pavimento 0.10% (309.00 pip su US500) |
| 709 | XAUUSD · M5 · premium_discount · 2026-12-08T08:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 710 | US30 · M5 · premium_discount · 2026-12-08T08:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0204% sotto pavimento 0.10% (1030.00 pip su US30) |
| 711 | US500 · M5 · premium_discount · 2026-12-08T08:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0131% sotto pavimento 0.10% (95.00 pip su US500) |
| 712 | US30 · M5 · rejection_wick · 2026-12-08T08:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0413% sotto pavimento 0.10% (2085.00 pip su US30) |
| 713 | US500 · M5 · rejection_wick · 2026-12-08T08:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0379% sotto pavimento 0.10% (275.00 pip su US500) |
| 714 | XAUUSD · M5 · rejection_wick · 2026-12-08T08:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 715 | XAUUSD · M5 · choch_mss · 2026-12-08T08:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 716 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T08:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 717 | XAUUSD · M30 · premium_discount · 2026-12-08T08:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 718 | US30 · M5 · premium_discount · 2026-12-08T08:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0172% sotto pavimento 0.10% (867.86 pip su US30) |
| 719 | US500 · M5 · equal_highs · 2026-12-08T08:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0128% sotto pavimento 0.10% (93.00 pip su US500) |
| 720 | XAUUSD · M5 · premium_discount · 2026-12-08T08:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 721 | US500 · M5 · premium_discount · 2026-12-08T08:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0237% sotto pavimento 0.10% (171.57 pip su US500) |
| 722 | XAUUSD · M15 · choch_mss · 2026-12-08T08:45:00Z | **INVIATO** | 3772.88 → 3772.95 | 0.00% | 0.0100 | 19.19 | filtri superati: RR 2.00, distanza stop 1926.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 19.19 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 723 | XAUUSD · M5 · choch_mss · 2026-12-08T08:55:00Z | **INVIATO** | 3772.88 → 3772.95 | 0.00% | 0.0100 | 12.24 | filtri superati: RR 2.00, distanza stop 1231.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 12.24 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 724 | US30 · M5 · choch_mss · 2026-12-08T08:55:00Z | **SCARTATO** | 50547.5 → 50545 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003656 con rischio obiettivo 22.57 EUR; nessun ordine inviato |
| 725 | US500 · M5 · choch_mss · 2026-12-08T08:55:00Z | **SCARTATO** | 7255.3 → 7254.9 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.028109 con rischio obiettivo 22.57 EUR; nessun ordine inviato |
| 726 | XAUUSD · M5 · rejection_wick · 2026-12-08T08:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 727 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T08:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 728 | US30 · M15 · choch_mss · 2026-12-08T08:45:00Z | **SCARTATO** | 50558 → 50553.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002321 con rischio obiettivo 22.51 EUR; nessun ordine inviato |
| 729 | USDJPY · M15 · choch_mss · 2026-12-08T08:45:00Z | **INVIATO** | 160.581 → 160.585 | 0.00% | 0.1300 | 20.98 | filtri superati: RR 2.00, distanza stop 25.1 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1300 per 20.98 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 730 | US30 · M15 · sweep_liquidita · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0455% sotto pavimento 0.10% (2300.00 pip su US30) |
| 731 | US30 · M15 · premium_discount · 2026-12-07T23:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0310% sotto pavimento 0.10% (1562.29 pip su US30) |
| 732 | US30 · M5 · choch_mss · 2026-12-07T23:00:00Z | **SCARTATO** |  | — | — | — | confidenza 68/100 sotto la soglia 70 |
| 733 | US500 · M15 · choch_mss · 2026-12-07T23:00:00Z | **SCARTATO** | 7230.8 → 7256.1 | 0.35% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003931 con rischio obiettivo 22.55 EUR; nessun ordine inviato |
| 734 | US500 · H1 · premium_discount · 2026-12-07T23:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0267% sotto pavimento 0.10% (193.00 pip su US500) |
| 735 | US30 · M5 · sweep_liquidita · 2026-12-08T08:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0513% sotto pavimento 0.10% (2595.00 pip su US30) |
| 736 | XAUUSD · M30 · premium_discount · 2026-12-08T09:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 737 | US30 · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0158% sotto pavimento 0.10% (798.57 pip su US30) |
| 738 | US500 · M15 · displacement · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 739 | US500 · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0302% sotto pavimento 0.10% (219.29 pip su US500) |
| 740 | US30 · M15 · choch_mss · 2026-12-08T09:00:00Z | **SCARTATO** | 50567.5 → 50571.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.001956 con rischio obiettivo 22.51 EUR; nessun ordine inviato |
| 741 | US500 · M15 · choch_mss · 2026-12-08T09:00:00Z | **SCARTATO** | 7260.1 → 7259.4 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.013615 con rischio obiettivo 22.49 EUR; nessun ordine inviato |
| 742 | US30 · M30 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0278% sotto pavimento 0.10% (1403.00 pip su US30) |
| 743 | US500 · M30 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0307% sotto pavimento 0.10% (223.00 pip su US500) |
| 744 | US30 · M15 · premium_discount · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0396% sotto pavimento 0.10% (1998.57 pip su US30) |
| 745 | XAUUSD · M15 · rejection_wick · 2026-12-08T09:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10) |
| 746 | US30 · M30 · premium_discount · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0377% sotto pavimento 0.10% (1903.00 pip su US30) |
| 747 | USDJPY · M15 · choch_mss · 2026-12-08T09:00:00Z | **INVIATO** | 160.6 → 160.594 | 0.00% | 0.1300 | 21.72 | filtri superati: RR 2.00, distanza stop 27.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1300 per 21.72 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 748 | US500 · M30 · sweep_liquidita · 2026-11-13T21:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 749 | US30 · M15 · rejection_wick · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 750 | US30 · M30 · sweep_liquidita · 2026-12-08T08:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 751 | XAUUSD · M5 · rejection_wick · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 752 | US500 · M5 · premium_discount · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 753 | US30 · M5 · rejection_wick · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 754 | EURUSD · M15 · choch_mss · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 755 | XAUUSD · M5 · premium_discount · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 756 | US500 · M5 · rejection_wick · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 757 | US30 · M5 · premium_discount · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 758 | US500 · M5 · choch_mss · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 759 | US500 · M5 · sweep_liquidita · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 760 | US30 · M5 · choch_mss · 2026-12-08T09:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 761 | US30 · M5 · premium_discount · 2026-12-08T09:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 762 | US500 · M5 · premium_discount · 2026-12-08T09:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 763 | XAUUSD · M5 · premium_discount · 2026-12-08T09:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 764 | US30 · M5 · rejection_wick · 2026-12-08T09:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 765 | US500 · M5 · rejection_wick · 2026-12-08T09:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 766 | US30 · M5 · choch_mss · 2026-12-08T09:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 767 | US30 · M5 · sweep_liquidita · 2026-12-08T09:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 768 | XAUUSD · M15 · choch_mss · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 769 | XAUUSD · M5 · choch_mss · 2026-12-08T09:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 770 | XAUUSD · M15 · premium_discount · 2026-12-08T09:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 771 | US30 · M15 · premium_discount · 2026-12-08T09:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 772 | US500 · M15 · premium_discount · 2026-12-08T09:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 773 | US500 · M5 · premium_discount · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 774 | US30 · M15 · rejection_wick · 2026-12-08T09:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 775 | XAUUSD · M15 · premium_discount · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 776 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T08:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 777 | EURUSD · M15 · choch_mss · 2026-12-08T09:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 778 | US500 · M15 · rejection_wick · 2026-12-08T09:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 779 | XAUUSD · M5 · displacement · 2026-12-08T09:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 780 | XAUUSD · M5 · premium_discount · 2026-12-08T09:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 781 | US30 · M5 · rejection_wick · 2026-12-08T09:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 782 | XAUUSD · M5 · rejection_wick · 2026-12-08T09:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 783 | US500 · M5 · rejection_wick · 2026-12-08T09:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 784 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T09:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 785 | XAUUSD · M5 · rejection_wick · 2026-12-08T09:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 786 | XAUUSD · M5 · displacement · 2026-12-08T09:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 787 | XAUUSD · M5 · premium_discount · 2026-12-08T09:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 788 | US30 · M5 · premium_discount · 2026-12-08T09:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 789 | US30 · M5 · rejection_wick · 2026-12-08T09:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 790 | US500 · M5 · rejection_wick · 2026-12-08T09:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 791 | XAUUSD · M5 · displacement · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 792 | XAUUSD · M5 · premium_discount · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 793 | XAUUSD · M5 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 794 | XAUUSD · M15 · rejection_wick · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 795 | US30 · H1 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 796 | US500 · M30 · premium_discount · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 797 | US500 · M15 · rejection_wick · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 798 | US30 · M5 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 799 | US500 · M5 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 800 | US30 · M15 · rejection_wick · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 801 | US30 · M5 · premium_discount · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 802 | US500 · H1 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 803 | US500 · M5 · premium_discount · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 804 | XAUUSD · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 805 | US30 · M15 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 806 | US30 · M5 · premium_discount · 2026-12-08T09:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 807 | US500 · M5 · premium_discount · 2026-12-08T09:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 808 | XAUUSD · M5 · premium_discount · 2026-12-08T09:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 809 | US30 · H1 · rejection_wick · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 810 | US30 · M30 · premium_discount · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 811 | XAUUSD · M5 · choch_mss · 2026-12-08T09:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 812 | XAUUSD · M5 · rejection_wick · 2026-12-08T09:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 813 | XAGUSD · M5 · choch_mss · 2026-12-08T09:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 814 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T09:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 815 | US500 · M5 · rejection_wick · 2026-12-08T09:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 816 | US30 · M5 · premium_discount · 2026-12-08T09:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 817 | US500 · M5 · premium_discount · 2026-12-08T09:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 818 | XAUUSD · M5 · rejection_wick · 2026-12-08T09:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 819 | US30 · M5 · sweep_liquidita · 2026-12-08T09:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 820 | US30 · M5 · rejection_wick · 2026-12-08T09:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 821 | US500 · M5 · equal_lows · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 822 | US500 · M15 · rejection_wick · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 823 | US500 · M5 · premium_discount · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 824 | US30 · M5 · premium_discount · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 825 | XAUUSD · M15 · rejection_wick · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 826 | US500 · M5 · sweep_liquidita · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 827 | US30 · M15 · rejection_wick · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 828 | US500 · H1 · rejection_wick · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 829 | US30 · M5 · sweep_liquidita · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 830 | US500 · M5 · premium_discount · 2026-12-08T09:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 831 | US30 · M5 · rejection_wick · 2026-12-08T09:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 832 | US30 · M5 · premium_discount · 2026-12-08T09:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 833 | US30 · M5 · choch_mss · 2026-12-08T09:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 834 | US500 · M5 · choch_mss · 2026-12-08T09:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 835 | XAUUSD · M15 · premium_discount · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 836 | US30 · M5 · displacement · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 837 | US500 · M5 · choch_mss · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 838 | US500 · M5 · displacement · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 839 | US30 · M5 · sweep_liquidita · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 840 | US30 · M5 · premium_discount · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 841 | US500 · M5 · premium_discount · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 842 | US500 · M5 · sweep_liquidita · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 843 | XAUUSD · M5 · premium_discount · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 844 | US500 · M5 · rejection_wick · 2026-12-08T09:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 845 | US30 · M15 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 846 | US30 · M5 · displacement · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 847 | US500 · M15 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 848 | US500 · M5 · displacement · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 849 | XAUUSD · M15 · premium_discount · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 850 | US500 · M15 · rejection_wick · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 851 | US500 · M15 · premium_discount · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 852 | US30 · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 853 | US30 · M15 · rejection_wick · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 854 | US30 · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 855 | US30 · M30 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 856 | US500 · M15 · choch_mss · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 857 | US500 · M5 · choch_mss · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 858 | XAUUSD · M15 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 859 | XAUUSD · M5 · choch_mss · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 860 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 861 | XAUUSD · M5 · premium_discount · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 862 | US30 · M5 · displacement · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 863 | US30 · M5 · premium_discount · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 864 | US500 · M5 · choch_mss · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 865 | US500 · M5 · displacement · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 866 | US500 · M5 · premium_discount · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 867 | XAUUSD · M5 · rejection_wick · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 868 | US30 · M5 · choch_mss · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 869 | US500 · M30 · sweep_liquidita · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 870 | US30 · M15 · premium_discount · 2026-12-08T09:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 871 | US30 · M5 · sweep_liquidita · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 872 | US30 · M5 · rejection_wick · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 873 | US500 · M5 · rejection_wick · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 874 | US500 · M5 · sweep_liquidita · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 875 | XAUUSD · M5 · choch_mss · 2026-12-08T10:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 876 | XAUUSD · M5 · premium_discount · 2026-12-08T10:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 877 | XAUUSD · M5 · rejection_wick · 2026-12-08T10:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 878 | US30 · M5 · rejection_wick · 2026-12-08T10:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 879 | US500 · M5 · rejection_wick · 2026-12-08T10:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 880 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T10:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 881 | US500 · M5 · premium_discount · 2026-12-08T10:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 882 | XAUUSD · M5 · choch_mss · 2026-12-08T10:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 883 | US500 · M15 · premium_discount · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 884 | US30 · M15 · premium_discount · 2026-12-08T09:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 885 | XAGUSD · M5 · choch_mss · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 886 | US30 · M15 · rejection_wick · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 887 | XAUUSD · M5 · premium_discount · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 888 | US30 · M5 · premium_discount · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 889 | XAUUSD · M15 · rejection_wick · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 890 | XAUUSD · M15 · premium_discount · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 891 | US500 · M15 · rejection_wick · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 892 | US500 · M15 · premium_discount · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 893 | XAUUSD · M5 · rejection_wick · 2026-12-08T10:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 894 | US500 · M5 · premium_discount · 2026-12-08T10:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 895 | GBPUSD · M15 · choch_mss · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 896 | XAUUSD · M5 · premium_discount · 2026-12-08T10:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 897 | XAUUSD · M5 · choch_mss · 2026-12-08T10:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 898 | XAUUSD · M5 · premium_discount · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 899 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 900 | US500 · M5 · rejection_wick · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 901 | US30 · M15 · premium_discount · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 902 | US30 · M5 · premium_discount · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 903 | US500 · M5 · premium_discount · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 904 | US500 · M15 · choch_mss · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 905 | US500 · M5 · choch_mss · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 906 | US30 · M5 · choch_mss · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 907 | US500 · M5 · sweep_liquidita · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 908 | US30 · M5 · sweep_liquidita · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 909 | US500 · M15 · sweep_liquidita · 2026-12-08T10:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 910 | XAUUSD · M5 · rejection_wick · 2026-12-08T10:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 911 | XAUUSD · M30 · premium_discount · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 912 | XAUUSD · M5 · choch_mss · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 913 | US30 · M15 · rejection_wick · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 914 | US30 · M15 · premium_discount · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 915 | US500 · M15 · premium_discount · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 916 | US30 · M30 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 917 | US500 · M30 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 918 | XAUUSD · M15 · rejection_wick · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 919 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 920 | US30 · H1 · rejection_wick · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 921 | US500 · M15 · choch_mss · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 922 | US500 · H1 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 923 | XAUUSD · M5 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 924 | US500 · M15 · rejection_wick · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 925 | US500 · H1 · equal_lows · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 926 | US500 · H1 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 927 | US30 · M5 · choch_mss · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 928 | US500 · M30 · sweep_liquidita · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 929 | US500 · M15 · choch_mss · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 930 | US30 · M5 · premium_discount · 2026-12-08T10:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 931 | US500 · M5 · premium_discount · 2026-12-08T10:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 932 | US30 · M5 · rejection_wick · 2026-12-08T10:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 933 | US30 · M5 · choch_mss · 2026-12-08T10:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 934 | US500 · M5 · choch_mss · 2026-12-08T10:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 935 | US500 · M15 · sweep_liquidita · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 936 | US30 · H1 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 937 | US30 · M30 · sweep_liquidita · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 938 | US30 · M5 · sweep_liquidita · 2026-12-08T10:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 939 | US500 · M5 · rejection_wick · 2026-12-08T10:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 940 | US500 · M5 · sweep_liquidita · 2026-12-08T10:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 941 | US30 · M5 · premium_discount · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 942 | US500 · M5 · premium_discount · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 943 | XAUUSD · M5 · premium_discount · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 944 | XAUUSD · H1 · rejection_wick · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 945 | US30 · M5 · rejection_wick · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 946 | US500 · M5 · rejection_wick · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 947 | XAUUSD · M5 · choch_mss · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 948 | XAGUSD · M15 · choch_mss · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 949 | US500 · M5 · choch_mss · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 950 | US30 · M5 · choch_mss · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 951 | XAGUSD · M5 · choch_mss · 2026-12-08T10:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 952 | XAUUSD · M5 · choch_mss · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 953 | US30 · M5 · premium_discount · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 954 | US500 · M15 · premium_discount · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 955 | XAGUSD · M15 · choch_mss · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 956 | US30 · M15 · rejection_wick · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 957 | US500 · M15 · rejection_wick · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 958 | XAUUSD · H1 · premium_discount · 2026-12-08T10:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 959 | XAUUSD · M5 · premium_discount · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 960 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 961 | US30 · M5 · premium_discount · 2026-12-08T10:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 962 | US500 · M5 · premium_discount · 2026-12-08T10:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 963 | XAUUSD · M5 · premium_discount · 2026-12-08T10:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 964 | US30 · M5 · rejection_wick · 2026-12-08T10:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 965 | US30 · M15 · choch_mss · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 966 | US30 · M5 · choch_mss · 2026-12-08T10:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 967 | XAUUSD · M5 · rejection_wick · 2026-12-08T10:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 968 | US30 · M5 · sweep_liquidita · 2026-12-08T10:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 969 | XAUUSD · M15 · rejection_wick · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 970 | US30 · M15 · sweep_liquidita · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 971 | US30 · M5 · premium_discount · 2026-12-08T10:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 972 | XAUUSD · M5 · rejection_wick · 2026-12-08T10:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 973 | US30 · M5 · choch_mss · 2026-12-08T10:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 974 | US500 · M5 · premium_discount · 2026-12-08T10:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 975 | US500 · M15 · choch_mss · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 976 | US500 · M5 · choch_mss · 2026-12-08T10:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 977 | GBPUSD · M15 · choch_mss · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 978 | US500 · M5 · sweep_liquidita · 2026-12-08T10:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 979 | US500 · M15 · sweep_liquidita · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 980 | US30 · M15 · premium_discount · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 981 | US500 · M15 · rejection_wick · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 982 | US500 · M15 · premium_discount · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 983 | XAUUSD · M15 · premium_discount · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 984 | US500 · M5 · premium_discount · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 985 | XAUUSD · M15 · choch_mss · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 986 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 987 | XAUUSD · M30 · premium_discount · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 988 | XAUUSD · M15 · rejection_wick · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 989 | US30 · M15 · choch_mss · 2026-12-08T10:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 990 | US500 · M5 · premium_discount · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 991 | US30 · M5 · rejection_wick · 2026-12-08T11:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 992 | XAUUSD · M5 · rejection_wick · 2026-12-08T11:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 993 | GBPUSD · M15 · choch_mss · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 994 | US500 · M5 · premium_discount · 2026-12-08T11:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 995 | US30 · M5 · premium_discount · 2026-12-08T11:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 996 | XAUUSD · M5 · premium_discount · 2026-12-08T11:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 997 | XAUUSD · M5 · premium_discount · 2026-12-08T11:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 998 | US30 · M5 · premium_discount · 2026-12-08T11:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 999 | US500 · M5 · premium_discount · 2026-12-08T11:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1000 | US30 · M5 · rejection_wick · 2026-12-08T11:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1001 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T11:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1002 | XAUUSD · M15 · choch_mss · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1003 | XAUUSD · M5 · choch_mss · 2026-12-08T11:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1004 | XAUUSD · M5 · premium_discount · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1005 | US30 · M15 · premium_discount · 2026-12-08T10:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1006 | US30 · M5 · premium_discount · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1007 | US500 · M5 · premium_discount · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1008 | XAUUSD · M15 · rejection_wick · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1009 | US500 · M15 · rejection_wick · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1010 | US30 · M15 · rejection_wick · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1011 | US500 · M5 · choch_mss · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1012 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1013 | US500 · M5 · sweep_liquidita · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1014 | XAUUSD · M5 · premium_discount · 2026-12-08T11:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1015 | US30 · M5 · premium_discount · 2026-12-08T11:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1016 | US30 · M5 · rejection_wick · 2026-12-08T11:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1017 | XAUUSD · M5 · rejection_wick · 2026-12-08T11:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1018 | US500 · M5 · rejection_wick · 2026-12-08T11:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1019 | US500 · M5 · premium_discount · 2026-12-08T11:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1020 | US30 · M5 · equal_highs · 2026-12-08T11:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1021 | US500 · M5 · premium_discount · 2026-12-08T11:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1022 | US30 · M5 · premium_discount · 2026-12-08T11:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1023 | XAUUSD · M5 · rejection_wick · 2026-12-08T11:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1024 | US500 · M5 · choch_mss · 2026-12-08T11:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1025 | US30 · M5 · equal_highs · 2026-12-08T11:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1026 | XAUUSD · M30 · premium_discount · 2026-12-08T11:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1027 | US500 · M15 · rejection_wick · 2026-12-08T11:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1028 | US500 · M15 · premium_discount · 2026-12-08T11:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1029 | XAUUSD · M15 · premium_discount · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1030 | US30 · M15 · rejection_wick · 2026-12-08T11:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1031 | XAUUSD · M15 · rejection_wick · 2026-12-08T11:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1032 | US30 · M5 · premium_discount · 2026-12-08T11:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1033 | US30 · M5 · equal_highs · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1034 | US500 · M5 · equal_highs · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1035 | US500 · M5 · premium_discount · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1036 | US500 · M5 · rejection_wick · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1037 | XAUUSD · M5 · rejection_wick · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1038 | US30 · M5 · premium_discount · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1039 | US500 · M5 · choch_mss · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1040 | XAUUSD · M5 · premium_discount · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1041 | XAUUSD · H1 · rejection_wick · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1042 | US30 · M5 · choch_mss · 2026-12-08T11:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1043 | XAUUSD · M5 · premium_discount · 2026-12-08T11:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1044 | US30 · M5 · premium_discount · 2026-12-08T11:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1045 | US500 · M5 · premium_discount · 2026-12-08T11:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1046 | XAUUSD · H1 · premium_discount · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1047 | XAUUSD · M5 · rejection_wick · 2026-12-08T11:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1048 | US30 · M5 · rejection_wick · 2026-12-08T11:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1049 | US500 · M5 · choch_mss · 2026-12-08T11:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1050 | US500 · M5 · rejection_wick · 2026-12-08T11:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1051 | US500 · M5 · sweep_liquidita · 2026-12-08T11:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1052 | US30 · M5 · equal_highs · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1053 | US500 · M15 · premium_discount · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1054 | XAUUSD · M15 · premium_discount · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1055 | XAUUSD · M15 · rejection_wick · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1056 | US30 · M5 · premium_discount · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1057 | US30 · M5 · sweep_liquidita · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1058 | US30 · M15 · rejection_wick · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1059 | XAUUSD · M15 · premium_discount · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1060 | XAUUSD · H1 · premium_discount · 2026-12-08T11:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1061 | US500 · M15 · rejection_wick · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1062 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T11:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1063 | GBPUSD · M5 · choch_mss · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1064 | US30 · M5 · premium_discount · 2026-12-08T11:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1065 | US500 · M5 · premium_discount · 2026-12-08T11:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1066 | US500 · M5 · rejection_wick · 2026-12-08T11:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1067 | US30 · M5 · rejection_wick · 2026-12-08T11:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1068 | GBPUSD · M5 · choch_mss · 2026-12-08T11:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1069 | US30 · M5 · choch_mss · 2026-12-08T11:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1070 | XAUUSD · M5 · rejection_wick · 2026-12-08T11:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1071 | US30 · M5 · premium_discount · 2026-12-08T11:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1072 | XAUUSD · M5 · rejection_wick · 2026-12-08T11:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1073 | GBPUSD · M5 · choch_mss · 2026-12-08T11:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1074 | US30 · M5 · rejection_wick · 2026-12-08T11:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1075 | US500 · M5 · premium_discount · 2026-12-08T11:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1076 | US30 · M5 · choch_mss · 2026-12-08T11:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1077 | US500 · M5 · choch_mss · 2026-12-08T11:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1078 | US30 · M15 · premium_discount · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1079 | US500 · M5 · choch_mss · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1080 | US500 · M5 · displacement · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1081 | US30 · M5 · sweep_liquidita · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1082 | US500 · M15 · premium_discount · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1083 | XAUUSD · M15 · rejection_wick · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1084 | US500 · M15 · sweep_liquidita · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1085 | XAUUSD · M5 · premium_discount · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1086 | XAUUSD · M5 · premium_discount · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1087 | US30 · M5 · displacement · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1088 | US30 · M5 · premium_discount · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1089 | US500 · M5 · displacement · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1090 | US500 · M5 · premium_discount · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1091 | US30 · M5 · rejection_wick · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1092 | XAUUSD · M5 · rejection_wick · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1093 | US500 · M5 · rejection_wick · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1094 | XAUUSD · M5 · choch_mss · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1095 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T12:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1096 | XAUUSD · M5 · rejection_wick · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1097 | XAUUSD · M5 · premium_discount · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1098 | US30 · M5 · displacement · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1099 | US30 · M5 · premium_discount · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1100 | US500 · M5 · order_block · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1101 | US500 · M5 · premium_discount · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1102 | US500 · M5 · displacement · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1103 | XAGUSD · M5 · choch_mss · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1104 | XAUUSD · M5 · choch_mss · 2026-12-08T12:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1105 | XAGUSD · M15 · choch_mss · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1106 | XAUUSD · M15 · premium_discount · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1107 | XAUUSD · M5 · choch_mss · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1108 | US30 · M15 · displacement · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1109 | US30 · M5 · premium_discount · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1110 | US500 · M5 · displacement · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1111 | XAGUSD · M15 · choch_mss · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1112 | XAUUSD · M15 · rejection_wick · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1113 | US30 · M15 · premium_discount · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1114 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1115 | US500 · M5 · order_block · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1116 | US500 · M15 · premium_discount · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1117 | GBPUSD · M15 · choch_mss · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1118 | US30 · M5 · order_block · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1119 | US30 · M15 · premium_discount · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1120 | US500 · M30 · rejection_wick · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1121 | US500 · M5 · choch_mss · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1122 | GBPUSD · M15 · choch_mss · 2026-12-08T11:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1123 | US30 · M5 · displacement · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1124 | US30 · M5 · premium_discount · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1125 | US500 · M5 · choch_mss · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1126 | US500 · M5 · displacement · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1127 | XAUUSD · M5 · choch_mss · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1128 | US500 · M5 · premium_discount · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1129 | XAGUSD · M5 · choch_mss · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1130 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1131 | XAUUSD · M5 · premium_discount · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1132 | XAUUSD · M5 · rejection_wick · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1133 | US500 · M5 · sweep_liquidita · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1134 | XAUUSD · M30 · sweep_liquidita · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1135 | US500 · M15 · sweep_liquidita · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1136 | US500 · M5 · order_block · 2026-12-08T12:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1137 | US30 · M5 · displacement · 2026-12-08T12:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1138 | US500 · M5 · rejection_wick · 2026-12-08T12:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1139 | US500 · M5 · displacement · 2026-12-08T12:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1140 | US500 · M5 · order_block · 2026-12-08T12:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1141 | US30 · M5 · order_block · 2026-12-08T12:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1142 | XAUUSD · M5 · rejection_wick · 2026-12-08T12:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1143 | US30 · M5 · rejection_wick · 2026-12-08T12:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1144 | EURUSD · M15 · choch_mss · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1145 | US30 · M5 · displacement · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1146 | US500 · M5 · displacement · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1147 | XAGUSD · M15 · displacement · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1148 | XAUUSD · M30 · premium_discount · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1149 | GBPUSD · M15 · choch_mss · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1150 | US500 · M15 · rejection_wick · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1151 | US500 · M30 · premium_discount · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1152 | US30 · M15 · sweep_liquidita · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1153 | US500 · M5 · order_block · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1154 | XAGUSD · M15 · choch_mss · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1155 | US30 · M5 · order_block · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1156 | US30 · M5 · premium_discount · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1157 | XAUUSD · M15 · choch_mss · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1158 | XAUUSD · M30 · sweep_liquidita · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1159 | XAUUSD · M15 · premium_discount · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1160 | XAUUSD · M5 · premium_discount · 2026-12-08T12:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1161 | US30 · M5 · rejection_wick · 2026-12-08T12:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1162 | US500 · M5 · rejection_wick · 2026-12-08T12:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1163 | US30 · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1164 | US30 · M30 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1165 | US500 · M15 · choch_mss · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1166 | XAUUSD · M5 · rejection_wick · 2026-12-08T12:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1167 | US500 · M15 · premium_discount · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1168 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T12:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1169 | XAUUSD · M5 · choch_mss · 2026-12-08T12:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1170 | XAGUSD · M5 · choch_mss · 2026-12-08T12:35:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1171 | XAUUSD · M5 · premium_discount · 2026-12-08T12:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1172 | US500 · M5 · rejection_wick · 2026-12-08T12:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1173 | XAUUSD · M5 · rejection_wick · 2026-12-08T12:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1174 | US30 · M5 · premium_discount · 2026-12-08T12:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1175 | US500 · M5 · premium_discount · 2026-12-08T12:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1176 | US30 · M5 · sweep_liquidita · 2026-12-08T12:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1177 | US30 · M5 · rejection_wick · 2026-12-08T12:40:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1178 | XAUUSD · H1 · premium_discount · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1179 | XAUUSD · M15 · premium_discount · 2026-12-08T12:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1180 | XAUUSD · M30 · premium_discount · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1181 | XAUUSD · M5 · premium_discount · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1182 | XAUUSD · M15 · choch_mss · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1183 | XAUUSD · M15 · rejection_wick · 2026-12-08T12:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1184 | US30 · M15 · rejection_wick · 2026-12-08T12:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1185 | US500 · M5 · premium_discount · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1186 | US500 · M15 · rejection_wick · 2026-12-08T12:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1187 | US500 · M15 · choch_mss · 2026-12-08T12:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1188 | XAUUSD · M15 · choch_mss · 2026-12-08T12:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1189 | XAUUSD · M5 · premium_discount · 2026-12-08T12:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1190 | US500 · M5 · rejection_wick · 2026-12-08T12:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1191 | US30 · M5 · rejection_wick · 2026-12-08T12:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1192 | US30 · M30 · rejection_wick · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1193 | XAUUSD · M5 · choch_mss · 2026-12-08T12:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1194 | US30 · M5 · premium_discount · 2026-12-08T12:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1195 | US30 · M30 · premium_discount · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1196 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T12:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1197 | XAUUSD · M5 · rejection_wick · 2026-12-08T12:50:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1198 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T12:45:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1199 | XAUUSD · M5 · rejection_wick · 2026-12-08T12:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1200 | US30 · M5 · premium_discount · 2026-12-08T12:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1201 | US30 · M5 · rejection_wick · 2026-12-08T12:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1202 | XAUUSD · H1 · premium_discount · 2026-12-08T12:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1203 | XAUUSD · M5 · premium_discount · 2026-12-08T12:55:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1204 | US30 · M15 · rejection_wick · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1205 | XAGUSD · M5 · choch_mss · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1206 | XAUUSD · M15 · premium_discount · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1207 | XAUUSD · M5 · premium_discount · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1208 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1209 | XAUUSD · M5 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1210 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T12:30:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1211 | XAUUSD · M15 · rejection_wick · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1212 | US30 · M30 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1213 | US30 · M5 · rejection_wick · 2026-12-08T13:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1214 | XAUUSD · M5 · rejection_wick · 2026-12-08T13:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1215 | XAUUSD · M30 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1216 | US500 · M5 · rejection_wick · 2026-12-08T13:05:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1217 | US30 · M5 · premium_discount · 2026-12-08T13:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1218 | US500 · M15 · rejection_wick · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1219 | US500 · M5 · rejection_wick · 2026-12-08T13:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1220 | XAGUSD · M15 · choch_mss · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1221 | XAGUSD · M5 · choch_mss · 2026-12-08T13:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1222 | US500 · M30 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1223 | US500 · M5 · premium_discount · 2026-12-08T13:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1224 | US30 · M5 · choch_mss · 2026-12-08T13:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1225 | US30 · M5 · sweep_liquidita · 2026-12-08T13:10:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1226 | US500 · M15 · rejection_wick · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1227 | US30 · M15 · rejection_wick · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1228 | US500 · M5 · premium_discount · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1229 | XAUUSD · M15 · rejection_wick · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1230 | XAUUSD · M15 · premium_discount · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1231 | US500 · M5 · choch_mss · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1232 | US500 · M5 · premium_discount · 2026-12-08T13:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1233 | XAUUSD · M5 · premium_discount · 2026-12-08T13:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1234 | US500 · M5 · choch_mss · 2026-12-08T13:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1235 | XAGUSD · M15 · choch_mss · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1236 | XAGUSD · M5 · choch_mss · 2026-12-08T13:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1237 | US500 · M5 · rejection_wick · 2026-12-08T13:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1238 | XAUUSD · M15 · choch_mss · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1239 | XAUUSD · M5 · choch_mss · 2026-12-08T13:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1240 | US30 · M15 · premium_discount · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1241 | US30 · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1242 | US30 · M30 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1243 | US500 · M15 · choch_mss · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1244 | US500 · M5 · sweep_liquidita · 2026-12-08T13:20:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1245 | XAUUSD · M5 · premium_discount · 2026-12-08T13:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1246 | US500 · M5 · displacement · 2026-12-08T13:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1247 | XAUUSD · M30 · sweep_liquidita · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1248 | US500 · M5 · rejection_wick · 2026-12-08T13:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1249 | US500 · M5 · premium_discount · 2026-12-08T13:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1250 | XAGUSD · M5 · choch_mss · 2026-12-08T13:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1251 | XAUUSD · M5 · rejection_wick · 2026-12-08T13:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1252 | XAUUSD · M5 · choch_mss · 2026-12-08T13:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1253 | US30 · M5 · fvg_ifvg · 2026-12-08T13:25:00Z | **SCARTATO** |  | — | — | — | BLOCCO DI SICUREZZA: login 1515430247 diverso da quello demo atteso 10013846026; server FTMO-Demo diverso da quello demo atteso MetaQuotes-Demo |
| 1254 | XAUUSD · M15 · premium_discount · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0605% sotto pavimento 0.10% (227.54 pip su XAUUSD) |
| 1255 | US500 · M15 · premium_discount · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0385% sotto pavimento 0.10% (279.21 pip su US500) |
| 1256 | US500 · M5 · displacement · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1257 | XAUUSD · M30 · sweep_liquidita · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0279% sotto pavimento 0.10% (105.00 pip su XAUUSD) |
| 1258 | US30 · M15 · rejection_wick · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0275% sotto pavimento 0.10% (1387.00 pip su US30) |
| 1259 | US500 · M15 · rejection_wick · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0281% sotto pavimento 0.10% (204.00 pip su US500) |
| 1260 | XAUUSD · M15 · rejection_wick · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1261 | US30 · H1 · rejection_wick · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0596% sotto pavimento 0.10% (3008.00 pip su US30) |
| 1262 | XAUUSD · M15 · choch_mss · 2026-12-08T13:30:00Z | **INVIATO** | 3757.74 → 3757.82 | 0.00% | 0.0100 | 30.96 | filtri superati: RR 2.00, distanza stop 3104.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 30.96 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 1263 | US30 · M30 · premium_discount · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0388% sotto pavimento 0.10% (1958.00 pip su US30) |
| 1264 | US500 · M5 · choch_mss · 2026-12-08T13:30:00Z | **SCARTATO** | 7245.9 → 7245.8 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.042895 con rischio obiettivo 49.80 EUR; nessun ordine inviato |
| 1265 | US500 · H1 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0860% sotto pavimento 0.10% (623.00 pip su US500) |
| 1266 | XAGUSD · M15 · choch_mss · 2026-12-08T13:30:00Z | **INVIATO** | 45.029 → 45.027 | 0.00% | 0.0100 | 34.41 | filtri superati: RR 2.00, distanza stop 74.6 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0100 per 34.41 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1267 | US30 · M5 · premium_discount · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0274% sotto pavimento 0.10% (1385.71 pip su US30) |
| 1268 | XAUUSD · M5 · premium_discount · 2026-12-08T13:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0761% sotto pavimento 0.10% (285.87 pip su XAUUSD) |
| 1269 | US500 · M5 · displacement · 2026-12-08T13:35:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1270 | US500 · M5 · premium_discount · 2026-12-08T13:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0470% sotto pavimento 0.10% (340.21 pip su US500) |
| 1271 | US30 · M15 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0423% sotto pavimento 0.10% (2138.64 pip su US30) |
| 1272 | US30 · M5 · rejection_wick · 2026-12-08T13:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0173% sotto pavimento 0.10% (875.00 pip su US30) |
| 1273 | US500 · M5 · rejection_wick · 2026-12-08T13:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0377% sotto pavimento 0.10% (273.00 pip su US500) |
| 1274 | US30 · M5 · premium_discount · 2026-12-08T13:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0196% sotto pavimento 0.10% (987.86 pip su US30) |
| 1275 | US30 · M5 · choch_mss · 2026-12-08T13:35:00Z | **SCARTATO** | 50478.5 → 50479.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.008090 con rischio obiettivo 49.79 EUR; nessun ordine inviato |
| 1276 | US30 · M5 · sweep_liquidita · 2026-12-08T13:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0327% sotto pavimento 0.10% (1653.00 pip su US30) |
| 1277 | XAGUSD · M15 · sweep_liquidita · 2026-12-08T13:30:00Z | **INVIATO** | 45.183 → 45.172 | 0.02% | 0.0400 | 48.58 | filtri superati: RR 2.00, distanza stop 27.5 pip, confidenza 78/100 (soglia 70), scarto 0.02%, lotti 0.0400 per 48.58 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1278 | XAUUSD · M15 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | RR 1.23 sotto la soglia 1.5 |
| 1279 | US30 · M5 · premium_discount · 2026-12-08T13:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0230% sotto pavimento 0.10% (1162.14 pip su US30) |
| 1280 | US500 · M5 · equal_lows · 2026-12-08T13:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0525% sotto pavimento 0.10% (380.50 pip su US500) |
| 1281 | US500 · M5 · displacement · 2026-12-08T13:40:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1282 | US500 · M5 · premium_discount · 2026-12-08T13:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0525% sotto pavimento 0.10% (380.50 pip su US500) |
| 1283 | XAUUSD · H1 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0122% sotto pavimento 0.10% (46.00 pip su XAUUSD) |
| 1284 | US500 · M5 · rejection_wick · 2026-12-08T13:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0739% sotto pavimento 0.10% (535.00 pip su US500) |
| 1285 | US500 · M15 · premium_discount · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0658% sotto pavimento 0.10% (476.86 pip su US500) |
| 1286 | US500 · M5 · equal_lows · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0578% sotto pavimento 0.10% (418.64 pip su US500) |
| 1287 | US500 · M5 · displacement · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1288 | US30 · M5 · premium_discount · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0284% sotto pavimento 0.10% (1432.14 pip su US30) |
| 1289 | US500 · M15 · rejection_wick · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0371% sotto pavimento 0.10% (269.00 pip su US500) |
| 1290 | US30 · M15 · rejection_wick · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0262% sotto pavimento 0.10% (1324.00 pip su US30) |
| 1291 | US500 · M15 · premium_discount · 2026-12-08T13:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0427% sotto pavimento 0.10% (309.21 pip su US500) |
| 1292 | US30 · M5 · choch_mss · 2026-12-08T13:45:00Z | **SCARTATO** | 50474.1 → 50475.1 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.007524 con rischio obiettivo 49.64 EUR; nessun ordine inviato |
| 1293 | US30 · M5 · sweep_liquidita · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0247% sotto pavimento 0.10% (1248.00 pip su US30) |
| 1294 | XAUUSD · M15 · rejection_wick · 2026-12-08T13:45:00Z | **INVIATO** | 3765.97 → 3765.66 | 0.01% | 0.1100 | 49.28 | filtri superati: RR 2.00, distanza stop 479.0 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.1100 per 49.28 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 1295 | US500 · M5 · equal_lows · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0313% sotto pavimento 0.10% (226.36 pip su US500) |
| 1296 | US30 · M5 · premium_discount · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0091% sotto pavimento 0.10% (457.79 pip su US30) |
| 1297 | US500 · M5 · premium_discount · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0243% sotto pavimento 0.10% (175.64 pip su US500) |
| 1298 | XAUUSD · M5 · rejection_wick · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0462% sotto pavimento 0.10% (174.00 pip su XAUUSD) |
| 1299 | US30 · M5 · rejection_wick · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0223% sotto pavimento 0.10% (1123.00 pip su US30) |
| 1300 | US30 · M5 · choch_mss · 2026-12-08T13:50:00Z | **SCARTATO** | 50465.5 → 50468.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.006867 con rischio obiettivo 49.63 EUR; nessun ordine inviato |
| 1301 | US30 · M5 · sweep_liquidita · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0292% sotto pavimento 0.10% (1473.00 pip su US30) |
| 1302 | US500 · M5 · sweep_liquidita · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0246% sotto pavimento 0.10% (178.00 pip su US500) |
| 1303 | US500 · M5 · rejection_wick · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0246% sotto pavimento 0.10% (178.00 pip su US500) |
| 1304 | XAUUSD · M5 · premium_discount · 2026-12-08T13:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0613% sotto pavimento 0.10% (231.04 pip su XAUUSD) |
| 1305 | XAUUSD · H1 · rejection_wick · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1306 | US500 · M15 · choch_mss · 2026-12-08T13:45:00Z | **SCARTATO** | 7238.05 → 7238.25 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.021362 con rischio obiettivo 50.05 EUR; nessun ordine inviato |
| 1307 | US500 · M5 · choch_mss · 2026-12-08T13:50:00Z | **SCARTATO** | 7238.05 → 7238.25 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.027365 con rischio obiettivo 50.05 EUR; nessun ordine inviato |
| 1308 | XAUUSD · M5 · premium_discount · 2026-12-08T13:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0700% sotto pavimento 0.10% (264.04 pip su XAUUSD) |
| 1309 | US500 · M5 · premium_discount · 2026-12-08T13:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0310% sotto pavimento 0.10% (224.50 pip su US500) |
| 1310 | US500 · M5 · rejection_wick · 2026-12-08T13:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0171% sotto pavimento 0.10% (124.00 pip su US500) |
| 1311 | US30 · M5 · premium_discount · 2026-12-08T13:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0280% sotto pavimento 0.10% (1411.43 pip su US30) |
| 1312 | US30 · M5 · rejection_wick · 2026-12-08T13:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0220% sotto pavimento 0.10% (1112.00 pip su US30) |
| 1313 | US30 · M5 · choch_mss · 2026-12-08T13:55:00Z | **SCARTATO** | 50458.5 → 50458.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.006057 con rischio obiettivo 49.88 EUR; nessun ordine inviato |
| 1314 | US500 · M5 · choch_mss · 2026-12-08T13:55:00Z | **SCARTATO** | 7236.75 → 7236.75 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.025219 con rischio obiettivo 49.88 EUR; nessun ordine inviato |
| 1315 | US30 · H1 · premium_discount · 2026-12-08T13:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0693% sotto pavimento 0.10% (3498.00 pip su US30) |
| 1316 | US500 · M30 · sweep_liquidita · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0142% sotto pavimento 0.10% (103.00 pip su US500) |
| 1317 | US30 · M5 · sweep_liquidita · 2026-12-08T13:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0504% sotto pavimento 0.10% (2545.00 pip su US30) |
| 1318 | XAUUSD · M15 · rejection_wick · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0509% sotto pavimento 0.10% (192.00 pip su XAUUSD) |
| 1319 | US30 · M15 · premium_discount · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0214% sotto pavimento 0.10% (1078.64 pip su US30) |
| 1320 | US500 · M15 · rejection_wick · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0258% sotto pavimento 0.10% (187.00 pip su US500) |
| 1321 | US500 · M15 · premium_discount · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0259% sotto pavimento 0.10% (187.07 pip su US500) |
| 1322 | US500 · M30 · premium_discount · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0722% sotto pavimento 0.10% (523.00 pip su US500) |
| 1323 | US30 · M15 · choch_mss · 2026-12-08T14:00:00Z | **SCARTATO** | 50442.5 → 50446.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.004633 con rischio obiettivo 49.78 EUR; nessun ordine inviato |
| 1324 | US500 · M15 · choch_mss · 2026-12-08T14:00:00Z | **SCARTATO** | 7233.75 → 7234.55 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.018363 con rischio obiettivo 49.78 EUR; nessun ordine inviato |
| 1325 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0553% sotto pavimento 0.10% (208.00 pip su XAUUSD) |
| 1326 | US30 · M15 · sweep_liquidita · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0494% sotto pavimento 0.10% (2491.00 pip su US30) |
| 1327 | US30 · M15 · rejection_wick · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0494% sotto pavimento 0.10% (2491.00 pip su US30) |
| 1328 | US500 · M30 · sweep_liquidita · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0350% sotto pavimento 0.10% (253.00 pip su US500) |
| 1329 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T13:30:00Z | **INVIATO** | 3760.38 → 3767.82 | 0.20% | 0.0400 | 46.84 | filtri superati: RR 2.00, distanza stop 427.0 pip, confidenza 78/100 (soglia 70), scarto 0.20%, lotti 0.0400 per 46.84 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 1330 | XAUUSD · M5 · premium_discount · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0986% sotto pavimento 0.10% (371.89 pip su XAUUSD) |
| 1331 | XAUUSD · M5 · choch_mss · 2026-12-08T14:00:00Z | **INVIATO** | 3774.09 → 3775.28 | 0.03% | 0.0200 | 38.84 | filtri superati: RR 2.00, distanza stop 1823.0 pip, confidenza 73/100 (soglia 70), scarto 0.03%, lotti 0.0200 per 38.84 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 1332 | US30 · M15 · premium_discount · 2026-12-08T13:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0365% sotto pavimento 0.10% (1842.21 pip su US30) |
| 1333 | US30 · M5 · rejection_wick · 2026-12-08T14:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0209% sotto pavimento 0.10% (1056.00 pip su US30) |
| 1334 | US500 · M5 · rejection_wick · 2026-12-08T14:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0210% sotto pavimento 0.10% (152.00 pip su US500) |
| 1335 | XAUUSD · M5 · rejection_wick · 2026-12-08T14:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0790% sotto pavimento 0.10% (298.00 pip su XAUUSD) |
| 1336 | XAUUSD · M5 · premium_discount · 2026-12-08T14:05:00Z | **SCARTATO** |  | — | — | — | RR 1.41 sotto la soglia 1.5 |
| 1337 | US500 · M5 · premium_discount · 2026-12-08T14:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0437% sotto pavimento 0.10% (316.29 pip su US500) |
| 1338 | US30 · M5 · rejection_wick · 2026-12-08T14:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0200% sotto pavimento 0.10% (1010.00 pip su US30) |
| 1339 | US500 · M5 · rejection_wick · 2026-12-08T14:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0210% sotto pavimento 0.10% (152.00 pip su US500) |
| 1340 | XAUUSD · M5 · rejection_wick · 2026-12-08T14:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0440% sotto pavimento 0.10% (166.00 pip su XAUUSD) |
| 1341 | XAUUSD · M5 · premium_discount · 2026-12-08T14:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0890% sotto pavimento 0.10% (335.97 pip su XAUUSD) |
| 1342 | US30 · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0264% sotto pavimento 0.10% (1332.71 pip su US30) |
| 1343 | US30 · M30 · sweep_liquidita · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0386% sotto pavimento 0.10% (1953.00 pip su US30) |
| 1344 | US500 · M15 · choch_mss · 2026-12-08T09:00:00Z | **SCARTATO** | 7261.55 → 7238.75 | 0.31% | — | — | stop/target non piu' coerenti col prezzo vivo 7238.75 per un LONG |
| 1345 | XAUUSD · M15 · premium_discount · 2026-12-08T14:15:00Z | **INVIATO** | 3774.4 → 3774.37 | 0.00% | 0.1200 | 48.84 | filtri superati: RR 1.86, distanza stop 404.0 pip, confidenza 78/100 (soglia 70), scarto 0.00%, lotti 0.1200 per 48.84 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 1346 | US30 · M5 · premium_discount · 2026-12-08T14:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0159% sotto pavimento 0.10% (805.07 pip su US30) |
| 1347 | US500 · M5 · premium_discount · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0430% sotto pavimento 0.10% (311.21 pip su US500) |
| 1348 | US30 · M15 · premium_discount · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0353% sotto pavimento 0.10% (1780.00 pip su US30) |
| 1349 | US30 · M15 · rejection_wick · 2026-12-08T14:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0346% sotto pavimento 0.10% (1745.00 pip su US30) |
| 1350 | US500 · M15 · rejection_wick · 2026-12-08T14:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0356% sotto pavimento 0.10% (258.00 pip su US500) |
| 1351 | XAUUSD · M5 · choch_mss · 2026-12-08T14:15:00Z | **INVIATO** | 3776.03 → 3776.17 | 0.00% | 0.0200 | 40.58 | filtri superati: RR 2.00, distanza stop 2015.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0200 per 40.58 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 1352 | US500 · M5 · premium_discount · 2026-12-08T14:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0324% sotto pavimento 0.10% (234.57 pip su US500) |
| 1353 | EURUSD · M15 · choch_mss · 2026-12-08T14:15:00Z | **INVIATO** | 1.0858 → 1.08578 | 0.00% | 0.2100 | 48.69 | filtri superati: RR 2.00, distanza stop 25.4 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.2100 per 48.69 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1354 | US30 · M15 · choch_mss · 2026-12-08T13:45:00Z | **SCARTATO** | 50458.5 → 50508.6 | 0.10% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.010945 con rischio obiettivo 49.92 EUR; nessun ordine inviato |
| 1355 | US30 · M15 · sweep_liquidita · 2026-12-08T13:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0595% sotto pavimento 0.10% (3006.00 pip su US30) |
| 1356 | US30 · M5 · sweep_liquidita · 2026-12-08T14:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0375% sotto pavimento 0.10% (1895.00 pip su US30) |
| 1357 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T14:15:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1358 | US30 · M5 · rejection_wick · 2026-12-08T14:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0143% sotto pavimento 0.10% (724.00 pip su US30) |
| 1359 | US500 · M5 · premium_discount · 2026-12-08T14:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0254% sotto pavimento 0.10% (184.29 pip su US500) |
| 1360 | XAUUSD · M5 · premium_discount · 2026-12-08T14:20:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1361 | US30 · M5 · premium_discount · 2026-12-08T14:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0365% sotto pavimento 0.10% (1842.21 pip su US30) |
| 1362 | US500 · M5 · rejection_wick · 2026-12-08T14:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0255% sotto pavimento 0.10% (185.00 pip su US500) |
| 1363 | XAUUSD · M5 · rejection_wick · 2026-12-08T14:25:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1364 | XAUUSD · M5 · premium_discount · 2026-12-08T14:25:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1365 | US30 · M5 · premium_discount · 2026-12-08T14:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0273% sotto pavimento 0.10% (1378.64 pip su US30) |
| 1366 | US500 · M5 · premium_discount · 2026-12-08T14:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0360% sotto pavimento 0.10% (260.57 pip su US500) |
| 1367 | XAUUSD · M5 · choch_mss · 2026-12-08T14:25:00Z | **INVIATO** | 3780.08 → 3779.18 | 0.02% | 0.0200 | 35.06 | filtri superati: RR 2.00, distanza stop 1843.0 pip, confidenza 73/100 (soglia 70), scarto 0.02%, lotti 0.0200 per 35.06 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 1368 | US30 · M5 · choch_mss · 2026-12-08T14:25:00Z | **SCARTATO** | 50528 → 50524.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.005686 con rischio obiettivo 50.01 EUR; nessun ordine inviato |
| 1369 | US500 · M5 · sweep_liquidita · 2026-12-08T14:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0334% sotto pavimento 0.10% (242.00 pip su US500) |
| 1370 | US500 · M5 · rejection_wick · 2026-12-08T14:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0334% sotto pavimento 0.10% (242.00 pip su US500) |
| 1371 | US500 · M5 · choch_mss · 2026-12-08T14:25:00Z | **SCARTATO** | 7246.05 → 7245.25 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.039869 con rischio obiettivo 50.04 EUR; nessun ordine inviato |
| 1372 | US30 · M15 · choch_mss · 2026-12-08T14:15:00Z | **SCARTATO** | 50553.5 → 50557.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.004000 con rischio obiettivo 50.13 EUR; nessun ordine inviato |
| 1373 | XAGUSD · M5 · choch_mss · 2026-12-08T14:25:00Z | **INVIATO** | 45.302 → 45.289 | 0.03% | 0.0300 | 41.26 | filtri superati: RR 2.00, distanza stop 31.2 pip, confidenza 73/100 (soglia 70), scarto 0.03%, lotti 0.0300 per 41.26 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1374 | US30 · M30 · sweep_liquidita · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0891% sotto pavimento 0.10% (4503.00 pip su US30) |
| 1375 | XAUUSD · M15 · choch_mss · 2026-12-08T14:30:00Z | **INVIATO** | 3784.54 → 3785.28 | 0.02% | 0.0100 | 29.96 | filtri superati: RR 2.00, distanza stop 2922.0 pip, confidenza 73/100 (soglia 70), scarto 0.02%, lotti 0.0100 per 29.96 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 1376 | XAUUSD · M30 · premium_discount · 2026-12-08T14:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1377 | US500 · M30 · premium_discount · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0626% sotto pavimento 0.10% (453.00 pip su US500) |
| 1378 | US500 · M15 · rejection_wick · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0609% sotto pavimento 0.10% (441.00 pip su US500) |
| 1379 | US500 · H1 · premium_discount · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0598% sotto pavimento 0.10% (433.00 pip su US500) |
| 1380 | US500 · M15 · sweep_liquidita · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0819% sotto pavimento 0.10% (593.00 pip su US500) |
| 1381 | XAUUSD · M15 · rejection_wick · 2026-12-08T14:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1382 | US30 · H1 · premium_discount · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0477% sotto pavimento 0.10% (2408.00 pip su US30) |
| 1383 | US500 · M15 · choch_mss · 2026-12-08T14:30:00Z | **SCARTATO** | 7232.55 → 7233.65 | 0.02% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.017845 con rischio obiettivo 50.16 EUR; nessun ordine inviato |
| 1384 | US500 · H1 · rejection_wick · 2026-12-08T14:00:00Z | **SCARTATO** | 7232.55 → 7233.65 | 0.02% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.038795 con rischio obiettivo 50.16 EUR; nessun ordine inviato |
| 1385 | XAUUSD · M15 · premium_discount · 2026-12-08T14:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1386 | US500 · M30 · sweep_liquidita · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0281% sotto pavimento 0.10% (203.00 pip su US500) |
| 1387 | XAGUSD · M5 · choch_mss · 2026-12-08T14:30:00Z | **INVIATO** | 45.34 → 45.339 | 0.00% | 0.0300 | 48.16 | filtri superati: RR 2.00, distanza stop 35.0 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.0300 per 48.16 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1388 | US30 · M15 · rejection_wick · 2026-12-08T14:30:00Z | **SCARTATO** | 50543.5 → 50561.5 | 0.04% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.004879 con rischio obiettivo 50.00 EUR; nessun ordine inviato |
| 1389 | XAUUSD · M15 · sweep_liquidita · 2026-12-08T14:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1390 | US30 · M15 · premium_discount · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0529% sotto pavimento 0.10% (2672.93 pip su US30) |
| 1391 | US30 · M15 · choch_mss · 2026-12-08T14:30:00Z | **SCARTATO** | 50580.5 → 50573.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003503 con rischio obiettivo 49.96 EUR; nessun ordine inviato |
| 1392 | XAUUSD · M30 · premium_discount · 2026-12-08T14:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1393 | US30 · M30 · sweep_liquidita · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0248% sotto pavimento 0.10% (1253.00 pip su US30) |
| 1394 | GBPUSD · M15 · choch_mss · 2026-12-08T14:30:00Z | **INVIATO** | 1.30016 → 1.30015 | 0.00% | 0.1700 | 49.73 | filtri superati: RR 2.00, distanza stop 25.1 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1700 per 49.73 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1395 | XAUUSD · M5 · premium_discount · 2026-12-08T14:35:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1396 | XAUUSD · M5 · rejection_wick · 2026-12-08T14:35:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1397 | US30 · M5 · rejection_wick · 2026-12-08T14:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0770% sotto pavimento 0.10% (3890.00 pip su US30) |
| 1398 | US500 · M5 · premium_discount · 2026-12-08T14:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0621% sotto pavimento 0.10% (450.36 pip su US500) |
| 1399 | XAUUSD · M5 · choch_mss · 2026-12-08T14:35:00Z | **INVIATO** | 3788.99 → 3790.71 | 0.05% | 0.0100 | 27.03 | filtri superati: RR 2.00, distanza stop 2531.0 pip, confidenza 73/100 (soglia 70), scarto 0.05%, lotti 0.0100 per 27.03 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo veri |
| 1400 | XAGUSD · M5 · choch_mss · 2026-12-08T14:35:00Z | **INVIATO** | 45.491 → 45.47 | 0.05% | 0.0200 | 41.12 | filtri superati: RR 2.00, distanza stop 46.8 pip, confidenza 73/100 (soglia 70), scarto 0.05%, lotti 0.0200 per 41.12 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1401 | US500 · M5 · choch_mss · 2026-12-08T14:35:00Z | **SCARTATO** | 7254.55 → 7252.75 | 0.02% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.023108 con rischio obiettivo 51.51 EUR; nessun ordine inviato |
| 1402 | EURUSD · M15 · choch_mss · 2026-12-08T14:30:00Z | **INVIATO** | 1.08665 → 1.08667 | 0.00% | 0.1600 | 50.20 | filtri superati: RR 2.00, distanza stop 33.9 pip, confidenza 73/100 (soglia 70), scarto 0.00%, lotti 0.1600 per 50.20 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1403 | US30 · M5 · premium_discount · 2026-12-08T14:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0495% sotto pavimento 0.10% (2502.93 pip su US30) |
| 1404 | XAGUSD · M15 · sweep_liquidita · 2026-12-08T14:30:00Z | **INVIATO** | 45.485 → 45.5 | 0.03% | 0.0400 | 43.98 | filtri superati: RR 2.00, distanza stop 25.4 pip, confidenza 73/100 (soglia 70), scarto 0.03%, lotti 0.0400 per 43.98 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1405 | XAUUSD · M5 · sweep_liquidita · 2026-12-08T14:35:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD SHORT alle 2026-12-08T14:15:04Z (ticket 600532253): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura |
| 1406 | US500 · M5 · sweep_liquidita · 2026-12-08T14:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0826% sotto pavimento 0.10% (599.00 pip su US500) |
| 1407 | US500 · M5 · displacement · 2026-12-08T14:40:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1408 | US500 · M5 · order_block · 2026-12-08T14:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0208% sotto pavimento 0.10% (150.71 pip su US500) |
| 1409 | US500 · M5 · premium_discount · 2026-12-08T14:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0718% sotto pavimento 0.10% (520.71 pip su US500) |
| 1410 | US500 · H1 · equal_highs · 2026-12-08T14:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0928% sotto pavimento 0.10% (673.00 pip su US500) |
| 1411 | US500 · M5 · rejection_wick · 2026-12-08T14:40:00Z | **SCARTATO** | 7255.05 → 7255.55 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.056896 con rischio obiettivo 49.90 EUR; nessun ordine inviato |
| 1412 | US30 · M5 · rejection_wick · 2026-12-08T14:40:00Z | **SCARTATO** | 50580 → 50574.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.008941 con rischio obiettivo 49.90 EUR; nessun ordine inviato |
| 1413 | US30 · M5 · premium_discount · 2026-12-08T14:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0639% sotto pavimento 0.10% (3231.50 pip su US30) |
| 1414 | US500 · M5 · choch_mss · 2026-12-08T14:40:00Z | **SCARTATO** | 7255.85 → 7255.75 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.019704 con rischio obiettivo 49.81 EUR; nessun ordine inviato |
| 1415 | US500 · M5 · sweep_liquidita · 2026-12-08T14:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0576% sotto pavimento 0.10% (418.00 pip su US500) |
| 1416 | XAUUSD · M5 · premium_discount · 2026-12-08T14:45:00Z | **INVIATO** | 3777.28 → 3779.04 | 0.05% | 0.0700 | 47.63 | filtri superati: RR 1.99, distanza stop 504.5 pip, confidenza 78/100 (soglia 70), scarto 0.05%, lotti 0.0700 per 47.63 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 1417 | US500 · M15 · displacement · 2026-12-08T14:45:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1418 | US500 · M5 · choch_mss · 2026-12-08T14:45:00Z | **SCARTATO** | 7257.05 → 7257.75 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.018254 con rischio obiettivo 49.72 EUR; nessun ordine inviato |
| 1419 | XAUUSD · M15 · rejection_wick · 2026-12-08T14:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0966% sotto pavimento 0.10% (365.00 pip su XAUUSD) |
| 1420 | US30 · M15 · premium_discount · 2026-12-08T14:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0345% sotto pavimento 0.10% (1745.07 pip su US30) |
| 1421 | US500 · M15 · rejection_wick · 2026-12-08T14:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0604% sotto pavimento 0.10% (438.00 pip su US500) |
| 1422 | US500 · M15 · premium_discount · 2026-12-08T14:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0328% sotto pavimento 0.10% (238.29 pip su US500) |
| 1423 | US500 · M15 · sweep_liquidita · 2026-12-08T14:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0811% sotto pavimento 0.10% (588.00 pip su US500) |
| 1424 | US30 · M15 · premium_discount · 2026-12-08T14:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0774% sotto pavimento 0.10% (3915.00 pip su US30) |
| 1425 | XAGUSD · M30 · rejection_wick · 2026-12-08T14:30:00Z | **INVIATO** | 45.284 → 45.279 | 0.01% | 0.0200 | 41.40 | filtri superati: RR 2.00, distanza stop 44.5 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.0200 per 41.40 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1426 | US30 · M15 · rejection_wick · 2026-12-08T14:45:00Z | **SCARTATO** | 50532.5 → 50535.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.009216 con rischio obiettivo 48.99 EUR; nessun ordine inviato |
| 1427 | XAGUSD · H1 · rejection_wick · 2026-12-08T14:00:00Z | **INVIATO** | 45.178 → 45.169 | 0.02% | 0.0100 | 25.76 | filtri superati: RR 2.00, distanza stop 55.1 pip, confidenza 78/100 (soglia 70), scarto 0.02%, lotti 0.0100 per 25.76 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1428 | US30 · M15 · sweep_liquidita · 2026-12-08T14:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0526% sotto pavimento 0.10% (2657.00 pip su US30) |
| 1429 | XAUUSD · M5 · premium_discount · 2026-12-08T14:50:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T14:45:08Z (ticket 600577642): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura) |
| 1430 | US500 · M5 · choch_mss · 2026-12-08T14:50:00Z | **SCARTATO** |  | — | — | — | confidenza 68/100 sotto la soglia 70 |
| 1431 | US500 · M5 · displacement · 2026-12-08T14:50:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1432 | US30 · M5 · premium_discount · 2026-12-08T14:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0502% sotto pavimento 0.10% (2540.07 pip su US30) |
| 1433 | US30 · M15 · choch_mss · 2026-12-08T14:45:00Z | **SCARTATO** | 50605 → 50616.5 | 0.02% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002648 con rischio obiettivo 49.41 EUR; nessun ordine inviato |
| 1434 | US30 · M5 · choch_mss · 2026-12-08T14:50:00Z | **SCARTATO** | 50605 → 50616.5 | 0.02% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.003155 con rischio obiettivo 49.41 EUR; nessun ordine inviato |
| 1435 | XAGUSD · M15 · rejection_wick · 2026-12-08T14:45:00Z | **INVIATO** | 45.366 → 45.351 | 0.03% | 0.0300 | 38.50 | filtri superati: RR 2.00, distanza stop 29.4 pip, confidenza 78/100 (soglia 70), scarto 0.03%, lotti 0.0300 per 38.50 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verifi |
| 1436 | US30 · M5 · premium_discount · 2026-12-08T14:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0888% sotto pavimento 0.10% (4496.57 pip su US30) |
| 1437 | US500 · M5 · premium_discount · 2026-12-08T14:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0693% sotto pavimento 0.10% (503.29 pip su US500) |
| 1438 | XAUUSD · M5 · rejection_wick · 2026-12-08T14:55:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — stop loss su XAUUSD LONG alle 2026-12-08T14:45:08Z (ticket 600577642): pausa anti-impulsività di 30 minuti prima di ritentare lo stesso verso sullo stesso asset (default di prudenza (in attesa della misura) |
| 1439 | US30 · M5 · rejection_wick · 2026-12-08T14:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0358% sotto pavimento 0.10% (1811.00 pip su US30) |
| 1440 | US30 · M15 · sweep_liquidita · 2026-12-08T14:45:00Z | **SCARTATO** | 50588.5 → 50588.5 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.006470 con rischio obiettivo 49.66 EUR; nessun ordine inviato |
| 1441 | XAUUSD · H1 · premium_discount · 2026-12-08T14:00:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia premium_discount/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 1442 | US500 · M15 · order_block · 2026-12-08T14:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0298% sotto pavimento 0.10% (216.14 pip su US500) |
| 1443 | US30 · M5 · displacement · 2026-12-08T15:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1444 | US500 · M15 · displacement · 2026-12-08T15:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1445 | US500 · M15 · order_block · 2026-12-08T15:00:00Z | **SCARTATO** |  | — | — | — | confidenza 68/100 sotto la soglia 70 |
| 1446 | US500 · M5 · displacement · 2026-12-08T15:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1447 | XAUUSD · M15 · premium_discount · 2026-12-08T14:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia premium_discount/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 1448 | US500 · M15 · premium_discount · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0681% sotto pavimento 0.10% (493.07 pip su US500) |
| 1449 | US500 · M5 · premium_discount · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0167% sotto pavimento 0.10% (121.00 pip su US500) |
| 1450 | US30 · M15 · rejection_wick · 2026-12-08T15:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0856% sotto pavimento 0.10% (4327.00 pip su US30) |
| 1451 | US500 · M15 · sweep_liquidita · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0735% sotto pavimento 0.10% (532.00 pip su US500) |
| 1452 | US30 · M5 · premium_discount · 2026-12-08T15:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0770% sotto pavimento 0.10% (3886.57 pip su US30) |
| 1453 | US500 · M30 · premium_discount · 2026-12-08T15:00:00Z | **SCARTATO** |  | — | — | — | RR 1.20 sotto la soglia 1.5 |
| 1454 | US500 · M15 · rejection_wick · 2026-12-08T15:00:00Z | **SCARTATO** | 7237.25 → 7237.75 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.044496 con rischio obiettivo 49.35 EUR; nessun ordine inviato |
| 1455 | XAUUSD · M30 · sweep_liquidita · 2026-12-08T14:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), direzione e strategia sweep_liquidita/XAUUSD gia' processati; una sola posizione per segnale salvo scaletta TP dichiarata |
| 1456 | XAUUSD · M15 · rejection_wick · 2026-12-08T15:00:00Z | **INVIATO** | 3785.94 → 3786.45 | 0.01% | 0.1300 | 49.27 | filtri superati: RR 2.00, distanza stop 430.0 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.1300 per 49.27 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 1457 | US30 · M5 · sweep_liquidita · 2026-12-08T14:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0664% sotto pavimento 0.10% (3359.00 pip su US30) |
| 1458 | US500 · M30 · sweep_liquidita · 2026-12-08T15:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0212% sotto pavimento 0.10% (153.00 pip su US500) |
| 1459 | US500 · M5 · displacement · 2026-12-08T15:05:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1460 | US500 · M5 · premium_discount · 2026-12-08T15:05:00Z | **SCARTATO** | 7237.05 → 7238.45 | 0.02% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.055669 con rischio obiettivo 49.35 EUR; nessun ordine inviato |
| 1461 | US30 · M5 · premium_discount · 2026-12-08T15:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0843% sotto pavimento 0.10% (4257.93 pip su US30) |
| 1462 | US500 · M5 · rejection_wick · 2026-12-08T15:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0954% sotto pavimento 0.10% (691.00 pip su US500) |
| 1463 | US30 · M5 · rejection_wick · 2026-12-08T15:05:00Z | **SCARTATO** | 50521.5 → 50523 | 0.00% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.009389 con rischio obiettivo 49.11 EUR; nessun ordine inviato |
| 1464 | US500 · M5 · displacement · 2026-12-08T15:10:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1465 | US30 · M5 · premium_discount · 2026-12-08T15:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0786% sotto pavimento 0.10% (3970.07 pip su US30) |
| 1466 | US500 · M5 · premium_discount · 2026-12-08T15:10:00Z | **SCARTATO** |  | — | — | — | RR 1.33 sotto la soglia 1.5 |
| 1467 | US30 · M5 · sweep_liquidita · 2026-12-08T15:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0557% sotto pavimento 0.10% (2811.00 pip su US30) |
| 1468 | US30 · M5 · choch_mss · 2026-12-08T15:10:00Z | **SCARTATO** | 50465.5 → 50470.5 | 0.01% | — | — | sizing sotto lotto minimo (0.1): lotti grezzi 0.002512 con rischio obiettivo 48.89 EUR; nessun ordine inviato |
| 1469 | US500 · M15 · choch_mss · 2026-12-08T14:45:00Z | **SCARTATO** | 7261.05 → 7229.25 | 0.44% | — | — | stop/target non piu' coerenti col prezzo vivo 7229.25 per un LONG |
| 1470 | US30 · M15 · premium_discount · 2026-12-08T15:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0372% sotto pavimento 0.10% (1877.79 pip su US30) |
| 1471 | XAUUSD · M5 · premium_discount · 2026-12-08T15:15:00Z | **SCARTATO** |  | — | — | — | RR 1.26 sotto la soglia 1.5 |
| 1472 | US500 · M15 · premium_discount · 2026-12-08T15:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0339% sotto pavimento 0.10% (245.36 pip su US500) |
| 1473 | XAUUSD · M5 · premium_discount · 2026-12-08T15:20:00Z | **INVIATO** | 3775.81 → 3776.1 | 0.01% | 0.1000 | 44.07 | filtri superati: RR 1.57, distanza stop 411.7 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.1000 per 44.07 EUR (0.50% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 1474 | XAUUSD · M5 · premium_discount · 2026-12-08T15:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0504% sotto pavimento 0.10% (190.31 pip su XAUUSD) |
| 1475 | XAUUSD · M15 · displacement · 2026-12-09T09:00:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1476 | XAUUSD · H1 · premium_discount · 2026-12-09T09:00:00Z | **NON INVIATO** | 3777.63 → 3777.15 | 0.01% | 0.0600 | 43.26 | NON INVIATO - challenge: max posizioni aperte raggiunto (challenge): 5 >= 5 |
| 1477 | US500 · M15 · premium_discount · 2026-12-09T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0397% sotto pavimento 0.10% (286.64 pip su US500) |
| 1478 | US30 · M15 · premium_discount · 2026-12-09T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0426% sotto pavimento 0.10% (2154.30 pip su US30) |
| 1479 | US30 · M5 · premium_discount · 2026-12-09T08:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0105% sotto pavimento 0.10% (528.57 pip su US30) |
| 1480 | XAUUSD · M5 · premium_discount · 2026-12-09T08:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0844% sotto pavimento 0.10% (318.43 pip su XAUUSD) |
| 1481 | US500 · M5 · premium_discount · 2026-12-09T08:55:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0322% sotto pavimento 0.10% (232.86 pip su US500) |
| 1482 | US500 · M5 · premium_discount · 2026-12-09T08:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0283% sotto pavimento 0.10% (204.57 pip su US500) |
| 1483 | XAUUSD · M5 · premium_discount · 2026-12-09T08:50:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0749% sotto pavimento 0.10% (282.47 pip su XAUUSD) |
| 1484 | US500 · H1 · premium_discount · 2026-12-09T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0350% sotto pavimento 0.10% (253.00 pip su US500) |
| 1485 | US500 · M5 · premium_discount · 2026-12-09T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0282% sotto pavimento 0.10% (203.86 pip su US500) |
| 1486 | XAUUSD · M15 · displacement · 2026-12-09T08:45:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1487 | XAUUSD · M15 · premium_discount · 2026-12-09T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0507% sotto pavimento 0.10% (191.37 pip su XAUUSD) |
| 1488 | US500 · M5 · premium_discount · 2026-12-09T08:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0285% sotto pavimento 0.10% (205.71 pip su US500) |
| 1489 | XAUUSD · M5 · premium_discount · 2026-12-09T08:40:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0924% sotto pavimento 0.10% (348.29 pip su XAUUSD) |
| 1490 | US30 · M5 · premium_discount · 2026-12-09T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0285% sotto pavimento 0.10% (1440.71 pip su US30) |
| 1491 | US500 · M5 · premium_discount · 2026-12-09T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0261% sotto pavimento 0.10% (188.43 pip su US500) |
| 1492 | XAUUSD · M30 · premium_discount · 2026-12-09T08:30:00Z | **SCARTATO** |  | — | — | — | RR 1.21 sotto la soglia 1.5 |
| 1493 | XAUUSD · M5 · premium_discount · 2026-12-09T08:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0399% sotto pavimento 0.10% (150.29 pip su XAUUSD) |
| 1494 | US30 · H1 · premium_discount · 2026-12-09T08:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0514% sotto pavimento 0.10% (2599.00 pip su US30) |
| 1495 | US500 · M5 · premium_discount · 2026-12-09T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0281% sotto pavimento 0.10% (202.57 pip su US500) |
| 1496 | US30 · M5 · premium_discount · 2026-12-09T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0266% sotto pavimento 0.10% (1342.86 pip su US30) |
| 1497 | US30 · M15 · premium_discount · 2026-12-08T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0132% sotto pavimento 0.10% (669.29 pip su US30) |
| 1498 | US30 · M30 · premium_discount · 2026-12-09T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0416% sotto pavimento 0.10% (2103.00 pip su US30) |
| 1499 | US500 · M30 · premium_discount · 2026-12-09T08:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0586% sotto pavimento 0.10% (423.00 pip su US500) |
| 1500 | XAUUSD · M5 · premium_discount · 2026-12-09T09:05:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO - cervello(blocco_drawdown): Drawdown 53.28% oltre limite 10.00%. |
| 1501 | US500 · M5 · premium_discount · 2026-12-09T09:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0270% sotto pavimento 0.10% (194.86 pip su US500) |
| 1502 | US30 · M5 · premium_discount · 2026-12-09T09:05:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0376% sotto pavimento 0.10% (1904.29 pip su US30) |
| 1503 | XAUUSD · M15 · premium_discount · 2026-12-09T08:30:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO - cervello(blocco_drawdown): Drawdown 53.28% oltre limite 10.00%. |
| 1504 | US30 · M15 · premium_discount · 2026-12-09T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0173% sotto pavimento 0.10% (877.14 pip su US30) |
| 1505 | XAUUSD · M5 · premium_discount · 2026-12-09T09:10:00Z | **NON INVIATO** |  | — | — | — | NON INVIATO - cervello(blocco_drawdown): Drawdown 53.28% oltre limite 10.00%. |
| 1506 | US500 · M5 · premium_discount · 2026-12-09T09:10:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0286% sotto pavimento 0.10% (206.71 pip su US500) |
| 1507 | XAUUSD · M15 · displacement · 2026-12-09T09:15:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1508 | XAUUSD · M15 · premium_discount · 2026-12-09T09:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0716% sotto pavimento 0.10% (270.67 pip su XAUUSD) |
| 1509 | US500 · M5 · premium_discount · 2026-12-09T09:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0304% sotto pavimento 0.10% (219.43 pip su US500) |
| 1510 | US30 · M5 · premium_discount · 2026-12-09T09:15:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0379% sotto pavimento 0.10% (1915.71 pip su US30) |
| 1511 | US500 · M15 · premium_discount · 2026-12-09T08:45:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0446% sotto pavimento 0.10% (322.36 pip su US500) |
| 1512 | XAUUSD · M5 · premium_discount · 2026-12-09T09:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0866% sotto pavimento 0.10% (327.33 pip su XAUUSD) |
| 1513 | US30 · M5 · premium_discount · 2026-12-09T09:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0098% sotto pavimento 0.10% (495.71 pip su US30) |
| 1514 | US500 · M5 · premium_discount · 2026-12-09T09:20:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0153% sotto pavimento 0.10% (110.43 pip su US500) |
| 1515 | XAGUSD · M15 · displacement · 2026-12-09T09:15:00Z | **SCARTATO** |  | — | — | — | gia' scartata dal monitor: controlli non superati: passo_04 |
| 1516 | US500 · M5 · premium_discount · 2026-12-09T09:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0117% sotto pavimento 0.10% (84.71 pip su US500) |
| 1517 | US30 · M5 · premium_discount · 2026-12-09T09:25:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0125% sotto pavimento 0.10% (629.29 pip su US30) |
| 1518 | XAUUSD · M30 · premium_discount · 2026-12-09T09:30:00Z | **INVIATO** | 3778.11 → 3777.86 | 0.01% | 0.0700 | 41.02 | filtri superati: RR 2.00, distanza stop 561.0 pip, confidenza 78/100 (soglia 70), scarto 0.01%, lotti 0.0700 per 41.02 EUR (1.00% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 1519 | US500 · M5 · premium_discount · 2026-12-09T09:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0645% sotto pavimento 0.10% (465.14 pip su US500) |
| 1520 | XAUUSD · M15 · premium_discount · 2026-12-09T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0584% sotto pavimento 0.10% (220.61 pip su XAUUSD) |
| 1521 | XAUUSD · H1 · premium_discount · 2026-12-09T09:00:00Z | **INVIATO** | 3777.81 → 3779.13 | 0.03% | 0.0800 | 42.88 | filtri superati: RR 1.58, distanza stop 668.0 pip, confidenza 78/100 (soglia 70), scarto 0.03%, lotti 0.0800 per 42.88 EUR (1.00% dell'equity) — PRONTO_INVIO: POST /order/market in partenza — INVIATO sul conto demo verif |
| 1522 | US30 · M15 · premium_discount · 2026-12-09T09:30:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0546% sotto pavimento 0.10% (2757.14 pip su US30) |
| 1523 | US30 · M5 · premium_discount · 2026-12-09T09:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0402% sotto pavimento 0.10% (2029.29 pip su US30) |
| 1524 | US500 · M5 · premium_discount · 2026-12-09T09:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0610% sotto pavimento 0.10% (439.86 pip su US500) |
| 1525 | US500 · H1 · premium_discount · 2026-12-09T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0587% sotto pavimento 0.10% (423.00 pip su US500) |
| 1526 | XAUUSD · M5 · premium_discount · 2026-12-09T09:35:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0558% sotto pavimento 0.10% (210.97 pip su XAUUSD) |
| 1527 | US30 · M30 · premium_discount · 2026-12-09T09:00:00Z | **SCARTATO** |  | — | — | — | stop troppo vicino: distanza 0.0020% sotto pavimento 0.10% (103.00 pip su US30) |

## Dettaglio dei tentativi accettati

### XAGUSD · M15 · rejection_wick — INVIATO

- **ID opportunita':** 7751d55a69e4 · **ticket:** 153024057624
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T02:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"estrema": 45.589}
- **Entry / SL / TP segnale:** 45.811 / 45.549 / 46.335 · **RR:** 2.0
- **Confidenza:** media (72/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863832464, volume eseguito 0.01
- **Motore di apprendimento:** nessun parametro appreso per questa strategia/asset (risultati/PARAMETRI_STRATEGIA.json assente o senza questa chiave)
- **Prezzo vivo:** 45.829 alle 2026-12-08T02:59:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.018000000000000682 assoluto · 0.039% · 1.8 pip · 0.069 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 12.88 EUR · distanza esecuzione 0.28000000000000114
- **Esito finale:** CHIUSO · P/L -13.18 · durata 27902s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · rejection_wick — INVIATO

- **ID opportunita':** b8e3e2ac4c68 · **ticket:** 153024057629
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T02:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"estrema": 3770.6}
- **Entry / SL / TP segnale:** 3777.44 / 3768.32 / 3795.68 · **RR:** 2.0
- **Confidenza:** media (72/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863832469, volume eseguito 0.01
- **Motore di apprendimento:** nessun parametro appreso per questa strategia/asset (risultati/PARAMETRI_STRATEGIA.json assente o senza questa chiave)
- **Prezzo vivo:** 3780.33 alle 2026-12-08T02:59:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 2.8899999999998727 assoluto · 0.077% · 289.0 pip · 0.317 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 12.01 EUR · distanza esecuzione 12.009999999999764
- **Esito finale:** CHIUSO · P/L -11.2 · durata 6603s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** d937fd35025f · **ticket:** 153024057632
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T02:40:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3777.46}
- **Entry / SL / TP segnale:** 3777.4 / 3794.56 / 3743.08 · **RR:** 2.0000000000000266
- **Confidenza:** media (71/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863832471, volume eseguito 0.01
- **Motore di apprendimento:** nessun parametro appreso per questa strategia/asset (risultati/PARAMETRI_STRATEGIA.json assente o senza questa chiave)
- **Prezzo vivo:** 3780.33 alle 2026-12-08T02:59:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 2.9299999999998363 assoluto · 0.078% · 293.0 pip · 0.171 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 14.23 EUR · distanza esecuzione 14.230000000000018
- **Esito finale:** CHIUSO · P/L -13.13 · durata 41779s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · rejection_wick — INVIATO

- **ID opportunita':** 433c1d0a8ec1 · **ticket:** 153024057639
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T02:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"estrema": 3789.83}
- **Entry / SL / TP segnale:** 3779.29 / 3792.06 / 3753.75 · **RR:** 2.0
- **Confidenza:** media (72/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863832478, volume eseguito 0.02
- **Motore di apprendimento:** nessun parametro appreso per questa strategia/asset (risultati/PARAMETRI_STRATEGIA.json assente o senza questa chiave)
- **Prezzo vivo:** 3780.33 alle 2026-12-08T02:59:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 1.0399999999999636 assoluto · 0.028% · 104.0 pip · 0.081 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 23.46 EUR · distanza esecuzione 11.730000000000018
- **Esito finale:** CHIUSO · P/L 2.52 · durata 7334s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAGUSD · M15 · sweep_liquidita — INVIATO

- **ID opportunita':** b41631f41eec · **ticket:** 153024057682
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T02:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"livello_rotto": 46.027}
- **Entry / SL / TP segnale:** 45.891 / 46.143 / 45.387 · **RR:** 1.9999999999999718
- **Confidenza:** media (70/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863832506, volume eseguito 0.01
- **Motore di apprendimento:** nessun parametro appreso per questa strategia/asset (risultati/PARAMETRI_STRATEGIA.json assente o senza questa chiave)
- **Prezzo vivo:** 45.829 alle 2026-12-08T02:59:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.06199999999999761 assoluto · 0.135% · 6.2 pip · 0.246 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 14.444 EUR · distanza esecuzione 0.31400000000000006
- **Esito finale:** CHIUSO · P/L 20.21 · durata 34250s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAUUSD · H1 · rejection_wick — INVIATO

- **ID opportunita':** b865274a4a7b · **ticket:** 153024057735
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T02:00:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"estrema": 3777.46}
- **Entry / SL / TP segnale:** 3785.72 / 3777.43 / 3802.3 · **RR:** 2.000000000000055
- **Confidenza:** media (72/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863832529, volume eseguito 0.08
- **Motore di apprendimento:** nessun parametro appreso per questa strategia/asset (risultati/PARAMETRI_STRATEGIA.json assente o senza questa chiave)
- **Prezzo vivo:** 3780.33 alle 2026-12-08T02:59:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 5.389999999999873 assoluto · 0.142% · 539.0 pip · 0.650 della distanza stop
- **Sizing:** 0.08 lotti (passo 0.01) · rischio 23.2 EUR · distanza esecuzione 2.900000000000091
- **Esito finale:** CHIUSO · P/L 0.0 · durata 411s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAUUSD · M15 · poc_vah_val — INVIATO

- **ID opportunita':** 24549119bce4 · **ticket:** 153024073965
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T02:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"poc": 3776.174875, "vah": 3790.736625, "val": 3773.427375}
- **Entry / SL / TP segnale:** 3788.82 / 3792.954339 / 3776.174875 · **RR:** 3.0585602680382142
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863847954, volume eseguito 0.02
- **Motore di apprendimento:** nessun parametro appreso per questa strategia/asset (risultati/PARAMETRI_STRATEGIA.json assente o senza questa chiave)
- **Prezzo vivo:** 3782.34 alle 2026-12-08T03:04:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 6.480000000000018 assoluto · 0.171% · 648.0 pip · 1.567 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 21.2287 EUR · distanza esecuzione 10.614338999999745
- **Esito finale:** CHIUSO · P/L 11.35 · durata 4291s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAGUSD · M30 · sweep_liquidita — INVIATO

- **ID opportunita':** edcd8206b32c · **ticket:** 153024105100
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T02:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"livello_rotto": 46.027}
- **Entry / SL / TP segnale:** 45.857 / 46.133 / 45.305 · **RR:** 1.9999999999999742
- **Confidenza:** media (70/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863877594, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "sweep_liquidita::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.867 alle 2026-12-08T03:12:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.00999999999999801 assoluto · 0.022% · 1.0 pip · 0.036 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 12.236 EUR · distanza esecuzione 0.26600000000000534
- **Esito finale:** CHIUSO · P/L 25.91 · durata 35947s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 80141c045377 · **ticket:** 153024191486
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T03:35:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 45.993}
- **Entry / SL / TP segnale:** 45.995 / 45.597 / 46.791 · **RR:** 2.0000000000000178
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152863959910, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.995 alle 2026-12-08T03:39:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.0 assoluto · 0.000% · 0.0 pip · 0.000 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 18.308 EUR · distanza esecuzione 0.39799999999999613
- **Esito finale:** CHIUSO · P/L -18.61 · durata 25399s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** e916b692fa35 · **ticket:** 153024194538
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T03:40:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 46.001}
- **Entry / SL / TP segnale:** 46.003 / 45.705 / 46.599 · **RR:** 1.9999999999999762
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152863962830, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.993 alle 2026-12-08T03:40:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.00999999999999801 assoluto · 0.022% · 1.0 pip · 0.034 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 13.248 EUR · distanza esecuzione 0.2880000000000038
- **Esito finale:** CHIUSO · P/L -13.62 · durata 2111s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### USDJPY · M15 · choch_mss — INVIATO

- **ID opportunita':** 0b4354dc1aba · **ticket:** 153024206765
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T03:30:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 160.465}
- **Entry / SL / TP segnale:** 160.468 / 160.216 / 160.972 · **RR:** 2.0000000000002256
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152863974485, volume eseguito 0.14
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::USDJPY", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 160.468 alle 2026-12-08T03:44:00Z (GET M1: http://127.0.0.1:8001/history?symbol=USDJPY&timeframe=M1&count=3)
- **Scarto:** 0.0 assoluto · 0.000% · 0.0 pip · 0.000 della distanza stop
- **Sizing:** 0.14 lotti (passo 0.01) · rischio 22.3322 EUR · distanza esecuzione 0.25199999999998113
- **Esito finale:** CHIUSO · P/L 39.85 · durata 80991s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** ac9268a4f7a3 · **ticket:** 153024234529
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T03:50:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3789.13}
- **Entry / SL / TP segnale:** 3789.28 / 3776.64 / 3814.56 · **RR:** 1.999999999999928
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864001157, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3789.28 alle 2026-12-08T03:53:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.0 assoluto · 0.000% · 0.0 pip · 0.000 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 12.64 EUR · distanza esecuzione 12.640000000000327
- **Esito finale:** CHIUSO · P/L -11.8 · durata 1259s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · premium_discount — INVIATO

- **ID opportunita':** fbc3dd42bb32 · **ticket:** 153024255898
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:00:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"range_high": 3790.33, "range_low": 3770.6, "equilibrio": 3780.465}
- **Entry / SL / TP segnale:** 3788.41 / 3792.291714 / 3780.465 · **RR:** 2.0467762436901586
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864021605, volume eseguito 0.04
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3787.12 alle 2026-12-08T04:00:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 1.2899999999999636 assoluto · 0.034% · 129.0 pip · 0.332 della distanza stop
- **Sizing:** 0.04 lotti (passo 0.01) · rischio 20.6869 EUR · distanza esecuzione 5.171714000000065
- **Esito finale:** CHIUSO · P/L 24.47 · durata 658s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### USDJPY · M15 · choch_mss — INVIATO

- **ID opportunita':** 13211ea468be · **ticket:** 153024259708
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:00:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 160.471}
- **Entry / SL / TP segnale:** 160.473 / 160.216 / 160.987 · **RR:** 1.9999999999998894
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864025295, volume eseguito 0.14
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::USDJPY", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 160.474 alle 2026-12-08T04:01:00Z (GET M1: http://127.0.0.1:8001/history?symbol=USDJPY&timeframe=M1&count=3)
- **Scarto:** 0.0009999999999763531 assoluto · 0.001% · 0.1 pip · 0.004 della distanza stop
- **Sizing:** 0.14 lotti (passo 0.01) · rischio 22.864 EUR · distanza esecuzione 0.25799999999998136
- **Esito finale:** CHIUSO · P/L 40.49 · durata 89638s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 0143bbc34378 · **ticket:** 153024294843
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:10:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3780.65}
- **Entry / SL / TP segnale:** 3780.52 / 3791.25 / 3759.06 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864059163, volume eseguito 0.02
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3780.05 alle 2026-12-08T04:11:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.4699999999997999 assoluto · 0.012% · 47.0 pip · 0.044 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 22.4 EUR · distanza esecuzione 11.199999999999818
- **Esito finale:** CHIUSO · P/L 2.04 · durata 3062s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 9ff80afa2a02 · **ticket:** 153024296192
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:10:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 45.807}
- **Entry / SL / TP segnale:** 45.795 / 46.053 / 45.279 · **RR:** 2.0000000000000275
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864060470, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.789 alle 2026-12-08T04:11:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.006000000000000227 assoluto · 0.013% · 0.6 pip · 0.023 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 12.144 EUR · distanza esecuzione 0.2639999999999958
- **Esito finale:** CHIUSO · P/L -12.15 · durata 5969s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 94b3b41b1be3 · **ticket:** 153024311465
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:15:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3776.35}
- **Entry / SL / TP segnale:** 3776.33 / 3791.22 / 3746.55 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864075168, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3776.24 alle 2026-12-08T04:15:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.09000000000014552 assoluto · 0.002% · 9.0 pip · 0.006 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 14.98 EUR · distanza esecuzione 14.980000000000018
- **Esito finale:** CHIUSO · P/L -13.97 · durata 37226s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 046d4c8e0395 · **ticket:** 153024313802
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:15:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 45.707}
- **Entry / SL / TP segnale:** 45.703 / 46.053 / 45.003 · **RR:** 2.0000000000000404
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864077374, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.705 alle 2026-12-08T04:15:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.001999999999995339 assoluto · 0.004% · 0.2 pip · 0.006 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 16.008 EUR · distanza esecuzione 0.347999999999999
- **Esito finale:** CHIUSO · P/L -16.2 · durata 5704s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** a631e3fcc0d1 · **ticket:** 153024335320
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:20:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3774.7}
- **Entry / SL / TP segnale:** 3773.84 / 3791.21 / 3739.1 · **RR:** 2.000000000000026
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864098208, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3774.0 alle 2026-12-08T04:22:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.15999999999985448 assoluto · 0.004% · 16.0 pip · 0.009 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 17.21 EUR · distanza esecuzione 17.210000000000036
- **Esito finale:** CHIUSO · P/L -15.84 · durata 36798s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### USDJPY · M15 · choch_mss — INVIATO

- **ID opportunita':** deb5db4c835e · **ticket:** 153024401317
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:30:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 160.489}
- **Entry / SL / TP segnale:** 160.539 / 160.287 / 161.043 · **RR:** 2.0000000000002256
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864160626, volume eseguito 0.14
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::USDJPY", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 160.538 alle 2026-12-08T04:38:00Z (GET M1: http://127.0.0.1:8001/history?symbol=USDJPY&timeframe=M1&count=3)
- **Scarto:** 0.0009999999999763531 assoluto · 0.001% · 0.1 pip · 0.004 della distanza stop
- **Sizing:** 0.14 lotti (passo 0.01) · rischio 22.2436 EUR · distanza esecuzione 0.2510000000000048
- **Esito finale:** CHIUSO · P/L 40.01 · durata 90121s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAUUSD · M15 · premium_discount — INVIATO

- **ID opportunita':** e06bdaa1bb3a · **ticket:** 153024424418
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"range_high": 3790.33, "range_low": 3770.68, "equilibrio": 3780.505}
- **Entry / SL / TP segnale:** 3772.99 / 3768.888286 / 3780.505 · **RR:** 1.8321608966399188
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864182092, volume eseguito 0.05
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3773.05 alle 2026-12-08T04:45:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.06000000000040018 assoluto · 0.002% · 6.0 pip · 0.015 della distanza stop
- **Sizing:** 0.05 lotti (passo 0.01) · rischio 20.8086 EUR · distanza esecuzione 4.161714000000302
- **Esito finale:** CHIUSO · P/L -19.84 · durata 293s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 3acf2292dff0 · **ticket:** 153024449435
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T04:50:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3769.33}
- **Entry / SL / TP segnale:** 3767.48 / 3784.47 / 3733.5 · **RR:** 2.0000000000000266
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864206203, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3767.13 alle 2026-12-08T04:50:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.34999999999990905 assoluto · 0.009% · 35.0 pip · 0.021 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 17.34 EUR · distanza esecuzione 17.33999999999969
- **Esito finale:** CHIUSO · P/L -15.8 · durata 3632s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 1d4526ff1bd3 · **ticket:** 153024498423
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:00:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 45.867}
- **Entry / SL / TP segnale:** 45.895 / 45.599 / 46.487 · **RR:** 1.999999999999952
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864253146, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.913 alle 2026-12-08T05:02:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.017999999999993577 assoluto · 0.039% · 1.8 pip · 0.061 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 14.444 EUR · distanza esecuzione 0.31400000000000006
- **Esito finale:** CHIUSO · P/L -14.65 · durata 20458s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAGUSD · M15 · sweep_liquidita — INVIATO

- **ID opportunita':** 3c9b7b7c7a96 · **ticket:** 153024534133
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:00:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"livello_rotto": 46.023}
- **Entry / SL / TP segnale:** 45.819 / 46.079 / 45.299 · **RR:** 2.0000000000000275
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864287688, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "sweep_liquidita::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.819 alle 2026-12-08T05:09:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.0 assoluto · 0.000% · 0.0 pip · 0.000 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 11.96 EUR · distanza esecuzione 0.259999999999998
- **Esito finale:** CHIUSO · P/L 23.97 · durata 28937s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAGUSD · M15 · rejection_wick — INVIATO

- **ID opportunita':** 03b549cc6862 · **ticket:** 153024534142
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:00:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"estrema": 46.039}
- **Entry / SL / TP segnale:** 45.819 / 46.079 / 45.299 · **RR:** 2.0000000000000275
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864287697, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "rejection_wick::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.819 alle 2026-12-08T05:09:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.0 assoluto · 0.000% · 0.0 pip · 0.000 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 11.96 EUR · distanza esecuzione 0.259999999999998
- **Esito finale:** CHIUSO · P/L 23.97 · durata 28937s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAUUSD · M15 · premium_discount — INVIATO

- **ID opportunita':** c1fe2d251555 · **ticket:** 153024572754
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:15:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"range_high": 3790.33, "range_low": 3766.33, "equilibrio": 3778.33}
- **Entry / SL / TP segnale:** 3769.98 / 3764.550143 / 3778.33 · **RR:** 1.5377937209027384
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864325020, volume eseguito 0.04
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3770.18 alle 2026-12-08T05:19:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.1999999999998181 assoluto · 0.005% · 20.0 pip · 0.037 della distanza stop
- **Sizing:** 0.04 lotti (passo 0.01) · rischio 22.5194 EUR · distanza esecuzione 5.629856999999902
- **Esito finale:** CHIUSO · P/L 29.19 · durata 946s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAUUSD · H1 · rejection_wick — INVIATO

- **ID opportunita':** eb284bed91d5 · **ticket:** 153024609438
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:00:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"estrema": 3783.48}
- **Entry / SL / TP segnale:** 3775.07 / 3783.51 / 3758.19 · **RR:** 2.0
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864359061, volume eseguito 0.02
- **Motore di apprendimento:** {"chiave_cercata": "rejection_wick::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3775.36 alle 2026-12-08T05:30:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.2899999999999636 assoluto · 0.008% · 29.0 pip · 0.034 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 16.3 EUR · distanza esecuzione 8.150000000000091
- **Esito finale:** CHIUSO · P/L -15.0 · durata 1183s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · rejection_wick — INVIATO

- **ID opportunita':** 43d8749f7672 · **ticket:** 153024685247
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:45:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"estrema": 3781.64}
- **Entry / SL / TP segnale:** 3779.05 / 3783.32 / 3770.51 · **RR:** 2.0
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864431702, volume eseguito 0.05
- **Motore di apprendimento:** {"chiave_cercata": "rejection_wick::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3779.28 alle 2026-12-08T05:46:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.2300000000000182 assoluto · 0.006% · 23.0 pip · 0.054 della distanza stop
- **Sizing:** 0.05 lotti (passo 0.01) · rischio 20.2 EUR · distanza esecuzione 4.039999999999964
- **Esito finale:** CHIUSO · P/L -19.05 · durata 202s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 9e64cc1fefac · **ticket:** 153024704643
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:50:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3783.48}
- **Entry / SL / TP segnale:** 3784.01 / 3768.01 / 3816.01 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864450399, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3784.55 alle 2026-12-08T05:50:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.5399999999999636 assoluto · 0.014% · 54.0 pip · 0.034 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 16.54 EUR · distanza esecuzione 16.539999999999964
- **Esito finale:** CHIUSO · P/L -15.4 · durata 24429s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAGUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** b78fccbfda8c · **ticket:** 153024707294
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 46.039}
- **Entry / SL / TP segnale:** 46.041 / 45.589 / 46.945 · **RR:** 2.0000000000000155
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864452937, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.985 alle 2026-12-08T05:51:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.055999999999997385 assoluto · 0.122% · 5.6 pip · 0.124 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 18.216 EUR · distanza esecuzione 0.3960000000000008
- **Esito finale:** CHIUSO · P/L -18.52 · durata 17533s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** dd8ecadcf9f9 · **ticket:** 153024707303
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:50:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 46.039}
- **Entry / SL / TP segnale:** 46.041 / 45.693 / 46.737 · **RR:** 2.0000000000000204
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864452946, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.985 alle 2026-12-08T05:51:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.055999999999997385 assoluto · 0.122% · 5.6 pip · 0.161 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 13.432 EUR · distanza esecuzione 0.2920000000000016
- **Esito finale:** CHIUSO · P/L -13.71 · durata 6823s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### USDJPY · M15 · choch_mss — INVIATO

- **ID opportunita':** 95b58d4250da · **ticket:** 153024738590
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T05:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 160.587}
- **Entry / SL / TP segnale:** 160.631 / 160.364 / 161.165 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864482958, volume eseguito 0.13
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::USDJPY", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 160.63 alle 2026-12-08T05:57:00Z (GET M1: http://127.0.0.1:8001/history?symbol=USDJPY&timeframe=M1&count=3)
- **Scarto:** 0.0010000000000047748 assoluto · 0.001% · 0.1 pip · 0.004 della distanza stop
- **Sizing:** 0.13 lotti (passo 0.01) · rischio 21.8891 EUR · distanza esecuzione 0.26599999999999113
- **Esito finale:** CHIUSO · P/L -20.2 · durata 5458s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** c1e2938ba9e1 · **ticket:** 153024847316
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T06:20:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3785.83}
- **Entry / SL / TP segnale:** 3785.86 / 3772.86 / 3811.86 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864587609, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3786.04 alle 2026-12-08T06:24:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.1799999999998363 assoluto · 0.005% · 18.0 pip · 0.014 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 13.18 EUR · distanza esecuzione 13.179999999999836
- **Esito finale:** CHIUSO · P/L -12.28 · durata 9023s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** ae7d3d0ad8f2 · **ticket:** 153024852738
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T06:25:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3786.29}
- **Entry / SL / TP segnale:** 3786.38 / 3772.93 / 3813.28 · **RR:** 1.9999999999999662
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864592810, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3786.48 alle 2026-12-08T06:25:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.09999999999990905 assoluto · 0.003% · 10.0 pip · 0.007 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 13.55 EUR · distanza esecuzione 13.550000000000182
- **Esito finale:** CHIUSO · P/L -12.63 · durata 8963s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · premium_discount — INVIATO

- **ID opportunita':** 380b54db7900 · **ticket:** 153024936890
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T06:45:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"range_high": 3787.16, "range_low": 3769.11, "equilibrio": 3778.135}
- **Entry / SL / TP segnale:** 3784.59 / 3788.685143 / 3778.135 · **RR:** 1.576257532398726
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152864674042, volume eseguito 0.05
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3784.28 alle 2026-12-08T06:48:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.30999999999994543 assoluto · 0.008% · 31.0 pip · 0.076 della distanza stop
- **Sizing:** 0.05 lotti (passo 0.01) · rischio 22.0257 EUR · distanza esecuzione 4.405142999999953
- **Esito finale:** CHIUSO · P/L -20.28 · durata 488s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### USDJPY · M15 · choch_mss — INVIATO

- **ID opportunita':** 2078e726666e · **ticket:** 153025003950
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T07:00:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 160.443}
- **Entry / SL / TP segnale:** 160.41 / 160.662 / 159.906 · **RR:** 1.9999999999998872
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864739693, volume eseguito 0.14
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::USDJPY", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 160.416 alle 2026-12-08T07:04:00Z (GET M1: http://127.0.0.1:8001/history?symbol=USDJPY&timeframe=M1&count=3)
- **Scarto:** 0.006000000000000227 assoluto · 0.004% · 0.6 pip · 0.024 della distanza stop
- **Sizing:** 0.14 lotti (passo 0.01) · rischio 21.8005 EUR · distanza esecuzione 0.24600000000000932
- **Esito finale:** CHIUSO · P/L -19.78 · durata 17187s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### USDJPY · M15 · choch_mss — INVIATO

- **ID opportunita':** 715c6883db2b · **ticket:** 153025105992
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T07:15:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 160.387}
- **Entry / SL / TP segnale:** 160.385 / 160.662 / 159.831 · **RR:** 1.9999999999998974
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864839542, volume eseguito 0.12
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::USDJPY", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 160.386 alle 2026-12-08T07:27:00Z (GET M1: http://127.0.0.1:8001/history?symbol=USDJPY&timeframe=M1&count=3)
- **Scarto:** 0.0010000000000047748 assoluto · 0.001% · 0.1 pip · 0.004 della distanza stop
- **Sizing:** 0.12 lotti (passo 0.01) · rischio 20.965 EUR · distanza esecuzione 0.27600000000001046
- **Esito finale:** CHIUSO · P/L -19.02 · durata 15813s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 281fde38ac22 · **ticket:** 153025147271
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T07:35:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3781.61}
- **Entry / SL / TP segnale:** 3781.13 / 3791.42 / 3760.55 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864880119, volume eseguito 0.02
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3780.95 alle 2026-12-08T07:35:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.18000000000029104 assoluto · 0.005% · 18.0 pip · 0.017 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 20.94 EUR · distanza esecuzione 10.470000000000255
- **Esito finale:** CHIUSO · P/L 37.62 · durata 21223s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** e0a8eb486e02 · **ticket:** 153025197252
- **Sessione:** Tokyo (00:00-09:00 UTC) · **barra UTC:** 2026-12-08T07:40:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 45.707}
- **Entry / SL / TP segnale:** 45.697 / 45.973 / 45.145 · **RR:** 2.0000000000000258
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152864929094, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.685 alle 2026-12-08T07:44:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.012000000000000455 assoluto · 0.026% · 1.2 pip · 0.043 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 13.248 EUR · distanza esecuzione 0.2879999999999967
- **Esito finale:** CHIUSO · P/L 24.8 · durata 20593s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### EURUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** dc10aed63fbf · **ticket:** 153025514358
- **Sessione:** Londra (08:00-17:00 UTC) · **barra UTC:** 2026-12-08T08:45:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 1.08573}
- **Entry / SL / TP segnale:** 1.08549 / 1.088 / 1.08047 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152865238232, volume eseguito 0.09
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::EURUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 1.08554 alle 2026-12-08T08:48:00Z (GET M1: http://127.0.0.1:8001/history?symbol=EURUSD&timeframe=M1&count=3)
- **Scarto:** 4.999999999988347e-05 assoluto · 0.005% · 0.5 pip · 0.020 della distanza stop
- **Sizing:** 0.09 lotti (passo 0.01) · rischio 20.3688 EUR · distanza esecuzione 0.0024600000000001288
- **Esito finale:** APERTO · P/L -6.88 · durata 89468s · ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto

### XAUUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** feac566138c4 · **ticket:** 153025546784
- **Sessione:** Londra (08:00-17:00 UTC) · **barra UTC:** 2026-12-08T08:45:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3773.39}
- **Entry / SL / TP segnale:** 3772.88 / 3792.14 / 3734.36 · **RR:** 2.0000000000000235
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152865269823, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3772.95 alle 2026-12-08T08:55:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.06999999999970896 assoluto · 0.002% · 7.0 pip · 0.004 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 19.19 EUR · distanza esecuzione 19.190000000000055
- **Esito finale:** CHIUSO · P/L -17.67 · durata 20463s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** e89e8d1d2cd7 · **ticket:** 153025546787
- **Sessione:** Londra (08:00-17:00 UTC) · **barra UTC:** 2026-12-08T08:55:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3773.53}
- **Entry / SL / TP segnale:** 3772.88 / 3785.19 / 3748.26 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152865269826, volume eseguito 0.01
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3772.95 alle 2026-12-08T08:55:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.06999999999970896 assoluto · 0.002% · 7.0 pip · 0.006 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 12.24 EUR · distanza esecuzione 12.240000000000236
- **Esito finale:** CHIUSO · P/L -11.35 · durata 5689s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### USDJPY · M15 · choch_mss — INVIATO

- **ID opportunita':** c14c77540f96 · **ticket:** 153025552942
- **Sessione:** Londra (08:00-17:00 UTC) · **barra UTC:** 2026-12-08T08:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 160.566}
- **Entry / SL / TP segnale:** 160.581 / 160.33 / 161.083 · **RR:** 2.0000000000002265
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152865275880, volume eseguito 0.13
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::USDJPY", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 160.585 alle 2026-12-08T08:56:00Z (GET M1: http://127.0.0.1:8001/history?symbol=USDJPY&timeframe=M1&count=3)
- **Scarto:** 0.004000000000019099 assoluto · 0.002% · 0.4 pip · 0.016 della distanza stop
- **Sizing:** 0.13 lotti (passo 0.01) · rischio 20.9839 EUR · distanza esecuzione 0.25499999999999545
- **Esito finale:** CHIUSO · P/L 36.7 · durata 75468s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### USDJPY · M15 · choch_mss — INVIATO

- **ID opportunita':** fd2635b9a773 · **ticket:** 153025584297
- **Sessione:** Londra (08:00-17:00 UTC) · **barra UTC:** 2026-12-08T09:00:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 160.595}
- **Entry / SL / TP segnale:** 160.6 / 160.33 / 161.14 · **RR:** 2.0000000000001052
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita · deal 152865306270, volume eseguito 0.13
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::USDJPY", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 160.594 alle 2026-12-08T09:02:00Z (GET M1: http://127.0.0.1:8001/history?symbol=USDJPY&timeframe=M1&count=3)
- **Scarto:** 0.006000000000000227 assoluto · 0.004% · 0.6 pip · 0.022 della distanza stop
- **Sizing:** 0.13 lotti (passo 0.01) · rischio 21.7246 EUR · distanza esecuzione 0.2639999999999816
- **Esito finale:** CHIUSO · P/L 40.25 · durata 75382s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAUUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** c2080a843a9f · **ticket:** 600496322
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T13:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 3758.49}
- **Entry / SL / TP segnale:** 3757.74 / 3788.78 / 3695.66 · **RR:** 1.9999999999999707
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3757.82 alle 2026-12-08T13:30:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.08000000000038199 assoluto · 0.002% · 8.0 pip · 0.003 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 30.96 EUR · distanza esecuzione 30.960000000000036
- **Esito finale:** CHIUSO · P/L -28.94 · durata 3830s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAGUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** ee3ccd2277e7 · **ticket:** 600498125
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T13:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"struttura_rotta": 45.036}
- **Entry / SL / TP segnale:** 45.029 / 45.775 / 43.537 · **RR:** 2.000000000000019
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.027 alle 2026-12-08T13:32:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.0020000000000024443 assoluto · 0.004% · 0.2 pip · 0.003 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 34.408 EUR · distanza esecuzione 0.7479999999999976
- **Esito finale:** APERTO · P/L -11.69 · durata 70147s · ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto

### XAGUSD · M15 · sweep_liquidita — INVIATO

- **ID opportunita':** 2819334f574b · **ticket:** 600503542
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T13:30:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"livello_rotto": 45.036}
- **Entry / SL / TP segnale:** 45.183 / 44.908 / 45.733 · **RR:** 2.0
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "sweep_liquidita::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.172 alle 2026-12-08T13:38:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.011000000000002785 assoluto · 0.024% · 1.1 pip · 0.040 della distanza stop
- **Sizing:** 0.04 lotti (passo 0.01) · rischio 48.576 EUR · distanza esecuzione 0.2639999999999958
- **Esito finale:** CHIUSO · P/L -61.4 · durata 34552s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · rejection_wick — INVIATO

- **ID opportunita':** 694594c95407 · **ticket:** 600511997
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T13:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"estrema": 3762.67}
- **Entry / SL / TP segnale:** 3765.97 / 3761.18 / 3775.55 · **RR:** 2.000000000000095
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "rejection_wick::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3765.66 alle 2026-12-08T13:50:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.30999999999994543 assoluto · 0.008% · 31.0 pip · 0.065 della distanza stop
- **Sizing:** 0.11 lotti (passo 0.01) · rischio 49.28 EUR · distanza esecuzione 4.480000000000018
- **Esito finale:** CHIUSO · P/L 95.46 · durata 779s · successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)

### XAUUSD · M15 · sweep_liquidita — INVIATO

- **ID opportunita':** 6c426e900900 · **ticket:** 600521564
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T13:30:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"livello_rotto": 3758.49}
- **Entry / SL / TP segnale:** 3760.38 / 3756.11 / 3768.92 · **RR:** 2.0
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "sweep_liquidita::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3767.82 alle 2026-12-08T14:00:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 7.440000000000055 assoluto · 0.198% · 744.0 pip · 1.742 della distanza stop
- **Sizing:** 0.04 lotti (passo 0.01) · rischio 46.84 EUR · distanza esecuzione 11.710000000000036
- **Esito finale:** CHIUSO · P/L 3.13 · durata 31s · successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 7af90c5687a6 · **ticket:** 600524664
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:00:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3774.03}
- **Entry / SL / TP segnale:** 3774.09 / 3755.86 / 3810.55 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3775.28 alle 2026-12-08T14:03:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 1.1900000000000546 assoluto · 0.032% · 119.0 pip · 0.065 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 38.84 EUR · distanza esecuzione 19.420000000000073
- **Esito finale:** CHIUSO · P/L -37.04 · durata 26218s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · premium_discount — INVIATO

- **ID opportunita':** b9338521c7ae · **ticket:** 600532253
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:15:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"range_high": 3776.9, "range_low": 3756.91, "equilibrio": 3766.905}
- **Entry / SL / TP segnale:** 3774.4 / 3778.439857 / 3766.905 · **RR:** 1.8552636887890692
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3774.37 alle 2026-12-08T14:15:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.03000000000020009 assoluto · 0.001% · 3.0 pip · 0.007 della distanza stop
- **Sizing:** 0.12 lotti (passo 0.01) · rischio 48.8383 EUR · distanza esecuzione 4.069856999999956
- **Esito finale:** CHIUSO · P/L -47.88 · durata 99s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 401d459c8416 · **ticket:** 600533305
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:15:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3775.63}
- **Entry / SL / TP segnale:** 3776.03 / 3755.88 / 3816.33 · **RR:** 1.9999999999999774
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3776.17 alle 2026-12-08T14:15:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.13999999999987267 assoluto · 0.004% · 14.0 pip · 0.007 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 40.58 EUR · distanza esecuzione 20.289999999999964
- **Esito finale:** CHIUSO · P/L -38.48 · durata 25451s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### EURUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** 40888bedd40b · **ticket:** 600534460
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:15:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 1.08566}
- **Entry / SL / TP segnale:** 1.0858 / 1.08326 / 1.09088 · **RR:** 1.9999999999998253
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::EURUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 1.08578 alle 2026-12-08T14:16:00Z (GET M1: http://127.0.0.1:8001/history?symbol=EURUSD&timeframe=M1&count=3)
- **Scarto:** 2.0000000000131024e-05 assoluto · 0.002% · 0.2 pip · 0.008 della distanza stop
- **Sizing:** 0.21 lotti (passo 0.01) · rischio 48.6864 EUR · distanza esecuzione 0.0025200000000000777
- **Esito finale:** APERTO · P/L 16.62 · durata 67498s · ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** a400d3a15596 · **ticket:** 600540885
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:25:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3778.36}
- **Entry / SL / TP segnale:** 3780.08 / 3761.65 / 3816.94 · **RR:** 2.000000000000025
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3779.18 alle 2026-12-08T14:25:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.900000000000091 assoluto · 0.024% · 90.0 pip · 0.049 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 35.06 EUR · distanza esecuzione 17.529999999999745
- **Esito finale:** CHIUSO · P/L -33.36 · durata 20043s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** e010f923498e · **ticket:** 600544907
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:25:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 45.291}
- **Entry / SL / TP segnale:** 45.302 / 44.99 / 45.926 · **RR:** 2.0000000000000226
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.289 alle 2026-12-08T14:28:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.012999999999998124 assoluto · 0.029% · 1.3 pip · 0.042 della distanza stop
- **Sizing:** 0.03 lotti (passo 0.01) · rischio 41.262 EUR · distanza esecuzione 0.2989999999999995
- **Esito finale:** CHIUSO · P/L -47.7 · durata 3542s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** bcaedf34a510 · **ticket:** 600547619
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:30:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3783.88}
- **Entry / SL / TP segnale:** 3784.54 / 3755.32 / 3842.98 · **RR:** 2.0000000000000155
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3785.28 alle 2026-12-08T14:30:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.7400000000002365 assoluto · 0.020% · 74.0 pip · 0.025 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 29.96 EUR · distanza esecuzione 29.960000000000036
- **Esito finale:** CHIUSO · P/L -28.66 · durata 25509s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 8c99d21aabd7 · **ticket:** 600550222
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:30:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 45.326}
- **Entry / SL / TP segnale:** 45.34 / 44.99 / 46.04 · **RR:** 1.9999999999999798
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.339 alle 2026-12-08T14:31:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.0010000000000047748 assoluto · 0.002% · 0.1 pip · 0.003 della distanza stop
- **Sizing:** 0.03 lotti (passo 0.01) · rischio 48.162 EUR · distanza esecuzione 0.34899999999999665
- **Esito finale:** CHIUSO · P/L -56.2 · durata 3380s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### GBPUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** bf684f91bf24 · **ticket:** 600556699
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:30:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 1.30002}
- **Entry / SL / TP segnale:** 1.30016 / 1.29765 / 1.30518 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::GBPUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 1.30015 alle 2026-12-08T14:34:00Z (GET M1: http://127.0.0.1:8001/history?symbol=GBPUSD&timeframe=M1&count=3)
- **Scarto:** 1.0000000000065512e-05 assoluto · 0.001% · 0.1 pip · 0.004 della distanza stop
- **Sizing:** 0.17 lotti (passo 0.01) · rischio 49.725 EUR · distanza esecuzione 0.0024999999999999467
- **Esito finale:** APERTO · P/L 36.14 · durata 66423s · ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto

### XAUUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** e768864c33c1 · **ticket:** 600559798
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:35:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 3788.68}
- **Entry / SL / TP segnale:** 3788.99 / 3763.68 / 3839.61 · **RR:** 2.0000000000000178
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3790.71 alle 2026-12-08T14:36:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 1.7200000000002547 assoluto · 0.045% · 172.0 pip · 0.068 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 27.03 EUR · distanza esecuzione 27.0300000000002
- **Esito finale:** CHIUSO · P/L -26.17 · durata 19052s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAGUSD · M5 · choch_mss — INVIATO

- **ID opportunita':** 885fc06b8b96 · **ticket:** 600560164
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:35:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 45.459}
- **Entry / SL / TP segnale:** 45.491 / 45.023 / 46.427 · **RR:** 2.000000000000015
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.47 alle 2026-12-08T14:36:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.021000000000000796 assoluto · 0.046% · 2.1 pip · 0.045 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 41.124 EUR · distanza esecuzione 0.4469999999999956
- **Esito finale:** CHIUSO · P/L -46.2 · durata 3046s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### EURUSD · M15 · choch_mss — INVIATO

- **ID opportunita':** e64f80131265 · **ticket:** 600565892
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:30:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"struttura_rotta": 1.08663}
- **Entry / SL / TP segnale:** 1.08665 / 1.08326 / 1.09343 · **RR:** 2.0
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "choch_mss::EURUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 1.08667 alle 2026-12-08T14:37:00Z (GET M1: http://127.0.0.1:8001/history?symbol=EURUSD&timeframe=M1&count=3)
- **Scarto:** 2.0000000000131024e-05 assoluto · 0.002% · 0.2 pip · 0.006 della distanza stop
- **Sizing:** 0.16 lotti (passo 0.01) · rischio 50.1952 EUR · distanza esecuzione 0.003410000000000135
- **Esito finale:** APERTO · P/L -0.88 · durata 66256s · ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto

### XAGUSD · M15 · sweep_liquidita — INVIATO

- **ID opportunita':** 4d49985c35ea · **ticket:** 600567489
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"livello_rotto": 45.602}
- **Entry / SL / TP segnale:** 45.485 / 45.739 / 44.977 · **RR:** 2.000000000000028
- **Confidenza:** media (73/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, passo_05, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "sweep_liquidita::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.5 alle 2026-12-08T14:38:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.015000000000000568 assoluto · 0.033% · 1.5 pip · 0.059 della distanza stop
- **Sizing:** 0.04 lotti (passo 0.01) · rischio 43.976 EUR · distanza esecuzione 0.23899999999999721
- **Esito finale:** CHIUSO · P/L 96.94 · durata 3486s · successo: target raggiunto, il deal di chiusura riporta il motivo TP

### XAUUSD · M5 · premium_discount — INVIATO

- **ID opportunita':** f134a9af4398 · **ticket:** 600577642
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"range_high": 3801.22, "range_low": 3773.45, "equilibrio": 3787.335}
- **Entry / SL / TP segnale:** 3777.28 / 3772.235429 / 3787.335 · **RR:** 1.9932319319123704
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3779.04 alle 2026-12-08T14:45:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 1.7599999999997635 assoluto · 0.047% · 176.0 pip · 0.349 della distanza stop
- **Sizing:** 0.07 lotti (passo 0.01) · rischio 47.632 EUR · distanza esecuzione 6.804571000000124
- **Esito finale:** CHIUSO · P/L -51.11 · durata 234s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAGUSD · M30 · rejection_wick — INVIATO

- **ID opportunita':** 7521f6f9a72d · **ticket:** 600580505
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"estrema": 45.699}
- **Entry / SL / TP segnale:** 45.284 / 45.729 / 44.394 · **RR:** 2.0
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "rejection_wick::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.279 alle 2026-12-08T14:47:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.0049999999999954525 assoluto · 0.011% · 0.5 pip · 0.011 della distanza stop
- **Sizing:** 0.02 lotti (passo 0.01) · rischio 41.4 EUR · distanza esecuzione 0.44999999999999574
- **Esito finale:** CHIUSO · P/L 84.61 · durata 37241s · successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)

### XAGUSD · H1 · rejection_wick — INVIATO

- **ID opportunita':** e30470dd05a7 · **ticket:** 600583276
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:00:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"estrema": 45.699}
- **Entry / SL / TP segnale:** 45.178 / 45.729 / 44.076 · **RR:** 1.9999999999999871
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "rejection_wick::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.169 alle 2026-12-08T14:49:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.009000000000000341 assoluto · 0.020% · 0.9 pip · 0.016 della distanza stop
- **Sizing:** 0.01 lotti (passo 0.01) · rischio 25.76 EUR · distanza esecuzione 0.5600000000000023
- **Esito finale:** APERTO · P/L -5.57 · durata 65553s · ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto

### XAGUSD · M15 · rejection_wick — INVIATO

- **ID opportunita':** 99fceae4ee46 · **ticket:** 600588637
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T14:45:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"estrema": 45.112}
- **Entry / SL / TP segnale:** 45.366 / 45.072 / 45.954 · **RR:** 2.000000000000024
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "rejection_wick::XAGUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 45.351 alle 2026-12-08T14:52:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAGUSD&timeframe=M1&count=3)
- **Scarto:** 0.015000000000000568 assoluto · 0.033% · 1.5 pip · 0.051 della distanza stop
- **Sizing:** 0.03 lotti (passo 0.01) · rischio 38.502 EUR · distanza esecuzione 0.27899999999999636
- **Esito finale:** CHIUSO · P/L -46.31 · durata 1907s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M15 · rejection_wick — INVIATO

- **ID opportunita':** 6e5250a722e6 · **ticket:** 600603890
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T15:00:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"estrema": 3788.17}
- **Entry / SL / TP segnale:** 3785.94 / 3790.24 / 3777.34 · **RR:** 2.0000000000001057
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "rejection_wick::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3786.45 alle 2026-12-08T15:02:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.5099999999997635 assoluto · 0.013% · 51.0 pip · 0.119 della distanza stop
- **Sizing:** 0.13 lotti (passo 0.01) · rischio 49.27 EUR · distanza esecuzione 3.7899999999999636
- **Esito finale:** CHIUSO · P/L -56.51 · durata 123s · fallimento: stop colpito, il deal di chiusura riporta il motivo SL

### XAUUSD · M5 · premium_discount — INVIATO

- **ID opportunita':** 6d9046ce4998 · **ticket:** 600626754
- **Sessione:** Londra/New York (overlap 13:00-17:00 UTC) · **barra UTC:** 2026-12-08T15:20:00Z (in formazione)
- **Direzione:** LONG · **livelli chiave:** {"range_high": 3791.3, "range_low": 3773.27, "equilibrio": 3782.285}
- **Entry / SL / TP segnale:** 3775.81 / 3771.692571 / 3782.285 · **RR:** 1.5725832795174035
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3776.1 alle 2026-12-08T15:23:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.2899999999999636 assoluto · 0.008% · 29.0 pip · 0.070 della distanza stop
- **Sizing:** 0.1 lotti (passo 0.01) · rischio 44.0743 EUR · distanza esecuzione 4.4074289999998655
- **Esito finale:** CHIUSO · P/L -46.34 · durata 555s · fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)

### XAUUSD · M30 · premium_discount — INVIATO

- **ID opportunita':** 12e6f6a39c68 · **ticket:** 153032461579
- **Sessione:** Londra (08:00-17:00 UTC) · **barra UTC:** 2026-12-09T09:30:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"range_high": 3783.69, "range_low": 3750.07, "equilibrio": 3766.88}
- **Entry / SL / TP segnale:** 3778.11 / 3783.72 / 3766.88 · **RR:** 2.001782531194416
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152871850037, volume eseguito 0.07
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3777.86 alle 2026-12-09T09:30:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 0.25 assoluto · 0.007% · 25.0 pip · 0.045 della distanza stop
- **Sizing:** 0.07 lotti (passo 0.01) · rischio 41.02 EUR · distanza esecuzione 5.859999999999673
- **Esito finale:** APERTO · P/L -21.97 · durata 566s · ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto

### XAUUSD · H1 · premium_discount — INVIATO

- **ID opportunita':** 1e88db1a5050 · **ticket:** 153032470317
- **Sessione:** Londra (08:00-17:00 UTC) · **barra UTC:** 2026-12-09T09:00:00Z (in formazione)
- **Direzione:** SHORT · **livelli chiave:** {"range_high": 3784.46, "range_low": 3750.07, "equilibrio": 3767.265}
- **Entry / SL / TP segnale:** 3777.81 / 3784.49 / 3767.265 · **RR:** 1.578592814371307
- **Confidenza:** alta (78/100) (soglia 70.0)
- **Motivazione:** presenti controlli da confermare: passo_02, passo_03, tf_M15
- **Esito del ponte:** eseguita · deal 152871858090, volume eseguito 0.08
- **Motore di apprendimento:** {"chiave_cercata": "premium_discount::XAUUSD", "voce_trovata": null, "nota": "nessuna voce per questa strategia/asset"}
- **Prezzo vivo:** 3779.13 alle 2026-12-09T09:31:00Z (GET M1: http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=3)
- **Scarto:** 1.3200000000001637 assoluto · 0.035% · 132.0 pip · 0.198 della distanza stop
- **Sizing:** 0.08 lotti (passo 0.01) · rischio 42.88 EUR · distanza esecuzione 5.359999999999673
- **Esito finale:** APERTO · P/L -16.5 · durata 488s · ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto

---

**Nota.** Le opportunita' sono su barra in formazione: il prezzo segnale e' provvisorio. Il prezzo vivo e' sempre riletto dal ponte e mai inventato. Nessun ordine e' stato inviato in modalita' DRY-RUN.
