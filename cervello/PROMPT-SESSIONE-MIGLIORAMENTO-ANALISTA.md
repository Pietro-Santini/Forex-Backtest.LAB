# PROMPT PER LA SESSIONE NUOVA — Miglioramento analista, motore di apertura e squadra agenti

> Scritto dal proprietario il 7 dicembre 2026 (sera) e trascritto senza togliere nulla.
> Questo file è la copia autorevole; la stessa richiesta è nel `DIARIO.md` e i punti da fare
> sono in `LISTA-MAIN-PROPRIETARIO.md` (capitolo dedicato). **Priorità estrema.**

---

## PREMESSA — DOVE SI LAVORA E CON COSE REGOLE

Lavoriamo sul repo vero `C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB` (la cartella
`Desktop\trading\backtest app\applicazione` è solo uno specchio di `app.html`: non si lavora lì).
Prima di toccare qualunque cosa si leggono `cervello/PASSAGGIO-OPENCODE.md`, `cervello/REGOLE.md`,
`cervello/LEZIONI.md`, `cervello/LISTA-MAIN-PROPRIETARIO.md` e `cervello/DIARIO.md`.

Regole non negoziabili:
- **Lingua: italiano** sempre (chat, codice, commenti, commit).
- **Nessun identificativo di modello** in commit, codice o pagine; **nessuna chiave** nel repo.
- **Mai aggiornare/avviare/riavviare l'app o il ponte in uso**: solo letture (`/health`,
  `/history`). Il lavoro dell'agente finisce con `git push`: l'app la aggiorna il proprietario
  premendo lui il pulsante.
- **Metodo fisso: misura → fix → test → lista.** Si riproduce il difetto con un numero, si
  corregue, si aggiunge un TEST COMPORTAMENTALE (che misura il comportamento, non che cerca
  stringhe nel sorgente), poi si aggiorna la lista. Ogni banco nuovo va accompagnato dalla sua
  CONTROPROVA (a fix sospeso il banco deve tornare rosso).
- **Prima di ogni push**: collaudo completo locale verde (`bash laboratorio/collauda.sh` con
  `C:\Program Files\Git\bin\bash.exe`), poi push su `main` (conferma del proprietario), poi
  verificare il collaudo su GitHub: **quello di GitHub è la verità**.
- **Ogni rilascio** alza di uno `CACHE_NAME` in `sw.js` (l'hook di pre-push lo richiede) con la
  voce di changelog.
- **Subagenti sempre**, un subagente per punto/tema/capitolo, risultati coordinati e lista
  aggiornata dopo ogni passo verificato.
- **Scrivere TUTTO nel dettaglio**: ogni decisione, misura, numero e motivo finisce nel
  `DIARIO.md` e nella `LISTA-MAIN-PROPRIETARIO.md`. Tutto quello che si fa in questa sessione è
  oro per tutto il programma.

## OBITTETTIVO MISURABILE (il metro con cui si giudica il lavoro)

Numeri di adesso, misurati: **win rate 39,1%**, **profit factor 0,64**. Sono assolutamente da
migliorare. Traguardo minimo da raggiungere e dimostrare con un campione significativo (almeno
100 operazioni sullo stesso periodo/storico): **win rate ≥ 50%** e **profit factor ≥ 1,2**, con
**R/R medio ≥ 1,5** e **nessuna operazione con entry-TP/SL ravvicinati senza logica**.

---

## I LAVORI, IN ORDINE

### 1. Analisi dettagliata dei risultati già esistenti
- Ricostruire dalle posizioni chiuse/aorte (Trade Journal, storico MT5, storico replay/backtest)
  una statistica completa per: esito (TP/SL/BE/SP), asset, timeframe, sessione, giorno della
  settimana, strategia/concetto applicato, distanza entry→SL e entry→TP in pip, durata,
  R/R realizzato, ore di apertura/chiusura.
- Mettere in evidenza **cosa va bene e cosa va male**: quali concetti/sessioni/ore guadagnano e
  quali perdono, con numeri, non a intuito.
- Misurare il **profitto perso**: quante operazioni chiuse a BE/SP che sarebbero arrivate a TP,
  quante chiuse in guadagno prima del TP, quante con SL spostato.
- Output: un rapporto (in `cervello/` o `laboratorio/risultati`) riassunto in DIARIO e LISTA.

### 2. Migliorare il sistema di aperture
- Dai dati del punto 1, definire **poche strategie** (non tante) con entry, SL, TP, invalidazione
  e condizioni di contesto chiaramente scritti e testabili.
- Ogni strategia va provata in **backtest su dati passati** (storico CSV multi-timeframe, più
  periodi possibili) con win rate, profit factor, expectanza in R, drawdown, numero di trade.
- **Promuovere solo le strategie con evidenza**; spegnere o limitare quelle senza campione o con
  aspettativa negativa.

### 3. Timing delle posizioni e sessioni migliori
- Misurare in quali **sessioni** (Sydney/Tokyo/Londra/New York, con orari LOCALI Europa/Rome) e
  in quali **fasce orarie** della giornata e della settimana il win rate e il profit factor sono
  migliori.
- Imparare le **sessioni di momentum**: ore di inizio/fine sessione, sovrapposizioni
  (Londra+New York), aperture asiatiche, e quando è meglio NON operare.
- L'analista deve usare queste misure per proporre o rifiutare un'apertura in base all'ora.

### 4. Macroeconomia giornaliera e settimanale
- Integrare un'analisi macro di contesto (calendario economico, eventi rilevanti della
  giornata/della settimana, valute interessate) che l'analista consulta PRIMA di aprire.
- Nessun numero inventato: solo dati verificabili e con la fonte scritta.

### 5. Concentrazioni di volumi, profili volumetrici, imbalance, footprint
- Usare i **profili volumetrici** (POC, VAH, VAL, aree di valore, HVN/LVN) per individuare
  concentrazioni di volumi e livelli.
- Rilevare gli **imbalance di mercato** (FVG/IFVG, displacement, vuoti di prezzo) con i concetti
  ICT già a registro.
- **Footprint**: insegnare all'app a leggere da sola order flow, delta, sqeeze/absorption e a
  imparare da sola i concetti del footprint sui dati storici e in live.
- **Autoapprendimento**: ogni lettura footprint/volumen confermata o smentita dal prezxo va
  registrata e riutilizzata (nessuna regola scritta a mano se la si può misurare).

### 6. Decisioni in tempo reale: aprire o non aprire
- L'analista deve poter **rifiutare** un segnale con un motivo scritto (struttura non validata,
  bias contrario, sessione sfavorevole, notizia, rapporto rischio/rendimento insufficiente,
  livelli troppo vicini, ecc.).
- **Confronto bias + indicatori**: direzione di mercato, struttura, multi-time-frame, tutti gli
  indicatori disponibili (nessuno escluso) devono dire la stessa cosa, o la combinazione va
  motivata.
- **Combo su più time frame**: aprire solo quando le conferme si allineano su almeno due/tre
  timeframe coerenti; altrimenti aspettare (pazienza come virtù, non come pigrizia).

### 7. Notizie (Forex Factory) come vantaggio
- Sapere QUANDO e COME intervenire intorno a un dato: blocco/attenzione prima/dopo, volatilità
  attesa, direzione probabile, e sfruttare la notizia a vantaggio (non subirla).
- Combinare notizia + struttura: una notizia Forex Factory su un livello chiave vale più di una
  notizia nel vuoto.

### 8. Ordini pendenti (limite) e gestione autonoma
- **Piazzare ordini limite in tempo reale** solo se la struttura è validata, con SL e TP già
  scritti e regole di invalidazione.
- **Togliere da solo gli ordini pendenti** quando il mercato non rispetta più regole/strutture
  (invalidazione, tempo scaduto, prezzo che attraversa senza reazione, notizia che cambia il
  quadro).

### 9. Tutti gli strumenti, nessuno escluso
- Tutti gli indicatori esistenti (e quelli nuovi) devono essere utilizzabili dall'analista e
  dal motore: verificare che nessuno resti scollegato dal percorso decisionale.
- **Costruire indicatori nuovi in autonomia** sulla base dello studio dei grafici (live e
  storico), con test behaviorali e registrazione a registro.

### 10. Autoapprendimento continuo
- Ogni posizione decisa e chiusa (e ogni segnale rifiutato) deve alimentare l'apprendimento:
  esito, motivo, contesto. Nessuna Decisione senza traccia.
- Confrontare ciò che l'analista credeva con ciò che il mercato ha fatto, e correggere le regole.

### 11. Riparazione entry/TP/SL ravvicinati (difetto confermato)
- È già successo molte volte: posizioni aperte con entry e TP/SL a pochi pip di distanza, senza
  senso. Regola da applicare e testare: **distanza minima** in pip (e multipli di ATR) tra
  entry→SL e entry→TP; sotto la soglia il segnale viene **rifiutato con motivo scritto**, mai
  aperto.

### 12. Istruire meglio l'analista su invalidità e uscite
- Riconoscere le **invalidazioni di struttura** (rotura, falsa rottura, sweep, mancato rispetto
  di un livello) e agire di conseguenza.
- **Spostare gli stop** a pareggio (BE) o a stop profit quando la struttura lo consente.
- **Chiudere prima** quando l'operazione non ha più senso di essere tenuta fino allo SL/TP
  (ragionamento scritto, non impressione).

### 13. Ragionare da istituzioni
- Le istituzioni si muovono spesso al contrario del retail: cercano lo **stop loss dei retail**
  prima di andare nella direzione voluta; lasciano **punti di liquidità** e li riprendono prima
  di partire.
- Insegnare all'analista a cercare queste tracce (equal highs/lows, liquidità lasciata,
  sweep delle pari) e a **anticipare** la mossa invece di inseguirla.

### 14. Due schemi diversi: conto LIBERO e conto PROP FIRM CHALLENGE
- Creare **due configurazioni distinte** di apertura e analisi: conto libero (nessuna regola di
  challenge) e conto prop firm (regole di drawdown, target, giorni, coerenza).
- Per ognuno: **R/R minimo proprio**, rischio per operazione, numero massimo di posizioni,
  sessioni consentite, quando è obbligatorio chiudere. Configurazioni separate, mai mescolate.

### 15. Squadra di agenti specializzati che si parlano tra loro
- Organizzare una **squadra di agenti** con ruoli precisi (per esempio: analista di struttura,
  analista di flusso/volumi, analista macro/notizie, gestore del rischio, revisore) che
  **condividono la stessa analisi dello stesso asset/time frame** e si confrontano.
- Ogni agente propone il proprio schema con motivazioni; la squadra valuta insieme e sceglie il
  migliore per quell'asset in quel momento.
- Ogni proposta, voto e motivo va **registrato** (per l'apprendimento e per la verifica a
  posteriori).

---

## COME SI LAVORA (organizzazione)

1. **Misurare prima**: ogni parte comincia dai numeri di ciò che esiste (storico, journal,
   dati reali) — niente coridor a intuito.
2. **Un capitolo alla volta**, con subagenti dedicati (uno per capitolo/tema), e la lista main
   aggiornata dopo ogni passo verificato.
3. **Backtest prima di credere**: una regola nuova non entra nel vivo senza prova su storico.
4. **Test comportamentali** per ogni modulo nuovo; **collaudo completo verde** prima del push.
5. **Scrivere tutto** in `DIARIO.md` e `LISTA-MAIN-PROPRIETARIO.md` nel dettaglio: data, misura,
   causa, cura, test, numero di versione. Niente va lasciato implicito.
6. **Push solo con conferma** del proprietario; dopo il push, verificare il collaudo su GitHub.

## DEFINIZIONE DI "FATTO"

Un punto è fatto solo quando: è misurato, la cura è applicata, esiste un banco verde (con la
controprova), il collaudo completo locale e quello di GitHub sono verdi, e.listato/cervello
dicono in italiano cosa è stato fatto con i numeri che lo dimostrano.