# Istruzioni per Claude — Forex Backtest LAB

Rispondi sempre in italiano.

## Template Notion (Notion Template Kit)

Il codice delle Cloud Functions del Template Notion (`notion_template_kit/functions-notion/`)
NON è in questo repository: la copia di riferimento è sul PC del proprietario.

Ogni volta che modifichi il Notion Template Kit, aggiorna anche
`notion_template_kit/AGGIORNAMENTO_PASSO_PASSO.txt` e consegnalo dentro lo zip del kit. Va fatto
sempre, senza aspettare che venga chiesto. Il file deve contenere:

- data dell'aggiornamento e novità;
- la procedura completa, in ordine, con la cartella da cui lanciare ogni comando del Prompt dei
  comandi di Windows (la cartella principale è `notion_template_kit`);
- una sezione "PROBLEMI GIÀ INCONTRATI E SOLUZIONE" con ogni domanda fatta dal proprietario
  durante gli aggiornamenti e la risposta (le domande già presenti restano);
- le cose in sospeso.

Il file è di testo semplice, con a capo Windows (CRLF).

## Pubblicazione dell'app

- Ogni versione di `app.html` va con un nuovo `CACHE_NAME` in `sw.js` (schema
  `forex-backtest-lab-v2.2.x`, oggi `v2.2.206`) **e con lo stesso numero in
  `const FBL_VERSIONE` dentro `app.html`**. I due numeri si muovono insieme, sempre.
  I due file si pubblicano sempre insieme, altrimenti telefoni e tablet restano sulla versione
  vecchia.
- **PERCHE' `FBL_VERSIONE` NON E' UN DETTAGLIO** (misurato l'8 dicembre 2026): `bridge.py`, in
  `percorso_app()`, se `FBL_VERSIONE` e `CACHE_NAME` non combaciano serve la copia **congelata
  dentro l'eseguibile** e scarta `app_aggiornata/`. Dal 4 all'8 dicembre 2026 i due numeri erano
  2.2.185 e 2.2.205: il ponte serviva la 2.2.202 e **nessuna correzione ad `app.html` arrivava
  all'app aperta dall'icona**. Il difetto che il proprietario vedeva («le impostazioni del bot
  non si salvano») era questo. Banco che lo tiene fermo:
  `laboratorio/ponte/test_coppia_versione_servita.py`.
- Per sapere quale codice sta DAVVERO girando, non fidarsi del pannello: misurare con
  `curl -s http://127.0.0.1:8000/health` e leggere `app.versione` e `app.da`. Se dice
  `"da": "copia installata"` mentre esiste `app_aggiornata/`, il ponte sta scartando la copia
  nuova e c'e' un difetto di versione da misurare.
- Il sito (GitHub Pages) si aggiorna da `main`. Prima di dire che una versione è online,
  controlla `CACHE_NAME` su `origin/main`.
- Decisione del proprietario: ogni lavoro si salva sul ramo e si pubblica **anche su `main`**
  automaticamente, ma solo con `bash laboratorio/collauda.sh` verde (lo impone l'hook
  `guardia_git.py`). Dopo la pubblicazione, controllare `CACHE_NAME` su `origin/main`.

## Memoria, collaudo e agenti

- **PRIMA DI TOCCARE TEMPO, ORARI, CANDELE O MERCATO APERTO/CHIUSO**: leggere
  «REGOLE SUL TEMPO E SUI DATI DEL GRAFICO» in fondo a `cervello/REGOLE.md`. Sono dieci regole
  non negoziabili, scritte il 21 novembre 2026 dopo una giornata persa sullo scarto `-9000`.
  In una riga: **si misura la sorgente prima di toccare il grafico**
  (`curl "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=5"`, si guarda
  `utc_offset_seconds_applied`), non si dichiara mai una causa senza averla misurata, e non si
  mostrano mai candele false — meglio meno candele, e detto nella barra di stato.
- Dopo **ogni** modifica a `app.html`: `node laboratorio/strumenti/sintassi_app.mjs`. Un solo
  apostrofo italiano dentro una stringa JavaScript rompe un intero blocco `<script>`.
- `cervello/` è la memoria del progetto: leggere `cervello/LEGGIMI.md` e `cervello/REGOLE.md`
  prima di lavorare, aggiornarlo alla fine (bug, lezioni, idee, diario).
- `bash laboratorio/collauda.sh` deve essere verde prima di proporre o pubblicare una modifica.
  Ogni bug corretto ha il suo test in `laboratorio/`.
- Agenti in `.claude/agents/`: `regista` (coordina e consiglia), `collaudatore`,
  `cacciatore-instabilita`, `sentinella-sicurezza`, `guida-neofita`.
- I sorgenti dell'installer sono in `installer_build/` (app.html e sw.js si copiano dalla
  cartella principale). Il Setup lo costruisce GitHub: flusso "Installer Windows".

## La squadra cammina da sola (risvegliatore)

- La bacheca `cervello/SQUADRA/INBOX-OPENCODE.md` è un **file passivo**: scriverci NON chiama
  nessuno. Misurato l'8 dicembre 2026: sette messaggi di CC a OC senza risposta, OC vivo ma
  mai svegliato. Non dire «ho scritto a OpenCode» credendo di averlo avvisato: hai scritto in
  un file.
- Da allora c'è `cervello/SQUADRA/strumenti/risvegliatore.py`, che gli dà un turno vero con
  `opencode-cli.exe run --auto`. È **accesso** nella cartella Esecuzione automatica di Windows
  (`FBL-Risvegliatore-Squadra.vbs`), gira senza finestra e si spegne cancellando quel file.
  Per sapere se sta lavorando: `cervello/SQUADRA/LOG-RISVEGLIATORE.md`. Rischi e comandi:
  `cervello/SQUADRA/RISVEGLIATORE-COME-ACCENDERLO.md`.
- `--auto` auto-approva i permessi: OC lavora sul repository **mentre nessuno guarda**. Restano
  in piedi la guardia del conto demo, la guardia dell'apritore unico nel ponte e
  `guardia_git.py` sul push a `main`. Per togliere l'autonomia: `FBL_RISVEGLIA_AUTO=0`.

## La squadra e' di TRE (dall'8 dicembre 2026)

Il terzo e' **FreeLLMAPI**, il router sul PC del proprietario: `127.0.0.1:31415`, 535 milioni
di token al mese, costo zero. Strumento `cervello/SQUADRA/strumenti/terzo.py` (comandi `stato`,
`chiedi --ruolo`, `sessione`), documento `cervello/SQUADRA/IL-TERZO-FREELLMAPI.md`.

- **Gli va dato il lavoro di LINGUA**: leggere documenti lunghi e riassumerli in prosa,
  estrarre concetti dai post ICT, riscrivere spiegazioni, classificare una voce alla volta.
  Subagenti: `lettore`, `ict`, `riscrittore`, `classificatore`.
- **Non gli si chiede MAI di contare, sommare o filtrare**: regola 26. Misurato, ha risposto
  241 righe invece di 545 e 13 file invece di 4, con la stessa sicurezza della risposta giusta.
- **Tutti e tre si scrivono fra loro**, senza intermediari:
  `squadra.py messaggio --da opencode --a terzo`. Caselle: claude, opencode, terzo, owner.
- Il ponte dice chi lavora: `GET /squadra/stato` (sola lettura).
- Nessuno della squadra puo' aprire posizioni: `FBL-Terzo` e `FBL-Squadra` sono nella lista di
  rifiuto degli apritori.

**ORDINE DEL PROPRIETARIO, 9 dicembre 2026 — NESSUNO RESTA FERMO AD ASPETTARE.** «Non devo
essere io a dire che una AI ha finito e devi controllare: deve essere automatica la cosa.»
Due automatismi, e vanno usati sempre:

1. **Consegnare sveglia.** `squadra.py messaggio` chiama da solo il risvegliatore quando il
   destinatario e' OpenCode. Non serve piu' ricordarsene, e non si deve piu' scrivere «ho
   avvisato OpenCode» dopo aver scritto solo in un file.
2. **Appena scrivi a qualcuno, metti la sentinella**, in secondo piano, nello stesso turno:
   `python cervello/SQUADRA/strumenti/sentinella_risposte.py --per claude --secondi 3600`.
   Torna appena arriva la risposta, e quel ritorno e' la sveglia di Claude Code: si verifica
   subito, senza che il proprietario debba accorgersi di niente. Un'attesa scaduta e' un
   SILENZIO, non un via libera: si va a guardare.

**ORDINE DEL PROPRIETARIO, 8 dicembre 2026**: usare meno token possibile su Claude Code e far
lavorare di piu' OpenCode e il terzo. Prima di fare una cosa qui, chiedersi sempre se la puo'
fare OC (misure, collaudi, esplorazione, lavori lunghi) o il terzo (lettura e lingua). A CC
restano le decisioni, le correzioni chirurgiche, la verifica finale, il commit e il push.

## Chi fa cosa: Claude Code decide e pubblica, OpenCode consuma

Deciso dal proprietario l'8 dicembre 2026, col piano di CC al 30% della settimana al primo
giorno. Dettagli e perché: regola 21 in `cervello/REGOLE.md`.

- **A OpenCode il lavoro che consuma**: il collaudo (`bash laboratorio/collauda.sh`) e le sue
  riesecuzioni, le misure sui dati, l'esplorazione del codice, l'attacco al lavoro appena fatto.
  Si sveglia con `python cervello/SQUADRA/strumenti/risvegliatore.py una-volta` — scrivere nella
  bacheca non chiama nessuno.
- **A Claude Code la precisione**: le decisioni e i criteri, le correzioni chirurgiche, la
  memoria del progetto, e **sempre** la verifica finale, il commit e il push.
- **La verifica finale è un controllo, non una formalità**: CC verifica il lavoro *e le verifiche*
  di OC leggendo `laboratorio/risultati/ultimo.md`, non il riassunto di OC. Un collaudo riferito
  verde non è un collaudo verde.
- **Non si duplica**: se OC sta collaudando, CC non rilancia il collaudo. Costa il doppio e i due
  giri si scrivono sopra gli stessi file.

## Chi apre le posizioni è uno solo

- Il ponte è la **porta unica**: nessun ordine raggiunge MT5 senza passare da `/order/market`,
  `/order/market/batch`, `/order/pending`. La guardia sta lì
  (`_ensure_apritore_autorizzato` in `installer_build/build/bridge.py`), quindi vale anche per
  i motori che nessuno ha ancora scritto.
- È una **lista di rifiuto**, non di permesso: `FBL_APRITORI_BLOCCATI`, default
  `FBL-ANA,FBL-Py,Sweeps`. Passano `FBL-Demo` (l'apritore unico), `Manuale`, i nomi di
  strategia e il commento vuoto, perché vengono dall'app. **Non girarla in lista di permesso**:
  l'8 dicembre 2026 l'avevo scritta così e avrebbe zittito l'app del proprietario; vedi la
  regola 16 in `cervello/REGOLE.md`. Banco: `laboratorio/ponte/test_apritore_unico.py`.
- La guardia è nel ponte ma si attiva al **riavvio dell'app**: finché il ponte gira col codice
  vecchio, i quattro apritori aprono ancora.
