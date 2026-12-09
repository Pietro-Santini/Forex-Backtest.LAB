# SCALETTA MAIN — 9 dicembre 2026

**QUESTO FILE SUPERA `cervello/SCALETTA-GENERALE-PROGETTO.md` E IL PDF DEL 9 DICEMBRE.**
Il PDF `cervello/SQUADRA/dal-terzo/SCALETTA-PROGETTO-2026-12-09.pdf` era **restrittivo**: l'ho
fatto scrivere al terzo su un materiale che non conteneva le parole del proprietario di inizio
sessione, e il terzo non ha inventato quello che non aveva. Mancavano l'analisi forense degli
esiti, il backtest sullo storico, l'apprendimento dai concetti appresi, il footprint, la macro,
le combo multi-TF, le notizie, gli ordini pendenti autonomi, la squadra di valutatori e il
ragionamento istituzionale. Qui c'e' tutto, e nell'ordine giusto.

**L'ordine e' cambiato per ordine del proprietario (9 dicembre 2026):** il blocco BOT /
ANALISI / STRATEGIE / STRUMENTI e' il PRIMO. **La migrazione e' l'ULTIMO blocco**, non il
secondo. Nella scaletta vecchia era la Parte 2, ed era sbagliato.

**Regola di scrittura imposta dal proprietario:** «scrivere tutto quello che si fa nel
dettaglio senza tralasciare nulla perche' tutto quello che facciamo in questa sessione nuova e'
oro per tutto il programma in tutti i sensi, priorita' estrema!». Quindi ogni capitolo qui sotto
ha: le **parole del proprietario** (non riassunte), **cosa vuol dire in pratica**, **come si
misura che e' fatto** (una misura, non un'opinione), **chi** lo fa, e **da cosa dipende**.

**Regola di verita' imposta il 9 dicembre:** «fatto» si scrive solo se esiste un commit o una
misura che lo dimostra. Non si scrive «fatto» perche' qualcuno l'ha riferito. Il terzo nel
primo giro del PDF ha dichiarato fatte cose solo pianificate: da qui la regola.

---

## 0 — I NUMERI DI PARTENZA E GLI OBIETTIVI

### 0.1 Da dove partiamo (dichiarati dal proprietario)

- **Win rate attuale: 39,1%.** Parole sue: «il win rate attuale e' del 39.1%».
- **Profit factor attuale: 0,64.** Parole sue: «e il profit factor del 0.64% assolutamente da
  migliorare». (Il profit factor e' un rapporto, non una percentuale: 0,64 significa che per
  ogni euro guadagnato se ne perdono circa 1,56.)
- **Da rimisurare:** il report dell'8 dicembre 2026 dava WR 36,36% su 154 operazioni chiuse e
  PF 0,663. I due numeri non combaciano con quelli del proprietario. **Non si parte a
  migliorare prima di aver stabilito quale campione e' quello vero** (capitolo A1.4).

### 0.2 Dove dobbiamo arrivare

- **Win rate: minimo 50%, obiettivo 60-70%.**
- **Rapporto rischio/rendimento: da 1:2 a 1:5** per operazione.
- **Profit factor: sopra 1,3** come soglia di sopravvivenza, sopra 1,6 come obiettivo.
- Questi numeri valgono **per schema di conto e per asset**, non come media unica: una media
  alta che nasconde un asset in perdita non e' un risultato (capitolo A1.1).

### 0.3 I LIMITI DELLE CHALLENGE PROP FIRM (dati dal proprietario il 9 dicembre 2026)

Valgono **sia per FTMO sia per Upcomers**:

| Limite | Valore |
|---|---|
| Perdita massima totale (max drawdown) | **10%** |
| Perdita massima giornaliera | **5%** |
| Obiettivo finale (target) | **5% / 10%** |

**Perche' questi tre numeri comandano tutto il blocco B:** il 5% giornaliero chiude il conto
nello stesso giorno in cui viene sforato. Il conto FTMO collegato e' il **1515430247**
(challenge 2-Step). La guardia nel ponte esiste gia' (`_valuta_blocco_challenge_ponte` in
`installer_build/build/bridge.py`, banco `laboratorio/ponte/test_limiti_challenge_ponte.py`),
ma va **riverificata contro questi numeri**, non contro quelli che avevo dedotto io.

---

# BLOCCO A — IL BOT, L'ANALISI, LE STRATEGIE, GLI STRUMENTI
## (PRIORITA' ESTREMA — si parte da qui, per ordine del proprietario del 9 dicembre 2026)

---

### A1 — ANALISI FORENSE DEGLI ESITI: cosa va bene e cosa va male, nel dettaglio

**Parole del proprietario:** «vorrei poter riguardare tramite i risultati delle posizioni
chiusure/aperture take profit/ stop loss/stop profit/be riuscire a fare una analisi dettagliata
delle cose che vanno bene e delle cose che vanno male».

**In pratica.** Ogni operazione chiusa diventa una riga con: asset, timeframe, direzione,
strategia che l'ha aperta, ora di apertura e di chiusura (UTC e ora di sessione), prezzo di
entrata, SL iniziale, TP iniziale, **distanza entry-SL e entry-TP in pip E in ATR**, motivo di
chiusura (TP, SL, stop-profit, BE, chiusura anticipata per invalidazione, chiusura manuale,
esito sconosciuto), R realizzato, MFE e MAE (quanto e' andata a favore e quanto contro prima di
chiudere), durata, sessione (Asia / Londra / New York / sovrapposizione), presenza di notizie
nella finestra, profilo di rischio attivo (libero o prop), conto.

**Le quattro domande a cui questa tabella deve rispondere:**
1. **A1.1 — Dove si perdono i soldi.** Classifica delle perdite per asset, per timeframe, per
   strategia, per sessione, per motivo di chiusura. Non la media: la coda.
2. **A1.2 — Le operazioni senza senso.** Lista di tutte le operazioni con entrata, TP e SL a
   pochi pip di distanza (vedi A15): sono il difetto che il proprietario ha visto piu' volte.
3. **A1.3 — Le uscite sbagliate in tutte e due le direzioni.** Operazioni chiuse in perdita che
   erano andate a favore (MFE alto: BE o stop-profit mancato) **e** operazioni chiuse a BE o in
   piccolo utile che poi avrebbero raggiunto il TP (uscita troppo ansiosa).
4. **A1.4 — Il campione vero.** Quale insieme di operazioni produce WR 39,1% e PF 0,64, e
   perche' il report dell'8 dicembre ne dava 36,36% e 0,663. Finche' non si sa su cosa si
   misura, ogni «miglioramento» e' una parola.

**Come si misura che e' fatto:** esiste un comando che produce la tabella completa e il report,
il numero di operazioni e' dichiarato, e per ogni classifica c'e' il campione (N) accanto al
numero. Una percentuale senza N non vale.

**Chi:** OpenCode (misura, e' il suo lavoro). **Verifica finale: Claude Code.**
**Dipende da:** niente. **E' il primo passo di tutto il blocco A.** Senza questa tabella non si
sa cosa migliorare, e tutti i capitoli seguenti sarebbero congetture.

**Difetto noto da chiudere dentro A1:** la tempesta **«ESITO SCONOSCIUTO»** nel ponte. Il
ponte deve distinguere «posizione non trovata» dal vero esito sconosciuto, e filtrare per
conto/login prima di dichiarare una chiusura. Il numero va rimesso a posto: erano **551 eventi su 45 ticket** nel *log del ponte* del 3
dicembre, chiusure decise che non arrivavano al terminale, **non 551 righe vuote nella
tabella**. OpenCode ha cercato la stringa nei file dei risultati il 9 dicembre: zero
occorrenze. Il difetto resta da chiudere, ma non si racconta piu' come un buco da 551 righe.

**STATO AL 9 DICEMBRE 2026, ore 13:25 UTC — A1 HA IL SUO FONDAMENTO. Pubblicato su `main`
(521cbfc), collaudo completo verde sullo stesso commit, `Falliti: 0`.**

Quello che esiste e si rifa' con un comando:

- **La baseline del broker**: 816 posizioni chiuse di MetaQuotes-Demo 10013846026, tirate da
  `/history_deals`. WR 37,13%, PF lordo 0,6346, P/L lordo -5338,29, netto -5349,04. SL 574,
  TP 175. Grezzo in `STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json`, da non rigenerare.
  Commit `2c7d7bd`. **Avvertenza scritta nel file:** le commissioni demo sono 0, quindi questo
  PF non si confronta uno a uno con FTMO.
- **Il nome della strategia**: una regola sola (`strategia_nome.py` e il suo specchio `.mjs`)
  usata dall'app e da Python, con due fatti separati — **nome** (vuoto se non determinabile,
  mai inventato) e **origine** (manuale, bot, sala segnali, ponte). Banco incrociato che
  confronta le due implementazioni sugli stessi casi: 17 verdi. Commit `6932136`.
- **MFE e MAE dalle candele M1**, cioe' quanta strada ha fatto il prezzo a favore e contro
  durante ogni trade: 769 su 816 misurati, 47 dichiarati non calcolabili col motivo, e 119
  marcati **limite superiore** perche' vivono meno di due minuti (con M1 non si misura meglio;
  con i tick si misurerebbe). Commit `b20c3f0`.
- **Le didascalie**: due o tre frasi per ogni operazione, scritte **solo** con i dati
  registrati, piu' la riga «Fatti / Mancanti». Nessuna causa inventata. In
  `didascalia_trade.py`, con le colonne nel CSV export.

Quello che in A1 resta aperto:

- I **5 trade di durata zero** vanno dichiarati non misurabili invece di ricevere il movimento
  di un minuto intero (affidato a OpenCode).
- Il **debito del feed**: `/registratore/csv` duplica la candela di confine ogni 1440 righe e
  sposta la finestra di un'ora. Corretto a valle (dedupe e autocalibrazione), da chiudere alla
  sorgente in `mt5_feed_server.py` con un Setup nuovo. Vedi regola 30.
- Il **backfill** delle righe storiche del Journal (la colonna strategia e' corretta nel codice,
  le righe vecchie no): reversibile, con copia e rapporto, **da approvare dal proprietario**.
- La **tempesta ESITO SCONOSCIUTO** nel ponte, qui sopra.

**Lezione del giro, che vale per tutti i punti che seguono:** il primo file MFE/MAE consegnato
diceva «776 calcolati» ed era vero — i numeri c'erano, ed erano sbagliati. Nove erano negativi,
e una distanza non puo' essere negativa. Ci sono voluti **quattro giri** di verifica, ognuno
chiuso ricalcolando a mano e non leggendo il riassunto di chi aveva scritto il file. **Un
collaudo riferito verde non e' un collaudo verde**, e in questo stesso giro il completo era
verde mentre saltava due banchi che nessuno aveva aggiunto a `collauda.sh`.

---

### A2 — L'ARBITRO DI APERTURA: aprire o non aprire, e perche'

**Parole del proprietario:** «vorrei poter migliorare il sistema di aperture» ·
«sapergli prendere le decisioni in tempo reale che lui crede meglio, valutare se aprire o non
aprire determinati segnali in determinate situazioni di mercato e di struttra e di direzione
confrontando il bias e tutti gli indicatori in merito».

**In pratica.** Un solo punto nel programma decide, e risponde sempre una di tre cose:
**APRI / NON APRIRE / ATTENDI**. Per ogni decisione registra, in modo leggibile da una persona:
il segnale che l'ha chiamato, il bias (direzione di fondo) per ogni timeframe consultato, lo
stato della struttura (valida / rotta / in formazione), ogni indicatore interrogato col suo
voto (a favore, contro, neutro, veto), il profilo di rischio attivo, il rischio
dell'operazione, e **il motivo della decisione in una frase in italiano**.

**ATTENDI non e' NON APRIRE:** «attendi» vuol dire che il segnale e' buono ma il momento no, e
va riconsiderato entro una finestra dichiarata. E' la «pazienza» che il proprietario chiede in
A9.

**Come si misura che e' fatto:** si prende una giornata di mercato, si rileggono le decisioni e
per ognuna si capisce **perche'** senza leggere il codice. Un arbitro che decide senza lasciare
il motivo non e' spiegabile, e un sistema non spiegabile non si puo' migliorare.

**Chi:** Claude Code (e' una decisione di progetto). **Dipende da:** A1 (per sapere quali
fattori contano davvero), A12 (gli indicatori), A17 (il bias istituzionale).

---

### A3 — L'ANALISTA LIVE: migliorarlo con i dati veri

**Parole del proprietario:** «analisi di mercato in live» · «analista live migliorarlo con
relativi dati» · «istruire meglio l'analista a fargli capire le invalidita' di struttura».

**In pratica.** L'analista che gia' mostra il ragionamento sul grafico deve smettere di
ragionare su criteri scritti a mano e cominciare a ragionare sui numeri che escono da A1: quali
zone hanno davvero retto, quali livelli hanno davvero fermato il prezzo su quell'asset e quel
timeframe, quanto e' affidabile ogni tipo di struttura. Deve anche **mostrare quando si sta
sbagliando**: una struttura che dichiarava valida e che il prezzo ha invalidato va segnata come
invalidata sul grafico, non cancellata in silenzio.

**Vincolo di onesta' visiva (regole sul tempo e sui dati, gia' in `cervello/REGOLE.md`):** i
disegni dell'analista devono essere verosimili ma **sempre distinguibili** da quelli reali, e
**non si mostrano mai candele false**: meglio meno candele, e detto nella barra di stato.

**Come si misura che e' fatto:** su una sessione di mercato, l'analista dichiara le sue zone in
anticipo e si conta quante hanno tenuto. Il numero esce, giusto o sbagliato.

**Chi:** Claude Code decide i criteri, OpenCode misura la resa. **Dipende da:** A1, A18.

---

### A4 — BACKTEST SULLO STORICO, CON QUELLO CHE IL SISTEMA HA IMPARATO

**Parole del proprietario:** «backtest su dati passati basandoci sulle operazioni svolte e
apprese, concetti appresi».

**In pratica.** Due cose diverse, e vanno tenute separate:
1. **Baseline congelata.** Lo stato attuale (WR, PF, R medio, per asset e timeframe) salvato e
   **immutabile**, cosi' che ogni cambiamento futuro si misuri contro un numero fermo e non
   contro il ricordo di com'era. Esiste gia' un inizio:
   `laboratorio/ricerca_strategie/congela_baseline_p0_5.py` e `risultati/BASELINE_P0_5.json`.
   Va verificato che sia davvero congelato.
2. **Walk-forward, fuori campione.** Ogni regola candidata si misura su un periodo che non e'
   stato usato per trovarla, con **campione minimo 100 operazioni**. Una regola trovata e
   provata sugli stessi dati e' una coincidenza con un nome.

**Vincolo:** il backtest deve usare le stesse funzioni di decisione del live, non una copia.
Due codici che decidono diversamente producono un backtest che non dice niente sul live. C'e'
gia' un confronto su questo: `risultati/CONFRONTO_PYTHON_BROWSER.md`. Va rifatto e tenuto verde
da un banco.

**Come si misura che e' fatto:** una regola candidata passa solo se migliora WR o PF fuori
campione con N >= 100, e il risultato e' scritto in un file con la data e il periodo usato.

**Chi:** OpenCode (lavoro lungo). **Verifica: Claude Code.** **Dipende da:** A1.

---

### A5 — TIMING, SESSIONI E MOMENTUM: quando conviene operare

**Parole del proprietario:** «cercare di perfezionare il timing delle posizioni, saper
riconoscere le sessioni del momentum migliori della giornata e della settimana».

**In pratica.** Una mappa «quando funziona cosa», per asset: resa per ora del giorno (H24, ora
verificata, non supposta) e per giorno della settimana; apertura e sovrapposizione delle
sessioni (Asia, Londra, New York, overlap Londra-New York); i momenti da evitare (apertura
della domenica, ultima ora del venerdi', bassa liquidita', rollover).

**ATTENZIONE, regola non negoziabile:** prima di toccare tempo, orari, candele o mercato
aperto/chiuso si leggono le «REGOLE SUL TEMPO E SUI DATI DEL GRAFICO» in fondo a
`cervello/REGOLE.md` — dieci regole scritte il 21 novembre 2026 dopo una giornata persa sullo
scarto `-9000`. **Si misura la sorgente prima di toccare il grafico**
(`curl "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=5"`, si guarda
`utc_offset_seconds_applied`), e non si dichiara mai una causa senza averla misurata.

**Come si misura che e' fatto:** la mappa esiste come tabella, con N per ogni casella, e
l'arbitro di A2 la usa davvero (si vede nel motivo della decisione).

**Chi:** OpenCode. **Dipende da:** A1.

---

### A6 — MACROECONOMIA GIORNALIERA E SETTIMANALE

**Parole del proprietario:** «vorrei analizzare la macroeconomia giornaliera e settimanale».

**In pratica.** Un quadro macro che si aggiorna ogni giorno e ogni settimana, dalle fonti che
abbiamo, e che entra nella decisione in due modi soli e dichiarati: **veto** (oggi su questo
asset non si apre) o **riduzione del rischio** (si apre con meno). Niente «sentiment»
generico: per ogni asset, il fattore macro che lo muove e in che direzione, con la data del
dato.

**Come si misura che e' fatto:** il quadro macro di ieri si puo' rileggere oggi e si vede se il
veto o la riduzione erano giustificati dagli esiti.

**Chi:** OpenCode (raccolta), il terzo per riassumere i documenti lunghi in prosa (**mai per
contare: regola 26**). **Dipende da:** niente, procede in parallelo.

---

### A7 — CONCENTRAZIONI DI VOLUMI, PROFILI VOLUMETRICI, IMBALANCE

**Parole del proprietario:** «analizzare concentrazioni di volumi» · «analizzare imbalance di
mercato, not volume tramite profili volumetrici» (letto come **naked volume**: i livelli di
prezzo lasciati con poco volume, che il mercato tende a tornare a riempire).

**In pratica.** POC (punto di controllo), VAH e VAL (limiti dell'area di valore), i nodi di
volume alto e basso, i **naked POC** mai ritoccati, e gli squilibri (imbalance / fair value
gap) come zone da cui il prezzo tende a reagire.

**Vincolo misurato, da non dimenticare:** sul Forex il volume reale non esiste, esiste il
volume di tick del broker. **Prima di usarlo per decidere si misura la copertura del dato** per
asset e per orario, e dove il dato non c'e' **non si decide con quello**. Il proprietario ha
chiesto piu' volte di non mostrare dati inventati: questo vale anche per i volumi.

**Come si misura che e' fatto:** si dimostra con N >= 100 che il prezzo reagisce a quei livelli
piu' che a livelli scelti a caso. Se non lo dimostra, resta un disegno e non entra
nell'arbitro.

**Chi:** OpenCode (correlazione con gli esiti), Claude Code (se e come entra nell'arbitro).
**Dipende da:** A1.

---

### A8 — FOOTPRINT, IN AUTONOMIA E CON AUTOAPPRENDIMENTO

**Parole del proprietario:** «saper utilizzare il footptint in autonomia e autoapprendimento
nel merito dei concetti del footptint».

**In pratica.** Tre passi, in quest'ordine, e il primo non si salta:
1. **Copertura del dato tick** per asset e per orario. Il footprint si costruisce sui tick: se
   i tick non ci sono o sono a buchi, il footprint e' finzione.
2. **Le grandezze**: delta (aggressori in acquisto meno in vendita), delta cumulato,
   assorbimento (molto volume, prezzo che non si muove), sbilanciamenti diagonali,
   esaurimento.
3. **L'apprendimento**: quali di queste grandezze predicono davvero l'esito su quell'asset e
   quel timeframe, misurato fuori campione.

**Come si misura che e' fatto:** la copertura e' dichiarata in percentuale per asset e orario,
e ogni grandezza che entra nell'arbitro ha accanto il suo potere predittivo misurato.

**Chi:** Claude Code (progetto), OpenCode (copertura e misura). **Dipende da:** A1, A7.

---

### A9 — COMBO MULTI-TIMEFRAME, E LA PAZIENZA

**Parole del proprietario:** «saper confrontare e saper utilizzare le combo ed aver pazienza
nell'analizzare piu' approfonditamente quando aprire posizioni unendo sotto forma di "combo su
piu' time frame"».

**In pratica.** Il timeframe alto da' la direzione e le zone, quello basso da' il momento di
entrata. Una combo e' scritta per intero: quale allineamento serve sul timeframe alto, quale
conferma su quello basso, **cosa la invalida**, e quale R/R puo' chiedere. Le combo si
confrontano fra loro su dati veri, non si sommano: due combo che si contraddicono sullo stesso
asset non fanno due segnali, fanno un ATTENDI.

**La pazienza e' una regola, non un carattere:** se la conferma non c'e', si aspetta e si
registra l'attesa. Un sistema che apre per non restare fermo e' il sistema che ha prodotto il
PF 0,64.

**Come si misura che e' fatto:** ogni combo ha il suo numero (WR, PF, R medio, N) fuori
campione, e le combo senza numero non entrano nel live.

**Chi:** Claude Code. **Dipende da:** A4, A12.

---

### A10 — LE NOTIZIE: Forex Factory, quando intervenire e come sfruttarle

**Parole del proprietario:** «basarsi anche sulle notizie che arrivano da forex factory quando
e' meglio intervenire e come sfruttare a vantaggio le notizie in tempo reale».

**In pratica.** Oggi le notizie servono solo a bloccare. Il proprietario chiede di piu': per
impatto **Medium e High**, cosa fare **prima** (chiudere, ridurre, stringere lo stop, non
aprire), cosa **durante** (niente: lo spread si allarga e i riempimenti mentono), e cosa
**dopo** (la reazione alla notizia e' essa stessa un segnale, con una finestra dichiarata).
«Sfruttare a vantaggio» va misurato: se operare dopo una notizia High rende meno che starne
fuori, si sta fuori e lo si scrive.

**Come si misura che e' fatto:** tabella della resa per impatto della notizia e per finestra
temporale, con N. L'arbitro usa quella tabella.

**Chi:** Claude Code. **Dipende da:** A1, A5.

---

### A11 — ORDINI PENDENTI: piazzarli su livelli, e TOGLIERLI da solo

**Parole del proprietario:** «sapersi piazzare a mercato su dei livelli specifici magari
piazzando anche in tempo reale dei ordini limite (pendenti) sempre se la struttra e' validata o
meno quindi anche saper togliere in autonomia gli ordini pendenti quando il mercato non sta
rispettando le regole e le strutture».

**In pratica.** Due meta', e la seconda e' quella che oggi manca del tutto:
1. **Piazzare**: ordine limite su un livello che vale (zona istituzionale, naked POC,
   imbalance, ritracciamento su struttura valida), con SL e TP coerenti alla zona e non al
   prezzo del momento.
2. **Togliere da solo**: l'ordine pendente ha una **condizione di validita' scritta** e, quando
   quella condizione cade — struttura rotta, bias cambiato, tempo scaduto, notizia in arrivo —
   l'ordine si cancella senza che nessuno glielo dica. Un pendente dimenticato e' una posizione
   che si apre in un mercato che non c'e' piu'.

**Percorso obbligato prima del live:** specifica scritta -> simulazione -> demo automatica ->
**live solo con conferma esplicita del proprietario**.

**Vincolo di sicurezza:** anche i pendenti passano dalla porta unica (`/order/pending` nel
ponte) e dalla guardia dell'apritore unico. Nessun motore nuovo scavalca quella porta.

**Come si misura che e' fatto:** su demo, un pendente piazzato e poi cancellato da solo quando
la struttura si rompe, registrato nel giornale con il motivo della cancellazione.

**Chi:** Claude Code. **Dipende da:** A2, A18.

---

### A12 — TUTTI GLI STRUMENTI E GLI INDICATORI, NESSUNO ESCLUSO

**Parole del proprietario:** «utilizzare tutti gli strumenti piu' indicatori al completo nesuno
escluso per fare analisi e le relative conferme» · e, da inizio sessione, «indicatori con i
settaggi scelti dall'OWNER».

**In pratica.** Un inventario di tutto quello che il programma ha (indicatori, strumenti di
disegno, pannelli, letture) e, per ciascuno, il ruolo nella decisione:
- **primario**: puo' chiamare un segnale;
- **conferma**: non chiama, ma rafforza o indebolisce;
- **veto**: puo' fermare un segnale da solo.

Nessuno resta fuori dall'inventario, e **nessuno entra come primario senza un numero**. «Non
escluso» vuol dire che ognuno ha un ruolo dichiarato, non che tutti votano allo stesso modo:
cinque indicatori che misurano la stessa cosa non sono cinque conferme, sono una conferma
contata cinque volte, ed e' uno dei modi in cui un sistema arriva al 39% di win rate.

**I settaggi sono del proprietario.** Dove lui ha scelto un valore, quel valore si usa e si
registra; non si ottimizza in silenzio. Se un settaggio suo risulta peggiore alla misura, si
porta la misura a lui e decide lui.

**Come si misura che e' fatto:** la tabella esiste, ogni voce ha ruolo e numero, e i ridondanti
sono dichiarati ridondanti.

**Chi:** Claude Code. **Dipende da:** A1.

---

### A13 — POCHE STRATEGIE, E INDICATORI COSTRUITI DA NOI

**Parole del proprietario:** «trovare poche strategie di mercato e analisi costruendo anche in
maniera autonoma dei indicatori da utilizzare sul grafico in base alle conoscenze e allo studio
dei grafici in live e in storico».

**In pratica.** **Da 3 a 5 strategie**, non venti. Ognuna con: tesi (perche' il mercato
dovrebbe fare quella cosa), contesto in cui vale e in cui NON vale, regole di entrata,
invalidazione, R/R atteso, asset e timeframe suoi. Piu' gli indicatori che ci costruiamo noi
quando quelli standard non misurano la cosa che ci serve — e un indicatore nostro vale solo se
e' calcolabile in live con i dati che abbiamo davvero.

**Come si misura che e' fatto:** 3-5 strategie, ognuna con la sua scheda e i suoi numeri fuori
campione (N >= 100), e la somma delle loro aperture copre il live.

**Chi:** OpenCode (ricerca), Claude Code (criteri e taglio). **Dipende da:** A4, A12.

---

### A14 — AUTOAPPRENDIMENTO CONTINUO, CON IL FRENO

**Parole del proprietario:** «autoapprendimento continuo delle posizioni che vengono decise e
confrontate» · e, da inizio sessione, «autoapprendimento».

**In pratica.** Il ciclo chiuso: ogni operazione decisa e chiusa torna dentro come esempio, i
pesi delle regole si aggiornano, e il sistema cambia. **Con quattro freni, tutti
obbligatori:**
1. **Versione**: ogni stato dell'apprendimento ha un numero e una data.
2. **Rollback**: si torna alla versione precedente con un comando.
3. **Guardrail**: l'apprendimento non puo' cambiare il rischio per operazione, i limiti di
   conto, o far saltare l'arbitro. Impara a scegliere, non a rischiare di piu'.
4. **Campione minimo**: non si cambia un peso su tre operazioni.

**Perche' i freni:** un sistema che impara senza freni impara anche dalle sue giornate
fortunate, e un conto challenge con il 5% giornaliero non sopravvive a un apprendimento
entusiasta.

**Come si misura che e' fatto:** si fa tornare indietro l'apprendimento di una versione e si
verifica che le decisioni tornino quelle di prima.

**Chi:** OpenCode (motore), Claude Code (guardrail). **Dipende da:** A1, A4.

---

### A15 — MAI PIU' STOP LOSS E TAKE PROFIT A POCHI PIP DALL'ENTRATA

**Parole del proprietario:** «cercare di aprire posizioni con stop loss e take profit
vicinissimi come e' gia' successo molte volte senza senso (punto di entry e tp-sl distanza in
pip intorno a qualche pip di distanza = non ha senso senza logica e senza strategia)».

**In pratica.** La distanza minima non e' un numero unico: **si calcola** da spread corrente +
commissioni + una quota di ATR dell'asset e del timeframe. Un'operazione il cui SL o TP sta
sotto quella distanza **non si apre**, e il rifiuto si registra col numero che l'ha fatto
rifiutare.

**Il vincolo del proprietario:** il **limite di 20 pip NON va imposto come vincolo rigido** —
l'ha detto esplicitamente. Un numero unico per tutti gli asset e' sbagliato in due modi: taglia
operazioni buone su un asset stretto e lascia passare operazioni senza senso su uno largo.
(Questo e' il task P0-2 della board.)

**Come si misura che e' fatto:** si ripassa la lista di A1.2 — le operazioni senza senso gia'
avvenute — e si verifica che con la regola nuova **nessuna** di quelle sarebbe stata aperta.
Questo e' il banco: non un test inventato, le operazioni vere che il proprietario ha visto.

**Chi:** Claude Code. **Dipende da:** A1.

---

### A16 — LA SQUADRA DI AGENTI CHE CERCA LE STRATEGIE E SI CONFRONTA

**Parole del proprietario:** «tramite agenti specializzati organizzare una squadra apposita che
si possano parlare tra di loro per trovare delle strategie di mercato e analisi di mercato
eccezionali con tutto quello riportato sopra, analizzare lo stesso mercato asset/time frame
insieme per confrontarsi e tirare fuori piu' schemi e poi valutare insieme quale e' il migliore
per ogni asset».

**In pratica.** Piu' valutatori indipendenti guardano **lo stesso** asset e timeframe senza
vedersi fra loro, ognuno produce il suo schema, e poi un **arbitro** mette a confronto: dove
sono d'accordo, dove no, e **perche'**. I disaccordi si registrano: sono la cosa piu'
informativa che produce la squadra, perche' indicano dove il mercato e' ambiguo.

**Vincolo di sicurezza, non negoziabile:** **nessun valutatore apre posizioni.** La porta unica
resta il ponte (`/order/market`, `/order/market/batch`, `/order/pending`) con la guardia
dell'apritore unico `_ensure_apritore_autorizzato`, che e' una **lista di rifiuto** e non di
permesso (regola 16: girarla in lista di permesso zittirebbe l'app del proprietario).
`FBL-Terzo` e `FBL-Squadra` sono gia' nella lista di rifiuto.

**Chi fa cosa nella squadra che esiste gia' (tre membri, dall'8 dicembre 2026):**
- **Claude Code**: decisioni, criteri, correzioni chirurgiche, memoria, verifica finale,
  commit, push.
- **OpenCode**: collaudi, misure, esplorazione, lavori lunghi, attacco al lavoro appena fatto.
- **Il terzo (FreeLLMAPI, `127.0.0.1:31415`, costo zero)**: **solo lavoro di lingua** — leggere
  documenti lunghi, riassumere, estrarre concetti, riscrivere, classificare una voce alla
  volta. **Mai contare, sommare o filtrare: regola 26.** Misurato: ha risposto 241 righe invece
  di 545 e 13 file invece di 4, con la stessa sicurezza della risposta giusta. **E'
  esattamente per questo che il PDF del 9 dicembre era restrittivo.**

**Come si misura che e' fatto:** esiste un giro in cui due valutatori discordano sullo stesso
asset, l'arbitro scrive perche' ha scelto uno, e la scelta si puo' rileggere dopo.

**Chi:** Claude Code. **Dipende da:** A13.

---

### A17 — RAGIONARE DA ISTITUZIONE, NON DA RETAIL

**Parole del proprietario:** «ragionare da veri e proprie istituzioni perche' le istituzioni si
muovono in verso opposto a come si muovo i trader retail, cercano lo stop loss dei trader
retail prima di andare verso una determinata direzione, cerchiamo di copiare le loro mosse e di
anticiparle, molto spesso lasciano punti di liquidita' e se la vanno a riprendere prima di
andare nella direzione di mercato».

**In pratica.** Quattro cose misurabili, non una filosofia:
1. **Dove sta lo stop del retail**: sotto i minimi evidenti, sopra i massimi evidenti, ai
   numeri tondi, oltre le linee che tutti disegnano. Quelle sono le zone che il prezzo va a
   prendere.
2. **La presa di liquidita' come segnale di ingresso, non di fuga**: un minimo bucato e
   immediatamente recuperato non e' una rottura, e' una raccolta — e la direzione e' l'opposta.
3. **La liquidita' lasciata indietro**: squilibri e livelli non ritoccati che il prezzo tende a
   tornare a prendere prima di andare dove deve andare.
4. **Anticipare invece di seguire**: entrare sulla zona preparata, non sulla candela che si e'
   gia' mossa.

**Il materiale di studio c'e':** 59 schede ICT in `cervello/SQUADRA/dal-terzo/ict/`, estratte
dai post. **Sono proposte, non regole:** vanno rilette e trasformate in regole misurabili, e
ogni regola deve avere il suo numero fuori campione prima di entrare nell'arbitro (blocco F).

**Come si misura che e' fatto:** la resa delle entrate dopo una presa di liquidita' misurata
contro le entrate sulla rottura, con N. Se il modello istituzionale e' giusto, il numero lo
dice.

**Chi:** Claude Code (regole), OpenCode (misura). **Dipende da:** A1, F.

---

### A18 — LE USCITE: invalidazione, BE, stop-profit, chiusura anticipata

**Parole del proprietario:** «istruire meglio l'analista a fargli capire le invalidita' di
struttura e quando fargli spostare meglio gli stop loss spostandoli a be o a stop profit o pure
a quando chiudere prima la posizione a take profit o stop loss se l'operazione non ha senso
tenerla fino al raggiungimento dello stop loss».

**In pratica.** Quattro uscite diverse, ognuna con la sua condizione scritta:
1. **Break-even**: si sposta lo stop al **pareggio netto** — lo spread e' gia' nell'apertura,
   le commissioni vanno coperte — **piu' un guadagno scelto dal sistema** per asset e
   timeframe, non un numero fisso. (Fatto e cablato in
   `laboratorio/ricerca_strategie/costi_uscita.py`: `distanza_pareggio_netto`,
   `guadagno_oltre_pareggio`. **Vincolo misurato l'8 dicembre:** senza il movimento del
   percorso noto, **non si aggiunge** guadagno oltre il pareggio.)
2. **Stop-profit**: lo stop sale oltre il pareggio seguendo la struttura, non una distanza
   fissa.
3. **Chiusura anticipata per invalidazione**: la ragione per cui la posizione e' stata aperta
   non c'e' piu' -> si chiude, senza aspettare lo stop. **Questa e' la richiesta centrale del
   proprietario:** tenere una posizione fino allo stop quando non ha piu' senso e' regalare
   soldi.
4. **Take profit anticipato**: il bersaglio non e' piu' raggiungibile nel contesto attuale -> si
   prende quello che c'e'.

**Aperto, da chiudere con una misura:** la validazione del guadagno oltre il BE. Su 20
operazioni **una sola** e' andata a BE: servono il percorso su M1 e **almeno 30 casi** prima di
dire che la regola funziona. E le **commissioni di EURUSD, GBPUSD e USDJPY non sono misurate**:
oggi si usa il default dichiarato di 5 euro/lotto (misurati: XAUUSD 5,00 e XAGUSD 3,00).

**Come si misura che e' fatto:** si ripassa la lista A1.3 — le uscite sbagliate gia' avvenute —
e si verifica quante sarebbero state evitate.

**Chi:** Claude Code. **Dipende da:** A1, A3.

---

# BLOCCO B — I DUE SCHEMI DI CONTO: LIBERO E CHALLENGE PROP

**Parole del proprietario:** «ovviamente dobbiamo creare due schemi diversi visto che ci sono
due tipologie di conti: libero senza regole e i conti challenge prop firm, quindi avranno
metodi diversi di aperture e analisi di mercato con le relative configurazioni di R/R per ogni
operazione, mi raccomando deve funzionare perfettamente tutto in maniera precisa».

### B.0 — L'aritmetica che vincola tutto, dai numeri dati il 9 dicembre

Perdita massima totale **10%**, perdita massima giornaliera **5%**, obiettivo **5-10%**, per
FTMO **e** per Upcomers.

Da qui scende tutto il resto, e non e' un'opinione:
- Con rischio **0,5%** per operazione, il 5% giornaliero sono **10 perdite di fila** in un
  giorno. Con rischio 1% sono **5**. Una striscia di 5 perdite su un win rate del 39% non e'
  sfortuna: e' la normalita'. **Quindi sul conto prop il rischio per operazione sta a 0,5% e il
  numero di operazioni al giorno ha un tetto.**
- Il 10% totale sono 20 perdite da 0,5%. L'obiettivo 5-10% va raggiunto **prima** di
  consumarle.
- **Con PF 0,64 una challenge non si passa.** Nessuna configurazione di R/R salva un sistema
  che perde: ecco perche' il blocco A viene prima del blocco B, e perche' sul conto prop **non
  si accende l'apertura automatica** finche' i numeri di A non sono migliorati.

### B.1 — Tabella di confronto, voce per voce

| Voce | Conto LIBERO | Conto CHALLENGE / PROP |
|---|---|---|
| Rischio per operazione | fino a **1%** | **0,5%** |
| Perdita giornaliera | nessun limite imposto dal fornitore | **5%**, fail-closed |
| Perdita totale | scelta del proprietario | **10%** |
| Obiettivo | nessuno | **5-10%** |
| R/R minimo accettato | 1:1,5 | **1:2** |
| R/R obiettivo | 1:2 - 1:5 | **1:3 - 1:5** (meno operazioni, migliori) |
| Operazioni aperte insieme | piu' larghe | tetto stretto, correlazione controllata |
| Operazioni al giorno | libere | **tetto**, derivato dal 5% |
| Combo richieste per aprire | una conferma puo' bastare | **allineamento multi-TF obbligatorio** |
| Notizie High | riduzione | **veto** |
| Swing (posizioni oltre la giornata) | permesso | **no** |
| Avvicinamento al limite | non applicabile | **riduzione progressiva, poi stop** |

### B.2 — Come si misura che e' fatto

Non con un test inventato: **sul conto vero**. Si verifica che con il profilo challenge attivo
il ponte **rifiuti** l'ordine che sforerebbe il 5% giornaliero, che con profilo libero **non**
rifiuti, e che con profilo illeggibile **non blocchi ma lo scriva nel giornale** (perche' un
blocco silenzioso su un difetto di lettura zittirebbe l'app del proprietario). La baseline del
giorno sta in `dati/baseline_giorno.json`: il primo ordine del giorno la crea col balance
corrente e passa.

**Stato misurato il 9 dicembre:** la guardia nel ponte esiste e sei casi sono stati verificati
sul conto vero. **Da rifare contro i numeri nuovi (10% / 5% / 5-10%)**, che il proprietario ha
dato solo oggi.

**Chi:** Claude Code (criteri e guardie), OpenCode (verifica sul conto). **Dipende da:** A2,
A15.

---

# BLOCCO B-TEST — APRIRE POSIZIONI VERE PER PROVARE (autorizzato, ma NON ancora)

**Parole del proprietario, 9 dicembre 2026:** «E poi per quanto riguarda un concetto separato
per fare test potete aprire posizioni sui due conti meta quotes e ftmo posizioni in tempo reale
per fare dei test di funzionamento e verifiche di strategie se funzionano, validazioni,
spostamenti eccetera eccetera ma questo lo farete quando arriviamo al punto preciso dove
applicare queste cose».

**L'autorizzazione esiste, ed è scritta qui perché non si perda. È anche DIFFERITA, e la
seconda metà della frase conta quanto la prima: «quando arriviamo al punto preciso».** Finché
quel punto non è arrivato, nessuno della squadra apre posizioni per provare. Oggi
`master: false`: le aperture sono spente, e restano spente.

### B-TEST.1 — I due conti non sono la stessa cosa

| | MetaQuotes **10013846026** | FTMO **1515430247** |
|---|---|---|
| Tipo | demo pura | challenge 2-Step, €10k Free Trial |
| Cosa si rischia sbagliando | niente | **il conto si chiude** |
| Uso per i test | **è qui che si prova** | solo conferme finali |
| Stato | **password non disponibile**: serve al proprietario darla | collegato e attivo |

**Quindi la regola è una sola: si prova su MetaQuotes, non su FTMO.** Il 5% giornaliero chiude
il conto FTMO nel giorno stesso in cui viene sforato, e un test è per definizione una cosa che
può andare storta. Su FTMO si va solo per l'ultima conferma, poche operazioni, e **con il
via libera esplicito del proprietario in quel momento**: questa autorizzazione del 9 dicembre
copre il principio, non la singola giornata.

### B-TEST.2 — IL CANCELLO: cosa deve essere vero PRIMA della prima posizione di test

Cinque condizioni, tutte e cinque, ognuna verificabile con una misura:

1. **A1 fatto**: la tabella forense esiste e sappiamo dove si perdono i soldi. Provare prima di
   sapere cosa non funziona non è un test, è un'altra operazione a caso.
2. **A15 fatto**: nessuna apertura con SL o TP a pochi pip dall'entrata. È il difetto che il
   proprietario ha visto più volte: non si prova un sistema che lo ha ancora.
3. **A2 fatto**: l'arbitro registra APRI / NON APRIRE / ATTENDI con il motivo. Un test di cui
   non si sa perché ha aperto non misura niente.
4. **La guardia dei limiti è DAVVERO ARMATA nel ponte che gira** (vedi il difetto qui sotto, che
   oggi non lo è).
5. **Un tetto scritto prima di cominciare**: quante operazioni, su quale asset, con quale
   lottaggio, per quanto tempo, e chi le chiude se qualcosa va storto.

### B-TEST.3 — DIFETTO MISURATO IL 9 DICEMBRE: la guardia della challenge NON è attiva

Misurato con `curl -s http://127.0.0.1:8000/health` sul ponte che sta girando adesso:

- `mt5_account`: login **1515430247**, server FTMO-Demo. Giusto.
- `impostazioni_bot.json` dice `modalita: challenge`, `max_daily_drawdown_pct: 5.0`,
  `max_total_drawdown_pct: 10.0`, `max_posizioni_aperte: 5`. **Giusto, e combacia con i numeri
  dati dal proprietario oggi.**
- Ma `/health` risponde `challenge: {attiva: false, stato: "sconosciuto", limiti_attivi: {}}`.

**Cioe': il profilo è configurato da challenge, e il ponte in esecuzione non applica nessun
limite.** La causa probabile è scritta in `CLAUDE.md`: la guardia è nel codice del ponte ma
**si attiva al riavvio dell'app**, e il ponte che gira è ancora quello vecchio. Il `/health`
dichiara infatti `app.versione: 2.2.206` mentre il repository è a 2.2.207.

**Conseguenza operativa, non negoziabile:** finché `/health` non risponde `challenge.attiva:
true` con `limiti_attivi` pieno, **nessuna posizione di test su FTMO**, nemmeno una. Non si
prova la sicurezza di un conto fidandosi del file di configurazione: si misura la risposta del
ponte.

### B-TEST.4 — Che cosa si proveranno, quando il cancello si apre

Nell'ordine, e ognuna è una prova con un esito scritto: che l'ordine arrivi a MT5 dalla porta
unica e da nessun'altra parte · che il lottaggio rispetti il rischio del profilo attivo · che
lo spostamento a BE scatti al pareggio netto e non prima (A18) · che lo stop-profit segua la
struttura · che la chiusura anticipata per invalidazione avvenga davvero · che un ordine
pendente venga **cancellato da solo** quando la struttura cade (A11) · che la guardia rifiuti
l'ordine che sforerebbe il 5% giornaliero (B.2).

### B-TEST.5 — IL TETTO SCRITTO PRIMA, e la misura del 9 dicembre alle 06:00

Il proprietario ha chiesto (9 dicembre): «apriamo il conto meta quotes e facciamo continuare al
bot le aperture automatiche almeno abbiamo sempre piu' materiale su dove fare analisi piu'
mirata con piu' dati e dettagli». Il motivo e' giusto: A1 ha bisogno di casi. Ma lo stato
misurato dice che **oggi non si puo' accendere**, e dice anche esattamente cosa manca.

**Misurato con `curl -s http://127.0.0.1:8000/health` (sola lettura, come impone la regola):**

| Cosa | Valore letto | Serve |
|---|---|---|
| Conto collegato | **FTMO 1515430247**, FTMO-Demo | MetaQuotes 10013846026 |
| Guardia challenge | `attiva: false`, `limiti_attivi: {}` | `attiva: true` coi limiti pieni |
| Versione servita | 2.2.206 (`copia aggiornata`) | 2.2.207, che contiene la guardia |
| Posizioni aperte | 5 | sotto il tetto, con spazio |
| `master` | `false` | `true`, ma solo dopo il resto |

**Accendere adesso vorrebbe dire aperture automatiche sulla challenge FTMO con nessun limite
armato.** E' la combinazione peggiore possibile: il 5% giornaliero chiude il conto e nel ponte
in esecuzione non c'e' niente che lo fermi.

**I due passi che solo il proprietario puo' fare**, e non per formalita': la sua regola del 19
novembre 2026 lo vieta agli agenti — «il programma deve continuare a girare senza essere
riavviato. Sono io che pigio il pulsante aggiorna, non tu».

1. **Aggiornare l'app** col suo pulsante: porta l'installazione da 2.2.206 a 2.2.207, cioe'
   porta dentro il codice della guardia. Poi il riavvio la arma.
2. **Collegare il conto MetaQuotes** in MT5: la password e' sua e nessun agente la inserisce.

**Dopo quei due passi, e solo allora**, questo e' il tetto da rispettare per le aperture
automatiche di raccolta dati:

- **Solo MetaQuotes.** Verificato in `/health` che `mt5_account.login` sia 10013846026 **prima**
  di mettere `master: true`. Se dice ancora 1515430247, non si accende.
- **Rischio 0,5% per operazione**, anche se il conto e' libero: i dati devono somigliare a
  quelli del conto prop, altrimenti A1 misura un sistema che non useremo.
- **Massimo 5 posizioni aperte insieme**, come adesso.
- **Un giro di raccolta alla volta, dichiarato**: data di inizio, asset ammessi, e un controllo
  ogni giorno su quante operazioni sono entrate e con che esito.
- **Le distanze minime di A15 valgono subito.** Raccogliere altre operazioni con SL e TP a pochi
  pip dall'entrata non produce materiale: produce rumore, e peggiora la media che stiamo
  cercando di capire.
- **Si spegne** (`master: false`) se in un giorno entrano piu' operazioni del previsto, se
  compare un'apertura senza motivo registrato, o se il proprietario lo dice.

**Chi:** Claude Code decide e verifica, OpenCode misura. **Nessuno apre niente prima del
cancello.**

---

# BLOCCO C — IL CHECK: «FATTO» E' DAVVERO FATTO E FUNZIONA?

**Parole del proprietario:** «Dobbiamo rifare tutto in check anche della lista main
proprietario che le cose fatte siano effettivamente fatte e funzionanti».

**In pratica.** Si ripassa `cervello/LISTA-MAIN-PROPRIETARIO.md` (1033 righe) voce per voce, e
per ogni voce marcata fatta si risponde con **una prova**, non con un'opinione:
- il **commit** che l'ha fatta (sha), oppure
- il **banco** in `laboratorio/` che la tiene ferma (e che gira verde oggi), oppure
- la **misura** che la dimostra (comando e risultato).

Tre esiti possibili, e nessun quarto: **FATTO E PROVATO** · **FATTO MA NON PROVATO** (manca il
banco: si scrive il banco) · **NON FATTO** (torna in scaletta).

**Perche' questo capitolo esiste.** Due casi misurati dicono che senza prova «fatto» non vuol
dire niente:
1. Dal 4 all'8 dicembre 2026 `FBL_VERSIONE` (2.2.185) e `CACHE_NAME` (2.2.205) non
   combaciavano: il ponte serviva la copia **congelata dentro l'eseguibile** e **nessuna
   correzione ad `app.html` arrivava all'app aperta dall'icona**. Per quattro giorni il lavoro
   era «fatto» e non girava. Il difetto che il proprietario vedeva — «le impostazioni del bot
   non si salvano» — era questo.
2. Il 9 dicembre il rapporto di collaudo conteneva **due esiti**, uno verde e uno rosso,
   perche' due collaudi avevano scritto sullo stesso file. Chi leggeva vedeva la riga che gli
   conveniva. (Chiuso con il lucchetto, banco `laboratorio/test_collaudo_lucchetto.py`.)

**Chi:** OpenCode ripassa e porta le prove, **Claude Code verifica le prove e decide l'esito**.
Un «verde» riferito non e' un verde: si legge `laboratorio/risultati/ultimo.md`, non il
riassunto.

---

# BLOCCO D — STABILITA' E DIFETTI NOTI (si chiudono mentre va avanti il blocco A)

- **D.1 — la tempesta «ESITO SCONOSCIUTO»** (551 eventi su 45 ticket nel log del 3 dicembre): il ponte deve distinguere «posizione non trovata»
  dal vero esito sconosciuto e filtrare per conto/login. Blocca A1. **OpenCode.**
- **D.2 — Guardia di push** (`.claude/hooks/guardia_git.py`): controlla l'ultimo run di `main`
  invece del commit che si sta pubblicando. Puo' far passare per verde un commit mai provato.
- **D.3 — Versione servita**: `FBL_VERSIONE` in `app.html` e `CACHE_NAME` in `sw.js` si muovono
  **sempre insieme** (oggi 2.2.207). Banco:
  `laboratorio/ponte/test_coppia_versione_servita.py`. Per sapere quale codice gira davvero non
  si guarda il pannello: `curl -s http://127.0.0.1:8000/health`, si leggono `app.versione` e
  `app.da`.
- **D.4 — Dopo ogni modifica ad `app.html`**: `node laboratorio/strumenti/sintassi_app.mjs`. Un
  solo apostrofo italiano dentro una stringa JavaScript rompe un intero blocco `<script>`.
- **D.5 — Fibonacci (punto 56)**: formula corretta in `app.html`, **banco ancora da
  riscrivere** con i numeri della figura.
- **D.6 — Commissioni EURUSD, GBPUSD, USDJPY**: non misurate. Oggi default 5 euro/lotto.

---

# BLOCCO E — INTERFACCIA E CONFIGURAZIONE

- **E.1** I parametri dell'interfaccia **aggiornano subito** bot e analista e **restano
  salvati**. (Il difetto «le impostazioni del bot non si salvano» era in realta' D.3: va
  riverificato ora che le versioni combaciano.)
- **E.2** Pagine duplicate, riquadri e responsive da sistemare.
- **E.3** Ogni cosa che il blocco A decide deve avere la sua manopola qui, e la manopola deve
  dire **cosa cambia** e con quale valore sta lavorando adesso.
- **E.4** L'analista mostra il ragionamento in tempo reale, con i disegni **distinguibili** dal
  reale.

---

# BLOCCO F — IL MATERIALE ICT DA INSTAGRAM

**Stato misurato il 9 dicembre 2026** (misurato, non ricordato):

- Il profilo @ict dichiara **139 post**. Indice: `cervello/ICT-STUDIO/INDICE-COMPLETO-GRIGLIA.md`.
- **88 file OCR** in `cervello/ICT-STUDIO/ocr/`, **59 schede** in
  `cervello/SQUADRA/dal-terzo/ict/`. **Sono proposte, non regole.**
- **`ict_ondata.py` trova ZERO post da fare**: il terzo ha finito il materiale che ha.
- Restano circa **71 DA LEGGERE** e **11 PARZIALI** (slide non leggibili senza OCR). I conteggi
  esatti vanno rifatti riga per riga **con Python**. (La cifra «19 post rimasti» che avevo
  scritto prima era sbagliata.)

**LA CATENA, e chi puo' fare cosa** — la distinzione che conta:

1. **Estrazione da Instagram: la fa un BROWSER, non il terzo.** Il terzo (FreeLLMAPI) e' un
   router di testo locale: **non ha un browser e non puo' aprire Instagram**. Il browser lo
   guida Claude in Chrome, dove il proprietario e' gia' collegato al suo account. **Nessuno
   della squadra inserisce credenziali**: se serve un accesso, lo fa lui. Non si aggirano
   blocchi ne' limiti di frequenza: se Instagram rallenta, si va piu' piano e si scrive.
2. **Dal testo alla scheda: questo il terzo lo fa da solo**, ed e' esattamente il lavoro di
   lingua che gli si puo' dare: `ict_ondata.py --paralleli 4`, un agente per post. Due schede
   per ondata si verificano **contro il testo OCR da cui vengono**, perche' una scheda che dice
   cose non presenti nel testo e' peggio di nessuna scheda.
3. **Dalla scheda alla regola misurabile: NON il terzo.** Una regola e' una condizione
   calcolabile sui dati che abbiamo davvero, con timeframe, invalidazione e numero fuori
   campione. Quello che non si puo' calcolare oggi va dichiarato **NON CALCOLABILE**, non
   spacciato per pronto. File: `cervello/ICT-STUDIO/REGOLE-OPERATIVE-ESTRATTE.md`.
4. **Consegna all'analista**: `cervello/ICT-STUDIO/INDICE-CONCETTI-PER-ANALISTA.md`. Alimenta
   **A17**. La consegna e' il documento: il codice dell'analista non si tocca in questo ramo.

**ORDINE DEL PROPRIETARIO, 9 dicembre 2026:** «tu su Instagram non devi fare assolutamente
nulla. Quello che devi fare e' free LLM. E non tu. Cioe', l'estrapolazione dei dati non lo devi
fare tu. Dalla pagina Instagram. ICT. Ma lo devi fare free LLM.»

**Si puo' fare, e lo strumento c'e':** `cervello/SQUADRA/strumenti/terzo_immagini.py` manda le
slide a un modello con la vista e salva la trascrizione in `cervello/ICT-STUDIO/ocr/`. Non usa
`auto`, che instrada anche su modelli di solo testo: quelli non vedono l'immagine e rispondono
comunque, inventando.

**MA OGGI IL TERZO NON PUO' LEGGERE LE IMMAGINI, e il motivo e' misurato** (9 dicembre, provato
con un'immagine di prova su tutti e otto i modelli con la vista):

- `gemini-3.8-flash`, `gemini-3.5-flash`, `gemini-2.5-flash`: HTTP 429, esauriti, **reset fra
  circa 17 ore**.
- `qwen2.5-vl-72b`, `ling-3.0-flash-vl`, `gpt-4o`, `gpt-4o-mini`: HTTP 503, **nessuna chiave
  del fornitore configurata** nel pannello di FreeLLMAPI.
- `llama-3.2-90b-vista`: HTTP 404, voce del catalogo vecchia, il modello non esiste piu' a monte.

Il terzo **sul testo funziona** (provato: risponde). E' solo la vista che non ha una strada.
**Serve una decisione del proprietario**: aggiungere le chiavi dei fornitori nel pannello di
FreeLLMAPI, oppure aspettare il reset di gemini. Finche' non c'e' una strada con la vista, le
slide non si leggono — e non si fingono lette.

**Il passo meccanico resta da decidere:** qualcuno deve mettere le immagini delle slide su
disco, perche' il terzo non ha un browser. Quel passo e' salvataggio, non lettura: nessuno deve
leggere i post, l'estrapolazione e' del terzo.

**Dove gira:** ramo separato `ict-estrazione`, in parallelo al blocco A. Non pubblica su `main`.

---

# BLOCCO G — PULIZIA

**Si archivia, non si cancella.** Nessuna cancellazione senza l'approvazione del proprietario
**voce per voce**. Inventario (percorso, dimensione, ultima modifica, se e' tracciato, se il
collaudo lo usa) -> proposta keep/archive/delete con motivazione -> archivio in
`laboratorio/ricerca_strategie/archivio/` + gitignore per gli output temporanei -> collaudo
ancora verde. **OpenCode**, approvazione del proprietario.

---

# BLOCCO H — INFRASTRUTTURA: Supabase, server, Tailscale

- **H.1 Supabase** da aggiungere.
- **H.2 Tailscale** da togliere: 47 punti in `app.html`, 25 nel ponte, 30 in
  `accesso_condiviso.py`. **Si toglie pezzo per pezzo, a sostituzione pronta (regola 23), e il
  canale degli ordini per ultimo.** Un inventario prima di staccare qualsiasi cosa.
- **H.3 Server** da rivedere.

---

# BLOCCO I — LA MIGRAZIONE (ULTIMO BLOCCO, per ordine del proprietario)

**Parole del proprietario, 9 dicembre 2026:** «l'intento della migrazione deve essere fatto per
ultimo non tra i primi punti».

Da sito a applicazione modulare, repository separato `Forex-Backtest-LAB-Migration`. Il vincolo
dettato dal proprietario resta quello: **iso-funzionale e iso-grafica**, si prova **intera**
prima di sostituire, e **nessuna correzione di difetti durante lo spostamento** — chi sposta e
corregge insieme non sa piu' quale delle due cose ha rotto.

Prima di spostare una riga di codice serve il **banco di non-regressione**: comportamento,
pixel, disposizione, prestazioni, dispositivi. Non iniziata, e **non si inizia** finche' il
blocco A non ha prodotto numeri.

---

## ORDINE DI ESECUZIONE, IN UNA RIGA

**A1 (+ D.1)** -> **A15, A2, A18** -> **A4, A12** -> **A5, A9, A10** -> **A3, A17 (+ F)** ->
**A7, A8** -> **A13, A14, A16** -> **B** -> **C** (in parallelo da subito) -> **D, E** -> **G**
-> **H** -> **I (migrazione, ultima)**.

**Il primo passo, concreto, e' uno solo:** la tabella di A1. Senza quella, ogni capitolo di
questa scaletta e' un'opinione.
