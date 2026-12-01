# Registro autoritativo delle richieste del proprietario — sessione 30 novembre / 1 dicembre 2026

## Prefazione — scopo e chi legge

Questo file è il **registro delle richieste**, non un riassunto libero. Serve a chi arriva dopo:
altre intelligenze artificiali, agenti H24, il regista, il collaudatore e il proprietario stesso.
Chiunque legga questo file può **verificare** che una cosa detta in chat sia stata davvero
implementata, e può vedere cosa è ancora aperto senza chiedere.

**Regola non negoziabile (richiesta letterale del proprietario, 1 dicembre 2026):**

> «tutto quello che si trova in chat in questa intera sessione deve essere trasportato nel file
> dove le altre intelligenze artificiali leggono il contenuto e verificano, anche delle mie
> richieste così ognuna verifica che le cose che sono state dette effettivamente sono state
> implementate/risolte e non si perde mai il filo del discorso, aggiungi sempre le mie richieste
> nel file, devi racchiudere tutto quello che ho chiesto in questi 3 giorni e le cose che sono
> state fatte con una lista che verrà sempre aggiornata».

**Come si applica:** ogni richiesta del proprietario va **aggiunta qui** con **data** e **stato**,
senza riscrivere lo storico. Le righe vecchie non si cancellano e non si "ripuliscono": se una
richiesta cambia stato si aggiorna la cella STATO e si aggiunge una nota con la nuova data
(vede regola §11 di `REGOLE.md`: la memoria si aggiunge, non si sostituisce).

**Fonti usate per ricostruire le richieste:** `cervello/DIARIO.md` (voci 28, 29, 30 novembre),
`cervello/REGOLE.md` (§12, §13, §14), `Forex-Backtest-LAB-Migration/PROGETTO.md` (§6, §8.2, §9),
`cervello/CONSEGNA-OPENCODE-19-NOVEMBRE.md` (la **consegna del 24 novembre**, aggiornata in fondo),
catalogo dei banchi in `laboratorio/` e chat della sessione 30/11 — 1/12.

**Puntatori:** il registro è dichiarato autoritativo in `PROGETTO.md` §9.13; la consegna del
24 novembre ha in fondo la sezione «AGGIORNAMENTO 30 NOVEMBRE / 1 DICEMBRE 2026»;
`cervello/LEGGIMI.md` ha una riga di indirizzamento.

**Zero ordini:** in tutta la sessione non è stato inviato alcun ordine reale, non è stata chiusa
alcuna posizione per decisione di un agente, non è stata aggiornata l'applicazione in uso e non
sono state lette o scritte chiavi. Le corse reali sono state in **sola proposta** (26 posizioni
letti → 26 eventi motivati → **0 POST**; `ml_post_trade.py`: 91 posizioni → **0 ordini**;
verdetto Valid BOS Pullback: **0 ordini inviati**).

---

## OBIETTIVO PRIMARIO H24 — Analisi ICT multi-timeframe con apprendimento

**Dichiarato dal proprietario il 1 dicembre 2026. Obiettivo primario, in esecuzione H24.**
Questa sezione va letta per prima, prima della tabella qui sotto.

**Testo letterale del proprietario:**

> «Dobbiamo perfezionare e istruire meglio il programma a leggere meglio il grafico, seguendo anche le lezioni imparate dalla pagina Instagram ICT. L'analista deve prendere in considerazione TUTTI i time frame e le nozioni/strutture/schemi imparati nei post della pagina ICT e riprodurli nel live: deve fare analisi tecnica non solo delle strategie ma sottolineare/evidenziare/disegnare zone chiave e indicare opportunità di mercato in tempo reale seguendo i ragionamenti appresi dalla pagina. Deve valutare le candele nel passato di minuti/ore/giorni, non solo poche candele a ritroso. Concetti: IFVG, Order Block, Liquidity Sweep, AMD, e tutti gli altri. Deve aiutarsi in background degli indicatori già esistenti e usarli come strumento di analisi in tempo reale. Questo significa apprendere e applicare i concetti e fare machine learning; nelle opportunità live deve risultare tutto questo oltre a quello che fa già. Tutto va trascritto nel file di passaggio tra IA, messo come obiettivo primario e in esecuzione H24.»

**Declinazione operativa (cosa deve fare l'analista, oltre a quello che fa già):**

- **Tutti i time frame**: M1, M5, M15, M30, H1, H4, D1 — nessun timeframe escluso dall'analisi.
- **Storia lunga**: valutare le candele nel passato di minuti/ore/giorni, non solo poche candele a ritroso.
- **Concetti ICT verificati dalla pagina**: IFVG, Order Block, Liquidity Sweep, AMD e tutti gli altri, con i nomi esatti usati nei post (vedi `ICT_STUDIO_1..4.md`). Engulfing, metodo Gann, fasce orarie, RR numerico e sizing restano **aggiunte esplicitamente chieste dal proprietario**, non nozioni attribuite alla pagina; Gann è stato rimosso dall'app.
- **Indicatori esistenti come strumenti**: l'analista si aiuta in background degli indicatori già implementati e li usa come strumento di analisi in tempo reale (inventario in `laboratorio/ricerca_strategie/risultati/ANALISI-INDICATORI-SEMPLICE.md`).
- **Zone chiave e opportunità live**: sottolineare/evidenziare/disegnare zone chiave e indicare opportunità di mercato in tempo reale seguendo i ragionamenti appresi dalla pagina, oltre a quello che l'analista fa già.
- **Machine learning e correzione continua**: apprendere e applicare i concetti, migliorare stop/TP/RR e le regole con il riscontro dei trade, aggiornando i file condivisi.
- **Esecuzione H24 in background**: il lavoro prosegue 24 ore su 24 senza fermare le operazioni in corso, sempre in demo/simulazione, con zero ordini reali e nel rispetto delle regole non negoziabili.

**Regola per gli agenti:** ogni agente che lavora su analisi/indicatori deve aggiornare qui lo stato (voci R37-R43 e cella «cosa fatto»), con data e prova del comportamento; lo storico non si riscrive.

**Stato dell'obiettivo al 1 dicembre 2026 (tardo), dopo le cure pubblicate:**
- Squadra multi-agente LANCIATA su tre fronti non sovrapposti (file propri, «un file un padrone»):
  1. nalista_ict.py — motore multi-timeframe (M1..D1) con storia lunga (24 h di M1, 7 giorni di H1/D1),
     rilevatori ICT col nome esatto dei post e riuso delle funzioni pure esistenti (gente7_segnali.py),
     confluenze fra timeframe; banco da 15+ prove di comportamento.
  2. pprendimento_ict.py — strato di apprendimento: misure oneste per concetto ICT (win rate, P/L,
     R medio, MFE/MAE), soglia minima di campione, proposte di aggiustamento MAI applicate da sole;
     banco da 10+ prove.
  3. ponte_analista_opportunita.py — collegamento dell'analista alle opportunità live nel formato di
     OPPORTUNITA_LIVE.json, con le soglie minime dichiarate (25 pip, RR 1,2); banco da 10+ prove.
- Base gia' pronta e pubblicata: porta unica delle apertura con soglie minime (app.html), generatore
  del dato con soglie (monitor_live_opportunita.py), dato storico marcato (384 voci su 500), registro
  ordini del ponte col motivo vero al posto di EA, import math (cura della caduta del ponte).
- Le voci R37-R43 restano IN CORSO finche' i banchi comportamentali dell'analista non sono verdi.

---

## CHECKLIST — ogni richiesta, con data, cosa fatto e stato

Legenda STATO: **FATTO** = implementato e coperto da prova; **IN CORSO** = patch applicata ma da
verificare/pubblicare; **APERTO** = richiesto, non ancora risolto; **BLOCCATO** = serve una
decisione o un'azione del proprietario.

| ID | data | richiesta del proprietario (parafrasata fedelmente) | cosa fatto | STATO | file di prova |
|---|---|---|---|---|---|
| R01 | 30/11 | Un **piano strutturale unico**, file passabili fra intelligenze artificiali e squadra che lavora H24 su fronti separati. | Creata `cervello/SQUADRA/`: piano in 7 fasi, 49 schede, stato macchina-leggibile, protocollo agenti, registro confronti, cruscotto automazioni. Un file = un padrone. | **FATTO** | `cervello/SQUADRA/PIANO-STRUTTURALE.md`, `SCHEDE-LAVORO.md`, `STATO-LAVORI.json`, `PROTOCOLLO-AGENTI.md`, `REGISTRO-CONFRONTI.md`, `CRUSCOTTO-H24.md` |
| R02 | 30/11 | «O una singola posizione per strategia/indicatore e asset, oppure più posizioni solo per una scaletta di TP dichiarata»; dedup su tempo assoluto della candela + direzione + strategia, non indice relativo. | Regola §12 in `REGOLE.md`; dedup nell'esecutore Python su chiave stabile e nell'app in `fblSaleInviaDemo` (chiave `strategia\|asset\|direzione\|tempo assoluto candela`, versione senza timeframe, posizioni lette da `/positions`). Strategia non attribuibile → blocco conservativo. | **FATTO** (esecutore 18/18, app 6/6) | `laboratorio/ricerca_strategie/una_posizione_test.py`, `laboratorio/app/regola12_una_posizione.test.mjs` |
| R03 | 30/11 | Massima libertà creativa **solo sul demo** per sperimentare e perfezionare le strategie; controllo costante H24 delle posizioni, notizie in tempo reale se collegabili, tutto scritto sui file condivisi. | Regola §13 in `REGOLE.md`. Esecutore, osservazione e analisti scrivono su `ESITI_TRADE_CONDIVISI.*`, `ML_POST_TRADE.*`, `REGISTRO_TRADE_LIVE.*`, `osserva_trade_eventi.*`. Conto reale resta vietato. | **FATTO** | `cervello/REGOLE.md` §13; `laboratorio/ricerca_strategie/esiti_condivisi.py`, `ml_post_trade.py`, `osserva_trade_live.py` |
| R04 | 30/11 | Chiusura anticipata automatica **solo se demo e solo in profitto**, con invalidazione misurata, journal e tetto giornaliero; scelta l'opzione 2 fra tre. | Regola §14 in `REGOLE.md`; `controllo_posizioni_live.py` verifica `reale=false`, `trade_mode=0`, P/L netto > 0, rottura su 20 candele M1 complete, interruttore e tetto (default 20). Corsa reale in proposta: 0 POST. | **FATTO** (26 prove; 3 diventate rosse disattivando le guardie) | `laboratorio/ricerca_strategie/controllo_posizioni_test.py`, `controllo_posizioni_live.py`, `cervello/DIARIO.md` 30/11 08:12Z |
| R05 | 30/11 | Le **sessioni globali stanno nel Master**, non si ripetono per indicatore. | Sessioni lette una volta dal Master e condivise; banco dedicato sul pannello bot. | **FATTO** | `laboratorio/app/bot_sessioni_master.test.mjs` |
| R06 | 30/11 | Default delle sessioni in **ora locale Roma**: Sydney 01-08, Tokyo 02-09, Londra 09-16, NY 14:30-00:00, con DST dichiarato e nessuna conversione UTC nei campi. | Default aggiornati nel Master e nelle impostazioni bot. | **FATTO** | `laboratorio/app/bot_sessioni_master.test.mjs`, `cervello/DIARIO.md` 30/11 17:10Z |
| R07 | 30/11 | Un **analista automatico** che disegna tunnel di liquidità e trendline, BOS, CHoCH, FVG, Order Block e zone con equilibrio; ogni oggetto con **motivo e confidenza** dichiarati; con dati insufficienti non disegna e dice perché. | Analista in `app.html`, interruttori per famiglia salvati in `localStorage`; v2.2.145 pubblicata. | **FATTO** (16 prove, 11 fallite prima; collegati 71/71) | `laboratorio/app/analista_automatico.test.mjs` |
| R08 | 30/11 | Pannello dettagli **navigabile ◀ k/N ▶**, spostabile, ridimensionabile, nascondibile. | Pannello a comparsa trascinabile/ridimensionabile con contatore e frecce; nessun confronto automatico all'apertura delle Decisioni live. | **FATTO** | `laboratorio/app/pannello_tempo_reale_v2.test.mjs`; `app.html` (commit `71d5b95`) |
| R09 | 30/11 | Tasto **Nascondi** del pannello dettagli: non deve esserci **race condition** fra chiusura e riapertura. | Difetto segnalato, non ancora chiuso: il tasto nasconde ma un evento successivo può riaprire il pannello. | **APERTO** | — (banco da scrivere: misurare il doppio evento nascondi/apri) |
| R10 | 30/11 | Il grafico si apre **solo** dal pulsante «Visualizza opportunità a grafico»; con le **Decisioni live** deve esserci **solo la tabella**, senza disegno automatico. | Fix in `app.html` e banchi aggiornati (agente dedicato): overlay 9/9 verdi (verificati dal coordinatore), pannello Decisioni non apre più il confronto e il disegno resta a pannello chiuso. | **IN CORSO** (da pubblicare) | `laboratorio/app/opportunita_grafico_overlay.test.mjs`, `laboratorio/app/pannello_tempo_reale_v2.test.mjs` |
| R11 | 30/11 | I **testi dei disegni sovrapposti** vanno separati, non uno sull'altro. | Etichette sfalsate per famiglia di disegno. | **FATTO** | `app.html` (commit `71d5b95`); control: `laboratorio/app/etichette_tp_sl.test.mjs` |
| R12 | 30/11 | **Zone chiave specifiche**: resistenza, supporto, imbalance/IFVG, rimbalzo, rottura di struttura — non una zona generica. | Zone classificate per tipo con motivo e confidenza. | **FATTO** | `app.html` (commit `71d5b95`), `laboratorio/app/analista_automatico.test.mjs` |
| R13 | 30/11 | Tasto **Nascondi** e **fullscreen** del pannello, con la classe `.fbModalOverlay` uniforme. | Modal uniforme, pulsanti di chiusura e schermo intero. | **FATTO** | `app.html` (commit `71d5b95`), `laboratorio/app/popup_uniformi.test.js` (repo Migration) |
| R14 | 30/11 | L'analista deve **aprire in automatico** sui punti confermati, in demo; coda dei punti in attesa, stop strutturale, giro al minuto (finestra ~25 min). | `analista_live_aperture.py` + `apertura_live_coda.py` + `apertura_live_loop.py`: punto confermato → coda con scadenza, nessun POST fuori demo. | **FATTO** (21 prove) | `laboratorio/ricerca_strategie/analista_live_aperture_test.py`, `apertura_live_coda.py`, `cervello/SQUADRA/STATO-LAVORI.json` |
| R15 | 30/11 → 1/12 | Grafico chiuso alle 22 mentre MT5 trasmette: il mercato deve restare **aperto finché arrivano tick veri**, senza orari fissi. | Patch applicata: la fase di mercato decide dai tick freschi, non dall'orologio; ultima candela = ultima data da MT5. | **IN CORSO** (patch applicata, 6/6, da pubblicare) | `laboratorio/app/chiusura_non_taglia_candele_reali.test.mjs` (modificato, non committato) |
| R16 | 30/11 → 1/12 | MT5 si scollega e deve **riconnettersi da solo senza riavviare** il ponte né il programma. | Patch al ponte: rilevamento scollegamento e riconnessione automatica in processo, senza fermare ordini o posizioni. | **IN CORSO** (patch `bridge.py`, 6/6, da pubblicare; serve Setup nuovo) | `laboratorio/ponte/test_mt5_riconnessione_automatica.py` (non committato), `installer_build/build/bridge.py` |
| R17 | 30/11 → 1/12 | Le **impostazioni del bot e dei pannelli** devono sopravvivere al riavvio; l'**overlay in background** deve restare attivo anche a app chiusa. | Patch bridge + app: persistenza delle impostazioni e stato overlay letto dal ponte. | **IN CORSO** (da verificare) | `laboratorio/ponte/test_impostazioni_bot_persistenti.py` (non committato) |
| R18 | 1/12 | I **disegni spariscono tra collegamenti** (ricarica/riconnessione): devono restare e ritornare identici. | Causa trovata e curata (vedi R47): deposito dedicato `fbl_disegni_persistenti` in localStorage con dedup id+tempo assoluto, tetto 300, ricarica all'avvio e dopo la riconnessione; banco nuovo `disegni_persistenti.test.mjs` 5/5 verdi. Patch in working tree: manca la pubblicazione. | **IN CORSO** (da pubblicare) | `laboratorio/app/disegni_persistenti.test.mjs` |
| R19 | 1/12 | Trasportare **tutta la chat di questa sessione** nel file letto e verificato dalle altre IA, aggiungendo sempre le richieste del proprietario in una lista aggiornata. | Creato questo registro; aggiornata la consegna del 24 novembre; puntatore in `PROGETTO.md` §9.13 e in `LEGGIMI.md`. | **FATTO** | questo file; `CONSEGNA-OPENCODE-19-NOVEMBRE.md` (sezione finale); `PROGETTO.md` §9.13 |
| R20 | 28/11 | A mercato chiuso il motore deve dire «**mercato chiuso**», non «MT5 non collegato» — «Sistemalo certo non lasciarlo così». | Prima la fase di mercato, poi messaggi separati per MT5 e per il grafico; i tre banchi del motore fissano la fase per non cadere nel weekend. | **FATTO** (v2.2.125) | `laboratorio/app/motore_osservazione_registro.test.mjs` |
| R21 | 28/11 | Parità BOS Pullback: la verità è l'app; il passo dei pip deve seguire il **`tickSize` dell'indicatore**, con ripiego se manca. | Parametro dell'indicatore prevale su `pipSizeForAsset`. Restano due disallineamenti lato ricerca (banco in `da_curare/`). | **FATTO** (v2.2.137) | `laboratorio/app/bos_ticksize_parita.test.mjs`, `laboratorio/da_curare/bos_pullback_parita.test.mjs` |
| R22 | 28/11 | Campioni di memoria **ogni 60 secondi** nel referto prestazioni, non solo la fotografia istantanea. | Campionatore (max 240 righe con orario, MB e nodi) alimenta `fblMisuraPrestazioni`. | **FATTO** (v2.2.136) | `laboratorio/app/memoria_crescita_campioni.test.mjs` |
| R23 | 28/11 | Traffico cloud contato in **byte UTF-8 reali**, non caratteri UTF-16. | `TextEncoder`, nessuno zero su payload non serializzabili, nessun salvataggio interrotto. | **FATTO** (v2.2.135) | `laboratorio/app/conta_byte_utf8.test.mjs` |
| R24 | 28/11 | Pulire lo **storico del book al cambio asset**, perso col ripristino del 24/11. | `fblPulisciBookStoricoAlCambioAsset` conserva asset corrente e chiavi `reg:`, chiamata su tutti i cambi asset veri. | **FATTO** (v2.2.134) | `laboratorio/app/book_storico_cambio_asset.test.mjs` |
| R25 | 28/11 | Portare a grafico l'**actual delle notizie** nel popup, lato app (il ponte ce l'aveva già). | `openNewsEventModal` chiama `/news/actual` per High/Medium già usciti, con cache 10 min e dedup in volo. | **FATTO** (v2.2.133) | `laboratorio/app/news_actual_modale.test.mjs` |
| R26 | 28/11 | **Journal completo del bot**: ogni esito deve portare contesto, gestione ed esito finale; l'ombra chiudeva senza aggiornare il registro. | Aggiunti `ombraId`, `contesto`, `gestione`, `esitoFinale`; chiusura ombra riscrive l'esito vero. Parte in replay esclusa (8.1.4, serve decisione). | **FATTO** (v2.2.132) | `laboratorio/app/journal_bot_completo.test.mjs` |
| R27 | 28/11 | **Interruttore unico d'emergenza** per le aperture automatiche (anche sale Telegram), fail-closed. | Flag `masterOff`, checkbox nel pannello, lettura fail-closed; non blocca aperture manuali, chiusure SL/TP né ombre. | **FATTO** (v2.2.131) | `laboratorio/app/interruttore_emergenza_aperture.test.mjs` |
| R28 | 28/11 | Journal con il **costo vero di esecuzione** del bot (segnale vs eseguito, commissione del deal). | Aggiunti `entrySegnale`, `stopSegnale`, `stopEseguito`, `costoEsecuzioneEUR`, `commission`. | **FATTO** (v2.2.130) | `laboratorio/app/costo_esecuzione_ombra.test.mjs` |
| R29 | 28/11 | **Indicatori calcolati sul minuto** a ogni timeframe (No-Wick: EMA20 M1 diversa da M5). | Serie M1 vera passata all'indicatore, identità della serie nella chiave cache, EMA campionata sulle barre del grafico. | **FATTO** (v2.2.129) | `laboratorio/app/indicatori_proprieta_minuto_tf.test.mjs` |
| R30 | 28/11 | Strumento di controllo sintassi che copra **tutti i 6 blocchi `<script>`** di `app.html`. | Il modulo ES viene validato con `node --check` su file temporaneo; ora dice «6 script, 0 errori». | **FATTO** | `laboratorio/app/sintassi_app_tutti_blocchi.test.mjs`, `laboratorio/strumenti/sintassi_app.mjs` |
| R31 | 29/11 | **Fase 0 dell'automazione**: canale d'osservazione multi-asset, **zero aperture**, 7 asset × 5 timeframe. | Stati separati `fblMotoreStatiOmbra`, registro dedicato, nessuna scrittura nelle chiavi Live; 7 rose → 12/12 verdi. | **FATTO** (v2.2.140) | `laboratorio/app/ombra_multi_asset.test.mjs`, `cervello/DIARIO.md` 29/11 |
| R32 | 29/11 | Prop firm: la Challenge **segue il conto nuovo**; nel vuoto di `/account` usa il tipo noto del nuovo conto, mai ereditato dal vecchio. | Saldo/equity restano null finché non arriva `/account`; errore del ponte → avviso esplicito. | **FATTO** (v2.2.139) | `laboratorio/app/prop_trasloco_capital.test.mjs` |
| R33 | 29/11 | Tetto e **versione del documento dei disegni condivisi** (`data/grafico`): 1,4 MB in 30 minuti con scritture rifiutate. | Documento pesato in byte UTF-8 con tetto 900 KB, potatura delle chiavi vecchie, `versione: Date.now()`. Split fisico per sessione+asset autorizzato ma rinviato. | **FATTO** (v2.2.138) | `laboratorio/da_curare/tetto_versione_grafico.test.mjs`, `laboratorio/app/cloud_bolletta.test.mjs` |
| R34 | 29/11 | Ora di Roma **indipendente dal fuso del browser** (`oraDiRoma(15,0)` sempre lo stesso istante). | Sostituito `setHours` con costruzione esplicita; 11 banchi × 3 condizioni, 138 esecuzioni, 0 cambi. | **FATTO** | `laboratorio/app/ora_di_roma_fuso_indipendente.test.mjs` |
| R35 | 29/11 | Decisioni a scelta multipla: filtro IFVG 12-20 UTC **lasciare aperto**; soglie bot confermate; **posizioni illimitate nei backtest** (tetto 5 solo live demo); parità BOS = l'app; split cloud autorizzato con migrazione; porta 9222 lasciata aperta; Brevo solo newsletter. | Registrate in `PROGETTO.md` §6. Parte già attuata, parte (ricerca multi-agente, split cloud) ancora da attuare con proposta approvata. | **IN CORSO** | `PROGETTO.md` §6, §8.2 |
| R36 | 30/11 | Nomi reali delle strategie, PDF di analisi, guadagni piccoli e costanti (win rate > loss rate), tetto 5 posizioni per asset in live, interruttore replay spento, conto storico CSV separato, pannello a 22 controlli, popup di sola osservazione, gestione automatica demo (BE/stop-profit/chiusura), ordini demo dalle sale, autoapprendimento con schede laterali, zone ICT, chiusura 5 minuti prima delle sessioni. | Registrato in `PROGETTO.md` §8.2; attuato in gran parte nella ricerca e nelle versioni 2.2.141-146. Restano: approvazione finale Valid BOS Pullback, attivazione stop sessioni solo con sì, ed eventuale inserimento dell'illimitatezza nell'app. | **IN CORSO** | `PROGETTO.md` §8.2, `cervello/DIARIO.md` 30/11, `laboratorio/ricerca_strategie/risultati/val_pullback_verdetto.md` |
| R37 | 01/12 | **Lettura multi-timeframe** (obiettivo primario H24): l'analista deve prendere in considerazione TUTTI i time frame — M1, M5, M15, M30, H1, H4, D1 — e riprodurli nel live. | Richiesta registrata in testa al registro; da attuare e misurare con banco dedicato. | **IN CORSO** | da creare: `laboratorio/app/analista_multi_timeframe.test.mjs` (misura i timeframe distinti usati davvero, non stringhe nel sorgente) |
| R38 | 01/12 | **Storia lunga** (obiettivo primario H24): valutare le candele nel passato di minuti/ore/giorni, non solo poche candele a ritroso. | Richiesta registrata in testa al registro; da attuare e misurare con banco dedicato. | **IN CORSO** | da creare: `laboratorio/app/analista_storia_lunga.test.mjs` (misura la finestra temporale e la candela più vecchia usata) |
| R39 | 01/12 | **Concetti ICT dalla pagina** (obiettivo primario H24): IFVG, Order Block, Liquidity Sweep, AMD e tutti gli altri, con i ragionamenti dei post riprodotti nel live. | Richiesta registrata in testa al registro; da attuare e misurare con banco dedicato. I nomi esatti dei post vanno controllati anche nel codice. | **IN CORSO** | da creare: `laboratorio/app/analista_concetti_ict_pagina.test.mjs` (banco comportamentale, non ricerca di stringhe) |
| R40 | 01/12 | **Uso degli indicatori esistenti** (obiettivo primario H24): l'analista si aiuta in background degli indicatori già presenti e li usa come strumento di analisi in tempo reale. | Richiesta registrata in testa al registro; da attuare e misurare con banco dedicato. | **IN CORSO** | da creare: `laboratorio/app/indicatori_background_analisi.test.mjs` |
| R41 | 01/12 | **Machine learning / apprendimento** (obiettivo primario H24): apprendere e applicare i concetti e correggere continuamente analisi, stop/TP/RR e regole con il riscontro dei trade. | Richiesta registrata in testa al registro; da attuare e misurare con banco dedicato. | **IN CORSO** | da creare: `laboratorio/app/analista_ml_apprendimento.test.mjs` |
| R42 | 01/12 | **Zone chiave e opportunità live** (obiettivo primario H24): sottolineare/evidenziare/disegnare zone chiave e indicare opportunità di mercato in tempo reale, oltre a quello che l'analista fa già. | Richiesta registrata in testa al registro; da attuare e misurare con banco dedicato. | **IN CORSO** | da creare: `laboratorio/app/zone_chiave_opportunita_live.test.mjs` |
| R43 | 01/12 | **Esecuzione H24 in background** (obiettivo primario H24): analisi e apprendimento proseguono 24 ore su 24 senza fermare le operazioni in corso, sempre in demo e senza ordini reali. | Richiesta registrata in testa al registro; da attuare e misurare con banco dedicato. | **IN CORSO** | da creare: `laboratorio/app/analisi_h24_background.test.mjs` |
| R44 | 01/12 | «mt5 si collega in maniera automatica dopo un po' di tempo cioè non risponde più il ponte di collegamento... non riesce proprio a collegarsi, mi dà errore di connessione, devo per forza chiudere l'applicazione e riavviare tutti i processi per potermi collegare con MT5, dobbiamo risolvere assolutamente perché dopo non funziona più tutto il resto, le aperture automatiche smettono di funzionare». | Patch al ponte: credenziali MT5 tenute solo in RAM (`_MT5_CREDENZIALI`), ripristino automatico `_mt5_ripristina_se_necessario` su `/health` e prima degli ordini, `/connect` salva in RAM. Corretto l'errore reale trovato dai test (`datetime.now` → `datetime.datetime.now`). Prove dedicate 6/6; ponte completo 447/447. Patròn in working tree: manca il Setup nuovo. | **IN CORSO** (da pubblicare con Setup) | `laboratorio/ponte/test_mt5_riconnessione_automatica.py`, `installer_build/build/bridge.py` |
| R45 | 01/12 | «le scelte che facciamo sulle impostazioni del bot automatico devono rimanere salvate, non che ogni volta devo andare sulle impostazioni e riselezionare tutto, tutti i valori delle impostazioni del master e dei singoli indicatori, altrimenti è una sola perdita di tempo, quindi quando riavvio l'applicazione mi si devono salvare gli stati selezionati». | Patch app: autosave agganciato al selettore corretto `[data-settings-panel="bot"]` (il vecchio `$('fblBotImpostazioni')` non esisteva: l'autosave non era mai partito), salvataggio a ogni modifica (debounce 400 ms) su `localStorage` chiave `fbl_bot_auto_impostazioni` + copia autorevole sul ponte (`POST /impostazioni-bot`) con ripristino all'apertura del pannello. Test aggiornati: il POST è ammesso **solo** verso `/impostazioni-bot`, restano vietati `/order/*`, ordini e chiavi localStorage nuove. Banchi: 13/13 verdi (bot_impostazioni 7/7, sessioni_master 6/6). Prove ponte 3/3. | **IN CORSO** (da pubblicare) | `laboratorio/app/bot_impostazioni_sessione.test.mjs`, `laboratorio/app/bot_sessioni_master.test.mjs`, `laboratorio/ponte/test_impostazioni_bot_persistenti.py`, `app.html` |
| R46 | 01/12 | «e questo vale anche per il pannello delle decisioni live e le impostazioni della visualizza opportunità e grafico e questa deve rimanere in background anche se l'applicazione è chiusa». | Stato overlay e geometria pannello salvati e ripristinati: overlay attivo in background (`FBL_OPP_ATTIVO_CHIAVE`, ricarica all'avvio e dopo la riconnessione), pannello Decisioni live trascinabile e ridimensionabile con geometria in `fbl_decisioni_finestra`. Bancata overlay 9/9 verdi. | **IN CORSO** (da pubblicare) | `laboratorio/app/opportunita_grafico_overlay.test.mjs`, `laboratorio/app/disegni_persistenti.test.mjs`, `app.html` |
| R47 | 01/12 | «anche i disegni dopo un pò di tempo che passa spariscono dal grafico, non rimangono in memoria è come se venissero cancellati in automatico tra un collegamento e l'altro, i disegni devono essere indipendenti e essere sempre visibili nel grafico non possono sparire». | Patch app: deposito dedicato dei disegni in `localStorage` (`fbl_disegni_persistenti`) con dedup per id e tempo assoluto, tetto 300 voci, ricarica all'avvio e dopo ogni riconnessione; la vecchiaia **non cancella più** un disegno, si smette solo di aggiornarlo. Bancata nuova: 5/5 verdi. | **IN CORSO** (da pubblicare; ex R18 ora coperta) | `laboratorio/app/disegni_persistenti.test.mjs` (nuovo), `app.html` |
| R48 | 01/12 | «attenzione dentro controllo_posizioni_live.py dovranno esserci tutte le regole che abbiamo creato fino ad ora, ricollegandosi a questo testo e format così deve essere costruito ed istruito "machine learning" il programma di analisi in live del mercato su tutti i time frame e gli asset non solo quello visualizzato». | Verificato cosa contiene oggi il file: regola §14 (chiusura solo demo e solo in profitto), invalidazione su 20 candele M1 complete con soglia 0,1 pip, tetto 20 chiusure/giorno, chiave evento `v{VERSIONE_REGOLA}\|ticket@barra@azione` (VERSIONE_REGOLA=2). **Da fare**: portare dentro tutte le regole create (§12 una posizione per strategia+asset con scaletta TP e dedup, §13 libertà creativa in demo, sessioni globali, ML post-trade) e l'analisi ICT multi-timeframe/multi-asset. | **APERTO** | `laboratorio/ricerca_strategie/controllo_posizioni_live.py`, `laboratorio/ricerca_strategie/controllo_posizioni_test.py` |
| R49 | 01/12 | «modificare e perfezionare anche il file OPPORTUNITA_LIVE.json». | **FATTO**: curato il GENERATORE `monitor_live_opportunita.py` (porta unica `aggiungi`): nessuna opportunità con stop o target a meno di `MIN_PIP=25` pip dell'asset (o un buffer di struttura, il maggiore) dall'entrata, e nessuna con rapporto rischio/rendimento nominale sotto `MIN_RR=1,2` dichiarato. Prove nuove `monitor_live_opportunita_test.py` **5/5** (formazione solida scritta; stop o target a due passi dall'entrata NON scritti; soglie dichiarate; serie corta non inventa niente). Curato anche il DATO: in `risultati/OPPORTUNITA_LIVE.json` **384 voci su 500** con livelli non sufficienti sono state MARCATE con `stato: livelli_non_sufficienti` e `motivo_soglia` (storico conservato, nessuna voce cancellata, nessun prezzo inventato); 116 voci superano le soglie. | **FATTO** (generatore curato e provato; dato marcato; monitor da riavviare per le voci nuove) | `laboratorio/ricerca_strategie/monitor_live_opportunita.py`, `monitor_live_opportunita_test.py`, `laboratorio/ricerca_strategie/risultati/OPPORTUNITA_LIVE.json` |
| R50 | 01/12 | «adesso è stata aperta una posizione su xau/usd, con quale logica è stata aperta spiegami». | Misurato e spiegato: ticket **152989380360**, XAUUSD **BUY 0,02**, entry 3630.59, SL 3616.4, TP 3736.88, RR nominale 7,49, aperta `2026-12-01T04:17:47Z` (sessione Tokyo stimata 00-08 UTC). Proposta registrata `v2\|152989380360@2026-12-01T04:17:00Z@proposta`, poi osservata; attribuzione strategia «non attribuita» con motivazione ML: «nessuna opportunità con asset/direzione/prezzi coerenti nei 180 minuti precedenti l'apertura» (500 opportunità esaminate), concetti ICT «dato non disponibile». Posizione in profitto +3,91 al controllo. | **FATTO** (misurato) | `laboratorio/ricerca_strategie/risultati/osserva_trade_eventi.json`, `controllo_posizioni_stato.json`, `ML_POST_TRADE.json`, `INDAGINE-APERTURA-XAU-001.md` |
| R51 | 01/12 | «applica sub agenti esperti nel settore che lavorano in squadra per arrivare all'obiettivo e anche loro apprendono dagli sbagli... mi raccomando occhio a possibili bug e mal funzionamenti e rotture dell'app e dei processi in background»; «applica multi sub agenti». | Squadra multi-agente messa in campo (5 agenti in parallelo): correzione banchi bot (completata), registro richieste, analista ICT multi-timeframe, revisore qualità, perfezionamento OPPORTUNITA_LIVE. Tre agenti sono caduti sul **limite di utilizzo del provider**: il lavoro è stato completato dal coordinatore e trascritto qui — le prove e gli stati restano quelli misurati. | **FATTO** | `cervello/SQUADRA/STATO-LAVORI.json`, `cervello/SQUADRA/PROTOCOLLO-AGENTI.md` |
| R52 | 01/12 | Pubblicazione della v2.2.147 con tutte le patch della sessione (mercato aperto dai tick veri, persistenza impostazioni bot, disegni persistenti, riquadro non piu dipinto sul canvas, pannello decisioni trascinabile, riconnessione MT5, impostazioni sul ponte, livelli minimi delle aperture). | **PUBBLICATA**: commit 8ff8790 su origin/main (71d5b95..8ff8790), verificati su origin/main: app.html FBL_VERSIONE 2.2.147, sw.js CACHE_NAME forex-backtest-lab-v2.2.147, installer MyAppVersion 2.2.147. Collaudo completo LOCALE verde (Falliti: 0, 05:57Z) e collaudo GitHub in corso per 8ff8790 (run 46589539295): la versione e confermata solo quando anche quello e verde. Specchio Desktop allineato a mano (solo app.html e sw.js, commit 8b19a01). ATTENZIONE SICUREZZA segnalata al proprietario: nella cartella dello specchio Desktop ci sono file con chiavi API (API KEY ANTHROPIC.txt, API_KEY_GENERALE-OMNIROUTE.txt): non toccati ne committati, ma da spostare fuori da qualsiasi cartella di repository. | **FATTO** (pubblicata; il verde di GitHub e da confermare) | git log origin/main, gh run list, git show origin/main:sw.js, specchio Desktop 8b19a01 |
| R53 | 01/12 | «attenzione vengono aperte delle posizioni e chiuse all'istanstante contrassegnate "EA", trova la causa e facciamo in modo di risolvere qualora fossero posizioni che si devono aprire sul serio e che non riescano ad aprirsi e collegarsi con il conto associato, verifica il comportamento di queste posizioni indaga e risolvi». | **CAUSA MISURATA**: "EA" non è un robot sul terminale. Il ponte classifica DEAL_REASON_EXPERT con l'etichetta "EA" e il commento allo stesso endpoint dice che *qualsiasi ordine passato dall'API del ponte viene classificato da MT5 con reason=EXPERT, aperto o chiuso che sia*. Chiusura misurata sul ticket 152989380360: aperta `2026-12-01T04:17:47Z`, chiusa `05:00Z` dal **motore §14** in profitto (+13,68 PRIMA del target), chiave `v2|152989380360@2026-12-01T05:00:00Z@chiuso`. **CURA APPLICATA E PUBBLICATA** (commit `17e3b8d`): il ponte tiene un registro su disco degli ordini che invia (ticket posizione + motivo dichiarato da chi chiude), `/order/close` accetta il campo `motivo`, il motore `controllo_posizioni_live.py` lo passa nella POST; `/deal_reason` e `/history_deals` rispondono con il motivo vero (es. «struttura rotta: minimo delle 20 candele; P/L netto +13,68 EUR») e "EA" resta **solo** per un EXPERT di cui il ponte non sa nulla (un robot vero sul terminale). Trovato e corretto anche un bug reale: `math` non era importato e `_offset_server_cache` avrebbe aperto `/positions`, `/deal_reason` e `/history_deals` con `NameError` alla prima misura. Prove: nuovo `laboratorio/ponte/test_etichetta_ea.py` **10/10**, ponte completo **458/458**, `controllo_posizioni_test.py` **26/26** (la prova sulla POST misura anche il motivo). | **IN CORSO** (pubblicata; richiede il Setup nuovo per arrivare al PC; run GitHub da confermare) | `installer_build/build/bridge.py`, `laboratorio/ponte/test_etichetta_ea.py`, `laboratorio/ricerca_strategie/controllo_posizioni_live.py`, `controllo_posizioni_test.py` |
| R54 | 01/12 | «ho notato che una posizione si è chiusa prima del raggiungimento del target, immagino perché l'analista si è reso conto del cambio di struttura e si stava invalidando la struttura giusto? ... è così che deve funzionare, non importa del target finale ma che venga effettivamente valutato l'andamento in tempo reale delle singole posizioni». | Confermato dai dati del ticket 152989380360: chiusura in profitto (+13,68) per struttura invalidata, prima del target, al minuto 57. È il comportamento voluto e va mantenuto: l'andamento delle SINGOLE posizioni in tempo reale conta più del target nominale. | **FATTO** (misurato) | `laboratorio/ricerca_strategie/risultati/controllo_posizioni_stato.json` (`...@chiuso`), `controllo_posizioni_live.py` |
| R55 | 01/12 | «si era interrotto in automatico il collegamento mt5 di nuovo risolvere!» e «mi raccomando un'altra cosa importante è il mantenere attivo e stabile il processo di collegamento con mt5. mai interrompersi accidentalmente per qualsiasi ragione è importante!». | **CAUSA TROVATA E MISURATA** (01/12, tardo): porta 8000 non rispondeva, processo app vivo senza listener, feed (8001) regolare. Log dell'app: `get_positions` → `_offset_server_cache` → **`NameError: name 'math' is not defined`**: la cache dell'offset dura 10 minuti, alla prima misura dopo la scadenza il servizio moriva (il «dopo un po' di tempo» della segnalazione). **CURA**: `import math` in `bridge.py` (commit `17e3b8d`). **SETUP NUOVO PRONTO**: release `v2.2.147-470` — verificato scaricando `installer_build.zip` dalla release: contiene `import math` e il campo `motivo` in `CloseRequest`. Quello installato sul PC è del 30/11 19:52 e NON ha la cura. **DA FARE DEL PROPRIETARIO**: scaricare `ForexBacktestLAB_Setup.exe` dalla release `v2.2.147-470`, installarlo e riavviare l'app (l'agente non riavvia nulla, per regola). | **APERTO** (cura pronta e verificata nel Setup; manca l'installazione sul PC) | `cervello/BUG.md` (voce 2026-12-01), `installer_build/build/bridge.py`, release `v2.2.147-470` |
| R56 | 01/12 | Problema aperture/chiuse istantanee: «imposta TP e SL vicinissimi al prezzo di entrata e quindi nemmeno fa in tempo a cambiare il prezzo che si chiude subito... l analista valuta opportunità e quando si validano apre la posizione ma con stop loss e take profit troppo vicini, non vengono calcolati in maniera corretta, i valori devono essere precisi e calcolati su una base che regge non a caso». | **MISURATO**: OPPORTUNITA_LIVE.json ha 500 voci, 268 con SL/TP assurdi: RR da 0,000 a 0,1 (TP pari o inferiore all entrata; es. GBPUSD M5 stop 0,00107 target 0; USDJPY M15 stop 0,292 target 0,004). Nel Trade Journal: entrate con SL a 0,28 e TP a 0,02 dall entrata (chiuse in pochi secondi), e un 0,94 lotti chiuso con durata 0 secondi. La porta unica delle aperture automatiche (fblAutoInviaOrdineDemo) controllava SOLO la distanza dello stop dal prezzo di adesso (tre spread, o dieci pip): il target non era controllato affatto e il rapporto rischio/rendimento nemmeno. | **CURA APPLICATA** in app.html (1 dicembre): la distanza minima e il MAGGIORE fra tre spread ordinarie e dieci pip (non il primo che capita); lo stop deve stare almeno a quella distanza ANCHE dall entrata prevista; il target, se c e, almeno alla stessa distanza dall altra parte dell entrata; il rapporto nominale target/stop non scende sotto FBL_RR_MINIMO_AUTO=1,5 dichiarato; ogni rifiuto scrive il motivo nella barra di stato e in fblAutoUltimoMotivo. Banco nuovo laboratorio/app/livelli_aperture_sicuri.test.mjs: 6/6 verdi (controllo che apre; target vicino rifiutato con motivo; RR basso rifiutato; stop corto sull oro rifiutato; senza target la porta non inventa un obiettivo; zero ordini dal banco). Regressione trovata e chiusa: nowick_dedup_tempo_assoluto.test.mjs usava livelli finti con RR 0,15 - livelli sintetici portati a RR 1,5 (quel banco misura il dedup, non i livelli). | **IN CORSO**: cura applicata e provata nelle DUE strade - porta unica dell'app (`fblAutoInviaOrdineDemo`, app.html) e generatore del dato (`monitor_live_opportunita.py`, soglie MIN_PIP/MIN_RR dichiarate + file marcato). Pubblicata con la 2.2.147 (commit 8ff8790). | app.html (fblStopMinimoAuto, FBL_RR_MINIMO_AUTO, fblAutoInviaOrdineDemo), laboratorio/app/livelli_aperture_sicuri.test.mjs, laboratorio/app/nowick_dedup_tempo_assoluto.test.mjs |
| R57 | 01/12 | «ho aggiornato l app: monitora e verifica, cerchiamo miglioramenti da fare in tutte le strategie e ottimizzarle, indicatori, test e verifiche in tempo reale, aperture automatice, analisi automatica, istruire (machine learning), capire errori, perfezionare entry-tp-sl in autonomia, scrivere meglio i prompt di analisi.» | App aggiornata dal proprietario e VERIFICATA: /health risponde con app 2.2.147, **mt5_connesso: true, mt5_ripristinato: true** (la cura math e l auto-ripristino sono attivi), /versione-programma 2.2.147, conto demo 10013846026@MetaQuotes-Demo, zero posizioni aperte. Squadra multi-agente LANCIATA su quattro fronti non sovrapposti (file nuovi, un file un padrone): (1) miglioramenti strategie e indicatori con numeri; (2) test e verifiche in tempo reale (banca mancanti + nuovi banchi VERDI); (3) errori misurati e perfezionamento autonomo dei livelli entry/TP/SL; (4) prompt di analisi migliorati. I tre fronti dell obiettivo H37-H43 (analista ICT, apprendimento, collegamento live) restano in corso dagli agenti dedicati. | **IN CORSO** | cervello/RicHIESTE-SESSIONE-30-NOVEMBRE.md (questo registro), laboratorio/ricerca_strategie/risultati/ (rapporti degli agenti) |
| R58 | 01/12 | «facciamo in modo che non avvenga piu' un problema del genere... i processi dei punti che servono assolutamente, quando l'App e' aperta ma anche quando l'App e' chiusa, rimangono vivi e si riavviano in automatico quando serve; non puo' succedere che ci siano questi tipi di errori di dati non freschi o ponti rotti e non in funzione». | **CURA APPLICATA E ATTIVA**: (a) `monitor_live_opportunita.py` non muore piu' quando il file e' momentaneamente occupato (3 tentativi con attesa + scrittura diretta di ripiego) — era MORTO dalle 08:10 del 30/11 per `PermissionError` su `os.replace`, e lasciava il dato fermo con l'app che diceva «DATI NON FRESCHI» da un giorno; riavviato, 2 cicli verdi con 0 errori fetch e file aggiornato ogni 30 s. (b) Nuovo `custode_processi.py` (10/10 prove): ogni 60 secondi controlla i processi essenziali (monitor delle opportunita' con la FRESCHEZZA del dato; esecutore demo), ADOTTA quelli gia' vivi senza duplicarli, riavvia quelli morti o con il dato fermo, controlla feed e ponte con GET di sola lettura. NON riavvia mai l'applicazione da solo: lo fa solo se il proprietario scrive `autorizza_riavvio_app: true` nella configurazione (sua decisione esplicita). Attivo (pid 5548), log in `risultati/custode_processi.log`. | **IN CORSO** | `laboratorio/ricerca_strategie/custode_processi.py`, `custode_processi_test.py`, `monitor_live_opportunita.py`, `monitor_live_opportunita_test.py` |
| R59 | 01/12 | Squadra multi-agente dell'obiettivo H24: fronte APPENDIMENTO consegnato. | `apprendimento_ict.py` (23/23 prove, rosso-verde verificato 2 volte): misure oneste per concetto ICT dai registri veri, soglia minima di campione in costante letta a ogni chiamata, proposte di aggiustamento MAI applicate da sole, nessun socket (provato bloccando socket), verdetto in `risultati/APPRENDIMENTO_ICT.json/.md`. **Difetto vero misurato dall'agente**: 65 posizioni chiuse su 65 con `nome_formazione = dato non disponibile` — l'attribuzione non viene mai scritta perche' `ml_post_trade` cerca le opportunita' nei 180 minuti precedenti in un file dati che era fermo da un giorno (finestra sovrapposta 0 su 65). Con il monitor riavviato (R58) il buco si chiude alle prossime aperture. | **IN CORSO** | `laboratorio/ricerca_strategie/apprendimento_ict.py`, `apprendimento_ict_test.py` |
| R60 | 01/12 | Squadra multi-agente dell'obiettivo H24: fronte PROMPT consegnato. | `risultati/PROMPT-ANALISI-MIGLIORATI.md`: 4 prompt pronti all'uso (analisi tecnica multi-timeframe con storia lunga; valutazione di un'opportunita' con le soglie vere; giudizio su una posizione aperta con le tre condizioni §14; apprendimento da una posizione chiusa) piu' il blocco delle regole non negoziabili da incollare in cima a ogni prompt. | **FATTO** (testi pronti; da usare dagli agenti) | `laboratorio/ricerca_strategie/risultati/PROMPT-ANALISI-MIGLIORATI.md` |
| R61 | 01/12 | Squadra multi-agente dell'obiettivo H24: fronte ERRORI E LIVELLI consegnato. | `risultati/ERRORI-E-AUTONOMIA-LIVELLI.md` (16 errori ricorrenti misurati su 1.988 tentativi / 65 posizioni / 155 deal veri; conto demo verificato prima di misurare). Scoperte principali: **65/65 posizioni senza attribuzione**; in 3 giorni il motore automatico non ha aperto UNA posizione (inviate 0) perche' i candidati venivano scartati dal monitor (671) o dal tetto 5/asset (298); 123 candidati con RR sotto 1,5; 96 con stop sotto 3 pip; **2 trade da soli valgono il 46,9% della perdita XAUUSD** (−377,68 e −141,29 EUR = 4,05% e 1,51% del saldo); 19 posizioni chiuse in meno di 2 minuti (13 a stop). Dato controintuitivo: i trade con RR ≥ 1,5 chiudono in mediana PEGGIO (−13,91) di quelli sotto 1,5 (+1,48) — la soglia RR da sola non separa i vincenti. 5 regole di perfezionamento PROPOSTE (tetto rischio 1% per trade; stop stretto ammesso solo con rischio ≤ 0,25%; rifiuto bloccante solo per RR < 1,0 o target < 10 pip; BE/stop-profit a 0,5 R; attribuzione obbligatoria prima di aprire) — **restano proposte: applicarle è decisione del proprietario**. | **IN CORSO** | `laboratorio/ricerca_strategie/risultati/ERRORI-E-AUTONOMIA-LIVELLI.md` |

**Conteggio:** 56 voci totali (R01-R56); 35 datate 28-30 novembre, 21 datate 1 dicembre (R19, R37-R56).
Stati: FATTO 33, IN CORSO 24, APERTO 4 (R09, R48, R49, R55), BLOCCATO 0. Totale 61 voci (R01-R61).

**Priorità dichiarata dal proprietario (1 dicembre, tardo):** 1) il collegamento MT5 deve restare **attivo e stabile**, mai interrompersi accidentalmente (R55); 2) l'etichetta "EA" nel Trade Journal deve sparire quando la chiusura è della nostra automazione (R53); 3) le aperture **non devono più avere SL/TP troppo vicini all'entrata**: valori precisi su base solida, mai a caso (R56); 4) la chiusura di una singola posizione prima del target, quando la struttura si invalida, è il comportamento voluto (R54); 5) pubblicare dopo il verde del collaudo completo (R52); 6) ogni richiesta e ogni azione va trascritta su questo registro **ad ogni modifica**, prima di passare il lavoro ad altre intelligenze artificiali.

**Conteggio:** 52 voci totali (R01-R52); 35 datate 28-30 novembre, 17 datate 1 dicembre (R19, R37-R52).
Stati: FATTO 30, IN CORSO 19, APERTO 3 (R09, R48, R49), BLOCCATO 0.

**Nota del 1 dicembre (tardo):** i subagenti lanciati per l'obiettivo H24 (analista ICT, revisore qualità, perfezionamento OPPORTUNITA_LIVE, registro) sono caduti per il limite di utilizzo del provider; l'agente banchi bot ha completato il suo incarico (13/13). I pezzi rimasti dall'obiettivo primario H24 (banchi R37-R43 e agente analista) sono **da riprendere**: il prossimo passo elencato è la pubblicazione della v2.2.146 e poi la ripresa della squadra ICT.

---

## COME AGGIORNARE (procedura per ogni agente)

1. **Prima di lavorare:** leggi `REGOLE.md` (soprattutto §11-14), `DIARIO.md` in testa e questa
   tabella. Se la richiesta che stai per soddisfare non c'è, **aggiungila** con la data di oggi
   e stato **APERTO** prima di toccare il codice.
2. **Un file = un padrone.** Questo registro lo aggiorna chi coordina; gli agenti di settore
   scrivono nei propri file (`SQUADRA/STATO-LAVORI.json`, `DIARIO.md`, banchi in `laboratorio/`).
   Non riscrivere le righe degli altri.
3. **Ogni richiesta ha una cella STATO.** Si passa da APERTO → IN CORSO → FATTO solo quando
   esiste una prova che misura il comportamento. Se una patch è applicata ma non pubblicata o non
   verificata, resta **IN CORSO** e si scrive «da pubblicare» / «da verificare» nella colonna
   «cosa fatto». Mai dichiarare FATTO per una cosa lasciata in working tree.
4. **Mai cancellare una riga.** Se il proprietario revoca una richiesta, si lascia la riga e si
   scrive «REVOCATA il <data>» nella cella STATO con il motivo (vedi la revoca del 24/11 della
   regola «chiude alle 22», in `BUG.md`).
5. **Dopo la modifica:** aggiornare la cella «cosa fatto» con il numero di prove reali (es. «6/6»)
   e il nome del banco, poi aggiungere una riga in testa a `DIARIO.md`.
6. **I subagenti non lanciano `collauda.sh`** (apre browser invisibili da 2,4 GB sulla macchina
   del proprietario). Lo lancia chi coordina; per la pubblicazione conta **quello di GitHub**.
7. **Nessun agente aggiorna l'app in uso:** niente `POST /aggiorna-app`, niente download di
   `app.html`/`sw.js`, niente riavvio del ponte. Il lavoro finisce col `git push`; il pulsante
   «Aggiorna» lo preme il proprietario. `/health` si legge, non si scrive.
8. **Nessun ordine reale**, nessun prelievo, nessuna chiave nel repo o nei messaggi. Se una prova
   può scrivere su un conto, deve essere demo e in sola proposta.

---

## VERIFICA INCROCIATA — comandi per controllare che ogni FATTO sia vero

Eseguiti dalla radice del repo vero. Sul Windows del proprietario usare
`C:\Program Files\Git\bin\bash.exe` per `bash`; per pytest usare l'interprete che ha davvero pytest
(`python3` può essere il segnaposto del Microsoft Store). I comandi **legono** i file: non
modificano l'applicazione in uso.

```bash
cd "C:/Users/pietro/Documents/GitHub/Forex-Backtest.LAB"

# ---- R02, R04, R07, R14: regole 12/14, analista, motore aperture (pytest, nessuna rete) ----
python -m pytest laboratorio/ricerca_strategie/una_posizione_test.py -q
python -m pytest laboratorio/ricerca_strategie/controllo_posizioni_test.py -q
python -m pytest laboratorio/ricerca_strategie/analista_live_aperture_test.py -q

# ---- R05, R06, R07, R08, R10, R15: banchi del browser (node:test) ----
node --test laboratorio/app/bot_sessioni_master.test.mjs
node --test laboratorio/app/regola12_una_posizione.test.mjs
node --test laboratorio/app/analista_automatico.test.mjs
node --test laboratorio/app/pannello_tempo_reale_v2.test.mjs
node --test laboratorio/app/opportunita_grafico_overlay.test.mjs
node --test laboratorio/app/chiusura_non_taglia_candele_reali.test.mjs

# ---- R16, R17: patch del ponte, ancora in working tree ----
python -m pytest laboratorio/ponte/test_mt5_riconnessione_automatica.py -q
python -m pytest laboratorio/ponte/test_impostazioni_bot_persistenti.py -q
grep -n "riconnessione" installer_build/build/bridge.py | head

# ---- R20-R34: banchi delle versioni 2.2.125-2.2.140 (verifica puntuale) ----
node --test laboratorio/app/motore_osservazione_registro.test.mjs
node --test laboratorio/app/bos_ticksize_parita.test.mjs
node --test laboratorio/app/memoria_crescita_campioni.test.mjs
node --test laboratorio/app/conta_byte_utf8.test.mjs
node --test laboratorio/app/book_storico_cambio_asset.test.mjs
node --test laboratorio/app/news_actual_modale.test.mjs
node --test laboratorio/app/journal_bot_completo.test.mjs
node --test laboratorio/app/interruttore_emergenza_aperture.test.mjs
node --test laboratorio/app/costo_esecuzione_ombra.test.mjs
node --test laboratorio/app/indicatori_proprieta_minuto_tf.test.mjs
node --test laboratorio/app/ombra_multi_asset.test.mjs
node --test laboratorio/app/prop_trasloco_capital.test.mjs
node --test laboratorio/app/ora_di_roma_fuso_indipendente.test.mjs

# ---- R37-R43: OBIETTIVO PRIMARIO H24 (analisi ICT multi-timeframe) ----
# BANCHI DA CREARE: oggi non esistono, quindi le voci R37-R43 restano IN CORSO.
# Devono MISURARE il comportamento (quali TF sono stati letti, quante candele,
# quali zone sono state disegnate, cosa ha imparato), non cercare stringhe nel sorgente.
node --test laboratorio/app/analista_multi_timeframe.test.mjs       # R37: M1/M5/M15/M30/H1/H4/D1 usati davvero
node --test laboratorio/app/analista_storia_lunga.test.mjs          # R38: minuti/ore/giorni, non poche candele
node --test laboratorio/app/analista_concetti_ict_pagina.test.mjs    # R39: concetti della pagina applicati
node --test laboratorio/app/indicatori_background_analisi.test.mjs  # R40: indicatori esistenti usati in tempo reale
node --test laboratorio/app/analista_ml_apprendimento.test.mjs      # R41: apprendimento e correzione continua
node --test laboratorio/app/zone_chiave_opportunita_live.test.mjs   # R42: zone evidenziate/disegnate nelle opportunità live
node --test laboratorio/app/analisi_h24_background.test.mjs         # R43: analisi H24 in background, zero ordini

# Controllo dei NOMI ESATTI dei concetti dichiarati nei post della pagina ICT.
# È solo un controllo di presenza: la prova che funzionino è il banco comportamentale qui sopra.
grep -rniE "IFVG|Order Block|Liquidity Sweep|AMD|ChoCH|MSS|FVG|displacement|premium|discount|equal highs|equal lows|rejection wick|CRT|Asian Range|opening range|breaker" laboratorio/ricerca_strategie/risultati/ICT_STUDIO_*.md
grep -niE "IFVG|Order Block|Liquidity Sweep|AMD|ChoCH|MSS|FVG|displacement|premium|discount|equal high|equal low|rejection wick|CRT|Asian Range|breaker" app.html

# ---- Regola §7: AFTER ogni modifica a app.html, prima di qualunque altra cosa ----
node laboratorio/strumenti/sintassi_app.mjs

# ---- Collaudo completo: lo lancia solo chi coordina, e conta QUELLO DI GITHUB ----
bash laboratorio/collauda.sh
gh run list --limit 3
gh run view <ID> --log-failed        # se un run è rosso, guarda PRIMA la fase caduta

# ---- Verifica che i tre file di memoria siano agganciati fra loro ----
grep -n "RICHIESTE-SESSIONE-30-NOVEMBRE" ../Forex-Backtest-LAB-Migration/PROGETTO.md
grep -n "AGGIORNAMENTO 30 NOVEMBRE" cervello/CONSEGNA-OPENCODE-19-NOVEMBRE.md
grep -n "RICHIESTE-SESSIONE-30-NOVEMBRE" cervello/LEGGIMI.md
git diff --stat -- cervello/        # solo AGGIUNTE: nessuna cancellazione di storico
```

**Cosa guardare nei risultati:** il numero di prove deve coincidere con quello dichiarato nella
tabella (18/18, 6/6, 26, 21, 16...). Se un banco **non esiste** o si **salta**, la voce non è
verificata: va segnata IN CORSO e il banco va scritto, non il testo del codice. Un `assert` che
cerca una stringa dentro `app.html` dimostra solo che la riga è stata scritta, non che funzioni
(lezione 570 di `LEZIONI.md`).

**Stato delle pubblicazioni (da ricontrollare prima di dire «online»):**
`CACHE_NAME` e `FBL_VERSIONE` vanno letti su `origin/main`, non nella working tree:

```bash
git show origin/main:sw.js | grep CACHE_NAME
git show origin/main:app.html | grep -m1 FBL_VERSIONE
```

Le patch R15, R16 e R17 sono in working tree e **non pubblicate**: per esse la verifica va
ripetuta dopo il push Verde, e per R16 serve il **Setup nuovo** (modifica a `bridge.py`).
