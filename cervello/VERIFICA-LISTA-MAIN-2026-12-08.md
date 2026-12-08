# Verifica della lista main, punto per punto — 8 dicembre 2026

Il proprietario: «secondo me sono state fatte cose magari sbagliate che dovrebbero essere
riviste». Questa e' la verifica, fatta con un criterio solo: **una cosa e' FATTA se il codice c'e'
E fa quello che il punto chiedeva**. Una funzione con un nome somigliante non basta; un banco che
verifica la stessa formula del codice non verifica niente.

Lavoro diviso in tre blocchi, uno per subagente, in sola lettura.

---

## Blocco UI e grafico — fatto

| Punto | Dichiarato | Verdetto | In una riga |
|---|---|---|---|
| 56 Fibonacci estensione | APERTO | **PARZIALE, con formula SBAGLIATA** | Il prezzo delle estensioni non torna con la figura del proprietario |
| 57 Etichette sui disegni | APERTO | FATTO ma scoperto | Il codice c'e', nessun banco muove pan e zoom |
| 58 Testo libero toolbar | APERTO | **FATTO E COPERTO** | Basta aggiornare lo stato |
| 65 DXY | APERTO | **FATTO E COPERTO** (lato Python) | Conferma a punti, non un blocco: giusto cosi' |
| 66 Disegni su pagine duplicate | "FIX APPLICATO, 1/1 PASS" | **PARZIALE** | Il banco non prova la riapertura, che e' il punto |
| 50 Performance grafico | IN CORSO, 4/4 PASS | PARZIALE | Memoizzazione testata, guadagno reale mai misurato |
| 34A Sfarfallio posizioni | FIX APPLICATO | FATTO, coperto a meta' | La causa segnalata non e' mai stata riprodotta |
| 34C Scroll | FIX APPLICATO | **FATTO E COPERTO** | Coerente |

### Il difetto piu' grave: punto 56, la formula delle estensioni di Fibonacci

Il proprietario aveva dato i numeri della sua figura: A = 4564,117 e B = 4347,140, con
**1.618 = 4213,049** e **2.618 = 3996,072**.

- Con `A + (B - A) * r` i conti tornano con la figura: 1.618 da' 4213,05 e 2.618 da' 3996,07.
- Il codice (`app.html:12874`) per r > 1 usa invece `B + (B - A) * r`. Con 1.618 ottiene 3996,07,
  cioe' il valore che nella figura appartiene a **2.618**; con 2.618 ottiene 3779,09, che nella
  figura non esiste affatto.

Quindi ogni livello di estensione e' **spostato di un gradino**. Non e' un errore di
arrotondamento: e' la formula.

**Perche' nessuno se n'era accorto, ed e' la parte che insegna di piu'.** Il commento nel codice
dice che la formula e' «verificata sul suo esempio». Non lo e': il banco
(`fib_estensione_e_testo.test.mjs:218`) calcola l'atteso **con la stessa formula del codice**, e
non contiene da nessuna parte i numeri della figura. E' un test **circolare**: conferma che il
codice fa quello che fa, non che faccia la cosa giusta. Un test cosi' resta verde anche dopo aver
corretto il difetto, purche' si cambi anche l'atteso - cioe' non protegge niente.

Da qui la regola 24 (vedi `REGOLE.md`).

### Gli altri scostamenti fra dichiarato e realta'

- **Punto 66**: la lista dichiara provato il giro completo («riappare su main/PIP dopo
  riapertura», disegno condiviso e non condiviso). Il banco vero, 40 righe, crea UN rettangolo in
  un formato che non e' quello dell'app e controlla solo che finisca nella chiave di backup.
  Riapertura, ripristino e caso main **non esistono nel test**.
- **Punto 34A**: lo sfarfallio segnalato dal proprietario non e' mai stato riprodotto. La lista
  stessa ammette che con dati invariati il codice *prima* del fix gia' faceva zero modifiche. I
  tre banchi provano «nessun cambio» e «cambia il prezzo»: nessuno prova l'inserimento o la
  rimozione di una riga a meta', che e' l'unico caso che il fix tocca. Il banco **non distingue
  il codice prima del fix da quello dopo**.
- **Punto 50**: il «4/4 PASS» e' vero, ma il profilo di partenza (4 s, 9,8 s di scripting, 794
  letture) e' un numero riportato nella lista, non una misura ripetibile nel repo. Il guadagno
  dopo il fix non e' mai stato misurato.
- **Punto 65**: dichiarato «17/17 verdi», il log dice **16 passed, 1 skipped**. Il modulo inoltre
  da' solo punti al punteggio: se «aperture» voleva dire anche l'apertura dentro l'app, li' il
  DXY non e' usato.
- **Punti 56, 57, 58, 65**: risultano **APERTO** nella lista mentre il codice esiste (e per 58 e
  65 esiste anche il banco verde). La lista non riflette lo stato reale, in entrambe le
  direzioni.

### Cosa si riapre, e cosa si chiude

**Da riaprire con lavoro tecnico vero**
1. **56** — correggere la formula e riscrivere il banco con i numeri della figura. Prioritario:
   e' un numero sbagliato mostrato sul grafico.
2. **66** — scrivere il banco del giro completo: disegno su duplicata, chiusura, riapertura di
   main e della duplicata, disegno presente. Sia condiviso sia non condiviso, nel formato vero.
3. **57** — serve il banco che muove pan e zoom e verifica che il testo segua il disegno.
4. **34A** — riprodurre la causa, o un banco con inserimento e rimozione a meta'.
5. **50** — misurare davvero prima e dopo.

**Da chiudere, senza lavoro tecnico**: 58 e 65 (per 65, correggere «17/17» in «16 passed, 1
skipped»), 34C gia' coerente.

---

## Blocco ordini e trading — fatto

### IL DIFETTO PIU' GRAVE DI TUTTA LA VERIFICA: i limiti della challenge non esistono sulla strada del browser

L'8 dicembre, commit `fd2b5b6`, ho scritto «I limiti del conto FTMO non esistevano» e li ho
messi. **Li ho messi su una strada sola.** La verifica mostra che le aperture che partono
dall'applicazione non li incontrano mai:

- `regole_challenge.py` e' importato **solo** da `esecutore_demo_live.py` (righe 123-135, usato a
  1922 e 2216).
- `installer_build/build/bridge.py` **non lo importa affatto**. Le rotte che aprono
  (`/order/market` 6390, `/order/market/batch` 6436, `/order/pending` 6797) non controllano
  drawdown, tetti o rischio.
- In `app.html` la strada dell'apertura automatica - `fblPuoAprireSulConto` (22786) → porta unica
  (22850-22925) → `placeRealMt5Order` - non contiene nessun controllo di challenge o drawdown.
  `fblPuoAprireSulConto` applica tre cose sole: il master di emergenza, l'interruttore
  dell'indicatore e, **solo sul conto reale**, i tetti fissi `FBL_REALE_MAX_APERTE=2` e
  `FBL_REALE_MAX_PERDITE_GIORNO=3`.

E qui sta il punto che rende la cosa pericolosa invece che solo incompleta: **per
l'applicazione un conto FTMO e' un conto demo.** `mt5AccountInfo.reale === false`, quindi passa
da `bosPuoAutoAprireDemo`, che non guarda nessun limite - nemmeno quando la modalita' del bot e'
«challenge». Perfino l'unico tetto che arriva al browser, `maxPosizioniAperte`, viene copiato in
un profilo (44472) e poi non letto da nessuna apertura. Il controllo sul drawdown che esiste nel
browser (`triggerPropFirmViolation`, 7919-7932) segna la violazione **dopo**.

Tradotto: con le aperture accese, il bot dentro l'app puo' aprire su FTMO **senza che nessun
limite giornaliero lo fermi**. Oggi non succede solo perche' le aperture automatiche sono spente
(`master=false`), cioe' per una scelta del proprietario, non per una guardia.

**Secondo difetto, stessa famiglia.** La guardia dell'apritore unico e' una lista di rifiuto di
prefissi (`FBL-ANA`, `FBL-Py`, `Sweeps`). `apertura_live_coda.py:968` manda ordini con commento
`FBL-PB5A-…`: **passa la guardia** e non usa `regole_challenge`. Ha solo una verifica «conto
demo», che su FTMO e' vera. Non risulta chi lo lanci, ma e' un secondo apritore possibile.

**La correzione giusta non e' aggiungere un controllo nel browser.** E' metterlo **nel ponte**,
dove passano tutte le strade: la stessa ragione per cui la guardia dell'apritore unico sta li'
(regola 16). Un controllo nel browser lascerebbe scoperte le altre vie, e domani ne nascera' una
terza.

### Il resto del blocco ordini

| Punto | Dichiarato | Verdetto |
|---|---|---|
| 0 (causa di fondo, letture MT5 serializzate) | FATTO, «da pubblicare» | **FATTO E COPERTO**, ed e' gia' pubblicato: la lista e' vecchia |
| 0-ter (ordini dal tablet) | FATTO E APPLICATO | FATTO E COPERTO nel repo; il server non e' verificabile da qui |
| 0-quater (ponte congelato) | CURATO | **PARZIALE**: il custode «a 6 minuti» non esiste nel codice, i «240 s» sono solo un commento |
| 0-quinquies (ordini grafico e bot) | IN CORSO | **FATTO E COPERTO**: la lista e' ferma |
| 0-sexies (registro invii) | IN CORSO | **FATTO E COPERTO** per gli ordini nuovi, non per i 20 vecchi |
| 59 (popup conferma) | IN CORSO | **FATTO E COPERTO**, 4 prove verdi eseguite |
| 64 (chiusura a ridosso) | APERTO | PARZIALE: «prima del cambio sessione» c'e', ma la soglia 0,6 e' una costante **e il banco la congela** |
| 60 (sessioni, orari, notizie) | APERTO | PARZIALE: il filtro notizie lato Python **non ha nessun banco**, e la porta unica del browser non controlla le notizie |
| 3, 4, 5 | FATTO E TESTATO | FATTO E COPERTO nel repo; restano da confermare sul PC |

---

## Blocco registro R01-R24 e analista — fatto

L'inventario Ω.5 della lista e' **sistematicamente piu' generoso della realta'**. Undici
etichette su ventiquattro vanno abbassate. Le cinque che contano:

1. **R12 (APRI / NON APRI / ATTENDI)** - dichiarato PARZIALE, in realta' il cervello **non decide
   quasi mai**: viene chiamato solo dentro `if stessa_dir` (esecutore 1612), cioe' soltanto se
   c'e' gia' una posizione nello stesso verso. Nel caso normale - nessuna posizione aperta - non
   viene interpellato. E riceve tre valori **fissi**: `news_rischio=False`, `sessione_ok=True`,
   `confidenza_minima=0.0`. `ATTENDI` non esiste in nessun file del progetto.
2. **R23 (invalidazioni, BE, trailing)** - dichiarato ESISTE. `decidi_gestione` del cervello e'
   **decorativo**: il suo risultato aggiunge una stringa al motivo e non cambia l'azione
   (controllo_posizioni_live 1262-1283).
3. **R05/R19 (autoapprendimento)** - dichiarato PARZIALE con «641 letture». Il file letto 641
   volte e' `PARAMETRI_STRATEGIA.json`, che oggi contiene `{"parametri": {}}`: 62 byte. La soglia
   per imparare e' 30 operazioni per gruppo e le chiuse totali sono 27. **L'apprendimento non ha
   mai cambiato una sola decisione.**
4. **R10/R15 (volumi, imbalance)** - dichiarato ESISTE con limite. `VOLUMETRIA_LIVE.json` e' uno
   scheletro del 4 dicembre con `"asset": {}` e `completato: false`. Nessun decisore lo legge.
5. **R16 (notizie)** - dichiarato ESISTE. L'esecutore, quando `/news` tace, **non blocca**: nel
   codice il comportamento e' chiamato «fail-safe», ma e' fail-open. Un nome che dice il
   contrario di quello che fa e' peggio di nessun nome.

**Gusci vuoti trovati** (codice che esiste ma non fa il lavoro): `VOLUMETRIA_LIVE.json` vuoto,
`PARAMETRI_STRATEGIA.json` vuoto, `decidi_gestione` che non cambia l'azione, il target
dell'analista che apre fissato a `entry ± 2 × rischio` invece di essere calcolato sui livelli,
un ramo di `guardie_stop_rr` mai raggiungibile coi parametri attuali, `timeframe_segnale` a
`None` in **68 posizioni su 68** - che da solo rende impossibile qualunque misura per timeframe.

**Dove invece la lista e' troppo SEVERA**, e va corretta in meglio: il punto 63 (analista
modulare) e' sostanzialmente fatto - 18 concetti, registro, interruttori, costo misurato per
concetto; R11 dice «l'assorbimento non esiste» ma esiste (`app.html:61009`) e i banchi del
footprint sono piu' di dieci.

---

## Il quadro, in tre righe

1. **La lista non e' una fotografia dello stato**: sbaglia in entrambe le direzioni. Cose
   dichiarate aperte sono finite e coperte (58, 65, 59, 0-quinquies, 0-sexies, 0); cose
   dichiarate fatte non reggono alla prova (56, 66, 34A, R12, R23, R05).
2. **Il difetto grave e' uno e riguarda i soldi**: i limiti della challenge non coprono la
   strada del browser. Va curato nel ponte, non nel browser.
3. **Il filo comune dei difetti non e' la fretta, e' il modo di provare**: un banco circolare
   (56), un banco che congela proprio la costante da togliere (64), un banco che non distingue
   il prima dal dopo (34A), un file vuoto letto 641 volte senza che nessuno guardi dentro
   (R05). Il codice c'era quasi sempre. A mancare era la prova che facesse la cosa giusta.
