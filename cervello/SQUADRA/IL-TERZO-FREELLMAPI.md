# Il terzo della squadra: FreeLLMAPI

Scritto l'8 dicembre 2026, dopo averlo misurato. Deciso dal proprietario: «il terzo agente che
vorrei implementare e rendere partecipe del progetto è questa applicazione».

## Che cos'è, misurato

FreeLLMAPI è un router che gira sul PC del proprietario
(`C:\Users\pietro\AppData\Local\Programs\freellmapi-desktop\FreeLLMAPI.exe`, quattro processi).
Espone un endpoint compatibile OpenAI su **http://127.0.0.1:31415/v1** — la porta sta in
`%APPDATA%\FreeLLMAPI\config.json`, non è indovinata.

Misure dell'8 dicembre 2026, non deduzioni:

| cosa | misura |
|---|---|
| modelli in catalogo | 289 (`/v1/models`) |
| budget mensile | 535 milioni di token, 100% ancora liberi |
| `auto` | risponde: 25 ms, ha servito `qwen/qwen3.8-27b` |
| `gemini-3.8-flash` | `All models exhausted ... Soonest reset ~24h` |
| `claude-haiku-4-5` | `not in the catalog` |

**Da qui la regola: si chiama `auto`, non un nome di modello.** Il catalogo elenca modelli che
in quel momento non sono chiamabili; `auto` è il solo che instrada su ciò che ha ancora quota.

La chiave di accesso è una sola, locale (`settings.unified_api_key` nel database
dell'applicazione). Non è scritta in nessun file del repository e non viene mai stampata: lo
strumento la legge da `FBL_FREELLM_CHIAVE` oppure da una **copia** del database, perché
l'originale è aperto dall'applicazione.

## Chi fa cosa, adesso che siamo in tre

Il criterio non è «chi è più bravo», è **cosa costa un errore e chi lo accorge**.

| | **Claude Code** | **OpenCode** | **Il terzo (FreeLLMAPI)** |
|---|---|---|---|
| costa | molto | medio | **zero** |
| fa | decide, corregge in punta, tiene la memoria, **verifica**, commette e pubblica | esegue: collaudi, misure sul feed vivo, esplorazione del codice, attacco al lavoro appena fatto | **volume senza giudizio**: legge file lunghi, riassume, classifica, estrae, etichetta, traduce testi in regole |
| non fa | il lavoro che consuma | il push | **tutto il resto**: non decide, non tocca il codice, non apre posizioni, non pubblica |
| dove scrive | ovunque | repository, bacheca | **solo** `cervello/SQUADRA/dal-terzo/` |
| chi lo controlla | il collaudo e il proprietario | Claude Code, leggendo `laboratorio/risultati/ultimo.md` | un banco, una misura, o Claude Code |

Il terzo è **un manovale, non un collega**: la sua uscita è una proposta da verificare, mai una
verità. È scritto anche nel suo prompt di sistema: se un dato non è nel testo che gli è stato
dato, deve rispondere «non è nel testo» invece di indovinare un numero o un nome di file.

### La prima prova vera, e come è andata (8 dicembre 2026)

Gli è stato dato un pezzo da 90.000 caratteri dell'inventario della pulizia (CSV con colonne
`path,size,mtime,tracked,ref_count,refs,verdetto_proposto,nota`) e quattro domande di conteggio.
La sua risposta, messa accanto alla misura fatta con Python sullo stesso identico file:

| domanda | il terzo | la misura | esito |
|---|---|---|---|
| quante righe | 241 | **545** | sbagliato |
| ref_count 0 e non tracciati | 13 | **4** | sbagliato |
| i cinque più grandi con ref_count 0 | app.html, app_diff.txt, asset-library.html, bridge.py, BUG.md | solo `app_diff.txt` era giusto: gli altri quattro hanno ref_count diverso da 0 | sbagliato |
| verdetti vuoti | 0 | 0 | giusto |

**Tre risposte su quattro erano sbagliate, e tutte e tre erano scritte con la stessa sicurezza
di quella giusta.** Nessuna era palesemente assurda: 241 e 13 sono numeri plausibili, ed è
esattamente questo che le rende pericolose. Se quella risposta fosse finita in una decisione
sulla pulizia, avrebbe cancellato i file sbagliati.

Non è un difetto da correggere con un prompt migliore. Contare righe e filtrare colonne su un
file lungo è lavoro deterministico: lo fa Python in un centesimo di secondo, e il risultato o è
giusto o dà errore. Darlo a un modello linguistico è usare lo strumento sbagliato.

### Il lavoro che gli va dato

Lavoro di LINGUA, dove la risposta è un testo e non un numero:

- estrarre concetti dai testi dei post ICT di Instagram e proporre come tradurli in regole;
- riassumere un documento lungo in prosa, non in conteggi;
- riscrivere una spiegazione oscura, scrivere bozze di documentazione;
- classificare UNA voce alla volta con un criterio già deciso, con input corto;
- proporre nomi, titoli, voci di indice.

### Il lavoro che NON gli va dato, misurato

- **contare, sommare, filtrare, ordinare**: lo fa Python. Vedi la tabella qui sopra;
- qualunque cosa muova uno stop, apra una posizione o cambi un limite di conto;
- qualunque numero che poi finisce in un criterio senza passare da una misura;
- il collaudo (è di OpenCode) e la verifica finale (è di Claude Code).

## Come si usa

```
python cervello/SQUADRA/strumenti/terzo.py stato
python cervello/SQUADRA/strumenti/terzo.py chiedi \
  --compito "nome-breve" \
  --file <file-da-leggere> \
  --istruzioni "cosa deve tirarne fuori" \
  --uscita nome_del_file.md
```

Ogni turno finisce in `cervello/SQUADRA/LOG-TERZO.md` con il modello che ha davvero servito, i
token e i secondi: così si vede quanto lavoro è passato di lì invece che sui token a pagamento.

Limiti dichiarati: il tetto è **120.000 caratteri** per chiamata. Oltre, lo strumento **rifiuta**
invece di tagliare in silenzio — un troncamento muto è il modo più facile per ottenere una
risposta sbagliata e convincente.

Banco: `cervello/SQUADRA/test_terzo.py` (6 prove, nessuna rete).

## La sessione nel Playground, e perché serviva

Chiamare `/v1/chat/completions` fa passare il lavoro e lo registra nelle statistiche
dell'applicazione (tabella `requests`), ma **non** lascia una sessione che si possa aprire e
leggere nel Playground: quella vive in `playground_conversations`. Il proprietario l'ha
notato: «su free LLM devi aprire una nuova sessione come su open code, cosa che non ho visto
verificarsi».

Perciò c'è il comando `sessione`, che fa uno scambio **vero** — la domanda passa dal router
come tutte le altre — e poi lascia la conversazione nel Playground, dove si apre e si legge:

```
python cervello/SQUADRA/strumenti/terzo.py sessione --titolo "..." --messaggio "..."
```

Prima sessione aperta così l'8 dicembre 2026: **#2, «FBL - Squadra: il terzo si presenta»**,
servita da `z-ai/glm-5.3-flash`, 1070 token. Nella risposta ha accettato il ruolo e, alla
domanda su quale fosse il primo compito, ha risposto che non poteva dirlo perché «nessun testo
è nel testo»: la regola che gli è stata data ha tenuto.

Da quel momento le chiamate si presentano come `FBL-Squadra-Terzo` nelle colonne
`client_user_agent` e `caller`: nel cruscotto si vede chi ha chiamato.

## I suoi subagenti

Non sono programmi separati: sono **ruoli**, istruzioni di sistema diverse per compiti diversi,
perché un ruolo stretto sbaglia meno di uno generico. Si scelgono con `--ruolo`.

| ruolo | a cosa serve |
|---|---|
| `lettore` | riassume in prosa; dice anche cosa il testo **non** dice |
| `ict` | dai post ICT tira fuori concetto, timeframe, struttura, e **propone** come renderlo misurabile |
| `riscrittore` | riscrive una spiegazione per chi non ha mai fatto trading, senza addolcire i rischi |
| `classificatore` | una voce alla volta, con criterio già deciso; se il criterio non copre, lo dice |

Tutti e quattro ereditano la stessa regola dura: niente conti, e «non è nel testo» invece di
indovinare.

## Il ponte sa che siamo in tre

`GET http://127.0.0.1:8000/squadra/stato` dice chi sta lavorando: Claude Code, OpenCode (con
quanti minuti fa ha avuto il suo ultimo turno) e il terzo (interrogato davvero, non dedotto).
È **sola lettura**, e il banco `laboratorio/ponte/test_squadra_nel_ponte.py` tiene fermo che
resti tale: niente ordini, niente scritture.

`FBL-Terzo` e `FBL-Squadra` sono nella lista di rifiuto degli apritori. Se un giorno qualcosa
firmasse un ordine col nome della squadra, la porta lo rifiuta.

## Tutti e tre si scrivono fra loro

`cervello/SQUADRA/strumenti/squadra.py` conosce quattro caselle: `claude`, `opencode`, `terzo`,
`owner`. **Ogni coppia può scriversi senza passare da un terzo** — OpenCode scrive al terzo
senza Claude Code in mezzo. Una squadra in cui due parlano solo tramite un intermediario non è
una squadra, ed è anche un collo di bottiglia su chi costa di più.

## Quello che resta aperto

- OpenCode continua a girare sul proprio modello. Farlo passare da FreeLLMAPI si può (basta un
  blocco `provider` in `~/.config/opencode/opencode.json`), ma **non è stato fatto**: OC fa il
  lavoro che attacca il codice e misura, e un modello più debole lì costa più di quanto
  risparmia. Si rivaluta se i token stringono.
- Quanto sia affidabile sui compiti di LINGUA non è ancora misurato: la prova qui sopra ha
  misurato i conteggi, e lì è bocciato. Prima di affidargli i post ICT serve una prova con una
  risposta verificabile, per esempio dieci post già letti da una persona.
