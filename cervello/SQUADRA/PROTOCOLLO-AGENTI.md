# PROTOCOLLO DEGLI AGENTI — come si lavora in squadra

**Versione:** 1.0 del 30 novembre 2026. **Vale per ogni sub-agente e per l'agente regista.**

---

## 1. Chi fa cosa

| Ruolo | Cosa fa | Cosa non fa |
|---|---|---|
| **regista** | tiene il piano, assegna le schede, aggiorna `STATO-LAVORI.json`, parla col proprietario | non scrive `app.html` mentre un altro agente lo fa |
| **agente app** | `app.html`, `sw.js`, `installer.iss`, banchi `laboratorio/app/` | non tocca ponte, esecutore, memoria |
| **agente bot** | `laboratorio/ricerca_strategie/*.py`, esecutore, loop, osservatore | non tocca app, ponte, memoria |
| **agente ponte** | `installer_build/build/bridge.py` e `laboratorio/ponte/` — **solo con autorizzazione del proprietario** | non tocca app, esecutore |
| **agente ricerca** | studi, backtest, report in `risultati/` | non pubblica, non tocca app |
| **agente memoria** | `cervello/`, `PROGETTO.md`, `DIARIO.md`, file condivisi | non tocca codice |
| **collaudatore** | lancia `laboratorio/collauda.sh` e riporta solo esito e fallimenti | non modifica file durante il run |

---

## 2. Regole di convivenza (per non pestarsi i piedi)

1. **Un file, un padrone.** La mappa è in `PIANO-STRUTTURALE.md` §3. Se ti serve un file di un
   altro, **scrivi una richiesta** in `REGISTRO-CONFRONTI.md` e aspetta.
2. **Prendi la scheda prima di iniziare.** In `STATO-LAVORI.json` cambia `stato` da `da_fare`
   a `in_corso` e scrivi `agente` e `iniziato_utc`. Se è già `in_corso` da un altro, non toccarla.
3. **Una scheda per volta per agente.** Niente lavoro a metà su due fronti.
4. **Chi finisce scrive**: `stato` a `fatto`, `esito` con numeri, `file_toccati`, `test`,
   `prossimo_passo`. Senza numeri la scheda non è finita.
5. **Chi si blocca scrive** `stato: bloccato` e il **motivo esatto** in `blocco`. Il regista
   decide se chiedere al proprietario.
6. **Mai due agenti su `app.html` insieme.** Se serve, si fa una coda dichiarata nel registro.
7. **Niente commit o push** senza ordine del regista. Il regista pubblica solo con collaudo
   verde e verifica del run GitHub.

---

## 3. Formato obbligatorio del report di un agente

```text
SCHEDA: <ID della scheda>
ESITO: fatto | bloccato | parziale
MISURA PRIMA: <numero letto, non dedotto>
MISURA DOPO: <numero misurato dopo la modifica>
TEST: <comando esatto> -> <passati/falliti>
FILE TOCCATI: <elenco, uno per riga>
ORDINI INVIATI: 0 | <numero con motivo>
RISCHI: <cosa potrebbe rompersi>
PROSSIMO PASSO: <una riga>
```

Un report senza "MISURA PRIMA" e "MISURA DOPO" viene rifiutato.

---

## 4. Come si confrontano gli agenti

- Il confronto **non** avviene in chat: avviene in `REGISTRO-CONFRONTI.md`.
- Ogni voce è numerata (`C-001`, `C-002`, ...) e ha: data, autore, domanda o proposta,
  numeri a supporto, risposta, decisione.
- Una decisione presa senza una voce nel registro **non esiste**: va riscritta.
- Se due agenti hanno misure diverse sullo stesso fenomeno, vince la misura **ripetibile**
  (comando scritto, stessa fonte, stesso istante dichiarato).

---

## 5. Sicurezza

- Prima di qualunque operazione su ordini: conto **demo** verificato (`reale=false`,
  `trade_mode=0`). Se non è demo, ci si ferma e si scrive `bloccato`.
- Nessun agente chiude posizioni. Le chiusure le ordina il proprietario.
- Nessuna chiave API in file, commit o messaggi.
- Nessun identificativo di modello in commit, codice o pagine.
- Operazioni distruttive (`git reset --hard`, `push --force`, `rm -rf`): solo con
  autorizzazione esplicita del proprietario.

---

## 6. Porte di qualità (identiche per tutti)

| Controllo | Comando | Soglia |
|---|---|---|
| Sintassi app | `node laboratorio/strumenti/sintassi_app.mjs` | 0 errori |
| Collaudo completo | `bash laboratorio/collauda.sh` | `Falliti: 0` |
| Collaudo GitHub | `gh run list --workflow=collaudo.yml --branch main -L 1` | `success` |
| Versione | `CACHE_NAME` su `origin/main` | uguale a `FBL_VERSIONE` |
| Specchio Desktop | copia di `app.html` | identica al repo |

---

## 7. Cosa fare se il proprietario cambia idea

Il proprietario ha l'ultima parola, sempre. Una sua nuova regola:
1. si scrive in `cervello/REGOLE.md` con la data e la sua frase originale;
2. si riporta in `PROGETTO.md` §8.0;
3. si aggiunge o si modifica la scheda in `SCHEDE-LAVORO.md`;
4. si aggiorna `STATO-LAVORI.json`.

Se la nuova regola contraddice una scheda in corso, la scheda va in `bloccato` e si riparte
dalla regola.
