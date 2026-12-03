# Sessioni separate — ricerca strategie multi-asset

## AGGIUNTA DEL 4 DICEMBRE 2026 — attenzione: due lavori diversi nella stessa cartella

I prompt qui sotto sono per la **ricerca su candele storiche** (nessun ordine). Se invece devi
lavorare sul **ciclo vivo H24** (gli stessi script `*_loop.py` che girano sul conto demo), il
promemoria con stato misurato, difetti aperti e regole è
`cervello/PROMPT-PER-OPEN-CODE-4-DICEMBRE.md`, e l'indice della memoria è `cervello/LEGGIMI.md`.
In quel lavoro è consentito toccare il ciclo (l'agente non fa ordini: il proprietario approva), ed
è **vietato** lanciare `laboratorio/collauda.sh` (apre 20 browser da 2,4 GB sul PC del proprietario).
Ogni cura va dimostrata con un test comportamentale rosso-prima e no commit fatti dagli agenti.

Ogni blocco qui sotto è un prompt **autonomo**: aprilo in una sessione OpenCode diversa.
Gli agenti 1-5 lavorano su XAU/USD, gli agenti 7-12 sui Forex major e sugli indici.
L'agente 6 fa da arbitro su TUTTI i risultati.
Le sessioni comunicano SOLO tramite i file in `laboratorio/ricerca_strategie/risultati/`:
ogni agente scrive i propri file e aggiunge 2-3 righe a `COMUNICAZIONE.md` senza cancellare
quelli degli altri. Nessuna sessione modifica `app.html`, `sw.js`, installer, ponte,
`PROGETTO.md` o `cervello/`.

REGOLA COMUNE DA INCOLLARE IN CIMA A OGNI PROMPT:

> Sei un agente del progetto Forex Backtest LAB. Lavora SOLO in
> `C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB\laboratorio\ricerca_strategie\`.
> Leggi PRIMA `LEGGIMI.md`, `dati/MANIFESTO.json`, `motore_comune_backtest.py` e
> `risultati/COMUNICAZIONE.md` (se esiste). Usa Python 3.14 + numpy, senza pandas né
> matplotlib. NON fare ordini, NON toccare il ponte MT5 (porta 8001), NON scrivere chiavi,
> NON modificare app.html/sw.js/installer/PROGETTO.md/DIARIO. Solo simulazione su dati storici.
>
> VINCOLI DI OGNI TEST: capitale iniziale 10.000 €; profit target challenge 10%; limiti
> **5% giornaliero e 10% totale**, calcolati sia sul capitale iniziale sia sul massimo
> storico (vince il più severo); alla violazione il conto è chiuso e il motore smette di
> aprire (riporta anche quanti giorni era sopravvissuto); almeno **50 trade** per ritenere
> valida una configurazione (**REGOLA ALLENTATA 29/11**: se il risultato è molto buono ma i trade
> sono <50, può essere accettato lo stesso, ma va dichiarato esplicitamente come «campione corto,
> validazione debole»; non si presenta come prova statistica). Costi = **commissione 1,50 €/lotto + slippage 1 pip** su
> ingresso e uscita; **NESSUN LIMITE DI NUMERO DI POSIZIONI APERTE**: usa
> `one_position=False` e lascia all'ottimizzatore scegliere sizing, esposizione totale
> simultanea e regole di pausa; confronta SEMPRE
> `modalita="replay"` e `modalita="live"`; convalida con **walk-forward** (addestra su
> 2022-2023, verifica su 2024-2025, poi finestre mobili).
>
> Ogni configurazione deve dichiarare: timeframe, periodo, parametri esatti, costo,
> modalità, numero di trade, PF, win rate, R medio, max DD €/%, max DD giornaliero €/%,
> equity finale, challenge superata o saltata. I risultati vanno in `risultati/` con
> nomi che iniziano con il tuo numero di agente. Aggiorna `risultati/COMUNICAZIONE.md`
> alla fine con 2-3 righe: cosa hai trovato, cosa serve agli altri, dubbi. NON sovrascrivere
> i file degli altri agenti.
> **Seconda iterazione obbligatoria**: quando `motore_scalato.py` è pronto, riprova le tue
> strategie migliori con **uscita scalata**: più quote per lo stesso trade, TP1/TP2/TP3
> parziali, stop portato a break-even dopo TP1 e a **profitto** dopo TP2, senza peggiorare
> mai lo stop. Riporta i numeri prima/dopo e se il `pnl_minimo_garantito` è positivo.

---

## Agente 1 — Liquidità, IFVG e market keys

Oltre al blocco comune:

Esplora **sweep di liquidità, equal highs/lows, Order Block, Fair Value Gap, IFVG** e le
**market keys**: massimi/minimi del giorno precedente, session H/L, POC/VAH/VAL come
conferma. Usa M1/M5/M15/M30/H1. Prova almeno 500 configurazioni con seed fisso, incrociando
family di segnale × timeframe × filtri di sessione × RR × BE/trailing. Terzo filtro
obbligatorio: la spike/ombra contraria e la posizione rispetto al livello. Salva
`risultati/agente1_liquidita.json`, `agente1_metriche.csv`, `agente1_report.md`.
Riporta le top 5 per PF e per DD, e quali filtri di sessione migliorano i numeri.

## Agente 2 — Sessioni e fasce orarie

Oltre al blocco comune:

Studia **Sydney, Tokyo, Londra, New York** con orari UTC espliciti (leggili in
`motore_comune.py` / `ponte_minuti.py`, non inventarli). Confronta: trade solo dentro una
sessione, session open/close, rottura del session H/L, sovrapposizioni Londra-NY, e
«nessun filtro orario» come controllo. Usa M1/M5/M15. Almeno 500 configurazioni con seed
fisso. Salva `risultati/agente2_sessioni.json`, `agente2_metriche.csv`,
`agente2_report.md`. Riporta per sessione: trade, PF, DD%, DD giornaliero%, win rate.

## Agente 3 — Volume profile POC/VAH/VAL

Oltre al blocco comune:

Costruisci profili volumetrici **giornalieri e di sessione** dalle candele M1 (nb:
`LEGGIMI.md` dice che i buchi non si riempiono). Usa POC, VAH, VAL come: (a) livelli di
ingresso su ritest, (b) conferma di direzione, (c) filtro «prezzo sopra/sotto VAH/VAL».
Confronta con il profilo dell'app se serve (`ricerca_sweep` in sola lettura). Almeno 500
configurazioni su M5/M15/M30, seed fisso. Salva `risultati/agente3_profili.json`,
`agente3_metriche.csv`, `agente3_report.md`. Riporta se il profilo giornaliero o quello di
sessione dà più PF e meno DD.

## Agente 4 — Struttura, BOS, figure e tutti gli indicatori

Oltre al blocco comune:

Studio delle famiglie strutturali dell'app: **Valid BOS Pullback, No-Wick Retest,
Liquidity Sweep, Sweeps & IFVG, Trendline Liquidity, Complex H&S, Triangoli**, con le
modalità `insieme`/`dopo` e gli stop `candela`/`struttura`/`liquidita`. Usa i 5 timeframe
e rispetta la verità dell'app (il proprietario ha scelto l'app come riferimento per la
parità BOS). Almeno 500 configurazioni con seed fisso. Salva
`risultati/agente4_struttura.json`, `agente4_metriche.csv`, `agente4_report.md`.
Riporta quali regole dell'app reggono il walk-forward e quali no.

## Agente 5 — Money management e combo di indicatori

Oltre al blocco comune:

Ottimizza **rischio per operazione** (0,10 / 0,25 / 0,50 / 1%), **RR**, **break-even**,
**trailing**, **max 2 posizioni** e **gestione dopo perdita giornaliera**, con vincolo
challenge 5%/10%. Poi costruisci **combo** in cui un indicatore conferma l'altro
(per esempio liquidità + sessione + profilo, o struttura + FVG + POC): leggi i file degli
altri agenti presenti in `risultati/` e usa i loro segnali migliori. Almeno 500
configurazioni con seed fisso. Salva `risultati/agente5_combo.json`,
`agente5_metriche.csv`, `agente5_report.md`. Riporta la combo migliore per PF e quella
che massimizza la probabilità di passare la challenge.

## Agente 6 — Arbitro e report finale (da lanciare DOPO gli altri)

Oltre al blocco comune (ma NON fa nuovi backtest):

Leggi TUTTI i file `risultati/agente*.json`, `*.csv`, `*.md` e `COMUNICAZIONE.md`,
compresi gli agenti 7-12 multi-asset.
Produci:
- `risultati/TABELLE-STRATEGIE.md` — due tabelle: una per XAU/USD e una per ogni asset
  Forex/indice, ordinate per PnL netto € (obiettivo del proprietario) e con PF solo secondario,
  oltre a DD%, DD giornaliero%, win rate, R medio, trade, challenge; più una classifica finale
  «migliore strategia per asset»;
- `risultati/EQUITY.svg` — grafico unico da 10.000 € con euro, percentuale e area di
  drawdown (scrivi SVG a mano, senza matplotlib);
- `risultati/SCHEDA-TECNICA.md` — metodologia per ogni indicatore/famiglia, market keys,
  sessioni, profili POC/VAH/VAL, regole di ingresso/uscita e rischio;
- `risultati/PROPOSTA-APP.md` — elenco ordinato delle regole da implementare nel bot con
  parametri esatti, dichiarando che **nessuna modifica all'app è stata fatta**.
Controlla overfit: segnala strategie con meno di 50 trade, PF alto su un solo periodo e
combo che migliorano solo in replay ma non in live-sim. NON toccare app.html.

---

## REGOLA COMUNE AGGIUNTIVA PER GLI AGENTI 7-12 (multi-asset)

> Leggi `dati/MANIFESTO-MULTIASSET.json` e importa `from motore_multi_asset import backtest_asset`.
> Usa il `pip_size` dell'asset dal manifesto (0,0001 per la maggior parte dei Forex, 0,01 per JPY,
> XAU, XAG e indici). Costi: commissione 1,50 €/lotto + slippage 1 pip su ingresso e uscita.
> Se l'asset ha CSV storico 2025 e dati ponte 2026, addestra sul CSV e verifica sul ponte
> (fuori campione vero). Se ha solo il ponte 2026, fai walk-forward dentro quel periodo e
> dichiara il limite. Capitale 10.000 €, target 10%, limiti 5% giornaliero e 10% totale su
> capitale iniziale e massimo storico, **min 50 trade ma regola allentata: risultati molto buoni
> con meno trade sono ammessi se dichiarati «campione corto»**, **posizioni illimitate** (scegli tu
> esposizione e sizing), confronta replay e live-sim. Nessun ordine reale: il ponte è già
> stato letto in sola lettura dal preparatore dati.

## Agente 7 — EURUSD

Oltre alla regola comune multi-asset: studia **tutte le famiglie** (liquidità/IFVG, sessioni,
profili POC/VAH/VAL, struttura/BOS, figure) su EURUSD, con CSV 2025 + ponte 2026 come prova
fuori campione. Prova il maggior numero di configurazioni, seed fisso. Salva
`risultati/agente7_eurusd.json`, `agente7_metriche.csv`, `agente7_report.md` e aggiorna
`COMUNICAZIONE.md`. Riporta la migliore per PF, la migliore per DD e cosa cambia tra 2025 e 2026.

## Agente 8 — GBPUSD

Come agente 7 ma su **GBPUSD** (solo ponte 2026, walk-forward interno dichiarato). Salva
`agente8_gbpusd.*`, aggiorna `COMUNICAZIONE.md`, riporta numeri e limiti del periodo corto.

## Agente 9 — USDJPY

Come agente 7 ma su **USDJPY**, con attenzione al pip_size 0,01 e al comportamento in sessione
Tokyo. CSV 2025 + ponte 2026. Salva `agente9_usdjpy.*`, aggiorna `COMUNICAZIONE.md`.

## Agente 10 — AUDUSD e NZDUSD

Come agente 8 ma su **AUDUSD e NZDUSD** (ponte 2026), confronta le due valute oz. Salva
`agente10_oz.*`, aggiorna `COMUNICAZIONE.md`, riporta quale risponde meglio alle sessioni Sydney/Tokyo.

## Agente 11 — USDCAD, USDCHF, EURGBP

Come agente 8 ma su **USDCAD, USDCHF, EURGBP** (ponte 2026). Confronta i tre minor/cross e
salva `agente11_minor.*`, aggiorna `COMUNICAZIONE.md`, riporta la classifica per PF e DD.

## Agente 12 — EURJPY, GBPJPY, XAGUSD e indici US30/DJI/US500

Come agente 8 ma su **EURJPY, GBPJPY, XAGUSD, US30, DJI, US500** (ponte 2026, pip 0,01).
Confronta cross JPY, argento e indici; salva `agente12_cross_indici.*`, aggiorna
`COMUNICAZIONE.md`, riporta se gli indici seguono le stesse regole delle sessioni azionarie USA.

---

## REGOLA COMUNE PER GLI AGENTI 13-17 (nuovo obiettivo)

> Il proprietario ha cambiato obiettivo: **NON inseguire il Profit Factor alto**. Vuole
> **essere in profitto in euro**, con drawdown sotto controllo. Obiettivo di ottimizzazione:
> massimizzare il **PnL netto €** soggetto a DD totale ≤10% e DD giornaliero ≤5% sul capitale
> iniziale e sul massimo storico, challenge non saltata; almeno 50 trade, ma un risultato
> molto buono con meno trade può essere accettato se marcato «campione corto, validazione debole».
> Il PF si riporta solo come dato secondario. Regole NON rigide: usare livelli dinamici ricalcolati dal passato
> (ATR, range mobile, quantili, session H/L correnti), filtri di regime (volatilità, attività
> di sessione, andamento recente), gating dopo perdite e sizing adattivo. Niente prezzi fissi
> copiati da un altro periodo: furono la causa dei fill mancanti. Posizioni illimitate.
> Confronta SEMPRE replay e live-sim, con walk-forward. NON toccare app.html/sw.js/installer,
> ponte, Desktop, chiavi o file altrui. Scrivi solo file con il tuo numero in `risultati/`.

## Agente 13 — XAU/USD adattivo a regime

Applica la regola comune 13-17 a XAU/USD (CSV 2022-2025 + ponte 2026 fuori campione). Prova
regimi di volatilità ATR, range giornaliero/sessione, filtri di attività, sizing variabile e
pause dopo perdita. Massimo numero di configurazioni, seed fisso. Output `agente13_xau_adattivo.*`
e 2 righe in `COMUNICAZIONE.md`. Riporta PnL netto, DD, DD giornaliero, trade e PF secondario.

## Agente 14 — EURUSD/GBPUSD mean reversion adattiva

Come agente 13 ma su EURUSD e GBPUSD: livelli dinamici (Bollinger/quantili/ATR), sessioni con
orari corretti, completo ritorno alla media e gate di regime. Output `agente14_eu_gb_adattivo.*`.

## Agente 15 — JPY e cross dinamici

Come agente 13 ma su USDJPY, EURJPY, GBPJPY: ATR in pip JPY (0,01), sessione Tokyo/Londra,
breakout con livelli mobili e sizing adattivo. Output `agente15_jpy_adattivo.*`.

## Agente 16 — portafoglio multi-asset

Come agente 13 ma con PORTAFOLIO: combina segnali di più asset (XAU, EURUSD, GBPUSD, USDJPY,
US30, US500, XAGUSD) con capitale comune di 10.000 €, esposizione totale adattiva e
correlazione; obiettivo PnL netto positivo del portafoglio con DD≤10%. Output
`agente16_portafoglio.*`.

## Agente 17 — ricerca libera non rigida

Come agente 13 ma con ricerca creativa: annealing/genetico o campionamento con seme su
combinazioni non convenzionali (ingressi su rotture di range multi-TF, conferme incrociate,
uscita scalata dinamica, stop a profitto mobile). Obiettivo PnL netto €, non PF. Output
`agente17_ricerca_libera.*`.
