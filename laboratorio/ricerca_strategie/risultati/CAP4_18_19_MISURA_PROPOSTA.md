# CAPITOLO 4 — Punti 18 e 19: misura prima, poi proposta

- **Data misura:** 5 dicembre 2026
- **Modalità:** SOLA LETTURA. Nessun ordine inviato, nessun file esistente modificato, nessun processo toccato, nessun commit/push.
- **Fonti codice/regole lette:**
  - `cervello/LISTA-MAIN-PROPRIETARIO.md` (punti 18-19)
  - `laboratorio/ricerca_strategie/risultati/ERRORI-E-AUTONOMIA-LIVELLI.md` (5 regole P1-P5 + P6 bonus; data 1 dic 2026)
  - `laboratorio/ricerca_strategie/risultati/MIGLIORAMENTI-STRATEGIE.md` (priorità P1-P5; data 1 dic 2026)
- **Fonti dati misurate:**
  - `laboratorio/ricerca_strategie/risultati/ML_POST_TRADE.json` — 170 posizioni (schema v2), generato 2026-12-04T18:29:26Z, finestra 7 giorni dichiarata nel file.
  - `laboratorio/ricerca_strategie/risultati/REGISTRO_TRADE_LIVE.json` — 9.909 tentativi (SCARTATO 8.490, NON INVIATO 1.288, INVIATO 124, DRY-RUN 4, PRONTO_INVIO 3).
  - Verdetti backtest presenti: `val_nowick_verdetto.md`, `val_pullback_verdetto.md`, `val_amdfvg_verdetto.md` (presenti). `val_amd_poc_verdetto.md`, `BACKTEST_REPORT.md`, `REPORT_BACKTEST_TOTALE.md` non presenti.

## Nota preliminare (discrepanza nomi file)

| Riferimento in LISTA-MAIN | Stato nel repo | Cosa usato |
|---|---|---|
| Punto 18: `POSIZIONI-PERFORMANCE-E-MIGLIORAMENTI.md` | **NON TROVATO** nel repo (nessun match nome/file tracciato). | Usato `ERRORI-E-AUTONOMIA-LIVELLI.md` come fonte equivalente: stesso tema (posizioni/performance/miglioramenti), contiene esattamente 5 regole proposte P1-P5 (+ P6 bonus). La discrepanza va chiarita dal proprietario. |
| Punto 19: `MIGLIORAMENTI-STRATEGIE.md` (R62) | **TROVATO** (`laboratorio/ricerca_strategie/risultati/MIGLIORAMENTI-STRATEGIE.md`). | Le 5 regole nominate dalla lista (stop min 5 pips, distanza stop 0.10%-0.80%, tetto spread, anti-chase BUY, anti-chase SELL) sono misurate come nominate; dove coincidono con P1-P5 del file viene indicato. |

## Baseline misurata (ML_POST_TRADE, 170 posizioni)

| Metrica | Valore |
|---|---:|
| Posizioni totali | 170 |
| Win / Loss / BE (pnl=0) | 50 / 111 / 9 |
| PNL totale | -1.386,45 EUR |
| PNL medio | -8,20 EUR |
| PNL noto | 170/170 (ma 9 a 0) |
| Stop/entry noti (distanza calcolabile) | 161/170 |
| TP noto | 170/170 (campo presente) |
| Motivo chiusura disponibile | 0/170 ("dato non disponibile") |
| Candela apertura disponibile | 0/170 |
| Orario apertura top-level disponibile | 0/170 (campo `orario_apertura_utc` esiste ma valorizzazione da verificare per uso; nei campioni normalizzati assente) |
| Spread disponibile | 0/170 |
| Attribuzione strategia con nome | 124/170 (73%) — ma motivi/lezione non misurabili perché chiusura non disponibile |
| Direzione | BUY/SELL presenti |

**Limite critico:** con `motivo_chiusura` assente su 170/170 non si può misurare impatto BE/trailing/stop-profit/SL/TP reale da ML_POST_TRADE. Le misure P18-P4 e parte di P18-P3 usano anche evidenza dal report storico (1 dic, 155 deal ponte / 65 ML) citata nelle fonti.

---

## PUNTO 18 — 5 regole (fonte: ERRORI-E-AUTONOMIA-LIVELLI.md, P1-P5)

### 18.P1 — Tetto rischio per trade: 1% del saldo (93,22 EUR), rifiuto sopra

| Campo | Contenuto |
|---|---|
| Regola | Prima di aprire calcolare `rischio_eur = |entry-stop| * valore_pip * lotti`; se > 1% saldo (93,22 EUR) non aprire. |
| Misura sui dati attuali (ML 170, rischio EUR approssimato da pip value/lotto) | `risk_known=160`. Trade con rischio > 93,22 EUR (1%): **2** (1,25%). PNL somma dei 2: **-63,78 EUR**. Dettaglio: XAUUSD BUY 0.83 lotti stop 29,71 pip rischio~246,63 EUR pnl -33,80; XAUUSD BUY 0.54 lotti stop 20,62 pip rischio~111,37 EUR pnl -29,98. Trade con rischio > 46,61 EUR (0,5%): **18** (11,25%), PNL somma **-806,64 EUR**. |
| Impatto stimato | Filtro 1%: bloccherebbe 2/160 trade (1,25%) con perdita osservata -63,78 EUR su quel sottoinsieme. Filtro 0,5%: bloccherebbe 18/160 (11,25%) con -806,64 EUR (58% del PNL negativo totale campione). La stima rischio è **approssimata** (pip value USD/lotto semplificato; cambio EUR/USD non applicato; non usa valore contratto broker reale). |
| Coerenza con fonte 1 dic | Fonte riportava 2 trade >1% ( -377,68 e -141,29 EUR) = 46,9% della perdita XAUUSD su 155 deal ponte. Il campione attuale ML mostra ancora casi >1% ma con danno minore: il rischio "coda" resta reale. |
| Decisione | **APPLICA (con guardia 0,5% già allineata al progetto)**. |
| Motivo | Il progetto dichiara già rischio 0,5% per trade (CAPITOLO 0A, sizing unico). La regola P1 come tetto duro 1% è un backstop; quella operativa corretta è 0,5% equity (già richiesta). Misura attuale: i trade oltre 0,5% sono 18 e concentrano -806,64 EUR. |
| Rischio | Sovrastima/sottostima rischio per asset con pip value diverso (JPY, indici, metalli) se formula non usa contract size reale broker. Può bloccare trade validi se sizing è già corretto ma pip value approssimato. |
| Test comportamentale necessario | Test su funzione sizing unica: dato equity/stop/distanza/contract -> rischio_eur <= equity*0.005; trade oltre soglia => rifiuto con motivo; trade sotto lotto minimo => SCARTATO; nessun fallback 0.01 muto. (Coerente con CAPITOLO 0A.) |

### 18.P2 — Stop stretto ammesso solo se rischio contenuto (0,25% del saldo)

| Campo | Contenuto |
|---|---|
| Regola | Stop minimo pip parametrico per asset; stop sotto minimo accettabile solo se rischio <= 0,25% saldo (23,30 EUR); altrimenti rifiuto. Minimi suggeriti: XAUUSD 30, XAGUSD 20, GBPUSD 17, USDJPY 15, EURUSD 8. |
| Misura sui dati attuali | Stop <5 pip: 5 trade. Tutti i 5 hanno rischio approssimato 22,25–58,88 EUR (1 sotto 23,30; 4 sopra). PNL totale -148,76 EUR (media -29,75). Dettaglio: XAUUSD 2,5 pip vol 0.89 rischio~22,25 pnl +43,70; GBPUSD 3,7 pip vol 1.19 rischio~44,03 pnl -40,30; EURUSD 4,2 pip vol 1.35 rischio~56,70 pnl -51,89; EURUSD 4,6 pip vol 1.28 rischio~58,88 pnl -53,89; USDJPY 4,9 pip vol 1.65 rischio~54,17 pnl -46,38. |
| Impatto stimato | I 5 trade sotto 5 pip sono pochi ma dannosi in media (-29,75). Il danno reale è combinazione stop stretto + lotto alto (coerente con fonte). La soglia "stop sotto minimo ma rischio <=0,25%" salverebbe 1/5 trade (quello positivo XAUUSD) ma bloccherebbe 4/5 con perdita -192,46 EUR. |
| Conflitto da risolvere | La lista punto 19 chiede "stop minimo 5 pips" (soglia fissa). P18.P2 chiede eccezione se rischio <=0,25%. Le due regole vanno armonizzate: soglia minima per struttura/rumore + vincolo rischio. |
| Decisione | **MODIFICA/APPLICA CON CONDIZIONE**. |
| Motivo | I dati confermano che stop stretto + lotto grande è tossico. Ma il singolo caso <5 pip con rischio basso è positivo (+43,70) — campione n=1, non prova. Priorità: rispettare rischio 0,5% (0A) e non permettere stop sotto rumore/spread senza prova. |
| Rischio | Una soglia pip fissa uguale per tutti gli asset è sbagliata (XAUUSD vs EURUSD scala diversa). Serve soglia per asset/classe + controllo rischio. |
| Test comportamentale necessario | Dati stop 2.5 pip XAUUSD con rischio calcolato <=0.25% e struttura valida: accettabile solo se policy lo prevede; stesso stop con rischio 0.6% => rifiuto. EURUSD 4.2 pip con lotto che porta rischio >0.25% => rifiuto. |

### 18.P3 — Rifiuto se RR nominale < 1.0 o target < 10 pip

| Campo | Contenuto |
|---|---|
| Regola | RR >=1.5 come preferenza/ranking (non blocco duro). Bloccanti: RR < 1.0 oppure target < 10 pip. |
| Misura sui dati attuali | RR calcolato disponibile 161/170. RR < 1.0: **0**. RR 1.0-1.5: **0**. RR >=1.5: **161** (tutti), PNL -2.115,89 EUR, WR 25,5%. Target < 10 pip: **9** trade, PNL +131,62 EUR, avg +14,62, WR 55,6%. |
| Impatto stimato | RR <1.0: nessun impatto sul campione ML attuale (0 trade). Target <10 pip: bloccarli avrebbe **tolto** +131,62 EUR (9 trade, 5 win). Questo contraddice il blocco "target <10 pip" sui dati attuali. |
| Confronto con fonte 1 dic | La fonte (155 deal ponte) aveva RR<1.0 = 25 trade, -220,88 EUR: lì il blocco RR<1.0 era utile. Nel campione ML corrente il problema RR<1.0 non compare. |
| Decisione | **APPLICA PARZIALMENTE / MODIFICA**. |
| Motivo | "RR < 1.0 = no" è sensato come guardia strutturale (rischio senza compenso) anche se oggi 0 casi: costo quasi zero. "Target < 10 pip = no" **non è supportato** dal campione ML attuale (i 9 trade sono positivi) e dipende dall'asset (10 pip su XAUUSD ≠ 10 pip su EURUSD); va espresso in R o in pip per asset, non fisso globale. |
| Rischio | Bloccare target <10 pip globalmente penalizza scalping controllato / asset a tick value alto. Falso positivo su XAUUSD dove 10 pip = 1 USD movimento prezzo. |
| Test comportamentale necessario | Segnale con RR 0.9 => rifiuto. Segnale con RR 1.2 => non bloccato da regola RR (può essere de-prioritizzato). Target 8 pip su EURUSD vs XAUUSD: regola deve essere per-asset o basata su R/costo. |

### 18.P4 — Break-even e stop-profit automatici su soglia misurabile, solo demo in profitto

| Campo | Contenuto |
|---|---|
| Regola | A 0.5R con struttura valida spostare SL a BE; se struttura invalida e conto demo e P/L>0 chiudere in profitto. Mai in perdita, mai su conto reale. |
| Misura sui dati attuali | ML 170: motivo chiusura = "dato non disponibile" per 170/170. Impossibile misurare BE/trailing/stop-profit dal dataset ML. Campo `sl_spostamenti/be_spostamenti/trailing_spostamenti` presente nello schema normalizzato ma vuoto nei record storici (visto nei campioni). |
| Evidenza fonte storica (non ri-misurabile qui) | Fonte 1 dic: 13 chiusure SL in profitto (+45,43 EUR) compatibili con BE; 26 chiusure EA +16,21 EUR medi vs -36,63 uscite SL; regola BE/stop-profit su 12 trade +11,79 medi 100% vincenti (campione piccolo). MIGLIORAMENTI-STRATEGIE P3 però avverte: BE dopo 1R su pullback pb5 riduce profitto (+4049 -> +889) e peggiora DD. |
| Decisione | **APPLICA SOLO COME GUARDIA "MAI IN PERDITA" + CHIUSURA PROFITTO SU INVALIDAZIONE DEMO; NON applicare BE automatico aggressivo a 0.5R senza misura per strategia**. |
| Motivo | Le due fonti sono in tensione: BE/stop-profit aiuta quando evita ritorno a SL, ma BE troppo presto distrugge expectancy (pb5). La regola sicura e già coerente col progetto è: non peggiorare mai una posizione; stop-profit solo demo; ogni attivazione deve avere `fonte_post` e metrica. |
| Rischio | BE precoce taglia i vincitori (misurato su pb5). Regola senza condizione di "struttura ancora valida" diventa meccanica e dannosa. |
| Test comportamentale necessario | Posizione demo in profitto + struttura invalidata => proposta/chiusura profitto consentita; stessa condizione con P/L negativo => nessuna chiusura in perdita. Posizione reale => nessuna azione automatica. BE spostamento: mai sopra/per sotto prezzo che realizza perdita. |

### 18.P5 — Attribuzione obbligatoria: senza etichetta strategia non si apre

| Campo | Contenuto |
|---|---|
| Regola | Nessuna apertura senza `strategia + timeframe + sessione + motivo numerico`. Se mancano, solo proposta. |
| Misura sui dati attuali | ML 170: strategia con nome presente 124/170 (73%). Ma `motivo_chiusura` 0/170 disponibile; `candela_apertura` 0/170; `orario` top-level 0/170 nei campioni normalizzati; `confidenza` non valorizzata nei campioni (campo c'è). Quindi attribuzione apertura parziale, attribuzione esito assente. |
| Impatto stimato | Non si può calcolare expectancy/PF per strategia in modo affidabile senza esito motivato. Oggi 124 record hanno nome strategia (buon punto) ma la catena "perché aperto -> cosa è successo -> perché chiuso -> lezione" è incompleta. |
| Decisione | **APPLICA**. |
| Motivo | Senza attribuzione completa l'apprendimento automatico (0B) non può decidere. È prerequisito per promuovere/disattivare strategie. La misura mostra miglioramento parziale (124/170 nome strategia) ma dati di esito incompleti. |
| Rischio | Bloccare aperture manuali se l'etichetta non è compilabile dall'operatore. Va previsto canale "manuale" con etichetta minima obbligatoria. |
| Test comportamentale necessario | Tentativo apertura senza `strategia/timeframe/sessione/motivo` => rifiuto o modalità proposta-only; con campi presenti => passa il controllo attribuzione. Record ML/registro deve contenere i campi non vuoti. |

### 18.P6 (bonus nel file, fuori dalle "5" ma misurata)

| Regola | Misura | Decisione |
|---|---|---|
| Allineamento simbolo/prezzo nel canale dati (E7, 94 scarti prezzi fuori scala) | Non ri-misurabile su ML_POST_TRADE (non contiene scarti canale). REGISTRO_TRADE_LIVE ha 9909 tentativi ma serve analisi mirata su motivo scarto "non coerenti col prezzo vivo". | **APPLICA come guardia tecnica** (fail-closed) quando prezzo/simbolo incoerenti; serve misura dedicata su registro. |

---

## PUNTO 19 — 5 migliorie nominate in LISTA-MAIN (fonte citata: MIGLIORAMENTI-STRATEGIE.md R62)

### 19.1 — Stop minimo 5 pips

| Campo | Contenuto |
|---|---|
| Regola (lista) | Stop minimo 5 pips. |
| Fonte file MIGLIORAMENTI-STRATEGIE | P1: "Stop minimo 5 pip (e assoluto 3 pip): ricalcolare lo stop dalla struttura, altrimenti non aprire". Prova storica: 112 stop <5 pip su 390 segnali; 0 config stop <=10 pip positive su pb3. |
| Misura ML 170 attuale | Stop <5 pip: **5/161** (3,1%). PNL -148,76 EUR, avg -29,75. Anche <3 pip: 1 (XAUUSD 2.5 pip, +43,70 ma rischio ~22 EUR). >=5 pip: 156 trade, PNL -1.967,13 EUR. |
| Impatto stimato | Bloccherebbe 5 trade / 161 (3,1%) e toglierebbe -148,76 EUR di perdita netta osservata (ma include 1 vincente +43,70). Impatto piccolo sul conteggio, grande sul rischio medio di quei trade (4/5 con lotto alto). |
| Decisione | **APPLICA, per asset (non numero unico cieco)**. |
| Motivo | Coerente con P1 del file e con rischio. Ma "5 pips" non ha lo stesso significato su XAUUSD (0.5$) e EURUSD (0.0005): va parametrizzato per asset/classe e unito al controllo rischio (18.P2/0A). |
| Rischio | Blocca setup validi micro-stop su asset dove 5 pip è troppo largo; o viceversa è insufficiente su indici. |
| Test comportamentale necessario | EURUSD stop 4 pip => rifiuto (o ricalcolo struttura); XAUUSD stop 5 pip => valutato contro minimo asset-specifico; nessun bypass silenzioso. |

### 19.2 — Distanza stop tra 0.10% e 0.80%

| Campo | Contenuto |
|---|---|
| Regola (lista) | Distanza stop tra 0.10% e 0.80%. |
| Misura ML 170 attuale | Distanza stop % da entry calcolabile: 161. Banda 0.10%-0.80%: 96 trade, PNL -1.035,89, avg -10,90, WR 30,2%. Sotto 0.10%: 58 trade, PNL -1.156,92, avg -19,95, WR 12,1%. Sopra 0.80%: 7 trade, PNL +76,92, avg +10,99, WR 71,4% (tutti XAGUSD). |
| Impatto stimato | Filtro ">=0.10%" bloccherebbe 58/161 (36%) e toglierebbe -1.156,92 EUR (il blocco più impattante tra quelli misurabili). Filtro "<=0.80%" bloccherebbe 7/161 (4,3%) ma toglierebbe +76,92 EUR: **controproducente sul campione attuale**. |
| Evidenza per asset | Sotto 0.10% concentrato su XAUUSD (52 trade, -864,41 EUR, avg -16,62) e anche EURUSD/GBPUSD/USDJPY negativi. Sopra 0.80% solo XAGUSD 7 trade, tutti in fascia 0.81%-1.14%, risultato positivo. |
| Decisione | **MODIFICA**. |
| Motivo | La parte bassa (0.10%) è supportata dai dati (basso WR, pnl peggiore). La parte alta (0.80%) **non è supportata** da questo campione: i 7 trade sopra 0.80% sono positivi. Applicare il tetto 0.80% ora eliminerebbe trade XAGUSD vincenti. |
| Proposta modificata | Applicare **pavimento** 0.10% (o equivalente per asset) subito come guardia; trattare **tetto alto** come warning/backtest per-asset, non blocco globale, finché non c'è campione negativo sufficiente. Alternativa: tetto alto per-asset (XAGUSD mostra tolleranza maggiore). |
| Rischio | Soglia percentuale unica ignora volatilità/ATR dell'asset. 0.80% su XAGUSD può essere normale; su EURUSD enorme. |
| Test comportamentale necessario | Trade con stop 0.05% da entry => rifiuto. Trade XAGUSD con stop 1.0% ma rischio entro 0.5% e struttura valida => non deve essere bloccato da tetto globale cieco; deve passare da regola per-asset. |

### 19.3 — Tetto spread

| Campo | Contenuto |
|---|---|
| Regola (lista) | Tetto spread. |
| Misura ML 170 | Spread: 0/170 valori. Non misurabile. |
| Misura REGISTRO_TRADE_LIVE 9909 | Campo `spread` esiste ma non-null solo 6/9909 (0,06%), valori ~0.23 (solo campione XAUUSD visto). Esiti tentativi: SCARTATO 8490, NON INVIATO 1288, INVIATO 124. Nessun motivo scarto "spread" estratto in questa misura rapida. |
| Evidenza indiretta fonte MIGLIORAMENTI | P2 cita costo round-trip per asset (XAUUSD 3.5 pip, EURUSD 2.163, ecc.) e pb3 spread osservato 23 pip (studio specifico). Utile come parametro di costo, non come misura spread live corrente. |
| Impatto stimato | **Non misurabile con i dati presenti**. |
| Decisione | **MODIFICA (prima misura, poi tetto)**. |
| Motivo | La regola è concettualmente giusta (spread/costo distrugge edge su stop corti), ma nel repo non c'è serie spread affidabile per stimare quanti trade bloccherebbe. Applicare un tetto senza misura rischia blocchi casuali o inefficaci. |
| Rischio | Tetto troppo basso blocca sessioni legittime; troppo alto non protegge. Spread varia per asset/sessione/news. |
| Cosa manca per misurare | Log spread bid/ask al momento segnale e al momento invio per ogni tentativo (campo già previsto in registro ma quasi sempre nullo). Poi distribuzione per asset/sessione e confronto con pnl/costo. |
| Test comportamentale necessario | Evento con spread > tetto asset/sessione => scarto con motivo "spread_troppo_alto"; spread mancante => fail-closed o warning esplicito (da decidere), mai silenzio. |

### 19.4 — Filtro anti-chase BUY

| Campo | Contenuto |
|---|---|
| Regola (lista) | Filtro anti-chase BUY. |
| Misura ML 170 | Nessun campo candela/momentum/distanza da breakout/ATR inseguimento. `candela_apertura` assente 170/170. Non misurabile direttamente. |
| Misura REGISTRO_TRADE_LIVE | Contiene prezzo segnale, prezzo vivo, scarto pip/percentuale/frazione distanza stop, bid/ask/spread (quasi vuoto), ma non "inseguimento" etichettato. Potenziale proxy: `scarto_frazione_distanza_stop` o `scarto_pip` al momento decisione. **Non calcolato in questa misura** (serve definizione operativa di "chase"). |
| Impatto stimato | **Non misurabile con i dati presenti** senza definizione operativa. |
| Decisione | **MODIFICA (definire prima la metrica, poi testare in shadow)**. |
| Motivo | L'idea è valida (evitare ingresso dopo estensione), ma senza definizione misurabile diventa regola soggettiva. Serve proxy: es. distanza prezzo_vivo da entry > X * ATR o > Y pip o > Z% della distanza stop, solo BUY. |
| Rischio | Bloccare breakout legittimi; peggiorare entrate trend-following. Un filtro anti-chase mal tarato riduce trade buoni. |
| Cosa manca per misurare | Definizione "chase BUY" (soglia), campi ATR/candela range al segnale, etichetta esito per trade filtrati in shadow. |
| Test comportamentale necessario | BUY con prezzo già esteso oltre soglia definita => bloccato/shadow con motivo `anti_chase_buy`; BUY entro soglia => passa. Test su dati storici riproducibili. |

### 19.5 — Filtro anti-chase SELL

| Campo | Contenuto |
|---|---|
| Regola (lista) | Filtro anti-chase SELL. |
| Misura ML 170 | Stessa mancanza dati di 19.4. |
| Misura REGISTRO_TRADE_LIVE | Stessa situazione: proxy possibili ma definizione assente. |
| Impatto stimato | **Non misurabile con i dati presenti** senza definizione operativa. |
| Decisione | **MODIFICA (definire prima la metrica, poi testare in shadow)**. |
| Motivo | Simmetrico a 19.4; stessa necessità di definizione e shadow test. Non applicare in produzione senza evidenza. |
| Rischio | Come 19.4, lato short. |
| Cosa manca per misurare | Definizione "chase SELL", ATR/range al segnale, dataset shadow con etichetta. |
| Test comportamentale necessario | SELL con estensione oltre soglia => bloccato/shadow `anti_chase_sell`; SELL entro soglia => passa. |

---

## Sintesi decisionale (tabella unica)

| # | Regola | Decisione | Impatto misurato (dati presenti) | Cosa manca |
|---|---|---|---|---|
| 18.P1 | Tetto rischio 1% (backstop) / 0,5% operativo | **APPLICA** (0,5% già progetto) | >1%: 2 trade, -63,78 EUR. >0,5%: 18 trade, -806,64 EUR. | Pip value reale broker per asset; conferma su equity live. |
| 18.P2 | Stop stretto solo se rischio <=0,25% | **MODIFICA+APPLICA** | Stop <5 pip: 5 trade, -148,76 EUR; 4/5 sopra 0,25% rischio. | Soglia minima per asset; distinguere rischio vs rumore. |
| 18.P3 | RR<1.0 blocco; target<10 pip blocco | **APPLICA RR<1.0 / MODIFICA target<10 pip** | RR<1.0: 0 casi. RR>=1.5 tutti 161 ma PNL -2115,89 (RR da solo non basta). Target<10 pip: 9 trade, +131,62 EUR (bloccarli farebbe danno). | Target minimo per-asset o in R; campione RR<1.0 recente. |
| 18.P4 | BE/stop-profit solo demo, mai in perdita | **APPLICA PARZIALE** (guardia no-loss) | Motivo chiusura 0/170 disponibile: non misurabile su ML. Fonte storica mista (BE aiuta / BE precoce danneggia). | Motivo chiusura reale, storico sl_spostamenti/trailing. |
| 18.P5 | Attribuzione obbligatoria | **APPLICA** | 124/170 hanno nome strategia; 0/170 motivo chiusura; 0/170 candela. | Completare campi esito/candela/orario/confidenza reali. |
| 18.P6 | Coerenza simbolo/prezzo | **APPLICA guardia tecnica** | Non misurato qui (fonte storica: 94 scarti). | Query mirata su REGISTRO per motivo "prezzo vivo non coerente". |
| 19.1 | Stop minimo 5 pips | **APPLICA per asset** | 5/161 sotto 5 pip, -148,76 EUR; 4/5 lotto alto. | Minimo pip per asset (non unico). |
| 19.2 | Stop 0.10%-0.80% | **MODIFICA** (pavimento sì, tetto 0.80% no) | <0.10%: 58 trade, -1156,92 EUR, WR 12,1% (male). >0.80%: 7 trade, +76,92 EUR, WR 71,4% (bene, n piccolo, solo XAGUSD). | Verifica per-asset e su campione più grande. |
| 19.3 | Tetto spread | **MODIFICA (misura prima)** | Spread non-null 6/9909 nel registro; 0/170 ML. | Logging spread affidabile per ogni tentativo. |
| 19.4 | Anti-chase BUY | **MODIFICA (definizione+shadow)** | Non misurabile: manca definizione e campi candela/ATR. | Proxy chase, dataset shadow, metrica. |
| 19.5 | Anti-chase SELL | **MODIFICA (definizione+shadow)** | Non misurabile: manca definizione e campi candela/ATR. | Proxy chase, dataset shadow, metrica. |

## Priorità suggerita (solo proposta, nessuna applicazione fatta)

1. **Applicare subito (basso rischio, dati a supporto):** 18.P5 attribuzione completa, 18.P1/0A sizing rischio 0,5%, 19.1 stop minimo per-asset, 19.2 solo pavimento 0.10% (o equivalente), 18.P6 guardia prezzo/simbolo.
2. **Applicare con modifica:** 18.P3 blocco RR<1.0 ma non target<10 pip globale; 18.P2 unire a rischio; 18.P4 solo no-loss/profit-protection demo.
3. **Misurare prima in shadow:** 19.2 tetto alto per-asset, 19.3 tetto spread, 19.4/19.5 anti-chase (serve definizione operativa).
4. **Non applicare come scritto:** 19.2 tetto 0.80% globale (dati attuali contrari); 19.3 senza dati spread.

## Limiti della misura

- Nessun ricalcolo ex-novo dei backtest; usati solo file presenti.
- `ML_POST_TRADE.json` ha 170 record ma campi esito/chiusura/candela/spread incompleti: limita forte la valutazione P4/19.3/19.4/19.5.
- Il rischio EUR è una **stima approssimata** (pip value statico USD/lotto, non contract broker reale, non conversione EUR/USD live).
- Il file punto 18 nominato in LISTA-MAIN non esiste; usata la fonte equivalente più vicina.
- Nessuna modifica a codice, ponte, installer, trading live, registri esistenti.
