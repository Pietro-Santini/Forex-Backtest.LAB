# P0-1 v2 — Esiti chiusi (fonte ML_POST_TRADE, FTMO esclusi per misura)

**DICHIARAZIONE FONTE (obbligatoria):**
- Conto dichiarato dall'OWNER/MSG-0020: **10013846026 MetaQuotes-Demo** (operazioni storiche dichiarate qui).
- Fonte dati usata: laboratorio/ricerca_strategie/risultati/ML_POST_TRADE.json (rigenerato 2026-12-08 dopo guardia esito APERTA).
- Fonte posizione nei record: REGISTRO_TRADE_LIVE.json. Il campo ccount_login NON è presente nei record: l'attribuzione a 10013846026 resta dichiarazione OWNER, non prova interna del record.
- Filtro applicato (misura mia, GET /history_deals finestra ampia sul terminale connesso 1515430247 FTMO-Demo, 2026-12-08): 4 ticket su 24 chiuse risultano nello storico FTMO connesso -> esclusi.
- Ticket FTMO esclusi: 600496322 (XAUUSD SELL LOSS pnl=-28.94 EUR), 600511997 (XAUUSD BUY WIN pnl=95.46 EUR), 600521564 (XAUUSD BUY WIN pnl=3.13 EUR), 600532253 (XAUUSD SELL LOSS pnl=-47.88 EUR)
- Cosa prova il filtro: quei 4 non sono MetaQuotes e i 20 restanti non risultano nello storico FTMO connesso al momento della misura. Cosa NON prova: che i 20 siano del conto 10013846026 (attribuzione OWNER).
- NOTA correzione: una precedente versione di questo report escludeva solo 2 FTMO (600511997,600521564) perché basata su misura incompleta; la misura corrente su /history_deals (14 posizioni) trova 4 match. Questo file corregge quel conteggio.
- Periodo (apertura_utc min..max) sulle 20 tenute: 2026-12-08T02:59:59Z .. 2026-12-08T06:48:26Z
- Numero operazioni chiuse usate: **20** (esclusi 4 FTMO; totale chiuse nel file 24; APERTE escluse).

## Definizioni
- WIN: esito==WIN (PnL > 0). LOSS: esito==LOSS (PnL < 0). BE: esito==BE (PnL == 0).
- APERTA: nessun esito (guardia MSG-0020), escluse dal denominatore.

## Misure (20 chiuse, FTMO esclusi)
- WIN=5 LOSS=14 BE=1 denominatore=20
- Win rate (includendo BE): **25.0%**
- Win rate (escludendo BE): **26.32%**
- PnL netto totale: **-144.19 EUR**
- Media vincita: **13.91 EUR** (n=5)
- Media perdita: **-15.27 EUR** (n=14)
- Rapporto medio |vincita/perdita| (proxy PnL, non R): **0.911**

## Confronto popolazioni (misurato)
- 24 chiuse totali (miste): WIN=7 LOSS=16 BE=1, WR 29.17%/30.43% (con/senza BE), PnL -122.42 EUR.
- 4 FTMO escluse: WIN=2 LOSS=2 BE=0, WR 50.0%/50.0%, PnL 21.77 EUR.
- 20 non-FTMO: WIN=5 LOSS=14 BE=1, WR 25.0%/26.32%, PnL -144.19 EUR.

## Limiti dichiarati
- MFE/MAE non ricalcolati qui trade-per-trade da candele M1; storico MetaQuotes non raggiungibile via /history_deals mentre il terminale è su FTMO.
- Distanza ingresso-TP in pip non calcolata (PIP_SIZE_MANIFEST incompleto; MSG-0021/P0-2).
- Timeframe per trade non affidabile (MSG-0006/0012).
- Campione 20 non-FTMO: insufficiente per walk-forward OOS (P0-5 sospeso; servono >=100).

## File generati
- P0_1_ESITI_CHIUSI_SOLO_METAQUOTES_V2.csv (20 righe, FTMO esclusi)
