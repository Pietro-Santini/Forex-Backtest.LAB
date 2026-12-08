# Scaletta generale del progetto — dall'inizio alla fine

Scritta l'8 dicembre 2026 da Claude Code su richiesta del proprietario: «creiamo una scaletta
dall'inizio alla fine dettagliata di tutto e poi dopo andiamo avanti con il progetto».

Questo file e' **l'indice unico**. Gli altri piani restano e non vengono riscritti: questo dice
in che ordine stanno, chi li fa e a che condizione un blocco e' chiuso.

- Ricerca strategie, in dettaglio: `PIANO-ESECUZIONE-STRATEGIE.md` (fasi F1-F8)
- Pulizia del repository: `PROPOSTA-PULIZIA-2026-12-08.md` (task C-1/C-2/C-3)
- Roadmap di contesto: `PROMPT-ROADMAP-HEATMAP-FOOTPRINT-MACRO-TEAM.md`
- Regole non negoziabili: `REGOLE.md` (22 regole)
- Memoria di cosa e' successo: `DIARIO.md`

---

## Parte 0 — Come lavora la squadra (vale per tutti i blocchi)

**Tre livelli, non due.**

1. **Orchestratori**: Claude Code (decide, progetta, verifica, pubblica) e OpenCode (esegue,
   misura, fa girare). Regola 21.
2. **Subagenti specializzati**, sotto di loro, in parallelo: uno per settore, con un compito
   chiuso e un'uscita verificabile. Richiesta del proprietario, 8 dicembre 2026. Servono proprio
   dove il lavoro e' largo (leggere molto, cercare in molti file, provare molte combinazioni):
   il loro risultato torna all'orchestratore senza riempirgli il contesto.
3. **Una terza intelligenza artificiale** entrera' nella squadra: il proprietario dira' quale e
   come configurarla. Da quel momento questa parte va riscritta a tre, non a due.

**Chi fa cosa, in una riga**: a OpenCode e ai subagenti il lavoro che consuma (girare, contare,
cercare, provare); a Claude Code i criteri, le decisioni, le correzioni di precisione, la
verifica finale e la pubblicazione. Un collaudo si giudica dalla sua **ora**, non dalla parola
«adesso» (lezione dell'8 dicembre 2026).

**Il metodo, sempre lo stesso**: MISURA → CURA → BANCO → PUBBLICAZIONE. Niente si dichiara
risolto senza una misura, e ogni difetto corretto lascia il suo banco in `laboratorio/`.

---

## Parte 1 — Rimettere in ordine quello che gia' esiste

Prima di costruire, si verifica cosa c'e' davvero. Il proprietario ha un sospetto preciso, e va
preso sul serio: «sono state fatte cose magari sbagliate che dovrebbero essere riviste».

| # | Blocco | Chi | Chiuso quando |
|---|---|---|---|
| 1.1 | **Lista main del proprietario**: ogni punto riletto e PROVATO, non solo dichiarato. Per ogni punto: funziona / non funziona / funziona ma male, con la prova | OC prova, subagente per blocchi, CC giudica | Ogni punto ha un esito misurato e, dove serve, un banco |
| 1.2 | I punti marcati «fatto» che non passano la prova tornano **aperti**, con scritto perche' | CC | Elenco dei riaperti consegnato al proprietario |
| 1.3 | **Pulizia del repository** (F8): inventario, archiviazione, `.gitignore` | OC, OWNER approva le cancellazioni | Nessun file senza verdetto; niente cancellato senza il suo sì |
| 1.4 | Difetti aperti noti: storm «ESITO SCONOSCIUTO» (551 su 45 ticket), `guardia_git.py` che accetta un collaudo in corso | OC misura, CC cura | Banco che li tiene fermi |

---

## Parte 2 — La migrazione: da sito web ad applicazione vera

Richiesta del proprietario, gia' impostata con OpenCode. **RITROVATO l'8 dicembre 2026**, e sta
fuori da questo repository:

    C:\Users\pietro\Documents\GitHub\Forex-Backtest-LAB-Migration\

| File | Righe | Cosa contiene |
|---|---:|---|
| `MIGRAZIONE.md` | 1793 | Struttura target (`js/{core,chart,indicators,data,trading,cloud,ui,networking,updater,notifications,utils}`), requisiti non negoziabili, piano a fasi 0-7, funzionalita' da portare |
| `PIANO-COMPLETAMENTO.md` | 129 | **La tabella vera**: ondate A-H con righe, funzioni e sezioni. In tutto 68.953 righe, 3.059 funzioni, 268 sezioni |
| `SEZIONI-MANCANTI.md` | 247 | Le 268 sezioni di `app.html`, una per riga, con lo stato |
| `PROGETTO.md` | 1378 | File madre; la sezione 3.6 e' la migrazione a vera applicazione |
| `docs/BACKEND.md` | 100 | La parte Python: `backend/services/`, 16 file presi dal ponte |

**DECISO dal proprietario l'8 dicembre 2026: la cartella RESTA DOV'E'.** Non va su GitHub e non
sostituisce niente adesso. Il motivo e' suo e regge: e' un progetto grande, va **provato tutto
intero e separatamente** prima di prendere il posto di quello che oggi funziona. Finche' non e'
provato, non deve poter essere confuso con l'applicazione vera.

**La storia ora c'e'**, dall'8 dicembre 2026: su autorizzazione del proprietario la cartella e'
versionata e caricata nel repository **privato** `Pietro-Santini/Forex-Backtest-LAB-Migration`.
1043 file. Fuori dalla storia, di proposito: `node_modules/` (si riscarica, da sola sono 64 dei
80 MB), `dist/` (si rigenera), `backend/data/` (dati del programma), `__pycache__/`, e ogni
forma di segreto - un segreto entrato in un repository non si toglie piu', nemmeno
cancellandolo dopo. Prima del caricamento e' stato controllato che non ci fossero chiavi,
password o token veri: i valori trovati sono di prova e dichiarati finti in
`config/locale.json`.

Resta un residuo da ripulire: sei file `.pyc` sono entrati nel primo salvataggio perche' il
`.gitignore` non vale per i file gia' aggiunti. Toglierli richiede un comando che la guardia del
repository ferma, quindi aspettano un via libera esplicito del proprietario. Sono prodotti
dell'interprete e sporcano i confronti, ma non contengono niente di sensibile.

### IL VINCOLO DELLA MIGRAZIONE, dettato dal proprietario

> «la migrazione non deve cambiare nulla per quanto riguarda la funzionalita' e la grafica di
> quello che e' pubblicato oggi e funziona, deve rimanere tutto lo stesso, cambia solo il codice
> con tutto quello che e' il back end, altrimenti il front end deve essere lo stesso.»

Questo non e' un desiderio: e' il **criterio di accettazione**, e cambia come si verifica tutto
il blocco. Una migrazione iso-funzionale non si giudica a occhio ne' con la frase «sembra
uguale». Serve un confronto, e il confronto si prepara PRIMA di spostare la prima riga.

| Cosa si confronta | Come | Passa se |
|---|---|---|
| **Comportamento** | il banco di non-regressione gira sull'app di oggi e sulla nuova, stesse prove | stesso esito, prova per prova |
| **Grafica** | immagini della stessa schermata prima e dopo, stesso dato e stessa dimensione di finestra | differenza **zero**, non «quasi» |
| **Disposizione** | struttura della pagina confrontata elemento per elemento | nessun elemento perso, spostato o rinominato |
| **Prestazioni** | tempo di avvio e peso misurati prima e dopo | la nuova non puo' essere piu' lenta: il senso della migrazione e' il contrario |
| **Dispositivi** | telefono, tablet, PC | uguale su tutti e tre, non solo sul PC |

**La trappola di questo tipo di lavoro**, scritta qui perche' arriva sempre: spostando il codice
si trovano cose fatte male e viene voglia di raddrizzarle. **Non in questa fase.** Una migrazione
che corregge anche i difetti non e' piu' confrontabile con l'originale: quando qualcosa si rompe,
nessuno sa se e' lo spostamento o la correzione. I difetti trovati si **scrivono in un elenco** e
si curano dopo, a migrazione finita e confrontata. Prima si sposta, e basta.

Nel repo resta solo `cervello/MIGRAZIONE-NUOVA-APP.md` (84 righe), che e' un puntatore a quel
progetto, e vive soltanto dentro `stash@{0}`: non e' su disco e non e' tracciato. Anche quello
e' appeso a un filo.

Una tabella che classifichi i pezzi **insieme** per Python / JavaScript / HTML non esiste: la
parte Python e' trattata a parte in `docs/BACKEND.md`. Le piu' vicine a quello che il
proprietario ricorda sono `PIANO-COMPLETAMENTO.md` (ondate A-H) e `SEZIONI-MANCANTI.md`.

L'obiettivo: `app.html` oggi e' un file solo, enorme. Deve diventare un'applicazione divisa in
moduli — Python da una parte, JavaScript dall'altra, HTML dall'altra — dove ogni funzione si
carica **quando serve** e non tutta insieme.

| # | Blocco | Chi | Chiuso quando |
|---|---|---|---|
| 2.0 | Cartella Migration al sicuro: **FATTO l'8 dicembre 2026**. Repository **privato** `Pietro-Santini/Forex-Backtest-LAB-Migration`, 1043 file, prima storia salvata. Resta dov'e' sul PC e si prova tutta intera prima di sostituire | fatto | Chiuso |
| 2.1 | Ritrovare il piano di migrazione: **FATTO** l'8 dicembre 2026, percorsi qui sopra | subagente | Chiuso |
| 2.2 | Verificare che la suddivisione proposta regga ancora oggi | CC | Tabella confermata o corretta, con il perche' |
| 2.3 | **Banco di non-regressione PRIMA di spostare una riga**: comportamento, grafica, disposizione, prestazioni e i tre dispositivi. Criterio: differenza ZERO, non «sembra uguale» | CC progetta, OC esegue | Il banco e' verde sull'app attuale, e le immagini di confronto esistono |
| 2.4 | Migrazione a pezzi, un modulo per volta, ognuno con il collaudo verde. **Nessuna correzione di difetti durante lo spostamento**: si annotano e si curano dopo | OC esegue, CC verifica | Nessun pezzo entra senza banco; esiste l'elenco dei difetti rimandati |
| 2.5 | Caricamento su richiesta: la funzione arriva quando serve | OC | Tempo di avvio misurato prima e dopo |

**La regola che protegge questo blocco**: una migrazione senza banco di non-regressione non e'
una migrazione, e' una riscrittura che nessuno sa confrontare con l'originale. Il banco viene
prima del primo spostamento, non dopo.

---

## Parte 3 — Infrastruttura: Supabase, server, Tailscale

| # | Blocco | Chi | Chiuso quando |
|---|---|---|---|
| 3.0 | ~~Contraddizione duckdns / tailscale~~ **SCIOLTA dal proprietario l'8 dicembre 2026**: Tailscale si toglie, ma solo a sostituzione pronta e provata, un pezzo per volta. Il metodo e' qui sotto | **deciso** | Chiuso |
| 3.1 | Inventario di cosa usa Tailscale. **Misurato l'8 dicembre**: codice attivo in `app.html` (47 punti), `bridge.py` (25), `accesso_condiviso.py` (30), `server_oracle/`, piu' i banchi e il collaudo GitHub | fatto l'inventario | Elenco dei punti di rottura, uno per uno |
| 3.2 | Supabase: nel repo non c'e' codice, solo menzioni. Nella cartella Migration ci sono gia' `supabase/migrations/001_schema_indici_rls.sql`, `js/cloud/supabase/index.js` (139 righe) e 7 query **scritte e mai eseguite**. Il piano e' affiancarlo a Firebase con un selettore | CC progetta | Schema provato davvero, chiavi MAI nel repo |
| 3.3 | Migrazione dei dati, con la strada di ritorno pronta | OC esegue, CC verifica | Si puo' tornare indietro senza perdere niente |
| 3.4 | Parametri ancora da mostrare nell'applicazione | OC, CC per la UI | Elenco chiuso |

**Limite**: i soldi, le password e i servizi di sistema restano del proprietario. Nessuna chiave
nel repository, in nessun caso.

### Come si toglie Tailscale, e perche' non si toglie in un colpo solo

Decisione del proprietario, 8 dicembre 2026: «quando e' tutto pronto e preparato per funzionare
correttamente [...] lo si fa piano piano pezzo per pezzo con cautela, visto che e' un qualcosa di
sensibile e delicato che tiene tutto il funzionamento di connettivita' e gestione ponti».

**Cosa c'e' in gioco, misurato.** Tailscale non e' una libreria: e' la strada su cui passa tutto.
Codice attivo in `app.html` (47 punti), `bridge.py` (25), `accesso_condiviso.py` (30),
`mt5_feed_server.py`, `segnali_bridge.py`, `desktop_shell.py`, tutto `server_oracle/`, piu' i
banchi e un controllo nel collaudo GitHub. Il rischio peggiore non e' un errore a schermo: e' che
il proprietario, fuori casa, non raggiunga piu' il ponte **mentre ha posizioni aperte su un conto
vero**. Da li' non si torna indietro con un `git revert`.

**Il metodo, in cinque passi. Nessuno salta il precedente.**

1. **La strada nuova si AFFIANCA, non sostituisce.** Si costruisce il nuovo accesso (dominio e
   server) accanto a Tailscale, con un interruttore che sceglie quale usare. Per tutto questo
   tempo Tailscale resta acceso e funzionante: se la strada nuova non risponde, si torna alla
   vecchia in un istante, senza ripubblicare niente.
2. **Si misura la strada nuova mentre la vecchia regge.** Ogni collegamento che oggi passa da
   Tailscale ha la sua prova sulla strada nuova: grafico, ordini, feed, segnali, accesso dal
   telefono, accesso dal tablet, accesso da fuori casa. Un elenco, non un'impressione.
3. **Si spegne un pezzo per volta, dal meno critico al piu' critico.** Prima i banchi e il
   collaudo, poi i servizi di sola lettura, poi il feed, poi i segnali. **Per ultimo il canale
   degli ordini**, che e' l'unico in cui un guasto costa denaro.
4. **Dopo ogni pezzo spento si aspetta e si guarda.** Un periodo di uso vero prima del pezzo
   successivo: i guasti di rete non si vedono subito, si vedono quando la rete cambia.
5. **Solo alla fine si toglie il codice.** Finche' un pezzo e' spento ma non rimosso, tornare
   indietro costa un interruttore. Dopo la rimozione costa una pubblicazione.

**La regola che protegge questo blocco**: non si toglie la vecchia strada il giorno in cui la
nuova funziona. Si toglie il giorno in cui la nuova ha retto abbastanza a lungo da non essere
piu' una novita'. E chi decide che quel giorno e' arrivato e' il proprietario, non noi: e' lui
che e' fuori casa quando la connessione serve.



---

## Parte 4 — Il bot: un solo esecutore, piu' motori, due conti

Qui vale per intero `PIANO-ESECUZIONE-STRATEGIE.md`. La scaletta aggiunge i vincoli del
proprietario.

| # | Blocco | Chi | Chiuso quando |
|---|---|---|---|
| 4.1 | **Un solo apritore**: i motori analizzano in quanti vogliamo, ma chi manda l'ordine e' uno. Guardia gia' attiva nel ponte | fatto, da tenere | Il banco dell'apritore unico resta verde |
| 4.2 | **Due conti separati**: libero (rischio deciso da noi) e challenge prop (limiti FTMO rigidi) | fatto, da estendere | I limiti si misurano, non si dichiarano |
| 4.3 | **Gli indicatori con i SETTAGGI DEL PROPRIETARIO**: le strategie si costruiscono leggendo i valori che ha impostato lui nell'app, non valori nostri | OC legge e mappa, CC progetta | Ogni strategia dichiara da quale settaggio dipende |
| 4.4 | **Autoapprendimento**: il bot riconosce gli errori che ha fatto sulle entrate e non li ripete. Con versione, guardrail e ritorno indietro | CC progetta, OC misura | Un errore ripetuto due volte e' un difetto del motore |
| 4.5 | **Obiettivi dichiarati**: win rate >= 50% (meglio 60-70%), rischio/rendimento da 1:2 a 1:5 | CC misura | Misurati out-of-sample, mai in-sample |
| 4.6 | Gestione del capitale e del rischio coerente con i due conti | CC | Nessun ordine che violi i limiti, misurato |

**Nota onesta su 4.5**: oggi il take profit mediano e' 1,95R e le vincite si incassano a 0,64R.
Il rischio/rendimento 1:2 non si ottiene alzando il target: si ottiene smettendo di uscire
presto. E' la fase F2 del piano strategie, ed e' la prima cosa che tocchiamo.

---

## Parte 5 — L'analista che mostra come ragiona

Richiesta precisa: sul grafico si deve vedere il ragionamento, non solo il risultato.

| # | Blocco | Chi | Chiuso quando |
|---|---|---|---|
| 5.1 | Scrivere a grafico cosa sta controllando, cosa sta validando, quali criteri mancano | CC per la logica, OC per i dati | Si legge il ragionamento in corso, non solo l'esito |
| 5.2 | Disegni **verosimili**: entrata, stop ipotetico, target, con i livelli veri | CC | Nessun disegno senza un prezzo dietro |
| 5.3 | Trend line e tunnel costruiti dall'analista | OC | Disegnati dai punti misurati |
| 5.4 | **Scenari futuri**: «se il mercato fa questo, allora si entra cosi'», disegnati come andamento supposto, distinti a vista da cio' che e' gia' successo | CC progetta | Un supposto non si confonde mai con un fatto |
| 5.5 | Ordini pendenti collegati agli scenari | OC | Il pendente nasce dallo scenario, non a mano |
| 5.6 | Peso sul computer misurato: l'analisi non deve rallentare la macchina | OC misura | Numeri prima e dopo, su piu' asset e timeframe |

**La regola che protegge questo blocco**: mai dati falsi (regola 5). Uno scenario disegnato come
se fosse accaduto e' il peggior dato falso che possiamo mostrare, perche' e' convincente.

---

## Parte 6 — Come il programma guarda il mercato

Il proprietario ha chiesto una cosa precisa, e cambia l'architettura: **niente scanner che gira
in tondo su tutti gli asset e tutti i timeframe**.

| # | Blocco | Chi | Chiuso quando |
|---|---|---|---|
| 6.1 | **Storico scaricato e tenuto in background**: la struttura passata e' gia' in memoria, pronta | OC (e' il magazzino dati, F1) | Un comando dice cosa c'e', per asset e timeframe |
| 6.2 | **Si valuta solo l'ultima candela che si sta formando**, confrontandola con la struttura gia' nota | CC progetta | Il carico non cresce col numero di asset |
| 6.3 | Lettura della candela: engulfing, ombre lasciate, assorbimenti, zone respinte | CC definisce, OC misura | Ogni concetto ha una definizione numerica, non a parole |
| 6.4 | **Multi-timeframe**: la M1 chiude cosi', ma la M5, M15, M30, H1 cosa dicono | CC | L'allineamento e' misurato, non assunto |
| 6.5 | Bias giornaliero, trend giornaliero e settimanale | OC | Calcolati e mostrati |
| 6.6 | IFVG storici importanti, zone di rimbalzo, zone di passaggio, zone «calamita» | CC definisce, OC misura | Ogni zona ha un criterio ripetibile |
| 6.7 | Footprint dove i tick esistono davvero (F5) | OC | Elenco degli asset coperti, e dei non coperti |
| 6.8 | **Ragionare come un'istituzione**: il movimento vero arriva DOPO la presa degli stop | CC | Le strategie cercano la presa di liquidita', non la seguono |

---

## Parte 7 — Il materiale ICT da Instagram

| # | Blocco | Chi | Chiuso quando |
|---|---|---|---|
| 7.1 | Finire di scaricare i post rimanenti della pagina | OC | Nessun buco nella coda |
| 7.2 | Estrarre da ogni post: concetto, timeframe usati, struttura, punti chiave | subagente | Scheda per concetto |
| 7.3 | Tradurre i concetti in regole misurabili | CC | Ogni concetto e' codice o e' dichiarato non traducibile |
| 7.4 | Valutare le regole sul banco (F3) | OC | Numeri, con campione |

---

## Parte 8 — Interfaccia e configurazione

| # | Blocco | Chi | Chiuso quando |
|---|---|---|---|
| 8.1 | **I parametri configurati aggiornano subito bot e analista**, e restano salvati | CC | Si cambia un valore e il comportamento cambia, misurato |
| 8.2 | Pagine duplicate | OC | Funzionano come l'originale |
| 8.3 | Suddivisione su piu' riquadri | OC, CC per la UI | Disposizione salvata e ritrovata |
| 8.4 | Responsive su telefono e tablet | OC | Provato sui dispositivi veri |

**Difetto storico da non ripetere**: le impostazioni del bot «salvate» che non venivano
applicate. Un valore salvato che non cambia niente e' peggio di un valore non salvato, perche'
il proprietario crede di aver configurato.

---

## Da dove si parte, concretamente

L'ordine non e' il numero delle parti: e' questo.

1. **Chiudere il lavoro di oggi** (costi di uscita, break-even): collaudo verde e pubblicazione.
2. **Parte 1.1**, la lista main riverificata punto per punto: e' la richiesta piu' esplicita e
   serve a sapere da dove si parte davvero.
3. **Parte 2.1**, ritrovare il piano di migrazione.
4. **F1 del piano strategie** (magazzino dati e banco di valutazione) in parallelo, perche' e'
   la fondazione di Parte 4 e di Parte 6.
5. **Parte 1.3**, la pulizia, in parallelo: non blocca niente e toglie confusione.

Le parti 3, 5, 6, 7 e 8 partono quando le prime hanno dato le loro uscite. Chi parte da tutte
insieme non finisce nessuna.
