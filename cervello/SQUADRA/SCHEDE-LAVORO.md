# SCHEDE DI LAVORO — una riga per attività

> **Aggiornamento 8 dicembre 2026 ? ATTENZIONE.** Queste schede F0-F6 sono lo **storico**
> del 30 novembre. La board attiva della collaborazione OpenCode + Claude Code e'
> `BOARD.json` (letta con `strumenti/squadra.py bacheca`, tabella in `BACHECA.md`).
> Regole in `REGOLE.md`.

**Aggiornato:** 30 novembre 2026. **Fonte di verità:** `STATO-LAVORI.json`.
**Legenda stato:** `da_fare` · `in_corso` · `fatto` · `bloccato` · `rinviato`
**Legenda agente:** `regista` · `app` · `bot` · `ponte` · `ricerca` · `memoria` · `collaudo`

> Regola: una scheda si prende cambiando lo stato in `STATO-LAVORI.json` **prima** di iniziare.
> Una scheda non si chiude senza "misura prima" e "misura dopo".

---

## FASE 0 — Fondamenta della squadra

| ID | Attività | Agente | File | Test / prova | Porta |
|---|---|---|---|---|---|
| F0.1 | Piano strutturale | memoria | `cervello/SQUADRA/PIANO-STRUTTURALE.md` | letto dal proprietario | approvazione |
| F0.2 | Schede di lavoro | memoria | `cervello/SQUADRA/SCHEDE-LAVORO.md` | ogni attività del piano ha una riga | copertura 100% |
| F0.3 | Stato macchina-leggibile | memoria | `cervello/SQUADRA/STATO-LAVORI.json` | `python -c "import json;json.load(open(...))"` | JSON valido |
| F0.4 | Protocollo agenti | memoria | `cervello/SQUADRA/PROTOCOLLO-AGENTI.md` | mappa file completa | letto dal regista |
| F0.5 | Registro confronti | regista | `cervello/SQUADRA/REGISTRO-CONFRONTI.md` | prima voce C-001 | presente |
| F0.6 | Cruscotto H24 | bot | `cervello/SQUADRA/CRUSCOTTO-H24.md` | automazioni lette dall'API, non ricordate | elenco reale |
| F0.7 | Puntatore in `PROGETTO.md` §9 | memoria | `PROGETTO.md` | riga che rimanda a `SQUADRA/` | presente |

---

## FASE 1 — Macchina H24 accesa e sorvegliata

| ID | Attività | Agente | File | Test / prova | Porta |
|---|---|---|---|---|---|
| F1.1 | Avviare `apertura_live_loop.py` sulla coda `val_live_stato.json` | bot | `apertura_live_loop.py` | log primo ciclo, 0 chiusure | 1 ciclo pulito |
| F1.2 | Verificare esecutore con regola §12 | bot | `esecutore_demo_loop.py` | `una_posizione_test.py` | 18/18 |
| F1.3 | Osservatore per ticket ogni minuto | bot | `osserva_trade_live.py` | seconda corsa 0 eventi | idempotente |
| F1.4 | Controllo H24 posizioni aperte (misura e proposta) | bot | nuovo `controllo_posizioni_live.py` | evento per posizione con stato struttura | 0 proposte senza motivo |
| F1.5 | Cruscotto H24 reale | regista | `CRUSCOTTO-H24.md` | confronto API | 100% automazioni elencate |
| F1.6 | Allineare §8 del file madre alle aperture vere | memoria | `PROGETTO.md` | numeri da `/positions` | nessun numero vecchio |
| F1.7 | Sostituire l'automazione ML rotta con script Python silenzioso | bot | nuovo `ml_post_trade.py` | selftest + file rigenerato | `runCount > 0`, timestamp nuovo |

---

## FASE 2 — Analista automatico sul grafico (v2.2.145)

| ID | Attività | Agente | File | Test / prova | Porta |
|---|---|---|---|---|---|
| F2.1 | Tunnel di liquidità / trendline | app | `app.html` | banco su candele fisse | punti attesi = punti disegnati |
| F2.2 | BOS / CHoCH | app | `app.html` | banco serie sintetica | 1 BOS atteso, 0 falsi |
| F2.3 | FVG | app | `app.html` | banco 3 candele | area e mitigazione corrette |
| F2.4 | Order Block | app | `app.html` | banco caso costruito | zona = ultima opposta prima dell'impulso |
| F2.5 | Zone chiave e linee | app | `app.html` | banco geometrico | rettangoli e livelli coerenti |
| F2.6 | Disegno automatico + mostra/nascondi | app | `app.html` | banco pannello | toggle e geometria salvata |
| F2.7 | "Perché è disegnato" | app | `app.html` | banco motivi | 0 oggetti senza motivo |
| F2.8 | Pubblicazione 2.2.145 | regista | `app.html`, `sw.js`, `installer.iss` | collaudo + GitHub | `Falliti: 0`, run verde |

---

## FASE 3 — Gestione posizioni in tempo reale (v2.2.146)

| ID | Attività | Agente | File | Test / prova | Porta |
|---|---|---|---|---|---|
| F3.1 | BE automatico per strategia + journal | app | `app.html` | banco caso due posizioni Pullback | entrambe spostate, journal scritto |
| F3.2 | Scaletta TP1/TP2/TP3 con gestione stop | app | `app.html` | banco scaletta | dopo TP1 stop a BE |
| F3.3 | Chiusura anticipata su invalidazione | app + bot | `app.html`, `controllo_posizioni_live.py` | banco invalidazione | proposta, non ordine |
| F3.4 | Trailing dichiarato per strategia | app | `app.html` | banco trailing | non allarga mai lo stop |
| F3.5 | Journal unico delle modifiche | app | `app.html` | banco journal | una riga per modifica |
| F3.6 | Pubblicazione 2.2.146 | regista | versione | collaudo + GitHub | verde |

---

## FASE 4 — Apprendimento e notizie (v2.2.147)

| ID | Attività | Agente | File | Test / prova | Porta |
|---|---|---|---|---|---|
| F4.1 | Dataset unico dei trade | bot | `osserva_trade_eventi.json` + esiti | campi dichiarati | 1 record per trade |
| F4.2 | Apprendimento per sessione/strategia/indicatore | ricerca | `ML_POST_TRADE.md` | numeri ripetibili | fonti citate |
| F4.3 | Suggerimenti TP/SL/BE in shadow | ricerca | report dedicato | confronto regola attuale vs suggerita | nessun numero inventato |
| F4.4 | Deriva backtest vs live | ricerca | `ANALISI-RENDIMENTI-COMPLETA.md` | scostamento misurato | per strategia |
| F4.5 | Notizie come filtro live | app + ponte | `app.html`, `/news` | feed fermo → «dato non disponibile» | nessun filtro inventato |
| F4.6 | Rigenerare file condivisi | bot | `ESITI_TRADE_CONDIVISI.*` | timestamp aggiornato | automatico |

---

## FASE 5 — Residui del 24 novembre (una voce per release)

| ID | Attività | Agente | File | Test / prova | Porta |
|---|---|---|---|---|---|
| F5.1 | 8.5.13 split grafico sessione+asset con migrazione | app | `app.html` | banco split | dati vecchi leggibili |
| F5.2 | 8.5.14 template finestre | app | `app.html` | banco finestre | verde |
| F5.3 | 8.5.15 copia impostazioni conto→conto | app | `app.html` | banco copia | nessuna sovrascrittura a sorpresa |
| F5.4 | 8.5.18 aggiornamento APK guidato | app | `app.html` | prova descritta | nessun avvio automatico |
| F5.5 | 8.1.4 Journal in replay | app | `app.html` | banco | una sola riga, Journal globale |
| F5.6 | 8.6.19 campionatore memoria 60 s / 240 righe | app | `app.html` | banco campionatore | verde |
| F5.7 | 8.6.20 pulizia book al cambio asset | app | `app.html` | banco pulizia | verde |
| F5.8 | 8.6.23 conteggio byte | app | `app.html` | banco conteggio | verde |
| F5.9 | Parità BOS Pullback (verità = app) | ricerca | `sperimentazione_pullback/` | confronto uscite e macchina stati | scostamento = 0 sul campione |
| F5.10 | `asset-library.html` errore | app | `asset-library.html` | banco | verde, app intatta |
| F5.11 | `POST /order/break-even` senza ticket | ponte | `bridge.py:5060` | pytest | **serve autorizzazione** |

---

## FASE 6 — Verdetto di robustezza

| ID | Attività | Agente | File | Porta |
|---|---|---|---|---|
| F6.1 | Contare 30 trade demo chiusi per strategia | ricerca | `val_live_stato.json` | conteggio attribuito |
| F6.2 | Expectancy netta e win rate vs loss rate | ricerca | report | numeri per strategia |
| F6.3 | Promuovere / osservare / scartare | regista + proprietario | `PROGETTO.md` | decisione scritta |
| F6.4 | Aggiornare analisi con numeri live | ricerca | `ANALISI-RENDIMENTI-COMPLETA.md` | live distinto dal backtest |
