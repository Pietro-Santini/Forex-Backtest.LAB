# CRUSCOTTO H24 — cosa gira davvero adesso

**Letto dall'API delle automazioni e dai processi**, il 30 novembre 2026 alle **07:59 UTC**
(08:59 ora di Roma). Non è memoria: è la fotografia del sistema in questo istante.

---

## 1. Automazioni (lette da `automation.list`)

| ID | Nome | Ogni | Tipo | Stato | Giri | Ultimo esito | Cosa esegue |
|---|---|---|---|---|---|---|---|
| `aut_22b434a40001dq7ibkCPB8Zvo3` | Osserva ogni trade demo | **1 min** | shell | attiva | 56 | ok | `osserva_trade_live.py` |
| `aut_22a116cb600187d6gIFf8GwuSR` | Analisi continua Forex LAB | 5 min | shell | attiva | 78 | ok | `risultati/continuo1_analisi.py` |
| `aut_22a7bfb1e001Nwx3pCecJ0egov` | Aggiorna analisi live | 5 min | shell | attiva | 54 | ok | `aggiorna_analisi_live.py` |
| `aut_22a7bfb22001lMVo0Ag5edqqyW` | Stato live demo | 10 min | shell | attiva | 27 | ok | `stato_live_silent.py` |
| `aut_22b82f023001Wzx7x2R7f1wQ81` | Controllo H24 posizioni | **1 min** | shell | attiva | nuova | — | `controllo_posizioni_live.py` con `FBL_CHIUSURA_AUTOMATICA=1` |
| `aut_22b82f020001Cc66Nws11V4A3I` | ML post-trade reale | 10 min | shell | attiva | nuova | — | `ml_post_trade.py` |
| `aut_22a9186c0002S0Ej4bIhLkbu55` | Agente ML post-trade (vecchia) | 10 min | code | **messa in pausa** | 0 | **failed** | sostituita dalla nuova automazione shell |
| `aut_22985088f00183MeOg6udZC7YB` | Supervisore live ICT | 5 min | prompt | in pausa | 49 | — | scriveva in chat: tenuto spento |
| `aut_229b415ac001N4a19QBV54jHSi` | Supervisore tab app duplicate | 10 min | prompt | in pausa | 19 | — | scriveva in chat: tenuto spento |

**Aggiornato il 30/11 alle 08:12Z**: **6 attive**, **3 in pausa** (di cui la vecchia ML rotta).

> ⚠️ **Difetto misurato**: `aut_22a9186c0002S0Ej4bIhLkbu55` ha `runCount: 0` e
> `lastOutcome: failed`. L'apprendimento ML **non sta girando**, anche se risultava "attivo".
> Scheda **F1.7** da aprire: sostituirlo con uno script Python silenzioso, con selftest,
> invece del blocco di codice dell'agente.

---

## 2. Processi Python in esecuzione (letti da `Win32_Process`)

| PID | Script | Avviato | Ruolo |
|---|---|---|---|
| 10964 | `monitor_live_opportunita.py` | 30/11 07:35 | produce `OPPORTUNITA_LIVE.*` |
| 32936 | `esecutore_demo_loop.py` | 30/11 07:58 | esecutore demo, ciclo 30 s, regola §12 attiva |

**Non in esecuzione**: `apertura_live_loop.py` (scheda F1.1, in attesa del proprietario),
`controllo_posizioni_live.py` (non ancora scritto, scheda F1.4).

---

## 3. Cosa scrive ogni pezzo (e dove leggerlo)

| Pezzo | Scrive | Frequenza reale |
|---|---|---|
| monitor | `OPPORTUNITA_LIVE.json/.md`, `SIGNALI_SALE_LIVE.json` | ~30 s |
| esecutore | `REGISTRO_TRADE_LIVE.*`, `DRY_RUN_REPORT.md`, log | 30 s |
| osservatore | `osserva_trade_eventi.json/.md`, `osserva_trade_stato.json` | 1 min |
| analisi continua | `continuo1_DASHBOARD.md`, `continuo1_stato.json` | 5 min |
| aggiorna analisi | `ANALISI_ANALISTI_LIVE.md`, `VALIDAZIONI_LIVE_SALE.md` | 5 min |
| stato demo | `STATO_LIVE_SILENT.json/.md` | 10 min |
| ML | `ML_POST_TRADE.md` | 10 min (riattivato) |
| controllo posizioni | `controllo_posizioni_eventi.json/.md`, `controllo_posizioni_stato.json` | 1 min |

---

## 4. Regole di igiene del cruscotto

1. Questo file si **rigenera**, non si ricorda: ogni volta si rilegge `automation.list` e
   l'elenco dei processi.
2. Un'automazione `failed` va scritta qui come rotta, anche se lo stato dice "attiva".
3. Un processo avviato a mano **non è** un'automazione: se il PC si riavvia sparisce. Le cose
   che devono durare vanno messe in automazione o in un servizio.
4. Nessuna automazione nuova senza: script con selftest, comando esatto, frequenza dichiarata,
   file scritti dichiarati. Mai prompt che scrivono in chat.

---

## 5. Coda delle automazioni da creare (proposta, non attiva)

| Proposta | Frequenza | Cosa farebbe | Dipende da |
|---|---|---|---|
| Controllo posizioni H24 | 1 min | stato struttura, invalidazione, proposta BE/stop-profit | F1.4 |
| Apprendimento ML (Python) | 10 min | rigenera `ML_POST_TRADE.md` e i file condivisi | F4.1, F4.6 |
| Disegni live | 5 min | aggiorna gli oggetti da disegnare (senza toccare l'app) | F2.x |
| Deriva backtest/live | 30 min | confronto numeri per strategia | F4.4 |

Nessuna di queste viene creata oggi: prima si scrive lo script, poi l'automazione.
