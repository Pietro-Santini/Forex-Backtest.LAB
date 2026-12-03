# Banco di prova condiviso — ricerca strategie

## PRIMA DI TUTTO (aggiunta del 4 dicembre 2026): il lavoro VIVO sta da un'altra parte

Questa cartella è il banco comune su **candele storiche** (nessun ordine, nessun conto). Ma il ciclo
che gira H24 sul conto demo sta negli script di **questa stessa cartella** (`*_loop.py`,
`monitor_live_opportunita.py`, `esecutore_demo_live.py`, `analista_ict.py`,
`controllo_posizioni_live.py`, `ml_post_trade.py`, `custode_processi.py` …), legge e scrive in
`risultati/`, e parla col ponte su `http://127.0.0.1:8000` (ordini), `:8001` (feed/candele),
`:8002` (worker ordini).

Se devi lavorare sul ciclo vivo, leggi **prima** `cervello/PROMPT-PER-OPEN-CODE-4-DICEMBRE.md`:
ha lo stato misurato, i difetti aperti con file:riga e le regole (nessun `collauda.sh`, test
comportamentali rosso-prima, nessun commit). Le misure più recenti sui dati vivi sono in
`cervello/DIARIO.md` (voce del 4 dicembre) e in `risultati/REGISTRO_TRADE_LIVE.json`,
`risultati/ML_POST_TRADE.json`, `risultati/ANALISI_ICT_LIVE.json`.

Regola assoluta di questo banco: **zero ordini reali**, conto demo soltanto, e mai chiudere o aprire
una posizione senza ordine esplicito del proprietario.

Questa cartella è il banco comune usato dagli agenti che cercano strategie sul XAU/USD.
Tutto gira **solo su candele storiche**: nessun ordine, nessun conto, nessun ponte MT5.
Non serve pandas né matplotlib: c'è solo numpy 2.5.3. Per i grafici scrivere SVG a mano
oppure esportare JSON per il frontend.

## Cosa c'è dentro

| percorso | cosa fa |
|---|---|
| `dati/costrisci_dati.py` | rigenera i 5 timeframe dall'M1 vero (sorgente in sola lettura) |
| `dati/candele_M1.npz` … `candele_H1.npz` | candele pronte: `t`, `o`, `h`, `l`, `c`, `i0`, `i1` |
| `dati/MANIFESTO.json` | conteggi, date, convenzione UTC, buchi, offset del ponte |
| `motore_comune_backtest.py` | motore di backtest riutilizzabile |
| `selftest.py` | strategia SMA + prove del futuro, del passato e dei limiti prop |
| `risultati/` | **qui vanno tutti i risultati degli agenti** |

## I dati

```python
from motore_comune_backtest import carica_m1, carica_tf

m1  = carica_m1()        # serie M1 (1372863 candele, 2022-01-02 → 2025-12-31)
m15 = carica_tf("M15")   # stessa serie a 15 minuti
```

Ogni `.npz` contiene array numpy 1-D:

- `t` — timestamp **Unix in secondi UTC** (interi);
- `o`, `h`, `l`, `c` — prezzi `float64`;
- `i0`, `i1` — indici delle candele M1 che compongono la barra (`i1` escluso). Servono al motore per risolvere le uscite sull'M1 senza inventare prezzi;
- `minuti` e `n_m1` — scalari di corredo (non fanno parte della serie OHLC).

Convenzione (dettagli in `MANIFESTO.json`): la sorgente è HistData MT, con orario del
fornitore **EST fisso UTC-5 senza ora legale**; l'UTC si ottiene sommando 5 ore. I json
del ponte 2026 riportano invece `utc_offset_seconds_applied = 3600`: **non sono la stessa
cosa**, perché i due periodi non si sovrappongono. L'allineamento assoluto del fornitore
non è verificabile con quei file ed è dichiarato come convenzione, non come misura.

**Nessuna candela viene inventata nei buchi.** L'aggregazione raggruppa solo le candele M1
esistenti; i buchi (weekend, pause di mercato) restano buchi e sono contati nel manifesto
con date e dimensione dei più grandi.

## come usare il motore

```python
from motore_comune_backtest import (
    backtest, carica_m1, ParametriUscita, salva_risultato_json, salva_csv
)

def segnale(i, barre, contesto):
    # barre: {"t","o","h","l","c"} troncati a i INCLUSO (nessun futuro visibile)
    chiusi = barre["c"][-30:]
    if len(chiusi) < 30:
        return None
    if chiusi[-10:].mean() > chiusi.mean():
        ingresso = float(barre["c"][i])
        return {"dir": 1, "barra": i, "stop": ingresso - 3.0}
    return None

ris = backtest(carica_m1(), "M15", segnale,
               ParametriUscita(rr=2.0, costo=0.20),
               modalita="replay", nome="mia-strategia")

print(ris.metriche)
salva_risultato_json(ris, "risultati/mia-strategia.json")
salva_csv([ris], "risultati/metriche.csv")
```

Per provare più configurazioni in una volta:

```python
from motore_comune_backtest import esegui_configurazioni

configs = [
    {"nome": "sma-10-30", "tf": "M15", "segnale": segnale,
     "parametri": {"rr": 2.0}},
    {"nome": "sma-10-30-rr3", "tf": "M15", "segnale": segnale,
     "parametri": {"rr": 3.0}},
]
risultati, righe = esegui_configurazioni(carica_m1(), configs)
```

Il segnale può restituire `None` (nessuna operazione), un dict
`{"dir": 1|-1, "barra": i, "stop": prezzo, "prezzo": prezzo, "tp": prezzo, "nota": "..."}`
oppure una tupla `(dir, stop)` / `(dir, barra, stop)`. `barra` deve essere `i`: serve a
dichiarare su quale barra nasce il segnale, non a guardare avanti. Se manca lo stop si può
usare `ParametriUscita(sl_pips=..., pip=0.01)`.

Il contesto passato al segnale contiene `modalita`, `tf`, `i`, `in_formazione`,
`passo_m1`, `params`, `cache` (dict personale per indicatori incrementali) e `percorso`.
Nella modalità live l'ultima barra è una vista parziale aggiornata a ogni candela M1:
non copiare l'array intero a ogni passo, usare `cache`.

## replay e live

- **replay**: il segnale è chiamato a barra **chiusa**; l'ingresso è alla chiusura; le uscite
  si cercano sulle candele M1 successive. È la modalità da usare per confrontare strategie.
- **live**: il segnale è chiamato sulla barra **in formazione**, dopo ogni candela M1;
  l'ingresso è al prezzo corrente e le uscite partono dall'M1 successivo a quello del segnale.
  Serve a misurare la regola come la vede l'app, non a inviare ordini.

Percorso dichiarato dentro ogni candela M1: si controlla prima lo stop (low per un long,
high per un short), poi il target, poi si aggiornano break-even e trailing **per la candela
dopo**. Se stop e target cadono nella stessa candela **vince lo stop**. I buchi non vengono
riempiti. Il segnale riceve solo il passato, quindi non può usare il futuro: la prova è in
`selftest.py` (spostare un prezzo futuro non cambia le decisioni passate; spostare un prezzo
passato sì).

Uscite disponibili in `ParametriUscita`: `rr` (default 2), `tp` assoluto, `sl_pips`,
`break_even_dopo_r`/`break_even_a_r`, `trailing_dopo_r`/`trailing_distanza_r`,
`one_position` (default True). **Per la ricerca corrente il proprietario ha chiesto
POSIZIONI ILLIMITATE**: passare `one_position=False` e governare il rischio con sizing ed
esposizione totale simultanea, non con un tetto al numero di posizioni. `costo` (default
0,20 € andata e ritorno, come
`FBL_MOTORE_COSTO` dell'app), `commissione`, `dimensione`, `massimo_barre_uscita`.
Il capitale è sempre 10.000 €.

## Cosa significano le metriche

| metrica | significato |
|---|---|
| `trade_totali`, `vinti`, `persi`, `win_rate_pct` | conteggi e percentuale di operazioni chiuse in utile |
| `pnl_netto_euro` | somma dei PnL in euro, **dopo** costo e commissione |
| `profit_factor` | somma degli utili / valore assoluto delle perdite; `null` se non ci sono perdite |
| `R_totale`, `R_medio` | PnL diviso per il rischio in euro di ogni operazione |
| `max_drawdown_euro` / `_pct` | massima discesa dal massimo storico dell'equity (high watermark) |
| `max_dd_giornaliero_euro` / `_pct` | massima discesa dentro una giornata UTC, dall'equity di inizio giorno |
| `dd_totale_da_iniziale_euro` / `_pct` | massima discesa rispetto ai 10.000 € iniziali |
| `equity_finale_euro` | capitale + realizzato + non realizzato a fine corsa |
| `segnali_valutati`, `segnali_aperti`, `segnali_scartati` | quante volte è stato chiamato il segnale, quante aperture, quanti scarti (stop dal lato sbagliato o posizione già aperta) |
| `challenge_fallita`, `motivo_fallimento` | se sono stati superati i limiti prop, il motore chiude tutto e **smette di aprire** |

Limiti prop applicati: **5% giornaliero** (500 €) e **10% totale** (1000 €) sul capitale
iniziale. L'equity è marcata a mercato a ogni candela M1, quindi una perdita latente viene
contata anche se la posizione non è ancora chiusa.

L'equity curve è in `ris.equity` come array `[t unix, valore]`; `to_dict()` la riduce a
2000 punti per essere serializzabile in JSON. I trade sono dizionari con ingresso, stop,
target, uscita, PnL e R. `salva_trades_csv()` e `salva_csv()` esportano tutto.

## REGOLA PER TUTTI GLI AGENTI (non negoziabile)

1. **Solo simulazione.** Nessun ordine reale, nessun MT5 live, nessun invio al ponte,
   nessuna chiamata alla porta 8001. Il ponte non va avviato né riavviato.
2. **Nessuna chiave API** nel repository, nei messaggi, nei file di risultati.
3. **Nessun saldo vero, nessun prelievo.** I numeri qui sono € simulati su dati storici.
4. **I risultati vanno in `risultati/`.** Ogni agente scrive file propri, con il proprio nome;
   non modifica dati, motore, `app.html`, `sw.js`, installer o memoria del progetto.
5. **Si misura prima di affermare.** Un risultato si accompagna sempre a: timeframe,
   periodo, parametri esatti, costo, modalità e numero di trade. I dati del 2022-2025 sono
   un unico regime: i numeri **si confrontano fra strategie, non validano nulla** fuori
   campione. Serve un secondo periodo indipendente prima di dire che una regola "funziona".
6. Ogni modifica al motore ha una prova che misura il comportamento. Non basta cercare una
   stringa nel sorgente.

Per rigenerare i dati (la sorgente resta intatta):

```bash
python laboratorio/ricerca_strategie/dati/costrisci_dati.py
python laboratorio/ricerca_strategie/selftest.py
```

---

## Motore a uscita scalata — `motore_scalato.py` (aggiunto il 29 novembre 2026)

Modulo **nuovo e separato**: non modifica `motore_comune_backtest.py` (usato da altri
agenti), `app.html`, `sw.js`, installer, ponte, Desktop, `PROGETTO.md` né `DIARIO`.
Solo Python 3.14 + numpy. La serie M1 si carica con `carica_m1()` / `carica_tf()`
**importati** dal motore comune, non copiati.

Richiesta del proprietario: più quote in un solo trade, più livelli di TP, stop che
si sposta progressivamente — dopo TP1 va a break-even, dopo TP2 va a un livello di
**profitto**, così anche se chiude dopo si guadagna comunque qualcosa. Posizioni
illimitate: il tetto è l'esposizione, non il numero di posizioni.

```python
from motore_comune_backtest import carica_m1
from motore_scalato import ConfigurazioneScalata, backtest_scalato

cfg = ConfigurazioneScalata(
    dir=1, entry=2000.0, stop_iniziale=1990.0,
    quote=[0.4, 0.3, 0.3], tp=[2010.0, 2020.0, 2030.0],
    regole_stop={1: "be", 2: {"tipo": "profitto", "r": 0.5}},
    dimensione=0.2, esposizione_massima=1.0, pip_size=0.01,
)
ris = backtest_scalato(carica_m1(), "M1", cfg, modalita="replay")
print(ris.metriche)
```

- `backtest_scalato(m1, timeframe, configurazione, modalita="replay", nome="", campiona_equity=True)`
  restituisce `RisultatoScalato` con `metriche`, `trades` (con le quote), `eventi`,
  `equity`, `challenge`, `garanzie` e `to_dict()`.
- `backtest_scalato_da_m1(configurazione, ...)` carica l'M1 da sé;
  `esegui_configurazioni_scalate(m1, configurazioni)` esegue più piani.
- Sizing: `dimensione` = lotti totali, **oppure** `rischio_per_trade` in euro
  (lotti = rischio / (|entry−stop| · `valore_unita_euro`)). `valore_unita_euro`
  è l'euro per 1,00 di prezzo per lotto (default 100.0, XAU 1 lotto = 100 once).
- `esposizione_massima`: `None` (nessun tetto), un numero (lotti), oppure
  `{"tipo": "lotti"|"euro", "valore": X}`; `"euro"` limita il rischio residuo
  aperto. Non limita mai il numero di trade.
- Ogni riempimento (ingresso di ogni quota, TP parziale, stop finale) costa
  1,50 €/lotto di commissione + 1 pip di slippage
  (`pip_size · valore_unita_euro` €/lotto). Il costo d'ingresso resta dentro il
  PnL della quota, così somma dei PnL = variazione dell'equity.
- Regole stop: chiavi `1`/`'1'`/`'tp1'`/`'dopo_tp1'`; valori `"be"`,
  `{"tipo":"profitto","r":0.5}`, `{"tipo":"fissa","prezzo":X}`. Il livello di
  profitto è `entry + dir·r·rischio_iniziale`, deve essere **strettamente** oltre
  BE e non peggiora mai uno stop già migliorato. Dopo TP_i si spostano tutte le
  quote ancora aperte **di quel trade**; il nuovo stop entra in vigore dall'M1
  dopo, e ogni spostamento è in `eventi`.
- Percorso M1 come nel motore comune: open → max/min → close; stop prima del
  target, se cadono nella stessa candela vince lo stop; nessun prezzo inventato
  nei buchi; `replay` apre a barra chiusa, `live` su ogni M1 in formazione.
- Nuovi piani si aprono solo **dopo** uscite, allineamento stop e controllo dei
  limiti challenge (5% giornaliero / 10% totale su 10.000 €): dopo la violazione
  si chiude tutto e non si apre più niente. `challenge` riporta anche
  `giorni_sopravvissuti`.
- Metriche del motore comune più `tp1_colpiti`, `tp2_colpiti`, `tp3_colpiti`,
  `stop_portato_a_be`, `stop_portato_a_profitto`, `pnl_minimo_garantito_euro`
  (floor netto calcolato al momento dello spostamento a profitto; 0 se non c'è),
  `quote_totali`, `riempimenti_totali`, `costo_totale_euro`.

Prova: `python laboratorio/ricerca_strategie/selftest_scalato.py` — 14/14 controlli
verdi su candele sintetiche. Numeri misurati (piano 0,2 lotti, quote 0,4/0,3/0,3,
TP 2010/2020/2030, stop 1990): senza profit-stop la quota finale chiude a 2000,
PnL di prezzo **0,00 €** e netto −0,30 € (soli costi); con stop-profit a 2005 dopo
TP2 chiude a **+30,00 €** lordi, **+29,70 €** netti, trade **+229,00 €** e minimo
garantito 229,00 €; stop prima di TP1 chiude 3/3 quote a **−201,00 €**; spostare
la candela M1 #9 non cambia eventi, trade né metriche.

Durante la costruzione sono stati misurati e corretti due difetti del nuovo modulo:
il costo d'ingresso non era attribuito alle quote (PnL del trade diverso
dall'equity) e le nuove aperture avvenivano prima del controllo challenge nella
stessa candela. Entrambi hanno ora una asserzione nel selftest.


## Multi-asset

Questa sezione riguarda il dataset multi-asset, separato dal banco XAU/USD
2022-2025 descritto sopra. **Non sostituisce nulla di quanto scritto fin qui.**

### File nuovi

| percorso | cosa fa |
|---|---|
| `dati/scarica_ponte.py` | scarica M1 con **una sola GET** per simbolo su `http://127.0.0.1:8001/history`, timeout 60 s; nessun POST, nessun ordine |
| `dati/ponte/{SYMBOL}.json` / `.npz` | risposta grezza e serie convertita (`t,o,h,l,c,i0,i1`) di 15 asset |
| `dati/ponte/_registro.json` | digits, offset UTC, conteggi e date per ogni download |
| `dati/converti_csv.py` | converte i CSV `DAT_MT_` locali (sola lettura) in `dati/storico/{SYMBOL}.npz` |
| `dati/storico/_registro.json` | conteggi, duplicati scartati e date dei CSV |
| `dati/crea_manifesto.py` | ricostruisce `dati/MANIFESTO-MULTIASSET.json` |
| `dati/MANIFESTO-MULTIASSET.json` | sorgenti, periodi separati, pip verificati, costi e limiti |
| `motore_multi_asset.py` | wrapper importabile: `from motore_multi_asset import backtest_asset` |
| `selftest_multiasset.py` | prove su pip, slippage e walk-forward; report in `risultati/selftest_multiasset.json` |

### I due periodi non si mischiano

- `csv_storico`: XAUUSD 2022-2025, EURUSD e USDJPY 2025, da CSV HistData MT
  (orario fornitore EST fisso UTC-5, +5 ore per l'UTC).
- `ponte_2026`: 50.000 candele M1 per 15 simboli, ottobre/novembre 2026, conto
  DEMO, `utc_offset_seconds_applied = 7200`.

Il ponte 2026 è dichiarato **fuori campione** negli asset che hanno un CSV
storico (`fuori_campione: true`). Le due serie non vengono mai concatenate in
una serie continua: il manifesto le tiene in `periodi` separati e `carica_asset`
ne carica uno alla volta. Nessuna candela viene inventata nei buchi; duplicati
con lo stesso timestamp e righe OHLC incoerenti vengono scartati e conteggiati.

### Pip

| asset | digits (ponte) | pip_size |
|---|---|---|
| EURUSD, GBPUSD, AUDUSD, USDCAD, USDCHF, NZDUSD, EURGBP | 5 | 0,0001 |
| USDJPY, EURJPY, GBPJPY | 3 | 0,01 |
| XAUUSD, US30, DJI, US500 | 2 | 0,01 |
| XAGUSD | 3 | 0,01 (convenzione dichiarata; 10^-digits darebbe 0,001 — divergenza segnalata) |

`DJI` ha un primo timestamp del 2022-03-23 molto prima degli altri asset: la
serie ha buchi e **non va usata come serie continua**.

### Costi e limiti

`backtest_asset(simbolo, timeframe, segnale, parametri, periodo=...)`:

- legge il `pip_size` dal manifesto e lo passa a `ParametriUscita` senza
  modificarne la firma;
- applica **1,50 €/lotto su ingresso e 1,50 €/lotto su uscita** (`lotti`)
  e **1 pip di slippage su ingresso e 1 pip su uscita** (2 pip per trade);
- applica i limiti challenge **5% giornaliero / 10% totale** sul capitale
  iniziale di 10.000 € **e** sul massimo storico dell'equity; quando scatta,
  chiude tutto e smette di aprire;
- restituisce lo stesso `Risultato` del motore comune, con metriche aggiuntive
  (`asset`, `periodo`, `pip`, commissioni, slippage, base dei limiti).

`dimensione` di `ParametriUscita` resta la scala del PnL di prezzo; `lotti` è
il numero di lotti usato per la commissione. Non sono la stessa cosa.

```python
from motore_multi_asset import backtest_asset
from motore_comune_backtest import ParametriUscita

ris = backtest_asset("EURUSD", "M15", segnale_sma,
                     ParametriUscita(rr=2.0, dimensione=10000.0),
                     periodo="csv_storico", lotti=1.0)
print(ris.metriche)
```

### Selftest (eseguito)

```bash
python laboratorio/ricerca_strategie/selftest_multiasset.py
```

Esito PASS. Pip EURUSD 0,0001 e USDJPY 0,01; ingresso e uscita slippati di
1 pip ciascuno; commissione 3,00 €/trade. Walk-forward SMA 10/40 su M15,
stop 50 pip, RR 2, 1 lotto, capitale 10.000 €:

| asset / periodo | candele M1 | trade | PF | max DD | PnL |
|---|---|---|---|---|---|
| EURUSD CSV 2025 | 372.024 | 104 | 0,841 | 1.004,90 € (10,05%) | -608,40 € |
| EURUSD ponte 2026 | 50.000 | 10 | 0,561 | 306,80 € (3,07%) | -168,90 € |
| USDJPY CSV 2025 | 371.643 | 49 | 0,567 | 1.009,30 € (10,09%) | -869,80 € |
| USDJPY ponte 2026 | 50.000 | 11 | 0,568 | 554,00 € (5,54%) | -189,90 € |

I numeri sono simulazioni con costi pieni: non validano alcuna strategia e non
rappresentano un conto reale. Il ponte è stato letto solo in GET: nessun POST,
nessun ordine, nessun riavvio.

