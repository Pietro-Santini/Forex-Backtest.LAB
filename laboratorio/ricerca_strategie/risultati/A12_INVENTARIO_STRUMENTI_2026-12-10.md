# A12 — Inventario strumenti/indicatori (misura da codice, 10 dicembre 2026)

**Blocco A, A12.** Inventario estratto da codice (sola lettura). Nessuna opinione: ogni riga punta a file/funzione.

## Tabella

| Nome (codice/UI) | Dove (file:riga/funzione) | Tipo | Usato in decisione o solo visualizzato | Evidenza |
|---|---|---|---|---|
| VWAP ancorato (disegno/strumento) | `app.html:15998` `computeAnchoredVWAP()`; UI `app.html:3201,3267+,4620,4628,4903,4951,4953` | Prezzo/Volume (overlay) | Visualizzato (linea VWAP + dev.std/bande nel disegno); base di calcolo grafico, non ordine diretto | Calcola VWAP tipico pesato volume cumulato; opzioni visuali/bande in modale VWAP |
| Profilo volumetrico (ancorato/intervallo fisso, disegno) | `app.html:16030` `computeVolumeProfile()` / `_computeVolumeProfileUncached()`; UI/tool `app.html:4620,4903,4951` | Volume/Prezzo (profilo) | Visualizzato (istogramma volume buy/sell, POC/VAH/VAL/ob) | Distribuisce volume per bucket prezzo, separa up/down; cache per redraw |
| POC / VAH / VAL / Value Area (dentro profilo volume) | `app.html:3267,3273,3279,3285,3288` + stile `vpIndDefaultStyle()` `app.html:18539+` | Volume/Prezzo (livelli profilo) | Visualizzato | Controlli UI "Mostra POC/VAH/VAL", "Sviluppo POC/VA" |
| Order Book Profile / Dominance (bucket) | `app.html` `bucketOrderBookDominanceProfile(...)` (sezione order book) | Volume/Order book (overlay) | Visualizzato | Somma volumi bid/ask osservati da `orderBookHistoryByAsset` |
| TVP 3D (Temporal Volume Profile 3D) | `app.html:23665` `INDICATOR_DEFS.tvp3d` | Indicatore volume/grafico 3D | Solo visualizzato | `compute()` vuoto; `render -> tvp3dRender` |
| Profili volumetrici giornalieri | `app.html:23673` `INDICATOR_DEFS.vp_daily` | Indicatore volume/sessione temporale | Solo visualizzato | Disegnati nel ciclo dei disegni (`buildVpIndicatorVirtualDrawings()`) |
| Profili volumetrici delle sessioni | `app.html:23678` `INDICATOR_DEFS.vp_sessions`; `VP_IND_SESSIONS_DEFAULT` `app.html:18539+` | Indicatore volume/sessioni | Solo visualizzato | Genera profili per sessione (Sydney/Tokyo/Londra/New York) |
| Volume (default) | `app.html:23697` `INDICATOR_DEFS.volume_default` | Volume (overlay) | Solo visualizzato | Barre volume up/down; in Storico mostra avviso (disponibile in Live) |
| Support & Resistance Levels with Breaks [LuxAlgo] | `app.html:23762` `INDICATOR_DEFS.sr_breaks` | Prezzo/Struttura S/R (overlay) | Visualizzato + segnali grafici "B/Wick" | Pivot high/low, livelli S/R, rotture; filtro volume opzionale |
| Moving Average Exponential [EMA] | `app.html:23889` `INDICATOR_DEFS.ema_ind` | Indicatore trend/media | Solo visualizzato (overlay) | EMA + smoothing opzionale (SMA/SMA+BB/EMA/SMMA/WMA/VWMA) e bande BB |
| Buyside & Sellside Liquidity [LuxAlgo] | `app.html:23980` `INDICATOR_DEFS.bsl_ssl_fvg` | Liquidità/Prezzo (overlay) | Visualizzato (livelli BSL/SSL) | Disegna lati buy/sell liquidity |
| ICT Reversal Setup [Quant] | `app.html:24249` `INDICATOR_DEFS.ict_reversal_setup` | ICT/Struttura (overlay + dashboard) | Visualizzato; logica setup (pivot/MSS/FVG/breaker) | Parametri pivot/FVG/breaker/dashboard/trend bias interno |
| Order Blocks (OB) | `app.html:24455` `INDICATOR_DEFS.order_blocks` | ICT/Prezzo (zone) | Visualizzato; rilevamento/mitigazione zone | Regole struttura/impulso/entrambe; traccia mitigazione |
| Script personalizzato (Pine-like) | `app.html:24207` `INDICATOR_DEFS.custom_script` | Indicatore custom/script | Solo visualizzato (plot linee) | Compila/esegue sottoinsieme Pine-like; plotta valori; errori mostrati |
| Indicatore convertito con AI | `app.html:24610` `INDICATOR_DEFS.ai_converted` | Indicatore custom/AI wrapper | Solo visualizzato (wrapper) | Flusso conversione AI |
| Scaletta setup (motore condiviso) | `app.html:24641` "SCALETTA DEI SETUP..." + `scalettaSegna/scarta` (es. 24865-25051) | Decisione/Setup (filtro segnali) | Usato in decisione/filtro setup | Segna passi ok/ko e può scartare (es. bias orario contrario) |
| Bias trend/orario (filtro setup) | `app.html:24839-25261` (`bias`, `biasTf`, `biasEma`, `Trend Bias`) | Filtro decisionale/trend | Usato in decisione/filtro | Calcola bias HTF con EMA; se contrario scarta setup |
| Auto bot/indicatori (switch replay/backtest) | `app.html:3428,5490-5534,22981` `fblReplayAutoBotBloccato()` | Esecuzione/controllo automazioni | Usato in decisione di esecuzione automatica | In replay/backtest blocca auto-aperture bot/indicatori |
| Linee Alarm (disegno/strumento) | `app.html:3675-3682,4587-4590,4903` (`toolAlarmLine`) | Avviso/prezzo (trigger) | Alert (suono/avviso), non ordine trade | Linea posizionabile; trigger su attraversamento prezzo |
| Sessioni grafico/indicatori volumetrici | `app.html:18539+` `VP_IND_SESSIONS_DEFAULT`; `app.html:4031` sessioni globali bot | Sessioni/tempo | Visualizzato + configurazione globale bot | Sydney/Tokyo/Londra/New York |
| Filtro news (impostazioni grafico) | `app.html:998,3348,3643,3646-3648` (`newsFilter*`) | News/filtro informativo | Visualizzato/filtro UI (non evidenza blocco ordini backend) | Filtri Low/Medium/High |
| Spread (input/costo simulato) | `app.html:4256,4261,4758-4760` | Costi/esecuzione | Usato nel modello prezzo/costo e simulazione | BUY/ASK = BID+spread |
| Commissioni / swap | `app.html:2600,3466,6368,7858,7926` | Costi/rischio-PnL | Usato in calcolo PnL/netto/BE | BE a profitto netto 0 con commissioni/swap |
| ML / lezioni ML (UI bot) | `app.html:4042-4047` | ML/analisi | Visualizzato (lettura lezioni) | "Lezioni ML in sola lettura" |
| Python decide ed apre (selettore) | `app.html:4010` | Esecuzione/decisione | Usato in decisione routing ordini | Browser non invia ordine vero per 9 indicatori automatici se attivo (demo) |
| Volumetria live (report VPOC/VA/zero print/LVN proxy) | `laboratorio/ricerca_strategie/volumetria_live.py:70,171,203,235,288,362` | Volume/contesto (report JSON) | Supporto analisi/decisione (report) | VPOC, VAH/VAL, VA%, zero-print, zone basso volume |
| ICT/SMC detector | `laboratorio/ricerca_strategie/analista_ict.py:158..452` | Struttura mercato/ICT/contesto | Usato in analisi/decisione (non ordine diretto) | swing/liquidity/FVG/IFVG/OB/BOS/CHOCH/displacement/premium-discount/session/prev day/confluenze |
| Guardie stop/RR/attribuzione/coerenza/chase/spread | `laboratorio/ricerca_strategie/guardie_stop_rr.py:44..350` | Rischio/guardie pre-trade | Usato in decisione (blocchi/valutazioni) | Modulo guardie pure |
| Sizing rischio % | `laboratorio/ricerca_strategie/sizing_rischio.py:30` | Rischio/position sizing | Usato in decisione sizing | Lotti da rischio percentuale |
| Sessioni mercato / DST / conversioni orarie | `laboratorio/ricerca_strategie/sessioni_mercato.py:116,128,195,203` | Sessioni/tempo | Usato in normalizzazione orari/decisione | Fonte verità unica sessioni/orari |
| Costi di uscita / pareggio vero / take-minimo misura | `laboratorio/ricerca_strategie/costi_uscita.py` | Costi/esecuzione/rischio | Usato in decisione (pareggio/uscita/take minimo) | Modello costi commissione/spread/valuta quote |
| MFE/MAE da M1 | `laboratorio/ricerca_strategie/mfe_mae_m1.py:185,267,395` | Misura performance trade | Analisi/valutazione | MFE/MAE su candele M1 |
| Confidenza progressiva | `laboratorio/ricerca_strategie/confidenza_progressiva.py:39,110` | ML/governance rischio | Usato in decisione (soglia confidenza) | Soglia/livello in base a stats |
| DXY conferma (non blocco) | `laboratorio/ricerca_strategie/dxy_conferma.py:244,282,327,369` | Macro/conferma segnale | Usato in decisione come conferma (mai blocco) | Conferma DXY |
| Motore apprendimento (parametri/decisioni) | `laboratorio/ricerca_strategie/motore_apprendimento.py:131,400,520` | ML/apprendimento parametri | Usato in decisione adattiva parametri | Aggrega statistiche trade e decide parametri |
| A2 misure (WR/PF/filtri/MFE/SL) | `laboratorio/ricerca_strategie/a2_misure.py:62,205,293,915` | Analisi statistica | Analisi/report | Misure su trade broker/filtri/percorso |
| Regola inversione opposta | `laboratorio/ricerca_strategie/regola_inversione_opposta.py:38,52` | Regola esecuzione/rischio | Usato in decisione | Valuta chiusura posizione opposta prima di aprire |
| Ponte MT5 - endpoint operativi/lettura | `installer_build/build/bridge.py:22,26-28,578-589,696,747` | Esecuzione/ponte broker | Usato in esecuzione reale (ordini) e monitoraggio | `/health`, `/order/*`, `/symbol-check`, `/symbols` ecc. |
| Feed server MT5 - endpoint dati mercato | `installer_build/build/mt5_feed_server.py:48-49,578,696,746,799,872,982,1107,1244-1263` | Dati mercato/feed | Supporto dati (input a decisioni/UI) | storia/tick/orderbook WS e health |

## Duplicati / ridondanze evidenti

- **Volume Profile**: più implementazioni (app profili disegno, indicatori VP giornalieri/sessioni, `volumetria_live.py` report). Stesso dominio, motori diversi.
- **Sessioni**: `VP_IND_SESSIONS_DEFAULT` (app), sessioni globali bot UI, `sessioni_mercato.py` (canonico DST/finestre). Rischio deriva.
- **S/R e struttura ICT**: `sr_breaks`/`order_blocks`/ICT setup in app + detector ICT in `analista_ict.py`. Sovrapposizione concettuale.
- **EMA/medie**: EMA con smoothing multiplo, ma nessun indicatore "SMA/medie" dedicato separato.
- **Costi spread/commissioni/swap**: UI app + `costi_uscita.py` (due motori stesso dominio).

## Mancanti rispetto a scaletta A12 (VWAP, medie, RSI, MACD, volume profile/POC/VAH/VAL, EMA, ADX, ATR, sessioni, livelli H/L, spread/commissioni/ML/bias/filtro news)

| Voce A12 | Stato | Nota |
|---|---|---|
| VWAP | Presente | `computeAnchoredVWAP()` + strumento ancorato |
| Medie | Parziale | EMA presente; smoothing SMA/WMA/SMMA/VWMA ma nessun indicatore "Medie/SMA" dedicato |
| RSI | Mancante | Nessun indicatore RSI in `app.html` |
| MACD | Mancante | Nessun indicatore MACD in `app.html` |
| Volume profile / POC / VAH / VAL | Presente | profili + controlli POC/VAH/VAL |
| EMA | Presente | `ema_ind` |
| ADX | Mancante | Nessun indicatore ADX |
| ATR | Mancante come indicatore standalone (parziale interno) | ATR usato come parametro interno (`fvgAtrLen`) in ICT Reversal Setup |
| Sessioni | Presente | app + `sessioni_mercato.py` |
| Livelli H/L | Parziale | `session_high_low`/`prev_day_high_low` in `analista_ict.py`; nessun indicatore unico H/L nominato in chart |
| Spread/commissioni | Presente | UI + `costi_uscita.py` |
| ML | Presente | UI ML + moduli apprendimento/confidenza |
| Bias | Presente | bias trend/HTF in setup |
| Filtro news | Presente (UI/filtro) | filtri news in app; nessuna evidenza di blocco news lato esecuzione qui |

## Limiti
- Inventario da codice (grep/lettura). Non dimostra performance o correttezza dei segnali.
- "Usato in decisione" = evidenza di uso in logica/filtro/calcolo; non significa "profittevole".
