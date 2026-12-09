# Il cervello di Forex Backtest LAB

Qui sta tutto quello che il progetto "sa" di se stesso. Gli agenti AI non hanno memoria tra una
sessione e l'altra: **ricordano solo quello che è scritto qui**. Se una cosa non è scritta qui, al
prossimo giro è dimenticata.

| File | Cosa contiene | Chi lo aggiorna |
|---|---|---|
| `METODO.md` | Le domande da farsi prima di agire, il piano, la verifica | si affina con le lezioni |
| `PROPRIETARIO.md` | Come lavora e ragiona il proprietario, come parlargli, cerchi aperti | chi lo conosce meglio |
| `REGOLE.md` | Regole che nessun agente può superare (soldi veri, chiavi, pubblicazione) | solo il proprietario |
| `MAPPA.md` | Com'è fatto il progetto: pezzi, porte, file, dati, dove si trova cosa | chiunque scopra qualcosa di nuovo |
| `BUG.md` | Bug aperti e risolti, con causa vera e test che li controlla | chi trova o corregge un bug |
| `LEZIONI.md` | Errori di ragionamento già fatti e come non rifarli | chi sbaglia (e se ne accorge) |
| `IDEE.md` | Idee per estetica, semplicità, leggerezza, guide per neofiti | chiunque, con priorità |
| `DIARIO.md` | Cosa ha fatto ogni giro di agenti, con l'esito del collaudo | il regista, a fine giro |
| `PUBBLICARE.md` | **Come si pubblica un aggiornamento** (sito, computer, server) e come funziona il collaudo: la procedura passo passo, anche da fare a mano | chi cambia il modo di pubblicare |
| `CONSEGNA.md` | **Da leggere per primo se riprendi il lavoro senza aver visto le sessioni precedenti**: com'e' fatto il sistema, cosa e' stato fatto, cosa manca | chi consegna il lavoro |
| `SCALETTA-MAIN-2026-12-09.md` | **L’ORDINE IN CUI SI LAVORA** (dal 9 dicembre 2026, ordine del proprietario): supera `SCALETTA-GENERALE-PROGETTO.md` e il PDF del terzo. Blocco A (bot, analisi, strategie, strumenti) per PRIMO, migrazione per ULTIMA. Ogni capitolo dice come si misura che è fatto | si legge prima di scegliere cosa fare |
| `LISTA-MAIN-PROPRIETARIO.md` | **LISTA PRINCIPALE** (dal 2 dicembre 2026, richiesta esplicita del proprietario): tutto il lavoro rimasto, a capitoli, in ordine di lavoro. Si legge PRIMA di scegliere cosa fare, si aggiorna a ogni cura con stato e prova | chiunque lavori: si legge prima, si aggiorna dopo |
| `RICHIESTE-SESSIONE-30-NOVEMBRE.md` | **Registro autoritativo delle richieste del proprietario** (28/29/30 novembre + 1-2 dicembre + **sessione 3-4 dicembre** in testa al registro): voci con data, richiesta, cosa fatto, STATO e file di prova; procedure di aggiornamento e verifica incrociata | chi coordina; ogni nuova richiesta va aggiunta qui |
| `PROMPT-PER-OPEN-CODE-4-DICEMBRE.md` | **Promemoria di lavoro del 4 dicembre 2026** (notte): la cura madre del canale ordini, i 12 difetti aperti con file:riga e numeri, le regole non negoziabili e l'ordine di lavoro consigliato. È il file da incollare a una sessione nuova o da dare a un agente | chi riprende il lavoro o divide i compiti |
| `PROMPT-PER-OPEN-CODE-3-DICEMBRE.md` | Promemoria precedente (3 dicembre): il blocco all'avvio e il canale ordini, per storico | come sopra |
| `CONSEGNA-OPENCODE-19-NOVEMBRE.md` | La **consegna del 24 novembre** (registro modifiche, sezione 11). In fondo: «AGGIORNAMENTO 30 NOVEMBRE / 1 DICEMBRE 2026» con indicatori, strategie, bot H24, pannelli, analista, persistenza e MT5 | chi consegna il lavoro |

## Protocollo (vale per ogni agente)
1. **Prima di lavorare:** leggi `METODO.md`, `PROPRIETARIO.md`, `REGOLE.md`, poi `MAPPA.md` e le voci di `BUG.md`/`LEZIONI.md` che
   riguardano la parte che toccherai.
2. **Mentre lavori:** un bug si dichiara corretto solo con un **test** in `laboratorio/` che prima
   falliva e ora passa. Senza test è un'opinione.
3. **Dopo:** aggiorna i file qui sopra. Una lezione si scrive come regola pratica ("le date delle
   candele finte vanno in ISO con Z, altrimenti…"), non come racconto.
4. **Mai cancellare** voci di `BUG.md` o `LEZIONI.md`: si chiudono, con data e commit.
