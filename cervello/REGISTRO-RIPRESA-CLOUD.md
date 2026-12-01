# REGISTRO DI RIPRESA PER CLOUD — Forex Backtest LAB (1 dicembre 2026)

Questo file è il **punto della situazione completo** da passare a un'altra intelligenza (Cloud).
Contiene: il prompt da incollare, lo stato del progetto, ciò che ogni subagente ha fatto in questa
sessione, i file da tenere sotto mano e il lavoro rimasto.

**Regola del proprietario (non negoziabile):** tutto ciò che viene detto in chat deve finire nei
file condivisi. Questo file è uno di quelli.

---

## 1. IL PROMPT DA INCOLLARE A CLOUD (copia da qui in giù)

```
Sei l'agente Cloud che riprende Forex Backtest LAB. Rispondi SEMPRE in italiano.

REPO: C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB (branch main, remote origin
https://github.com/Pietro-Santini/Forex-Backtest.LAB.git).

PRIMA DI TOCCARE QUALSIASI COSA leggi, nell'ordine:
1. cervello/REGOLE.md (le regole non negoziabili: §12 una posizione per strategia+asset con
   scaletta TP e dedup tempo assoluto; §13 liberta' creativa SOLO sul demo; §14 chiusura
   automatica SOLO demo e SOLO in profitto; "MAI AGGIORNARE L'APPLICAZIONE IN USO": niente
   POST /aggiorna-app, niente installer, niente riavvio del ponte - il lavoro finisce col
   git push, e l'app la aggiorna il proprietario premendo lui il pulsante).
2. cervello/RicHIESTE-SESSIONE-30-NOVEMBRE.md — il registro delle richieste del proprietario
   con 65 voci (R01-R65) e stato verificabile: è la verita' su cosa è chiesto e cosa è fatto.
3. cervello/REGISTRO-RIPRESA-CLOUD.md — questo file (stato, agenti, file, lavoro rimasto).
4. cervello/DIARIO.md (in testa: la voce del 1 dicembre 2026, tardo).
5. cervello/SQUADRA/STATO-LAVORI.json — 60 schede macchina-leg-gibili.

OBIETTIVO PRIMARIO H24 (dichiarato dal proprietario, in esecuzione continua):
«perfezionare e istruire meglio il programma a leggere meglio il grafico, seguendo le lezioni
imparate dalla pagina Instagram ICT; l'analista deve prendere in considerazione TUTTI i time
frame e le nozioni/strutture/schemi imparati nei post e riprodurli nel live; analisi tecnica non
solo delle strategie ma sottolineare/evidenziare/disegnare zone chiave e indicare opportunita' di
mercato in tempo reale; valutare le candele nel passato di minuti/ore/giorni, non solo poche
candele a ritroso; concetti IFVG, Order Block, Liquidity Sweep, AMD e tutti gli altri; aiutarsi
in background degli indicatori gia' esistenti; apprendere e applicare i concetti e fare machine
learning; nelle opportunita' live deve risultare tutto questo oltre quello che fa gia'.»

DAI UNA PRIORITA' ASSOLUTA a: (a) il collegamento MT5 che non deve MAI interrompersi (ponte
:8000 e feed :8001 vivi, dati freschi); (b) scrivere tutto sui file di passaggio ad ogni modifica;
(c) zero ordini reali, solo demo, zero POST verso l'account.

METODO: misura prima di correggere (riproduci il difetto, trova la causa con numeri, poi cura).
Ogni cura ha il suo test che misura il COMPORTAMENTO (non stringhe nel sorgente). Pubblica solo
con `bash laboratorio/collauda.sh` verde, alzando CACHE_NAME/FBL_VERSIONE insieme; verifica
`origin/main` e il run GitHub.

LAVORO RIMASTO (dettagli nella sezione 5 di questo file):
1. Gli agenti H24 hanno consegnato 3 fronti su 4 (apprendimento 23/23 prove, collegamento live
   37/37, prompt); il motore analista_ict.py (fronte 1) NON e' stato completato: e' il primo
   pezzo da finire.
2. Errori misurati sui deal veri: 65/65 posizioni senza attribuzione strategia; 2 trade valgono
   il 46,9% della perdita; RR e stop con valori assurdi. Le 5 regole di perfezionamento sono
   PROPOSTE (non applicate): applicarle e' decisione del proprietario, con le sue prove.
3. 10 comportamenti chiave senza banca (rapporto COPERTURA-TEST-E-VERIFICHE.md) e 3 difetti
   trovati con la banca gia' scritta.
4. Perfezionare entry/TP/SL in autonomia (richiesto esplicitamente, oggi non esiste).
5. Ripresa della squadra multi-agente su: analisi del grafico, migliorare strategie/indicatori,
   entrate, stop loss, take profit.
```

---

## 2. STATO DEL PROGETTO

- **Versione pubblicata su `origin/main`:** 2.2.147 (commit `2ef7759`), collaudo GitHub verde.
- **In working tree, da pubblicare (collaudo completo in corso):** versione **2.2.148** con le
  cure di oggi (fuoco dell'analisi sul grafico, parametro ML manuale rimosso, monitor curato,
  custode dei processi). `app.html`/`sw.js`/`installer.iss` gia' allineati a 2.2.148.
- **App del proprietario:** aggiornata alla 2.2.147 e funzionante; `/health` risponde con
  `mt5_connesso: true`, `mt5_ripristinato: true`.
- **Ponte (8000):** vivo. **Feed (8001):** vivo. **Monitor opportunita':** riavviato, 0 errori.
- **Custode processi:** attivo (controlla ogni 60 s monitor + esecutore + servizi; non riavvia
  mai l'app senza autorizzazione esplicita del proprietario nella configurazione).
- **Conto:** demo `10013846026@MetaQuotes-Demo`, nessuna posizione aperta al momento del passaggio.

## 3. COSA HANNO FATTO GLI AGENTI IN QUESTA SESSIONE (1 dicembre 2026)

| Fronte | Cosa ha fatto | File | Prove |
|---|---|---|---|
| Banchi bot | Corretti i test 6 sul POST ammesso solo verso `/impostazioni-bot` | `laboratorio/app/bot_impostazioni_sessione.test.mjs`, `bot_sessioni_master.test.mjs` | 13/13 |
| Grafico live | Banco allineato al riquadro non piu' dipinto sul canvas e ai disegni che restano | `laboratorio/app/grafico_live_confronto.test.mjs` | 14/14 |
| Ponte/EA | Causa misurata dell'etichetta "EA": MT5 classifica EXPERT qualunque ordine passato dall'API del ponte, aperto o chiuso. Cura: registro ordini del ponte con motivo, `/order/close` accetta `motivo`, motore lo passa | `installer_build/build/bridge.py`, `controllo_posizioni_live.py` | ponte 458/458, EA 10/10 |
| Bug ponte | Trovato e corretto `math` non importato (`NameError` in `_offset_server_cache`) — era la causa della caduta del ponte dopo ~10 minuti | `installer_build/build/bridge.py` | 458/458 |
| Livelli aperture | Soglie minime nella porta unica: stop e target a ≥ max(3 spread, 10 pip) anche dall'entrata, RR nominale ≥ 1,5, rifiuti motivati | `app.html` | `livelli_aperture_sicuri.test.mjs` 6/6 |
| Monitor dati | Scrittura atomica che non muore su file occupato + riavvio; dato fresco di nuovo | `monitor_live_opportunita.py` | 5/5 |
| Custode | Nuovo: tiene vivi i processi essenziali, adotta quelli vivi, riavvia morti/bloccati, controlla servizi | `custode_processi.py` | 10/10 |
| H24 apprendimento | Misure oneste per concetto ICT, proposta mai applicata da sola; difetto misurato: attribuzione mai scritta (file dati fermo) | `apprendimento_ict.py` | 23/23 |
| H24 collegamento live | Voci dell'analista nel formato esatto del monitor (23 campi + 3 additivi), soglie rilette dal generatore | `ponte_analista_opportunita.py` | 37/37 |
| H24 prompt | 4 prompt pronti all'uso + blocco regole non negoziabili | `risultati/PROMPT-ANALISI-MIGLIORATI.md` | — |
| Strategie | 130 voci esaminate, 29 campioni insufficienti, 5 migliorie prioritarie con prove numeriche | `risultati/MIGLIORAMENTI-STRATEGIE.md` | — |
| Errori e livelli | 16 errori ricorrenti misurati, distribuzioni in pip, 5 regole PROPOSTE (non applicate) | `risultati/ERRORI-E-AUTONOMIA-LIVELLI.md` | — |
| Verifiche/test | Rapporto sulla copertura: 15 comportamenti senza banca (5 chiusi con 35 prove nuove), 34 prove che misurano stringhe, 3 difetti trovati con banca | `laboratorio/risultati/COPERTURA-TEST-E-VERIFICHE.md`, 5 nuovi file di test | 35 nuove tutte verdi |
| Fuoco analisi | Il pannello «Dettagli analisi» seleziona: a grafico solo l'analisi scelta, le altre restano attive in background | `app.html`, `fuoco_analisi_grafico.test.mjs` | 4/4 + 61/61 vicini |
| ML manuale | Rimosso il parametro «scelta manuale» (resta l'ML automatico, pannello in sola lettura) | `app.html`, banchi bot | 13/13 |

## 4. FILE DA TENERE SOTTO MANO

- `cervello/RicHIESTE-SESSIONE-30-NOVEMBRE.md` — registro delle richieste (65 voci) **e** stato.
- `cervello/REGOLE.md` — §12/§13/§14, "MAI AGGIORNARE L'APPLICAZIONE IN USO", regole sui dati.
- `cervello/DIARIO.md` — la cronologia delle versioni e delle decisioni (voce del 1/12 in testa).
- `cervello/BUG.md` — difetti misurati con causa e cura (voce ponte morto: `math`).
- `cervello/SQUADRA/STATO-LAVORI.json` e `SCHEDE-LAVORO.md` — stato macchina-leggibile.
- `cervello/CONSEGNA-OPENCODE-19-NOVEMBRE.md` — la consegna aggiornata in fondo.
- `laboratorio/collauda.sh` — il collaudo completo (deve essere verde per pubblicare).
- `laboratorio/ricerca_strategie/` — motori: `controllo_posizioni_live.py`, `analista_live_aperture.py`,
  `monitor_live_opportunita.py` (+ test), `custode_processi.py` (+ test), `apprendimento_ict.py`,
  `ponte_analista_opportunita.py`, `ml_post_trade.py`.
- `laboratorio/ricerca_strategie/risultati/` — i dati e i rapporti:
  `MIGLIORAMENTI-STRATEGIE.md`, `ERRORI-E-AUTONOMIA-LIVELLI.md`, `PROMPT-ANALISI-MIGLIORATI.md`,
  `COPERTURA-TEST-E-VERIFICHE.md` (in `laboratorio/risultati/`), `APPRENDIMENTO_ICT.json`,
  `OPPORTUNITA_LIVE.json` (dato fresco, 500 voci, 384 marcate "livelli non sufficienti").
- `installer_build/build/bridge.py` — il ponte (ordini, MT5, impostazioni-bot, motivo chiusura).
- `app.html` — l'app (6,4 MB, un solo blocco script per sezione; dopo ogni modifica:
  `node laboratorio/strumenti/sintassi_app.mjs` → 0 errori).

## 5. LAVORO RIMASTO (in ordine di priorita' — AGGIORNATO 1 dicembre 2026, notte, sessione
   Claude Cloud. Dettaglio completo di tutto quanto segue: leggere `cervello/DIARIO.md`,
   le voci in testa datate 1 dicembre — lì c'è il perche' e il come di ogni riga qui sotto.)

0. **FATTO in questa sessione** (commit `42c0939`→`b4b909b`, tutti su `origin/main`, collaudo
   verde a ogni passo):
   - Pubblicata 2.2.148.
   - Custode: riavvio reale (non solo loggato) per esecutore ordini e controllo posizioni se
     si bloccano da vivi (soglia di freschezza sul loro log), MAI per ponte/app (resta
     "MAI riavviare da solo" — vedi REGOLE.md e ARCHITETTURA-AUTOMAZIONE.md).
   - `controllo_posizioni_live.py` (invalidazione struttura, chiusura SOLO in profitto)
     esisteva ma non girava mai in ciclo: ora collegato con `controllo_posizioni_loop.py`.
   - Impostazioni bot: `fblBotCaricaDalPonte()` girava solo aprendo la tab "bot" — ora si
     legge dal ponte anche all'avvio dell'app (non torna piu' ai default dopo un
     aggiornamento che svuota il localStorage).
   - Tetto giornaliero a 0 = nessun tetto (prima bloccava tutto a 0).
   - Le impostazioni del pannello (tetto per asset, tetto giornaliero, RR minimo, rischio %)
     ora arrivano davvero al motore Python che apre gli ordini (`esecutore_demo_loop.py`
     legge `GET /impostazioni-bot`); il toggle "master" resta volutamente NON collegato
     (governa l'apertura automatica in-browser, un meccanismo diverso, da decidere con piu'
     cautela).
   - **Mai posizioni opposte sullo stesso asset** (MISURATO dal vivo: BUY+SELL insieme su
     XAUUSD): `esecutore_demo_live.py` ora blocca l'apertura se esiste gia' una posizione
     opposta sullo stesso simbolo.
   - **Motore ICT (`analista_ict.py`)**: CHoCH era uno stub vuoto mai richiamato — ora
     implementato e collegato. Due bug gravi trovati e corretti: mancava `import median`
     (la pipeline crashava sempre su dati reali), e `fetch` non veniva passato a
     `carica_serie()` (i test con dati finti colpivano la rete vera). Dato ora un ciclo H24
     (`analista_ict_loop.py`, voce nel custode) che scrive `risultati/ANALISI_ICT_LIVE.json`.
   - 6 test file nuovi in `laboratorio/ricerca_strategie/`, tutti collegati a
     `laboratorio/collauda.sh` (che PRIMA non eseguiva MAI nessun test Python di quella
     cartella — scoperta importante, ora corretta per i file che contano).
   - Esplorato (3 agenti, sola lettura): esiste GIA' un terzo motore ICT in-browser dentro
     `app.html` (`fblAnalistaCalcola`/`fblAnalistaDisegna`, righe ~27926-28220) che disegna
     gia' FVG/BOS/CHoCH/OB/tunnel/zone con un canale persistente (`fblDisegniPersistenti`)
     pensato apposta per essere alimentato da un motore esterno. Heatmap/footprint/profilo
     volumetrico/Fibonacci vivono TUTTI solo in `app.html`, nessuno scrive su disco, nessuno
     leggibile da Python oggi.

1. **FATTO (1/12 sera, commit `51ea7fa`, pubblicato 2.2.149)**: `app.html` legge
   `ANALISI_ICT_LIVE.json` via `GET /live/analisi-ict` (nuova rotta nel ponte) e lo
   traduce nel formato che `fblAnalistaDisegna` gia' sa disegnare, SENZA toccare il
   rendering. Resta aperta la decisione se il motore in-browser (single-TF) resta
   fallback permanente o viene sostituito dal feed Python: per ora resta fallback (scelta
   presa, non ancora discussa col proprietario se vada cambiata). Resta anche da far
   girare `analista_ict_loop.py` sul PC del proprietario perche' il file esista davvero.
0bis. **FATTO (1/12 sera, dopo una nuova segnalazione "ad alta priorità" del proprietario)**:
   - Il ponte che "si spegne e non risponde nemmeno al tentativo di ricollegarsi a MT5":
     verificato che la causa già misurata l'11 novembre (doppia attesa di 20s, avviatore
     onefile che si uccideva da solo, doppio avvio del servizio dati) era già corretta dalla
     **versione 2.2.30** — `cervello/BUG.md` era rimasto erroneamente a "APERTO", corretto.
     **Trovata una causa NUOVA e reale**: `custode_processi.py` aveva solo un LOG quando il
     ponte non risponde, nessun riavvio vero — ora `riavvia_app_exe()` cerca
     `ForexBacktestLAB.exe` nei percorsi del Setup e lo rilancia davvero, ma resta SPENTO
     finché il proprietario non scrive `"autorizza_riavvio_app": true` a mano in
     `custode_processi.json` (sua scelta esplicita, non automatica).
   - Le impostazioni del bot che si resettano ai default: **causa trovata e corretta**.
     `_IMPOSTAZIONI_BOT_FILE` nel ponte usava un percorso calcolato da `__file__`, che
     sull'eseguibile installato (.exe PyInstaller onefile) punta dentro `sys._MEIPASS`, una
     cartella NUOVA a ogni avvio: il file salvato spariva al riavvio successivo, da cui il
     reset ai default. Corretto con `_cartella_dati_bot()` (accanto all'exe, o
     `%LOCALAPPDATA%`), stesso schema già usato per gli aggiornamenti dell'app. **Serve un
     Setup nuovo** perché questa cura arrivi (è dentro `ForexBacktestLAB.exe`, non in
     `app.html`).
   - **ANCORA DA FARE**: aprire posizioni anche dalle analisi mostrate nel pannello "Confronto
     opportunità" (oggi dichiarato sola lettura by design, "nessun ordine inviato da questo
     pannello" — richiede una decisione di design, non una semplice riga).

2. **Gestione della posizione DOPO l'apertura** (richiesta esplicita, 1/12 tardissimo):
   seguire l'andamento live e valutare chiusura anticipata sia in perdita (prima dello SL,
   se la direzione e' chiaramente sbagliata) sia in profitto (prima del target) — oggi
   `controllo_posizioni_live.py` guarda solo l'invalidazione struttura per chiudere in
   profitto; manca il caso "sta andando nel verso sbagliato, chiudo prima".
   - **FATTO (1/12 notte inoltrata)**: chiusura anticipata prima del cambio sessione
     (Sydney/Tokyo/Londra/NewYork), analisi vera su profitto e distanza dal target. Vedi
     `cervello/DIARIO.md` in testa. Resta aperto il caso simmetrico "sta andando nel verso
     sbagliato, chiudo prima" (chiusura anticipata in PERDITA quando la direzione e'
     chiaramente sbagliata, non solo per invalidazione struttura) — non ancora costruito.
   - **AGGIUNTA richiesta dal proprietario (1/12, sera)**: quando ci sono PIÙ posizioni
     aperte sullo stesso asset (es. piu' SELL su XAUUSD) e la struttura cambia prima del
     target, usare un'OPERAZIONE A BLOCCO per chiuderle tutte insieme invece che una per
     una. Oggi il ponte ha solo `/order/market/batch` (apertura a blocco) e `/order/close`
     (chiusura singola): serve un equivalente di chiusura a blocco (es. `/order/close/batch`
     o un ciclo lato motore su `/order/close` per ogni ticket dello stesso asset/direzione)
     prima che `controllo_posizioni_live.py` possa chiudere N posizioni insieme. La logica
     di quando farlo resta quella dei punti di struttura/liquidita' (BOS/CHoCH, invalidazione,
     sweep) che l'analista già calcola: BE -> stop profit, chiusura anticipata, o chiusura a
     blocco sono tutte decisioni che si basano sugli stessi segnali, non un motore separato.
3. **No overtrading**: anche con un tetto alto per asset, restare coerenti con un numero
   sensato di posizioni aperte contemporaneamente — regola/soglia ancora da definire.
4. **Test orientati alle prop firm (conti funded)**: regole di drawdown/verifica interne per
   capire se una strategia tiene anche per conti in gestione, non solo demo libero. Il
   proprietario dice di averlo "specificato in passato" — cercare in `cervello/` prima di
   iniziare, potrebbe gia' esistere una nota.
5. **"Dato non disponibile" troppo frequente** nei pannelli Decisioni Live / Visualizza
   Opportunita' Grafico / popup: misurare quali campi mancano e perche', non assumere.
6. **(segnalato come NON urgente)** TP/SL sballati al cambio asset sul grafico (screenshot
   USD/JPY, +18.140€/+96.383€ assurdi mentre la lista posizioni a sinistra e' coerente):
   sospetto da misurare, pip_size/valore_unita_euro non ricalcolati al cambio asset.
7. **Attribuzione strategia su ogni posizione** (vecchio difetto, 65/65 senza attribuzione):
   senza questa, nessuna metrica per setup e nessun apprendimento possibile.
8. **Riorganizzazione di `laboratorio/ricerca_strategie`**: ~150 script `agenteN_*.py` senza
   struttura, richiesta esplicita del proprietario, rimandata apposta (troppo grande/
   rischiosa per farla di corsa) — merita una sessione dedicata con verifica di ogni
   riferimento prima di spostare o cancellare qualunque file.
9. **Collegare heatmap/footprint/profilo volumetrico a Python** (se richiesto): oggi nessuno
   dei tre scrive su disco; andrebbe costruito un export dedicato, non piccolo.
10. **Perfezionare entry/TP/SL in autonomia**, **10 comportamenti senza banca**, **squadra
    multi-agente**, **sicurezza chiavi API sullo specchio Desktop**: voci piu' vecchie, mai
    chiuse, vedi sezioni sopra di questo stesso file.

## 6. REGOLE NON NEGOZIABILI (da ripetere a ogni agente)

- Rispondere e scrivere SEMPRE in italiano.
- Solo demo: mai soldi veri, mai prelievi, mai chiudere posizioni senza ordine esplicito del
  proprietario; zero ordini reali e zero POST verso l'account.
- Nessun identificativo di modello in commit/codice/pagine; nessuna chiave API nel repository.
- Misurare prima di correggere; ogni cura ha un test che misura il comportamento.
- Scrivere tutto sui file condivisi ad ogni modifica (il proprietario lo ha chiesto a gran voce).
- `bash laboratorio/collauda.sh` verde prima di pubblicare; conta quello di GitHub.
- Mai aggiornare l'app in uso: il pulsante «Aggiorna» lo preme il proprietario.
- Un file = un padrone: nessun lavoro in parallelo sullo stesso file.
```