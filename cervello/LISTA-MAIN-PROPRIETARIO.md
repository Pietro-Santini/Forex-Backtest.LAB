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

## ★ CAPITOLO ΩΩ — ORDINE DEL 9 DICEMBRE 2026: LA SCALETTA È STATA RIFATTA DA CAPO

**L’ordine di lavoro di questo file è cambiato.** La scaletta ordinata per priorità vive ora in
**`cervello/SCALETTA-MAIN-2026-12-09.md`**, che **supera** `cervello/SCALETTA-GENERALE-PROGETTO.md`
e il PDF `cervello/SQUADRA/dal-terzo/SCALETTA-PROGETTO-2026-12-09.pdf`. Questo file resta il
**registro delle parole del proprietario** e delle prove; quello è l’ordine in cui si lavora.

**Perché.** Parole del proprietario, 9 dicembre 2026: «Attenzione sulla scaletta creata ora da
free LLM è molto restrittiva e non contiene tutti i punti reali interi della lisa main
proprietario in più non ci sono nemmeno i concetti di backtest miglioramento analisi cioè tutte
le cose che avevo scritto a inizio sessione». Aveva ragione: al terzo avevo dato da scrivere i
capitoli su un materiale che non conteneva le sue parole di inizio sessione, e il terzo non ha
inventato quello che non aveva.

**Due ordini espliciti del 9 dicembre, che riscrivono le priorità:**

1. **Il blocco BOT / ANALISI / STRATEGIE / STRUMENTI è il PRIMO.** «ti dico subito che i primi
   punti devono essere questi che ti ho reincollato in questo messaggio del discorso bot analisi
   strategie e utilizzo di tutti gli strumenti quindi prendi in mano questa parte e continuiamo a
   lavorare da qui».
2. **La migrazione è l’ULTIMO punto.** «l’intento della migrazione deve essere fatto per ultimo
   non tra i primi punti». Nella scaletta vecchia era la Parte 2: era sbagliato. Spostare un
   programma che perde soldi lo lascia un programma che perde soldi, in un’altra forma.

### ΩΩ.1 — I 18 capitoli del blocco A (dettaglio in `SCALETTA-MAIN-2026-12-09.md`)

A1 analisi forense degli esiti (chiusure, aperture, TP, SL, stop-profit, BE: cosa va bene e cosa
va male) · A2 arbitro di apertura APRI/NON APRIRE/ATTENDI con bias e tutti gli indicatori ·
A3 analista live migliorato con i dati veri · A4 backtest sullo storico sulle operazioni svolte
e sui concetti appresi · A5 timing, sessioni e momentum della giornata e della settimana ·
A6 macroeconomia giornaliera e settimanale · A7 concentrazioni di volumi, profili volumetrici,
imbalance, naked volume · A8 footprint in autonomia e autoapprendimento · A9 combo multi-TF e
la pazienza · A10 notizie da Forex Factory, prima/durante/dopo · A11 ordini pendenti piazzati
su livelli **e togliti da solo** quando la struttura non regge · A12 tutti gli strumenti e
indicatori, nessuno escluso, coi settaggi del proprietario · A13 poche strategie (3-5) e
indicatori costruiti da noi · A14 autoapprendimento continuo con versione, rollback e guardrail
· A15 mai più SL e TP a pochi pip dall’entrata (il 20 pip NON come vincolo rigido) ·
A16 squadra di agenti che si parlano, stesso asset/TF, più schemi e scelta del migliore ·
A17 ragionare da istituzione: stop del retail, prese di liquidità, liquidità lasciata indietro ·
A18 uscite: invalidazione di struttura, BE, stop-profit, chiusura anticipata.

### ΩΩ.2 — I NUMERI DELLE CHALLENGE, dati dal proprietario il 9 dicembre 2026

Validi **sia per FTMO sia per Upcomers**: **perdita massima totale 10%**, **perdita massima
giornaliera 5%**, **obiettivo finale 5% / 10%**.

Aritmetica che ne segue, e che comanda lo schema del conto prop: con rischio 0,5% per operazione
il 5% giornaliero sono **10 perdite di fila**; con rischio 1% sono **5**. Su un win rate del 39%
una striscia di 5 perdite non è sfortuna, è la normalità. Quindi: **rischio 0,5% sul prop, e un
tetto di operazioni al giorno**. E con PF 0,64 **una challenge non si passa**: per questo il
blocco A viene prima del blocco B, e sul conto prop l’apertura automatica non si accende finché
i numeri non migliorano.

### ΩΩ.3 — I NUMERI DI PARTENZA E GLI OBIETTIVI

Partenza dichiarata dal proprietario: **win rate 39,1%**, **profit factor 0,64**. (Il report
dell’8 dicembre dava 36,36% su 154 chiusi e PF 0,663: **quale sia il campione vero è la prima
cosa da stabilire**, capitolo A1.4.) Obiettivi: **WR ≥ 50%, meglio 60-70%**, **R/R 1:2 - 1:5**,
**PF sopra 1,3** come sopravvivenza e sopra 1,6 come obiettivo, **per schema di conto e per
asset**, non come media unica.

### ΩΩ.5 — AUTORIZZAZIONE DIFFERITA: posizioni di test sui due conti (9 dicembre 2026)

**Parole del proprietario:** «potete aprire posizioni sui due conti meta quotes e ftmo posizioni
in tempo reale per fare dei test di funzionamento e verifiche di strategie se funzionano,
validazioni, spostamenti eccetera eccetera **ma questo lo farete quando arriviamo al punto
preciso dove applicare queste cose**».

**L'autorizzazione è registrata, e è DIFFERITA.** Dettaglio completo nel blocco B-TEST di
`cervello/SCALETTA-MAIN-2026-12-09.md`. In breve:

- Si prova su **MetaQuotes 10013846026** (demo pura), non su **FTMO 1515430247** (challenge: il
  5% giornaliero chiude il conto). Su FTMO solo l'ultima conferma, poche operazioni, **con via
  libera esplicito del proprietario in quel momento**.
- **BLOCCATO su di lui**: la password del conto MetaQuotes non è disponibile.
- **Cancello, cinque condizioni**: A1 fatto, A15 fatto, A2 fatto, guardia dei limiti davvero
  armata nel ponte in esecuzione, e un tetto scritto prima (quante operazioni, quale asset,
  quale lottaggio, per quanto, chi chiude).
- Oggi `master: false`: aperture spente, e restano spente.

**DIFETTO MISURATO LO STESSO GIORNO, che tiene chiuso il cancello:** `/health` del ponte in
esecuzione risponde `challenge: {attiva: false, stato: "sconosciuto", limiti_attivi: {}}` mentre
`impostazioni_bot.json` dice `modalita: challenge` con 5% e 10% corretti. Il profilo è da
challenge e **il ponte non applica nessun limite**: la guardia si attiva al riavvio dell'app e
il ponte che gira è ancora il vecchio (`app.versione 2.2.206` contro 2.2.207 nel repository).
Finché `/health` non dice `challenge.attiva: true` con `limiti_attivi` pieno, **nessuna
posizione di test su FTMO**.

### ΩΩ.4 — IL RICONTROLLO DEL «FATTO» (ordine del 9 dicembre)

«Dobbiamo rifare tutto in check anche della lista main proprietario che le cose fatte siano
effettivamente fatte e funzionanti». Ogni voce marcata fatta in questo file va risposta con
**una prova**: il commit (sha), il banco in `laboratorio/` che la tiene ferma e che gira verde
oggi, oppure la misura (comando e risultato). Tre esiti e nessun quarto: **FATTO E PROVATO** ·
**FATTO MA NON PROVATO** (manca il banco: si scrive) · **NON FATTO** (torna in scaletta).

**Perché questo controllo non è una formalità.** Dal 4 all’8 dicembre 2026 `FBL_VERSIONE`
(2.2.185) e `CACHE_NAME` (2.2.205) non combaciavano: il ponte serviva la copia congelata dentro
l’eseguibile e **nessuna correzione ad `app.html` arrivava all’app aperta dall’icona**. Per
quattro giorni il lavoro era «fatto» e non girava.

---

Legenda stato: **APERTO** = non iniziato · **IN CORSO** = iniziato, non ancora verde/pubblicato
· **FATTO E TESTATO** = banco verde, pubblicato, verificato su `origin/main` · **BLOCCATO** =
serve un'azione o decisione del proprietario.

---

## CAPITOLO Ω — RICHIESTA COMPLETA DELL'8 DICEMBRE 2026 (PRIORITÀ ESTREMA, parole del proprietario)

> **Regola di questo capitolo:** il proprietario ha scritto «tutto quello che facciamo in questa
> sessione nuova è oro per tutto il programma in tutti i sensi, priorità estrema» e ha chiesto che
> **tutto venga scritto nel dettaglio senza tralasciare nulla**. Questo capitolo è il registro
> integrale della richiesta: nessuna riga si cancella, ogni riga si chiude con un numero e un
> banco verde. Dove un dato non esiste si scrive «dato non disponibile», non si inventa.
> Autorizzazione data: **si può aprire una strada nuova** se è più comoda, purché si parta da
> quello che l'applicazione ha già e si **migliorino i risultati**.
> Metodo imposto: **per ogni punto una squadra di sub-agenti che si confrontano fra loro**, e
> comunicazione continua fra **Claude Code (CC)** e **OpenCode (OC)** attraverso
> `cervello/SQUADRA/` (board, caselle, log) — non a voce in chat.

### Ω.0 — I numeri di partenza, dichiarati dal proprietario (8 dicembre 2026)

| Misura | Detto dal proprietario | **Misurato nel repo** (158 trade chiusi) | Obiettivo |
|---|---|---|---|
| Win rate | 39,1% | **35,44%** (56 vinti su WIN+LOSS+BE) · **37,84%** escludendo i BE | ≥ 50% su ≥ 100 operazioni |
| Profit factor | 0,64 | **0,640** (1.270,85 / 1.984,19) | ≥ 1,2 |
| Perdita totale | — | **−713,34 EUR** | — |
| Expectancy | — | **−0,1707 R** | > 0 |
| R/R medio nominale | — | **2,37** | — |

**Attenzione, scarto misurato (8 dicembre 2026):** il profit factor coincide, il win rate **no**.
Fonte del numero misurato: `laboratorio/ricerca_strategie/risultati/REPORT_ANALISI_RISULTATI_REALI_2026-12-07.md`,
generato da `analisi_risultati_reali.py` su **158 trade chiusi**. Il 39,1% ricordato è vicino al
**37,84%** che si ottiene escludendo i BE: probabilmente è quella la definizione usata a memoria.
**Da qui in avanti vale il numero misurato, con la definizione scritta accanto** (regola: WIN/LOSS/BE
vanno sempre dichiarati, `REGOLE.md` §7 delle porte di qualità).

Altri due numeri letti ora, che contano: su una finestra corta di 7 giorni (`ML_POST_TRADE.json`,
8 dicembre 08:55 UTC) ci sono **18 trade chiusi, 5 vinti (27,8%), PF 0,37** — campione piccolo e
**non confrontabile** con quello da 158, ma la direzione è peggiorativa; e il **rischio aperto
oggi è il 16,7% dell'equity** (`REGISTRO_TRADE_LIVE.json`), che è il punto 3b della tabella Ω.4.1.
`ESITI_TRADE_CONDIVISI.json` dichiara **0 trade chiusi**: la sua fonte `gestione_reale_demo` è
**«dato non disponibile»**, quindi quel file oggi non si può usare per decidere.

### Ω.1 — I 22 punti richiesti (registro integrale)

| # | Richiesta del proprietario | Task sulla board | Stato |
|---|---|---|---|
| R01 | Rivedere i risultati delle posizioni (aperture, chiusure, TP, SL, stop-profit, BE) e farne un'analisi dettagliata di cosa va bene e cosa va male | P0-1 (OC) | APERTO |
| R02 | Migliorare il sistema di aperture | P0-4, P1-1 (CC) | APERTO |
| R03 | Analisi di mercato in live migliorata, con i dati relativi | P1-2, P1-6 | APERTO |
| R04 | Backtest su dati passati basato sulle operazioni svolte e apprese | P0-5 (OC) | APERTO |
| R05 | Concetti appresi riutilizzati (apprendimento continuo, non episodico) | P0-6 (OC) | APERTO |
| R06 | Analista live migliorato con i dati relativi | P1-6, P2-1 | APERTO |
| R07 | Perfezionare il **timing** delle posizioni | P1-2 (OC) | APERTO |
| R08 | Riconoscere le sessioni e il momentum migliori della giornata e della settimana | P1-2 (OC) | APERTO |
| R09 | Analizzare la **macroeconomia** giornaliera e settimanale | P1-5 (OC) | APERTO |
| R10 | Analizzare le **concentrazioni di volumi** (profili volumetrici, POC/VAH/VAL) | P2-1, P2-6 | APERTO |
| R11 | Usare il **footprint** in autonomia, con autoapprendimento dei suoi concetti | P2-2 (CC) | APERTO — copertura tick da misurare prima |
| R12 | Decidere in tempo reale: **APRI / NON APRI / ATTENDI**, con fattori e motivo sempre registrati | P0-4 (CC) | APERTO |
| R13 | Confrontare **bias e tutti gli indicatori**, nessuno escluso, per le conferme | P1-1 (CC) | APERTO |
| R14 | Usare le **combo multi-time-frame** con pazienza (HTF/LTF allineati prima di aprire) | P1-6 (CC) | APERTO |
| R15 | Analizzare **imbalance** e *not volume* tramite profili volumetrici | P1-6, P2-1 | APERTO |
| R16 | Sfruttare le **notizie di Forex Factory** in tempo reale, pre e post, Medium e High | P1-3 (CC) | APERTO |
| R17 | Piazzare **ordini limite (pendenti)** su livelli specifici in tempo reale, e **togliorli da solo** quando la struttura non è più rispettata | P2-3 (CC) | APERTO — live solo con conferma OWNER |
| R18 | Usare **tutti gli strumenti e tutti gli indicatori al completo**, nessuno escluso | P1-1 (CC) | APERTO |
| R19 | Trovare **poche strategie** definitive, costruendo in autonomia anche indicatori nuovi | P2-4 (OC) | APERTO |
| R20 | **Niente più SL/TP a pochi pip dall'entry** senza logica: oggi succede ed è un difetto | P0-2 (CC) | APERTO — è il punto su cui CC lavora dopo P0-3 |
| R21 | **Squadra di agenti specializzati** che si parlano, analizzano lo stesso asset/TF insieme, tirano fuori più schemi e scelgono il migliore per ogni asset | P0-7 (fatto) + P2-5 (CC) | P0-7 FATTO, P2-5 APERTO |
| R22 | **Ragionare come le istituzioni**: vanno contro il retail, cercano gli stop, lasciano liquidità e la riprendono prima di muoversi; copiare e anticipare quelle mosse | `PERSONA-AGENTI.md` (lente istituzionale) + P1-6, P2-1 | REGOLA SCRITTA, applicazione APERTA |
| R23 | Istruire l'analista sulle **invalidazioni di struttura**: quando spostare lo SL a BE o a stop-profit, quando chiudere prima in TP o in SL perché tenere la posizione non ha senso | P1-4 (CC) | APERTO — regola §14 di `REGOLE.md` già scritta |
| R24 | **Due schemi distinti** per conto LIBERO e conto CHALLENGE/PROP: aperture, analisi e R/R diversi | **P0-3 (CC)** | **FATTO il fondamento (8 dicembre 2026), vedi Ω.2** |

### Ω.2 — P0-3 FATTO E TESTATO: i due profili di rischio esistono e sono cablati (8 dicembre 2026)

**Stato: FATTO E TESTATO in locale** (collaudo completo e verifica su `origin/main` da confermare
prima di dire che è online).

- **Misura prima:** nessun profilo esisteva. Il rischio per operazione era **un solo campo**
  (`generale.rischioPct`, default 0,5) valido in ogni regime; `app.html:7569` aveva **2 preset**
  prop (FTMO one step e two step) e **nessun Upcomers**; il conto **Swing** si poteva scegliere
  anche con una challenge attiva.
- **Fatto:** `FBL_PROFILI_RISCHIO` in `app.html` — `libero` (rischio **1%**, nessun tetto di
  posizioni imposto, tutti gli strumenti, H24, Swing ammesso) e `prop` (rischio **0,5%–1%**,
  **NO SWING**, tutti gli strumenti, H24). Il profilo si ricava dalla modalità del pannello bot o
  dalla sessione Prop Firm: non è una terza impostazione che può discordare.
  Il rischio **chiesto** e il rischio **applicato** sono due numeri distinti, entrambi leggibili,
  col motivo scritto. Il pannello bot lo mostra mentre si digita.
  Lo Swing su PROP viene **rifiutato** alla scrittura e letto `standard` alla lettura, anche se in
  memoria c'era già.
  `esecutore_demo_loop.py` usa il rischio **applicato**: un 2% chiesto arriva al motore come 1%.
- **Misura dopo:** profili 0 → **2**; punti in cui il regime limita davvero la size 0 → **3**;
  con PROP attivo `FBL_RISCHIO_FRAZIONE` passa da `0.02` a `0.01` a parità di richiesta.
- **Banchi:** `laboratorio/app/profili_rischio_libero_prop.test.mjs` **6/6**,
  `laboratorio/ricerca_strategie/profili_rischio_esecutore_test.py` **4/4**, prova del rosso
  eseguita (3 rossi su 4 togliendo la cura, il quarto è il controllo), `sintassi_app.mjs` 0 errori.
- **BLOCCATO, serve il proprietario:** i numeri di **Upcomers** (drawdown giornaliero e massimo,
  target delle due fasi, giorni minimi, quota trader). **Dato non disponibile**: il preset
  `upcomers-2step` non è stato scritto per non inventare soglie su cui poi si rischiano soldi.
  Domanda in `cervello/SQUADRA/INBOX-PROPRIETARIO.md`.

### Ω.4 — I DUE SCHEMI DECISIONALI: conto LIBERO e conto PROP (progetto dell'8 dicembre 2026)

> Richiesta del proprietario: «dobbiamo creare due schemi diversi visto che ci sono due tipologie
> di conti: libero senza regole e i conti challenge prop firm, quindi avranno metodi diversi di
> aperture e analisi di mercato con le relative configurazioni di R/R per ogni operazione».
>
> Scritto da una squadra di sub-agenti con la doppia lente di `PERSONA-AGENTI.md`.
> **Legenda:** `[OWNER]` deciso dal proprietario · `[DERIVATO]` ricavato da misure o da regole già
> scritte · **«dato non disponibile – serve decisione OWNER»** dove un numero non è deciso e non si
> può misurare: **non è stato inventato**.

#### Ω.4.0 — L'aritmetica che vincola tutti e due gli schemi [DERIVATO]

Dai numeri dichiarati dal proprietario (win rate **39,1%**, profit factor **0,64**):

- pareggio **lordo** richiede R/R medio realizzato ≥ `(1 − 0,391) / 0,391` = **1,56**;
- con PF 0,64 il rapporto medio vincita/perdita realizzato oggi è circa `0,64 × 1,56` ≈ **1,0**:
  il sistema **chiude le vincite troppo presto** oppure **lascia correre le perdite**;
- di conseguenza **qualunque R/R minimo sotto 1,56 più i costi è perdente a questo win rate**,
  su entrambi i profili. È il pavimento, non l'obiettivo.

Questa è la prima cosa da verificare sui dati in P0-1/P0-5: se il rapporto medio è ~1,0 mentre il
pavimento è 1,56, il problema non è (solo) *quali* trade si aprono, ma **come si chiudono**.

#### Ω.4.1 — Tabella di confronto, voce per voce

| # | Voce | LIBERO | PROP (FTMO + Upcomers, two step standard) | Perché sono diversi |
|---|---|---|---|---|
| 1a | Qualità minima del setup | Punteggio minimo dell'arbitro: **dato non disponibile – serve decisione OWNER**. Le due lenti (retail e istituzionale) devono concordare, altrimenti `ATTENDI` | Stessa regola di accordo, con soglia **più alta**: **dato non disponibile – serve decisione OWNER** | Nel LIBERO una perdita costa capitale; nel PROP costa la challenge, quindi si accettano meno setup |
| 1b | R/R minimo | Pavimento **≥ 1,56** `[DERIVATO]`. Valore operativo: **dato non disponibile – serve decisione OWNER** | Come LIBERO, più alto: **dato non disponibile – serve decisione OWNER** | Il PROP deve arrivare al target senza toccare il drawdown: meno spazio per gli errori |
| 1c | Conferme richieste | Bias HTF + zona di liquidità (sweep, POC/VAH/VAL, livelli) + **costi coperti almeno 3 volte** dal movimento a target. Flusso/volume **solo se il dato è reale** | Come LIBERO, più: **nessun veto prop attivo** (riga 10) | Per il PROP il vincolo della challenge **vince sempre** sulla bontà del setto |
| 2 | Rischio per operazione | **1% fisso** `[OWNER]`, calcolato dal **vero** stop. Se lo stop deve stare lontano la size scende, o il trade non si fa | **0,5%–1%** `[OWNER]`, lo decide l'analisi. Mappa punteggio→rischio: **dato non disponibile – serve decisione OWNER** (proposta della squadra: 0,5% setup medio, 1% solo setup top, mai oltre). Un 2% chiesto viene riportato a 1% — **già cablato e testato (Ω.2)** | Il LIBERO ha la scala fissa; il PROP la modula perché i limiti di drawdown sono rigidi |
| 3a | Massimo posizioni aperte | **Deciso dal sistema**, nessun tetto imposto `[OWNER]`. Resta `REGOLE.md` §12: una posizione per (strategia, asset), salvo scaletta TP dichiarata | Tetto: **dato non disponibile – serve decisione OWNER**. Deve **derivare** dalla somma dei rischi aperti rispetto al limite giornaliero. Resta §12 | Il PROP ha una perdita giornaliera massima che più posizioni aperte insieme possono sfondare |
| 3b | Esposizione aggregata e correlata | Il sistema **calcola e dichiara** l'esposizione per valuta. EURUSD + GBPUSD + XAUUSD long = **un solo trade sul dollaro**, col rischio sommato. Soglia: **dato non disponibile – serve decisione OWNER** | Gli stessi calcoli, ma come **veto**: tetto di rischio aggregato per cluster valutario, più la distanza dal limite giornaliero. Soglia: **dato non disponibile – serve decisione OWNER** | Nel LIBERO l'aggregato è informazione; nel PROP è un vincolo: 3 trade correlati valgono 1 trade al triplo del rischio |
| 4 | Orari e sessioni | **H24** `[OWNER]`, «con prove»: ogni fascia va giustificata da misure sui nostri dati. «Asia = range, Londra = espansione, NY = conferma» è **ipotesi da misurare**, non regola | Solo le fasce **già provate positive** nel LIBERO: **dato non disponibile – serve decisione OWNER** (si ricava da P1-2 quando i campioni bastano). Niente aperture nuove dove non c'è nessuno a gestire | H24 è scelta del proprietario sul LIBERO; nel PROP un errore in una fascia scarsa è irrecuperabile |
| 5 | Notizie | Strategia **pre e post**, impatto **Medium e High** `[OWNER]`. Pre = finestra di prudenza; post = setup dopo la reazione. Minuti per tipo di impatto: **dato non disponibile – serve decisione OWNER** | Stessa strategia pre/post, **ma con blocco delle nuove aperture e dei pendenti** nella finestra. Regole news esatte di FTMO/Upcomers: **dato non disponibile – serve decisione OWNER** (non sono nel repo) | Il LIBERO può cercare la volatilità; per il PROP slippage e spread su news possono violare le regole della firm |
| 6 | Overnight e weekend | Ammessi (H24) `[OWNER]`, con lo **swap incluso nei costi**. Regola di chiusura del venerdì: **dato non disponibile – serve decisione OWNER** | **NO SWING** `[OWNER]`: tutto chiuso prima della fine di giornata e prima del weekend. Orario esatto: **dato non disponibile – serve decisione OWNER** | Lo Swing è vietato dal profilo PROP — **già cablato** (`FBL_SWING_AMMESSO=0`, Ω.2) |
| 7a | Break-even | SL a BE quando il profitto raggiunge un rapporto stabilito col rischio. Soglia: **dato non disponibile – serve decisione OWNER**. **Da misurare**: con WR 39,1% un BE troppo precoce chiude le vincite a zero e può spiegare il rapporto medio ~1,0 | Come LIBERO, con soglia **più protettiva** (prima): **dato non disponibile – serve decisione OWNER** | Nel PROP un trade in profitto che torna in perdita pesa sul drawdown |
| 7b | Stop-profit e trailing | Ammessi, ogni azione con **motivo numerico journalato** (`REGOLE.md` §13). Parametri: **dato non disponibile – serve decisione OWNER** | Come LIBERO. Parametri: **dato non disponibile – serve decisione OWNER** | Stessa meccanica, cambiano le soglie non le regole |
| 7c | Chiusura anticipata su invalidazione | Automatica **solo se** conto demo **e** posizione in profitto netto **e** struttura invalidata (`REGOLE.md` §14). Mai in perdita: solo proposta. Tetto 20 chiusure al giorno | In **live PROP** la §14 **non la autorizza** (vale solo demo): **dato non disponibile – serve decisione OWNER**. Fino ad allora solo proposta o chiusura manuale | La §14 parla esplicitamente di conti demo: nessuna estensione ai conti reali senza approvazione scritta |
| 8 | Distanza minima di SL e TP dall'entry | SL minimo = **max(k × ATR, soglia in multipli di spread)**; TP minimo = **almeno 3 × costi** e R/R ≥ pavimento. `k` e multipli: **dato non disponibile – serve decisione OWNER**. Mai uno stop «comodo» solo per accorciare la distanza | Gli stessi, **senza eccezioni** e con tolleranza più stretta: **dato non disponibile – serve decisione OWNER** | **È il punto R20**: spread e slippage pesano di più con rischio 0,5% e drawdown limitato |
| 9a | Ordini pendenti: quando si piazzano | Invio **automatico in live** richiesto dall'OWNER, ma **prima** SPEC + simulazione/demo + guardrail, **poi** abilitazione; **nessun ordine reale senza conferma** `[OWNER]`. Ogni pendente ha prezzo, SL, TP e **scadenza** | Stesso percorso, più guardrail PROP: **nessun pendente nelle finestre news** e nessuno che possa scattare dopo l'orario di chiusura (no swing) | Un pendente è più pericoloso a mercato chiuso o su notizie, soprattutto per il PROP |
| 9b | Ordini pendenti: quando si cancellano | Su invalidazione della struttura, su notizie, a scadenza, o se cambia il bias HTF. Tempo di scadenza: **dato non disponibile – serve decisione OWNER** | Come LIBERO, più: cancellazione prima della chiusura giornaliera e del weekend, e se il rischio aggregato supera il tetto | Stesso motivo della riga 9a |
| 10 | Veti assoluti | Dati mancanti o falsi (mai candele inventate); fuso o sorgente non misurati; conto reale senza approvazione scritta; nessun prelievo; duplicato di (strategia, asset) senza scaletta TP; stop non vero; costi non coperti 3× | **Tutti quelli del LIBERO**, più: swing e weekend, rischio oltre 1%, drawdown giornaliero e massimo della firm, rischio aggregato oltre il tetto, finestre news, fasce orarie non provate | Nel PROP il vincolo vince sempre sul setup; nel LIBERO i veti sono quelli di integrità e sicurezza |
| 11 | Cosa si registra per OGNI decisione | Anche per un `ATTENDI`: istante UTC e del broker, simbolo, profilo, setup, punteggio **per ciascuna delle due lenti**, R/R, rischio %, size, SL/TP con la distanza in pip, costi stimati, esposizione aggregata dichiarata, notizie in finestra, motivo di apertura o di veto | Gli stessi campi, più: distanza dal drawdown giornaliero e massimo, rischio aperto sommato, flag swing, chiusura prevista, regola prop applicata | Il PROP deve poter **dimostrare a posteriori** il rispetto delle regole. File: `REGISTRO_TRADE_LIVE.*`, `ESITI_TRADE_CONDIVISI.*`, `ML_POST_TRADE.*` |

#### Ω.4.2 — Le decisioni che servono al proprietario per andare avanti

Queste righe sono il **collo di bottiglia**: finché non ci sono, ogni soglia sarebbe inventata.

1. **Numeri di Upcomers**: drawdown giornaliero e massimo, target delle due fasi, giorni minimi,
   quota trader, regole sulle notizie. (Di FTMO li abbiamo già nel codice.)
2. **Punteggio minimo** del setup e **R/R operativo**, per LIBERO e per PROP (pavimento 1,56).
3. **Mappa punteggio → rischio** sul PROP dentro la forchetta 0,5%–1%.
4. **Tetti**: posizioni aperte sul PROP, esposizione aggregata per valuta su entrambi.
5. **Finestre notizie in minuti**, separate per Medium e High, pre e post.
6. **Orario di chiusura** giornaliera e del venerdì (no swing) sul PROP.
7. **Soglie di BE, stop-profit e trailing** — con l'avvertenza di Ω.4.0: il BE precoce è uno dei
   sospetti principali del rapporto medio ~1,0.
8. **`k` dell'ATR e multipli di spread** per la distanza minima di SL e TP (punto R20).
9. **Scadenza** degli ordini pendenti.
10. **Chiusura anticipata in live sul PROP**: la §14 oggi la vieta fuori dal demo.

Dove la squadra ha una proposta (riga 2 della tabella), è segnata come **proposta**, non come
regola: entra in vigore solo se il proprietario la approva.

### Ω.5 — INVENTARIO: cosa ESISTE GIÀ, punto per punto (letto nel repo l'8 dicembre 2026)

> Il proprietario ha chiesto di **partire da quello che l'applicazione ha già**. Questo è
> l'inventario letto nel codice, non ricordato. `RS` = `laboratorio/ricerca_strategie`,
> `RIS` = `RS/risultati`, `BR` = `installer_build/build/bridge.py`.
> Sostituisce `RIS/INVENTARIO_TECNICO_SISTEMA_2026-12-07.md`, che aveva due errori
> (dava `fblStopMinimoAuto` per assente e gli ordini pendenti per poco chiari).

| # | Punto | Stato | Dove è già | Cosa manca davvero |
|---|---|---|---|---|
| R01 | Registro esiti e analisi | **ESISTE** | `RIS/REGISTRO_TRADE_LIVE.json` (735 tentativi, 32 posizioni), `RIS/ML_POST_TRADE.json`; `RS/ml_post_trade.py` (`costruisci_record`:1522, `esito_e_lezione`:1339), `esiti_condivisi.py`, `osserva_trade_live.py`, `analisi_risultati_reali.py`, `analisi_esiti_contesto.py`. Test: 3 banchi | `ESITI_TRADE_CONDIVISI.json` è a 0 (fonte non popolata); `osserva_trade_live.py` non ha un loop proprio |
| R04 | Backtest dalle operazioni svolte | **PARZIALE** | `RS/motore_comune_backtest.py` su XAU 2022-2025 (`RS/dati/`), `RIS/backtest_*_multi_tf.*`, agenti `RS/agente*.py` | **Nessun backtest riparte dalle operazioni reali**: è il pezzo che serve a P0-5 |
| R03/R06 | Analista live | **ESISTE** | `RS/analista_ict.py` + `analista_ict_loop.py` → `RIS/ANALISI_ICT_LIVE.json` (M1→D1); `monitor_live_opportunita.py`; `analista_live_aperture.py` (BOS, FVG/OB, conferma, apre in demo). **6 banchi verdi** | Va istruito, non ricostruito |
| R07/R08 | Timing, sessioni, momentum | **PARZIALE** | `RS/sessioni_mercato.py` (fonte unica, con ora legale, banco verde); `analisi_risultati_reali.py:245` `by_dow`; `RIS/backtest_combo_sessione_breakout_multi_tf.*` | Nessun modulo di momentum per sessione/giorno che **alimenti la decisione live**. **Difetto da correggere:** `apertura_live_coda.py` ha ancora «Londra 07-16 UTC» scritto a mano |
| R09 | Macroeconomia | **NON ESISTE** | Solo `RS/dxy_conferma.py` (conferma DXY su H1, banco verde) | Tutto: né DXY come macro, né tassi, né sintesi giornaliera/settimanale |
| R10/R15 | Concentrazioni di volumi, imbalance | **ESISTE (con limite)** | `RS/volumetria_live.py` (VAL/VAH/POC, zone a basso volume) → `RIS/VOLUMETRIA_LIVE.json`, banco verde; in `app.html` gli indicatori `vp_daily`, `vp_sessions`, `tvp3d`, `volume_default` (catalogo da ~23637), impostazioni POC righe 3267-3285 | **Limite dichiarato: il volume è tick_volume, distribuito per approssimazione dentro la candela.** Non è volume reale e va detto ogni volta |
| R11 | Footprint | **PARZIALE, solo nel browser** | `footprintRegisterTick` `app.html:60708`, `footprintBackfillMt5` :60846, `computeLiquidityZones` :60400, imbalance :58943, impostazioni :3719+; backfill tick da `mt5_feed_server.py` | Il footprint **bid × ask non c'è** (dichiarato); «assorbimento» non esiste nel codice; **nessun banco di prova**; non esiste fuori dal browser e **non è collegato alle decisioni** |
| R12 | APRI / NON APRI / ATTENDI | **PARZIALE** | `RS/cervello_decisioni.py` `decidi_apertura`:153 → APRI o BLOCCA (**16 motivi di BLOCCA**); `HOLD` solo in `decidi_gestione`:315; motivi nei registri (`REGISTRO_TRADE_LIVE`: **587 scartate con motivo**), `RIS/DECISIONE_FINALE_PY.json`; lato app `fblMotoreDecidi` :25538. 3 banchi | **`ATTENDI` non esiste in nessun file.** Il gate è sparso su più moduli, senza un formato unico dei motivi |
| R13 | Bias + tutti gli indicatori | **PARZIALE** | `RS/confronto_decisore.py` (banco verde), `segnali_browser_decisore.py`, `FBL_MOTORE_REGOLE` :25314, `daily_bias_pdh_pdl.py`, `dxy_conferma.py` | Nessun confronto del bias con **tutti** gli indicatori insieme: ogni regola ne usa pochi |
| R14 | Combo multi-time-frame | **PARZIALE** | `RIS/backtest_*_multi_tf.*`, `RIS/backtest_multi_tf_libero_prop_prudente.*`, `analista_ict.py` su tutti i TF, `ml_post_trade.py:818` | Nessuna regola **live** che pretenda la concordanza fra timeframe. **Il timeframe nei record ML non è affidabile** (dichiarato il 7/12): va sistemato prima di misurare le combo |
| R16 | Notizie Forex Factory | **ESISTE** | `BR:3207-3420` feed `ff_calendar_thisweek.json`, `GET /news` :3372 con cache su disco, `GET /news/actual` :3413 (valori usciti, con fonte); filtro in `esecutore_demo_live.py` (`FBL_NOTIZIE_HIGH_MINUTI`=5, `FBL_NOTIZIE_HIGH_BLOCCA`=1); `syncNewsFiltersGroup` `app.html:52582` | **Non è in tempo reale**: è il programma settimanale con cache di un'ora. **Difetto grave: se `/news` non risponde, l'esecutore NON blocca.** Nessun banco dedicato |
| R17 | Ordini pendenti autonomi | **PARZIALE** | Ponte: `POST /order/pending` BR:6688, `GET /orders` :6729, `POST /order/cancel` :6758, `/order/modify_pending` :6772; app: tabelle :5047-5075 e piazzamento **a mano** :4821 | **Nessun modulo Python piazza o cancella pendenti da solo. Nessun banco.** È tutto P2-3 |
| R18 | Tutti gli indicatori | **PARZIALE** | `INDICATOR_DEFS` `app.html:23637` (11 definizioni) + 11 aggiunte alle righe 25274-25285 (`xau_sweep_v2`, `amd_fvg_trade`, `amd_poc_trade`, `complex_hs`, `mss_sweep_fib`, `no_wick_retest`, `open10_key_levels`, `sweeps_ifvg`, `trendline_liquidity`, `triangles`, `valid_bos_pullback`) ≈ **22 in tutto**; lato Python **21 moduli** in `RS/concetti_ict/` con registro in `registro.py` | Non esiste **un elenco unico** che unisca app e Python; il motore regole usa solo una parte degli indicatori. Il conteggio 22 **non è verificato con esattezza** |
| R19 | Indicatori costruiti in autonomia | **PARZIALE** | `custom_script` `app.html:24180`, `ai_converted` :24583; `concetti_ict/registro.py` permette di aggiungere un concetto con un file e una riga | Tutto **a mano**: la costruzione autonoma non c'è |
| R05/R19 | Autoapprendimento | **PARZIALE** | `RS/ml_post_trade.py` + loop (300 s), `motore_apprendimento.py` + loop → `RIS/PARAMETRI_STRATEGIA.json` (l'esecutore lo legge: **641 volte** nel registro), `confidenza_progressiva.py`. **5 banchi verdi** | **È statistica sui trade chiusi, non machine learning**: nessun modello predittivo. Va detto col suo nome |
| R20 | SL/TP a pochi pip | **ESISTE** | `RS/guardie_stop_rr.py` (banco verde): stop minimo 5 pip per asset, pavimento 3 pip, distanza minima **0,10% del prezzo** (`PAVIMENTO_DISTANZA_PCT`:28), **RR < 1,0 bloccato** (:31), rischio oltre 0,5% bloccato; `FBL_DISTANZA_MIN_PIP`, `MIN_STOP_PIP`=6, `fblStopMinimoAuto` `app.html:22720`; report `RIS/P0_1_TRADE_POCHI_PIP.md` | **Il TARGET sotto 10 pip NON è bloccato**: manca il controllo sulla distanza **entry → TP** in pip, oltre al solo RR. È esattamente il difetto che il proprietario descrive |
| R21 | Squadra di agenti | **PARZIALE** | `laboratorio/coordinamento/BACHECA.md` + `MESSAGGI/` (a mano); `RIS/CONFRONTO_PYTHON_BROWSER.*`; `custode_processi.py` e `sentinella_sistema.py` vigilano sui processi (banchi verdi). **Più la squadra nuova CC+OC di `cervello/SQUADRA/` (P0-7, 18 banchi verdi)** | Agenti che si parlano **da soli**, in automatico, senza che qualcuno incolli i messaggi |
| R22 | Logica istituzionale | **PARZIALE** | `analista_ict.py` `liquidity_sweep`:192 (equal highs/lows); `concetti_ict/`: `equal_high_low.py`, `turtle_soup.py`, `judas_swing.py`, `crt.py`, `amd.py`, `filtro_a1_a2_sweep.py`, `mss_quality.py`; app: `sweeps_ifvg`, `xau_sweep_v2`, `bsl_ssl_fvg`, `trendline_liquidity`, `mss_sweep_fib`, `computeLiquidityZones`. 3 banchi | Le zone di liquidità sono **ricostruite dopo il trade** (proxy, dichiarato in `ESITI_TRADE_CONDIVISI.md`): i livelli e gli stop dei retail **non sono ancora un motivo di apertura dichiarato** |
| R23 | Invalidazione, BE, stop-profit, chiusura anticipata | **ESISTE** | `RS/controllo_posizioni_live.py` + loop (ogni 5 s): chiusura anticipata su struttura invalidata **solo demo** (`FBL_CHIUSURA_AUTOMATICA`), SL a BE e trailing (`FBL_STOP_AUTOMATICO`); `cervello_decisioni.py` `decidi_gestione`:315 con `MUOVI_BE`, `ATTIVA_TRAILING`, `CHIUDI_ANTICIPATA`, `CHIUDI_TP`; misura `misura_be_05r_vs_1r_confluence.py`. **4 banchi verdi** | Lo **«stop-profit» come regola autonoma distinta non esiste**: oggi è dentro il trailing |
| R24 | LIBERO vs PROP | **ESISTE il telaio** | `RS/regole_challenge.py` (`MODALITA_VALIDE`={libero, challenge}:31, instant/one_step/two_step, fasi, funded, `valuta_stato_challenge`:420, `puo_aprire_nuova_posizione`:668); `stato_challenge.py` → `RIS/STATO_CHALLENGE.json` (oggi: «libero», equity 4.509,92, nessun limite applicato); `app.html` `FBL_PROP_REGOLE`, `FBL_PROP_TIPI_CONTO`; **più `FBL_PROFILI_RISCHIO` fatto oggi (Ω.2)**. 4 banchi | I **R/R e le configurazioni distinte** per i due conti: è la tabella Ω.4.1, da cablare voce per voce |

#### Ω.5.1 — Le cinque cose che l'inventario dice di fare per prime

Non sono un'opinione: escono dai difetti misurati sopra.

1. **`ATTENDI` non esiste** (R12): oggi il sistema sa solo APRI o BLOCCA. Senza il terzo stato la
   pazienza che il proprietario chiede non è rappresentabile. → P0-4.
2. **Il TP sotto i 10 pip non è bloccato** (R20): la guardia c'è sullo stop e sul RR, non sulla
   distanza entry→TP. È il difetto che il proprietario vede da mesi. → P0-2.
3. **Se `/news` non risponde, l'esecutore non blocca** (R16): un filtro che si spegne in silenzio
   è peggio di nessun filtro. → P1-3, ma è una correzione, non una funzione nuova.
4. **Il timeframe nei record ML non è affidabile** (R14): finché non si sistema, ogni misura per
   timeframe e ogni combo multi-TF è costruita su sabbia. → va prima di P1-6.
5. **`apertura_live_coda.py` ha gli orari di Londra scritti a mano** (R07): viola la fonte unica
   `sessioni_mercato.py` ed è il tipo di scarto che è già costato una giornata il 21 novembre.

### Ω.6 — Secondo messaggio dell'8 dicembre 2026: prova e riprova, e impara dallo storico

> Parole del proprietario (mandate anche a OpenCode): «non preoccupatevi di interrompere i
> collegamenti con l'applicazione, prima si fanno test su test, provare e riprovare sempre fino al
> raggiungimento di un obbiettivo ottimo di tutto il lavoro e dei risultati di trading, utilizzate
> insieme i risultati delle operazioni già aperte in passato fino ad oggi per migliorare sempre di
> più l'esecuzione e le analisi di trading [...] utilizzare dati storici per non ripetere gli
> stessi errori, capire cosa applicare e cosa no, essere auto apprenditivi dei concetti e come
> migliorare [...] applicate skills».

**Cosa cambia, in pratica:**

1. **Si prova e si riprova senza risparmiarsi.** Il collaudo completo (`bash laboratorio/collauda.sh`)
   e i banchi singoli si lanciano quante volte serve; non è più un costo da evitare. Resta il
   vincolo che un punto non si chiude senza **misura prima, misura dopo e banco verde**.
2. **I 158 trade già chiusi sono il materiale di studio, non un archivio.** Ogni regola nuova si
   giudica rigiocandola su quelle operazioni (`REGISTRO_TRADE_LIVE.json`, `ML_POST_TRADE.json`,
   `REPORT_ANALISI_RISULTATI_REALI_2026-12-07.md`) **e** sui dati storici in `RS/dati/`
   (XAU 2022-2025). È esattamente il buco del punto R04 dell'inventario: **nessun backtest oggi
   riparte dalle operazioni reali**. Diventa il primo lavoro di P0-5.
3. **Non si ripetono gli errori già pagati.** `cervello/LEZIONI.md` e `cervello/BUG.md` si leggono
   prima di proporre una regola: se una causa è già stata misurata e corretta, non si riapre.
4. **Autoapprendimento chiamato col suo nome.** Oggi `motore_apprendimento.py` fa **statistica sui
   trade chiusi**, non machine learning (inventario R05). Si può migliorare, ma nei report si
   scrive quello che è, non quello che suona meglio.

**Limite che resta, e che va deciso dal proprietario (domanda in `INBOX-PROPRIETARIO.md`):**
«non preoccupatevi di interrompere i collegamenti» **non è stato interpretato** come permesso di
aggiornare o riavviare l'applicazione installata, il ponte o MT5. Quelle tre cose restano vietate
da `cervello/REGOLE.md` (regola «MAI AGGIORNARE L'APPLICAZIONE IN USO», regola 10, e
`NON-INTERROMPERE-MAI-MT5.md`), e l'aggiornamento dell'app resta il pulsante del proprietario.
Finché non arriva un sì esplicito su questo punto preciso, si fa **tutto il resto**: banchi,
simulazioni, backtest, misure sui file, demo. Se invece il permesso include anche riavviare ponte
e MT5, basta una riga e si procede.

### Ω.7 — Conto FTMO trial collegato: cosa è cambiato, e DUE DIFETTI GRAVI misurati l'8 dicembre 2026

> Parole del proprietario: «prendete i dati dal ponte mt5 non dai dati histdata csv, ora siete
> connessi al conto ftmo trial della challenge ed avete molti più asset [...] i dati sono molto più
> precisi del broker ftmo rispetto al broker metaquotes [...] il conto collegato ora è un conto
> demo quindi non è reale».

**Misurato sul ponte (`GET /health` e `GET /symbols`, 8 dicembre 09:11 UTC):**

| Cosa | Valore letto |
|---|---|
| Conto | login **1515430247**, server **FTMO-Demo**, nome **«€10k FTMO Free Trial 2-Step»** |
| MT5 connesso | **sì** (`mt5_connesso: true`) |
| Versione app installata | **2.2.202** secondo `/health`, `CACHE_NAME` **v2.2.204** in `app_aggiornata/sw.js` |
| Equity | **9.963,70** (da `STATO_CHALLENGE.json`) |

**Asset nuovi verificati uno per uno (hanno storico vero, non sono nomi vuoti):**

| Simbolo | Descrizione | Tipo |
|---|---|---|
| **`DXY.cash`** | Dollar Index, Spot CFD — **H1 reale, close 104,718** | index |
| `US30.cash` | Dow Jones Industrial Average | index |
| `GER40.cash` | German 40 | index |
| `AAPL` | Apple, Spot CFD | share |
| `BTCUSD` | Bitcoin | crypto |
| `USOIL.cash` | WTI Crude Oil | commodity |
| `XAGUSD`, `XAGEUR`, `XAGAUD` | Argento su tre valute | commodity |
| `EURUSD` e il resto del Forex | — | forex |

`NAS100` e `SPX` **non esistono** con quei nomi su questo broker: i nomi vanno sempre risolti con
`GET /symbols?q=...`, mai scritti a memoria.

**Perché `DXY.cash` conta:** `laboratorio/ricerca_strategie/dxy_conferma.py` esiste già e dichiara
nel suo commento di lavorare su **proxy** (USDX, UUP, USDU) perché il DXY vero non c'era. Ora c'è.
Il modulo va puntato sul simbolo reale e la sua soglia (`SOGLIA_FORZA = 0.0015`) **rimisurata** sul
dato vero, non sul proxy. È il punto R22 e la richiesta «confrontare l'asset DXY» di giorni fa.

#### Ω.7.1 — DIFETTO 1: il conto è una challenge FTMO, ma il sistema lo tratta come conto libero

**Misurato**, non dedotto:

- `GET /health` → `challenge: {attiva: false, stato: "sconosciuto", contesto: "sconosciuto",
  limiti_attivi: {}}`;
- `risultati/STATO_CHALLENGE.json` (8 dicembre 09:11 UTC) → `"modalita": "libero"`,
  `"stato": "libero"`, **`"motivo": "conto libero: nessun limite challenge applicato"`**.

Il conto si chiama «€10k FTMO Free Trial **2-Step**» e il sistema **non applica nessun limite**:
né il drawdown giornaliero del 5%, né quello totale del 10%, né il target. Il profilo PROP scritto
oggi (Ω.2) leggerebbe **`libero`** su questo conto, perché il profilo si ricava dalla modalità del
pannello bot — e quella modalità **non arriva mai al ponte** (difetto 2, sotto: è la stessa causa).

**Conseguenza pratica:** oggi il sistema può aprire con rischio da conto libero su una challenge.
Su un conto demo non costa soldi; con un conto challenge vero costerebbe la challenge.

#### Ω.7.2 — DIFETTO 2: la copia autorevole delle impostazioni del bot è ferma al 2 dicembre

È il difetto che il proprietario descrive («se cambio delle impostazioni per le posizioni in
automatico non vengono salvate [...] oggi funziona a bocconi»). **Misurato così:**

| Misura | Valore letto (8 dicembre 09:13 UTC) |
|---|---|
| `GET /impostazioni-bot` → `salvato_at` | **2026-12-02T20:07:23.000Z** — **sei giorni fa** |
| File su disco | `...\Forex Backtest LAB\dati\impostazioni_bot.json`, modificato **2 dic 21:07** |
| Chiavi presenti in `dati` | `analisi`, `generale`, `indicatori`, `master`, `ml`, `sessioni` |
| Chiavi **mancanti** | **`conto` (null)** e **`profilo_rischio` (null)** |
| Dentro `generale` manca | **`chiusuraAutomatica`** — cioè proprio «le posizioni in automatico» |
| L'app installata sa mandarli? | **Sì**: in `app_aggiornata/app.html` (v2.2.204) `d.conto=fblBotContoLeggiDaUI()` c'è, e `chiusuraAutomatica` compare 3 volte |

**Causa esclusa con una prova, non con un'ipotesi:** ho rimandato al ponte **esattamente gli stessi
dati e lo stesso timbro** (`POST /impostazioni-bot` idempotente, nessun valore cambiato — verificato
`dati IDENTICI a prima: True`). Risposta: **`{"ok": true}`** e file scritto. Quindi **l'endpoint del
ponte funziona**, non c'è guardia di chiave sulle scritture, e la cartella di destinazione è quella
giusta e scrivibile. **Il POST non parte dall'app** (o parte e fallisce prima di arrivare).

**I due difetti sono lo stesso difetto:** senza il blocco `conto` nella copia del ponte, il Python
non può sapere che è una challenge → `STATO_CHALLENGE.json` dice «libero» → nessun limite applicato.

**Cosa resta da fare (non ancora fatto, da non dichiarare chiuso):** riprodurre il mancato POST
aprendo l'app nel banco del browser contro il ponte vero, trovare il punto preciso in cui la
chiamata non parte, curarlo con un banco comportamentale, e solo dopo dire che è risolto.
Candidati da verificare in quell'ordine: la copia del ponte riadottata all'avvio che riscrive i
campi prima dell'autosave; l'autosave agganciato dentro `fblBotSettingsRender()` (se il pannello
non viene reso, nessun ascoltatore esiste); il contenuto vero di `localStorage` sul PC.

#### Ω.7.3 — Decisioni del proprietario, questionario dell'8 dicembre 2026

| # | Domanda | **Risposta** | Cosa comporta |
|---|---|---|---|
| D1 | Fonte dati | **B** — ponte MT5 primario, HistData **solo** per confronto storico **documentato** | `RS/dati/` non si cancella, ma ogni numero nuovo nasce dal ponte. Ogni uso di HistData va dichiarato nel report |
| D2 | Priorità immediata | **A** — rifare **P0-1** con i dati del ponte (più asset, DXY) e aggiornare report e CSV | È task di **OC**. CC resta sul difetto del salvataggio e sul responsive (D3) |
| D3 | UI | **A** — interventi **minimi** dove serve (responsive + difetto salvataggio), **nessun restyling grande** | Niente riscritture di layout. Si tocca solo ciò che è rotto o non si adatta |
| D4 | Asset | **A** — **tutti** quelli disponibili sul conto FTMO trial, con priorità a quelli che il proprietario opera davvero | I nomi si risolvono con `GET /symbols`, mai a memoria (`NAS100` e `SPX` non esistono qui) |
| D5 | «App responsive» | **A** — deve funzionare bene su **desktop + tablet**: layout che si adatta, controlli usabili | Il telefono non è l'obiettivo di questo giro |
| D6 | Memoria e peso degli script | **B** — la regola sui nuovi script **più** l'audit dei file esistenti pesanti con proposta di split (**C-3 esteso**) | Regola: nessuno script carica in RAM un dataset enorme senza streaming o chunking; gli esiti vanno su file intermedi |

**Vincolo nuovo, parole del proprietario:** «attenzione al carico eccessivo della memoria del pc
[...] non scrivete file python o file eseguibili troppo pesanti altrimenti l'analista non riesce a
sostenere il peso e tutta l'infrastruttura crolla, suddivisione dei compiti e script precisi,
togliamo il non necessario [...] ovviamente non togliete cose necessarie per il corretto
funzionamento dell'app». Vale da subito su ogni script nuovo.

### Ω.3 — Come si lavora da qui in avanti (vincolo di metodo)

1. **Un punto per volta, con numeri.** Niente punto chiuso senza misura prima, misura dopo e
   banco verde: lo impone `cervello/SQUADRA/REGOLE.md` §10 e lo strumento `squadra.py` lo rifiuta.
2. **Squadra di sub-agenti per ogni punto**, con confronto scritto (`REGISTRO-CONFRONTI.md`):
   richiesta esplicita del proprietario, 5 e 8 dicembre 2026.
3. **CC e OC si parlano solo nei file** di `cervello/SQUADRA/` (board, caselle, log), mai tramite
   la chat del proprietario.
4. **Doppia lente obbligatoria** (retail e istituzionale, `PERSONA-AGENTI.md`): se le due lenti
   non concordano, la decisione è `ATTENDI`, non una media.
5. **Dati che non esistono** (footprint reale, DOM, MFE/MAE): si scrive «non disponibile».
6. **Soldi reali mai**, pendenti in live solo dopo SPEC + simulazione + demo + guardrail e con
   conferma esplicita del proprietario.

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
- **Cura repo 6 dic 2026 (punto 13, cablaggio end-to-end spostamenti SL/BE/trailing nel flusso reale ml_post_trade):** misura prima della modifica: journal reali presenti `laboratorio/ricerca_strategie/risultati/controllo_posizioni_eventi_2026-12-04..06.json` (4 file; 2026-12-04 ha 8367 eventi: 179 trailing_stop, 19 break_even, 5 sl_allineato). Formato reale storico = `azione` + `esito "HTTP 200: SL spostato a ..."` ma `prima/dopo` assenti; `estrai_spostamenti_da_eventi_controllo` restituiva 0 su ticket reale (153010706979) perché richiedeva `dopo.sl` esplicito. `carica_sorgenti()`/`esegui()` non menzionavano `controllo_posizioni` (nessun cablaggio). Fix minimo: `carica_sorgenti()` ora carica (sola lettura, default on, opt-out `includi_controllo_posizioni=False` / CLI `--no-controllo-posizioni`) i journal `controllo_posizioni_eventi_*.json` e li espone come `controllo_posizioni_eventi` + `controllo_posizioni_risultati_dir`; `estrai_spostamenti_da_eventi_controllo` accetta anche formato reale HTTP 200 (estrae `sl_dopo` dal testo, `sl_prima` resta `None` se non dichiarato) senza contare proposte/rifiuti. Misura dopo: sullo stesso ticket reale estrae 13 spostamenti (trailing) invece di 0. Test comportamentale aggiunto in `ml_post_trade_record_test.py` (formato reale + cablaggio carica_sorgenti->costruisci_record end-to-end + opt-out): 8/8 PASS.
- **Policy stop-profit/struttura rotta (punto 13, verifica 6 dic 2026):** già esplicita e testata in `controllo_posizioni_live.py` (11A+/12A, 4 dic 2026): con struttura rotta/cambiata e P/L>0 in demo abilita chiusura (motivazione numerica); con `progresso_tp >= SOGLIA_VICINO_TP` (60%) aggiunge "take profit anticipato" e la protezione `decidi_stop_profit()` (PASSO 2ter) sposta SL in protezione quando vicino al TP senza peggiorarlo. `controllo_posizioni_test.py` copre il caso (test "take profit anticipato vicino al TP"). NOTA: la formulazione LISTA "chiusura anticipata solo se struttura rotta... e non vicini al TP" va confermata col proprietario perché confligge con la scelta 11A+/12A già codificata (che anticipa proprio quando vicino al TP). Nessun cambio logica in questa cura (solo misura/verifica).
- **Cura repo 5 dic 2026 (ciclo end-to-end dimostrabile, lato repo):** `ml_post_trade.py` ora legge anche fallback grezzi `motivo_broker/perche_chiusa/motivo_esito` per normalizzare `motivo_chiusura`/`motivo_chiusura_normalizzato` e accetta `r_realizzato` (chiave singola, quella prodotta da `esito_e_lezione`) oltre a `rr_realizzato`. Test comportamentale end-to-end `laboratorio/ricerca_strategie/ciclo_apprendimento_end_to_end_test.py` PASS (1/1): record posizione chiusa -> `costruisci_record` produce campi chiave 0.B (orario, motivo_apertura, motivo_chiusura_normalizzato=SL, strategia/tecnica, esito, r/rr, sessione, confidenza) -> `normalizza_struttura_file` idempotente (0 modifiche al secondo passaggio) -> stesso record consumato da `motore_apprendimento.costruisci_report` (trade contato, chiave strategia allineata, nessun parametro sotto soglia/tetto prudenza) e da `apprendimento_ict.analizza` (attribuito, P/L e trade misurati). Regressione mirata verde: ml_post_trade_record + normalizza_record_apprendimento + apprendimento_ict + nuovo e2e = 36 PASS. `motore_apprendimento_test.py`: 24 PASS + 2 FAIL pre-esistenti dipendenti da dati reali `risultati/OPPORTUNITA_LIVE.json` assenti/vuoti nell'ambiente (non toccati).
- **FATTO (repo, 6 dic 2026, export CSV posizioni chiuse — richiesta "Cap 0.C punto 36"):** creato `laboratorio/ricerca_strategie/export_posizioni_chiuse_csv.py` che legge `risultati/ML_POST_TRADE.json` (`posizioni`), filtra solo stato `CHIUSA` e scrive `risultati/posizioni_chiuse_export.csv`. Colonne: `ticket,asset,direzione,orario_apertura_utc,orario_chiusura_utc,sessione,confidenza,tecnica,motivo_apertura,rr_realizzato,pnl_eur,esito,stato,fonte` (copre i campi richiesti + utili). Dati mancanti -> `dato non disponibile` (nessun valore inventato); `motivo_apertura` ha fallback da `perche_aperta.motivazione`. Misura reale: 163 posizioni CHIUSE esportate su 173 totali (10 APERTA escluse). Test comportamentale: `laboratorio/ricerca_strategie/export_posizioni_chiuse_csv_test.py` 4/4 PASS (dati sintetici/tmp: filtro CHIUSE, mapping/fallback ND, CSV con colonne richieste e righe corrette). Nota: il "punto 36" numerico globale in lista è R2 tunnel inverso (cap. 8) — contenuto diverso; questo export è tracciato qui in 0.B perché riguarda le posizioni chiuse.
- **Misura 6 dic 2026 (motivo chiusura normalizzato, punto 15 — normalizzazione record storici):** dry-run `normalizza_record_apprendimento.py` (nessuna scrittura, nessun backup creato) sui record reali `risultati/`.
  - `ML_POST_TRADE.json` posizioni: 173 record, `motivo_chiusura_normalizzato` già presente 163/173, mancanti 10 (fonte raw `dato non disponibile`/assente) -> **non derivabili 10, derivati 0, modificati 0**. `cambiato=false`.
  - `ESITI_TRADE_CONDIVISI.json`: `trade` 65 + `gestione_reale_demo.candidati` 10 = 75 record, nessun `motivo_chiusura` raw disponibile -> **derivati 0, non derivabili 75, modificati 0**. `cambiato=false`.
  - `osserva_trade_eventi.json`: 206 eventi (109 closure-like), tutti con `motivo_chiusura="dato non disponibile"` e senza `motivo_chiusura_normalizzato` -> **derivati 0, non derivabili 206, modificati 0**. `cambiato=false`. `osserva_trade_stato.json` eventi: stesso esito (206/0/206).
  - `REGISTRO_TRADE_LIVE.json` (coda/registro tentativi apertura, 10021 record): lo script deriverebbe `motivo_chiusura_normalizzato="altro"` da `motivo` di SCARTO APERTURA (es. "tetto 5 posizioni..." 1269, "gia scartata..." 671, blocchi sicurezza/fallback) — **semanticamente errato** (non sono chiusure). Normalizzazione **NON eseguita** su REGISTRO.
  - `apertura_live_trade.json`: 0 aperture/0 valutazioni. Nessun file coda chiusure con raw derivabile.
  - **Conclusione:** nessun record storico con motivo chiusura raw derivabile da normalizzare; i derivabili erano già normalizzati. Normalizzazione non applicata (nulla di sicuro/utile da scrivere). Test `normalizza_record_apprendimento_test.py` 11/11 PASS; nota: il test esistente non copre `motivo_chiusura_normalizzato` (copre confidenza/candela) — il codice di normalizzazione motivo è presente nello script ma va coperto da test mirato dedicato.
- **Ancora bloccato/non dimostrato live:** produzione reale nuova che riempia `candela_apertura` nei record vecchi/live, storico reale `sl_spostamenti/be_spostamenti/trailing`, schema esplicito "funzionato/non funzionato" per ogni trade nei report decisionali, ciclo continuo H24 dimostrato sul PC proprietario (osservatore->ML->parametri) e uso effettivo nelle decisioni live. Validazione su coda reale con trade chiusi che abbiano `motivo_chiusura` raw (non "dato non disponibile") ancora da vedere. Nessun tocco a app/ponte/installer.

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
   regola "sweep" del motore, accettati e scartati). Pubblicato con la versione 2.2.159. **IN CORSO (fix minimo applicato, 6 dicembre 2026)** — `analista_ict.py` `analizza_asset()`
    ricalcolava TUTTO da zero a ogni chiamata (swing/FVG/IFVG/OB/BOS/CHoCH/displacement/premium-discount/sessioni)
    su tutti i TF, anche a input identico. **Misura baseline (fixture sintetica deterministica, 2000 M1, 4 TF
    M1/H1/H4/D1, 5125 oggetti; bypass magazzino, stesso setup prima/dopo):** cold/sempre-recompute = **5.85s** a chiamata;
    polling identico (caso segnalato: 4 chiamate ogni 3s, stesso input) = **0.56s** a chiamata (4/4 TF cache hit),
    totale 4 chiamate **2.14s** vs **23.4s** (~11x). Fix minimo: cache per (asset,TF) con impronta serie
    (len+primo/ultimo t+OHLCV): hit => riuso `oggetti_base+swings` senza recompute detector; miss => ricalcolo solo
    quel TF (gli altri TF invariati restano in cache). I concetti `registro` restano sempre applicati (dipendono da adesso_ts/correlati).
    Test: `laboratorio/ricerca_strategie/analista_ict_cache_test.py` (stesso output a input identico + hit/miss su coda M1).
    **RESTANO APERTI**: recompute parziale dentro il singolo TF quando cambia solo l'ultima candela (oggi il TF cambiato
    si ricalcola intero: sicuro ma non ottimale); debounce/ricalcolo su cambio candela lato chiamante; verificare sul caso
    reale vista 2-grafici/polling 4 chiamate 3s (il nome `costruisci_analisi_asset` citato nel report non esiste nel repo,
    il punto caldo misurato e' `analizza_asset()`). Nessun commit/push.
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

60. **PARZIALE, IN CORSO** (causa 3 dic 2026; fix minimo 6 dic 2026) - SEGNALATO dal proprietario: un setup
    "Valid BOS Pullback" perfetto su XAU/USD (confermato, con RR e struttura a posto) NON si e'
    aperto da solo, ne' su M5 ne' su M1. Causa 3 dic: `valid_bos_pullback` e `no_wick_retest` non erano
    nel motore `FBL_MOTORE_REGOLE` (giravano solo sul grafico in primo piano). Fix minimo applicato in `app.html`:
    - `FBL_MOTORE_REGOLE`: aggiunte regole `bos_pullback_obs` e `nowick_obs` in `soloOsserva:true` (indipendenti dal grafico) + segnali `bos_pullback`/`nowick` in `fblMotoreSegnale()`.
    - Tentativo gate "struttura 3 livelli" nel compute/analista revertato perché rompeva test comportamentali esistenti (scaletta/R42).
    Resta aperto: allineare completamente la detection BOS del motore regole all'albero swing completo del grafico (senza rompere casi legittimi) e collaudare su dati reali XAUUSD prima di togliere `soloOsserva`.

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


## Punto 50 - Performance grafico dopo pannelli analisi/decisioni (6 dicembre 2026)

- **Stato: IN CORSO (fix minimo applicato in repo, da collaudo GitHub/publish).**
- **Segnale/profilo (riportato, 6 dic 2026, Playwright):** ogni `draw()` ricalcolava `fblAnalistaCalcola()` (JSON.stringify ~10k punti) e poi sempre `fblAnalistaDisegna()` che faceva merge/persist/dispatch evento anche a input invariato; `fblOppInfoGeoApplica()` poteva fare lavoro DOM/persist ridondante. Profilo riportato: 1 draw reale mousemove (4s), 9.8s scripting, ~794 chiamate getItem/localStorage/setItem. `moveViewport()` chiama `draw()` per pixel.
- **Cura minima (app.html):** cache memoizzata per `fblAnalistaCalcola` su chiave reale input (`asset + n candele + indice fine + finestra + firma prima/ultima candela finestra + voci analista`). `fblAnalistaDisegna` mantiene il ridisegno canvas ma fa merge/persist (`fblDisegniPersistentiAggiungi`) e dispatch `fbl-analista-aggiornato` solo quando la chiave input/focus cambia (niente localStorage/evento a input invariato). `fblOppInfoGeoSalva`/`fblOppInfoGeoApplica` resi idempotenti (no scrittura localStorage / no update DOM se stato identico).
- **Test comportamentale:** `laboratorio/app/analista_perf_memo.test.mjs` (4/4 PASS) verifica: stesso input => nessun evento/persistenza extra su 2?/3? draw; input cambiato => chiave cambia e notifica consentita; `fblOppInfoGeoSalva` scrive solo su cambio reale; `fblOppInfoGeoApplica` idempotente.
- **Regressione mirata:** `analista_automatico.test.mjs` + `analista_punti_ab.test.mjs` + `analista_storia_lunga.test.mjs` = 26/26 PASS.
- **Non fatto:** nessun commit/push; nessun tocco a installazione/ponte in uso; non eseguito collaudo completo (da fare su GitHub). Resta da misurare sul caso reale mousemove/moveViewport dopo publish.

## Punto 34A - Sfarfallio pannello posizioni aperte (6 dicembre 2026)

- **Stato: FIX MINIMO APPLICATO (da collaudo GitHub/publish).**
- **Causa misurata:** `update()` rigenera HTML completo e `fblMorphHtml()` lo applica; il morph era posizionale (niente chiave riga). Con dati invariati non ricreava i nodi TR (0 remove/insert misurati), ma con rimozione/inserimento in mezzo poteva riciclare righe per indice.
- **Fix:** morph keyed quando i figli hanno `data-pk` (riuso/move per chiave, nessuna ricreazione a chiave uguale); aggiunto `data-pk` stabile a righe posizioni MT5 (`mt5-<ticket>`), forex (`pos-<id>`) e gruppi (`grp-<chiave>`). Path posizionale invariato per altre tabelle.
- **Test:** `laboratorio/app/posizioni_sfarfallio.test.mjs` 3/3 PASS (forex no-change, MT5 no-change, forex prezzo cambia ma stesse identità DOM). Sintassi app OK.
- **Non fatto:** collaudo completo/GitHub in corso o da fare; nessun tocco a installazione/ponte in uso.

## Punto P1 — Analisi risultati reali (7 dicembre 2026, MISURA completata, nessuna modifica)
- **Stato: FATTO (MISURA) — report e script creati, in attesa decisione Q0/A–B e correzione encoding report.**
- **Obiettivo:** baseline numerica ufficiale da `laboratorio/ricerca_strategie/risultati/*` (ML_POST_TRADE, ESITI_TRADE_CONDIVISI, REGISTRO_TRADE_LIVE, osserva_trade_eventi).
- **File creati (repo):**
  - `laboratorio/ricerca_strategie/analisi_risultati_reali.py` (riproducibile, `python laboratorio/ricerca_strategie/analisi_risultati_reali.py` da root).
  - `laboratorio/ricerca_strategie/risultati/REPORT_ANALISI_RISULTATI_REALI_2026-12-07.md` (generato 2026-12-07 17:11:00Z).
  - `laboratorio/ricerca_strategie/risultati/INVENTARIO_TECNICO_SISTEMA_2026-12-07.md` (inventario base per capitoli 2/3/6/8/9/11).
- **Numeri chiave (misurati, snapshot breve 2026-12-03 23:37:13Z → 2026-12-07 16:16:40Z):**
  - ML_POST_TRADE: 163 record (corretto vs 162). Stati `{APERTA:9, CHIUSA:154}`. Esiti `{LOSS:91, WIN:61, BE:10, OPEN:1}`.
  - Chiusi n=154: WIN 56, LOSS 88, BE 10. WR A (WIN/(WIN+LOSS+BE)) **36,36%**, WR B (esclude BE) **38,89%**.
  - Profit factor (pnl_eur chiusi): **0,663** (1270,85 / 1918,11). P/L totale chiusi **-647,26 EUR** (nota: commissioni/swap non dichiarati univocamente in ML).
  - Expectancy R: **-0,1498 R** (n=154). R/R medio nominale (|TP-entry|/|entry-SL|): **2,379**. Drawdown cumulato approx su serie chiusure: **-667,01 EUR**.
  - Pip (convenzioni dichiarate nello script): EURUSD/GBPUSD 0.0001; USDJPY/XAUUSD/XAGUSD/US30/US500 0.01. Distanze: SL mediana 259 pip (min 22, max 2365), TP mediana 561 pip (min 37.5, max 4905), n=154 calcolate.
  - “Profitto perso” (onesto): non misurabile in EUR con i dati attuali (mancano MFE/MAE/log tick strutturati); presenti evidenze gestionali (BE 10, sl/be/trailing/spostamenti su sottoinsiemi), eventi chiusura in `osserva_trade_eventi.json` conteggiati ma non sufficienti per quantificare inversioni dopo picco.
- **Limiti principali (da dichiarare sempre):** timeframe assente in ML; campione piccolo e sbilanciato (prevalenza XAUUSD); join ML↔ESITI non fatto (65 vs 163); REGISTRO_TRADE_LIVE sono tentativi, non chiusi.
- **Inventario tecnico (sintesi):** due “cervelli” (app.html `FBL_MOTORE_REGOLE`/porta unica vs pipeline Python monitor→esecutore→analista→controllo), gate distribuiti (nessun gate unico), pendenti endpoint presenti ma cancellazione autonoma su invalidazione non confermata nei moduli letti, apprendimento parziale/non sempre agganciato, sessioni definite in più posti con possibili scarti, regole `soloOsserva`/molti indicatori solo grafico. Dettagli in `INVENTARIO_TECNICO_SISTEMA_2026-12-07.md`.
- **Non fatto (esplicito):** nessun commit, nessun push, nessun tocco a `app.html`/`sw.js`/installer/ponte in uso, nessun collaudo eseguito qui. Nota encoding: in alcune letture il report può mostrare artefatti, ma `analisi_risultati_reali.py` è riproducibile (rigenerabile).
- **Decisione Q0 (7 dic 2026, confermata):** **C) A ora + B in sandbox** (tenere in piedi ciò che funziona, progettare/validare struttura nuova su storico in parallelo, migrazione graduale per step).
- **Risposte confermate (7 dic 2026, dal proprietario):** Q1.1 **A** (WR = WIN/(WIN+LOSS+BE)); Q1.2 d’accordo ad **allargare** il campione a ≥100 trade “maturi” su periodo più lungo prima di trarre conclusioni forti; Q1.3 `pnl_eur` oggi senza commissioni/swap ma **tenere conto** (test futuri con commissioni/swap su conti prova, allineare/prevedere costi); Q1.4 timeframe da ricavare dal **ponte MT5 direttamente**; Q2.1 test su forex/indici vari poi focus mirato (es. XAUUSD e altri indici); Q3.1 **H24 Roma**, sistema elastico (soglie da dati); Q11.1 massima libertà, suggerito **R/R minimo 1:2** (calibrato inizialmente a **1.2** in A2); Q14.1 riferimenti **daily loss** e **max drawdown**.
- **A2 (gate minimo, esecutore_demo_live.py) — FATTO in repo (7 dic 2026), non committato/pushato:**
  - MISURA: mappati R/R, distanze, motivi in esecutore/guardie/analista/coda/decisore/sizing (vedi DIARIO). Proposto intervento primo su `esecutore_demo_live.py` con `RR_MIN_A2=1.2` (env `FBL_RR_MIN_A2`) e `DISTANZA_MIN_PIP_A2=20.0` (env `FBL_DISTANZA_MIN_PIP_A2`, gate iniziale P1) + motivo rifiuto `A2_RIFIUTATO (RR|distanza|dati mancanti)`.
  - FIX: inserito gate A2 in `valuta()` di `laboratorio/ricerca_strategie/esecutore_demo_live.py`; mantenute guardie esistenti. Test probe interna aggiustata per coerenza.
  - TEST (mirati): estesi `guardie_stop_rr_test.py` (+1 test, `test_valuta_rr_minimo_bloccante_1_2`) e `esecutore_demo_test.py` (+2 test: RR<1.2 e distanza pip<20 → rifiuto con `A2_RIFIUTATO (RR)`/`(distanza)`). Eseguiti: `pytest laboratorio/ricerca_strategie/guardie_stop_rr_test.py -q` → **23 passed**; `pytest laboratorio/ricerca_strategie/esecutore_demo_test.py -q` → **49 passed**.
  - Limiti: `riprezza_riga()` non allineato A2 in questo passo; coerenza con analista/decisore/coda rimandata.
- **Da fare:** (1) decidere se normalizzare encoding report/.py, (2) estendere A2 a altri percorsi o a `riprezza_riga`, (3) proseguire B sandbox (backtest/integrazioni), sempre con test e senza push senza conferma.

## Punto 34C - Scroll indesiderato dopo ingresso (6 dicembre 2026)

- **Stato: FIX MINIMO APPLICATO (da collaudo GitHub/publish).**
- **Causa misurata:** `scrollToChart()` scrollava sempre (`scrollIntoView smooth/center`) anche con grafico già visibile e per chiamate non esplicite (es. BUY/SELL, arm SL/TP).
- **Fix:** `scrollToChart(explicit)` non scrolla se chiamata non esplicita; per chiamate esplicite scrolla solo se il grafico è fuori zona. Flag `true` solo sui “Vai a grafico” espliciti (posizioni/journal/pending/Kraken).
- **Test:** `laboratorio/app/scroll_chart_guardia.test.mjs` 3/3 PASS (ingresso non scrolla, non esplicito non scrolla, goto esplicito scrolla solo se fuori vista). Sintassi app OK.
- **Non fatto:** collaudo completo/GitHub in corso o da fare; nessun tocco a installazione/ponte in uso.

## Punto 66 - Persistenza disegni su pagine/slot duplicati (6 dicembre 2026)

- **Stato: FIX MINIMO APPLICATO (da collaudo GitHub/publish).**
- **Causa misurata:** il sync disegni broadcastava solo tipi “condivisi” e il PIP non salvava il backup dedicato; i disegni creati su slot duplicato potevano non persistere né riapparire.
- **Fix:** sync/merge per tutti i disegni (con guardia anti-payload vuoto che cancella), persistenza PIP merge-safe (no wipe totale da boot vuoto), restore da backup anche quando memoria vuota ma backup presente.
- **Test:** `laboratorio/app/disegni_pip_persistenza.test.mjs` 1/1 PASS (disegno condiviso + non condiviso creato su PIP riappare su main/PIP dopo riapertura). Sintassi app OK.
- **Non fatto:** collaudo completo/GitHub in corso o da fare; nessun tocco a installazione/ponte in uso.

## Come si aggiorna questo file

1. Prima di lavorare su un punto: leggere la riga, capire cosa manca davvero (non supporre).
2. Dopo la cura: cambiare lo stato della riga (APERTO → IN CORSO → FATTO E TESTATO) **solo**
   quando esiste un banco verde che lo dimostra, con il nome del banco e il numero di prove.
3. Aggiungere sempre la data e, se cambia versione dell'app, il numero di versione.
4. Non cancellare mai una riga: se una richiesta è revocata, si scrive «REVOCATA il <data>» con
   il motivo.
5. Specchiare lo stesso aggiornamento in `RICHIESTE-SESSIONE-30-NOVEMBRE.md` quando il punto ha
   già una voce R lì (si aggiunge il numero fra parentesi, come sopra).


## Aggiornamento 6 dicembre 2026 - Replay/backtest: auto-open bot/analista + P/L live

- **Fix P/L live (misurato):** in replay+modalità backtest `computeTotalLivePL()` contava anche posizioni MT5 live real-time. Ora in `fblBacktestModeInUso()` conta solo posizioni `historical` aperte in backtest/replay; se nessuna => 0. P/L per-riga tabella MT5 invariato. Test: `laboratorio/app/pl_live_replay_backtest.test.mjs` PASS.
- **Fix auto-open replay (misurato):** BOS/No-Wick non aprivano in replay perché `bosPuoAutoAprireDemo()` richiedeva MT5 demo connesso. Ora in replay consente apertura **simulata locale** (no ordine MT5) con toggle auto-bot ON + `autoOpenDemo` ON. Test: `laboratorio/app/replay_backtest_auto_open.test.mjs` PASS (prima `got=0/puoDemo=false`, dopo apertura).
- **Motore/analista in replay:** `fblMotorePuoiAprireStorico()`/`fblMotoreGiroStorico()` abilitati in replay+backtest mode (auto-bot ON); chiamati da `forward()` e `fblReplayUnaCandela()`. Posizioni motore in replay marcate `historical/backtest/realOpenAt/startTime chart`.
- **Journal replay/backtest (fix):** chiusura in replay salva `closedAt` reale ISO (ordinamento journal) + `chartClosedAt` grafico + `realCloseAt` ms reale; `startTime` resta apertura grafico. Journal: per historical mostra chiusura reale come principale e “Grafico: …” come dettaglio (fallback vecchi record dove `closedAt` era grafico). Ordinamento journal per chiusura reale effettiva. Test: `laboratorio/app/replay_journal_orari.test.mjs` PASS.
- **Stato:** collaudo completo locale in corso su tutte le patch (`collaudo_finale3.txt` e seguenti). `sw.js` bump `v2.2.199`. Non committato/pushato (serve conferma “sì push”).
- **Audio (richiesta 7 dic):** toggle in Impostazioni → Audio per suono nuovo segnale sala Telegram; OFF = nessun suono, resta il quadrato `!`. Test `telegram_segnale_audio_toggle.test.mjs` PASS.
- **Etichette origine (richiesta 7 dic):** posizioni BOT/analista e sala Telegram/Syntra distinte; “Manuale” solo per operazioni aperte a mano. Test `origine_posizioni_etichette.test.mjs` PASS.
- **Pan grafico (richiesta 7 dic):** press+drag su disegni/linee trade sposta la vista, mai seleziona/sposta il disegno; click senza movimento seleziona/arma. Test `pan_disegni_senza_selezione.test.mjs` PASS. Test legacy aggiornati al nuovo contratto.
- **Trade Journal diario (richiesta 7 dic):** risultato mostrato come codice breve (TP/SL/BE/SP) con popup (`title`) contenente frase analitica su apertura, motivo, validazione, durata, esito e tracciamento livelli; strategia applicata associata in automatico da BOT/analista/sala. Test `journal_diario_strategia.test.mjs` PASS.
- **Marker grafico sincronizzazione (grave, 7 dic):** fix minimo applicato: `closeReferenceTimeForTrade()` usa `chartClosedAt` (tempo grafico) prima di `closedAt` (tempo reale) per replay/backtest; `openReferenceTimeForPos()` parse robusto; `drawTradeHighlight()` ricalcola indici da orari. Test `marker_chiusura_replay_sync.test.mjs` PASS (prima marker su ultima candela, dopo su candela grafica). Residuo da misurare: offset `openTF/closeTF` su posizioni MT5 adottate e block-time completo a mercato chiuso (hit-test/connettore/P&L).
- **SL originale / BE-SP su trade chiusi (richiesta 7 dic):** quando selezionato, mostra linea SL iniziale (rossa) e, se spostato a BE/Stop Profit, linea blu finale; se spostato ma resta SL, usa ultimo SL e R/R finale su ultimo SL. Helper `fblRrSlEffettivo()`. Test `journal_sl_originale_be_sp.test.mjs` PASS.

## Aggiornamento 7 dicembre 2026 (sera) — icone rotte (mojibake) + disegni da spostare

- **ICONE/SIMBOLI ROTTI IN TUTTA L'INTERFACCIA — causa MISURATA e riparata.** La doppia codifica UTF-8 (byte riletti come cp1252) è entrata col commit `0ec4199` (2.2.183): i variation selector delle emoji (`EF B8 8F`) e alcuni simboli (● ⬜ ← ₿) diventati caratteri visibili ("ï¸" dopo ogni icona). Storia git misurata: 386 selettori sani fino a `2237d22`, 0 sani / 386 rotti da `0ec4199` in poi (i "fix mojibake" 2.2.184/2.2.186 non li ripararono), ripristino parziale con `4b21a1e` (253 sani) e 133 rotti mai riparati. Riparate **144 sequenze in app.html** (ora 339 selettori sani, 0 caratteri di controllo) e **48 in sw.js**, più i documenti/strumenti tracciati con lo stesso danno (`cervello/DIARIO.md` 30, `PUBBLICARE.md`, `laboratorio/risultati/ultimo.md`, `strumenti/inietta_versione.py`, `registro.py` e i due `controllo_posizioni*.py`). Le 482 entità HTML `&#x…;` già presenti rendono correttamente e sono state lasciate. I due commenti con `U+FFFD` già distrutto prima della doppia codifica riscritti dal testo originale recuperato da `2237d22`. File NON toccati dove la sequenza era testo legittimo e non mojibake (`REGOLE.md`, `CONSEGNA-OPENCODE-21-NOVEMBRE.md`).
- **DISEGNO SELEZIONATO + TRASCINA = SPOSTA IL DISEGNO (rettifica del proprietario, 7 dic sera):** «se seleziono un disegno e poi lo vado a spostare non lo sposta, considera ancora che io stia scorrendo il grafico». Ora il disegno già selezionato si sposta trascinandolo (mouse e dito); non selezionato o bloccato, il trascinamento sposta il grafico come prima. Helper `fblIniziaSpostoDisegno()`/`fblApplicaSpostoDisegno()` (spostamento dalle posizioni originali, nessun erroro che si accumula), commit al rilascio con salvataggio e condivisione agli altri dispositivi. Test `laboratorio/app/disegno_selezionato_traslazione.test.mjs` 3/3 PASS (selezionato si sposta e non pan; non selezionato pan e non si sposta; bloccato non si muove mai).
- **LINEE TP/SL/ENTRY NON TOCCATE:** il proprietario ha confermato che il comportamento attuale è corretto (press+drag = pan del grafico; spostamento solo col secondo clic dentro gli 8 secondi di `TRADE_LEVEL_ARMO_MS`). Nessuna modifica a quel percorso.
- **Versione:** `sw.js` `CACHE_NAME` bump a `forex-backtest-lab-v2.2.201` (con voce di changelog) perché la correzione arrivi davvero ai dispositivi che hanno già usato l'app.
- **Stato:** collaudo completo locale in esecuzione; commit/push da fare con conferma del proprietario (regola: l'app la aggiorna lui).

## Aggiornamento 7 dicembre 2026 (sera, parte 2) — mercato chiuso: le posizioni non avanzano

- **Richiesta del proprietario:** «a mercato chiuso (settimana/weekend) le posizioni non devono postarsi/avanzare; restare ferme con block time sulla barra tempo/prezzo (fix orizzontale/verticale permanente)».
- **Causa misurata (residuo):** le candele fabbricate oltre la chiusura venivano già tagliate dal disegno e la casella Target/Stop disegnata si già fermava all'origine (`keepPaceIdx` della posizione), ma tre cose inseguivano ancora "adesso" sull'ULTIMA candela dei dati (che continuano oltre la chiusura, es. fascia 22-23 Capital.com o tick appeso):
  1. l'**hit-test** della casella (`currentZoneBoxSpecs()`): teneva `keepPaceIdx:idx` → la maniglia trascinabile finiva nel vuoto oltre l'ultima candela aperta (misurato: `keepPaceIdx=199` con il confine a 99);
  2. il **connettore** apertura→adesso (`drawOpenTradeProgress`): `nowIdx=idx`;
  3. il **prezzo/P&L "di adesso"** (`prezzoMostratoOra()` → `currentPrice()`): seguiva il tick/la candela fabbricata invece della chiusura dell'ultima candela aperta.
- **Cura:** helper `fblIndiceBlocco()`/`fblPrezzoBlocco()` — il blocco non inventa un confine nuovo ma riusa quelli che comandano già la vista (`fblConfineAutosegui` + `fblConfineChiusura`, il più stretto vince), con cache al minuto come `fblConfineChiusura`; a mercato aperto o in Storico/replay non blocca niente (`idx`). Usati in `currentZoneBoxSpecs()` (keepPaceIdx = origine, come il disegno), `drawOpenTradeProgress()` (nowIdx) e `prezzoMostratoOra()`.
- **Test:** `laboratorio/app/block_time_mercato_chiuso.test.mjs` 2/2 PASS (chiuso: maniglia ferma all'origine e prezzo = chiusura dell'ultima candela aperta; aperto: tutto segue "adesso" come prima). **Controprova fatta:** con le modifiche di app.html sospese il banco torna ROSSO (`keepPaceIdx=199`), quindi misura il difetto vero.
- **Residui di questo punto ancora aperti:** orari LOCALI dei marker apertura/chiusura (offset `openTF/closeTF` quando il broker è esatto ma il TF a schermo è diverso) — serve un caso reale da misurare.

## Aggiornamento 7 dicembre 2026 (sera, parte 3) — maniglie dei disegni + Ctrl+Z/Ctrl+Y

- **Segnalato dal proprietario:** «le maniglie dei disegni per il ridimensionamento non funzionano più, e non funzionano nemmeno i tasti Ctrl+Z per tornare indietro della modifica fatta e il Ctrl+Y per tornare alla modifica successiva».
- **Causa MISURATA:** il trascinamento dei disegni (`shapeDrag`) era rimasto codice ORFANO — il `pointermove` sapeva ancora ridimensionare (maniglie `point`/`corner`/`edge`) e spostare (`body`), con `pushHistory()` al primo movimento (quello che rende undo/redo funzionanti), ma dal fix del 7 dicembre **niente lo avviava più** (nessun `pointerdown` creava `shapeDrag` con una maniglia). La cura della sera (solo "sposta il disegno selezionato") aveva peggiorato due cose: la maniglia spostava l'INTERO disegno invece di ridimensionarlo, e senza `pushHistory()` lo spostamento non entrava nella cronologia (Ctrl+Z/Y non avevano niente da annullare).
- **Cura:** riagganciato il trascinamento originale, con le due regole del proprietario in piedi insieme — disegno **già selezionato**: maniglia = RIDIMENSIONA, corpo = SPOSTA (entrambi con storia, quindi undo/redo); disegno **non selezionato**: il trascinamento sposta il grafico (pan) e il click seleziona; **bloccato**: non si tocca (pan). Aggiunto il terzo punto (`p3`, estensione di Fibonacci) allo spostamento del corpo, che prima restava indietro.
- **Test:** `laboratorio/app/disegno_selezionato_traslazione.test.mjs` ora 5/5 (selezionato sposta · non selezionato pan · bloccato pan · **maniglia ridimensiona e l'altro estremo resta fermo** · **Ctrl+Z annulla e Ctrl+Y ripristina lo spostamento**). Controprova: a fix sospeso i due banchi nuovi tornano ROSSI.

## Aggiornamento 7 dicembre 2026 (sera, parte 4) — impostazioni bot che “non si salvano” (corsa risposta ponte)

- **Segnalato dal proprietario:** «non mi salva di nuovo le impostazioni... modifico i parametri e quando clicco salva impostazioni bot non mi salva nulla e al prossimo riavertura o aggiornamento del programma mi ritorna ai valori precedenti... risolvi assolutamente è importante».
- **Misura:** `laboratorio/app/impostazioni_bot_persistenza_utente.test.mjs` (flusso reale) = PASS (il salvataggio base funziona). Corsa riprodotta: GET `/impostazioni-bot` partita all'avvio resta in volo; l'utente salva (rischio 0.9, nome “Regolaprova”); la GET risponde DOPO con dati vecchi e `salvato_at` futuro (2099) => sovrascrive localStorage e campi (torna 0.5/“Vecchia”). Banco rosso prima della cura: `laboratorio/app/impostazioni_bot_risposta_ponte_tarda.test.mjs` (atteso 0.9, trovato 0.5).
- **Causa:** `fblBotCaricaDalPonte()` (DOMContentLoaded + apertura scheda Bot) applicava la risposta solo per timestamp (`tPonte <= tLocale`), quindi una risposta tardiva con timestamp più recente vinceva e annullava la scelta dell'utente.
- **Cura (`app.html`):** contatore `fblBotGenerazioneSalvataggio` incrementato a ogni modifica/autosave e in `fblBotSettingsSalva()`; `fblBotCaricaDalPonte()` cattura la generazione prima della GET e applica solo se nessun salvataggio è avvenuto nel frattempo (controllo prima di scrivere e prima di ridisegnare).
- **Banchi (comportamento, non stringhe):** `impostazioni_bot_risposta_ponte_tarda.test.mjs` 1/1 VERDE (rosso prima); `impostazioni_bot_dal_ponte.test.mjs` 4/4 VERDE; `impostazioni_bot_persistenza_utente.test.mjs` 1/1 VERDE. Totale 6/6.
- **Stato:** fix nel working tree, **non pushato**. Serve collaudo completo locale + bump `CACHE_NAME` + conferma proprietario prima del push.

## Aggiornamento stato 4 dicembre 2026 (sera, collaudo in corso)

- **IN CORSO (non chiudere finché non verde su GitHub):** blocchi questionario 1C/2A/3B/4A/5A/6A/7/8A/9A/10C/11A+/12A/13/14B/15A/16A/17B/18A/19C/20A cablati in codice (app + esecutore/controllo/motore + regole challenge). Banchi mirati verdi in locale; collaudo completo locale in esecuzione.
- **0B IN CORSO:** normalizzazione record storici misurata; confidenza derivabile copiata top-level dove certa (registro), candela_apertura non inventata dove non derivabile. Prova live end-to-end ancora da fare sul PC proprietario.
- **0D/19C:** funded esposto read-only in `/health` ponte e usato da esecutore come contesto limiti attivi; UI challenge mostra funded. Verifica GitHub/uso reale ancora pendente.
- **Punto 16 IN CORSO (attribuzione strategia, misura 6 dicembre 2026):** misurati dati reali `ML_POST_TRADE.json` (173 posizioni). `nome_formazione` mancante/dato non disponibile = 49/173 (28,32%). Tutti i 49 con `fonte_attribuzione` vuota. Cause misurate: 46/49 ricostruzioni post-hoc storiche senza sorgente reale (ticket presente ma nessuna coda/registro/opportunità coerente) — correttamente non attribuibili senza inventare; 3/49 ticket reali non trovati in `REGISTRO_TRADE_LIVE` tentativi/aperture e nessuna opportunità coerente nello snapshot (1 caso XAUUSD ha candidati registro vicini ma **ambigui**: `premium_discount` vs `sweep_liquidita`, quindi non attribuito; 2 casi GBPUSD/EURUSD senza candidato entro finestra/prezzo stretti). Fix minimo applicato in `ml_post_trade.py` (`attribuisci_strategia`): fallback prudente solo per match **unico** asset+direzione+tempo+prezzo senza ticket; se formazioni ambigue resta `dato non disponibile` con dettaglio diagnostico (`nomi_candidati`, `ticket_trovato_in_registro=false`). Test comportamentale aggiunto in `ml_post_trade_record_test.py` (6/6 PASS locale). **Resta da fare:** validazione live end-to-end (attribuzione su nuovi trade reali) e copertura lato sorgente quando il ticket non viene scritto nel tentativo.


## Filone Instagram ICT (@ict / Inner Circle Trader) — mappatura + estrazione + apprendimento (4 dicembre 2026)

**Fonte:** https://www.instagram.com/ict/ (pagina pubblica). **Regola:** non copiare caption/immagini nel repo; scrivere solo appunti originali riformulati in `cervello/ICT-STUDIO/`. Nessuna chiave/credenziale.

### Stato mappatura (misurato su `cervello/ICT-STUDIO/INDICE-COMPLETO-GRIGLIA.md`)
- Post totali dichiarati profilo: **139** (136 flusso + 3 pinned). Righe tabella indice: 141 (3 pinned + 138 flusso #1-#138 contigui). ID unici: 141.
- **Misura 5 dicembre 2026 (riga-per-riga indice):** COPERTO 57, PARZIALE 2, DA LEGGERE 81, SALTATO 1 (coerente con intestazione indice).
- **Confronto OCR (misura 5 dic, aggiornato):** batch 1 = 10 PARZIALE (caption/metadati, slide non leggibili). Batch 2 = 1 riuscito (DVvvMv-Eu1f), 11 soft-block/shell JS dopo primo fetch. Restano **11 ID senza OCR/caption utile** nel batch residuo (DVgSZn1Ev0y, DVQ2K62Eg_A, DVOJ9pUkseC, DU8PO_UElU8, DU5qdiPkmh4, DTDF6dVEui2, DTA85FUCmFj, DS-kABOkqMO, DSqWSAKkjd7, DSh3iiNkpXh, DRUqWYKkjMZ). Totale DA LEGGERE reale da riverificare riga-per-riga.
- **NUOVI (erano #1 #2):** `DgiB69CkgXe` (4 dic, #1) e `DgfPZpoko3D` (3 dic, #2) = PARZIALE in indice ma **OCR completo presente** + note studio; da aggiornare stato indice.
- **Confronto OCR (misura 7 dicembre 2026, aggiornata):** dei 11 ID del batch residuo, **6 hanno ora estrazione completa** — `DRUqWYKkjMZ` (riga #134, 11 slide lette il 7 dic, `ocr/DRUqWYKkjMZ-internal-liquidity-imbalance.md`, report `ocr/_REPORT_D6.md`) e i 5 riletti/verificati il 5 dicembre dal blocco D1 (`DTDF6dVEui2`→`ocr/ict-weekly-profiles.md`, `DTA85FUCmFj`→`ocr/breaker-blocks-tipi-e-pattern.md`, `DS-kABOkqMO`→`ocr/come-usare-fvg-bisi-sibi.md`, `DSqWSAKkjd7`→`ocr/post-natalizio-nessun-concetto.md`, `DSh3iiNkpXh`→`ocr/london-open-model.md`). Restano quindi **5 ID senza OCR**: `DVgSZn1Ev0y`, `DVQ2K62Eg_A`, `DVOJ9pUkseC`, `DU8PO_UElU8`, `DU5qdiPkmh4` = righe **#93-#97** dell'indice, eredità del blocco B bloccato da HTTP 429 (`ocr/_REPORT_B.md`). Prossimo ID da riprendere: **#93 `DVgSZn1Ev0y`**.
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


## Aggiornamento 8 dicembre 2026 ? squadra OpenCode + Claude Code e board della roadmap

- **Collaborazione due agenti (P0-7) FATTO.** Regole in `cervello/SQUADRA/REGOLE.md` v2.0; board
  `BOARD.json` (23 task) con `BACHECA.md` generata; unico strumento `cervello/SQUADRA/strumenti/squadra.py`;
  18 test comportamentali verdi (`python cervello/SQUADRA/test_squadra.py`). Caselle
  `INBOX-OPENCODE.md` / `INBOX-CLAUDE.md` / `INBOX-PROPRIETARIO.md` e `LOG.md`.
- **Avvio sessioni:** `START-OPENCODE.md` e `START-CLAUDE-CODE.md`. Claude Code entra alle 09:00
  dell'8 dicembre 2026 in sessione nuova.
- **Persona:** `PERSONA-AGENTI.md` (lente retail + istituzionale) usata da analisi e arbitro.
- **Regole OWNER registrate:** FTMO + Upcomers two step standard no swing (0,5-1% per trade);
  conto libero 1%, tutti gli strumenti, H24, max posizioni deciso dal sistema; news pre e post
  Medium e High; ordini pendenti con invio automatico in live solo dopo SPEC + simulazione/demo
  e con guardrail.

### Board P0 (primi 30 giorni) ? stime persona

| ID | Task | Sforzo | Owner |
|---|---|---|---|
| P0-1 | Misura esiti per causa/contesto + report/CSV + lista "pochi pip" | M (2 gg) | OC |
| P0-2 | Soglie minime A2 per classe di asset (spread + ATR) | S (1,5 gg) | CC |
| P0-3 | Profili rischio LIBERO / PROP cablati | M (3 gg) | CC |
| P0-4 | Arbitro decisionale spiegabile | M (3 gg) | CC |
| P0-5 | Baseline WR/PF + walk-forward out-of-sample | L (5 gg) | OC |
| P0-6 | Loop di apprendimento chiuso con guardrail e rollback | L (4 gg) | OC |
| P0-7 | Squadra OC+CC operativa | S (0,5 gg) | OC ? FATTO |

### Board P1 (30-90 giorni)

P1-1 gerarchia indicatori (M, CC) ? P1-2 timing/sessioni/momentum (M, OC) ? P1-3 news pre/post
Medium+High (M, CC) ? P1-4 uscite BE/SP/invalidazione (S, CC) ? P1-5 macro giornaliera/settimanale
(M, OC) ? P1-6 combo multi-TF + volume/imbalance (L, CC) ? P1-7 doppio regime end-to-end (M, CC).

### Board P2 (90+ giorni)

P2-1 concentrazioni di volumi nelle decisioni (M, OC) ? P2-2 footprint con copertura e
apprendimento (L, CC) ? P2-3 ordini pendenti SPEC ? simulazione ? demo ? live con conferma (L, CC)
? P2-4 3-5 strategie definitive + indicatori costruiti (L, OC) ? P2-5 valutatori + arbitro con log
dei disaccordi (M, CC) ? P2-6 heatmap/DOM e volume profile nelle decisioni dove il dato ? reale
(M, OC).

### Pulizia (C)

C-1 inventario file con dimensione e referenze al collaudo (S, OC) ? C-2 proposta
keep/archive/delete (S, OC) ? C-3 archivio + gitignore + verifica collaudo (M, OC). Nessuna
cancellazione senza conferma del proprietario.

**Numeri da rimisurare in P0-1:** WR 39,1% e PF 0,64 citati dal proprietario; il report dell'8
dicembre riportava WR 36,36% su 154 chiusi e PF 0,663.
