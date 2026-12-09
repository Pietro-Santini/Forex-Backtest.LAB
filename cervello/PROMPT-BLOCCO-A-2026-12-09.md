# PROMPT PRECISO — Blocco A (bot, analisi, strategie, strumenti)

Scritto il 9 dicembre 2026, su richiesta del proprietario («passami il prompt preciso»).
Da incollare all'inizio di una sessione nuova, o da dare a un agente della squadra.
La scaletta completa sta in `cervello/SCALETTA-MAIN-2026-12-09.md`.

---

## PROMPT DA INCOLLARE

```
Lavoriamo sul BLOCCO A della scaletta: cervello/SCALETTA-MAIN-2026-12-09.md.
Leggi prima cervello/LEGGIMI.md, cervello/REGOLE.md e quel file. Poi parti.

CONTESTO, NON NEGOZIABILE
- Win rate attuale 39,1%, profit factor 0,64. Obiettivo: WR >= 50% (meglio 60-70%),
  R/R 1:2-1:5, PF sopra 1,3.
- Due schemi di conto. LIBERO: nessun limite del fornitore, rischio fino all'1%.
  CHALLENGE/PROP (FTMO e Upcomers, stessi numeri): perdita totale max 10%, perdita
  giornaliera max 5%, obiettivo 5-10%, rischio 0,5% per operazione, tetto di
  operazioni al giorno, R/R minimo 1:2, niente swing.
- Conto FTMO collegato: 1515430247. Sforare il 5% giornaliero CHIUDE il conto.
  Nessuna apertura automatica sul prop finche' i numeri di A non migliorano.
- La migrazione e' l'ULTIMO blocco. Non si tocca ora.

ORDINE DI LAVORO
A1 (+ difetto D.1) -> A15, A2, A18 -> A4, A12 -> A5, A9, A10 -> A3, A17 (+ F)
-> A7, A8 -> A13, A14, A16 -> B. Il blocco C (ricontrollo del «fatto») va in parallelo.

PRIMO PASSO, UNO SOLO: A1, la tabella forense degli esiti.
Ogni operazione chiusa diventa una riga con: asset, timeframe, direzione, strategia,
ora di apertura e chiusura (UTC e sessione), entrata, SL iniziale, TP iniziale,
distanza entry-SL e entry-TP in pip E in ATR, motivo di chiusura (TP, SL, stop-profit,
BE, chiusura anticipata per invalidazione, manuale, esito sconosciuto), R realizzato,
MFE, MAE, durata, sessione (Asia/Londra/New York/overlap), notizie nella finestra,
profilo di rischio attivo, conto.
Deve rispondere a quattro domande: (1) dove si perdono i soldi, per asset, timeframe,
strategia, sessione e motivo di chiusura; (2) quali operazioni avevano entrata, TP e SL
a pochi pip di distanza; (3) quali uscite erano sbagliate nelle due direzioni (chiuse in
perdita dopo essere andate a favore, e chiuse troppo presto); (4) su quale campione
escono davvero WR 39,1% e PF 0,64, dato che il report dell'8 dicembre dava 36,36% su
154 chiusi e PF 0,663.
Prima va chiuso il difetto che la blocca: la tempesta «ESITO SCONOSCIUTO» nel ponte (551 eventi su 45 ticket nel log del 3 dicembre, non 551 righe di tabella).
Il ponte deve distinguere «posizione non trovata» dal vero esito sconosciuto e filtrare
per conto/login.

REGOLE DI METODO, VALIDE SEMPRE
- Ogni percentuale va con il suo campione (N) accanto. Una percentuale senza N non vale.
- Niente regola nel live senza misura fuori campione, N >= 100.
- Prima di toccare tempo, orari, candele o mercato aperto/chiuso: leggere le REGOLE SUL
  TEMPO E SUI DATI DEL GRAFICO in fondo a cervello/REGOLE.md, e misurare la sorgente
  (curl "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=5", guardare
  utc_offset_seconds_applied). Mai dichiarare una causa senza averla misurata. Mai
  mostrare candele false.
- Dove il dato non esiste (volume reale sul Forex, tick a buchi) non si decide con quello:
  si misura la copertura prima.
- Dopo ogni modifica ad app.html: node laboratorio/strumenti/sintassi_app.mjs.
- FBL_VERSIONE in app.html e CACHE_NAME in sw.js si muovono SEMPRE insieme.
- bash laboratorio/collauda.sh verde prima di proporre o pubblicare. Un collaudo alla
  volta: c'e' un lucchetto. Si legge laboratorio/risultati/ultimo.md, non il riassunto
  di chi l'ha lanciato.
- Ogni difetto corretto ha il suo banco in laboratorio/.
- «Fatto» si scrive solo con un commit, un banco verde o una misura. Mai perche'
  qualcuno l'ha riferito.
- Nessun motore apre posizioni fuori dalla porta unica del ponte (/order/market,
  /order/market/batch, /order/pending). La guardia dell'apritore unico e' una LISTA DI
  RIFIUTO: non girarla in lista di permesso.
- Si archivia, non si cancella. Nessuna cancellazione senza approvazione voce per voce.
- Al termine: aggiornare cervello/ (diario, lista main, lezioni, bug).

CHI FA COSA
- Claude Code: decisioni, criteri, correzioni chirurgiche, memoria, verifica finale,
  commit e push.
- OpenCode: collaudi, misure, esplorazione, lavori lunghi, attacco al lavoro appena fatto.
- Il terzo (FreeLLMAPI): SOLO lavoro di lingua (leggere, riassumere, estrarre concetti,
  riscrivere, classificare una voce alla volta). MAI contare, sommare o filtrare.
- Nessuno resta fermo ad aspettare: chi scrive a qualcuno mette la sentinella nello
  stesso turno.

Comincia da A1. Quando la tabella esiste, portami i quattro risultati con il campione,
e NON proporre modifiche al bot prima di avermeli mostrati.
```

---

## PERCHE' IL PROMPT E' SCRITTO COSI'

- **Comincia da una misura, non da una modifica.** Con WR 39,1% e PF 0,64 non si sa ancora
  *dove* si perde: ogni modifica fatta prima della tabella A1 e' una congettura, e una
  congettura su un conto con il 5% giornaliero costa il conto.
- **Vieta la percentuale senza campione.** E' il modo in cui un sistema si convince di
  funzionare: una media alta che nasconde un asset in perdita.
- **Chiude il difetto prima della misura.** La tempesta va comunque chiusa
  nella tabella: misurare su un campione bucato da' un numero preciso e sbagliato.
- **Dice chi non deve contare.** Il terzo, misurato, ha risposto 241 righe invece di 545 e
  13 file invece di 4 con la stessa sicurezza della risposta giusta. Il conteggio va a Python.
- **Mette la migrazione fuori dalla porta.** E' la cosa che il proprietario ha spostato in
  fondo il 9 dicembre, e il prompt lo ripete perche' e' la tentazione piu' facile.
