# LISTA MAIN — tutto il lavoro rimasto, in ordine (file di riferimento unico)

**Regola fissa (richiesta del proprietario, 2 dicembre 2026):** questa è ORA la lista
principale. Non si perde il segno: a ogni modifica, correzione o test di un punto, questo
file si aggiorna con i dettagli di cosa è stato fatto, testato e approvato. Le righe non si
cancellano: un punto FATTO resta scritto con la prova che lo dimostra; uno ancora aperto resta
aperto finché non c'è un banco verde a dimostrarlo. Si procede IN ORDINE, capitolo per
capitolo, salvo priorità esplicite del proprietario.

Collegata a `RICHIESTE-SESSIONE-30-NOVEMBRE.md` (registro riga per riga delle richieste, R01…)
e a `LISTA-COMPLETA-RICHIESTE.md` (registro dell'8 novembre). Questa lista raccoglie TUTTO
quello rimasto da fare da entrambi i registri più le scoperte di questa sessione, a capitoli,
nell'ordine di lavoro concordato.

Legenda stato: **APERTO** = non iniziato · **IN CORSO** = iniziato, non ancora verde/pubblicato
· **FATTO E TESTATO** = banco verde, pubblicato, verificato su `origin/main` · **BLOCCATO** =
serve un'azione o decisione del proprietario.

---

## CAPITOLO 0 — DIREZIONE STRATEGICA E VINCOLI (4 dicembre 2026, indicazioni del proprietario)

**Regola:** queste indicazioni valgono ORA come vincolo mentre si chiudono i punti in corso, e
diventano la scaletta di lavoro subito dopo la lista attuale. Nessuna modifica deve andare in
direzione opposta. Si registrano qui per non perdere il filo (anche passando il lavoro a un'altra
sessione/agente).

### A. Lottaggio / rischio 0,5% SEMPRE rispettato (URGENTE, difetto misurato)
- **Stato: FATTO (4 dicembre 2026, collaudo completo da confermare su GitHub).** Misurato il 4 dicembre 2026 il difetto 0.01 fisso; corretto con funzione unica `sizing_rischio.calcola_lotti_per_rischio` (0,5% equity, floor al passo, sotto lotto minimo -> SCARTATO con motivo, mai 0.01 muto).
- Percorsi migrati/verificati: `analista_live_aperture.py`, `apertura_live_coda.py`, `esecutore_demo_live.py`, `segnali_browser_decisore.py` (blocca lots mancanti/non validi). Audit grep `/order/market|invia_ordine_market|place_order`: nessun altro percorso di apertura produttivo.
- Test comportamentali verdi: `sizing_rischio_test.py` 6/6, `esecutore_demo_test.py` 47/47, `analista_live_aperture_test.py` 21/21, `segnali_browser_decisore_test.py` 36/36.
- **Prove (codice):** `laboratorio/ricerca_strategie/segnali_browser_decisore.py:544`
  `"volume": decisione.get("lots") or 0.01` (fallback fisso 0.01 se la decisione non porta lots);
  `laboratorio/ricerca_strategie/analista_live_aperture.py:455` `volume = 0.01` hardcoded.
- **Percorsi con sizing corretto (da non rompere):** `esecutore_demo_live.py` (rischio_euro =
  equity*RISCHIO_FRAZIONE, floor al passo) e `apertura_live_coda.py` (stesso schema).
- **Effetto segnalato dal proprietario:** stop vicino ma posizione aperta a 0.01 fisso => rischio
  reale diverso dal 0,5% (esempio: perdita 16,10 EUR su capitale 5.140 EUR = 0,31%, non 0,5%).
  Con stop vicino il lotto dovrebbe salire per rispettare lo 0,5%; con stop lontano non può andare
  sotto il lotto minimo (va dichiarato/scartato, non forzato a 0.01 in silenzio).
- **Da fare:** una sola funzione di sizing riusabile (equity, distanza stop, valore unità, passo,
  lotto min/max, frazione rischio) usata da TUTTI i percorsi di apertura (esecutore, apertura_live_coda,
  segnali_browser_decisore, analista_live_aperture, eventuali altri). Test comportamentali: stop
  vicino => lotti > 0.01 quando l'equity lo consente; stop lontano sotto lotto minimo => SCARTATO
  con motivo, mai 0.01 muto; rischio effettivo tracciato nel registro.

### B. Apprendimento continuo su posizioni aperte e chiuse (OBBLIGATORIO)
- L'analista/bot deve valutare in background, in modo continuo, le posizioni: come aperte, come
  chiuse, come sono stati spostati SL/BE/trailing/take profit, motivo apertura/chiusura, candela,
  orario/sessione, confidenza, tecnica/strategia, PNL, R. Deve analizzare sia posizioni aperte sia
  chiuse e calcolare una strategia migliore da applicare.
- **Stato: IN CORSO (misura 4 dicembre 2026; normalizzazione schema 5 dicembre 2026).** Misurati `ML_POST_TRADE.json` (153 posizioni campione il 4 dic; 170 record presenti nel file repo al 5 dic) e `osserva_trade_eventi.json`.
  - presenti (misura 5 dic): `strategia` 170/170, `sessione` 170/170, `confidenza` 170/170, `candela_apertura` 170/170, `motivo_apertura` 170/170, `motivo_chiusura` 170/170, `r_multiple` 170/170, `pnl_eur` 169/170.
  - mancanti/da completare: storico reale `sl_spostamenti/be_spostamenti/trailing` (ora espliciti ma vuoti se non disponibili), `tecnica` valorizzata in tutti i casi reali, schema "funzionato/non funzionato" per ogni trade, ciclo continuo dimostrato con test end-to-end e uso nelle decisioni.
  - esistono ml_post_trade/osserva_trade/esiti_condivisi/motore_apprendimento/apprendimento_ict; va dimostrato il ciclo continuo e l'uso nelle decisioni.
- **Cura repo 5 dic 2026:** `ml_post_trade.py` normalizza alias/campi espliciti (`orario`, `r`, `rr_realizzato`, `esito`, `tecnica`, `sl_spostamenti/be_spostamenti/trailing_spostamenti`, `storico_sl_be_trailing_disponibile`). Test: `laboratorio/ricerca_strategie/ml_post_trade_record_test.py` PASS (1/1).
- **Cura repo 5 dic 2026 (ciclo end-to-end dimostrabile, lato repo):** `ml_post_trade.py` ora legge anche fallback grezzi `motivo_broker/perche_chiusa/motivo_esito` per normalizzare `motivo_chiusura`/`motivo_chiusura_normalizzato` e accetta `r_realizzato` (chiave singola, quella prodotta da `esito_e_lezione`) oltre a `rr_realizzato`. Test comportamentale end-to-end `laboratorio/ricerca_strategie/ciclo_apprendimento_end_to_end_test.py` PASS (1/1): record posizione chiusa -> `costruisci_record` produce campi chiave 0.B (orario, motivo_apertura, motivo_chiusura_normalizzato=SL, strategia/tecnica, esito, r/rr, sessione, confidenza) -> `normalizza_struttura_file` idempotente (0 modifiche al secondo passaggio) -> stesso record consumato da `motore_apprendimento.costruisci_report` (trade contato, chiave strategia allineata, nessun parametro sotto soglia/tetto prudenza) e da `apprendimento_ict.analizza` (attribuito, P/L e trade misurati). Regressione mirata verde: ml_post_trade_record + normalizza_record_apprendimento + apprendimento_ict + nuovo e2e = 36 PASS. `motore_apprendimento_test.py`: 24 PASS + 2 FAIL pre-esistenti dipendenti da dati reali `risultati/OPPORTUNITA_LIVE.json` assenti/vuoti nell'ambiente (non toccati).
- **FATTO (repo, 6 dic 2026, export CSV posizioni chiuse — richiesta "Cap 0.C punto 36"):** creato `laboratorio/ricerca_strategie/export_posizioni_chiuse_csv.py` che legge `risultati/ML_POST_TRADE.json` (`posizioni`), filtra solo stato `CHIUSA` e scrive `risultati/posizioni_chiuse_export.csv`. Colonne: `ticket,asset,direzione,orario_apertura_utc,orario_chiusura_utc,sessione,confidenza,tecnica,motivo_apertura,rr_realizzato,pnl_eur,esito,stato,fonte` (copre i campi richiesti + utili). Dati mancanti -> `dato non disponibile` (nessun valore inventato); `motivo_apertura` ha fallback da `perche_aperta.motivazione`. Misura reale: 163 posizioni CHIUSE esportate su 173 totali (10 APERTA escluse). Test comportamentale: `laboratorio/ricerca_strategie/export_posizioni_chiuse_csv_test.py` 4/4 PASS (dati sintetici/tmp: filtro CHIUSE, mapping/fallback ND, CSV con colonne richieste e righe corrette). Nota: il "punto 36" numerico globale in lista è R2 tunnel inverso (cap. 8) — contenuto diverso; questo export è tracciato qui in 0.B perché riguarda le posizioni chiuse.
- **Ancora bloccato/non dimostrato live:** produzione reale nuova che riempia `candela_apertura` nei record vecchi/live, storico reale `sl_spostamenti/be_spostamenti/trailing`, schema esplicito "funzionato/non funzionato" per ogni trade nei report decisionali, ciclo continuo H24 dimostrato sul PC proprietario (osservatore->ML->parametri) e uso effettivo nelle decisioni live. Nessun tocco a app/ponte/installer.

### C. Confidenza e qualità (obiettivo progressivo)
- **Stato: FATTO (4 dicembre 2026, modulo misurato; soglia sale solo con dati).** Creato
  `laboratorio/ricerca_strategie/confidenza_progressiva.py` + `confidenza_progressiva_test.py` (6/6).
  Livelli 70->80->85->90->95; ogni livello richiede campione e metriche misurate (n, win rate,
  profit factor, expectancy R). Senza dati sufficienti resta 70. `esecutore_demo_live.py` consulta
  la soglia progressiva nel fallback default (env/pannello vincono sempre); l'origine è scritta nel rigo.
- Obiettivo resta 80+ solo con dati misurati, trade selettivi e profittevoli.


### D. Obiettivo finale prop firm / challenge
- **Stato: FATTO architettura/simulazione (4 dicembre 2026); applicazione live condizionata a strategie confermate.**
- Architettura definita e misurata in `laboratorio/ricerca_strategie/challenge_ftmo_upcomers_sim.py` (seed fisso, 10.000 simulazioni, stdlib+numpy, nessun ordine reale): regole challenge (profit target, max daily loss, max total drawdown), limiti giornalieri/drawdown, trade-per-giorno, costi; output `risultati/challenge_ftmo_upcomers.csv/json/md`.
- Regole operative da rispettare in live/challenge: rischio 0,5% per trade (0A), confidenza progressiva misurata (0C), numero aperture limitato dalla selettività, stesso asset/timeframe solo se strategia confermata dai risultati, stop daily/max drawdown obbligatori, nessuna strategia Instagram applicata senza misura.
- Applicare solo strategie confermate dai risultati; prima di ogni challenge eseguire sim aggiornata e verificare drawdown/giorni.


### E. Regola di memoria (ribadita)
- Ogni richiesta/modifica/decisione va registrata in `cervello/` (LISTA-MAIN, DIARIO, file di
  consegna/passaggio) per non perdere il filo tra sessioni/agenti.

---

## CAPITOLO 1 — Stabilità del sistema (priorità massima)

0-quinquies. **IN CORSO — 2.2.178 (3 dicembre 2026, sera): gli ordini di grafico e bot non
   arrivavano a MT5 per un `**kwargs` vuoto.** MISURATO con `order_check` (non esegue ordini):
   `f(req)` e `f(*(req,))` danno `(0,'Done')`, `f(*(req,), **{})` dà `None` con `-2 "Unnamed
   arguments not allowed"` (Python 3.14.7, MetaTrader5 5.0.6231, build 6368). Quattro
   intermediari inoltravano `**{}`: `_Mt5LockingProxy._chiamata_serializzata` (bridge.py),
   `_mt5_call` (mt5_feed_server.py), `_mt5_call_annuncia`/`_mt5_call_attendi`
   (mt5_order_worker.py). Nei log installati: 590 risposte 502 su `/order/market`, 7 righe con
   `-2`, `/health` 503 `canale_trading:rotto`, worker `ok:false`. Gli EXE in uso erano delle 14:21,
   prima della correzione delle 21:38: il PC girava con codice vecchio e riavviare il worker non
   poteva servire (stesso intermediario). Cura: i quattro intermediari non inoltrano più kwargs
   vuoti; commenti sbagliati sul «canale rotto» riscritti; banco
   `laboratorio/ponte/test_kwargs_vuoti_mt5.py` (7 prove, due con la libreria vera). 592 prove del
   ponte verdi. **Richiede Setup nuovo**: il proprietario installa, poi `/health` del worker deve
   dare `ok:true` e quello del ponte 200 senza canale rotto. Resta APERTO il tracciamento degli
   invii: 10 posizioni GBPUSD reali aperte dalla pipeline browser, 0 `INVIATO`/0 ticket nel
   registro Python e 825 tentativi `SCARTATO` con 502 (vedi DIARIO 3 dicembre sera).

0-sexies. **IN CORSO (fix repo 5 dicembre 2026, da collaudare/pubblicare)** - il registro dei trade non segna gli invii
   riusciti. MISURATO (3 dic): `REGISTRO_TRADE_LIVE.json` 0 INVIATO/0 ticket; 20 aperture in
   `ordini_ponte.json` non riconciliate; causa = scrittura a fine corsa + `result.deal` vs `result.order`.
   **Cura in repo (5 dic 2026):** (1) `installer_build/build/bridge.py`: `ticket_da_risultato_ordine()`
   preferisce `order` poi `deal`; `ponte_registra_ordine()` salva ticket+deal+order e indicizza alias
   (riconciliazione). (2) `esecutore_demo_live.py` aveva gia' giornale `ESITI_POST.jsonl` immediato +
   `ripara_registro_da_giornale()` + `risolvi_pronto_invio()` (verificati).
   **Test comportamentali verdi (4):** `laboratorio/ponte/test_0sexies_riconciliazione_ordini.py`
   (preferenza order>deal; registrazione order+deal+alias; riparazione da giornale; reinserimento riga mancante).
   **Resta da fare:** prova su collaudo completo/GitHub, poi Setup nuovo per effetto live; verificare
   riconciliazione reale a 4 fonti su PC (commento `FBL-Demo-*`). Non toccata catena ordini live.

0-quater. **CAUSA VERA MISURATA E CURATA NELLA 2.2.177 (3 dicembre 2026, sera).** Il primo
   `mt5.initialize()` di ogni processo dura 58-97 s con il terminale build 6368 (2 dic 2026) e la
   libreria MetaTrader5 tiene il GIL: il processo intero e' congelato (sonda a due thread: 0 battiti
   su ~1500). Custode (riavvio solo dopo 6 min se la porta e' in ascolto), launcher (niente secondo
   ponte, attesa 240 s), collegamento a MT5 all'avvio in tutti e tre i processi, /pronto del worker
   prima di ogni ordine. Vedi DIARIO 3 dicembre sera. La 2.2.176 qui sotto era necessaria ma non
   sufficiente.
   Storia: **CURA PUBBLICATA NELLA 2.2.176 (3 dicembre 2026, pomeriggio).**
   Misurato con la 2.2.175 installata: il terminale MT5 è sano (sonda a parte: conto, 15
   posizioni e prezzi in 0.0 s), ma il PRIMO `initialize()` dopo l'avvio del terminale dura 33 s
   anche con `timeout=15000`. Il ponte invece era muto, con 25+ `CLOSE_WAIT`, e il custode lo
   riavviava ogni 2 min. La cura agisce dove Python *può* agire, cioè su chi aspetta e non sulla
   chiamata appesa: (1) l'attesa del lock MT5 ha un tetto di 8 s, in `_Mt5LockingProxy` del
   ponte e in `_mt5_call` del feed. Oltre il tetto la richiesta rinuncia PRIMA di toccare il
   terminale (`Mt5Occupato` / 503), quindi i thread non si accumulano più. (2) `/health` di
   ponte, feed e worker è `async` e ha un esecutore suo con un tetto: risponde sempre 200
   («occupato»), così il launcher apre la finestra e il custode non uccide più un processo vivo.
   (3) Se un ripristino sta già collegando, `/connect` risponde 503 «riprova» e NON fa più
   `shutdown()`. Test: `laboratorio/ponte/test_ponte_non_si_incastra.py`. La direzione (B) qui
   sotto resta una semplificazione utile, ma non è più necessaria per sbloccare l'app.
   Testo originale della diagnosi:
   **APERTO, BLOCCANTE (3 dicembre 2026)** — Causa di fondo vera del blocco ricorrente
   del ponte, trovata DOPO aver installato e provato dal vivo la cura "0" qui sotto (quella con
   `_mt5_api_lock`/`_Mt5LockingProxy`) più due tentativi di correzione fatti oggi stesso
   (tetto di 10s su `mt5.initialize()`/`login()`, poi un tetto di 12s su TUTTA l'attesa in
   `_mt5_ripristina_se_necessario()` tramite un `threading.Event` condiviso con `/health`).
   Entrambe le correzioni sono state pubblicate (v2.2.175, commit `f23c1b0` e `917b6e8`, collaudo
   verde, 572/572 test della suite ponte) ma **NON hanno risolto il sintomo dal vivo**: dopo
   un'installazione fresca nella stessa cartella e il lancio dell'app, il ponte (`bridge.py`,
   porta 8000) resta su `/health` irraggiungibile (curl: `HTTP 000`, connessione rifiutata o mai
   servita) nonostante il log del processo dica "Uvicorn running on http://127.0.0.1:8000" e il
   processo risulti vivo (non crashato). **Misurato con `netstat -ano`**: decine di connessioni
   TCP sulla porta 8000, tutte intestate allo stesso PID, in stato `CLOSE_WAIT`/`FIN_WAIT_2` (il
   client ha chiuso, il server non ha mai risposto e non chiude la sua parte) — sintomo di
   esaurimento del pool di thread di Uvicorn/FastAPI, non di un singolo endpoint lento.
   **Diagnosi**: `_mt5_api_lock` è un `RLock` globale preso da OGNI chiamata `mt5.*` nel
   processo (tramite `_Mt5LockingProxy`), e tenuto per l'INTERA durata di
   `_mt5_tenta_ripristino_corpo()` (shutdown+initialize+login). Se il canale IPC verso il
   terminale MT5 è davvero incastrato (lo stesso guasto "canale ordini rotto nei processi di
   lunga durata" già diagnosticato nei giorni scorsi, causa originaria del worker separato
   `Mt5OrderWorker.exe`), una chiamata come `mt5.account_info()` o `mt5.shutdown()` — che NON
   accettano nessun parametro di tempo nella libreria MetaTrader5, a differenza di
   `initialize()`/`login()` — può restare bloccata A LIVELLO DI SISTEMA OPERATIVO/DLL per
   sempre. Un timeout scritto in Python (un `threading.Event.wait(timeout=...)`, come nella cura
   di oggi) limita SOLO quanto aspetta IL CHIAMANTE che ha avviato quel tentativo: il thread che
   esegue davvero la chiamata bloccata continua a esistere, non si può interrompere da Python
   (non si può "killare" un singolo thread bloccato in una chiamata C), e continua a tenere
   `_mt5_api_lock`. Ogni richiesta successiva che tocca MT5 (anche solo `/health` che fa un
   `account_info()` leggero, anche `/positions`, anche un ordine) si mette in coda dietro quel
   lock mai rilasciato — e visto che FastAPI esegue le rotte sincrone in un pool di thread
   limitato (default ~40), bastano decine di richieste in coda (il pannello che fa polling, i
   5-7 processi bot in sottofondo, il custode) per saturare TUTTO il pool: a quel punto anche
   richieste che NON avrebbero bisogno del lock restano senza un thread libero per essere
   servite, e il servizio appare completamente morto dall'esterno pur avendo la porta aperta.
   **Perché "prima del bot" non succedeva**: un solo processo (il ponte) parlava con MT5. Oggi
   tre processi lo fanno in parallelo (ponte, `Mt5FeedServer.exe`, `Mt5OrderWorker.exe`), ognuno
   con le proprie chiamate `mt5.initialize()`/riconnessione indipendenti, più il custode che
   riavvia il ponte ogni 1-2 minuti quando lo vede "non rispondere" (giustamente, dato quanto
   sopra) — ogni riavvio fa ripartire da zero un nuovo tentativo di aggancio al terminale MT5,
   che a sua volta può incastrarsi di nuovo. Da qui anche il sintomo visivo riportato dal
   proprietario: il terminale MT5 che si porta in primo piano e "lampi" di finestre ogni 1-3
   minuti (comportamento della piattaforma MetaTrader5 quando un client si aggancia via IPC, non
   del nostro codice). **Cosa NON risolve il problema**: nessun ulteriore timeout lato Python
   dentro la stessa architettura — il blocco è a un livello che Python non può interrompere
   unilateralmente. **Direzioni da valutare per la cura vera** (nessuna ancora scelta né
   iniziata):
   - **(A) Automatica:** un supervisore che rileva quando `_mt5_api_lock` è tenuto da più di N
     secondi (es. confrontando un timestamp scritto all'acquisizione) e, SOLO in quel caso,
     termina e riavvia l'intero processo del ponte da solo (più aggressivo del custode attuale,
     ma mirato: non aspetta un timeout HTTP, agisce sul sintomo vero). Rischio: un riavvio in
     più non risolve la causa (il terminale MT5 può restare esso stesso in uno stato sporco) e
     potrebbe non bastare da solo.
   - **(B) Architetturale (consigliata, già condivisa e accettata dal proprietario il 3
     dicembre):** UN SOLO processo tenta davvero la connessione/riconnessione a MT5 (il ponte);
     `Mt5FeedServer.exe` e `Mt5OrderWorker.exe` restano processi separati (per l'isolamento
     ordini/feed, scelta deliberata e documentata — vedi intestazione di
     `installer_build/build/mt5_feed_server.py`) ma SMETTONO di chiamare `mt5.initialize()` per
     conto proprio: leggono invece un segnale condiviso su disco ("MT5 è connesso adesso, questa
     è la sessione") scritto dal ponte. Elimina la gara a tre contendenti sullo stesso terminale
     senza fondere i processi e senza perdere la protezione contro un crash del feed che si
     porterebbe dietro gli ordini.
   - **(C) Da NON fare (valutata e scartata il 3 dicembre):** fondere ponte/feed/worker in un
     solo processo — annullerebbe l'isolamento voluto (un bug nel canale dati ad alta frequenza
     bloccherebbe anche l'esecuzione di ordini veri).
   - **Indipendente dal codice:** nelle impostazioni del terminale MT5 stesso c'è di solito
     un'opzione per avviarlo riducendolo a icona — il proprietario può impostarla direttamente,
     a prescindere da qualunque correzione software.
   **Verificato ma NON sufficiente da solo**: 572/572 test della suite `laboratorio/ponte/`
   restano verdi con le due cure di oggi (non le invalidano, semplicemente non coprono questo
   scenario: usano uno stub finto di MetaTrader5 che non può mai restare bloccato come fa la
   libreria vera contro un terminale IPC guasto). Serve un test che SIMULI una chiamata `mt5.*`
   che non ritorna mai, per riprodurre la saturazione del pool di thread in laboratorio prima di
   scegliere e applicare la cura vera.

0-ter. **FATTO E APPLICATO DAL VIVO (2 dicembre 2026, sera)** — Dal tablet "Ordini" e "Grafico"
   non rispondevano più (segnalato dal proprietario dopo l'aggiornamento del semaforo MT5, ma
   causa SEPARATA e non collegata). Misurato sul server stesso (bypassando la rete): la rotta
   che gira le richieste del telefono al PC (`_inoltra` in `server_oracle/ponte_server.py`)
   leggeva SEMPRE `await request.body()`, anche per le GET che non hanno mai un corpo — con
   più middleware impilati davanti, questo poteva restare in attesa per sempre (lo stesso file
   aveva già risolto un caso simile per `/kraken/configura`). Corretto: il corpo si legge solo
   per POST/PUT. **Applicato direttamente sul server e verificato dal vivo**: la stessa
   richiesta che restava bloccata per sempre ora risponde in 1-4 secondi. 9/9 prove nuove,
   527/527 prove del ponte verdi in totale. Il tablet dovrebbe funzionare già ora, senza
   aspettare nessun Setup (questa correzione vive sul server, non nell'app installata).

0. **FATTO, da pubblicare con un Setup nuovo (2 dicembre 2026, sera)** — Causa di fondo del
   blocco ricorrente del ponte/MT5 segnalata dal proprietario: «si blocca ogni tot minuti, devo
   spegnere e ricollegare MT5 a mano, il custode non lo fa ripartire». **Trovato nel codice**:
   `bridge.py` aveva un solo lock (`_mt5_order_lock`, un solo uso, solo invio ordini) e NESSUN
   lock che serializzasse le LETTURE al modulo `MetaTrader5` (positions, account,
   history_deals, ecc.), che non è documentato come sicuro per chiamate concorrenti da thread
   diversi. Oggi almeno 7 processi di sfondo interrogano il ponte ogni 15-60s in parallelo
   (FastAPI esegue le rotte sincrone in thread veri) più l'app: probabile causa del canale IPC
   che si inceppa sotto carico concorrente. **Perché il custode non lo risolve da solo**:
   controlla solo che `/health` risponda, non che MT5 sia davvero collegato; e quando riavvia
   il processo per davvero, le credenziali (solo in RAM per sicurezza) si perdono, serve il
   login manuale. **Cura applicata**: `_mt5_api_lock` (un `RLock`, non un `Lock` normale, perché
   `_mt5_ripristina_se_necessario` tiene il lock per l'intera riconnessione e al suo interno
   richiama altre funzioni che lo richiedono di nuovo sullo stesso thread) dentro un
   "involucro" (`_Mt5LockingProxy`) che avvolge il modulo `mt5` stesso: ogni chiamata `mt5.*` in
   TUTTO il file (circa 70 punti) passa sotto il lock automaticamente, senza doverle correggere
   una per una (meno rischio di dimenticarne una, anche in futuro). La sequenza di riconnessione
   resta atomica (nessun'altra richiesta può infilarsi a metà). **Scelta deliberata**: il login
   MANUALE (`/connect`) resta serializzato chiamata per chiamata ma NON reso atomico come la
   riconnessione automatica — renderlo atomico avrebbe bloccato `/health` e tutte le altre
   rotte per l'intera durata di un login lento (il terminale può metterci secondi ad aprirsi),
   lo stesso tipo di blocco che questa cura vuole eliminare, per un rischio residuo raro e
   minore. Prove: `laboratorio/ponte/test_mt5_chiamate_serializzate.py` (6/6, con thread VERI e
   timeout espliciti) + tutta la cartella `laboratorio/ponte/` rilanciata: **504/504 verdi**,
   nessuna regressione. Richiede un Setup nuovo per arrivare all'app installata.
0-bis. **FATTO (2 dicembre 2026, sera)** — Secondo bug trovato nello stesso giro di indagine,
   misurato dai log reali (ripetuti `POST /order/market 400 Bad Request`): **16 rotte**
   (10 di scrittura: apertura/chiusura/modifica/pending/cancel/break-even/trailing ordini, più
   6 di lettura) controllavano `if not mt5_connected:` e rifiutavano SUBITO, senza mai provare
   prima la riconnessione automatica che il ponte sa già fare (come invece fa `/health`). Un
   intoppo anche di un istante bastava a far fallire per sempre un tentativo di apertura.
   Corrette tutte: ora chiamano `_mt5_ripristina_se_necessario()` prima di decidere. Trovato e
   corretto un difetto preesistente in `/positions` (non era protetta come si credeva). Lasciato
   un bug preesistente NON corretto in questo compito, solo documentato: `/order/break-even`
   passa i parametri sbagliati a `order_modify` e fallisce sempre dopo il gate (da riprendere).
   526/526 prove del ponte verdi (505 + 21 nuove). Richiede lo stesso Setup nuovo del punto 0.

1. **APERTO (serve il proprietario)** — Installare il Setup nuovo (release ≥ v2.2.147-470,
   oggi pronto fino a 2.2.159) sul PC: contiene la cura del crash del ponte (`import math`,
   WinError 64/ProactorEventLoop) e la riconnessione automatica MT5. L'agente non installa e
   non riavvia nulla per regola.
2. **APERTO** — Verificare dopo l'installazione: `ForexBacktestLAB.log` senza più `WinError 64`,
   ponte stabile h24 senza riavvii manuali.
3. **FATTO E TESTATO** (da confermare sul PC reale dopo il Setup) — Impostazioni bot/pannelli
   che sopravvivono al riavvio (R17, R45): pubblicato 2.2.154/158.
4. **FATTO E TESTATO** (da confermare dopo Setup) — Overlay "Visualizza opportunità a grafico" e
   pannello Decisioni live attivi in background anche ad app chiusa (R46).
5. **FATTO E TESTATO** (da confermare sul PC) — Disegni non spariscono più tra un collegamento e
   l'altro: deposito `fbl_disegni_persistenti` (R18, R47).

## CAPITOLO 2 — Unificare le decisioni di apertura sotto un solo programma Python

6. **FATTO E TESTATO (2 dicembre 2026)** — Inventario dei NOVE meccanismi che aprono ordini:
   pull back (`pullback`), No-Wick (`nowick`), sette regole del motore (`sweep`, `ifvg_sweep`,
   `ifvg_inv`, `trendline`, `hs`, `hs_retest`, `triangoli`; più due regole `soloOsserva` che non
   aprono mai: `sweep15_c`, `ifvg_spike_c`). Confermato nel codice che tutti e nove passano
   dalla stessa porta unica `fblAutoInviaOrdineDemo`: le guardie di sicurezza (stop minimo, RR
   minimo, tetto 5/asset, regola §12) valevano già per tutti, non solo per i due citati.
7. **FATTO E TESTATO (2 dicembre 2026, passo 1)** — Il ponte registra ogni segnale candidato
   (accettato o scartato con il motivo) per qualunque dei nove meccanismi:
   `POST /segnali/candidato`, `GET /segnali/candidati` (registro su disco, tetto 1000 voci,
   scrittura atomica). La porta unica (`fblAutoInviaOrdineDemo`) esporta ogni esito.
   Prove: `laboratorio/ponte/test_segnali_candidati.py` **7/7**,
   `laboratorio/app/segnali_candidati_tutti_indicatori.test.mjs` **4/4** (pull back, No-Wick,
   regola "sweep" del motore, accettati e scartati). Pubblicato con la versione 2.2.159.
8. **FATTO E TESTATO (2 dicembre 2026)** — Python legge `/segnali/candidati` e fa la sua
   validazione finale indipendente (RR minimo, età del segnale, regola §12 via `/positions`,
   fail-closed se il ponte non risponde): `segnali_browser_decisore.py`, 26/26 prove verdi.
   Scrive il verdetto in `risultati/DECISIONE_FINALE_PY.json/.md`. Il vecchio riconoscimento
   indipendente (`monitor_live_opportunita.py`) resta per ora in parallelo, non sostituito.
9. **FATTO E TESTATO (2 dicembre 2026, confermato dal proprietario: «quello deve aprire le
   posizioni», non solo osservare)** — Interruttore "🐍 Python decide ed apre" nel pannello Bot
   automatico (stesso deposito sincronizzato col ponte di "Periodo di osservazione"): quando
   acceso, il browser fa tutte le guardie e continua a esportare il candidato, ma NON chiama
   più `placeRealMt5Order` — lo fa Python (`segnali_browser_decisore_loop.py` imposta
   `FBL_ORDINI_DEMO_PY=1` solo quando questo campo è vero, letto da `/impostazioni-bot`). Solo
   conto demo, verifica fail-closed del conto, dedup su disco. 30/30 prove verdi lato app, 36/36
   lato Python (nessuna regressione). **Resta da accendere per davvero** (il proprietario lo fa
   dal pannello quando vuole iniziare).
   8-bis. **FATTO E TESTATO (corretto 2 dicembre 2026, sera)** — Periodo di osservazione
   visibile: controllo nel pannello **🤖 Bot automatico** ("🐍 Periodo di osservazione...").
   **Causa trovata e corretta di un difetto vero**: il proprietario l'ha acceso ma restava
   «0 segnali» — il controllo scriveva SOLO in `localStorage` del motore (`fbl_motore_auto`),
   mai sincronizzato sul ponte, quindi impossibile verificare da remoto se fosse davvero acceso.
   Spostato in `fblBotDati().generale.segnaliCandidatiAttivo`, lo STESSO deposito di tutte le
   impostazioni del bot, con la stessa copia autorevole su `POST /impostazioni-bot`. Rimosso
   anche il controllo duplicato che viveva nelle impostazioni di un singolo indicatore (un solo
   posto, non due). **Secondo difetto trovato e corretto**: il custode dei processi sul PC del
   proprietario carica la sua lista di incarichi solo all'avvio — i due nuovi processi
   (`segnali_browser_decisore_loop.py` ogni 30s, `confronto_decisore_loop.py` ogni 60s) non
   partivano perché il custode era già acceso da prima che venissero aggiunti. Riavviato (il
   coordinatore l'ha fatto per il proprietario, non sapeva come farlo): confermati entrambi vivi
   e che scrivono il loro log. Generano da soli `risultati/CONFRONTO_PYTHON_BROWSER.md` —
   tabella leggibile riga per riga (browser vs Python, coincidono sì/no, motivo), con legenda in
   italiano semplice. 49/49 prove verdi dopo la correzione. Resta da verificare con dati VERI,
   dopo l'aggiornamento alla versione pubblicata e un nuovo giro di segnali.
   8-ter. **FATTO E TESTATO (2 dicembre 2026, sera)** — Causa vera del controllo che "non
   succedeva nulla" alla pressione di Salva: `fblBotSettingsSalva` è asincrona, ma sia il
   pulsante "Salva" sia l'autosave la chiamavano dentro un `try/catch` SINCRONO, che non vede
   nessun errore nato dopo il primo `await` — un fallimento vero restava "unhandled rejection",
   invisibile, nessun avviso (nemmeno quello già previsto per la copia sul ponte fallita). Ora
   qualunque errore, anche imprevisto, arriva alla barra di stato. 21/21 prove verdi (3 nuove +
   18 vicine). **Chiarito anche chi apre le posizioni oggi**: `esecutore_demo_live.py` (la
   pipeline Python che legge `OPPORTUNITA_LIVE.json`, indipendente dai 9 indicatori del
   browser) sta attivamente inviando ordini — per questo i segnali candidati restano a zero:
   quella pipeline non passa dalla porta che li esporta, è un'altra strada.
10. **FATTO E TESTATO (2 dicembre 2026)** — Portate in `controllo_posizioni_live.py` le regole
    collegate: nuova `strategia_per_ticket()` (legge REGISTRO_TRADE_LIVE.json), ogni evento
    scritto porta `strategia`/`nome_formazione`/`pl_netto_eur`/`motivo` per l'apprendimento; §13
    verificato già più rigido del necessario; §12 non si applica a questo modulo per
    costruzione (non apre mai posizioni, solo chiude/sposta SL — documentato nel file, non
    inventato un controllo a vuoto). 62/62 prove verdi (52 vecchie + 10 nuove).
11. **FATTO E TESTATO (6 dicembre 2026, test mirati verdi)** - Guardia minima campione prima di
    qualsiasi miglioramento (correzione parametro / variante per sessione): costante testabile
    `MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE = 30` in `laboratorio/ricerca_strategie/motore_apprendimento.py`,
    con `SOGLIA_CAMPIONE` e `SOGLIA_CAMPIONE_VARIANTE` vincolate a un pavimento fisso di 30 (anche via env non
    si puo' scendere sotto). Il motore gia' bloccava sotto soglia; la soglia era 25 e la variante 15: allineate
    alla regola 11. Integrazione coerente con il cervello (`cervello_decisioni`, default campione minimo 30).
    Prove comportamentali: 29 trade = nessun parametro (solo lezione), 30 trade = miglioramento applicabile;
    variante sessione bloccata con 18 trade e applicabile con 30. Test mirati verdi:
    `motore_apprendimento.py --selftest` 41/41, `motore_apprendimento_test.py` 20 pass,
    `motorello_appreso_cambia_decisione_test.py` + `ciclo_apprendimento_end_to_end_test.py` 15 pass/1 skip,
    `cervello_esecutore_integrazione_test.py` + `cervello_decisioni_test.py` 17 pass. 
12. **FATTO E TESTATO (2 dicembre 2026)** — Il decisore Python legge `/impostazioni-bot` ogni
    giro (`segnali_browser_decisore_loop.py`): RR minimo e tetto posizioni per asset del
    pannello sostituiscono i default fissi, e `master=false` blocca SEMPRE l'invio reale del
    decisore, qualunque sia `FBL_ORDINI_DEMO_PY`. Il tetto per asset è un controllo nuovo e
    distinto dalla regola §12 (quella è per strategia+asset+direzione, questo è un numero
    secco di posizioni sull'asset). 36/36 prove verdi (27 vecchie + 9 nuove).

## CAPITOLO 3 — Gestione intelligente delle posizioni in tempo reale

13. **IN CORSO (misurato repo 6 dic 2026, test mirati verdi; prova live/ponte reale mancante)** - Spostamenti di SL in tempo reale, break-even, stop-profit, chiusure anticipate, validati sulla struttura: logica presente e fail-closed ma collegamento record-trade/produzione non completo.
    - **C'è (misurato in `laboratorio/ricerca_strategie/controllo_posizioni_live.py`):** `valuta_struttura()` (M1 feed `/history`, candele complete, riferimento min/max ultime N, soglia rumore 0.1 pip; dati insufficienti => `invalidata=None`, mai numero inventato). `decidi()`: chiusura solo demo verificato + invalidazione misurata + interruttore + cap; perdita chiusa solo con invalidazione misurata (regola proprietario), altrimenti fail-safe/proposta; chiusura anticipata pre-cambio sessione solo se P/L>0 e progresso TP >=60% (mai in perdita). `decidi_breakeven()` (soglia 1R, struttura confermata valida `invalidata is False`, SL a entry+0.1pip margine, mai arretra). `decidi_trailing()` (segue riferimento struttura/swing, solo se gia in pari/oltre, ratchet solo in avanti). `decidi_stop_profit()` (vicino TP >=60% + struttura rotta con misura: porta SL almeno a BE/livello struttura, mai peggio, mai oltre prezzo). `decidi_allinea_stop()` gruppo stesso asset/lato. Gating: `FBL_CHIUSURA_AUTOMATICA` / `FBL_STOP_AUTOMATICO`; senza interruttore => `proposta`, nessun modify/close inviato.
    - **Storico spostamenti (misurato):** journal per-giorno `controllo_posizioni_eventi_YYYY-MM-DD.json` registra eventi con `azione/motivo/esito/chiave/prima/dopo/perche/decisione_cervello/livelli_precedenti` (BE/trailing/stop-profit e, fix 6 dic 2026, anche `sl_allineato` ora porta `prima/dopo`). Questo e registro storico degli spostamenti nel journal.
    - **Collegamento Cap 0.B / record trade (gap parzialmente colmato, repo-side):** `ml_post_trade.py` esponeva campi `sl_spostamenti/be_spostamenti/trailing_spostamenti` ma nessun produttore li popolava. Aggiunto ponte puro `estrai_spostamenti_da_eventi_controllo()` + `carica_spostamenti_sl_da_controllo()` e arricchimento in `costruisci_record()` quando `sorgenti` passa `controllo_posizioni_eventi` o `controllo_posizioni_risultati_dir` (nessun cambio default rischioso). Test: `ml_post_trade_record_test.py` 3/3 verdi (estrazione per ticket, no-op/dedup, collegamento record).
    - **Prove verdi (locale 6 dic 2026):** `controllo_posizioni_test.py` 86/86, `controllo_posizioni_chiusura_automatica_test.py` 14/14, `ml_post_trade_record_test.py` 3/3.
    - **Resta APERTO:** cablaggio end-to-end produzione (`ml_post_trade.main/carica_sorgenti` non passa ancora i journal controllo -> campi storici restano vuoti nel flusso reale); prova live su PC proprietario (modify/close reali su ponte/MT5 + verifica esiti); "validato sulla struttura" qui e swing M1 locale (non conferma ICT multi-timeframe completa Cap.5); definire/validare policy stop-profit quando struttura rotta ma non vicino TP; conferma campo reale progresso_tp/dati prezzo su tutti i broker feed.

14. **IN CORSO (opzione prudente implementata, default OFF – prova demo ancora da fare, 6 maggio 2026)** – Regola "chiudi in una direzione per aprire nell'altra" (es. chiudi BUY in perdita per aprire SELL).
    **Misura:** non esisteva logica di chiusura automatica opposta. Comportamento attuale misurato: `esecutore_demo_live.py` (1b2) consente apertura opposta ma NON chiude la posizione opposta (la registra solo in `posizione_opposta_aperta` per valutazione successiva del controllo); `controllo_posizioni_live.py` può chiudere l'opposta solo dopo, se la struttura è rotta; `segnali_browser_decisore.py` blocca solo stessa direzione/§12, non chiude opposte. Stessa strategia+asset resta bloccata da §12 (chiave senza direzione) salvo scaletta TP.
    **Decisione prudente (non attivata):** implementata come opzione configurabile FAIL-CLOSED, default spento. Flag `FBL_CHIUDI_OPPOSTA_IN_PERDITA_PER_APRIRE=1` (default 0). Chiude opposta solo se: conto demo verificato, ticket opposto noto, profit opposto noto e < 0, perdita <= `FBL_CHIUDI_OPPOSTA_MAX_PERDITA_EUR` (default 10 EUR). Se chiusura fallisce il nuovo ordine è bloccato (fail-closed). Mai per profitto/pareggio/dati mancanti. Rischio residuo noto: se chiusura opposta riesce ma apertura nuova fallisce, la perdita è realizzata senza nuova posizione (motivo del default OFF).
    **Codice:** `laboratorio/ricerca_strategie/regola_inversione_opposta.py` (decisione pura) + hook in `esecutore_demo_live.py` (`chiudi_opposta_se_richiesto`, `chiudi_posizione_ponte`, passo 8b in `riprezza_riga`).
    **Test comportamentali verdi:** `laboratorio/ricerca_strategie/regola_inversione_opposta_test.py` (7/7) + regressione `esecutore_demo_test.py` (47/47). Prova campo demo reale ancora da fare prima di attivare.
15. **IN CORSO (fix repo 5 dicembre 2026, test mirati verdi)** - Motivo di chiusura normalizzato esplicito (TP/SL/manuale/struttura invalidata/altro) in `normalizza_record_apprendimento.py`, `osserva_trade_live.py`, `apertura_live_coda.py`, `ml_post_trade.py`. Test: `test_motivo_chiusura_attribuzione.py` + regressione mirata (30 pass). Resta: riscrittura record storici/validazione live su dati reali.

16. **IN CORSO (fix repo 5 dicembre 2026, test mirati verdi)** - Attribuzione strategia: `osserva_trade_live.mappa_attribuzione()` e `ml_post_trade.attribuisci_strategia()` leggono anche schema registro `aperture[]` (oltre `tentativi[]`) e accettano `strategia`/`nome_formazione`; `apertura_live_coda` salva `nome_formazione/fonte_attribuzione`. Resta: casi senza match reale (nessun ticket/coerenza prezzi) e validazione live.

## CAPITOLO 4 — Stop/TP e qualità dei livelli

17. **FATTO E TESTATO (2 dicembre 2026)** — Stop minimo ora è il massimo fra il pavimento di
    sempre (3×spread/10×pip) e metà dell'ATR vero (14 barre) sul timeframe a vista; se l'ATR
    non è calcolabile (poche candele, serie vuota, asset diverso da quello a vista) ricade sul
    pavimento di sempre, mai un errore. Firma esterna invariata. 24/24 prove verdi (6 nuove +
    18 delle guardie vicine rilanciate senza regressioni).
18. **PARZIALE (misurato 5 dic 2026, codice+test locali; non collaudato GitHub)** - Misura:
    laboratorio/ricerca_strategie/risultati/CAP4_18_19_MISURA_PROPOSTA.md.
    Applicato nel codice (Gruppo A/B, misura prima): P1 backstop rischio 0.5% esplicito in
    sizing_rischio/esecutore (aluta_backstop_rischio); P5 attribuzione obbligatoria
    (strategia+timeframe+sessione+motivo numerico) prima dell'apertura in esecutore_demo_live;
    P6 coerenza simbolo/prezzo fail-closed; 19.1 stop minimo per-asset (XAUUSD 30, XAGUSD 20,
    GBPUSD 17, USDJPY 15, EURUSD 8, default 5); 19.2 pavimento distanza stop 0.10% (NO tetto
    0.80% globale: misura contraria); P2 stop sotto minimo bloccato solo se rischio >0.25%
    (eccezione rischio piccolo, e solo sopra pavimento 0.10%); P3 blocco duro RR<1.0 (RR minimo
    operativo resta 1.5) e NESSUN blocco target<10 pip. P4: guardia no-loss/profit-protection in
    demo già presente nel controllo posizioni; BE aggressivo 0.5R NON applicato (tensione dati).
    **Punto 17 (compito misura BE 0.5R vs 1R) - MISURATO 6 dic 2026, repo-only:** confronto
    backtest reale replay M1 (stesso motore/parametri, cambia solo `break_even_dopo_r`) su
    Confluence C (`C_base_piu_sweep_a1`) + A base controllo, XAUUSD M15/M30/H1, modo libero +
    prop_firm_prudente. Risultato: su 12/12 confronti vince 1.0R sia su PnL sia su PF
    (0.5R vince 0/12 PnL, 0/12 PF; DD meglio 0.5R solo 4/12). Delta medio 0.5R-1.0R: PnL -475.78 EUR,
    PF -0.087. 0.5R taglia troppo presto (molti BE, R medio crolla; es. H1 base PF 0.976 vs 1.126,
    M30 base PF 0.983 vs 1.079). **Decisione:** mantenere default/regola unica BE a 1.0R
    (`SOGLIA_R_BREAKEVEN` default 1.0 in `controllo_posizioni_live.py`; `break_even_dopo_r=1.0`
    nei backtest confluence). NON applicare 0.5R. Resta APERTO solo validazione live/forward
    (nessun dato live/ponte usato) e conferma su altri asset/setup. Report:
    `laboratorio/ricerca_strategie/risultati/misura_be_05r_vs_1r_confluence.md` (+json),
    script: `laboratorio/ricerca_strategie/misura_be_05r_vs_1r_confluence.py`.
    Test: laboratorio/ricerca_strategie/guardie_stop_rr_test.py (28) + sizing/esecutore/decisore/analista verdi.
    Resta APERTO: P4 stop-profit su invalidazione demo da completare con metrica per-strategia;
    attribuzione esito/chiusura completa (ML_POST_TRADE ha motivo_chiusura assente 170/170).
19. **PARZIALE (misurato 5 dic 2026, codice+test locali; non collaudato GitHub)** - Misura:
    laboratorio/ricerca_strategie/risultati/CAP4_18_19_MISURA_PROPOSTA.md.
    Applicato: stop minimo per-asset (non unico cieco) + pavimento 0.10% distanza stop; RR<1.0
    bloccato; NO tetto 0.80% globale; NO blocco target<10 pip. Gruppo C (19.3 spread, 19.4/19.5
    anti-chase BUY/SELL) NON bloccante: aggiunto solo shadow/logging nel record esecutore
    (shadow_spread, shadow_anti_chase) perché misura insufficiente (spread quasi nullo nei
    registri, campi candela/ATR mancanti). Resta APERTO: misura spread reale per tentativo,
    definizione proxy anti-chase + test shadow, promozione in demo solo con coda 30 trade/strategia.
## CAPITOLO 5 — Obiettivo primario H24: analisi ICT multi-timeframe con apprendimento

20. **FATTO E TESTATO (2 dicembre 2026)** (R37) — Tutti i 7 timeframe (M1/M5/M15/M30/H1/H4/D1)
    sono ora davvero calcolati dall'analista ICT. Causa del difetto: H1/H4/D1 erano aggregati
    dagli stessi 2000 M1 (~33h), che per D1 restituivano 1 sola barra — sotto la soglia minima
    di 50, scartati in silenzio. Corretto: H1/H4/D1 leggono nativamente dalla porta 8001
    (MT5 li supporta nativamente, verificato nel codice del feed), con fallback
    all'aggregazione se il feed nativo fallisce per un singolo timeframe. 14 nuove prove +
    6 esistenti rilanciate, 20/20 verdi. **In più**: il file `ANALISI_ICT_LIVE.json` (40 MB,
    riscritto ogni ~45s) è stato scomposto in un file per asset
    (`risultati/analisi_ict/<ASSET>.json`); il file principale resta un riassunto leggero
    (1,5 KB invece di 40 MB). La rotta del ponte che serve l'app (`/live/analisi-ict`)
    ricompone l'analisi intera rileggendo il file figlio: 7/7 prove verdi, nessuna rottura per
    chi legge quella rotta oggi.
21. **FATTO E TESTATO (5 dicembre 2026, banco locale)** (R38) - Banco laboratorio/app/analista_storia_lunga.test.mjs (4/4 verde). Misura comportamentale: su 200 candele M1 con finestra default 20 l'analista usa solo le ultime 20 (candela piu' vecchia = indice 180 = 03:00:00Z, non 00:00:00Z), motivo "19 candele complete"; finestra 100 arretra l'estremo a indice 400 su 500; <40 candele => rifiuto "dati insufficienti", zero oggetti; output deterministico. Limite misurato lato JS: finestra corta (20 barre, hardcoded nel disegno). Lato Python nalista_ict.py storia lunga dichiarata/misurata da codice: M1 2000 barre (min 1440), H1/H4/D1 nativi NATIVE_FETCH_COUNT = max(60,3*MIN_BARS) (H1 504, H4 126, D1 60), soglia scarto <50 barre.
22. **FATTO E TESTATO (5 dicembre 2026, banco locale)** (R39) - Banco laboratorio/app/analista_concetti_ict_pagina.test.mjs (6/6 verde). Comportamento misurato su candele note: FVG rialzista (gap 3 candele, A<B, motivo gap), BOS rialzista (chiusura oltre massimo, confidenza), Order Block (candela opposta prima del BOS, zona con estensione), Tunnel (due bordi inferiore/superiore con A/B), zone chiave (resistenza/supporto/equilibrio coerenti), nessun concetto inventato su serie laterale piatta (no FVG/BOS/OB/tunnel). Ogni oggetto porta famiglia/etichetta/prezzoA-B/tA-tB/confidenza/motivo.
23. **FATTO E TESTATO (5 dicembre 2026, banco locale)** (R40) - Banco laboratorio/app/indicatori_background_analisi.test.mjs (3/3 verde). Comportamento misurato: `mssEma`/`mssAtr` producono valori numerici reali (EMA/ATR finali finiti, ATR>0, warmup NaN poi valori); reagiscono al cambio serie (EMA trend rialzista > EMA trend ribassista); coesistono con `fblAnalistaCalcola` sulla stessa serie senza mutarla (snapshot close identico prima/dopo).
24. **FATTO E TESTATO (5 dicembre 2026, banco locale)** (R41) - Banco laboratorio/app/analista_ml_apprendimento.test.mjs (3/3 verde). Comportamento misurato lato JS: analista deterministico/stateless (stesso input => stesso output ripetuto), confidenza dichiarata per regola e stabile (non derivata da storico), cambiare serie cambia output e tornare alla serie originale ridà lo stesso risultato (nessuna memoria nascosta). Nota: apprendimento reale lato Python esiste (pprendimento_ict.py, pprendimento_ict_test.py verde nella suite ICT).
25. **FATTO E TESTATO (5 dicembre 2026, banco locale)** (R42) - Banco laboratorio/app/zone_chiave_opportunita_live.test.mjs (4/4 verde). Comportamento misurato: ogni zona ha motivo/coordinate A-B/tA-tB/confidenza; presenti resistenza/supporto/equilibrio con motivo specifico; FVG genera zona Imbalance/IFVG con gap nel motivo ed estensione prezzo; BOS+OB genera zone "Rottura struttura" e "Order Block / Rimbalzo" con motivo.
26. **FATTO E TESTATO (5 dicembre 2026, banco locale)** (R43) - Banco laboratorio/app/analisi_h24_background.test.mjs (3/3 verde). Comportamento misurato lato JS: calcolo ripetuto su serie che cresce (60/120/240/500) resta deterministico, <2s, stesso output a parita' input; nessun fetch/POST durante 10 analisi; aggiornamento ultima candela (tick live) cambia/ricalcola senza rompere. Lato Python il loop H24 esiste (nalista_ict_loop.py, nalista_ict.py --loop/un_ciclo_loop, intervallo 60s) ed e' coperto da test.
27. **IN CORSO (misura 5 dicembre 2026)** - Squadra multi-agente ICT ripresa a livello codice/test: nalista_ict.py, nalista_ict_loop.py, pprendimento_ict.py, ponte_analista_opportunita.py, monitor_live_opportunita.py presenti e collegati (punto 27-bis). Suite mirata verde: nalista_ict_test.py analista_ict_loop_test.py apprendimento_ict_test.py ponte_analista_opportunita_test.py monitor_live_opportunita_test.py = **122 passed** (10.60s). Resta da chiudere la parte operativa/live: dimostrare ciclo continuo end-to-end con dati/feed reali e uso apprendimento nelle decisioni (collegato a Cap.0 punto B).
27-bis. **FATTO E TESTATO (2 dicembre 2026)** — Collegata l'analisi ICT alla pipeline che apre
    davvero in demo, come richiesto esplicitamente: «implementiamo il collegamento dell'analisi
    ICT che fa le aperture vere». Nuova funzione `opportunita_da_analista_ict()` dentro
    `monitor_live_opportunita.py` (unico scrittore di `OPPORTUNITA_LIVE.json`, nessun secondo
    processo in conflitto): per ogni asset, legge `risultati/analisi_ict/<ASSET>.json`, prende
    solo gli oggetti ICT dell'ultima ora (finestra dichiarata, per non riproporre formazioni
    vecchie), li converte con `ponte_analista_opportunita.py` (già pronto, 37/37) e li aggiunge
    alle opportunità del giro — stesse soglie minime (MIN_PIP/MIN_RR) rilette dal generatore,
    nessuna regola nuova. Dedup sulla stessa chiave (asset/timeframe/barra_utc/formazione) con
    le voci proprie del monitor, nuovo campo `fonte_voce` ("analista_ict" / "regole_proprie_
    monitor") per sapere sempre da dove nasce una voce. File mancante/invalido per un asset non
    ferma il ciclo degli altri. `esecutore_demo_live.py` non è stato toccato: esegue queste
    nuove voci con le stesse guardie di sempre (RR, tetto per asset, §12, tetto giornaliero).
    69/69 prove verdi (12 nuove + 57 esistenti rilanciate, nessuna regressione).

## CAPITOLO 6 — Studio della pagina Instagram @ict

28. **IN CORSO** — Completare l'indice: oggi 62/81 post coperti, da riconciliare con
    `INDICE-COMPLETO-GRIGLIA.md`.
29. **APERTO** — Continuare la lettura dei post restanti in `cervello/ICT-STUDIO/`.

## CAPITOLO 7 — Difetti di interfaccia ancora aperti

30. **FATTO** (R09) ? Tasto "Nascondi" del pannello dettagli: race condition fra chiusura e
    riapertura. Causa misurata: `ripristinaOppAttivo()` (boot, overlay attivo) chiamava sempre
    `fblOppInfoMostra()` sovrascrivendo `fblOppInfoGeo.visibile=false` salvato dal tasto Nascondi;
    misura: con stato salvato nascosto, la sequenza di ripristino riportava display=block e
    visibile=true. Fix: ripristino usa `fblOppInfoGeoApplica()` (rispetta stato salvato), il click
    manuale ON continua a usare `fblOppInfoMostra()`. Test: `laboratorio/app/pannello_dettagli_nascondi.test.mjs`
    (2 test, verdi).
31. **RISOLTO (misura 6 dicembre 2026, da confermare su GitHub)** (B1, 8/11) - Click sul grafico che porta in una "zona morta" senza dati.
    Causa misurata: con followLatest acceso e vista trattenuta (mercato chiuso/confine), viewEnd restava alla fine dei dati mentre la finestra visiva era al confine; freezeViewIfNeeded() riallineava solo se fblConfineAutosegui()>0. In caso di divergenza tra fonti (confine autosegui 0 ma vista comunque trattenuta da maxViewEnd()), il click spegneva followLatest senza riallineare: la vista saltava dalla candela visibile alla fine dati (zona morta). Misurato col test: prima=120, dopo click=167, idx=167.
    Fix: in freezeViewIfNeeded() riallineo viewEnd al bordo visivo reale quando _fineVisiva < viewEnd - 0.5 (solo se la vista e trattenuta, non quando il margine futuro la spinge avanti).
    Test comportamentale: laboratorio/app/zona_morta_click_divergenza.test.mjs (rosso prima, verde dopo) + regressione laboratorio/app/zona_morta.test.mjs (4 verdi).
32. **FATTO** (B2, 8/11, fix 16/10/2026) - Linee entry/TP/SL degli ordini pendenti non visibili a mercato
    chiuso, ne in replay ne live.
    Causa misurata: `positionBelongsToCurrentView()` in replay live (`liveReplayActive=true`) restituiva `false`
    per gli ordini pendenti non nati nel replay e senza `mt5Ticket` (ramo MT5 connesso: riga ~16582; ramo senza MT5:
    riga ~16587), quindi `drawableOnCurrentChart()` li escludeva e il blocco di disegno non tracciava entry/SL/TP.
    Stesso blocco in live con MT5 collegato (`if(conn && pos.mt5Ticket==null) return false`) nascondeva i pending
    simulati. In piu il filtro temporale del replay in `draw()` scartava i pending senza `createdAt` e quelli con
    `createdAt` reale successivo al `masterTime` quando il replay era fermo sull'ultima candela (mercato chiuso).
    Misura rossa: scenario Playwright dava 0 linee tratteggiate pending (entry/SL/TP) nonostante ordine nel range.
    Fix minimo: in `positionBelongsToCurrentView()` eccezione per ordini pendenti (`kind` LIMIT/STOP, incluse varianti
    MT5) nei tre rami che li scartavano; in `draw()` se manca `createdAt` si mostra, e se il `createdAt` e' dopo il
    punto replay si mostra comunque quando il replay e' fermo sull'ultima candela disponibile (fine dati/mercato chiuso),
    mantenendo il nascondimento nel mezzo del passato.
    Test comportamentale: `laboratorio/app/ordini_pendenti_mercato_chiuso.test.mjs` (3 casi: replay live + createdAt
    futuro rispetto al replay; live con MT5 collegato; replay live senza createdAt) - verde. Sintassi `app.html` OK.
33. **FATTO** (B3, 8/11 — curato 6/12/2026) — Finestra duplicata: elenco asset e watchlist non ereditati dalla
    madre. Causa: `pip_clone_request`/`pip_clone_snapshot` rispondevano e venivano accettati solo da
    slot 0; con madre slot 0 assente (solo PIP aperte) nessuno rispondeva e la nuova finestra restava
    coi 5 default e watchlist vuota. Fix: accetta snapshot da qualunque altra finestra e una PIP con
    stato (asset/custom/watchlist) puo' rispondere; una PIP vuota non risponde. Test:
    `laboratorio/app/elenco_asset_duplicata.test.mjs` (3 casi, compreso "senza slot 0") - verde.
34. **APERTO / PARZIALE** (Capitolo C, bundle 9 voci) — finestre duplicate: sfarfallio posizioni aperte;
    schermo intero bloccato con duplicate aperte; scroll indesiderato; collegamento conto tra
    sessioni (MT5—CSV—Kraken); replay sincronizzato e trasporto posizioni; disegni sincronizzati
    tra pagine; modello barra strumenti su disegno salvato; prestazioni (chiusure lente,
    duplicate che rallentano tutto).
    - Misurato nel codice (6 dic 2026, solo pp.html, senza toccare ponte/installer): (A) sfarfallio posizioni aperte = update() ricostruisce ogni tick le tabelle posizioni (ggiornaTbody/morph, righe ~16879-17015) e i timer/reload da 1s possono ridisegnare spesso; (B) schermo intero bloccato con duplicate aperte = il ripiego CSS (blEntraSchermoInteroCss/blEsciSchermoInteroCss) si attivava quando 
equestFullscreen() veniva bloccato, ma non spostava le barre laterali né gestiva Esc (lo faceva solo il gestore ullscreenchange nativo); (C) scroll indesiderato = scrollToChart() fa sempre scrollIntoView({behavior:'smooth',block:'center'}) (riga ~39802) ed è chiamato dalle azioni BUY/SELL/SL/TP.
    - Fix minimo fatto (B): il ripiego CSS ora applica/ripristina le stesse mosse di layout del fullscreen nativo (blSistemaSchermoInteroCss) e Esc chiude il ripiego. Test comportamentale: laboratorio/app/schermo_intero_ripiego.test.mjs (PASS).
    - Restano aperti: A sfarfallio posizioni aperte, C scroll indesiderato, collegamento conto tra sessioni, replay sincronizzato/trasporto posizioni, disegni sincronizzati tra pagine, modello barra strumenti su disegno salvato, prestazioni/chiusure lente.

## CAPITOLO 8 — Server e infrastruttura

35. **APERTO** (R1) — Percorsi Caddy per segnali/Kraken sul dominio (oggi espone solo `/dati`).
36. **APERTO** (R2) — Tunnel inverso dal PC al server (raggiungere il PC senza Tailscale).
37. **APERTO** (R3) — Togliere ogni riferimento a `ts.net`/Tailscale (solo dopo R1-R2).
38. **RIMANDATO di proposito** — Limite di richieste per indirizzo in Caddy.
39. **BLOCCATO (non dipende da noi)** — Migrazione ARM su Oracle: nessuna capacità disponibile
    in nessuna taglia; riprovare periodicamente.

## CAPITOLO 9 — Dati, Firebase e costi

40. **APERTO** (E1) — `E:\Forex Backtest Lab\dati` resta vuota: verificare sul PC il toggle
    "tieni i dati sul mio computer", le chiamate `/dati` con token, la scrivibilità.
41. **APERTO** (E2) — Firebase: misurare CHI scrive davvero (3,1K scritture/giorno non
    spiegate); guardare sempre il report per SKU per primo.
42. **RIMANDATO, autorizzato** — Split fisico del documento disegni per sessione+asset.
43. **FATTO E TESTATO** — Tetto/versione documento disegni condivisi (900 KB, potatura) (R33).

## CAPITOLO 10 — Sicurezza

44. **MISURATO / PARZIALE** (6 dicembre 2026) - Misura (senza leggere/stampare valori): nel repo
    `Forex-Backtest.LAB` nessuno dei 5 file nominati e' presente/tracciato. Trovato
    `installer_build/build/segnali_telegram/configurazione.json` (locale, NON tracciato, gia'
    ignorato da `.gitignore`) con campi sensibili Telegram valorizzati (`api_id`, `api_hash`,
    `telefono`, `chat`); l'esempio `installer_build/build/segnali_telegram/configurazione.esempio.json`
    e' gia' presente e tracciato (valori finti/placeholder). Nello specchio Desktop
    `C:\Users\pietro\Desktop\trading\backtest app\applicazione` i 5 file nominati esistono tutti
    (untracked, NON ignorati dal `.gitignore` dello specchio): `API KEY ANTHROPIC.txt` (106 B),
    `API_KEY_GENERALE-OMNIROUTE.txt` (35 B), `API_KEY_ORACLE.txt` (196 B),
    `API_KEY_TOKEN_ACCESSO.txt` (52 B), `github-recovery-codes.txt` (206 B); risultano untracked anche
    `capital-config.json` e `API Provider/` (da valutare). Fix applicato nel repo: `.gitignore`
    rafforzato con `*API*KEY*.txt`, `*API KEY*.txt`, `*api*key*.txt`, `github-recovery-codes*.txt`,
    `*recovery-codes*.txt` (verificato con `git check-ignore`). Nessun `git rm --cached` necessario
    (nessun segreto tracciato). **Resta manuale (proprietario):** spostare i 5 file fuori dallo
    specchio Desktop (destinazione sicura fuori repo, es. cartella credenziali gia' usata) e allineare
    lo stesso `.gitignore` nello specchio; valutare/spostare anche `configurazione.json` reale del
    ponte segnali fuori dal repo aggiornando il percorso usato dal ponte; verificare che
    `capital-config.json` / `API Provider/` nello specchio non contengano segreti.
45. **MISURATO / PARZIALE** (19 giugno 2026) — Verifica fatta: `guardia_git.py` girava solo come
    hook Claude Code (`.claude/settings.json`, PreToolUse Bash) nel repo vero. **NON girava** nello
    specchio Desktop (`C:\Users\pietro\Desktop\trading\backtest app\applicazione`): lì niente
    `.claude/settings.json` con hook, niente `core.hooksPath`, solo hook `.sample` in `.git/hooks`,
    nessuna `.githooks`. Non girava neanche come hook git nativo nel repo vero e non gira in CI.
    Fix minimo applicato nel repo vero (senza rompere il modo Claude): `guardia_git.py` ora supporta
    anche la modalità git `pre-push` nativa; aggiunta `.githooks/pre-push`; attivato
    `git config core.hooksPath .githooks` nel repo vero. Test comportamento: `laboratorio/ponte/test_guardia_git.py`
    (7/7 verdi). **Resta:** lo specchio Desktop non ha i file hook e non è attivato (config locale
    fuori dal repo) — e per regola non va usato per pubblicare; se va tenuto, va allineato/attivato
    lì a mano. Conta comunque il collaudo GitHub.

## CAPITOLO 11 — Test e collaudo residui

46. **MISURATO / NON RIPRODOTTO (19 giugno 2026, locale)** — Il flaky citato in lista
    (`laboratorio/ponte/test_aggiorna_programma.py::test_un_file_troppo_piccolo_non_viene_lanciato`)
    è stato eseguito 10 volte di fila in locale: **10/10 pass** (singolo ~0,56s; file intero 15/15 pass
    in 3,10s). Nessuna dipendenza da tempo/rete/disco: il test è tutto mockato (`_finge_windows`,
    `monkeypatch` su `urlopen`/`Popen`/versione). **Nessuna causa riproducibile trovata, nessun fix al
    codice.** Nota: la consegna parlava anche di "Sezione del disco in 'altre analisi' mostra 100%"
    (2 novembre 2026, 1 test su 316) ma questa stringa/sintomo non esiste nel repo (cercata in
    `app.html`, `laboratorio/**`, `cervello/*.md`); il punto 46 in lista/blame punta invece al test
    `un_file_troppo_piccolo_non_viene_lanciato`. Se il flaky "disco 100%" ricompare, serve il nome
    esatto del test o il log GitHub.
46-bis. **FATTO (fix minimo misurato, 6 dicembre 2026; conferma finale = collaudo GitHub)** ? `ombra_multi_asset.test.mjs` caso "11. carico misurato: compute per coppia e costo per compute, non incrementabilita finta".
    **Misura (prima della cura):** eseguito il test isolato 10 volte (`node --test --test-name-pattern="11\. carico misurato" app/ombra_multi_asset.test.mjs`, da `laboratorio/`). Tutti 10/10 pass. Numeri raccolti (min di 3 giri per misura, come nel test): `deltaUno` 8.4..42.8 ms, `deltaDue` 35.4..73.1 ms, `rapporto deltaDue/deltaUno` 0.946..4.906 (run: 2.198, 1.035, 4.738, 1.563, 4.906, 1.933, 2.812, 2.000, 0.946, 1.226). I conti di compute sono stabili in ogni run: 70/70/140/140 (1 regola x 7 asset x 5 tf x 2 compute; 2 regole = doppio).
    **Lettura:** il rapporto di tempo ? molto disperso per jitter/GC/contesa CPU (min 0.95, max 4.91 nello stesso test isolato) pur con conteggi identici; sotto collaudo parallelo (20 browser) pu? peggiorare/invertire, quindi una soglia temporale ? non deterministica. La prova comportamentale reale ? il conteggio lineare dei compute.
    **Fix:** rimosso l'assert temporale residuo `deltaUno > 0 && deltaDue > 0` (unico residuo fragile dopo la rimozione delle vecchie soglie 1.2..3.5/0.5..2). Lasciate come asserzioni dure le verifiche deterministiche: 70 compute (1 regola), 140 (2 regole), rapporto compute == 2, pi? `assert.deepEqual(errori, [])`. I tempi/delta/rapporto restano stampati come diagnostico nel log (`carico ombra:`).
    **Prova dopo fix:** test mirato verde (1/1 pass). I 10 run misurati sopra sono la base di dispersione. Non eseguito collaudo browser completo (costoso/conteso); fa fede GitHub. File: `laboratorio/app/ombra_multi_asset.test.mjs`.
47. **APERTO** — Riarmare un Monitor di sorveglianza su ponte/MT5 se necessario.
48. **REGOLA PERMANENTE** — Dopo ogni nuova cura: aggiornare SIA questo file SIA
    `RICHIESTE-SESSIONE-30-NOVEMBRE.md` con stato e prova, mai riscrivere lo storico.

## CAPITOLO 12 — Segnalato dal proprietario (2 dicembre 2026, sera)

49. **IN CORSO** — `/health` del ponte bloccava fino a 10+ secondi quando tentava di riconnettere
    MT5 (shutdown+initialize+login dentro al lock unico `_mt5_api_lock`), superando il timeout di
    8s del custode: il custode leggeva "non risponde" e UCCIDEVA l'intero programma, scollegando
    per davvero un MT5 che magari stava per riconnettersi da solo. Cura: il ripristino vero parte
    ora in un thread a parte (`_mt5_avvia_ripristino_in_background`), `/health` non attende mai.
    Banco: `laboratorio/ponte/test_health_non_bloccante.py` (2 prove, verdi). Versione 2.2.165.
    Resta da fare: collaudo completo verde, pubblicazione su main, nuovo Setup Windows, e
    verificare dal vivo che le disconnessioni "manuali" spontanee smettano davvero.
50. **APERTO (profilato 2026-12-06, read-only + misura Playwright)** - Pannelli "Visualizza opportunità grafico", "Decisioni live" e "Dettagli analisi sul grafico" rallentano/bloccano con 287-400 strutture. Evidenza codice: `draw()` chiama `fblOppGraficoDisegna()` ([app.html:32223](app.html:32223)) a ogni ridisegno; quella chiama `fblAnalistaDisegna()` ([app.html:28738](app.html:28738)) che ricalcola SEMPRE `fblAnalistaCalcola()` ([app.html:28641](app.html:28641), nessuna cache/dirty-check). A ogni draw fa anche: `fblDisegniPersistentiAggiungi('analista',...)` + merge/dedup su tutto lo store persistente ([app.html:28646-28656](app.html:28646-28656), max 300 voci in localStorage, chiave `fbl_disegni_persistenti`) e dispatch `fbl-analista-aggiornato` ([app.html:28657](app.html:28657)). Misura (Playwright, 500 candele, Chromium headless): `fblAnalistaCalcola` ~0,046 ms/chiamata (5 oggetti) da sola; pattern persist+merge+JSON+localStorage con store 300 ~0,804 ms/draw; quindi ~0,85 ms/draw di solo overhead analista, moltiplicato per ogni pan/zoom/frame + costo render canvas di 300-400 oggetti (testo/rect/stroke per oggetto). Il sospetto `ySenzaSovrapposizione` O(n²) è **smentito**: la funzione non esiste; il commento [app.html:28710-28715](app.html:28710-28715) dice che l'anti-sovrapposizione è stata rimossa. Causa confermata: ricalcolo+merge+evento per frame, nessun memo per (symbol/tf/idx/rows fingerprint) e store persistente non filtrato per simbolo/TF (accumula fino a 300). Prossimo fix minimo consigliato: in `fblAnalistaDisegna` saltare calcolo se input invariati (stessa serie/idx/finestra/attive) e riusare `fblAnalistaUltimo`; non dispatchare evento se risultato invariato; evitare `aggiungi`/scrittura localStorage nel path draw (fare persistenza solo su cambio dati reale).
51. **APERTO** — Verificare che l'analisi stia davvero trovando opportunità e che quelle trovate
    aprano per davvero le posizioni (non solo osservazione) — da dimostrare con un banco o un log
    dal vivo, non supporre.
52. **FATTO, DA VERIFICARE DAL VIVO** (2 dicembre 2026) — "Decisioni live" non perfettamente
    sincronizzato con l'analisi ICT/analista. Causa trovata: `fblPannelloDecisioniApri()`
    ([app.html:29058](app.html:29058)) chiamava solo `fblDecisioniRicarica()`, che rilegge la
    cache in memoria `fblOppGrafico` — riempita da `fblLiveOppAggiorna()` SOLO se l'overlay
    "Opportunità sul grafico" era acceso. Apertura del solo pannello "Decisioni live" non
    caricava mai il dato fresco di Python/ICT. Cura: nuova `fblDecisioniAggiornaERicarica()`
    che chiama sempre `fblLiveOppAggiorna()` (rotta `/live/opportunita`) prima di rileggere,
    sia all'apertura che a ogni giro del timer. Versione 2.2.167. Resta da verificare dal vivo
    con il pannello aperto senza l'overlay sul grafico.
53. **PARZIALE (6 dicembre 2026, misura+fix codice)** - Posizioni bot chiuse: strategia/risultato completo.
    Misura (ML_POST_TRADE 117 chiusi bot): strategia presente 117/117 (fonte REGISTRO_TRADE_LIVE ticket/tentativi)
    ma risultato incompleto 117/117 (durata/motivo/rr/prezzo_chiusura/stop-target persi nel ramo normalizzazione registro).
    Causa: `ml_post_trade.normalizza_posizioni()` (ramo REGISTRO_TRADE_LIVE) + `esito_e_lezione()`/`costruisci_record()` non
    propagavano quei campi; `export_posizioni_chiuse_csv.riga_csv()` poteva nascondere strategia quando `tecnica="dato non disponibile"`.
    Fix (generazione futura): propagazione motivo/durata/prezzo_chiusura/stop-target/rr_realizzato + export CSV completo.
    Test: `laboratorio/ricerca_strategie/export_posizioni_chiuse_csv_test.py` 3/3, `ml_post_trade_record_test.py` 3/3,
    `python -m laboratorio.ricerca_strategie.ml_post_trade --selftest` 21/21.
    Resta: rigenerare `ML_POST_TRADE.json`/CSV storici quando vuoi (no live) e verificare UI su dati aggiornati; `orario_chiusura_utc`
    resta non disponibile se la fonte non lo fornisce.
54. **FATTO E TESTATO** — Il custode (`custode_processi.py`, tiene vivi i 7 loop) partiva SOLO
    da un'attivita' pianificata "al login": morto alle 19:18 del 2 dicembre, nessuno lo rialzava
    fino alle 21:12 (quasi 3 ore senza analisi ne' aperture). SEGNALATO dal proprietario: «non
    dobbiamo pianificarlo come attivita' pianificata... quando attiviamo i pulsanti deve
    attivarsi lo script... non che lo devo avviare io o un meccanismo esterno». Cura: il ponte
    stesso (`bridge.py`) tiene vivo il custode con un controllo interno ogni 60s
    (`_custode_avvia_se_serve`, config in `dati/custode_avvio.json`), cosi' tutta l'automazione
    dipende da un solo interruttore: il ponte acceso o spento. Banco:
    `laboratorio/ponte/test_supervisore_custode_nel_ponte.py` (4 prove, verdi). Versione 2.2.166.
    Resta da fare: nuovo Setup Windows, verificare dal vivo che il custode sopravviva a un
    riavvio del ponte senza intervento manuale, poi togliere l'attivita' pianificata di Windows
    (diventata inutile) una volta confermato che il nuovo meccanismo regge.
55. **FATTO E TESTATO** (2 dicembre 2026) — RICHIESTO dal proprietario: «implementa anche delle
    sentinelle, così almeno monitorano tutto». Il custode riavvia un processo morto o con dato
    stantio, ma non diceva se il CONTO fosse davvero demo, se i 4 file dati letti dal vivo
    dall'app fossero aggiornati, o se un processo vivo stesse fallendo in silenzio (log fresco
    ma pieno di errori HTTP). Nuovo `laboratorio/ricerca_strategie/sentinella_sistema.py`:
    un giro ogni 90s, scrive `risultati/SENTINELLA_SISTEMA.json`/`.md` con OK/ATTENZIONE/GUASTO
    per: ponte+conto demo, feed, ciascuno dei 7 loop del custode, i 4 file dati vitali, e gli
    errori HTTP/traceback nelle ultime righe di ogni `*_loop.log`. Registrato come 8° processo
    nel custode (`custode_processi.json`), cosi' resta vivo anche lui. Banco:
    `sentinella_sistema_test.py` (14 prove, verdi). MISURATO durante la cura: `cp.pid_vivo()`
    su Windows solleva sempre WinError 87 e torna sempre False (anche per un pid vivo) — curato
    nel nuovo file con lo stesso ripiego (`script_in_esecuzione`) che il custode gia' usa, senza
    toccare `custode_processi.py` (il suo giro non ne soffre perche' ha sempre lo stesso ripiego).
56. **FATTO, SERVE NUOVO SETUP** (2 dicembre 2026, notte) — I due errori trovati dalla sentinella
    (`controllo_posizioni_loop` e `segnali_browser_decisore_loop` con HTTP 400) erano lo STESSO
    problema, non due: entrambi i loop chiamano `/account` o `/positions`, e il ponte risponde
    400 "Non connesso: chiama prima /connect" quando MT5 e' scollegato. I due script si
    comportano correttamente (catturano l'errore, non si bloccano) — non c'era un bug lì.
    CAUSA VERA trovata misurando dal vivo: MT5 e' caduto 3 volte in un'ora e mezza (20:54,
    21:00, 22:07) e non si e' MAI riconnesso da solo, perche' (a) il custode controlla solo che
    `/health` risponda HTTP 200 — e risponde "ok" anche con MT5 scollegato, quindi il custode
    non vede il problema — e (b) le credenziali MT5 vivono solo in RAM (`_MT5_CREDENZIALI`):
    ogni riavvio del ponte le perde, e la riconnessione automatica richiede che una pagina del
    browser sia aperta (`maybeOfferMt5AutoReconnect`). DECISO dal proprietario (scelta esplicita
    fra tre opzioni): salvare le credenziali su disco. Cura in `bridge.py`: `/connect` le salva
    cifrate con DPAPI di Windows (legate all'utente Windows corrente su questo PC, nessuna
    libreria esterna) in `dati/mt5_credenziali.bin`; `_mt5_ripristina_se_necessario()` le
    ritrova da sole quando la RAM e' vuota; "Disconnetti" cancella anche il file, cosi' una
    disconnessione voluta resta voluta. Banco: `laboratorio/ponte/test_credenziali_mt5_su_disco.py`
    (12 prove, verdi), piu' le prove esistenti di `test_mt5_riconnessione_automatica.py` (8,
    ancora verdi). **Resta da fare**: nuovo Setup Windows (bridge.py cambia solo con un nuovo
    installer, vedi `cervello/REGOLE.md`) e verifica dal vivo — riavviare il ponte a mano con
    MT5 collegato e controllare che si ricolleghi senza aprire nessuna pagina.
57. **FATTO E PUBBLICATO** (2 dicembre 2026, notte) — Alleggerimento: `analista_ict` misurato a
    2768s di CPU contro ~171s di tutti gli altri sei loop messi insieme. Alzato
    `INTERVALLO_LOOP_SECONDI` da 30 a 60s in `analista_ict.py:569`. Finestra PowerShell visibile
    ogni minuto: causa di fondo trovata (il custode non scriveva mai il proprio PID, il ponte
    scansionava tutti i processi ogni 60s per saperlo) e risolta, non solo nascosta — vedi
    [[diario 2 dicembre, notte più tardi]]. Collaudo verde (0 falliti). Pubblicato su main
    (`ccea4d2`), versione installer 2.2.168. **Resta da fare**: nuovo Setup Windows (la parte nel
    ponte è compilata, inattiva finché non si installa) — da unire allo stesso Setup del punto 56.
58. **FATTO PARZIALMENTE E PUBBLICATO** (2 dicembre 2026, notte) — RICHIESTO dal proprietario:
    "controllato al secondo, non ci siano ritardi di apertura delle posizioni". Indagine: tutta
    la pipeline bot automatico lavora a POLLING con timer fissi, non a eventi — `analista_ict`
    (≤60s) → `monitor_live_opportunita` (≤30s) → `segnali_browser_decisore_loop` (≤30s) →
    `esecutore_demo_loop` (≤30s) = fino a 150s (75s in media) dal segnale all'ordine, non il
    secondo richiesto. La via manuale (`fblAutoInviaOrdineDemo`, app.html) non ha attese
    artificiali ed è la più rapida delle tre. Scelto dal proprietario: "Pipeline a eventi".
    CURA APPLICATA (via sicura, non la riscrittura completa a eventi — rischio troppo alto su
    un sistema H24 in demo): i quattro stadi (`monitor_live_opportunita.py`,
    `segnali_browser_decisore_loop.py`, `esecutore_demo_loop.py`, `controllo_posizioni_loop.py`)
    stretti da 30s a 5s ciascuno; `analista_ict` resta a 60s (lavoro separato, punto 59). Caso
    peggiore sceso da 150s a ~75s (dominato ora dall'analista ICT). Pubblicato (`6ad41cd`).
    **RESTA APERTO**: il vero rimedio a eventi (file-watch o coda) non è stato fatto — questa è
    una mitigazione, non la causa di fondo risolta. Il decisore Python lancia ancora un
    sottoprocesso nuovo ad ogni giro invece di restare vivo (spreco minore, non toccato). Le
    sale Telegram restano a eventi in ingresso ma perdono il vantaggio nella stessa pipeline.
60. **FATTO E PUBBLICATO** (2 dicembre 2026, notte, durante il check H24 di mezzanotte) —
    SEGNALATO dal proprietario come conseguenza del punto 58: `FBL_CHIUSURA_AUTOMATICA`
    (allineamento stop loss di gruppo + chiusura per rottura di struttura §14 in
    `controllo_posizioni_live.py`) viveva SOLO come variabile d'ambiente del sistema operativo,
    default spento, senza nessun interruttore nel pannello Bot automatico — i due meccanismi
    venivano calcolati correttamente (visti scattare più volte durante la giornata nel log) ma
    MAI inviati per davvero a MT5. Il proprietario: "assolutamente si" (voleva un interruttore
    vero, ACCESO di default). Cura: nuovo campo `chiusuraAutomatica` nelle impostazioni del bot
    (app.html, default true se assente o se un salvataggio vecchio non lo conosce),
    `controllo_posizioni_loop.py` ora legge `/impostazioni-bot` come esecutore e decisore. Si
    spegne solo con `false` esplicito nel pannello. Banco:
    `controllo_posizioni_chiusura_automatica_test.py` (6 prove, verdi). Pubblicato (`6ad41cd`),
    versione 2.2.168 (app.html + sw.js).
59. **APERTO, CAUSA DI FONDO TROVATA** (2 dicembre 2026, notte) — `analista_ict.py`
    (`analizza_asset()`, righe 482-559) ricalcola TUTTO da zero ogni giro: rilegge 2000 candele
    e rilancia tutti i rilevatori (swing, FVG/IFVG, order block, BOS/CHoCH, displacement,
    premium/discount, sessioni) per ogni asset/timeframe, nessuna cache incrementale. Un giro
    per 7 asset×7 TF impiega già 50-60s misurati dai log: con l'intervallo appena a 60s (punto
    57) il margine è minimo — un giro lento fa accodare il successivo invece di saltarlo.
    Alzare l'intervallo è un palliativo sul sintomo CPU; la causa di fondo resta il recompute
    completo. RIMEDIO VERO (non ancora fatto): cache delle barre e dei pattern già calcolati,
    aggiungendo solo le candele nuove e invalidando solo la finestra toccata.

60. **APERTO, CAUSA TROVATA** (3 dicembre 2026, notte) — SEGNALATO dal proprietario: un setup
    "Valid BOS Pullback" perfetto su XAU/USD (confermato, con RR e struttura a posto) NON si è
    aperto da solo, né su M5 né su M1. Trovato nel codice (`app.html`): i 9 indicatori del
    "motore" (`FBL_MOTORE_REGOLE`, righe ~24698+: sweep, ifvg_sweep, ifvg_inv, trendline, hs,
    hs_retest, triangoli, sweep15_c, ifvg_spike_c) girano in sottofondo su una copia invisibile
    delle candele, indipendentemente dal grafico aperto (RICHIESTO esplicitamente dal
    proprietario il 27 novembre: «le posizioni si devono aprire indifferentemente dal time
    frame che si sta guardando»). **`valid_bos_pullback` e `no_wick_retest` non sono MAI stati
    portati in quel motore**: il loro `compute()` (riga ~30377) gira solo sulle candele `rows`
    del grafico che l'utente ha davanti in quel momento, sul timeframe che sta guardando — non
    su quello impostato nel pannello Bot automatico. Se il setup si forma mentre il proprietario
    guarda un altro asset/timeframe (o l'app è chiusa), per questi due indicatori non scatta
    nessuna apertura automatica, a differenza degli altri 9. RIMEDIO (non ancora fatto):
    migrare `valid_bos_pullback` e `no_wick_retest` dentro `FBL_MOTORE_REGOLE` (o un motore
    gemello con la stessa logica di candele invisibili), cosi' tutti e 11 gli indicatori
    automatici abbiano la stessa indipendenza dal grafico in primo piano.

---

## CAPITOLO 13 — Richieste del proprietario (3 dicembre 2026, sera tardi, con tre immagini)

56. **APERTO** — Aggiungere l'**estensione Fibonacci** accanto al ritracciamento Fibonacci già
    presente: nel punto in cui sta ora il pulsante del ritracciamento va messo un **menù a tendina**
    di scelta, con la stessa logica del menù a tendina delle linee sul pannello laterale degli
    strumenti. Logica da seguire: TradingView, con tre punti **A, B, C** (nell'immagine A è 0 a
    4.564,117, B è 1 a 4.347,140, C è il punto di proiezione). Livelli visibili come in figura:
    0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.618 (4.213,049) e 2.618 (3.996,072); le estensioni
    si propagano da B nella direzione A→B. Ogni livello va disegnato con etichetta numerica e
    prezzo, come il ritracciamento attuale. Prima di toccare `app.html`: misurare come sono
    costruiti il pulsante e il menù delle linee, e scrivere un banco che verifichi i prezzi dei
    livelli calcolati dai tre punti (non un controllo sul testo del sorgente).

57. **APERTO** — Le etichette di testo apposte sui disegni **si spostano lungo il bordo del grafico**
    quando si trascina il grafico o si fa zoom, invece di restare ferme sulla posizione del disegno.
    Comportamento richiesto: pan e zoom non devono mai muovere il testo rispetto al disegno; quando
    il disegno esce fuori dall'area visibile, il testo **va nascosto insieme a lui**, non riportato
    sul margine. Nelle immagini: "DOMAIN" e "TARGET" restano attaccati ai rispettivi riquadri, e
    il prezzo 3742.42 non deve scivolare sul bordo dei prezzi. Banco in `laboratorio/app/` che
    misuri la posizione dell'etichetta prima e dopo pan/zoom e il suo nascondersi fuori area.

66. **APERTO (4 dicembre 2026)** — **Disegni sulle pagine duplicate: persistenza e salvataggio.**
    Richiesta del proprietario: quando si inseriscono disegni (linee, rettangoli, Fibonacci, ecc.)
    in pagine duplicate, devono essere salvati. Chiudendo l'applicazione e tutte le pagine main/duplicate,
    riaprendo lo stesso asset sulla pagina main o sulle pagine duplicate, i disegni devono riapparire,
    non cancellati. Serve salvare non solo nel main ma anche in memoria/persistenza per le pagine
    duplicate. Verificare flusso: creazione su duplicata → persistenza → riapertura main/duplicata →
    disegno presente; test comportamentale.

65. **APERTO (4 dicembre 2026, notte)** — **DXY / indice dollaro come contesto per le aperture,
    senza dare per scontata la correlazione.** Richiesta del proprietario: per XAU/USD (e in
    generale per oro, petrolio, cambi e flussi) verificare anche il dollaro, perché l'oro è
    prezzato in USD; il DXY misura la forza del dollaro contro sei valute con **l'euro al 57,6%**,
    quindi una mossa BCE può muoverlo anche senza notizie USA; serve a leggere sentiment, tassi e
    a filtrare i movimenti delle coppie. **Limiti espliciti dati dal proprietario**: le correlazioni
    **non sono fisse** (ci sono fasi in cui dollaro e azionario salgono insieme e il legame inverso
    si indebolisce). Misurato sul conto demo: `USDX` e `UUP` **non sono visibili** (nessun tick)
    ma hanno **200 candele H1 di storia reale**; sui conti Upcomers/FTMO il DXY è presente.
    Correlazione misurata XAUUSD/USDX sugli ultimi 49 ritorni H1 comuni: **+0,156**, quindi
    NON la classica relazione inversa: conferma che il segno va letto dai dati. Progetto: modulo
    che calcola la correlazione mobile per asset/sessione, la usa come **conferma** solo quando il
    dato è disponibile e il segno è statisticamente stabile, e fa fail-closed (nessuna conferma,
    nessun blocco) quando il simbolo non c'è come su MetaQuotes-Demo.
    **CORREZIONE misurata il 4 dicembre (non cancellare la riga sopra, che resta come storia):
    `USDX` su MetaQuotes-Demo NON è l'indice dollaro ma "SGI Enhanced Core ETF" (prezzo ~25). Il
    +0,156 era un artefatto: passi fra timestamp comuni distanti anche ore. Con passi H1 contigui
    i proxy veri danno UUP −0,2925 (n=46) e USDU −0,3890 (n=46); `USDX` dà +0,0556 (n=38), ma
    tutti hanno l'ultima candela ferma da ~301 minuti. Il modulo `dxy_conferma.py` scarta il falso
    amico leggendo descrizione/percorso, ripiega sul paniere pesato dei majors (EURUSD 57,6%,
    USDJPY 13,6%, GBPUSD 11,9%, USDCHF 9,1%, AUDUSD 6,2%, USDCAD 4,2% — pesi dichiarati come
    assunzione e rinormalizzati), pretende ≥4 gambe e copertura ≥80%, e richiede campione ≥30 e
    |rho| ≥ 0,10 con lo stesso segno nelle due metà. Restituisce favorevole/sfavorevole/neutro/
    non disponibile con `blocca=False` sempre: è una conferma, mai un gate. Banco 17/17 verdi.**

## CAPITOLO 14 — Ciclo automatico intelligente (richieste del 3 dicembre 2026, notte)

60. **APERTO** — **Sessioni, orari, notizie e chiuse a tempo.** Verificare e curare: (a) quali
    sessioni (Asia/Londra/New York) e orari il bot prende nota e se li usa davvero per decidere;
    (b) il filtro **notizie high-impact con finestra in minuti** deve essere rispettato DAVVERO
    prima di ogni apertura (parametro in minuti, blocco reale, non solo dichiarato); (c) la
    **chiusura al raggiungimento della finestra della sessione** espressa in minuti deve avvenire
    sul serio, calcolata sulle sessioni precedenti; (d) il **tetto giornaliero: 0 = nessun tetto**
    da verificare nel codice e nelle impostazioni salvate. Fronte affidato a un agente di misura.

64. **APERTO (precisazione del proprietario, 4 dicembre 2026)** — **Chiusura in prossimità del
    cambio sessione: "N minuti PRIMA", e decide l'analista.** La regola temporale deve essere «N
    minuti **prima** del cambio sessione», non dopo. La decisione finale di chiudere o meno la
    prende **l'analista internamente** (`controllo_posizioni_live.py::decidi()`), usando quel segnale
    insieme a struttura, P/L e progresso verso il target: la regola temporale è un **ingresso**, non
    un interruttore con soglia fissa. Misurato oggi: `finestraMinuti=1` nel pannello (default di
    riserva 15) e `SOGLIA_PROGRESSO_SESSIONE=0.6` come costante nel codice — vogli parametri e
    soglie apprese, non numeri scelti due volte.

61-bis. **APERTO (4 dicembre 2026, notte, con esempio del proprietario)** — **Zona NO-PRINT /
    zero-print: misurarla,	testarla e imparare come posizionarsi.** Concetto spiegato dal
    proprietario con un grafico: la fascia grigia è una zona dove non si sono scambiati contratti;
    il mercato è tornato lì, ha preso i contratti mancanti e ha continuato con un rimbalzo. Questa
    è esattamente la «fill the imbalance / vacuum» del footprint. Nel codice il calcolo ESISTE ma
    non è mai stato misurato: `footprintFindZeroPrintRowsForCandle` (app.html:59526), un rigo è
    buco se un lato ha zero contratti (ricostruendo tutta la scaletta nello stesso passo);
    `footprintBuildZeroPrintZones` (app.html:59560), la zona nasce nella candela del buco e si
    allarga finché una candela la mitiga; parametri `#footprintImbalanceMinRows` (default 1) e
    `#footprintImbalanceMaxRects` (default 8), opacità 30%; archivio per minuto in IndexedDB
    `fpArc:<asset>:<giorno>` per 60 giorni (`footprintArchivioAggiungi` app.html:57202).
    **Misura da fare (prima di qualsiasi regola)**: per ogni zona, se è stata riempita sì/no, in
    quanti minuti/candele, direzione dopo il riempimento, R guadagnato entrando al riempimento con
    stop oltre il bordo opposto, e il tutto per asset/sessione/timeframe. Poi in **ombra** (nessun
    ordine) per campione, e solo con aspettativa positiva si accende l'ingresso. Un esempio non è
    una regola: senza il numero misurato non si insegna nulla al sistema.

61. **APERTO** — **Strumenti di volume dentro le decisioni automatiche.** Richiesta: profilo
    volumetrico con **VAL/VAH/POC in automatico, tracciato internamente e SENZA disegno a
    grafico**; **footprint/heatmap** usato come conferma; **zone a buco di contratti (zero print /
    not volume)** tenute sotto osservazione per reazione; **zone a basso volume ("punti di ripresa")**
    sugli istogrammi giornalieri e di sessione; **zone di dominio** e schema **AMD
    (Accumulation-Manipulation-Direction)**. Usare le impostazioni già settate nel programma
    (zero print, sensitivity, tolleranze, numero barre) invece di costanti duplicate: elencare le
    costanti che oggi vivono in due posti.

63. **IN CORSO (3 dicembre 2026, notte)** — **Analista ICT modulare a blocchi + concetti mancanti.**
    Richiesta: «addestriamo l'analista con questi nuovi concetti... rendilo a blocchi non un blocco
    unico, sennò cicla lento e non sarebbe performante per l'analisi in tempo reale». Concetti da
    aggiungere a quelli già calcolati (BOS, CHoCH, FVG, IFVG, order block, displacement, liquidity
    sweep, premium/discount, prev_day/session high-low): **Judas swing, silver bullet, AMD
    (Accumulation-Manipulation-Direction), CRT, BPR, SMT divergence, unicorn, turtle soup, breaker
    block, dealing range, killzone orarie, equal high/low**. Struttura: un modulo per concetto con
    la stessa interfaccia e la stessa tracciabilità `fonte_post`, un registro unico che li carica e
    li accende/spegne (aggiungere un concetto = un file + una riga, non toccare il motore), costo
    misurato per concetto e tetto dichiarato, output nella stessa forma di oggi.

62. **APERTO** — **Scrivere sempre il perché.** «abituandoci a scrivere sempre i risultati e del
    perché ha funzionato e perché non ha funzionato». Misurare quali file hanno davvero un campo
    motivo numerico oggi (contare le voci reali), correggere le posizioni che risultano "dato non
    disponibile", e progettare campi strutturati riutilizzabili dall'apprendimento.

59. **IN CORSO (3 dicembre 2026, sera tardi)** — **Ripristinare il popup di conferma per gli ordini
    MANUALI.** Misurato dal vivo: un ordine manuale inviato dalla **barra rapida dentro al grafico**
    (#quickBuyBtn/#quickSellBtn) è partito senza che comparisse la conferma (ticket EURUSD SELL
    0,01, commento "Manuale", 22:08:56 UTC). `placeRealMt5Order` (app.html:37975) chiede conferma
    quando non è `forz.senzaConferma`, e i pulsanti rapidi inoltrano solo il click a BUY/SELL: quindi
    la conferma DOVREBBE esserci — la causa vera va misurata (sospetto: popup mostrato in un
    documento/finestra non visibile, oppure una strada manuale che passa `senzaConferma`). Regola
    del proprietario: «si chiede sempre la conferma dell'esecuzione dell'ordine, ovviamente solo
    ordini manuali, quelli automatici non serve». Le strade automatiche (segnali Telegram
    app.html:51120-51173, motore browser 22333, chiusure 38411) restano senza conferma. Banco in
    `laboratorio/app/` che misura la VISIBILITA' della conferma al click manuale.

58. **APERTO** — Aggiungere alla barra degli strumenti un **Testo singolo / testo libero**: si
    inserisce un testo qualsiasi sul grafico, senza linee, frecce o altri elementi. È un disegno
    come gli altri: va salvato come **modello** e va inserito nella lista "**Modello**" con i disegni
    esistenti. Banco che verifichi che un testo creato diventi un modello salvabile e riapplicabile.

Nota comune: sono tre modifiche a `app.html`; ognuna richiede il suo banco in `laboratorio/app/`,
il controllo di sintassi subito dopo l'ultima modifica, il collaudo completo verde e un nuovo
`CACHE_NAME`. Vanno fatte dopo la pubblicazione della 2.2.178, non dentro quella versione.

## Come si aggiorna questo file

1. Prima di lavorare su un punto: leggere la riga, capire cosa manca davvero (non supporre).
2. Dopo la cura: cambiare lo stato della riga (APERTO → IN CORSO → FATTO E TESTATO) **solo**
   quando esiste un banco verde che lo dimostra, con il nome del banco e il numero di prove.
3. Aggiungere sempre la data e, se cambia versione dell'app, il numero di versione.
4. Non cancellare mai una riga: se una richiesta è revocata, si scrive «REVOCATA il <data>» con
   il motivo.
5. Specchiare lo stesso aggiornamento in `RICHIESTE-SESSIONE-30-NOVEMBRE.md` quando il punto ha
   già una voce R lì (si aggiunge il numero fra parentesi, come sopra).


## Aggiornamento stato 4 dicembre 2026 (sera, collaudo in corso)

- **IN CORSO (non chiudere finché non verde su GitHub):** blocchi questionario 1C/2A/3B/4A/5A/6A/7/8A/9A/10C/11A+/12A/13/14B/15A/16A/17B/18A/19C/20A cablati in codice (app + esecutore/controllo/motore + regole challenge). Banchi mirati verdi in locale; collaudo completo locale in esecuzione.
- **0B IN CORSO:** normalizzazione record storici misurata; confidenza derivabile copiata top-level dove certa (registro), candela_apertura non inventata dove non derivabile. Prova live end-to-end ancora da fare sul PC proprietario.
- **0D/19C:** funded esposto read-only in `/health` ponte e usato da esecutore come contesto limiti attivi; UI challenge mostra funded. Verifica GitHub/uso reale ancora pendente.


## Filone Instagram ICT (@ict / Inner Circle Trader) — mappatura + estrazione + apprendimento (4 dicembre 2026)

**Fonte:** https://www.instagram.com/ict/ (pagina pubblica). **Regola:** non copiare caption/immagini nel repo; scrivere solo appunti originali riformulati in `cervello/ICT-STUDIO/`. Nessuna chiave/credenziale.

### Stato mappatura (misurato su `cervello/ICT-STUDIO/INDICE-COMPLETO-GRIGLIA.md`)
- Post totali dichiarati profilo: **139** (136 flusso + 3 pinned). Righe tabella indice: 141 (3 pinned + 138 flusso #1-#138 contigui). ID unici: 141.
- **Misura 5 dicembre 2026 (riga-per-riga indice):** COPERTO 57, PARZIALE 2, DA LEGGERE 81, SALTATO 1 (coerente con intestazione indice).
- **Confronto OCR (misura 5 dic, aggiornato):** batch 1 = 10 PARZIALE (caption/metadati, slide non leggibili). Batch 2 = 1 riuscito (DVvvMv-Eu1f), 11 soft-block/shell JS dopo primo fetch. Restano **11 ID senza OCR/caption utile** nel batch residuo (DVgSZn1Ev0y, DVQ2K62Eg_A, DVOJ9pUkseC, DU8PO_UElU8, DU5qdiPkmh4, DTDF6dVEui2, DTA85FUCmFj, DS-kABOkqMO, DSqWSAKkjd7, DSh3iiNkpXh, DRUqWYKkjMZ). Totale DA LEGGERE reale da riverificare riga-per-riga.
- **NUOVI (erano #1 #2):** `DgiB69CkgXe` (4 dic, #1) e `DgfPZpoko3D` (3 dic, #2) = PARZIALE in indice ma **OCR completo presente** + note studio; da aggiornare stato indice.
- **Anomalie:** titoli invertiti #135/#137; ID trattino finale #78 (`DWoYrqjEtR-`) ha OCR ma match ambiguo; duplicati OCR (DXb-uYtErv3, DT0I-mLkuoI, DTP2QO4kk66, DTNSFK2ivSN, DTKhm6eElzR, DSAXQ7tkk0W, DR4TigNkjkr, DRy2WwDkrKh, DQ_LtPwjGGj, DQ2gi9-kgOG); file OCR non-ID di supporto.

### Cose da fare (in ordine)
1. **Mappatura completa aggiornata**: verificare griglia completa profilo (compresi post nuovi dopo 01 dic 2026) e aggiornare `INDICE-COMPLETO-GRIGLIA.md` con ID/data/titolo/stato; segnare duplicati.
2. **Estrazione post nuovi/prioritari**: leggere prima i 2 post nuovi (4 dic, 3 dic) + post DA LEGGERE non coperti; per ogni post creare/aggiornare file studio in `ICT-STUDIO/` con: concetto, regole operative, condizioni invalidazione, time frame/sessione, cosa misurare, come si collega ai moduli esistenti.
3. **Consolidamento regole**: aggiornare `cervello/ICT-STUDIO/REGOLE-OPERATIVE.md` e `INDICE-COMPLETO-GRIGLIA.md` dopo ogni blocco estratto.
4. **Istruire analista ICT (codice)**: IN CORSO (5 dic 2026, passo 4). Implementati 2 moduli minimi compatibili col registro: `concetti_ict/ob_mean_threshold.py` (Mean Threshold 50% OB: retest rispettato/violato/nessuno, fonte DTP2QO4kk66-order-blocks) e `concetti_ict/fvg_fill_levels.py` (IOFED25/CE50/FULL100 + primo tocco/reazione/riempimento%). Registrati in `concetti_ict/registro.py`. Test comportamentali sintetici verdi in locale: `laboratorio/ricerca_strategie/concetti_ict_ob_mean_fvg_fill_test.py` (8/8) + regressione `concetti_ict_test.py` + `concetti_ict_filtro_a1_a2_test.py` (36/36). Non toccati app/ponte/installer. Da fare: altri concetti prioritari dal gap analysis, poi misura costi/collaudo GitHub.
   - **(5 dic 2026, passo 4b, locale)** Aggiunti 3 moduli ICT minimi (solo concetti_ict + test, no app/ponte/installer): `body_close_rejection.py` (`body_close_rejection`, fam. zone/filtro) rejection/fakeout vs body_break su PDH/PDL, session high/low, equal_high_low; `mss_quality.py` (`mss_quality`, fam. struttura) score 0-4 BOS/CHoCH (sweep precedente, close oltre swing, displacement/FVG associato, livello HTF vicino) -> valido/debole; `daily_bias_pdh_pdl.py` (`daily_bias`, fam. contesto) bias long/short/neutro da struttura recente + PDH/PDL + premium_discount/dealing_range. Registrati in `registro.py` (dopo `fvg_fill_levels`, indipendenti). Test comportamentali: `concetti_ict_body_mss_bias_test.py` (7/7) verde. Regressione verde: `concetti_ict_test.py` + `concetti_ict_ob_mean_fvg_fill_test.py` + `concetti_ict_filtro_a1_a2_test.py` (totale suite lanciata 51/51). Nessun commit/push.
5. **ML/apprendimento**: ogni decisione/posizione deve portare concetto ICT, setup, timeframe, sessione, esito, motivo; aggiornare normalizzazione record e ciclo apprendimento.
6. **Backtest completo** (tutti concetti/strategie/indicatori/automazioni): storico multi-timeframe, breve e lungo termine; **due scene**: (A) conto libero, (B) conto prop firm prudente/preciso (regole DD/daily/limiti). Report per concetto+strategia+timeframe con win rate, PF, expectancy R, DD, numero trade, periodo.
7. **Solo dopo misura**: promuovere solo concetti con evidenza; disattivare/limitare quelli senza campione o con aspettativa negativa.
8. **Test/collaudo**: ogni modulo nuovo con test comportamentale; collaudo completo verde; fa fede GitHub.
