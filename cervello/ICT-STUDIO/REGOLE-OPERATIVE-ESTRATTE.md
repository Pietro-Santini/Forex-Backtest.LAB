# Regole azionabili emerse dallo studio ICT (estrazione slide)

Documento ponte: raccoglie solo regole VERIFICATE dalla lettura delle slide, con fonte.
Serve a non perdere il filo fra estrazione -> moduli analista -> ML -> backtest.

Stato: IN CORSO. Aggiornato man mano che gli OCR completano i blocchi.

## A. Regole con soglia/criterio esplicito (implementabili subito)

### A1. Ingresso ammesso solo DOPO lo sweep di BSL/SSL, con FVG e displacement
- Fonte: DSAXQ7tkk0W (12 gen 2026), slide "SSL / BSL LIQUIDITY GRAB":
  «wait for price to take out BSL/SSL. If it does not then we have no trade at that time.»
- Regola: se il prezzo NON toglie BSL/SSL (buy-side / sell-side liquidity), NON si entra.
- Da combinare con DR4TigNkjkr (vedi A2): il danno di entrare "a caso" al BOS.

### A2. Vietato entrare long/short a una rottura di struttura casuale
- Fonte: DR4TigNkjkr (24 dic 2025): «MOST TRADERS ENTER long at a RANDOM Break of Structure».
  Il grafico mostra il rettangolo-perdita molto piu' grande del rettangolo-guadagno (R sproporzionato).
- Regola negativa: un BOS senza sweep precedente e' scartato, perche' l R risulta sfavorevole.
- A1 + A2 = UN filtro unico, misurabile: sweep del BSL/SSL -> FVG + displacement -> ingresso.

### A3. Quattro forme distinte di sweep (da non confondere)
- Fonte: DTkaethjOPv (16 gen 2026):
  - liquidity sweep = wick of respect (solo il pennuto fuori)
  - liquidity run = body of disrespect (il corpo chiude fuori) - dichiarato NON sweep
  - order flow sweep = turtle soup
  - candle high/low sweep
- Impatto: il rilevatore `liquidity_sweep()` deve classificare il TIPO, non solo l'evento.

### A4. Tre zone da non confondere (OB vs Breaker vs Rejection)
- Fonte: DTht1I3Esat (15 gen 2026):
  - Order Block = candela di colore opposto prima del movimento
  - Breaker Block = la zona DOPO la rottura
  - Rejection Block = zona di respingimento
- Impatto: classificatori separati e tracciati, non un unico "order block".

### A5. Sette zone di imbalance, con l'unica soglia numerica del gruppo
- Fonte: DTaAqxTEuVX (12 gen 2026): FVG, FVG Fail -> Inverse FVG, SIBI/BISI, GAP,
  Volume Imbalance, Consequent Encroment con linea del 50%.
- Impatto: `consequent_encroachment()` = livello 50% della zona, prima soglia numerica certa.

### A6. Universal Models: tre famiglie per direzione del modello
- Fonte: DUTONp9ChOq (3 feb 2026):
  - IRL -> ERL = continuation
  - ERL -> IRL = retracement
  - ERL -> ERL = reversal
- Impatto: bias del giorno da esprimere come terna (internal/external range liquidity).

### A7. Judas Swing con fuso dichiarato 00:00-05:00 ora di New York
- Fonte: DUaw_iWEsNb (6 feb 2026).
- Nota aperta: il fuso cade dentro la sessione di Londra, mentre il testo parla del London
  high/low come base del range -> da verificare con il proprietario prima di codificare.

## B. Discrepanze aperte da NON risolvere a intuito
1. DUnr7ukkoqO (11 feb 2026) contiene DUE tabelle timeframe diverse nello stesso carousel
   (slide 4: M->1H, W->15M, D->5M, 4H->1M | slide 8: M->D, W->4H, D->1H, 4H->15m, 1H->5m, 15m->1m).
   La slide 8 coincide con la tabella gia' raccolta a ottobre: usare quella, ma la divergenza
   resta annotata.
2. DUaw_iWEsNb: il testo della slide "Bearish" contraddice il grafico (testo dice buyers /
   sopra l'Asian session high, il grafico mostra la trappola sopra l'apertura). Registrato:
   per il verso, il disegno e' fonte piu' attendibile del testo.

## C. Piano di integrazione (dopo OCR completi)
1. Consolidare `cervello/ICT-STUDIO/ocr/` in un indice unico: concetto -> file -> regola -> metrica.
2. Moduli analista a blocchi, stessa interfaccia e stessa tracciabilita' `fonte_post`:
   un modulo per concetto (sweep_classifier, zone_classifier, imbalance_zones,
   universal_model, judas_swing, liquidity_grab_entry). Registro unico on/off, costo misurato.
3. Primo candidato da implementare e testare: filtro A1+A2 (sweep BSL/SSL -> FVG + displacement),
   perche' e' l'unico con soglia e regola negativa esplicite.
4. ML: ogni decisione/posizione porta concetto, setup, timeframe, sessione, esito, motivo.
5. Backtest completo multi-timeframe (breve e lungo termine), due scene:
   conto libero e prop firm prudente. Report per concetto + strategia + timeframe con
   win rate, profit factor, expectancy R, drawdown, numero trade, periodo.
6. Promozione solo con evidenza: sotto campione minimo o aspettativa negativa = spento.
