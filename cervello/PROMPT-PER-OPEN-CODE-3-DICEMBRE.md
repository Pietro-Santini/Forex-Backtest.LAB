# Prompt da incollare in Open Code — Forex Backtest LAB, 3 dicembre 2026

Incolla tutto questo messaggio come primo messaggio della sessione.

---

Lavori sul repository **Forex Backtest LAB** (app di trading automatico su MetaTrader5, in
produzione su conto demo H24). Il file guida del progetto è `CLAUDE.md` nella radice — leggilo
per primo: regole di pubblicazione, collaudo obbligatorio, lingua (italiano), stile dei commit.
La memoria del progetto è in `cervello/`: leggi `cervello/LEGGIMI.md`, `cervello/REGOLE.md` e
**soprattutto** `cervello/LISTA-MAIN-PROPRIETARIO.md` (è la lista di lavoro ufficiale, aggiornata
ad oggi: il punto **0-quater** in cima al Capitolo 1 è il problema aperto più urgente, descritto
in dettaglio). Leggi anche `cervello/DIARIO.md` dalle voci del 3 dicembre 2026 in poi per la
cronologia di oggi.

## Il problema aperto (priorità massima)

Il ponte (`installer_build/build/bridge.py`, servizio FastAPI sulla porta 8000, in comunicazione
con MetaTrader5 per aprire/chiudere ordini veri) si blocca periodicamente — ogni 1-3 minuti,
secondo il proprietario — al punto che **tutto il servizio smette di rispondere**, non solo le
rotte che toccano MT5. Il sintomo visibile: il launcher dell'app resta fermo su "Sto avviando
Forex Backtest LAB..." per sempre, il pannello mostra "connessione bridge MT5 in corso" senza
fine, e il terminale MT5 si porta in primo piano ("lampi" di finestre) ogni pochi minuti.

**Oggi (3 dicembre) sono state scritte e pubblicate DUE correzioni** (versione 2.2.175, commit
`f23c1b0` poi `917b6e8`, collaudo locale verde entrambe le volte, 572/572 test della suite
`laboratorio/ponte/` verdi):
1. Un tetto di 10 secondi su `mt5.initialize()` e `mt5.login()` dentro
   `_mt5_tenta_ripristino_corpo()` (prima non ce l'avevano, potevano bloccare per minuti).
2. Un tetto di 12 secondi su CHI ASPETTA il risultato di quella funzione
   (`_mt5_ripristina_se_necessario()`, usata da `/positions` e prima di ogni ordine), tramite un
   `threading.Event` condiviso con il meccanismo già esistente di `/health` (mai bloccante).

**Nonostante questo, installando e provando dal vivo oggi stesso, il blocco persiste.** La
diagnosi vera (misurata con `netstat -ano` sul PC del proprietario): decine di connessioni TCP
sulla porta 8000 in stato `CLOSE_WAIT`/`FIN_WAIT_2`, tutte sullo stesso PID — il pool di thread
di Uvicorn/FastAPI è saturo. Causa: `_mt5_api_lock` (un `RLock` globale, preso da OGNI chiamata
`mt5.*` nel processo tramite `_Mt5LockingProxy`) viene tenuto per l'intera durata di un tentativo
di riconnessione; se il canale IPC verso MetaTrader5 è davvero incastrato (il guasto "canale
ordini si corrompe nei processi di lunga durata" già diagnosticato e causa originaria del worker
separato `Mt5OrderWorker.exe`), chiamate come `mt5.account_info()` o `mt5.shutdown()` — che **non
accettano nessun parametro di tempo nella libreria MetaTrader5**, a differenza di
`initialize()`/`login()` — possono restare bloccate indefinitamente A LIVELLO DI SISTEMA
OPERATIVO/DLL. Un timeout scritto in Python limita solo quanto aspetta chi ha CHIESTO il
tentativo, non il thread che lo sta davvero eseguendo: quel thread resta bloccato, tiene il lock
per sempre, e ogni richiesta successiva (anche `/health`, anche di un'altra pagina) si accoda
dietro di lui finché il pool di thread non è saturo e il servizio appare morto dall'esterno.

**Perché è comparso proprio ora (non prima del bot):** prima un solo processo (il ponte) parlava
con MetaTrader5. Oggi tre processi lo fanno in parallelo e indipendentemente (il ponte, il feed
grafico `Mt5FeedServer.exe`, il worker ordini `Mt5OrderWorker.exe`), più un guardiano
(`laboratorio/ricerca_strategie/custode_processi.py`) che riavvia il ponte ogni 1-2 minuti quando
lo vede non rispondere — ogni riavvio fa ripartire un nuovo tentativo di aggancio al terminale
MT5, che può incastrarsi di nuovo.

## Cosa fare (in ordine)

1. **Scrivi prima un test che riproduca la saturazione** in laboratorio: uno stub finto di
   MetaTrader5 la cui `account_info()` (o `shutdown()`) non ritorna mai (es. un
   `threading.Event().wait()` senza timeout, o un `time.sleep` molto lungo), poi verifica che
   con l'architettura attuale il pool di thread si satura davvero e `/health` smette di
   rispondere anche per richieste che non userebbero quel lock. Senza questo test si rischia di
   "correggere" senza aver riprodotto il guasto vero.
2. **Valuta e scegli una delle direzioni già discusse con il proprietario** (dettagli completi
   nel punto 0-quater di `cervello/LISTA-MAIN-PROPRIETARIO.md`):
   - (A) un supervisore che rileva quando `_mt5_api_lock` è tenuto da troppo tempo e riavvia da
     solo il SOLO processo del ponte (mirato, ma potrebbe non bastare se il terminale MT5 stesso
     resta in uno stato sporco);
   - (B) **consigliata, già accettata dal proprietario**: un solo processo (il ponte) tenta
     davvero la connessione; feed e worker restano processi separati (isolamento mantenuto,
     scelta deliberata già documentata in `installer_build/build/mt5_feed_server.py`) ma
     smettono di chiamare `mt5.initialize()` per conto proprio — si agganciano invece a un
     segnale scritto su disco dal ponte ("MT5 è connesso adesso");
   - (C) **scartata**: fondere i tre processi in uno solo — perderebbe l'isolamento tra ordini
     e feed dati, protezione voluta.
3. **Prima di cambiare qualunque cosa, leggi il commento in testa a
   `installer_build/build/mt5_feed_server.py`** (righe 8-33): spiega perché la separazione dei
   processi è deliberata, non un difetto da correggere al volo.
4. Qualunque correzione, segui SEMPRE la procedura di `CLAUDE.md`: alza `FBL_VERSIONE` in
   `app.html`, `CACHE_NAME` in `sw.js`, `MyAppVersion` in `installer_build/installer.iss` tutti
   insieme; `bash laboratorio/collauda.sh` deve essere verde (leggi
   `laboratorio/risultati/ultimo.md`, riga `Falliti: N`) prima di proporre o pubblicare; ogni bug
   ha il suo test nuovo in `laboratorio/`; **controlla `FBL_VERSIONE` su `origin/main` prima di
   scegliere il prossimo numero di versione** (oggi è arrivato a 2.2.175, commit `917b6e8`).
5. Aggiorna `cervello/DIARIO.md` e `cervello/LISTA-MAIN-PROPRIETARIO.md` con quello che trovi e
   fai — è la regola del progetto, non va saltata.

## Altri problemi aperti, minori (non urgenti, vedi la lista main per i dettagli)

- `REGISTRO_TRADE_LIVE.json` non segna mai `INVIATO`/`ticket` nonostante ordini veri vengano
  eseguiti (es. ticket `153004228467`/`153004228499`, XAUUSD, strategia `sweep_liquidita`,
  10:24:58 UTC del 3 dicembre) — il tracciamento delle decisioni sembra disallineato
  dall'esecuzione reale. Non ancora indagato.
- `mercato_chiuso_orari_veri.test.mjs` non è deterministico fra le 23:00 e le 00:00 UTC.
- Voce 60 della lista: migrare `valid_bos_pullback` e `no_wick_retest` nel motore in sottofondo.

## Nota sul conto

Il conto usato è MetaQuotes-Demo (login 10013846026) — un conto demo, mai toccare conti reali.
Le credenziali vivono solo in RAM o cifrate DPAPI su disco, mai nei log né nel repository.
