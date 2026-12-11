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

---

## 5. Stato reale dei punti chiusi (evidenza, limite, collegamento)

Aggiornato il 2026-12-11. Questa sezione e' la memoria operativa: ogni punto chiuso dice cosa ha
prodotto davvero, quale limite resta, e dove entra nel piano F1-F8.

| Punto | Cosa ha dato in pratica (evidenza) | Limite dichiarato | Collegamento piano |
|---|---|---|---|
| P0-1 | Misura esiti per causa/contesto (asset/TF/sessione/RR/pip-ATR/motivo chiusura). Ha reso visibile il divario uscita: TP mediano 1,95R vs incassato 0,64R (base del piano). | Campione piccolo (24 trade totali, 20 non-FTMO): descrittivo, non conclusivo. | F2 (uscite) e F7 (criteri promozione). |
| P0-2 | Soglie minime distanza/stop per classe asset (convenzione pip standard + pavimenti prudenziali FX=6/METALS=11/INDICES=10). Cablato in decisore + esecutore (safety net). Guardrail che blocca trade con stop troppo vicino al rumore/spread. | Pavimenti prudenziali, non ottimizzati OOS; restano da calibrare con ATR/costi per asset. | F3 (valutazione ingressi) e F4 (veto qualità esecuzione). |
| P0-3 | Profili rischio LIBERO/PROP separati e cablati (FTMO/Upcomers, limiti). | Va validato end-to-end su percorso live e casi bordo (P1-7). | F7 (promozione demo->live) e Criterio 2 (separazione LIBERO/PROP). |
| P0-4 | Arbitro decisionale APRI/NON_APRIRE/ATTENDI shadow-only con motivo registrato; buco conto-non-ok chiuso (commit locale). Copertura shadow 100% sui branch trade (normale/riprezza/conto-non-ok). | Shadow-only: non blocca/decide davvero; nessuna efficacia misurata su PnL. | F4 (arbitro/combo), P2-5 (squadra valutatori). |
| P0-5 | Baseline WR/PF congelata + walk-forward su regole candidate (out-of-sample). | Baseline su campione piccolo; va usata come confronto, non come prova. | F1/F7 (cancello promozione). |
| P0-6 | Loop apprendimento chiuso con guardrail: versioning parametri, INDICE, rollback, `--ispeziona`; metriche win/SL/TP corrette (conteggio su pnl>0 e motivi testuali). | Qualità apprendimento limitata da qualità/quantità dati; nessuna auto-attivazione regole. | F7 e CICLO CONTINUO. |
| P0-7 | Squadra OC+CC+Terzo operativa (bacheca/board/sentinella/risvegliatore). | Coordinamento non equivale a validazione strategia. | Tutte le fasi (esecuzione). |
| P1-2 | Misura sessioni/OOS (XAUUSD M5 120gg, offset UTC+2 misurato). Candidata: disabilitare XAUUSD 00-05/13-16 UTC (negativo OOS-stabile). Regola NON attiva. | Candidata, non attivata; rischio regime-change; va confermata su altro periodo/asset. | F4 (veto sessione) e CICLO CONTINUO. |
| P1-4 | Uscite validate: BE 1R OOS 60/40 migliora ma test resta negativo (con costo -5 EUR delta +344). Trailing/invalidazione non misurabili senza sequenza MFE/MAE. | Limite dati: no sequenza MFE/MAE completa; BE candidato, non promosso. | F2 (priorità massima). |
| P1-5 | Macro/news: fonti verificate (bridge /news 8000 OK, DXY proxy 8001 copertura 1.0). Report macro A6; veto macro SOFT disattivato default, fail-open, blocca solo nuove aperture. | Veto non attivo; efficacia non misurata; dipende da qualità feed. | F4 (veto macro/news) e F7. |
| P2-1 | Volumi/POC-VAH-VAL: esiste calcolo ma copertura reale parziale (tick-volume proxy). Correlazione XAUUSD grossolana n=529 e split BUY/SELL instabile. Nessun cablaggio decisionale. | Dato proxy, non footprint vero; correlazione non robusta. | F5 (footprint/dati reali) e F6 (correlazioni). |
| P1-1 | Gerarchia indicatori formalizzata (primari/conferme/veto) + ridondanze + origini segnale separate (Telegram/Sintra non sono strategie). Artefatto non attivo. | Classificazione iniziale da rivedere con dati; non cablata nel decisore. | F3/F4 (combo) e P2-5 (valutatori). |
| P1-3 | Funzione `classifica_news_strategiche()` per news Medium/High pre/post con azione suggerita (ATTENZIONE/RIDUCI_RISCHIO), senza blocco automatico. | Integrazione nel report macro parziale da completare; nessun filtro attivo. | F4 (veto/filtro news) e P1-5. |
| P2-5 | Modulo shadow valutatori indipendenti + arbitro prudente con log disaccordi JSONL. | Non integrato nel flusso live; regole valutatori da espandere. | F4 (arbitro) e P0-4. |
| P2-3 | SPEC ordini pendenti + simulatore shadow (LIMIT/STOP, validazioni, RR/livelli). Default OFF. | Nessun invio demo/live (richiede conferma OWNER e fase automatica dedicata). | F3/F4 (esecuzione) e sicurezza operativa. |
| P1-6 | Valutatore shadow combo multi-TF (allineamento HTF/LTF, invalidazione, RR; volume/imbalance solo dato reale). | Non integrato nel decisore/esecutore. | F4 (combo) e F5. |

## 6. Lezioni rilevanti (strategie / entry / exit / rischio)

Lezioni prese da `cervello/LEZIONI.md` e dalle misure del progetto. Solo quelle che cambiano una decisione.

- **Il problema misurato e' l'uscita, non l'ingresso.** TP mediano 1,95R vs incassato 0,64R: prima F2, poi F3/F4. Aggiungere ingressi senza migliorare uscita aumenta complessità senza attaccare il buco.
- **Campione piccolo = nessuna certezza.** 24 trade (20 non-FTMO, 5 BE, 1 chiuso a BE) non bastano per promuovere parametri. Ogni regola resta candidata finché non supera soglia campione/out-of-sample.
- **Misura prima di correggere.** Mai dichiarare causa senza numero. Vale per timing, news, spread, performance e bug (regola generale progetto).
- **Niente "verde" dichiarato senza prova eseguita ora.** Un collaudo/test riferito non e' un test verde. Per le strategie: un backtest aggregato non sostituisce OOS/walk-forward.
- **Costi reali e pavimenti per asset.** Uno stop troppo vicino (es. 20 pip fissi) non e' una regola universale: spread/ATR cambiano per classe asset (P0-2). Ogni soglia va misurata per asset.
- **Filtri/regole nuove: default OFF, fail-open, misura prima.** Pattern già usato (macro veto, RR minimo, timing): non attivare mai da codice senza conferma/OOS.
- **Conferme correlate non sono conferme.** Due segnali che dicono la stessa cosa (es. stesso sweep letto due volte) gonfiano fiducia ma non aggiungono informazione (F4).
- **Guardia MT5/ponte: mai ordine su conto sbagliato.** Verificare `/health` account prima di ordini; switch conto può avvenire; FTMO escluso quando non tradabile.
- **Ordini: commento corto e lotto minimo simbolo.** Ponte/MT5 rifiuta commenti lunghi; indici possono richiedere lotto minimo 0.1 (misurato).
- **Mai fidarsi di dati proxy come se fossero tick reali.** POC/VAH/VAL e footprint sono utili solo dove la copertura dati e' reale (P2-1/F5).

## 7. Concetti ICT-STUDIO operativi (dove entrano nel piano)

Fonte: `cervello/ICT-STUDIO/` (note estratte da post IG). Uso come **ipotesi operative da misurare**, non come verità validate. Quando una definizione è ambigua, si applica la regola di CONSOLIDAMENTO-DEFINIZIONI: etichetta + evidenza + fonte_post + misura (no scelta "comoda").

| Concetto ICT | Uso operativo | Dove entra | Guardrail |
|---|---|---|---|
| Liquidity sweep / BSL-SSL / equal highs-lows | Innesco di ingresso: presa liquidità + reazione (non solo tocco livello). | F3 (ingressi), F4 (conferma/veto). | Richiede conferma struttura/spostamento; no entry solo su sweep. |
| CHoCH / MSS (cambio struttura) | Conferma cambio direzione dopo sweep. | F3/F4 (conferma primaria/secondaria). | Definizione deve essere codificata e testata; evitare label soggettiva. |
| Order Block (OB) | Zona di ingresso/mitigazione dopo displacement. | F3 (primario) / F2 (invalidazione). | Usare definizione implementata `ob_candela` come base; "gamba" solo contesto (CONSOLIDAMENTO). |
| Breaker Block | Zona di inversione dopo fallimento struttura; utile per re-entry. | F3/F4. | DTP2QO4kk66 ha refusi/incoerenze: misurare, non fidarsi del testo. |
| Rejection Block | Candidato ingresso su rifiuto. | F3 (solo candidato). | **CONTRADDIZIONE APERTA** corpo vs stoppino: etichettare `rejection_block_candidato` con entrambe evidenze finché non misurato. |
| Fair Value Gap (FVG) / IFVG / IOFED / CE | Zona di sbilanciamento per entry/target; CE (50%) come livello operativo. | F2 (target/uscita) e F3 (entry). | Misurare fill/ripartenza per asset/TF; non assumere che ogni FVG venga colmato. |
| Premium/Discount (PD array / dealing range) | Filtro direzionale: buy in discount, sell in premium rispetto al range di riferimento. | F4 (filtro/veto), F3 (contesto). | Range di riferimento deve essere definito (sessione/giorno/swing), altrimenti arbitrario. |
| AMD / CRT (Accumulation-Manipulation-Distribution; candle range theory) | Lettura sequenza: accumulo, presa liquidità/manipolazione, distribuzione. | F3 (tesi), F2 (gestione/uscita), P2-4 (strategie candidate). | Mappare a regole misurabili (range, sweep, displacement, close nel corpo). |
| Killzone / sessioni (London/NY/Asia) | Filtro temporale: operare solo quando il setup ha statistica favorevole. | F4 (veto/filtro sessione), P1-2. | Solo con misura OOS per asset; default non bloccare senza evidenza. |
| DOL / Draw on Liquidity | Bersaglio logico: dove il prezzo può andare a prendere liquidità. | F2 (target) e F4 (tesi). | Non usare come certezza; combinare con RR minimo 1:2 e invalidazione. |
| Liquidity void / volume imbalance | Zona di movimento rapido; rischio slippage/continuazione. | F2/F5 (gestione), rischio esecuzione. | Dato reale/coverage da verificare; altrimenti solo annotazione. |

Nota: i 100+ acronimi (`DSZ2uB0kmvo`) sono solo indice nomi, non definizioni affidabili.

## 8. CICLO CONTINUO (ordine del proprietario)

Obiettivo permanente: **campiona -> misura -> migliora -> campiona**. Non si ferma a "una strategia trovata".

Regole del ciclo:
1. **Campiona**: raccogliere trade/opportunità con contesto completo (asset, TF, sessione, setup, RR, motivo, esito). Nessun ordine reale; demo/proposta tracciata.
2. **Soglia minima**: **n >= 30** per candidata prima di parlare di evidenza. Sotto 30 = ipotesi provvisoria.
3. **Misura**: PF/WR/expectancy in R, MAE/MFE, drawdown, costo, stabilità per finestra/OOS. Separare per regime/asset/sessione.
4. **Migliora**: una modifica alla volta (ingresso o uscita o filtro), con versione/rollback (P0-6) e confronto contro baseline (P0-5).
5. **Target rischio/rendimento**: ogni operazione candidata deve avere **RR minimo 1:2** (misurato sul piano entry/SL/TP). Sotto 1:2 non entra nel set "buono" salvo decisione esplicita.
6. **Filtri nuovi**: sempre soft, default OFF, fail-open, con misura prima di attivare.
7. **Promozione**: candidata -> testata OOS -> forward demo -> solo dopo conferma OWNER eventuale live. Nessun salto.
8. **Registro vivo**: aggiornare questo piano + board + file esiti dopo ogni punto chiuso (non a fine progetto).

Stato P2-4 (in corso): 10 candidate CAND-01..10 + estensione 224 combo asset/TF/formazione come provvisorie; campione da raccogliere fino a n>=30 prima di conclusioni.

## 9. Istruzioni proprietario (2026-12-11, MSG-0432) — vincoli operativi

Queste istruzioni hanno priorita' operativa e vanno rispettate in ogni punto.

1. **RR 1:2 non e' vincolo rigido.** Era un esempio. Ogni strategia ha i suoi schemi propri di SL/TP e regole di BE/stop-profit in tempo reale: vanno rispettati quelli. Il filtro RR minimo resta uno strumento soft (default OFF) e non deve imporre un numero unico a strategie diverse.
2. **Autonomia totale del bot/analista.** Deve funzionare sempre, anche senza OpenCode o Claude Code aperti. Monitoraggio posizioni (apertura/chiusura/spostamento SL/TP e motivo) deve girare da solo (loop python/scheduler/task). Se dipende da una sessione AI, e' difetto da risolvere.
3. **Commento chiusura posizioni: racconto vero (difetto grave).** Niente template generici ("invalidata", "coerente con il piano"). Serve racconto dall'apertura alla chiusura: struttura precedente, liquidita', trend, IFVG, order block, indicatori coinvolti, cosa e' successo, cosa ha funzionato/no. Va costruito dai dati disponibili (candele, zone, formazioni, eventi).
4. **Campo strategia: nome reale (difetto grave).** Mai solo `linea`/`market`. Mostrare strategia reale esistente (pullback, no_wick, ifvg, hs=Head&Shoulders — da esplicitare la prima volta, sweep_ifvg, trendline_liquidity, sweep_fvg, segnale_sweep, complex_hns, xau_liquidity_sweep, valid_boss_pullback, no_wick_retest_levels, motore_regole, triangles, xau_liquidity_sweep_v2, ecc.; nomi diversi per versioni diverse). Le sale segnali (Telegram, Sintra) sono ORIGINE del segnale (campo separato), MAI nella lista strategie. Correggere `chiave_strategia()`/`nome_strategia()` dove sbagliano.
5. **Bot intelligente auto-apprendente.** Obiettivo: impara dagli errori, corregge, decide meglio; sa piazzare anche ordini LIMITE (non solo market), attendere, validare su multi-TF/multi-asset. Non solo immagazzinare dati: deve aprire posizioni di test mandando segnale all'analista/esecutore Python esistente (mai OC/CC da terminale/API diretta). Fase test: si possono cercare piu' strategie/zone, aprire piu' posizioni, modificare parametri indicatori, usare profili volumetrici su qualunque asset/timeframe/barra.
6. **Pubblicazione.** Se una modifica richiede aggiornamento app per essere verificata (es. app.html/sw.js) segnalare `RICHIEDE AGGIORNAMENTO APP` in bacheca: CC fa collaudo+pubblicazione+aggiornamento app, poi retest. Modifiche solo-Python (analista/bot/strategie) vanno avanti senza fermarsi.
7. **Fine lista.** Alla fine di tutti i punti: test finale completo che verifichi tutte le regole applicate e il monitoraggio funzionante, poi fermarsi per collaudo/pubblicazione finale (fa CC/owner). Nessun push/main.

## 10. Lista d'attesa (bloccati per mancanza dati / campione)

Aggiornato 2026-12-11. Questi punti NON sono dimenticati: sono in attesa di una condizione misurabile.

| Punto | Perché in attesa | Cosa manca (condizione di sblocco) | Cosa usare intanto |
|---|---|---|---|
| P2-2 Footprint | Nessun dato tick reale/footprint per asset/orario. | Fonte tick reale o feed footprint affidabile per asset+orario, con copertura verificata. | POC/VAH/VAL solo come proxy (P2-1), senza chiamarlo footprint reale. |
| P2-6 Heatmap/DOM/Volume profile | Nessuna fonte heatmap/DOM reale integrata. | Feed DOM/heatmap storico o live affidabile + mappatura asset/timeframe + test. | Volume profile proxy già misurato (P2-1); non prendere decisioni “DOM conferma” senza dato reale. |
| P1-7 Doppio regime end-to-end | Validato solo su test mirati/simulazione. | Retest demo mirato: ordini, blocchi, margine, giornale su regime LIBERO e PROP (dry+demo controllato). | Test mirati `profili_rischio_esecutore_test.py` verdi; non dichiarare validazione live completa. |
| P2-4 Strategie definitive | Campione insufficiente. | n >= 30 trade/opportunità per candidata con contesto completo; poi walk-forward/OOS. | 10 candidate provvisorie + 224 combo in registro, RR come schema per strategia (non fisso), ciclo campiona->misura->migliora. |

### Nota heatmap / DOM / footprint (chiarimento)
- **Footprint** = impronta dei tick/contratti per prezzo dentro la candela (delta bid/ask, assorbimento, sbilanciamenti). Richiede dati tick reali. Senza tick reali è solo una stima.
- **DOM** = profondità libro ordini (bid/ask in tempo reale). Richiede feed DOM live; spesso non disponibile/stabile su tutti gli asset retail.
- **Heatmap** = visuale storica del DOM/liquidità. Richiede storico DOM affidabile.
- **Stato attuale progetto**: esistono calcoli/concetti POC/VAH/VAL e proxy volume, ma **non** una fonte reale tick/DOM/heatmap integrata e verificata. Quindi P2-2/P2-6 restano in attesa dati: nessuna decisione reale deve dipendere da “footprint/DOM confermato”.
