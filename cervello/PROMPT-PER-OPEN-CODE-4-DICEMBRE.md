# Promemoria di lavoro per Open Code — Forex Backtest LAB, 4 dicembre 2026 (notte)

Scritto dal proprietario come regola: **tutto quello che si scopre e si cura va trasportato sui
file inerenti del progetto** (`cervello/DIARIO.md`, `cervello/BUG.md`, `cervello/LEZIONI.md`,
`cervello/LISTA-MAIN-PROPRIETARIO.md` e questo file), con numeri e file:riga, per non perdere mai
il filo e per poter suddividere i compiti fra più intelligenze artificiali senza ripetere il lavoro
già pagato. Questo file è il **prompt da incollare** all'inizio di una sessione nuova.

Stato del repo all'atto della scrittura: `origin/main` = **2.2.178** (commit `b5cc6d6`), collaudo
GitHub verde (run 47217327893), collaudo locale verde. Cure **non ancora committate** nella working
tree (agenti al lavoro): `app.html` +126/−11 e numerosi file Python in
`laboratorio/ricerca_strategie/`.

---

## 1. La cura madre: perché gli ordini non partivano (CHIUSA, PUBBLICATA, VERIFICATA DAL VIVO)

**2.2.178** — misurato il 3 dicembre sera: con Python 3.14.7 + MetaTrader5 5.0.6231 + terminale
build 6368, `order_check`/`order_send` rispondono `None` con `-2 "Unnamed arguments not allowed"`
quando ricevono un `**kwargs` **vuoto**; la stessa chiamata senza kwargs funziona. Quattro
intermediari inoltravano `**{}`: `_Mt5LockingProxy._chiamata_serializzata` (`bridge.py`),
`_mt5_call` (`mt5_feed_server.py`), `_mt5_call_annuncia` e `_mt5_call_attendi`
(`mt5_order_worker.py`). Sintomo: 590 risposte 502 su `/order/market`, 7 righe `-2` nei log,
`/health` 503 "canale trading rotto", worker `ok:false`.

Verifica dal vivo dopo installazione (sul PC del proprietario, su sua richiesta esplicita):
versione 2.2.178, worker `/health` `{"ok":true}`, ponte `/health` 200 `mt5_connesso:true` su
MetaQuotes-Demo 10013846026, ordine di prova EURUSD BUY 0,01 eseguito in 0,063 s (ticket
153008398887) e chiuso (retcode 10009), prova manuale del proprietario riuscita. Banco
`laboratorio/ponte/test_kwargs_vuoti_mt5.py` (7 prove, due con la libreria vera). Lezione 49 in
`cervello/LEZIONI.md`. **Il canale ordini è guarito: da qui in poi i risultati veri si leggono.**

## 2. Difetti aperti, misurati il 3–4 dicembre (questo è il lavoro-resto)

**(a) POSIZIONI DUPLICATE — PRIORITÀ ASSOLOTA, in cura.** Il bot apre più posizioni sullo stesso
segnale: 3 XAGUSD in 14 secondi (2026-12-04T00:00:06/13/20 UTC, stesso commento `FBL-Demo-af901807`),
8 GBPUSD in 47 secondi con lo stesso SL/TP, e altre 10 XAUUSD in mezz'ora (25 posizioni, −140,23 EUR
alle 00:40). Viola la regola §12 di `cervello/REGOLE.md` (una posizione per coppia
strategia/indicatore + asset; dedup su chiave stabile = tempo assoluto della candela + direzione +
strategia). L'anti-doppione esiste in codice ma è cieco:
`esecutore_demo_live.py:495-545` `prepara_regola_unica()` (3 guardie: dati mancanti ~521,
`segnali_gia_visti` ~525, `conta_posizioni_per_strategia` ~475-482), commento ordine a ~2055
(`FBL-Demo-{id_opportunita[:8]}`). Causa probabile da misurare: il registro non scrive il `ticket`
(0 ticket su 7.436 righe) → il collegamento posizione→strategia della terza guardia non può
funzionare. Il proprietario ha scelto di **non** fermare il ciclo aperture in attesa della cura.
`esecutore_demo_loop.py` lancia un processo nuovo ogni 5 s → una cura salvata ha effetto entro 5 s.

**(b) REGISTRO DEI TRADE NON ALLINEATO.** `REGISTRO_TRADE_LIVE.json`: 7.436 tentativi,
`inviate: 0`, 0 ticket, 389 `invio_tentato` tutti `SCARTATO`, e le 6 opportunità davvero eseguite
stamattina risultano «SCARTATO, blocco di sicurezza /health 503». Scrive l'ultima valutazione, non
l'esito del POST. In cura: esito `PRONTO_INVIO`, `ticket`/`deal` alla riuscita, file
`risultati/RIFIUTI_PONTE.md` (conteggio per giorno/asset/HTTP). 57 file `.tmp` residui per 668 MB.

**(c) GESTIONE POSIZIONI: 0 AZIONI.** 18 decisioni di break-even/trailing rifiutate dal ponte con
**esito non salvato** (`controllo_posizioni_live.py:998` tronca a 150 caratteri, `salva()`
riscrive `controllo_posizioni_eventi.json` vuoto → oggi `[]`), 14 giri senza struttura valutabile
(feed storico giù, WinError 10061), un solo interruttore per chiusura E spostamento stop
(`post_modify` ~645-651). In cura: evento per giorno con motivo completo + codice HTTP, due
interruttori separati, conteggio `giri_senza_struttura`.

**(d) CONFIDENZA MORTA.** `monitor_live_opportunita.py:stato_finale()` (~598-615):
`50 + 8*ok − 12*falliti − 3*attenzione` satura a 95 con controlli scritti a mano → 95/100 sul 100%
delle 1.580 decisioni di oggi; l'esecutore non la usa come soglia (decidono solo checklist falliti +
RR ≥ 1,5). In cura: punteggio misurato, esclusione dei "non verificabili", soglia vera
`FBL_SOGLIA_CONFIDENZA`.

**(e) APPRENDIMENTO APERTO.** `ml_post_trade.py` misura (65 chiuse, 48 proposte numerate) ma
`motore_apprendimento.py` **non è agganciato a nessun loop**: `PARAMETRI_STRATEGIA.json` non
esiste → `esecutore_demo_live.py:626-660` cade in fail-safe silenzioso; il motore raggruppa per
`nome_formazione` che oggi vale sempre "dato non disponibile" → genera la chiave `NON_ATTRIBUITA`
che l'esecutore non incontrerebbe mai. `apprendimento_ict.py` fermo al 1/12, `apprendimento_live.py`
al 30/11. In cura: loop nuovo + `chiave_strategia()` unica + tetto di prudenza (min 25 trade).

**(f) MOTORI SPENTI.** `osserva_trade_live.py` (buco di 19 ore negli eventi: 03:16:40→22:05:40Z),
`esiti_condivisi.py` (output fermo da 3 giorni, nessun loop lo chiama), `apertura_live_coda.py`
(mai avviata). Da riavviare nel custode senza toccare gli 8 processi vivi.

**(g) SESSIONI/ORARI/NOTIZIE/TETTO/SPREAD** (misurato, rapporti dettagliati in DIARIO 4 dicembre):
- tetto giornaliero 0 = nessun tetto: **funziona**;
- sessioni: 4 definizioni divergenti (`controllo_posizioni_live.py:314-317` UTC, pannello
  `app.html:43013` Roma locale, `chiudi_sessione_live.py:307-312`, `monitor_live_opportunita.py:186-197`),
  **nessun filtro di sessione in apertura**, **1 ora di scarto** locale/UTC non convertito;
- filtro notizie high: **non esiste** nel percorso che apre (campo salvato, 0 usi; `/news` del ponte
  mai chiamata; unico freno attivo = sale Telegram `app.html:48727-48754`, 15+15 minuti);
- chiusura in prossimità del cambio sessione: la regola giusta è **"N minuti PRIMA del cambio
  sessione"** (NON dopo) — `controllo_posizioni_live.py:274-287` la implementa, ma **la decisione
  finale di chiudere o meno deve prenderla l'ANALISTA internamente**, usando quella regola come uno
  degli ingressi insieme agli altri (struttura, P/L, progresso verso il target). Precisazione del
  proprietario del 4 dicembre 2026: «deve essere n minuti prima non dopo e l'analista sarà in grado
  di decidere se effettivamente chiuderla o meno con quella regola, è una scelta che calcola lui
  internamente come avevo spiegato prima». Quindi: la regola temporale è un **segnale**, non un
  interruttore; chi decide è il motore delle decisioni (`decidi()`), non una soglia fissa.
- spread di apertura sessione e statistiche sessioni precedenti: **non esistono**.

**(h) POPUP DI CONFERMA ORDINI MANUALI — CHIUSA in working tree.** Causa misurata: `popupTargetDoc()`
(`app.html:13537`) sceglieva il documento con `document.hasFocus()` invece della regola giusta
(`popupHostDoc()` `app.html:39439`, `lastInteractionDoc`): con il grafico staccato il popup di
conferma compariva nella pagina principale, dove l'utente non guarda. Cura: `popupTargetDoc()`
rimanda a `popupHostDoc()`. Banco nuovo `laboratorio/app/conferma_ordine_manuale.test.mjs` (4/4,
rosso prima).

**(i) CACHE/PRESTAZIONI ANALISTA.** `analista_ict.py` ricalcola tutto da zero ogni ~85 s (7 asset ×
7 timeframe, 18.830 candele, 22–25 s, 41% di un nucleo, 46,2 MB scritti, 554 MB/min riletti dal
monitor). Il 95% del costo M1 sta in due scansioni lineari con `iso()` dentro un ciclo
(`ifvg_detector` ~231, `order_block_detector` ~272). Cura a rischio zero misurata: indice per tempo
→ M1 2.927 ms → 557 ms, **output identico**. La scorciatoia "ricalcolo solo la coda" è misurata
**infedele** (6–23% di oggetti diversi) → non farla.

**(j) ANALISI MULTI-ASSET/MULTI-TIMEFRAME: 2 asset su 7 sono muti.** `confluenze()` (~442) arrotonda
con chiave fissa 0,01 e pip sempre quello di XAUUSD (~499, ~520); `equal_highs_lows` usa `TOLL_PIP`
assoluto 0,5. Risultato misurato: EURUSD 6 confluenze (contro 195 possibili) e GBPUSD 6 (contro 227),
**0 sweep** su entrambe; XAUUSD 3.816 sweep. Con tolleranza in pip dell'asset i numeri diventano
confrontabili (2.000–3.300 per asset).

**(k) CONCETTI ICT MANCANTI.** Calcolati oggi: BOS, CHoCH, FVG, IFVG, order block, displacement,
liquidity sweep, premium/discount, prev_day/session high-low. **Mancanti** (0 occorrenze): Judas
swing, silver bullet, AMD, CRT, BPR, SMT divergence, unicorn, turtle soup, breaker block, dealing
range, killzone orarie, equal high/low. Richiesta del proprietario: analista **a blocchi** (un modulo
per concetto + registro unico, non un blocco unico).

**(l) STRUMENTI VOLUMETRICI** (progetto pronto, non implementato): POC/VAL/VAH calcolati due volte
(browser `app.html:15590/15688`, Python `agente7_segnali.py::_profilo()` 120 bin, VA 70%) ma **mai
usati nelle decisioni**; footprint/heatmap calcolati e archiviati ma solo disegno; zero print
(`app.html:59526-59560`) e LVN (`app.html:15770`) calcolati e mai tracciati; AMD/dominio esistono
(`AMD_POC_TRADE_DEF` `app.html:19066-19260`, fuori da `FBL_MOTORE_REGOLE`). Costanti duplicate da
unificare: VA% 0,70 in tre posti, LVN 15/8 in quattro, sessioni in cinque, RR 1.5 in cinque.

## 3. Come lavorare (regole non negoziabili, già in `cervello/REGOLE.md`)

- Italiano ovunque; nessun identificativo di modello; nessuna chiave API; solo conto demo.
- **Ogni cura ha un test che misura il comportamento** (non il testo del sorgente) e va visto
  **rosso prima**.
- Dopo ogni modifica a `app.html`: `node laboratorio/strumenti/sintassi_app.mjs`.
- Pubblicare solo con collaudo completo verde, **e conta quello di GitHub** (la prova di carico
  `ombra_multi_asset.test.mjs` test 1327 cade a intermittenza su GitHub: rapporto 1,1247 contro
  soglia 1,2; in locale passa — rilanciare con `gh workflow run collaudo.yml --ref main`).
- **Mai aggiornare l'applicazione in uso** senza richiesta esplicita del proprietario; il push è
  l'ultimo passo dell'agente. I loop Python girano dal repository: una cura salvata ha effetto entro
  5 s senza riavviare il custode; l'exe ha bisogno del Setup nuovo.
- Quando più agenti toccano `app.html`: solo `edit` con stringhe esatte, rileggere prima di ogni
  modifica, non riscrivere mai l'intero file, aree assegnate distinte.
- Memoria: `cervello/` si **aggiunge** in testa, mai riscrivere; prima di un commit controllare
  `git diff --stat` su `cervello/` (devono comparire solo aggiunzioni).

## 4. Ordine di lavoro consigliato per la prossima sessione

1. Chiudere e testare la cura anti-doppione (a) — è in corso, effetto immediato al salvataggio.
2. Pubblicare 2.2.179 con (h), (b), (c), (d) e le cure `app.html` dei disegni in arrivo.
3. Riavviare i motori spenti (f) e il loop del motore apprendimento (e).
4. Poi, in ordine di effetto misurabile: (i) indice per tempo → (j) tolleranza in pip → (k)
   analista a blocchi con i concetti mancanti → (l) strumenti volumetrici in osservazione.
5. Ogni passo: rosso → verde → sintassi → collaudo completo → commit → push → verifica GitHub.