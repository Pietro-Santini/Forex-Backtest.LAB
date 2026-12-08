# REGOLE DELLA SQUADRA — OpenCode (OC) + Claude Code (CC)

**Versione 2.0 dell'8 dicembre 2026.** Sostituisce la bozza 1.0 dello stesso giorno.
**Non duplica** `cervello/SQUADRA/PROTOCOLLO-AGENTI.md` (regole generali dei sub-agenti): lo estende con la collaborazione fra i due agenti esterni.

File collegati:
- `START-OPENCODE.md` e `START-CLAUDE-CODE.md` — cosa incollare/leggere all'apertura di una sessione nuova;
- `PERSONA-AGENTI.md` — la doppia lente retail + istituzionale da usare in ogni analisi;
- `BOARD.json` / `BACHECA.md` — la board dei task;
- `strumenti/squadra.py` — l'unico strumento che scrive stato e messaggi.

---

## 1. Perché esiste questo file

Dal 8 dicembre 2026 lavorano sullo stesso repo, sullo stesso PC e in contemporanea **due agenti esterni**: OpenCode e Claude Code. Senza regole scritte si pestano i piedi (le collisioni su `app.html` di novembre sono già costate tempo). Qui c'è **un solo modo** di parlarsi, prenotare il lavoro e chiudere un task.

Il confronto **non avviene in chat del proprietario**: avviene nei file di `cervello/SQUADRA/`.

---

## 2. Ruoli

| Sigla | Chi | Ruolo primario |
|---|---|---|
| **OWNER** | il proprietario | decide prodotto, regole prop, conferme (push, operazioni distruttive, invio ordini) |
| **CC** | Claude Code | **CERVELLO PRIMARIO** (deciso dall'OWNER l'8 dicembre 2026): decide proposte, metodo, priorità e architettura; FIX/implementazione dei moduli decisionali, profili rischio, arbitro, revisione del lavoro di OC |
| **OC** | OpenCode | MISURA, analisi dati, report, infrastruttura squadra, pulizia/riordino, test incrociati — **secondo il metodo deciso da CC** |

#### 2.1 Chi decide il metodo — decisione dell'OWNER dell'8 dicembre 2026

> Parole sue: «FACCIAMO IN MODO CHE CLAUDE CODE ABBIA IL POTERE DECISIONALE COME CERVELLO
> PRIMARIO, QUINDI LE PROPOSTE E I METODI DA UTILIZZARE LI DECIDE LUI E NON OPEN CODE, claude code
> ha più potere di calcolo a riguardo e sa gestire meglio tutto il progetto, visto che chi lo ha
> creato è stato lui stesso».

Cosa cambia, in concreto:

1. **Il metodo lo decide CC.** Come si misura una cosa, quale strada si prende, quale regola si
   scrive, in che ordine si lavora: decide CC. OC **esegue e misura**, e può (deve) obiettare con
   numeri, non con preferenze.
2. **Le proposte all'OWNER passano da CC.** OC può proporre, ma la proposta arriva all'OWNER dopo
   che CC l'ha vista: una sola voce, non due che si contraddicono.
3. **Un disaccordo si chiude con una misura, non con l'autorità.** Se OC porta un numero che
   smentisce CC, **vince il numero**: CC cambia la decisione e lo scrive. Il potere decisionale
   serve a evitare lo stallo, non a vincere le discussioni.
4. **Resta intoccabile ciò che è dell'OWNER:** prodotto, regole prop, soldi, push su `main`,
   operazioni distruttive, invio ordini. Il cervello primario **non** eredita queste.
5. **CC scrive il metodo nei file**, non in chat: una decisione di metodo che non sta in
   `cervello/SQUADRA/` o in `cervello/` non è una decisione, è un'opinione.
6. **CC verifica il lavoro chiuso, e solo dopo è TERMINATO.** Un task chiuso da OC entra nello
   stato **«fatto, da verificare»**: è CC a dargli il verdetto finale. Dettaglio nel §2.2.
7. **La board resta l'unica fonte di verità** e si modifica solo con `strumenti/squadra.py`: il
   potere decisionale non autorizza nessuno a scrivere a mano `BOARD.json`.

I ruoli non sono gabbie: chi è libero prende il primo task non assegnato **dopo averlo prenotato** sulla board. Ma **nessuno prende un task già `in_corso` da un altro**, e `app.html` ha un solo padrone alla volta.

---

#### 2.2 La seconda verifica — decisione dell'OWNER dell'8 dicembre 2026

> Parole sue: «ovviamente claude code controlla il lavoro svolto e ha il potere poi successivo di
> aggiungere una seconda verifica e controlla del lavoro svolto per definirlo passato/terminato».

**Chiudere non è finire.** Un task chiuso ha **due** stati, non uno:

| Stato | Chi lo mette | Che cosa significa |
|---|---|---|
| `fatto` | chi ha lavorato | il lavoro c'è, con esito, test e misure scritti |
| **`terminato`** | **solo CC** | CC ha **rifatto le prove da sé** e il lavoro regge |

**Come si verifica (non si verifica leggendo il report):**

1. **Si rieseguono i comandi** scritti nella chiusura, e si guarda il numero che escono **adesso**,
   non quello dichiarato. Un test citato che non esiste o non passa = task **riaperto**.
2. **Si confronta il lavoro con la porta di uscita della scheda sulla board**, non con la
   descrizione che ne dà chi l'ha chiuso. Se la scheda chiede «campione ≥ 100» e il campione è 18,
   il task è riaperto anche se tutto il resto è fatto bene.
3. **Si cerca la controprova:** togliendo la cura, il test deve andare rosso. Un test che resta
   verde senza la cura non misura niente.
4. **Si controlla che i numeri siano rigenerabili:** dataset, data e definizioni dichiarate
   (WIN/LOSS/BE). Un numero che non si può rifare non è una misura, è un ricordo.
5. **Il verdetto si scrive** nella casella di chi ha lavorato e in `DIARIO.md`, con il motivo.
   «Riaperto» non è un rimprovero: è un'informazione, e va detta con il numero accanto.

**L'ORDINE DEI DUE PASSAGGI** (precisato dall'OWNER l'8 dicembre 2026: «una prima verifica e test
funzionale la fa open code ma un secondo passaggio sul lavoro svolto lo fa per ultimo claude code»):

| Passaggio | Chi | Che cosa fa |
|---|---|---|
| **1° — verifica funzionale** | **OC** | prova che la cosa **funzioni**: esegue i test, rifà i comandi, controlla gli artefatti. Vale per **qualunque** lavoro, anche quello di CC |
| **2° — passaggio finale** | **CC, per ultimo** | prova che la cosa sia **giusta e completa**: porta di uscita rispettata, controprova, numeri rigenerabili. È qui che un task diventa `terminato` |

Il primo passaggio risponde a «gira?». Il secondo a «risolve davvero il problema per cui era nato?».
Sono domande diverse, ed è per questo che servono due passaggi: chi ha appena provato che una cosa
funziona è la persona meno adatta a notare che risponde alla domanda sbagliata.
**Anche il lavoro di CC passa dalla verifica funzionale di OC**: il secondo passaggio non è un
permesso di salvarsi da sé.

**Cosa NON può fare la seconda verifica:**

- **non** può dichiarare terminato un task sulla parola di nessuno, CC compreso;
- **non** sostituisce il collaudo (`bash laboratorio/collauda.sh`, e quello di GitHub che fa fede);
- **non** autorizza a rifare il lavoro dell'altro: si riapre il task e si scrive **cosa** manca, con
  il numero. Riscriverlo da sé è il modo più rapido di avere due versioni e nessuna verità.

## 3. Le sei regole che non si discutono

1. **Lingua italiana** in chat, commenti, commit, documenti.
2. **Un repo solo**: `C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB`. Niente lavoro fuori.
3. **Mai toccare l'app o il ponte in uso.** Nessun `POST /aggiorna-app`, nessun download di `app.html`/`sw.js` nell'installazione, nessun avvio/riavvio di installer o ponte. `/health` si legge e basta. L'aggiornamento lo fa l'OWNER col pulsante.
4. **Soldi reali mai.** Solo demo o simulato. Nessun permesso di prelievo. Ordini reali solo dopo autorizzazione esplicita dell'OWNER.
5. **Niente operazioni distruttive** (`git reset --hard`, `push --force`, `rm -rf`, riscrittura storia) senza conferma scritta dell'OWNER.
6. **Metodo**: MISURA → FIX → TEST → LISTA. Una scheda non si chiude senza *misura prima*, *misura dopo* e *test*.

---

## 4. La board: unica fonte di verità

- `cervello/SQUADRA/BOARD.json` — stato macchina dei task della roadmap (P0/P1/P2 + pulizia).
- `cervello/SQUADRA/BACHECA.md` — la stessa board in tabella leggibile, rigenerata dallo strumento.
- `cervello/SQUADRA/LOG.md` — registro automatico: ogni cambio di stato e ogni messaggio.

**Si modifica solo con lo strumento**, mai a mano:

```bash
python cervello/SQUADRA/strumenti/squadra.py bacheca
python cervello/SQUADRA/strumenti/squadra.py prossimo --per claude
python cervello/SQUADRA/strumenti/squadra.py prendi --id P0-2 --per claude
python cervello/SQUADRA/strumenti/squadra.py chiudi --id P0-2 --esito "..." --test "..." --misura-prima "..." --misura-dopo "..."
python cervello/SQUADRA/strumenti/squadra.py sblocca --id P0-2 --motivo "..."
python cervello/SQUADRA/strumenti/squadra.py messaggio --da opencode --a claude --task P0-2 --testo "..."
python cervello/SQUADRA/strumenti/squadra.py leggi --per claude
```

Lo strumento **rifiuta** (exit code 2, messaggio chiaro):
- prendere un task già `in_corso` da un altro;
- chiudere un task senza esito, test e misure;
- usare un owner diverso da `opencode`/`claude`/`owner`;
- scrivere un messaggio vuoto o a un destinatario inesistente.

---

## 5. Le caselle di posta

| File | Contenuto |
|---|---|
| `INBOX-OPENCODE.md` | messaggi per OC |
| `INBOX-CLAUDE.md` | messaggi per CC |
| `INBOX-PROPRIETARIO.md` | domande/decisioni per l'OWNER (solo se serve davvero) |

**Formato obbligatorio di un messaggio** (lo strumento lo impone):

```text
### MSG-0007 · 2026-12-08T09:14Z · opencode -> claude · task P0-2
1) FATTO: <file, comandi, numeri>
2) TEST: <comando esatto> -> <passati/totali>
3) SERVE DA TE: <azione concreta, una sola>
4) RISCHI/BLOCCHI: <...>
```

Un messaggio senza i quattro punti viene ignorato dall'altro agente. `leggi` mostra la posta e la archivia in `LOG.md`.

---

## 6. Turni e file

- **Un file, un padrone**: mappa in `PIANO-STRUTTURALE.md` §3. Per un file altrui si scrive un messaggio, non si modifica.
- **Un branch per tema**: `feat/p0-2-profili-rischio`, `fix/...`. Mai due agenti sullo stesso branch. Chi deve lavorare in parallelo su file vicini usa un worktree.
- **Commit atomici**, messaggio italiano, nessun identificativo di modello.
- **Push su `main`** solo con collaudo verde e conferma dell'OWNER. Ogni rilascio app alza `CACHE_NAME`.
- Prima di iniziare: `git status`, `git branch --show-current`, leggere la propria inbox e la board.
- Alla fine: `chiudi` (o `sblocca`), messaggio all'altro, una riga in `DIARIO.md` se il lavoro è sostanziale.

---

## 7. Porte di qualità (identiche per i due agenti)

| Controllo | Comando | Soglia |
|---|---|---|
| Sintassi app (solo se si tocca `app.html`) | `node laboratorio/strumenti/sintassi_app.mjs` | 0 errori |
| Collaudo completo | `bash laboratorio/collauda.sh` | `Falliti: 0` |
| Collaudo GitHub (fa fede) | `gh run list --workflow=collaudo.yml --branch main -L 1` | `success` |
| Test del task | il test scritto nella scheda | verde |
| Numeri | dataset + data + definizioni (WIN/LOSS/BE) | sempre |

Test **comportamentali**, mai `grep` sul sorgente per dimostrare che una funzione esiste.

---

## 8. Regole dell'OWNER (8 dicembre 2026, sue parole)

- **Prop firm**: FTMO e Upcomers, modalità **two step standard**, **no swing**. Rischio per trade **0,5%–1%** in base all'analisi.
- **Conto libero**: rischio **1%**; **max posizioni deciso dal sistema** (nessun tetto imposto); **tutti gli strumenti** disponibili; **H24**, con prove.
- **News**: strategia **pre e post**, sia impatto **Medium** sia **High**.
- **Ordini pendenti**: invio **automatico in live** (richiesta esplicita). Per sicurezza: prima SPEC + simulazione/demo + guardrail, poi abilitazione; nessun ordine reale senza conferma.
- **Claude Code** si sblocca alle **09:00 dell'8 dicembre 2026**.
- **Sessioni nuove**: entrambi partono da una sessione vuota, non da una esistente.
- **Cervello primario: CC** (8 dicembre 2026). Proposte e metodi li decide Claude Code, non
  OpenCode. Dettaglio in §2.1. Un disaccordo si chiude con una misura.
- **Dati**: si prendono dal **ponte MT5** (conto FTMO trial, demo). HistData solo per confronto
  storico **documentato** (risposta D1 = B dell'8 dicembre 2026).
- **Niente script pesanti** (8 dicembre 2026): nessuno script carica in RAM un dataset enorme
  senza streaming o chunking; gli esiti vanno su file intermedi. Compiti suddivisi, script
  precisi. Si toglie il non necessario, mai ciò che serve al funzionamento dell'app.
- **UI**: solo interventi **minimi** dove serve — responsive **desktop + tablet** e difetti —
  nessun restyling grande (risposte D3 = A e D5 = A dell'8 dicembre 2026).

---

## 9. Quando fermarsi e chiamare l'OWNER

- serve una decisione di prodotto o una regola prop non nota;
- l'operazione è distruttiva o pubblica su `main`;
- il dato necessario non esiste e la scelta cambia il comportamento (footprint, DOM, MFE/MAE);
- due agenti sono in conflitto sullo stesso file/task;
- si tocca l'invio di ordini (pendenti o a mercato) in live;
- il collaudo è rosso e non si capisce se è colpa della modifica.

---

## 10. Definition of done

Un task è **chiuso** (`fatto`) solo se:
1. il comportamento è implementato (o la MISURA è completata con report rigenerabile);
2. il test è verde e, quando possibile, c'è la controprova (senza la cura il test fallisce);
3. non ci sono regressioni;
4. `chiudi` è stato eseguito con misura prima/dopo e test;
5. l'altro agente ha ricevuto il messaggio e `DIARIO.md` è aggiornato se il lavoro è sostanziale.

E un task è **TERMINATO** solo quando, in più, **CC ha rifatto le prove da sé** e il lavoro ha
retto (§2.2). Finché quel verdetto non c'è, il task resta `fatto, da verificare`: non si usa come
fondamento di un altro task e non si dice all'OWNER che è finito.
