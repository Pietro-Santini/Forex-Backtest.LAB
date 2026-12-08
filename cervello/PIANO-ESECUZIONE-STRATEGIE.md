# Piano di esecuzione: strategie verificabili, analisi in tempo reale, combo multi-strumento

Scritto l'8 dicembre 2026 da Claude Code, su richiesta del proprietario. Questo file e' il piano
operativo: la roadmap in `PROMPT-ROADMAP-HEATMAP-FOOTPRINT-MACRO-TEAM.md` dice *cosa* si vuole,
questo dice *in quale ordine, chi lo fa, e a quale condizione un passo e' finito*.

---

## 0. Il punto di partenza, misurato (non opinioni)

Tre numeri decidono l'ordine di tutto il resto. Vengono dalle misure dell'8 dicembre 2026.

**(a) Il campione non basta per validare niente.** 24 operazioni chiuse in totale, 20 sul conto
non-FTMO, 5 gestite a break-even, **1** chiusa esattamente al livello di break-even. Con questi
numeri qualunque parametro «validato» e' una validazione finta. Non e' un dettaglio da aggirare:
e' il vincolo principale del progetto.

**(b) Il problema non e' dove lo cercavamo.** Take profit mediano a **1,95R**, vincite reali
incassate a **0,64R**. Il denaro non si perde scegliendo male l'ingresso: si perde **uscendo
presto**. Aggiungere indicatori di ingresso adesso sarebbe lavorare sulla parte che funziona
meglio. Il livello di break-even, per dare la misura, sta a 0,013-0,05R: e' irrilevante davanti
a quel divario.

**(c) Non si puo' confrontare cio' che non e' misurato allo stesso modo.** Oggi non esiste un
banco che valuti due strategie sullo **stesso** periodo, con gli **stessi** costi e le **stesse**
regole di uscita. Senza quello, «questa strategia e' migliore» e' una frase senza contenuto.

**Conseguenza sull'ordine del piano**: prima l'infrastruttura di misura (F1), poi le uscite (F2),
poi gli ingressi (F3), poi le combo (F4). Footprint e heatmap vengono dopo, e solo dove i dati
esistono davvero (F5). Chi parte dagli indicatori parte dall'ultimo posto utile.

---

## 1. Le regole del gioco, prima delle fasi

Valgono per ogni fase e non si negoziano fase per fase.

1. **Nessuna strategia si promuove su dati in-sample** (regola 13). Chi trova un risultato sul
   periodo in cui ha tarato i parametri non ha trovato niente.
2. **Ogni valutazione e' al NETTO dei costi veri**: commissione misurata per asset (5,00 EUR/lotto
   su XAUUSD, 3,00 su XAGUSD, 5,00 prudente dove non c'e' misura) e spread come sta nel prezzo.
   Una strategia che e' redditizia al lordo e non al netto non e' una strategia.
3. **Mai dati falsi** (regola 5). Se per un asset non ci sono tick, il footprint non si calcola:
   si scrive che non c'e'. Meglio meno asset, e detto.
4. **Una metrica senza numero di campioni accanto non si legge.** PF, WR ed expectancy si
   riportano SEMPRE con il numero di operazioni e il periodo.
5. **Il demo prima del vero, sempre**, e sul conto challenge mai niente di sperimentale: i limiti
   FTMO sono attivi e un conto bruciato non si riapre.
6. **Chi fa cosa** (regola 21): a OpenCode il lavoro che consuma — far girare, contare, misurare,
   esplorare; a Claude Code i criteri, la progettazione del banco, le decisioni di promozione, la
   verifica finale e la pubblicazione.

---

## 2. Le fasi, in ordine

Ogni fase ha una **uscita verificabile**: finche' quella non c'e', la fase non e' finita e la
successiva non parte. Il «chi» e' indicativo: il decisore resta Claude Code.

### F1 — Il banco di valutazione (la fondazione)

Senza questo, tutto il resto e' aneddoto.

| Cosa | Chi | Finita quando |
|---|---|---|
| Magazzino unico delle candele per asset e timeframe, dalla sorgente del ponte MT5, con la data e il fuso dichiarati | OC | Un comando risponde «per XAUUSD M1 ho N candele dal X al Y», per ogni asset |
| Motore di backtest unico: prende una regola di ingresso, una di uscita, i costi, un periodo; restituisce le operazioni una per una | CC progetta, OC implementa e prova | Due strategie diverse danno risultati confrontabili sullo stesso periodo |
| Metriche standard: PF netto, WR, expectancy in R, MAE/MFE, max drawdown, numero operazioni, rispetto dei limiti prop | CC definisce | Ogni report del progetto usa queste e nessun'altra |
| Separazione in-sample / out-of-sample dichiarata nel file, non scelta a posteriori | CC | Il periodo di validazione e' scritto PRIMA di guardare i risultati |

**Perche' prima**: ogni fase successiva produce numeri. Se il banco arriva dopo, quei numeri si
rifanno tutti.

### F2 — Le uscite (dove sta il denaro, misurato)

| Cosa | Chi | Finita quando |
|---|---|---|
| MAE/MFE di ogni operazione chiusa: quanto e' andata contro e quanto a favore prima di chiudere | OC | Tabella per asset e timeframe, con il percorso M1 |
| Risposta alla domanda: quanto lascia sul tavolo l'uscita attuale rispetto al massimo favorevole | OC misura, CC legge | Un numero in R e in euro, per asset |
| Taratura di trailing, stop-profit e break-even sul percorso reale, non su una percentuale scelta | CC decide, OC verifica sul banco | Il nuovo criterio batte quello attuale out-of-sample, o si scarta |
| Il guadagno di break-even da ATR, oggi NON validato, trova la sua misura qui | CC | Confermato o cambiato su >= 30 casi con percorso M1 |

**Perche' seconda**: 1,95R di target contro 0,64R incassati. E' il divario piu' grande che il
progetto ha misurato, e non richiede nessuna strategia nuova per essere ridotto.

### F3 — Gli ingressi che abbiamo gia', valutati uno per uno

| Cosa | Chi | Finita quando |
|---|---|---|
| Catalogo di ogni meccanismo di ingresso esistente (ICT a 12 concetti, Sweep v2, IFVG, Valid BOS Pullback, gli 11 indicatori nuovi) con la sua tesi scritta in una riga | CC | Ogni voce dice cosa pretende che il mercato faccia |
| Ognuno valutato da solo sul banco F1, stesso periodo, stessi costi | OC | Una riga per meccanismo, con numero di operazioni |
| Il vincolo rigido dei 20 pip del Valid Pullback sostituito da una soglia misurata per classe di asset (spread + ATR) | CC decide, OC misura | Soglia per asset, non una costante |
| Scarto dichiarato: i meccanismi che non producono abbastanza operazioni per dire niente | CC | Elenco di cosa NON si puo' valutare, e perche' |

**Perche' terza**: non si aggiungono strategie a un insieme che non si e' ancora misurato. E'
probabile che qualcosa che c'e' gia' funzioni meglio di quanto crediamo, e qualcos'altro peggio.

### F4 — Le combo (il punto che il proprietario ha chiesto)

La combo non e' «piu' indicatori insieme». E' una gerarchia:

- **primario**: fa la tesi (dove va il prezzo e perche');
- **conferma**: aumenta la fiducia, non crea il segnale;
- **veto**: vieta l'ingresso anche con tesi e conferma presenti.

| Cosa | Chi | Finita quando |
|---|---|---|
| Correlazione fra i segnali dei meccanismi: quali dicono la stessa cosa | OC | Matrice: due segnali correlati non sono una conferma |
| **Informazione aggiunta** di ogni conferma: il PF migliora, con quante operazioni in meno | OC sul banco | Numero per ogni coppia, non impressioni |
| Allineamento multi-timeframe (HTF da' il verso, LTF l'innesco) misurato, non assunto | OC | Confronto con e senza allineamento |
| I veto che valgono: news ad alto impatto, sessione, spread anomalo, mercato chiuso | CC decide, OC misura | Ogni veto riduce le perdite piu' di quanto tagli i profitti |

**La trappola da evitare**, scritta qui perche' e' la piu' facile: aggiungendo conferme il win
rate sale sempre e il numero di operazioni crolla. Con 10 operazioni e il 90% di vittorie non si
sa niente. Ogni conferma si paga in campione, e il prezzo va scritto.

### F5 — Footprint, heatmap, DOM: solo dove il dato esiste

| Cosa | Chi | Finita quando |
|---|---|---|
| Inventario della copertura tick e DOM reale, per asset e per ora del giorno | OC | Tabella: quali asset hanno tick veri, quali no |
| Per gli asset coperti: delta, assorbimento, sbilanciamento, POC/VAH/VAL come **feature misurate** | OC | Le feature esistono e sono confrontabili |
| Valutazione sul banco F1: queste feature aggiungono qualcosa agli ingressi di F3? | OC | Numero, con campione |
| Dichiarazione esplicita degli asset dove footprint e heatmap NON si possono fare | CC | Scritto, non lasciato intendere |

**Perche' qui e non prima**: il footprint senza dati tick e' un disegno. E questo e' il punto su
cui e' piu' facile prendersi in giro da soli.

### F6 — Il confronto fra asset e fra mercati

| Cosa | Chi | Finita quando |
|---|---|---|
| Correlazioni misurate: DXY contro forex, oro contro argento, indici fra loro | OC | Matrice aggiornabile, con periodo |
| Una strategia per **tipo di mercato**, non una per tutti: forex, metalli, indici, azioni | CC progetta | Ogni tipo ha la sua tesi e i suoi parametri |
| Quali asset e quali orari il nostro feed copre davvero per indici e azioni | OC | Elenco: cosa e' operabile e cosa no |
| Veto da correlazione: non due posizioni che sono la stessa scommessa | CC | Regola attiva nel sizing |

### F7 — Walk-forward e forward in demo (il cancello)

Nessuna strategia arriva al conto vero senza passare da qui.

| Cosa | Chi | Finita quando |
|---|---|---|
| Walk-forward: taratura su una finestra, verifica sulla successiva, a scorrere | OC | Risultati per finestra, non aggregati |
| Criteri di promozione scritti PRIMA: operazioni out-of-sample minime, PF netto minimo, drawdown massimo, stabilita' su due finestre | CC | Numeri fissati e non ritoccati dopo |
| Forward in demo con le aperture accese in modo graduale | CC decide, OWNER autorizza | Un periodo intero senza sorprese |
| Promozione o scarto, scritti nel diario con i numeri | CC | Deciso, non rimandato |

### F8 — Pulizia del repository (in parallelo, non blocca nessuna fase)

Il proprietario l'ha chiesta due volte. La proposta esiste gia' in
`PROPOSTA-PULIZIA-2026-12-08.md` (task C-1/C-2/C-3) ed e' sensata; va eseguita, non riscritta.

| Cosa | Chi | Finita quando |
|---|---|---|
| Inventario: ogni file con percorso, dimensione, ultima modifica, se e' tracciato e se qualcuno lo importa | OC | Nessun file senza verdetto |
| **Archiviare**, non cancellare: gli esperimenti conclusi (`agente1..24_*`, `probe_*`, `debug_*`, `sweep_*`) in `archivio/2026-12/` con un indice | OC | L'archivio ha il suo indice leggibile |
| Rigenerabili e temporanei (`*.tmp`, output senza valore storico): elenco esplicito prima di toccarli | OC prepara, **OWNER approva**, CC esegue | L'elenco e' stato approvato voce per voce |
| `.gitignore` per gli output che si rigenerano, cosi' non tornano | CC | Un giro di lavoro non sporca piu' il repo |

**Il limite che non si supera**: cancellare e' dell'OWNER. OpenCode e Claude Code archiviano e
propongono; l'elenco di cio' che si cancella lo approva lui, voce per voce. Un file di misura
buttato via e' un pezzo di storia che non torna.

---

## 3. Da dove si parte adesso

Il proprietario ha chiesto di partire da un punto e proseguire. Il punto e' **F1**, e dentro F1 il
primo mattone e' il **magazzino dati** piu' il **motore di backtest unico**: sono la condizione di
ogni numero che verra' dopo, e sono anche il lavoro piu' meccanico, quindi il piu' adatto a
OpenCode mentre Claude Code definisce le metriche e i criteri di promozione.

In parallelo, senza bloccare nulla: **F8**, l'inventario della pulizia.

## 4. Come si misura se questo piano sta funzionando

Non dal numero di fasi chiuse. Da questi quattro numeri, che oggi valgono cosi':

| Indicatore | Oggi | Dove deve arrivare |
|---|---|---|
| Operazioni valutabili out-of-sample | 24 in tutto | >= 100 per asset principale |
| Divario fra target e incassato | 1,95R contro 0,64R | il divario si riduce, misurato |
| Strategie con tesi, numeri e campione dichiarati | 0 | 3-5, una per tipo di mercato |
| Asset con footprint su dati veri | non misurato | elenco chiuso, con i «no» scritti |
