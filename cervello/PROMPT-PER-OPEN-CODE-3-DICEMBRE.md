# Prompt da incollare in Open Code — Forex Backtest LAB, 3 dicembre 2026 (aggiornato in serata)

Incolla tutto questo messaggio come primo messaggio della sessione.

---

Lavori sul repository **Forex Backtest LAB**, un'app di trading automatico su MetaTrader5 che
gira H24 su un conto demo. Il file guida del progetto è `CLAUDE.md`, nella radice: leggilo per
primo. Contiene le regole di pubblicazione, il collaudo obbligatorio, la lingua (italiano) e lo
stile dei commit. La memoria del progetto è in `cervello/`. Leggi `cervello/LEGGIMI.md`,
`cervello/REGOLE.md` e soprattutto `cervello/LISTA-MAIN-PROPRIETARIO.md`, che è la lista di
lavoro ufficiale. Il punto **0-quater**, in cima al Capitolo 1, è il problema descritto qui
sotto. Leggi anche `cervello/DIARIO.md` dalle voci del 3 dicembre 2026 in poi.

## 1. Il problema: l'app si pianta all'apertura e nel collegamento a MT5

Sintomi riportati più volte dal proprietario:
- il launcher (`desktop/desktop_shell.py`) resta fermo su "Sto avviando Forex Backtest LAB...";
- il login resta su "connessione bridge MT5 in corso";
- il terminale MT5 viene in primo piano e lampeggiano finestre ogni 1-3 minuti;
- il custode (`laboratorio/ricerca_strategie/custode_processi.py`) riavvia il ponte ogni 2
  minuti.

### La causa vera, MISURATA il 3 dicembre 2026 sera (non supposta)

Sonda a due thread: un thread batte ogni 50 ms, l'altro chiama MetaTrader5. Lo script è facile
da riscrivere: `threading.Thread` che appende `time.perf_counter()` a una lista, poi si contano
i battiti caduti durante ogni chiamata.

| Chiamata (processo nuovo) | Durata | Battiti dell'altro thread |
|---|---|---|
| `mt5.initialize()` | **58-97 s** (misurate 58, 71, 75, 97) | **0** su ~1500 attesi |
| `account_info`, `positions_get`, `history_deals_get` 30 giorni, `copy_rates` 5000 M1 | 0.00 s | — |
| un nuovo `initialize()` nello stesso processo, dopo il primo | 0.00 s | — |

Cosa ne segue:
1. **Il primo `initialize()` di ogni processo tiene il GIL.** L'intero processo Python resta
   congelato per 1-1,5 minuti: nessun thread gira, nemmeno il ciclo eventi di uvicorn. Per
   questo, durante quel minuto, anche una rotta inesistente (404) non rispondeva.
2. **Il parametro `timeout` viene ignorato**: con `timeout=5000` è durato 58 s. Anche
   `path=` esplicito non cambia niente.
3. **Il terminale non è carico**: 0,47 s di CPU in 5 s, 233 MB, finestra normale. È la **build
   6368 del 2 dicembre 2026**, aggiornata da sola il giorno in cui sono cominciati i guai. La
   libreria Python `MetaTrader5 5.0.6231` è già l'ultima su PyPI: non c'è un aggiornamento che
   risolva.
4. **Solo i tre servizi dell'app caricano la DLL** (`ForexBacktestLAB.exe`, `Mt5FeedServer.exe`,
   `Mt5OrderWorker.exe`). I processi del bot in sottofondo non parlano con MT5 direttamente.

### Perché il blocco diventava infinito

Ogni processo nuovo ripaga da capo il suo minuto e mezzo, e tre pezzi del sistema creavano
processi nuovi proprio mentre i vecchi stavano finendo di collegarsi:
- **il custode** riavviava il ponte al PRIMO `/health` fallito (timeout 8 s);
- **il launcher** aspettava 60 s, poi lanciava un SECONDO `ForexBacktestLAB.exe` (la porta era
  aperta ma muta);
- **il ponte** riavviava il worker ordini per ogni ordine arrivato durante il suo collegamento:
  timeout di 8 s, "esito ignoto", riavvio, e il worker non diventava mai pronto.

### Le cure già fatte, in ordine (non rifarle)

- **2.2.175** (`f23c1b0`, `917b6e8`): tetto su `initialize`/`login` e tetto su chi aspetta il
  ripristino. Inutili da sole, perché il GIL è tenuto dalla DLL.
- **2.2.176** (`925b62b`): tetto di 8 s sull'attesa del lock MT5 (`_Mt5LockingProxy` nel ponte,
  `_mt5_call` nel feed), poi eccezione `Mt5Occupato` / 503. `/health` di ponte, feed e worker è
  `async` con un esecutore proprio e un tetto. Con MT5 occupato, `/connect` risponde 503 senza
  fare `shutdown()`. Test: `laboratorio/ponte/test_ponte_non_si_incastra.py`. Era necessaria (il
  pool di thread non si satura più), ma **non bastava**: installata e provata dal vivo, i tre
  servizi restavano muti per il congelamento da GIL.
- **2.2.177** (questa sera; collaudo completo in corso, al momento di scrivere non ancora
  pubblicata: **controlla `origin/main`**):
  1. custode: porta in ascolto ma muta vuol dire processo vivo e occupato, quindi riavvio solo
     dopo **6 controlli di fila**. Porta chiusa vuol dire processo morto: riavvio dopo 2. Il
     contatore riparte da 0 dopo ogni riavvio (`porta_in_ascolto`, `fallimenti_necessari`,
     campo `fallimenti_di_fila` in `custode_processi.py`);
  2. launcher: con la porta 8000 già in ascolto non lancia un secondo ponte. Aspetta fino a
     `ATTESA_PONTE_S = 240` s, con il messaggio "si sta collegando a MetaTrader 5, un paio di
     minuti";
  3. ponte, feed e worker si collegano a MT5 **subito all'avvio**, in parallelo, 2 s dopo aver
     aperto la porta (`_preriscalda_mt5` nel ponte, `_preriscalda` nel `__main__` di feed e
     worker). Così il minuto e mezzo si paga una volta sola, dietro "Sto avviando";
  4. prima di ogni ordine il ponte chiede `GET /pronto` al worker (rotta nuova, non tocca MT5).
     Se il worker non è pronto non invia nulla, non lo riavvia e risponde con un messaggio
     chiaro (`_worker_pronto` in `bridge.py`);
  5. test nuovi in `laboratorio/ponte/test_worker_ordini_separato.py` e
     `laboratorio/ricerca_strategie/custode_processi_test.py`; aggiornato
     `test_riapertura_senza_inchiodare.py`. 932 test di ponte e custode verdi.

## 2. Cosa fare adesso sul problema (in ordine)

1. **Verifica se la 2.2.177 è online**: `git show origin/main:sw.js | grep CACHE_NAME`. Se il
   collaudo era rosso o non è stata pubblicata, parti da lì: `bash laboratorio/collauda.sh`,
   poi leggi l'ULTIMA riga `Falliti:` in `laboratorio/risultati/ultimo.md`.
2. **Prova dal vivo dopo l'installazione** (il proprietario installa da solo, oppure lo chiede
   esplicitamente). Va misurato tutto, non osservato a occhio:
   - tempo da apertura del launcher a finestra vera, che deve stare sotto i 240 s e
     arrivare una volta sola;
   - `curl -m 5 http://127.0.0.1:{8000,8001,8002}/health` dopo l'avvio: tutti 200;
   - `custode_processi.log`: nessun "RIAVVIO APP" nei primi 10 minuti, solo "rimandato";
   - conto demo collegato e `/positions` che risponde in meno di 1 s.

   ATTENZIONE: il custode gira dal repository con `C:\Python314\python.exe` e carica il codice
   all'avvio. Dopo il `git pull` va fermato e lasciato ripartire, altrimenti usa ancora la
   regola vecchia.
3. **Se resta lento o fragile, la semplificazione più solida (direzione B)**: un solo processo
   paga il collegamento. Oggi lo pagano in tre. Il congelamento da GIL rende inutile qualunque
   tetto Python: l'unico modo per avere un server HTTP che non si congela mai è che le chiamate
   a MetaTrader5 vivano in un **processo diverso** da quello che serve le richieste. Due strade:
   - il ponte delega tutte le chiamate `mt5.*` a un processo figlio. `_Mt5LockingProxy` è già il
     punto unico in cui passano tutte: va verificato che gli oggetti restituiti (`TradePosition`,
     `AccountInfo`, array numpy) si possano serializzare;
   - oppure accettare il congelamento all'avvio, com'è nella 2.2.177, e garantire che nessuno
     crei processi nuovi senza motivo.

   Prima di cambiare l'architettura leggi il commento in testa a
   `installer_build/build/mt5_feed_server.py`: la separazione dei processi è deliberata.
4. **Da non fare** (già escluso):
   - `py-spy` è stato rifiutato dal sistema di sicurezza;
   - non cercare un aggiornamento di MetaTrader5 su PyPI (6231 è l'ultima);
   - non aggiungere altri timeout Python attorno a `initialize()`: non possono funzionare con il
     GIL tenuto;
   - non chiudere il terminale MT5 del proprietario.
5. Regole di sempre (`CLAUDE.md`):
   - alza insieme `FBL_VERSIONE` (`app.html`), `CACHE_NAME` (`sw.js`) e `MyAppVersion`
     (`installer_build/installer.iss`), dopo aver controllato il numero su `origin/main`;
   - collaudo completo verde prima di pubblicare;
   - ogni bug ha il suo test;
   - alla fine aggiorna `cervello/DIARIO.md` e `cervello/LISTA-MAIN-PROPRIETARIO.md`.

## 3. Lavori restanti della lista main (dopo il punto 0-quater)

Leggi `cervello/LISTA-MAIN-PROPRIETARIO.md` per l'elenco completo e lo stato di ogni voce. Le
voci aperte note oggi:
- **Tracciamento degli invii**: `REGISTRO_TRADE_LIVE.json` non segna mai `INVIATO` né `ticket`,
  anche se ordini veri vengono eseguiti. Esempio: ticket `153004228467` e `153004228499`,
  XAUUSD SELL 0.03, strategia `sweep_liquidita`, confidenza 95/100, 10:24:58 UTC del 3 dicembre.
  La catena è monitor_live_opportunita, poi decisore, poi esecutore. Il registro delle decisioni
  non è allineato all'esecuzione reale. Non ancora indagato.
- **`mercato_chiuso_orari_veri.test.mjs`** non è deterministico fra le 23:00 e le 00:00 UTC.
- **Voce 60**: migrare `valid_bos_pullback` e `no_wick_retest` nel motore in sottofondo.
- **Sala segnali**: "setup 0 su 0".
- **Autonomia 24/7**: le operazioni girano solo a pagina aperta (vedi il diario sulla migrazione
  cloud).

## Nota sul conto

Il conto usato è MetaQuotes-Demo (login 10013846026): un conto demo, mai toccare conti reali. Le
credenziali vivono solo in RAM o cifrate con DPAPI su disco, mai nei log né nel repository.
