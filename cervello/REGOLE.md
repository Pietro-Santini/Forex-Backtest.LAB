# Regole non negoziabili

Valgono per ogni agente, ogni sessione, ogni automatismo. Le cambia solo il proprietario.

## Soldi e conti
- **Mai conti con soldi veri.** Kraken solo sul conto **simulato**; MT5 solo su conto **demo**. Un
  agente non apre, chiude o modifica posizioni reali, nemmeno "per provare".
- **Mai chiavi API nel repository, nel cloud o nei messaggi.** Le chiavi Kraken stanno solo sul PC
  del proprietario (segreto cifrato con DPAPI) e non tornano mai all'app.
- **Mai permessi di prelievo** su nessuna chiave.
- **La sessione Telegram** non va mai nel repository né in servizi di terzi. Può stare **solo sul
  server Oracle del proprietario** (deciso il 6 ottobre 2026): disco del server, raggiungibile solo
  via Tailscale, mai copiata altrove.
- Nessuna VPN o documento di un altro paese per aggirare restrizioni.

## Pubblicazione
- Il sito si aggiorna da `main`. **Decisione del proprietario (6 ottobre 2026): Claude salva sul
  ramo di lavoro e pubblica da solo anche su `main`**, così il sito resta aggiornato, ma **solo con
  il collaudo verde** (`bash laboratorio/collauda.sh` → "Falliti: 0" da meno di 30 minuti): il
  controllo automatico `.claude/hooks/guardia_git.py` blocca il push su `main` altrimenti. Si
  pubblica unendo il ramo (merge), mai riscrivendo la storia.
- Ogni versione di `app.html` va con un nuovo `CACHE_NAME` in `sw.js` (schema `forex-backtest-lab-v2.0.x`), e
  i due file si pubblicano insieme.
- Prima di dire che una versione è online, controllare `CACHE_NAME` su `origin/main`.
- Niente `git push --force`, niente riscrittura della storia.
- **Ogni rilascio va applicato anche sul server Oracle e su Caddy.** Dopo push verde e release GitHub verde: sul server `cd /srv/fbl/progetto && git pull && docker compose -f server_oracle/docker-compose.yml up -d --build`; se cambiano Caddy o script di dominio rieseguire `FBL_DOMINIO=forexbacktestlab.duckdns.org bash server_oracle/prepara_dominio.sh`. Il PC/app in uso e i dispositivi mobili li aggiorna solo il proprietario; il server va allineato a ogni release.

## MAI AGGIORNARE L'APPLICAZIONE IN USO — scritta il 19 novembre 2026, dal proprietario

> «Il mio PC non lo devi toccare per quanto riguarda un aggiornamento: il programma deve continuare
> a girare senza essere riavviato. Sono io che pigio il pulsante aggiorna per poterlo aggiornare,
> non tu. Mai aggiornare l'applicazione in uso.»

- **Nessun agente pubblica, scarica o installa l'applicazione che il proprietario sta usando.**
  Niente `POST /aggiorna-app`, niente `GET /aggiorna-app`, niente download di `app.html`/`sw.js`
  nella sua installazione, niente lancio di `ForexBacktestLAB.exe` o dell'installer, niente
  riavvio del ponte o del programma.
- **Il push su GitHub e' l'ultimo passo dell'agente.** Da li' in poi il lavoro e' finito: il sito
  si aggiorna da solo, e **l'applicazione la aggiorna il proprietario quando vuole**, premendo lui
  il pulsante. Una versione su `main` e verde non e' un invito ad andarla a installare.
- **Il collaudo si misura sul repository e sui banchi**, non sull'installazione in uso. Per sapere
  che cosa gira davvero sul PC si legge `/health` **in sola lettura** e lo si riferisce; non si
  cambia.
- Il motivo non e' formalita': quell'app tiene aperte posizioni e sale automatiche. Un riavvio o
  una sostituzione di file decisi da un agente chiudono o interrompono operazioni in corso, e i
  soldi non si riavviano.

## REGOLA DEL PONTE FRA LE FINESTRE — scritta il 16 novembre 2026, dal proprietario

> «per le posizioni la prioritaria è la pagina madre, per il discorso sale aperture automatiche.»

Tradotta in regola operativa, perché valga per tutti i fronti aperti:

- La **madre** (slot 0; se manca, lo slot più basso fra quelli aperti) è l'**autorità unica** per
  tutto ciò che **agisce** sul conto: aperture automatiche, segnali delle sale, chiusure, stop,
  target, suoni di apertura/chiusura, scritture nel Journal.
- Le finestre duplicate **non rilevano niente per conto proprio** e **non aprono niente**: ereditano
  lo stato dal canale fra finestre, **in silenzio** (il parametro «silenzioso» che il progetto già
  usa altrove, riga ~59529: *la UI si aggiorna, la transizione non si racconta*).
- Conseguenza voluta: con due duplicate aperte lo stesso segnale non parte tre volte (misurato: 3
  aperture, 3×4 posizioni invece di 4). Sui soldi veri è tre volte il rischio.
- Vale anche per il **replay**: un solo orologio, la madre avanza e pubblica l'istante.
- **NON** vale per il mirino, che continua a viaggiare in tutte le direzioni.

## Qualità
- Nessuna correzione senza test che la dimostri (`laboratorio/`).
- `bash laboratorio/collauda.sh` deve essere verde prima di proporre una modifica.
- Nessun identificativo di modello AI in commit, codice o pagine.
- Si risponde e si scrive in italiano, in modo che lo capisca anche chi non è sviluppatore.
- L'email del proprietario non va mai mandata a servizi esterni.


---

## REGOLA DEL PROPRIETARIO (11 novembre 2026, sera): SI LAVORA CON I SUBAGENTI

Parole sue: «mi raccomando, per tutte queste cose applica sempre dei subagenti per smistare i
compiti. D'ora in poi e' una regola. E' una regola da seguire, cosi' almeno abbiamo un piano
migliore su cui andare a modificare le cose in maniera piu' curata, precisa, tecnica, e per
scovare meglio quelli che sono errori o perfezionamenti in merito.»

E i subagenti devono anche PENSARE, non solo eseguire: «magari anche di attribuirgli quella che e'
una sorta di intelligenza, per cercare di capire se possono migliorare il fatto o meno, se quello
che dico io puo' essere implementato in una maniera migliore. Perche' io sono un essere umano,
quindi una macchina magari in determinate cose puo' anche pensarla meglio, puo' vedere degli
aspetti dove un essere umano non ci arriva. Quindi assolutamente, se riesci a indicarmi come
migliorare delle cose, ben venga, sono molto aperto a dei consigli. Sia visivi che tecnici che di
sistema che di progettazione.»

**COME SI APPLICA, in pratica:**
1. Ogni fronte di lavoro (un difetto, una famiglia di difetti, una misura) va dato a un subagente
   dedicato, col contesto gia' dentro il prompt: dov'e' il repo vero, le regole del progetto, le
   misure gia' fatte, e il vincolo di NON lanciare `collauda.sh` (apre 20 browser invisibili per
   2,4 GB, e il proprietario sta lavorando sulla stessa macchina).
2. Fronti indipendenti in parallelo, mai due agenti sugli stessi file.
3. Al subagente si chiede di MISURARE prima di curare, e di dichiarare che cosa resta ipotesi.
4. **Gli si chiede anche un parere**: se la richiesta si puo' realizzare meglio di come e' stata
   formulata, deve dirlo con la motivazione. Il proprietario vuole quel parere, non l'obbedienza.
5. Un banco che misura un difetto ancora aperto resta FUORI dal repo (cartella
   banchi_aperti_forex nei Documenti): un banco rosso non si committa.
6. Chi coordina non ripete il lavoro degli agenti: raccoglie, verifica, cura, collauda e pubblica.

Gli agenti del progetto sono in `.claude/agents/`: `regista` (coordina), `collaudatore`,
`cacciatore-instabilita`, `sentinella-sicurezza`, `guida-neofita`.


---

## REGOLA DEL CLOUD — scritta il 12 novembre 2026, dopo la terza bolletta a sorpresa

**IL FATTO CHE L'HA RESA NECESSARIA.** Console Firebase, 12 novembre: **scritture 22.000 su
20.000 al giorno, quota SUPERATA**, letture 44.000 su 50.000 (l'88%). Il pannello dell'app, nello
stesso giorno, diceva **81 scritture**. Un rapporto di 270 a 1 fra quello che il programma crede
di fare e quello che succede davvero. Non e' la prima volta: era gia' successo il 9 novembre
(14.000 contro 102) e il 31 ottobre. Tre volte lo stesso schema, tre volte scoperto dalla
bolletta e non da noi.

### LE CINQUE REGOLE

**1. Ogni operazione verso il cloud passa da un tetto, e il tetto sopravvive alla riapertura.**
Scritture e letture hanno tetti SEPARATI, perche' le quote sono separate: un solo contatore
farebbe smettere di salvare i dati per colpa delle letture. Oggi: 3.000 scritture e 5.000 letture
al giorno, contro 20.000 e 50.000 gratuite. Il conto sta in `localStorage`, non in memoria: in una
WebView le ricariche sono frequenti, e un tetto che riparte da zero a ogni ricarica **non e' un
tetto, e' un'illusione** (misurato: e' successo per le scritture il 10 novembre e per le letture
il 12, lo stesso giorno in cui le ho aggiunte - lo ha trovato il banco, non la bolletta).

**2. Non si legge un documento per sapere un numero.** Il conteggio delle operazioni gia' sul
cloud veniva fatto rileggendo l'INTERO documento a ogni salvataggio. Un numero che si puo'
ricordare non si rilegge mai: si tiene in memoria e si aggiorna dopo ogni scrittura riuscita, e si
rilegge solo la prima volta o dopo un errore.

**3. Un ascolto non e' gratis: ogni arrivo e' una lettura.** I quattro ascolti permanenti
(session, grafico, collegamento, preferenze) producono una lettura a testa OGNI VOLTA che un
altro dispositivo scrive quel documento. Con tre dispositivi accesi, una scrittura ne genera due,
per ognuno dei quattro documenti. **E' il moltiplicatore che nessun pannello vedeva**, perche'
l'app conta le proprie chiamate e non quello che arriva. Prima di aggiungere un ascolto, si
calcola quante letture produrra' con N dispositivi accesi.

**4. Quando una lettura fallisce, non si riscrive tutto.** Se il conteggio non riesce, il codice
cadeva nel ramo di ripiego e rimandava la FOTOGRAFIA INTERA. Un ripiego che costa cento volte
l'operazione normale non e' un ripiego: e' un moltiplicatore che si accende proprio quando le cose
vanno male. Il pannello del proprietario segnava `cloudTradesInviati: 3469`: non erano operazioni
nuove, era lo storico rimandato piu' volte.

**5. Il pannello dell'app non e' la verita': la console lo e'.** Il pannello conta le chiamate
che l'app fa; la console conta le operazioni che Firebase registra - comprese quelle degli
ascolti, delle Cloud Functions e degli altri dispositivi. **Quando i due numeri divergono di piu'
di dieci volte, la differenza E' il difetto**, e va cercata prima di toccare qualunque altra cosa.

### COME SI CONTROLLA, in trenta secondi
Nella console di Firebase, pagina «Uso del prodotto»: scritture e letture del giorno. Nell'app,
pannello del traffico: `budgetStato()` e `budgetLetture()` danno il conto per documento, cioe'
**chi** consuma. Se il rapporto fra i due supera dieci, si apre un'indagine.

### COSA NON VA FATTO, e perche'
- **Alzare il tetto per far sparire l'avviso.** Il tetto non e' il problema, e' il misuratore.
- **Rendere un banco piu' tollerante perche' cade.** Il 12 novembre il banco
  `cloud_incrementale` cadeva a intermittenza anche su GitHub: misura la regola «identico = non
  si scrive», su cui si regge tutta la bolletta. Un banco cosi' si tiene severo finche' non si sa.
- **Fidarsi di un banco che si salta.** Le prime tre prove del tetto delle letture passavano
  SENZA MISURARE NIENTE, perche' il modulo del cloud non partiva nel banco e si uscivano con un
  `return`. Un banco che si salta da' una sicurezza falsa, peggio di uno rosso: se la condizione
  che serve a misurare non c'e', la prova deve CADERE, non saltare.
## L'ORA SUL GRAFICO E' SEMPRE QUELLA LOCALE (19 novembre 2026)

Deciso dal proprietario, con queste parole: «io devo sempre vedere l'ora locale, non l'ora del
broker».

Il grafico, l'asse del tempo, i cartellini e il Trade Journal mostrano l'ora del DISPOSITIVO
(`selectedTimeZone`, rilevato in automatico). L'ora del server del broker si usa solo per i
conti interni - per esempio per sapere quando chiude il mercato, che e' la mezzanotte del server
riportata all'ora di Roma (`fblChiusuraMinutiLocali`) - ma non si mostra MAI come orario delle
candele, e non si propone nemmeno come scelta.

PERCHE' NASCE QUESTA REGOLA: il 19 novembre lui aveva segnalato un'asse «sfasato di un'ora»
confrontando con un grafico che mostrava l'ora del server (FTMO: UTC+2, cioe' un'ora avanti
rispetto a Roma d'inverno). Misurata tutta la catena, l'app aveva ragione. La tentazione, a quel
punto, era aggiungere un interruttore per mostrare l'ora del broker: lui ha detto di no, e la
risposta vale per sempre - una differenza di un'ora con MT5 e' NORMALE e non va «curata».

---

# REGOLE SUL TEMPO E SUI DATI DEL GRAFICO — 21 novembre 2026

**Scritte dopo la caccia allo scarto `-9000`**, che ha tenuto fermo il proprietario per un'intera
giornata. Valgono per **ogni modello di AI, ogni agente, ogni sessione**. Non si saltano, non si
"adattano al caso", non si rimandano. Chi non può rispettarne una lo dice e si ferma.

## 1. Prima si MISURA LA SORGENTE, poi si tocca il codice

Quando un orario, una data o una candela sono sbagliati, la prima cosa che si fa è **chiedere al
servizio che quei dati li produce**, non leggere il codice del grafico:

```
curl.exe -s "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=5"
```

Si guarda **`utc_offset_seconds_applied` per primo**. Se non è un fuso plausibile (vedi regola 3),
la caccia finisce lì: il grafico non c'entra.

> Perché: il 21 novembre questa misura ha chiuso in un colpo un problema su cui erano state
> proposte, senza prove, almeno cinque cause diverse nel codice del grafico. **Ogni ipotesi non
> misurata è costata un giro al proprietario.** Un comando di dieci secondi valeva più di tutte.

## 2. Non si dichiara risolto, né "probabilmente è questo", senza una misura

Vietate le frasi «la causa più probabile è…», «dovrebbe essere…», «la correzione è applicata ma va
provata» presentate come avanzamento. Si dice **una** di queste tre cose:

- «**Misurato**: ecco il numero, ecco il comando che l'ha prodotto, ecco il test che lo blocca.»
- «**Non riprodotto**: ecco cosa ho escluso, ecco il dato preciso che mi serve.»
- «**Non lo so ancora.**»

Una causa raccontata bene ma non misurata è **peggio** di un «non lo so»: manda il proprietario a
provare cose che non cambiano niente.

## 3. Il fuso del broker: nessun numero dedotto da dati fermi

- Lo scarto del server si misura **solo** da un tick **fresco** e **più nuovo dell'ultimo visto**.
- `grezzo = scarto − età del tick`: con un tick fermo esce un numero **più piccolo di qualunque
  fuso reale**. Sotto **UTC−1** non è un fuso, è l'età di un tick
  (`_SCARTO_MINIMO_PLAUSIBILE`, in `mt5_feed_server.py` **e** in `bridge.py`: la funzione è
  duplicata, si correggono **tutti e due**).
- Un numero che non ha passato tutte le guardie **non si scrive su disco** e, se già scritto da una
  versione vecchia, **non si rilegge**.
- Senza tick freschi (sabato e domenica) lo scarto viene dal **calendario** dell'ora legale
  europea, non da un valore salvato di un'altra stagione.
- Un multiplo tondo di mezz'ora **non è una prova** che il numero sia un fuso: `-9000` lo era.

## 4. Il mercato è aperto se MT5 trasmette. Punto.

Parole del proprietario: «semplicemente lo capisci dal trasferimento di dati derivato da MT5».
**Mai** orari fissi, mai «chiude alle 22», mai regole sul weekend scritte a mano: ci sono asset che
il fine settimana trasmettono. L'ultima candela che l'app mostra è **l'ultima che MT5 ha dato**.

## 5. Mai dati falsi. Meglio meno, e detto

- Mai candele **inventate** oltre l'ultima candela reale.
- Mai candele di **un'altra risoluzione** sotto la scritta del time frame scelto
  (`fblControllaPassoDopoCambioTf`): se la ricarica non riesce si torna alla risoluzione vera e
  **lo si scrive nella barra di stato**.
- Nei **buchi** del dato (su XAU/USD c'è una pausa vera di 76 minuti al giorno) si salta alla
  candela reale successiva: non si riempie il buco e non si lascia l'utente bloccato a premere.
- Il passo di una serie si misura sulla distanza **più frequente**, mai sulla media: i buchi la
  falsano.

> Un grafico vuoto si vede. Un grafico **falso** no, e ci si opera sopra con soldi veri.

## 6. Un commento non è una cura

Il difetto `-9000` è vissuto per settimane sotto un commento che descriveva già la cura giusta
(«basta superare i 5 minuti di età») mentre la riga sotto diceva `> 86400`, cioè 24 ore.

**Quando un commento nomina un numero o una soglia, quel numero deve stare in un test.** Se il
test non c'è, il commento è una speranza. Chi legge un commento del genere durante un lavoro
qualunque **verifica la riga**, anche se non è quello che stava facendo.

## 7. Ogni modifica a `app.html` passa dal controllo di sintassi

Un solo apostrofo dentro una stringa (`l'etichetta`) ha rotto **un intero blocco `<script>`**: non
una funzione, tutte quelle del blocco. L'app sarebbe partita morta.

```
node laboratorio/strumenti/sintassi_app.mjs
```

Si lancia **subito dopo l'ultima modifica**, prima di qualunque altra cosa, e comunque sempre prima
di pubblicare. Attenzione agli accenti e agli apostrofi italiani dentro le stringhe JavaScript.

## 8. Prova del rosso, sempre

Nessuna correzione entra senza aver visto il test **fallire prima**: si rimette la riga vecchia, si
controlla il rosso, si rimette quella nuova, si controlla il verde. Senza questo passaggio non si
sa se il test misura la cura o il vuoto.

## 9. Un difetto che torna è un difetto mai chiuso

Se il proprietario dice «questo era già stato risolto», la risposta **non** è ricorrere alla
memoria: si va a vedere **perché la guardia non ha retto** e si scrive in `cervello/BUG.md` la
causa vera, la prova del rosso e il test. Un fix senza test non è un fix: è un fix che tornerà.

## 10. Il PC del proprietario si LEGGE, non si tocca

Vale la regola «MAI AGGIORNARE L'APPLICAZIONE IN USO» anche per i file di appoggio del servizio
(per esempio `%APPDATA%\ForexBacktestLAB\scarto_server.json`): si **leggono** per misurare e lo si
riferisce. Non si cancellano, non si riscrivono, non si riavvia niente. La cura si scrive nel
codice, in modo che un valore sbagliato già sul disco venga **rifiutato alla lettura** e il
proprietario non debba fare nulla a mano.

## 11. La memoria del progetto si AGGIUNGE, non si sostituisce

`cervello/DIARIO.md`, `cervello/BUG.md`, `cervello/LEZIONI.md` si scrivono **in testa**, lasciando
sotto tutto quello che c'era. Mai riscrivere il file, mai «ripulirlo», mai accorciarlo.

> Il 21 novembre 2026 `DIARIO.md` e' stato trovato **troncato da 8059 righe a 21**: una sessione
> precedente lo aveva riscritto con la sola voce del giorno, cancellando tutta la storia del
> progetto. E' stato recuperato da `git show HEAD:cervello/DIARIO.md` prima di pubblicare.

Prima di ogni commit si guarda `git diff --stat` sui file di `cervello/`: se compaiono
**cancellazioni** dove ci si aspettavano solo aggiunte, ci si ferma e si recupera.

## 12. Una posizione per indicatore/strategia, salvo scala di TP — scritta il 30 novembre 2026 dal proprietario

> «Continua ad aprire posizioni multiple per lo stesso indicatore. La regola vige: o una singola
> posizione per strategia/indicatore, oppure più posizioni solo quando si vogliono mettere più TP
> prima di arrivare al target finale. Sperimenta sotto questo punto.»

- Per ogni coppia **(indicatore/strategia, asset)** può esserci **una sola posizione aperta**.
- Le **multiple sono ammesse solo** se fanno parte di una **scaletta di take profit** dichiarata
  (TP1/TP2/TP3 sullo stesso segnale, con gestione dello stop dopo ogni TP), non perché il segnale
  è stato ricalcolato due volte o perché due time frame hanno generato lo stesso setup.
- Il dedup va fatto su chiave stabile **tempo assoluto della candela + direzione + strategia**, non
  sull'indice relativo della barra (causa già pagata e corretta il 30/11 sul No-Wick).
- Ogni apertura multipla non dichiarata come scaletta TP è un **difetto**, non una strategia: va
  misurata, corretta e coperta da test.
- Il proprietario chiede inoltre che l'attività resti **attiva in background**: ogni posizione
  aperta e chiusa va ripresa dalle analisi continue e dal confronto col backtest, senza fermare
  la sessione live.

## 13. Sperimentazione libera in demo e controllo H24 delle posizioni — scritta il 30 novembre 2026 dal proprietario

> «Hai massima libertà di creatività in live sul demo di sperimentazione per capire come funzionano
> le strategie e come perfezionarle. Deve esserci un controllo costante sul movimento del mercato
> per le posizioni aperte, per dire se chiuderla in anticipo in profitto qualora la posizione vada a
> invalidarsi nel tempo. Lavora anche sulle notizie in tempo reale se riesci a unirle. Sposta TP,
> sposta SL a BE, stop-profit, modifica tutto in tempo reale. Mentre fai tutto scrivi sui file
> importanti, e lavoraci subito sotto in background con agenti specifici H24 per migliorare il
> sistema, front end e back end, in live e storico a 360°.»

- **Massima libertà di sperimentazione sul conto demo**: si possono provare ingressi, stop, target,
  scalette TP, BE, stop-profit e chiusure anticipate; ogni prova deve essere **misurata e scritta**,
  non lasciata come impressione.
- **Solo DEMO**: nessuna libertà vale per il conto reale, che resta vietato senza approvazione
  scritta e nuova misurazione. Nessun prelievo, mai.
- **Controllo costante H24 delle posizioni aperte**: verificare a ogni ciclo se la struttura che ha
  giustificato l'ingresso regge ancora; se il profitto è a rischio e la validazione non regge,
  chiudere in anticipo in profitto, spostare SL a break-even, portare a stop-profit o modificare il
  TP. Ogni azione con motivo numerico journalato.
- **Notizie in tempo reale**: se collegabili, integrarle nei filtri (finestra High impatto); se non
  disponibili, dichiarare «dato non disponibile» e non inventarle.
- **Tracciabilità totale**: ogni apertura, modifica e chiusura va scritta nei file condivisi
  (`ESITI_TRADE_CONDIVISI.*`, `ML_POST_TRADE.*`, `REGISTRO_TRADE_LIVE.*`, `osserva_trade_eventi.*`),
  così gli agenti di background H24 possono migliorare insieme front end, back end, live e storico.
## 14. Chiusura anticipata automatica — solo demo, solo in profitto (deciso il 30 novembre 2026)

Il proprietario ha scelto, fra tre opzioni, la numero 2:

- **La chiusura anticipata automatica è ammessa SOLO se tutte queste condizioni sono vere**:
  1. il conto è **demo** (`reale=false` e `trade_mode=0`), verificato prima di agire;
  2. la posizione è **in profitto** al momento della chiusura (profitto netto > 0);
  3. la struttura che ha giustificato l'ingresso **si è invalidata**, con motivo misurato.
- **Mai in perdita**: se la posizione è in perdita, il sistema può solo scrivere una proposta, non chiudere.
- **Mai su conto reale**: se il conto non è demo, la funzione si rifiuta e scrive il motivo.
- **Tetto giornaliero** delle chiusure automatiche (default 20, dichiarato nello script); raggiunto il tetto, solo proposte.
- **Journal obbligatorio** per ogni chiusura: ticket, simbolo, direzione, profitto al momento, struttura rotta, motivo, istante UTC, esito HTTP.
- **File**: `laboratorio/ricerca_strategie/chiudi_su_invalidazione.py` (o nome equivalente), con selftest che dimostrano il rifiuto su conto reale, il rifiuto in perdita e l'accettazione in profitto su demo simulato.
- La regola §12 resta valida per tutto il resto: nessun agente chiude una posizione **in perdita** o **senza invalidazione** senza ordine esplicito del proprietario.

- (5 dic 2026) Usa sempre subagenti per lavorare in modo organizzato su punti precisi (un subagente per punto/tema/capitolo), per tutto il progetto e per tutti i capitoli. Coordinare i risultati e aggiornare la lista/file di stato dopo ogni passo verificato.

## 15. Si misura QUALE codice sta girando, prima di cercare il difetto nel codice — scritta l'8 dicembre 2026

Il difetto piu' costoso di questa settimana non era nel codice: era che **il codice corretto non
stava girando**. Il proprietario segnalava «le impostazioni del bot non vengono salvate»; la
funzione di salvataggio era giusta, corretta due volte (2 e 7 dicembre) e con i suoi banchi verdi.
L'app aperta dall'icona era la 2.2.202.

LA CATENA, misurata l'8 dicembre 2026:

1. `const FBL_VERSIONE` in `app.html` era ferma a **2.2.185**, `CACHE_NAME` in `sw.js` a **2.2.205**.
   Divergenti dal commit `4b21a1e` (4 dicembre), che nel messaggio dichiarava «Versione app 2.2.187».
2. `bridge.py`, in `percorso_app()`, se i due numeri non combaciano serve la copia **congelata
   dentro l'eseguibile** e scarta `app_aggiornata/`. La regola e' giusta; il repository la violava.
3. `GET http://127.0.0.1:8000/health` → `{"versione":"2.2.202","da":"copia installata"}`,
   mentre `app_aggiornata/sw.js` diceva 2.2.204.
4. `GET http://127.0.0.1:8000/impostazioni-bot` → `salvato_at` 2026-12-02T20:07:23.000Z, chiavi
   `[analisi, generale, indicatori, master, ml, sessioni]`: **senza** `conto`, `profilo_rischio`,
   `chiusuraAutomatica`. Esattamente la copia che il 2.2.202 sa produrre.

LE DUE REGOLE CHE NE ESCONO:

- **Prima di cercare un difetto in `app.html`, misurare quale copia gira**:
  `curl -s http://127.0.0.1:8000/health` e leggere `app.versione` e `app.da`. Se dice
  `"da": "copia installata"` mentre esiste `app_aggiornata/`, il difetto e' la versione, non la
  funzione. Senza questa misura si corregge codice che nessuno esegue.
- **`FBL_VERSIONE` e `CACHE_NAME` sono un numero solo.** Si alzano insieme, a ogni modifica di
  `app.html`. Banco: `laboratorio/ponte/test_coppia_versione_servita.py`.

E UNA TERZA, piu' scomoda: **un passo di collaudo che non e' mai stato visto fallire non e' una
guardia, e' una decorazione.** Il controllo `versione_app_html` esisteva dal 13 novembre 2026 e
avrebbe colto tutto questo il 4 dicembre. Non l'ha fatto perche' la sostituzione di `sed` in
`laboratorio/collauda.sh` non era `\1` ma il **byte di controllo 0x01**: le due variabili valevano
entrambe quel byte, erano sempre uguali, e il passo era VERDE A VUOTO da ventiquattro giorni
(`laboratorio/risultati/ultimo.md` del commit `7b25e29`: «✅ versione_app_html (0s)» con app.html
a 2.2.185 e sw.js a 2.2.204). **Ogni guardia nuova si prova in rosso prima di crederle** — e
quelle vecchie si riprovano quando coprono un difetto che e' passato comunque.

### 16. Una guardia nuova si scrive come lista di RIFIUTO, non di permesso

Scritta l'8 dicembre 2026, dopo averla sbagliata nello stesso giorno.

Dovevo chiudere un buco vero: gli apritori di posizioni erano QUATTRO, non uno. Ho messo una
guardia nel ponte che autorizzava solo due commenti ("FBL-Demo", "Manuale") e rifiutava tutto
il resto. I dodici test che ho scritto erano verdi. **Il collaudo completo l'ha misurata
rossa**: due banchi del ponte falliti, perche' un ordine a mercato senza commento e'
legittimo. In produzione avrebbe zittito l'app del proprietario e il bot dentro `app.html`,
che manda il nome della strategia come commento.

La regola: **una guardia nuova nomina quello che blocca, non quello che passa.** Una lista di
permesso decide anche per tutto quello che non hai pensato - e quello che non hai pensato e'
di solito l'uso vero del proprietario. Una lista di rifiuto, se e' incompleta, lascia aperto
un buco che si misura; una lista di permesso incompleta rompe il programma e non te ne accorgi
finche' non e' tardi.

Corollario: **i test che scrivi insieme alla guardia non bastano a dirla giusta.** I miei
dodici erano d'accordo con me perche' li avevo scritti io, con la mia stessa idea sbagliata in
testa. Quello che l'ha smentita e' il banco che esisteva PRIMA. Quindi: una guardia non si
dichiara pronta sui suoi test, ma su `bash laboratorio/collauda.sh` verde.

Banco: `laboratorio/ponte/test_apritore_unico.py`.

### 17. Un banco non scrive mai dove scrive il programma vero

Scritta l'8 dicembre 2026, dopo aver creduto di aver perso una misura da 500 voci.

`dati/ordini_ponte.json` - il giornale su chi apre le posizioni, la prova su cui si basa tutto
il lavoro dell'apritore unico - l'ho trovato ridotto a 692 byte con dentro i ticket finti 111,
222, 333. Li aveva scritti `test_order_close_batch.py` durante il collaudo: usava un
MetaTrader5 finto, nessun ordine vero, nessuna rete - **ma scriveva su un file vero**.

Il punto che rende questo difetto peggiore di un test rosso: **un file di dati sovrascritto non
fa rumore.** Non rende rosso niente, non stampa un errore. Il danno si scopre mesi dopo, per
caso, mentre si cerca una misura che non c'e' piu'. Ogni collaudo lo rifaceva.

La regola: **prima di scrivere un banco, si guarda DOVE finisce quello che scrive.** Se il
codice sotto prova calcola da se' il percorso di un file, il banco lo dirotta in una cartella
temporanea; e se il programma non permette di dirottarlo, si aggiunge il modo di farlo al
programma (qui: `FBL_CARTELLA_DATI` in `_cartella_dati_bot()`, utile anche al proprietario per
spostare i dati senza ricompilare).

Dove va la riparazione: **non nel test che hai visto sporcare.** In questa cartella trentanove
banchi importano il ponte; riparare solo quello lascia scoperti gli altri trentotto e tutti
quelli futuri - lo stesso errore che aveva portato quattro motori ad avere ognuno la sua
guardia sugli ordini invece di una sola nella porta unica. Quindi: una fixture `autouse` in un
`conftest.py`, che vale anche per i banchi che nessuno ha ancora scritto.

Banco: `laboratorio/ponte/test_dati_isolati.py`; isolamento in `laboratorio/ponte/conftest.py`.

### 18. Una regola di sicurezza che tace per default non e' una regola

Misurato l'8 dicembre 2026. Il conto FTMO 1515430247 e' una challenge 2-Step vera: superare
il 5% giornaliero (circa 500 EUR su 10.000) **chiude il conto**, e il proprietario non era in
casa per aprirne un altro. Il programma girava con `modalita: libero` e **nessun limite
applicato**: ne' il 5% giornaliero, ne' il 10% totale, ne' un tetto alle posizioni. Nel
frattempo l'esecutore apriva, e le posizioni aperte erano arrivate a 17.

La causa non era un difetto del calcolo: `regole_challenge.py` calcola bene. Nelle
impostazioni del bot **mancava del tutto il blocco `conto`**, e `normalizza_config` cade sul
default «libero», cioe' «nessun limite». Un default prudente avrebbe fatto rumore; questo
taceva, e il silenzio somigliava al funzionamento.

Quindi: **ogni limite che protegge soldi o un conto si configura in modo esplicito e si
misura sul conto vero prima di dire che e' attivo.** Non basta che il codice del limite
esista; va misurato che la configurazione lo raggiunga. La misura e' una sola riga:
`puo_aprire_nuova_posizione(cfg, stato, posizioni, margine_pct, rischio_pct)` deve dire **no**
quando deve dire no. Se dice si' dove ti aspettavi un no, il limite non c'e'.

Blocco scritto per FTMO: `modalita: challenge`, `tipo_challenge: two_step`, daily 5%,
totale 10% sul balance iniziale, massimo 5 posizioni, margine massimo 20%, 0,5% per
operazione. Banco: `laboratorio/ricerca_strategie/conto_challenge_impostazioni_test.py`.

**E non era un difetto solo: era una forma.** Lo stesso giorno, chiedendo a OpenCode di
ATTACCARE la correzione invece di confermarla, sono venuti fuori altri tre casi, tutti uguali a
questo e tutti nel verso che **allarga** il limite:

1. **La base del drawdown giornaliero** era `equity_start_giorno`, nata come «l'equity di quando
   ho guardato il conto la prima volta»: 9625, mentre il balance con cui la giornata era davvero
   cominciata era 9962,16. Floor vero 9464,05, floor usato 9143,75: **318 EUR di perdita in piu'
   concessi**, ed era attivo in quel momento. Il drawdown giornaliero misurato era 0,28%; quello
   vero 2,90%: **dieci volte**. Ora il balance di inizio giornata si ricostruisce dallo storico
   (`balance_inizio_giornata`), e fra base ricordata e base vera vince la **piu' alta**, perche'
   base piu' alta = floor piu' alto = limite piu' stretto.
2. **La base di una fase oltre la prima**, se lo stato vecchio non la ricordava, cadeva sul
   capitale iniziale: con capitale 10.000, fine fase1 a 11.000 ed equity 10.500 la fase2
   risultava **superata** (+5,0%) mentre il profitto vero di fase era -4,55%. Ora in quel caso la
   base e' l'equity corrente (profitto di fase 0%, nessuna promozione) e lo stato lo **dichiara**
   con `base_fase_ricostruita`.
3. **Un capitale dichiarato troppo piccolo** allarga il limite come lo allargava il silenzio:
   capitale 9000 su un conto da 10.000 con equity 9500 dava drawdown totale 0% invece del 5%.
   Ora fra capitale dichiarato e capitale ricordato vince il **maggiore**.

Un livello sotto c'era anche questo, e l'ho scritto io: per sommare il realizzato del giorno
avevo usato `numero()`, che e' un convertitore di **prezzi** e scarta i negativi come dichiara il
suo codice. Buttava via ogni perdita e sommava solo i guadagni: +196,39 EUR invece dei -231,66
veri, cioe' una base piu' bassa, cioe' un limite piu' largo - lo stesso difetto che stavo
correggendo. Da qui due cose: **i soldi non si convertono con una funzione per i prezzi**
(`_numero_con_segno`), e **la correzione di un difetto va attaccata, non confermata**: tutti e
tre i casi li ha trovati OpenCode perche' gli ho chiesto di cercare dove sbagliavo io.

### 19. Un'unita' di misura che manca non si nota: si vede nei numeri che produce

Misurato l'8 dicembre 2026, dopo che il proprietario ha chiesto di migliorare le uscite
(«fargli chiudere prima le operazioni... riconoscere le invalidazioni... spostare meglio gli
stop a break-even o a stop profit, in tempo reale»). Quasi tutto quello che chiedeva **esisteva
gia'** in `controllo_posizioni_live.py`: invalidazione misurata, chiusura anticipata,
break-even, trailing, stop-profit, allineamento degli stop, due interruttori distinti. Non
funzionava.

Il manifesto `dati/MANIFESTO-MULTIASSET.json` **non esisteva su quel PC**, quindi
`pip_size_dichiarati` era `{}` e il pip non era noto per **nessun** asset. Nessun errore, nessun
allarme: il pip assente vale `None`, e `None` scivola dentro i calcoli senza protestare.

- La soglia di rumore dell'invalidazione diventava **0**: lo dicono 421 motivi scritti nel
  giornale di quel giorno, «pip non noto: soglia 0». Ogni minima rottura oltre il livello
  contava come struttura rotta, e il sistema **chiudeva invece di accompagnare**.
- `decidi_breakeven` portava lo stop **esattamente** sull'apertura, perche' il suo margine e'
  `0.1 * pip`. Quel margine esiste proprio perche', come dice il suo stesso docstring,
  «altrimenti lo spread da solo potrebbe far risultare una piccola perdita netta su un trade a
  pareggio».
- `decidi_trailing` e `decidi_stop_profit` ricevevano `pip=None`.

**Dove si vedeva, e dove no.** Non nel codice, che sembra giusto riga per riga. Nei numeri che
produceva: in un giorno **421 decisioni di chiusura contro 5 break-even e 6 trailing**. Un
sistema che accompagna le posizioni non ha quel rapporto. Quindi: quando una funzione non fa
quello che dovrebbe, prima di riscriverla si guarda **cosa ha prodotto**, e si controlla che
ogni unita' di misura che usa sia arrivata davvero.

La convenzione non si reinventa: era gia' dichiarata in `analista_ict.PIP_SIZE_MANIFEST`, e
`carica_convenzioni()` ora la legge da la' quando il manifesto manca, perche' due tabelle di pip
in due file sono due cervelli che prima o poi dicono numeri diversi. Il manifesto vince sempre
quando c'e', e la fonte di ogni pip e' scritta in `pip_fonte`, cosi' chi legge un motivo sa se
quel numero e' misurato sul broker o convenzionale.

Banco: `laboratorio/ricerca_strategie/pip_convenzione_uscite_test.py`.

### 20. Una MEDIA non e' una tariffa: per un costo si prende il massimo misurato

Scritta l'8 dicembre 2026, dopo che OpenCode ha riaperto deal per deal un numero che avevo
dichiarato «misurato».

La commissione di XAUUSD era `4,77 EUR/lotto`, ricavata dividendo l'addebito totale (3,48 EUR)
per i lotti totali (0,73) su 17 deal veri. Il calcolo e' giusto; il numero e' sbagliato. Guardando
i deal uno per uno, la tariffa non e' costante, perche' il broker arrotonda:

    0,01 lotti  ->  4,00 EUR/lotto   (otto casi, addebito fisso di 0,04 EUR)
    >= 0,02     ->  da 4,67 a 5,00 EUR/lotto

Gli otto deal piu' piccoli, cioe' i meno rappresentativi di come si opera, tiravano la media
sotto la tariffa vera. Una media pesata sui lotti pesa di piu' proprio i volumi che contano, e
nonostante questo il risultato restava ottimistico: non serve un errore aritmetico per ottenere
un numero falso, basta chiamare «tariffa» una media di tariffe diverse.

LA REGOLA. Quando un numero misurato serve a coprire un COSTO, non si prende la media: si prende
il **massimo misurato ai volumi che si usano davvero**. E' la stessa famiglia della regola 18
(la baseline di un limite viene dal contratto, non da «quello che c'era») e della 19 (l'unita'
mancante non da' errore, da' un numero plausibile): un costo sottostimato **non produce nessun
messaggio di errore**. Muove lo stop di break-even troppo vicino all'apertura e chiude in perdita
un trade che il giornale registrera' come «a pareggio». Il difetto si vede solo nel saldo.

E il corollario: una media di valori che NON dovrebbero variare e' un allarme, non un risultato.
Se la tariffa per lotto cambia da 4,00 a 5,00, la prima cosa da chiedersi non e' quanto vale in
media, ma perche' varia.

Banco: `laboratorio/ricerca_strategie/costi_uscita_test.py`
(`test_la_commissione_non_e_la_media_sui_lotti_ma_il_massimo_ai_volumi_veri`).

### 21. Chi fa cosa fra Claude Code e OpenCode — decisa dal proprietario l'8 dicembre 2026

Il motivo e' misurato e non discutibile: il piano di Claude Code era al **30% della sessione
settimanale il primo giorno della settimana**. Un decisore che finisce i token a meta' settimana
non decide piu' niente, e la squadra si ferma. La divisione del lavoro non e' una preferenza di
stile: e' quello che tiene la squadra accesa fino a domenica.

**A OpenCode il lavoro che consuma.** Tutto quello che e' lungo, ripetitivo o fatto di molti
giri di comandi e di lettura:

- il collaudo (`bash laboratorio/collauda.sh`, quindici minuti) e ogni riesecuzione dopo un
  rosso;
- le misure sui dati: storici, deal, candele, tabelle da ricalcolare, conteggi, controfattuali;
- l'esplorazione del codice quando la domanda e' «dove sta X» o «quante volte accade Y»;
- attaccare il lavoro appena fatto cercando il caso che lo rompe.

**A Claude Code il lavoro di precisione.** Quello che costa poco calcolo e molta attenzione:

- le decisioni: cosa si fa, con quale criterio, quale numero e' quello giusto e perche';
- le correzioni chirurgiche, dove sbagliare una riga sposta uno stop su un conto vero;
- la memoria del progetto (`REGOLE.md`, `DIARIO.md`): le lezioni le scrive chi decide;
- **la verifica finale e la pubblicazione: sempre e solo Claude Code.**

**LA VERIFICA FINALE NON E' UNA FORMALITA'.** OpenCode collauda e verifica; poi Claude Code
verifica *il lavoro e le verifiche di OpenCode*, come ultimo controllo prima del commit e del
push. Un collaudo riferito verde non e' un collaudo verde: si guarda il risultato, non il
riassunto. Lo abbiamo gia' pagato due volte in un giorno — l'8 dicembre 2026 ho riferito verde un
collaudo che era rosso, e la guardia della pubblicazione accettava un collaudo «in corso» come
se fosse finito. Chi pubblica risponde di quello che pubblica.

Il corollario pratico: **non si duplica il lavoro**. Se OpenCode sta girando il collaudo, Claude
Code non lo rilancia per controllare; legge il risultato sul disco
(`laboratorio/risultati/ultimo.md`) e lo confronta con quello che OpenCode ha riferito. Due
collaudi insieme, oltre a costare il doppio, si scrivono sopra gli stessi file.

### 22. Un tetto piu' corto del lavoro che racchiude non protegge: impedisce

Misurata l'8 dicembre 2026, e costata quindici minuti a vuoto.

Il risvegliatore dava a OpenCode un turno con un tetto di `900s`, scelto come «quindici minuti,
largo». Gli ho chiesto di far girare `bash laboratorio/collauda.sh`, che dura **da solo** circa
quindici minuti - il solo passo `ponte_python` ne prende 151. Il turno e' morto con una riga:

    Non risvegliato: turno oltre il tetto di 900s: interrotto

Nessun collaudo, nessuna risposta, e nessuno aveva sbagliato niente. La richiesta era impossibile
per costruzione, e il messaggio non diceva che il problema era il tetto: diceva solo che il tempo
era finito. Ho creduto per due giri che OpenCode fosse lento o bloccato.

LA REGOLA. Un tetto, un timeout, un limite di tentativi si **misura sul lavoro che racchiude**,
non si sceglie a sentimento. E il numero va scritto accanto alla misura che lo giustifica, come
ora nel risvegliatore: 2700s, perche' sono il collaudo piu' il lavoro di misura dello stesso
turno. Un limite senza la sua misura accanto e' un numero che un giorno taglia qualcosa di
legittimo.

Il corollario: quando un lavoro delegato torna vuoto, la prima cosa da guardare e' se **noi** gli
abbiamo lasciato lo spazio per farlo. E' la stessa famiglia della regola 15 (si misura quale
codice gira prima di cercare il difetto nel codice): si misura la richiesta prima di accusare
l'esecutore.

Banco: `cervello/SQUADRA/test_risvegliatore.py`
(`test_il_tetto_del_turno_e_piu_lungo_del_collaudo_che_racchiude`).

### 23. Una strada nuova si AFFIANCA alla vecchia. Si toglie la vecchia molto dopo

Decisa dal proprietario l'8 dicembre 2026, parlando di Tailscale, ma vale per ogni sostituzione:
Supabase al posto di Firebase, il dominio al posto di Tailscale, i moduli al posto di
`app.html`, un motore nuovo al posto di quello che c'e'.

Le sue parole: «lo si fa piano piano pezzo per pezzo con cautela, visto che e' un qualcosa di
sensibile e delicato che tiene tutto il funzionamento di connettivita' e gestione ponti».

**Perche' non e' prudenza generica.** Tailscale e' presente in 47 punti di `app.html`, 25 nel
ponte, 30 in `accesso_condiviso.py`, in tutto `server_oracle/`, nei banchi e nel collaudo
GitHub. Il guasto peggiore non e' un errore a schermo: e' il proprietario che, fuori casa, non
raggiunge piu' il ponte **mentre ha posizioni aperte su un conto vero**. Da li' non si torna
indietro con un comando.

LA REGOLA, in quattro righe.

1. La strada nuova si costruisce **accanto** a quella vecchia, con un interruttore che sceglie.
   Finche' dura, la vecchia resta accesa e funzionante.
2. Ogni collegamento che passava dalla vecchia ha la **sua prova** sulla nuova. Un elenco, non
   un'impressione.
3. Si spegne **un pezzo per volta, dal meno critico al piu' critico**, e fra un pezzo e l'altro
   si aspetta e si guarda: i guasti di rete non si vedono subito, si vedono quando la rete
   cambia. Il canale degli ordini e' sempre l'ultimo, perche' e' l'unico dove un guasto costa
   denaro.
4. Il codice vecchio si rimuove **alla fine**. Finche' un pezzo e' spento ma non rimosso,
   tornare indietro costa un interruttore; dopo la rimozione costa una pubblicazione.

Il punto che si dimentica: non si toglie la vecchia strada il giorno in cui la nuova funziona.
Si toglie il giorno in cui la nuova ha retto **abbastanza a lungo da non essere piu' una
novita'**. E quando il guasto colpirebbe il proprietario lontano da casa, e' lui a dire che quel
giorno e' arrivato.

### 24. Un banco che calcola l'atteso con la formula del codice non verifica niente

Trovata l'8 dicembre 2026 verificando la lista main, sul punto 56 (estensioni di Fibonacci).

Il proprietario aveva dato i numeri della sua figura: A = 4564,117, B = 4347,140, e i livelli
**1.618 = 4213,049**, **2.618 = 3996,072**. Il codice usa per r > 1 la formula
`B + (B - A) * r`, che su 1.618 restituisce 3996,07 - cioe' il valore che nella figura appartiene
a 2.618. Ogni livello di estensione e' spostato di un gradino. La formula giusta, quella che
riproduce la figura, e' `A + (B - A) * r`.

Il difetto e' banale. **Il motivo per cui e' sopravvissuto non lo e'.** Nel codice c'era scritto
che la formula era «verificata sul suo esempio», e c'era pure un banco. Ma il banco calcola il
valore atteso **con la stessa formula del codice**, e i numeri della figura non compaiono da
nessuna parte. Un test cosi' e' **circolare**: dimostra che il codice fa quello che fa. Resta
verde se il codice e' giusto e resta verde se il codice e' sbagliato; e dopo la correzione
tornera' verde appena si aggiorna l'atteso. Non ha mai protetto niente, e intanto faceva credere
che il punto fosse coperto - il che e' peggio di non avere test, perche' nessuno guarda piu'.

LA REGOLA. Il valore atteso di un banco viene **da fuori**: dai numeri che il proprietario ha
dato, da una figura, da un documento, da un conto fatto a mano e scritto nel commento, da una
fonte indipendente. Mai dalla funzione che si sta provando, e mai da una sua copia.

Due modi per accorgersene prima:
- se nel test compare la stessa espressione che c'e' nel codice, e' circolare;
- se il test **resterebbe verde anche invertendo** il comportamento del codice (cambiando pure
  l'atteso), non e' un test: e' una fotocopia.

Il banco di questo punto va riscritto con i numeri della figura, e li' dentro vanno scritti
4564,117, 4347,140, 4213,049 e 3996,072 in chiaro, cosi' chi legge vede da dove vengono.

### 25. Il budget dei token e' un vincolo di progetto, non un dettaglio

Misurato l'8 dicembre 2026, su richiesta del proprietario: piano Pro, **32% del settimanale
consumato in UN giorno su sette**, con azzeramento il 15 dicembre. Di quel passo i token
finiscono mercoledi' e la squadra resta senza decisore per meta' settimana.

Il conto e' semplice e va rifatto, non ricordato: resta il 68% per 6,5 giorni, cioe' circa
**10% al giorno** sostenibile. Oggi e' stato speso il triplo.

LA REGOLA, che e' la 21 applicata con un numero davanti.

- A Claude Code: decisioni, criteri, correzioni chirurgiche, memoria, verifica finale,
  pubblicazione. Niente altro.
- A OpenCode e ai subagenti: tutto cio' che e' lungo, ripetitivo o fatto di molte letture. Un
  subagente costa, ma il suo lavoro non entra nel contesto di chi decide: torna solo il
  risultato. Per questo tre subagenti in parallelo su tre blocchi costano meno di una lettura
  larga fatta in proprio.
- Nei messaggi alla squadra si chiede **l'esito e la riga del banco, non il racconto**.
- Non si rilegge cio' che si e' gia' misurato, non si rilancia cio' che gira gia', e non si
  guarda due volte lo stesso file sperando che sia cambiato.

Il motivo per cui questa e' una regola e non un consiglio: un decisore senza token non decide,
e una squadra senza decisore si ferma o - peggio - va avanti da sola su scelte che non sono
state prese da nessuno.

### 26. A un modello linguistico non si chiede di contare: si chiede di leggere

Misurata l'8 dicembre 2026, il giorno in cui il terzo della squadra (FreeLLMAPI) e' entrato nel
progetto. Prima prova vera: 90.000 caratteri dell'inventario della pulizia e quattro domande di
conteggio su un CSV.

| domanda | lui | la misura con Python |
|---|---|---|
| quante righe | 241 | **545** |
| ref_count 0 e non tracciati | 13 | **4** |
| i cinque piu' grandi con ref_count 0 | quattro nomi su cinque sbagliati | — |
| verdetti vuoti | 0 | 0 |

Tre su quattro sbagliate. **Il pericolo non e' che sbagli: e' che 241 e 13 sono numeri
plausibili, scritti con la stessa sicurezza del numero giusto.** Un conteggio sbagliato ma
credibile non si nota rileggendo: si nota solo rimisurando, cioe' rifacendo il lavoro.

La regola non riguarda un modello debole o un prompt scritto male. Contare righe, sommare
colonne, filtrare e ordinare sono lavoro DETERMINISTICO: Python lo fa in un centesimo di
secondo e il risultato o e' giusto o da' errore. Un modello linguistico, per quanto grande, da'
sempre una risposta, e quella risposta non porta con se' il modo di controllarla.

**In pratica, prima di dare un compito a un'intelligenza artificiale** — il terzo, OpenCode, o
Claude Code: la regola non fa sconti a nessuno — ci si chiede una cosa sola: *la risposta e' un
numero o un testo?* Se e' un numero che qualcuno usera' per decidere, lo si calcola con il
codice e lo si fa controllare da un banco. Al modello si lascia la lingua: leggere, riassumere,
riscrivere, proporre un criterio. Dove c'e' una formula, non serve un'opinione.

Vedi `cervello/SQUADRA/IL-TERZO-FREELLMAPI.md` per la divisione dei compiti a tre.

### 27. Il collaudo si misura prima di dichiararlo lento: era colpa di due passi su quarantuno

Ordine del proprietario, 9 dicembre 2026: «cerchiamo di accorciare il tempo dei collaudi
completi... facciamo un collaudo soltanto delle cose che sono state modificate. Poi magari
possiamo fare un collaudo completo alla fine di ogni capitolo».

**Misurato** su `laboratorio/risultati/ultimo.md` del giro 07:55 UTC (commit `4c52a88`):
1028 secondi su 41 passi. `app_browser` 813s (79%), `ponte_python` 151s (15%), **gli altri 39
passi insieme 64 secondi**. Il collaudo non era lento: erano lenti due passi. Senza la misura
avremmo spezzettato quarantuno passi per guadagnare un minuto.

La regola che ne esce, e che vale anche per il prossimo lavoro che sembra lento: **prima si
legge dove va il tempo, poi si decide cosa tagliare.** Un minuto speso a leggere i tempi dei
passi ha evitato una riscrittura inutile dello script.

**Come funziona adesso.** `bash laboratorio/collauda.sh --mirato` accende solo i gruppi toccati
dalle modifiche (APP se cambia `app.html` o `sw.js`, PONTE se cambia `bridge.py` o
`laboratorio/ponte/`, SEGNALI, SQUADRA; MOTORE sempre, perche' costa 64 secondi e non vale la
pena scegliere). Senza flag il giro resta completo.

**Il vincolo che rende la cosa sicura, e non si negozia.** Un giro mirato scrive in
`laboratorio/risultati/ultimo_mirato.md`, **mai** in `ultimo.md`. `ultimo.md` resta riservato ai
giri completi, e `.claude/hooks/guardia_git.py` guarda solo quello: cosi' un verde parziale non
puo' diventare, nemmeno per sbaglio, il via libera per pubblicare su `main`. Il file separato
costa niente e chiude il buco per costruzione, invece di affidarsi a chi si ricorda la
differenza. Un collaudo completo resta obbligatorio alla fine di ogni capitolo e prima di ogni
pubblicazione su `main`.

### 28. Due conti, due mestieri: MetaQuotes raccoglie campioni, FTMO si usa per costruire

Ordine del proprietario, 9 dicembre 2026. Non e' una preferenza: cambia quale conto deve essere
collegato a seconda del lavoro in corso, e va deciso PRIMA di cominciare, non dopo.

**MetaQuotes-Demo 10013846026 — il conto che raccoglie.** Qui il bot lavora e apre, e serve a
una cosa sola: **avere piu' operazioni a confronto**. Parole sue: «piu' operazioni abbiamo a
confronto e meglio possiamo migliorare, quindi sono tutti campioni». Profilo **libero**:
rischio **1%**, `tettoAsset` **10 operazioni per asset**, `tettoGiornaliero` **0**, che per la
regola del 1 dicembre vuol dire **nessun tetto** — e `max_posizioni_aperte: 0`, nessun tetto di
posizioni aperte. Tutto il resto resta come sta nelle impostazioni del bot. Sul profilo libero
la guardia challenge non blocca mai per costruzione (policy b): qui non c'e' niente da armare, e
`challenge.attiva: false` e' lo stato GIUSTO, non un difetto.

**FTMO 1515430247 — il conto con cui si costruisce.** Ci si collega quando si **modifica**:
applicare strategie, cambiare l'analista, toccare il bot, fare le analisi, i punti della lista.
Il motivo e' il dato, non il denaro: piu' asset, candele migliori, tick e volumi che il demo
MetaQuotes non ha.

**Sul FTMO si possono mandare ordini di prova, e c'e' una condizione sola.** Parole sue: «aprite
la posizione come posizione minima, con il lotto minimo, cosi' almeno non ci importa adesso al
momento del 0,5 eccetera». Quindi sul FTMO il **lotto minimo dello strumento** batte il
dimensionamento per percentuale: non si calcola l'1% ne' lo 0,5%, si apre al minimo. Vale per
tutti e due, Claude Code e OpenCode. Servono a vedere come procede l'analisi dal vivo, se i
concetti tornano come li abbiamo applicati, se hanno senso e se si possono migliorare — non a
guadagnare.

**La cosa che va ricordata ogni volta che si cambia conto:** il blocco `conto` nelle impostazioni
del bot deve dire lo stesso numero del conto collegato. La guardia nel ponte
(`_valuta_blocco_challenge_ponte`) **non** controlla che coincidano: legge `modalita` e applica i
limiti a qualunque conto sia attaccato. Con le impostazioni challenge FTMO addosso al MetaQuotes
avrebbe calcolato il drawdown su un capitale che non e' di quel conto.

**E non si prova solo sullo storico.** «Adesso bisogna fare test e prove anche in tempo reale.»
Il banco e il backtest restano obbligatori, ma non bastano a dire che una regola funziona.

### 29. Le etichette possono essere giuste e la finestra sbagliata: si misura col prezzo

Misurato il 9 dicembre 2026, cercando le candele M1 storiche per calcolare MFE e MAE sulle 816
posizioni della baseline.

**La sorgente giusta.** `/history` del feed (porta 8001) sa solo **contare indietro da adesso**
(`copy_rates_from_pos`): per questo a chi chiede una finestra passata restituisce candele
recenti, senza lamentarsi. La rotta che accetta una finestra vera e usa `copy_rates_range` e'
**`/registratore/csv`**, con `asset`, `simbolo`, `tipo=mt5`, `cosa=candele|tick`, `da_ms`,
`a_ms`. Il magazzino candele locale copre solo gli ultimi giorni (misurato: dal 4 dicembre),
quindi non basta per una finestra lunga.

**Il difetto.** Chiedendo le 09:00-09:05Z si ottengono le candele etichettate 08:00-08:05Z. Un
ora di scarto, identico su due date diverse, quindi non e' l'ora legale.

**Come si e' deciso quale delle due fosse sbagliata, e questa e' la regola.** Non per
ragionamento: **confrontando i prezzi**. La candela etichettata 08:00 dalla rotta chiude a
3765,75; la candela etichettata 08:00 da `/history` chiude a 3765,75. Identiche. Quindi le
**etichette sono giuste** (UTC vero) ed e' la **scelta della finestra** a essere spostata. Senza
quel confronto si sarebbe potuto "correggere" l'etichetta, cioe' rovinare un dato buono.

**Perche' non si compensa con «+1 ora».** Quello scarto e' la differenza fra due fusi (il PC e il
server MT5), e cambia quando cambia l'ora legale di uno dei due. Un `+3600` cablato oggi, a
marzo, darebbe MFE calcolati su finestre sbagliate **che sembrano giustissimi**: e' lo scarto
`-9000` del 21 novembre da capo.

**Quello che si fa.** Il lettore si **autocalibra a ogni richiesta**: chiede la finestra,
confronta l'etichetta della prima candela con l'inizio chiesto, se c'e' scarto lo misura, rifa'
la richiesta spostata e **ricontrolla**. Se al secondo giro ancora non coincide, il risultato e'
«non calcolabile, scarto misurato N secondi» — mai uno zero, mai un numero. Lo scarto misurato,
la sorgente, il numero di candele e la finestra effettiva si scrivono **accanto al risultato**:
se un giorno cambia si vede nel dato, invece di scoprirlo dai numeri strani.

La causa probabile e' una conversione in ora locale invece che UTC in
`installer_build/build/mt5_feed_server.py`, ma **non e' misurata fino in fondo**: resta
un'ipotesi, e va corretta alla sorgente con un Setup nuovo. L'autocalibrazione serve comunque
anche a correzione fatta.

### 30. Una distanza non puo' essere negativa: l'assurdo nel dato trova il difetto nel codice

Misurato il 9 dicembre 2026, calcolando MFE e MAE dalle candele M1 sulle 816 posizioni chiuse
del broker MetaQuotes.

MFE e MAE sono **distanze**: quanto il prezzo e' andato a favore e quanto contro, a partire
dall'entrata. Per definizione sono sempre maggiori o uguali a zero. Nel primo file consegnato,
**nove record su 776 erano negativi**. Nessuno se ne era accorto, perche' il riassunto diceva
«776 calcolati, 40 non calcolabili» e il riassunto era vero: i numeri c'erano. Erano sbagliati.

Da quel numero impossibile sono usciti tre difetti veri, uno dopo l'altro:

1. **La finestra si accettava per allineamento, con tolleranza 60 secondi.** Una finestra
   traslata di 25 secondi passava, e gli estremi presi non coprivano la vita del trade. Il
   criterio giusto e' la **copertura**: la prima candela sta a o prima dell'apertura, l'ultima
   copre la chiusura. Lo scarto resta solo come diagnostica. E la finestra si **arrotonda al
   minuto** prima di chiederla, cosi' il fuso non si confonde con l'arrotondamento.
2. **Si calcolava su tutte le candele restituite**, padding compreso: 776 su 776 includevano
   minuti fuori dalla vita del trade. Entrano solo le candele che si sovrappongono a
   [apertura, chiusura), e **la candela che inizia alla chiusura non entra**: 43 trade chiudono
   su un multiplo esatto di 60 secondi, e uno vissuto 5 secondi dava MFE 1,08 invece di 0,27.
3. **Il feed duplica la candela di confine ogni 1440 righe**, cioe' a ogni blocco di un giorno.
   Non e' lo storico sporco: la posizione del duplicato **segue la finestra richiesta**, non i
   dati, ed e' stabile a parita' di finestra. Misurato con finestre crescenti su USDJPY: 1440
   righe nessun duplicato, 1500 minuti uno, 3000 due, 10000 quattro, e
   `righe_uniche = righe_totali - duplicati`, quindi **nessuna candela persa**. Si deduplica a
   valle e nessun trade puo' superare il massimo teorico di candele. Il difetto in
   `installer_build/build/mt5_feed_server.py` resta un **debito**, non chiuso.

Le tre cose che restano, oltre il caso:

- **Un assurdo nel dato non si aggiusta: si segue.** Un valore impossibile e' il regalo piu'
  grande che un dato possa fare, perche' si vede. Dietro i nove negativi c'erano 776 valori
  gonfiati che nessuno avrebbe mai visto.
- **Dove lo strumento non arriva, si dichiara.** 119 trade su 769 vivono meno di due minuti o
  dentro due candele: per loro MFE e MAE sono un **limite superiore**, non il percorso, e il
  campo lo dice. Con i tick si misurerebbe. I 47 non calcolabili portano il motivo e nessuno
  zero finto. **Meno numeri veri valgono piu' di tanti numeri plausibili.**
- **Un trade con durata zero non ha nulla da misurare.** Apre e chiude nello stesso secondo:
  attribuirgli il movimento di un minuto intero di mercato non e' un limite superiore, e'
  rumore. Va dichiarato non calcolabile.
- **Il verde non copre il codice che non ha un passo nel collaudo.** I due banchi nuovi
  esistevano e passavano, ma `collauda.sh` non li chiamava: il completo era verde senza
  guardarli. Un banco fuori dal collaudo e' un banco che un giorno nessuno fara' girare.
