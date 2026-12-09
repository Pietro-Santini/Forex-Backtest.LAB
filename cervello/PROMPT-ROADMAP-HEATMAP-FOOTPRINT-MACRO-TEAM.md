# Prompt operativo (da incollare a un agente AI) — Roadmap grande: analisi post-trade, miglioramento bot/analista/strategie, footprint/heatmap/volumi, macro, squadre agenti, due regimi (libero vs prop firm)

> Scopo di questo documento: essere il “prompt di partenza” completo e dettagliato per affrontare, in modo ordinato e sicuro, la roadmap descritta dal proprietario l’8 dicembre 2026. Non sostituisce le regole del repo: **prima di ogni lavoro** leggere `cervello/PASSAGGIO-OPENCODE.md`, `cervello/REGOLE.md`, `cervello/LEZIONI.md`, `cervello/LISTA-MAIN-PROPRIETARIO.md`, `cervello/DIARIO.md` e i file di handoff rilevanti.

---

## 0) Contesto e verità operative (vincoli non negoziabili)

- **Repo vero**: `C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB`. La cartella `Desktop\trading\backtest app\applicazione` è solo specchio di `app.html`: **non si lavora lì** per sviluppare; aggiornamenti specchio solo quando previsto dal flusso documentato.
- **Lingua**: sempre **italiano** in chat, commenti, commit message, documenti in `cervello/` e report.
- **Sicurezza e riservatezza**: nessun identificativo di modello in commit/codice/pagine; nessuna chiave API nel repo/cloud/chat; soldi reali mai (solo **demo/simulato**). **Mai aggiornare/avviare/riavviare l’applicazione in uso** né il ponte in uso: l’agente termina con eventuale `git push` solo se richiesto e **l’utente aggiorna l’app premendo il pulsante** quando vuole. Nessun `POST /aggiorna-app`, nessun download forzato di `app.html`/`sw.js` nell’installazione dell’utente, nessun avvio installer/programma, nessun riavvio ponte.
- **Operazioni distruttive** (`git reset --hard`, `git push --force`, `rm -rf`, riscrittura storia): **mai** senza esplicita conferma del proprietario.
- **Metodo obbligatorio**: **MISURA → FIX → TEST → LISTA**. Ogni correzione ha **test comportamentali** (non “grep sul sorgente”). Se esistono due collaudi, conta **quello di GitHub**. Colloqui/collaudi: usare `C:\Program Files\Git\bin\bash.exe` e `bash laboratorio/collauda.sh` quando applicabile; prima di push su `main` serve conferma esplicita e collaudo locale verde come da regole.
- **Subagenti**: usare sempre subagenti per punti/temi precisi, coordinare risultati, aggiornare `LISTA-MAIN-PROPRIETARIO.md` e `DIARIO.md` dopo ogni passo verificato (con data, misura, causa, cura, test, riferimenti file/commit se rilevanti).
- **Versione/app (se in futuro si tocca UI/app)**: ogni modifica a `app.html` richiede coerentemente `sw.js` con nuovo `CACHE_NAME` (schema `forex-backtest-lab-v2.0.x`) e pubblicazione concordata; non anticipare alzate di versione se non fai quella release.
- **Memoria progetto**: `cervello/` è la fonte di verità operativa. Non inventare: se una cosa non è misurata, scriverlo come ipotesi.

---

## 1) Richiesta del proprietario (riassunto fedele degli obiettivi da raggiungere nel tempo)

Il proprietario vuole (elenco completo da trattare come backlog/roadmap, da scomporre in fasi):

1. **Riguardare e analizzare a fondo** esiti delle operazioni: **aperture/chiusure, take profit, stop loss, stop profit, break-even**, per capire cosa funziona e cosa no (analisi dettagliata, ripetibile).
2. **Migliorare il sistema di aperture** e il **sistema di analisi di mercato in live**.
3. **Backtest su dati passati basati su operazioni svolte e apprese** e su **concetti appresi** (non solo parametri a caso).
4. **Migliorare l’analista live** con relativi dati (qualità input, stato, tracciabilità, spiegabilità minima utile).
5. **Perfezionare il timing delle posizioni** (quando entrare/meglio entrare, non solo se entrare).
6. **Riconoscere sessioni e momenti di momentum migliori** della **giornata** e della **settimana** (sessioni, finestre, contesto).
7. **Analizzare macroeconomia giornaliera e settimanale** (integrazione informativa e regole di utilizzo, senza allucinazioni: fonti/chiarezza su cosa è disponibile).
8. **Analizzare concentrazioni di volumi** (profilo/contesto volumetrico dove i dati lo permettono).
9. **Saper utilizzare il footprint in autonomia e autoapprendimento** nel merito dei concetti di footprint; usarlo per decisioni informate (con limiti dati chiari).
10. **Prendere decisioni in tempo reale** (o quasi) che il sistema ritiene migliori, con regole trasparenti: **valutare se aprire o non aprire** segnali in base a **situazione di mercato, struttura, direzione**, confrontando **bias e tutti gli indicatori rilevanti** in merito.
11. **Confrontare e utilizzare combo su più timeframe** (“combo su più time frame”), analizzando **imbalance di mercato**, **not volume** tramite **profili volumetrici** (come sopra, dati permettendo).
12. **Basarsi anche sulle notizie da Forex Factory** (o equivalente indicato dal progetto): **quando è meglio intervenire** e **come sfruttare a vantaggio le notizie in tempo reale** (con gestione rischio/news-safe esplicita).
13. **Sapersi piazzare a mercato su livelli specifici** e poter **piazzare in tempo reale ordini limite (pendenti)** **solo se struttura validata**; **togliere in autonomia ordini pendenti** quando mercato/struttura non rispettano regole (con guardrail di sicurezza).
14. **Utilizzare tutti gli strumenti/indicatori disponibili (nessuno escluso in linea di principio)** per analisi e conferme, in modo coerente e documentato (evitare caos: gerarchie, pesi, conflitti).
15. **Trovare poche strategie di mercato e analisi**, costruendo anche in autonomia **indicatori da utilizzare sul grafico** basandosi su conoscenze/studio grafici live e storico (con validazione: test, no overfitting nascosto, documentazione).
16. **Autoapprendimento continuo** delle posizioni decise/confrontate (feedback loop: esiti → regole/pesi → verifica).
17. **Evitare aperture con stop/take troppo vicini senza logica/strategia** (es. SL/TP a pochi pip senza motivo): introdurre regole minime (distanza minima coerente con strumento/spread/rumore, o blocco con motivo), in coerenza con gate già esistenti (es. A2) e da estendere dove serve.
18. **Squadra di agenti specializzati** che si parlano tra loro per trovare strategie/analisi eccezionali, **analizzando stesso mercato/asset/timeframe insieme** per confrontarsi e proporre più schemi, poi scegliere il migliore per asset (governance chiara: chi decide, criteri, log).
19. **Mentalità “istituzionale”** (concettuale): ragionare su **liquidità**, **stop dei retail**, **aree lasciate e riprese** come ipotesi da testare con dati, non come dogma; tutto deve essere **misurabile e testabile**.
20. **Istruire meglio l’analista** su **invalidità di struttura**, quando **spostare stop** (BE, stop profit, o chiusura anticipata se non ha senso tenere fino a SL/TP) con regole chiare e sicure.
21. **Migliorare win rate e profit factor** rispetto allo stato attuale (es. riferimenti noti nel progetto: WR ~39,1%, PF ~0,64% in certi contesti — da verificare sempre sui dati correnti prima di affermare numeri).
22. **Due schemi diversi**: **conto libero senza regole** vs **conti challenge prop firm** (regole diverse di apertura/analisi e **R/R e gestione rischio** diversi per schema). Tutto deve essere configurabile e documentato.

---

## 2) Principi di lavoro (come affrontare questa roadmap)

- **Non fare “tutto insieme” in un colpo solo.** Creare una **sequenza di fasi/punti** con uscite verificabili (report MISURA, patch piccole, test verdi, voce in LISTA aggiornata).
- **Prima MISURA, poi modifica.** Per ogni tema (es. footprint, news, ordini pendenti): definire cosa esiste già nel repo, quali dati ci sono, quali limiti (API, timeframe, latenza), poi progettare.
- **Ogni capacità nuova ha**: definizione comportamento atteso, test automatico o procedura di verifica ripetibile, log/messaggi chiari, e fallback sicuro (se dati mancanti → non inventare).
- **Niente claim di “istituzionale perfetto”**: tutto è ipotesi da validare su storico + paper/demo, con metriche (WR, PF, drawdown, esposizione, rispetto regole prop se applicabile).
- **Rischio e prop firm**: due profili di rischio/config chiaramente separati (parametri, limiti drawdown giornaliero/totale se richiesto, numero trade, orari, ecc., da modellare in base alle regole reali delle prop scelte dal proprietario — **da chiedere/chiarire se mancanti**).

---

## 3) Aree tecniche da ispezionare subito (inventario, prima di codare a caso)

L’agente deve produrre/aggiornare un inventario (file in `laboratorio/ricerca_strategie/risultati/` o note in `cervello/`) coprendo almeno:

- Flusso **live**: ponte → analista (`analista_live_aperture*`, `apertura_live_coda*`, `segnali_browser_decisore*`, `esecutore_demo_live*`, file in `risultati/` come `OPPORTUNITA_LIVE`, `REGISTRO_TRADE_LIVE`, `ESITI_*`, `STATO_*`).
- Flusso **backtest/simulazioni** esistenti (`backtest_*`, `motore_*`, cartelle `sperimentazione_*`, `sandbox_nuova_struttura/`).
- **Dati**: dove sono candele/tick/volumi, timeframe disponibili, fonti (MT5/ponte, file JSON/npz), limiti di volume/footprint reali (spesso non disponibili senza dati tick/DOM specifici — **misurare**).
- **News**: presenza integrazioni Forex Factory o simili, cache, orari, come vengono consumate.
- **Macro**: cosa esiste oggi (se nulla, scriverlo).
- **Indicatori/concetti ICT o altri** già implementati (cercare in `app.html` per parti rilevanti solo se necessario, ma ricordare: `app.html` è grande; preferire script Python in `laboratorio/` e documentazione esistente).
- **Gestione posizioni**: chi muove SL/TP/BE, chi chiude, regole attuali, logica ordini pendenti (se esiste).

Output atteso dell’inventario: tabella o elenco “esiste / non esiste / parziale”, con percorsi file e gap principali.

---

## 4) Suddivisione suggerita in fasi (da adattare, ma seguire logica)

**Fase A — Analisi dati reali e feedback loop (priorità alta)**  
- Punto 1 esteso: analisi statistiche su `REGISTRO_TRADE_LIVE` / esiti reali: distribuzione R, motivo chiusura (TP/SL/BE/manuale/segnale), ore/sessione, asset, timeframe, distanza entry–SL–TP in pip e in % (segnalare casi “pochi pip senza logica”), errori ricorrenti. Output: report markdown + numeri ripetibili (script in `laboratorio/ricerca_strategie/` o cartella dedicata).  
- Collegare esiti a **contesto** (sessione, news flag se esiste, regime semplice) dove possibile.

**Fase B — Regole minime di qualità ingresso/uscita (anti-“pochi pip”) e coerenza**  
- Definire soglie minime (per simbolo/classe: forex/indici/metalli) per distanza SL e coerenza RR, in linea con A2 esistente; applicare **fail-closed** con messaggi chiari. Test comportamentali.

**Fase C — Timing, sessioni, momentum (giorno/settimana)**  
- MISURA: quali timestamp/sessioni già usati (Roma? UTC? broker?). Definire calendario sessioni (Asia/Londra/NY, overlap) e regole “momentum migliore” da ipotesi → test su storico. Nessuna regola senza verifica.

**Fase D — Dati volumetrici / footprint / profili (realismo)**  
- Verificare disponibilità reale di dati tick/volume per footprint vero. Se non disponibili: documentare limiti e implementare solo ciò che è fattibile (es. profilo volume su candele M1/H1 aggregate se esiste), altrimenti roadmap tecnica separata (fonti dati). **Non fingere** footprint senza dati.

**Fase E — News (Forex Factory o fonte scelta)**  
- Inventario integrazione attuale. Definire regole: black-out pre/post news ad alto impatto? riduzione size? blocco ingressi? Da testare con logica conservativa.

**Fase F — Macro giornaliera/settimanale**  
- Definire cosa significa “analizzare macro”: checklist umana + eventuale ingest dati (calendario) + regole automatiche semplici. Evitare fonti non verificabili.

**Fase G — Ordini pendenti e gestione dinamica SL/TP/BE (alto rischio operativo)**  
- Solo dopo MISURA del codice esistente: progettare regole di piazzamento/cancellazione pendenti legate a **struttura validata** (criteri oggettivi). Qualsiasi automazione di invio ordini reali è **fuori ambito** se non esplicitamente richiesto e solo in contesti sicuri; di default restare su **segnali/proposte** o su demo con guardrail fortissimi. Prima di implementare, stendere SPEC e chiedere conferma al proprietario.

**Fase H — “Squadra di agenti” / multi-analisi stessa barra-asset-tf**  
- Definire architettura: più moduli/script che producono **voti/score spiegabili** (non “agenti che parlano a voce” nel senso vago) su stesso input, poi **arbitro** con regole versionate. Loggare conflitti e decisione finale. Questo è più realistico e testabile che un chat tra processi non tracciati.

**Fase I — Due regimi: conto libero vs challenge prop firm**  
- Raccogliere regole prop (drawdown max giornaliero/totale, regole su trading news, min giorni, ecc.) dal proprietario. Modellare **profili** separati (es. `profilo_libero`, `profilo_prop_x`) con limiti e parametri R/R, size, orari, stop obbligatori. Test su scenari (incluso superamento limiti → blocco).

**Fase J — Indicatori “tutti disponibili” e costruzione autonoma di indicatori**  
- Mappare indicatori già presenti. Introdurre nuovi solo con: motivazione, formula/definizione, test su dati noti, documentazione. “Costruire indicatori in autonomia” va inteso come **supporto all’analisi umana + suggerimenti da testare**, non come modifica incontrollata in produzione senza revisione.

---

## 5) Cosa fare SUBITO (primo output richiesto a chi esegue questo prompt)

1. Confermare di aver letto i file elencati al punto 0 (elencare quali ha aperto).
2. Produrre un **inventario MISURA** (punto 3) in un file nuovo, es. `laboratorio/ricerca_strategie/risultati/INVENTARIO_ROADMAP_2026-12-08.md` (o data odierna), con stato: esiste / parziale / assente, percorsi, limiti dati (in particolare footprint/volumi reali, news, macro, pendenti).
3. Proporre una **tabella di priorità** (P0/P1/P2) per i punti 1–22 del proprietario, con dipendenze e **prima azione concreta** per ogni P0.
4. **Non** modificare `app.html`, `sw.js`, ponte in esecuzione. **Non** alzare versione app se non si fa una release UI dedicata.
5. Aggiornare `cervello/LISTA-MAIN-PROPRIETARIO.md` e `cervello/DIARIO.md` con: data, questa roadmap come riferimento, stato inventario, prossimi passi scelti.

---

## 6) Formato atteso degli aggiornamenti (DIARIO e LISTA)

Nel **DIARIO** (`cervello/DIARIO.md`): voce con data, obiettivo della sessione, MISURE fatte, scoperte (anche “non esiste”), decisioni, file toccati, test eseguiti (comandi e esito), problemi aperti.

Nella **LISTA** (`cervello/LISTA-MAIN-PROPRIETARIO.md`): voci actionable con stato (da fare / in corso / fatto / bloccato), collegamento al file inventario e ai report.

---

## 7) Nota esplicita su “footprint in autonomia e autoapprendimento”

Senza dati di **ordine/tick level** o feed specifico, un vero footprint è spesso impossibile da calcolare correttamente. L’agente deve: (a) dichiarare i dati disponibili, (b) proporre alternative oneste (es. proxy da volume candele, delta approssimato solo se fonte lo fornisce), (c) non presentare grafici/indicatori come footprint reale se non lo sono. Qualsiasi modulo di “apprendimento” deve avere dataset etichettato o regole fissate e test di regressione.

---

## 8) Nota su collaborazione OpenCode + Claude Code (stesso PC/repo)

- Lavorare su branch separati per task non sovrapposti; usare file di handoff in `cervello/` (es. aggiornare questo prompt o creare `HANDOFF-...md`) invece di incollare chat.
- Ogni agente lascia traccia: commit atomici, messaggi chiari, aggiornamento LISTA/DIARIO.
- In caso di dubbio su rischio reale o su regole prop: **fermare e chiedere al proprietario**.

---

**Fine prompt.** Chi esegue deve produrre prima l’inventario (punto 5) e la tabella priorità, poi procedere solo su P0 concordati con il flusso MISURA→FIX→TEST→LISTA.