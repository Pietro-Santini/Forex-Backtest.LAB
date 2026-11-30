# PIANO STRUTTURALE — squadra H24 Forex Backtest LAB

**Scritto:** 30 novembre 2026. **Autore:** OpenCode su richiesta del proprietario.
**Stato:** piano approvabile, nessun lavoro eseguito da questo file.
**Regola di lettura:** questo file è il **piano**; lo stato vero sta in `STATO-LAVORI.json`
e `SCHEDE-LAVORO.md`. Se i tre non concordano, vince `STATO-LAVORI.json` (è l'unico che gli
agenti scrivono a ogni passo).

---

## 0. Perché esiste questo piano

Il proprietario ha chiesto:

1. riordinare in un unico punto **cosa è stato fatto, cosa è stato aggiunto, cosa stiamo facendo**;
2. mettere in fila i **residui del 24 novembre** rimasti sospesi;
3. costruire una **macchina H24** (esecutore, osservatore, analisi, disegni, machine learning)
   che si perfezioni a ogni situazione, sessione, strategia e indicatore;
4. un **analista automatico** che disegni da solo tunnel di liquidità/trend, BOS, CHoCH, FVG,
   Order Block, rettangoli, linee e zone chiave;
5. una squadra di **sub-agenti coordinati** che si confrontano e raggiungono obiettivi misurati.

Questo piano traduce quei cinque punti in **fasi con porte di uscita**, così nessuna fase
si dichiara finita per impressione.

---

## 1. Vincoli non negoziabili (valgono per ogni agente, ogni fase)

| # | Vincolo | Dove è scritto |
|---|---|---|
| V1 | Solo **conto demo**. Mai conto reale, mai prelievi, senza approvazione scritta del proprietario. | `cervello/REGOLE.md` §§11-13 |
| V2 | Nessun agente **chiude** una posizione senza ordine esplicito del proprietario. | `cervello/REGOLE.md` §12 |
| V3 | Una sola posizione per **strategia + asset**; multiple solo con **scaletta TP dichiarata** (≥2 target). | `cervello/REGOLE.md` §12 |
| V4 | Massima libertà di sperimentazione **sul demo**, ma ogni prova va **misurata e scritta**. | `cervello/REGOLE.md` §13 |
| V5 | L'app installata si aggiorna **solo col pulsante del proprietario**. Vietato `POST /aggiorna-app`, download di `app.html`/`sw.js`, avvio installer o riavvio ponte. | `AGENTS.md`, `cervello/REGOLE.md` |
| V6 | Un **file per agente**: nessun agente scrive file di un altro. Il punto di scambio è `STATO-LAVORI.json` + `REGISTRO-CONFRONTI.md`. | `PROTOCOLLO-AGENTI.md` |
| V7 | Ogni correzione ha un **test di comportamento** (rosso prima, verde dopo), non un test che legge il sorgente. | `AGENTS.md`, `cervello/METODO.md` |
| V8 | Prima di dichiarare una strategia robusta: **30 trade demo chiusi**, una strategia alla volta, expectancy netta > 0, win rate > loss rate. | `val_live_protocollo.md` |
| V9 | Conta il collaudo di **GitHub**, non solo quello locale. | `AGENTS.md`, `cervello/PASSAGGIO-OPENCODE.md` |
| V10 | "La realtà mostra la verità": nessuna causa dichiarata senza misura; nessun numero inventato; se manca un dato si scrive **«dato non disponibile» + motivo**. | `cervello/REGOLE.md` |

---

## 2. Fasi e porte di uscita

Ogni fase ha una **porta**: non si passa alla successiva se la porta non è verde e scritta
in `STATO-LAVORI.json`. Una fase può essere in corso in parallelo a un'altra **solo** se non
toccano gli stessi file (vedi `PROTOCOLLO-AGENTI.md`, mappa dei file).

### FASE 0 — Fondamenta della squadra (oggi, nessun rischio)

| ID | Lavoro | File | Porta di uscita |
|---|---|---|---|
| F0.1 | Piano strutturale | `cervello/SQUADRA/PIANO-STRUTTURALE.md` | questo file, letto e approvato |
| F0.2 | Schede di lavoro | `cervello/SQUADRA/SCHEDE-LAVORO.md` | una scheda per ogni attività del piano |
| F0.3 | Stato macchina-leggibile | `cervello/SQUADRA/STATO-LAVORI.json` | valido JSON, un record per scheda |
| F0.4 | Protocollo agenti | `cervello/SQUADRA/PROTOCOLLO-AGENTI.md` | mappa dei file + claim + formato report |
| F0.5 | Registro confronti | `cervello/SQUADRA/REGISTRO-CONFRONTI.md` | prima voce scritta |
| F0.6 | Cruscotto H24 | `cervello/SQUADRA/CRUSCOTTO-H24.md` | elenco automazioni reali (lette, non ricordate) |
| F0.7 | Puntatore in `PROGETTO.md` §9 | `PROGETTO.md` | una riga che rimanda a questa cartella |

**Porta FASE 0:** i sei file esistono, `STATO-LAVORI.json` è JSON valido, nessun ordine inviato.

---

### FASE 1 — Macchina H24 accesa e sorvegliata (solo demo, solo lettura)

Obiettivo: mentre si sviluppano disegni e ML, il **motore di trading demo** deve girare,
essere osservato e non fare danni.

| ID | Lavoro | File / fonte | Porta di uscita |
|---|---|---|---|
| F1.1 | Avviare `apertura_live_loop.py` sulla coda `val_live_stato.json` (prima `valid_bos_pullback`, metodo pb5A) | `laboratorio/ricerca_strategie/apertura_live_loop.py` | log con primo ciclo, 0 errori, nessuna chiusura |
| F1.2 | Verificare l'esecutore H24 con regola §12 | `esecutore_demo_loop.py` + `una_posizione_test.py` | 18/18, blocco motivato su doppia posizione |
| F1.3 | Osservatore per ticket ogni minuto | `osserva_trade_live.py`, automazione `aut_22b434a40001dq7ibkCPB8Zvo3` | 0 eventi duplicati alla seconda corsa |
| F1.4 | Controllo H24 delle posizioni aperte (invalidazione, BE, stop-profit) — **solo misura e proposta**, non esecuzione, finché non approvato | nuovo `controllo_posizioni_live.py` | evento per ogni posizione con stato struttura + proposta |
| F1.5 | Cruscotto H24 reale | `CRUSCOTTO-H24.md` | automazioni lette dal sistema, non dedotte |
| F1.6 | Allineamento `PROGETTO.md` §8 alle aperture effettive | `PROGETTO.md` | numeri letti da `/positions` |
| F1.7 | Sostituire l'automazione ML rotta (`runCount 0`, `failed`) con uno script Python silenzioso | nuovo `ml_post_trade.py` | `runCount > 0` e `ML_POST_TRADE.md` con timestamp nuovo |

**Porta FASE 1:** esecutore + loop + osservatore + controllo posizioni girano insieme per
**60 minuti senza errori**; `STATO_LAVORI.json` aggiornato; zero chiusure non ordinate.

---

### FASE 2 — Analista automatico sul grafico (v2.2.145)

Obiettivo: l'app disegna da sola ciò che un analista guarderebbe, con il **motivo** di ogni disegno.

| ID | Lavoro | Dettaglio | Porta di uscita |
|---|---|---|---|
| F2.1 | Tunnel di liquidità / trendline | massimi e minimi che contano, canale, pendenza, invalidazione | test che verifica i punti disegnati su candele fisse |
| F2.2 | BOS / CHoCH | rottura di struttura e cambio di carattere, con livello e barra | test su serie sintetica nota |
| F2.3 | FVG | gap a tre candele, zona e mitigazione | test: 1 FVG atteso, 0 falsi |
| F2.4 | Order Block | ultima candela opposta prima dell'impulso, con zona | test su caso costruito a mano |
| F2.5 | Zone chiave | rettangoli di rimbalzo/trapasso, linee orizzontali, precedente giorno/sessione | test geometrico |
| F2.6 | Disegno automatico + mostra/nascondi | già in 2.2.144 per decisioni; estendere ai nuovi oggetti | pannello con toggle, geometria salvata |
| F2.7 | Scheda "perché è disegnato" | ogni oggetto ha motivo e confidenza nel pannello | 0 oggetti senza motivo |

**Nota decisione 30/11 — sessioni globali:** le fasce (Sydney 22–07Z, Tokyo 00–09Z, Londra 08–17Z, New York 13–22Z, DST Europa/Rome) si scelgono **una sola volta nel Master/generale** e valgono per tutti gli indicatori; il campo per-indicatore «Sessioni ammesse» è **rimosso**. Dettaglio in `IMPOSTAZIONI-BOT-AUTOMATICO.md` §0.1.

**Porta FASE 2:** banco nuovo verde, banchi collegati verdi, `sintassi_app.mjs` 0 errori,
collaudo locale `Falliti: 0`, push su `main`, **GitHub verde**, `CACHE_NAME` verificato.

---

### FASE 3 — Gestione posizioni in tempo reale (v2.2.146)

| ID | Lavoro | Porta di uscita |
|---|---|---|
| F3.1 | BE automatico per strategia, con journal `MODIFICA_LIVELLI` | test su due posizioni Pullback (caso già pagato) |
| F3.2 | Stop-profit a scaletta TP1/TP2/TP3 con gestione stop | test: dopo TP1 lo stop va a BE, non chiude tutto |
| F3.3 | Chiusura anticipata in profitto su invalidazione | test: struttura rotta + profitto → proposta; **ordine solo con regola approvata** |
| F3.4 | Trailing opzionale dichiarato per strategia | test: trailing non allarga mai lo stop |
| F3.5 | Journal unico delle modifiche in tempo reale | una riga per ogni modifica con motivo numerico |

**Nota decisione 30/11 — analista che apre in demo:** confermati dal prezzo i punti analizzati (BOS/FVG/Order Block/zone), l'analista apre in **demo**, monitora, corregge e ripete il ciclo con i dati dell'esito. Limiti e interruttore `FBL_ANALISTA_APRE=1` in `IMPOSTAZIONI-BOT-AUTOMATICO.md` §0.2. Script `laboratorio/ricerca_strategie/analista_live_aperture.py`, 18 prove verdi, **non ancora collegato a un'automazione** (decide il regista dopo il collaudo).

**Porta FASE 3:** nessuna modifica di livelli senza journal; caso BE Pullback resta verde;
collaudo verde; pubblicazione con verifica GitHub.

---

### FASE 4 — Apprendimento e notizie (v2.2.147)

| ID | Lavoro | Porta di uscita |
|---|---|---|
| F4.1 | Dataset unico da `osserva_trade_eventi.json` + esiti + registro | un record per trade, campi dichiarati |
| F4.2 | Apprendimento per sessione / strategia / indicatore | report con numeri, non impressioni |
| F4.3 | Suggerimenti TP/SL/BE misurati (shadow, non applicati) | confronto "regola attuale vs suggerita" |
| F4.4 | Deriva backtest vs live | scostamento misurato per strategia |
| F4.5 | Notizie in tempo reale come filtro | finestra high impact dichiarata; se feed fermo → «dato non disponibile» |
| F4.6 | Aggiornamento continuo di `ESITI_TRADE_CONDIVISI.*` e `ML_POST_TRADE.md` | file rigenerati con timestamp |

**Porta FASE 4:** ogni suggerimento ha un numero e una fonte; nessun filtro notizie inventato.

---

### FASE 5 — Residui del 24 novembre (una voce alla volta, v2.2.148+)

Regola: **si pubblica una voce per volta**, con il suo banco, mai tutte insieme.

| ID | Voce | Stato iniziale | Porta di uscita |
|---|---|---|---|
| F5.1 | **8.5.13** split grafico per sessione+asset con migrazione | da fare nel repo pubblicato | banco split verde + dati vecchi leggibili |
| F5.2 | **8.5.14** template finestre | da fare | banco finestre verde |
| F5.3 | **8.5.15** copia impostazioni conto→conto | da fare | banco copia verde, nessun dato sovrascritto a sorpresa |
| F5.4 | **8.5.18** aggiornamento APK guidato | da fare | prova descritta, nessun avvio automatico |
| F5.5 | **8.1.4** Journal in replay (solo Journal globale) | da fare | banco: una sola riga, nel Journal globale |
| F5.6 | **8.6.19** campionatore memoria 60 s / 240 righe | manca | banco campionatore verde |
| F5.7 | **8.6.20** pulizia book al cambio asset | da fare | banco pulizia verde |
| F5.8 | **8.6.23** conteggio byte | da fare | banco conteggio verde |
| F5.9 | Parità BOS Pullback (verità = app) | aperta | ricerca allineata a `modoSeconda`/`stopPullback`/uscite/macchina a stati |
| F5.10 | `asset-library.html` errore (autorizzato) | aperto | banco verde, nessun effetto su app |
| F5.11 | `POST /order/break-even` rotto in `installer_build/build/bridge.py:5060` | **serve autorizzazione esplicita** | chiede ticket, pytest verde; nessun deploy senza ordine |

**Porta FASE 5:** per ogni voce: banco dedicato, collaudo `Falliti: 0`, push, GitHub verde,
`CACHE_NAME` verificato, specchio Desktop allineato.

---

### FASE 6 — Verdetto di robustezza

| ID | Lavoro |
|---|---|
| F6.1 | Contare i 30 trade demo chiusi per strategia (protocollo `val_live_protocollo.md`) |
| F6.2 | Expectancy netta e win rate vs loss rate per strategia |
| F6.3 | Decisione scritta: promuovere, tenere in osservazione o scartare |
| F6.4 | Aggiornare `ANALISI-RENDIMENTI-COMPLETA.md` con i numeri live, non solo backtest |

**Porta FASE 6:** nessuna strategia dichiarata robusta senza i 30 trade attribuiti.

---

## 3. Mappa dei file (chi scrive cosa)

| Area | File | Proprietario | Gli altri |
|---|---|---|---|
| Piano e stato squadra | `cervello/SQUADRA/*` | regista | leggono; scrivono solo `REGISTRO-CONFRONTI.md` in coda |
| App | `app.html`, `sw.js`, `installer_build/installer.iss` | un solo agente "app" alla volta | vietato |
| Ponte | `installer_build/build/bridge.py` | agente ponte, con autorizzazione | vietato |
| Esecutore e ricerca | `laboratorio/ricerca_strategie/*.py` | agente bot | vietato |
| Banchi | `laboratorio/app/*.test.mjs`, `laboratorio/ponte/*.py` | chi tocca il codice | aggiunge solo il proprio test |
| Memoria | `cervello/REGOLE.md`, `cervello/DIARIO.md`, `PROGETTO.md` | regista | leggono |
| Risultati | `laboratorio/ricerca_strategie/risultati/*` | lo script che li genera | nessuno a mano |

---

## 4. Ordine di esecuzione consigliato

1. **FASE 0** (mezz'ora): i file di squadra. Nessun rischio, sblocca tutto il resto.
2. **FASE 1** (oggi): H24 acceso e sorvegliato — il mercato intanto lavora.
3. **FASE 2** (prima release nuova): l'analista sul grafico. È la cosa più visibile e più richiesta.
4. **FASE 3**: gestione delle posizioni in tempo reale, con la massima prudenza sui livelli.
5. **FASE 4**: apprendimento e notizie, in parallelo alla raccolta dati delle fasi precedenti.
6. **FASE 5**: residui del 24 novembre, uno per release.
7. **FASE 6**: verdetto, quando i trade ci sono davvero.

---

## 5. Cosa NON fa questo piano

- Non promette profitti: promette **misure**.
- Non apre il conto reale.
- Non sostituisce il pulsante di aggiornamento del proprietario.
- Non dichiara finita una fase senza porta verde e senza riga in `STATO-LAVORI.json`.
