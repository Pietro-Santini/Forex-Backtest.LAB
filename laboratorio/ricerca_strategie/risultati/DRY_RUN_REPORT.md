# DRY RUN REPORT — esecutore ordini demo

**Data e ora UTC:** 2026-12-09T09:39:30Z · **modalita' della corsa:** LIVE · **POST effettuate:** 0

## Dichiarazione

**ZERO ordini sono stati inviati. Nessuna chiamata POST e' stata fatta in questa corsa.** Sono state eseguite solo GET di sola lettura e scritti solo i file in `risultati/`.

## Verifica del conto (sola lettura)

- `GET http://127.0.0.1:8000/health` → status **ok**
- `GET http://127.0.0.1:8000/account` → login **10013846026**, server **MetaQuotes-Demo**, trade_mode **0**, reale **False**
- **Esito verifica demo:** DEMO CONFERMATO — procedure sbloccate

## Numeri della prova

| Misura | Valore |
|---|---:|
| Opportunita' lette da OPPORTUNITA_LIVE.json | 20 |
| Duplicati rimossi (asset+TF+barra+formazione) | 7 |
| Righe scritte nel registro | 1527 |
| Candidate che passano tutti i filtri prima del tetto posizioni | 150 |
| Candidate eseguibili (con prezzo vivo e sizing) | 70 |
| Esito DRY-RUN | 0 |
| Esito PRONTO_INVIO (decisa dal motore, POST in partenza) | 0 |
| Esito INVIATO (eseguita, con ticket) | 70 |
| Esito RIFIUTATO_PONTE (pronta, il ponte ha detto no) | 0 |
| Esito NON INVIATO | 128 |
| Soglia di confidenza applicata | 70/100 |
| Righe riparate dal giornale ESITI_POST.jsonl | 0 |
| Righe con motore di apprendimento attivo | 1384 |
| Candidate riprezzate | 0 |
| Scartate | 1329 |
| Posizioni demo aperte prima della corsa | 8 |
| Slot disponibili (tetto 100) | 92 |
| Sizing medio dei candidati | 0.048429 lotti |
| Rischio totale dei candidati | 1858.62 EUR |
| Rischio totale in % dell'equity | 40.1443 |
| Equity usata per il calcolo | 4629.85 EUR |

## Fonti di validazione lette

- `VALIDAZIONI_LIVE_SALE.md`: assente · righe tabella: 0 · categorie: {}
- `VALIDAZIONI_LIVE_SALE.json`: assente
- Nota: VALIDAZIONI_LIVE_SALE non presente: filtro calcolato dai dati live.

## Freni di emergenza dichiarati

- Rischio per singolo trade: **1.00%** dell'equity (scelta del proprietario).
- **Massimo 10 posizioni demo aperte PER ASSET** (regola del proprietario, configurabile con `FBL_MAX_POSIZIONI_PER_ASSET`): se un asset ne ha gia' 5, la candidata viene rifiutata prima di qualunque altro controllo.
- Vecchio freno globale **100** posizioni, solo tecnico e configurabile con `FBL_MAX_POSIZIONI_APERTE`: non blocca prima del tetto per asset.
- Massimo **0** ordini al giorno, contati nel registro (tetto configurabile con `FBL_MAX_ORDINI_GIORNO`).
- **Una sola posizione aperta per coppia (nome_formazione/regola, asset)** — regola §12: il dedup e' su tempo assoluto della candela + direzione + strategia, non sull'indice relativo. Multiple solo con scaletta TP dichiarata (`tps`, `scaletta`, `scaletta_tp_targets` o `tp1,tp2,...`) con almeno due target sullo stesso segnale (variabile `FBL_UNA_POSIZIONE_PER_STRATEGIA`, default 1, forzata a 1 dal loop).
- Rifiuti per una-posizione-strategia: **0**; segnali ricalcolati: **10**; scalette non dichiarate: **0**.
- La guardia agisce SOLO sulle nuove aperture: non chiude alcuna posizione. Le eccedenze pre-esistenti restano fuori regola finche' non si chiudono da sole (decisione del proprietario, 30 novembre 2026).
- Invio reale solo con `FBL_ORDINI_DEMO=1` **e** conto demo verificato di nuovo subito prima di ogni POST.

## Tetto posizioni per asset — decisione del proprietario

«Adesso lasciamo stare [le posizioni], poi facciamo in modo di tenere massimo 5 posizioni massime per ogni asset diverso».

**Posizioni demo aperte lette da `GET /positions`: 8.**

| Asset | Posizioni aperte | Stato |
|---|---:|---|
| EURUSD | 3 | libero |
| GBPUSD | 2 | libero |
| XAUUSD | 3 | libero |

**Dichiarazione:** Nessun asset e' al tetto: tutti gli asset restano liberi.
Candidate rifiutate dal nuovo tetto in questa corsa: **60**.

## Prova interna (senza POST)

Esito complessivo: **OK**. Con 5 posizioni XAUUSD finte: candidata XAUUSD → NON INVIATO (NON INVIATO — tetto 10 posizioni per asset raggiunto (asset=XAUUSD, aperte=10)); candidata EURUSD → PRONTO_INVIO (supera gli altri filtri: lotti 0.43, RR 1.9999999999998224); stessa candidata con confidenza 60/100 → SCARTATO (confidenza 60/100 sotto la soglia 70).

## Candidati della corsa

- **XAGUSD M15 rejection_wick** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 12.88 EUR di rischio, scarto 0.039%, ticket 153024057624. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M15 rejection_wick** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 12.01 EUR di rischio, scarto 0.077%, ticket 153024057629. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 14.23 EUR di rischio, scarto 0.078%, ticket 153024057632. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M15 rejection_wick** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.02 lotti, 23.46 EUR di rischio, scarto 0.028%, ticket 153024057639. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAGUSD M15 sweep_liquidita** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 14.444 EUR di rischio, scarto 0.135%, ticket 153024057682. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD H1 rejection_wick** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.08 lotti, 23.2 EUR di rischio, scarto 0.142%, ticket 153024057735. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M15 poc_vah_val** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.02 lotti, 21.2287 EUR di rischio, scarto 0.171%, ticket 153024073965. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAGUSD M30 sweep_liquidita** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 12.236 EUR di rischio, scarto 0.022%, ticket 153024105100. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAGUSD M5 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 18.308 EUR di rischio, scarto 0.000%, ticket 153024191486. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 13.248 EUR di rischio, scarto 0.022%, ticket 153024194538. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **USDJPY M15 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.14 lotti, 22.3322 EUR di rischio, scarto 0.000%, ticket 153024206765. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 12.64 EUR di rischio, scarto 0.000%, ticket 153024234529. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M15 premium_discount** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.04 lotti, 20.6869 EUR di rischio, scarto 0.034%, ticket 153024255898. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **USDJPY M15 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.14 lotti, 22.864 EUR di rischio, scarto 0.001%, ticket 153024259708. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.02 lotti, 22.4 EUR di rischio, scarto 0.012%, ticket 153024294843. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 12.144 EUR di rischio, scarto 0.013%, ticket 153024296192. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 14.98 EUR di rischio, scarto 0.002%, ticket 153024311465. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 16.008 EUR di rischio, scarto 0.004%, ticket 153024313802. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 17.21 EUR di rischio, scarto 0.004%, ticket 153024335320. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **USDJPY M15 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.14 lotti, 22.2436 EUR di rischio, scarto 0.001%, ticket 153024401317. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M15 premium_discount** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.05 lotti, 20.8086 EUR di rischio, scarto 0.002%, ticket 153024424418. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 17.34 EUR di rischio, scarto 0.009%, ticket 153024449435. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 14.444 EUR di rischio, scarto 0.039%, ticket 153024498423. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M15 sweep_liquidita** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 11.96 EUR di rischio, scarto 0.000%, ticket 153024534133. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAGUSD M15 rejection_wick** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 11.96 EUR di rischio, scarto 0.000%, ticket 153024534142. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M15 premium_discount** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.04 lotti, 22.5194 EUR di rischio, scarto 0.005%, ticket 153024572754. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD H1 rejection_wick** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.02 lotti, 16.3 EUR di rischio, scarto 0.008%, ticket 153024609438. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M15 rejection_wick** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.05 lotti, 20.2 EUR di rischio, scarto 0.006%, ticket 153024685247. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M5 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 16.54 EUR di rischio, scarto 0.014%, ticket 153024704643. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M15 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 18.216 EUR di rischio, scarto 0.122%, ticket 153024707294. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 13.432 EUR di rischio, scarto 0.122%, ticket 153024707303. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **USDJPY M15 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.13 lotti, 21.8891 EUR di rischio, scarto 0.001%, ticket 153024738590. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 13.18 EUR di rischio, scarto 0.005%, ticket 153024847316. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (LONG, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 13.55 EUR di rischio, scarto 0.003%, ticket 153024852738. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M15 premium_discount** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.05 lotti, 22.0257 EUR di rischio, scarto 0.008%, ticket 153024936890. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **USDJPY M15 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.14 lotti, 21.8005 EUR di rischio, scarto 0.004%, ticket 153025003950. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **USDJPY M15 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.12 lotti, 20.965 EUR di rischio, scarto 0.001%, ticket 153025105992. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.02 lotti, 20.94 EUR di rischio, scarto 0.005%, ticket 153025147271. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (SHORT, Tokyo (00:00-09:00 UTC)) — esito INVIATO, 0.01 lotti, 13.248 EUR di rischio, scarto 0.026%, ticket 153025197252. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **EURUSD M15 choch_mss** (SHORT, Londra (08:00-17:00 UTC)) — esito INVIATO, 0.09 lotti, 20.3688 EUR di rischio, scarto 0.005%, ticket 153025514358. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M15 choch_mss** (SHORT, Londra (08:00-17:00 UTC)) — esito INVIATO, 0.01 lotti, 19.19 EUR di rischio, scarto 0.002%, ticket 153025546784. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (SHORT, Londra (08:00-17:00 UTC)) — esito INVIATO, 0.01 lotti, 12.24 EUR di rischio, scarto 0.002%, ticket 153025546787. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **USDJPY M15 choch_mss** (LONG, Londra (08:00-17:00 UTC)) — esito INVIATO, 0.13 lotti, 20.9839 EUR di rischio, scarto 0.002%, ticket 153025552942. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **USDJPY M15 choch_mss** (LONG, Londra (08:00-17:00 UTC)) — esito INVIATO, 0.13 lotti, 21.7246 EUR di rischio, scarto 0.004%, ticket 153025584297. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M15 choch_mss** (SHORT, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.01 lotti, 30.96 EUR di rischio, scarto 0.002%, ticket 600496322. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M15 choch_mss** (SHORT, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.01 lotti, 34.408 EUR di rischio, scarto 0.004%, ticket 600498125. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M15 sweep_liquidita** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.04 lotti, 48.576 EUR di rischio, scarto 0.024%, ticket 600503542. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M15 rejection_wick** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.11 lotti, 49.28 EUR di rischio, scarto 0.008%, ticket 600511997. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M15 sweep_liquidita** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.04 lotti, 46.84 EUR di rischio, scarto 0.198%, ticket 600521564. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M5 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.02 lotti, 38.84 EUR di rischio, scarto 0.032%, ticket 600524664. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M15 premium_discount** (SHORT, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.12 lotti, 48.8383 EUR di rischio, scarto 0.001%, ticket 600532253. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M5 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.02 lotti, 40.58 EUR di rischio, scarto 0.004%, ticket 600533305. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **EURUSD M15 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.21 lotti, 48.6864 EUR di rischio, scarto 0.002%, ticket 600534460. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.02 lotti, 35.06 EUR di rischio, scarto 0.024%, ticket 600540885. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.03 lotti, 41.262 EUR di rischio, scarto 0.029%, ticket 600544907. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M15 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.01 lotti, 29.96 EUR di rischio, scarto 0.020%, ticket 600547619. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.03 lotti, 48.162 EUR di rischio, scarto 0.002%, ticket 600550222. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **GBPUSD M15 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.17 lotti, 49.725 EUR di rischio, scarto 0.001%, ticket 600556699. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAUUSD M5 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.01 lotti, 27.03 EUR di rischio, scarto 0.045%, ticket 600559798. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M5 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.02 lotti, 41.124 EUR di rischio, scarto 0.046%, ticket 600560164. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **EURUSD M15 choch_mss** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.16 lotti, 50.1952 EUR di rischio, scarto 0.002%, ticket 600565892. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_08, tf_M15
- **XAGUSD M15 sweep_liquidita** (SHORT, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.04 lotti, 43.976 EUR di rischio, scarto 0.033%, ticket 600567489. Motivazione: presenti controlli da confermare: passo_02, passo_03, passo_05, tf_M15
- **XAUUSD M5 premium_discount** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.07 lotti, 47.632 EUR di rischio, scarto 0.047%, ticket 600577642. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAGUSD M30 rejection_wick** (SHORT, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.02 lotti, 41.4 EUR di rischio, scarto 0.011%, ticket 600580505. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAGUSD H1 rejection_wick** (SHORT, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.01 lotti, 25.76 EUR di rischio, scarto 0.020%, ticket 600583276. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAGUSD M15 rejection_wick** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.03 lotti, 38.502 EUR di rischio, scarto 0.033%, ticket 600588637. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M15 rejection_wick** (SHORT, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.13 lotti, 49.27 EUR di rischio, scarto 0.013%, ticket 600603890. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M5 premium_discount** (LONG, Londra/New York (overlap 13:00-17:00 UTC)) — esito INVIATO, 0.1 lotti, 44.0743 EUR di rischio, scarto 0.008%, ticket 600626754. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD M30 premium_discount** (SHORT, Londra (08:00-17:00 UTC)) — esito INVIATO, 0.07 lotti, 41.02 EUR di rischio, scarto 0.007%, ticket 153032461579. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15
- **XAUUSD H1 premium_discount** (SHORT, Londra (08:00-17:00 UTC)) — esito INVIATO, 0.08 lotti, 42.88 EUR di rischio, scarto 0.035%, ticket 153032470317. Motivazione: presenti controlli da confermare: passo_02, passo_03, tf_M15

## Nota operativa

Tutte le opportunita' del monitor sono su barra in formazione: il prezzo segnale e' provvisorio e il prezzo vivo e' riletto a ogni corsa. Se il prezzo si e' mosso oltre l'1% dal segnale (regola gia' usata da `tgPiano()` nell'app), l'opportunita' viene scartata. Nessun prezzo viene inventato: se `GET /history` non risponde, l'opportunita' e' scartata.
