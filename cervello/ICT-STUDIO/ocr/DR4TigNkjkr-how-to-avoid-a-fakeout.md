# How to avoid a fakeout — chiusura del corpo, sweep HTF, entrata sul retest dell'FVG

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post pubblico della pagina
Instagram **@ict**, ID `DR4TigNkjkr`. Metodo: **embed del post (`/p/<id>/embed/captioned/`),
screenshot di ogni slide e lettura diretta dell'immagine**; avanzamento col pulsante
**"Avanti"** del carousel, numero totale di slide confermato confrontando l'URL
dell'immagine attiva a ogni passo. Nessuna immagine salvata nel repo.

Fonte: https://www.instagram.com/p/DR4TigNkjkr/ — **11 slide** lette per intero il 5
dicembre 2026 (la navigazione diretta su `/p/<id>/` risponde HTTP 429: metodo alternativo
usato, l'embed). Caption: «👁️ How to avoid a fakeout — Follow @ict For Real Trading
knowledge. #trading #ict #icttrading ictconcepts smc forex xᴀᴜᴜsᴅ bitcoin» — 13.587 like,
38 commenti. Data di pubblicazione: non ricavabile dall'embed (pagine dirette bloccate).

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «HOW TO AVOID / A FAKEOUT» — firma `@ICT`. Immagine: drago nero
  con occhio giallo, figura con cappello e spada, grafico in trasparenza.
- **Slide 2**: «MOST TRADERS / ENTER long at a RANDOM Break of Structure» — grafico con FVG
  e riquadro «Forced Buy» (ingresso forzato su una rottura casuale).
- **Slide 3**: «ONLY / for the price to COMPLETELY REVERSE» — il falso segnale si chiude e
  il prezzo inverte completamente.
- **Slide 4**: «SO HOW DO WE / AVOID THIS?» (domanda di passaggio, senza grafico).
- **Slide 5**: «FIRST / you need to wait for CANDLE BODY CLOSE» — confronto fra due
  riquadri: «1:24min left to close» (valutare mentre la candela è ancora aperta) e
  «5min Candle Close» (valutare solo a candela chiusa); entrambi mostrano l'FVG.
- **Slide 6**: «…WE CAN SEE / [IT] CLOSED with a WICK! It was a Liquidity Sweep!» — grafico
  con livello **BSL**, freccia e scritta «Rejections»: la candela chiude solo con il
  massimo oltre il livello, quindi era uno **sweep di liquidità**, non una rottura.
- **Slide 7**: «LOOK / at the left side of your Chart. In this case, it has taken out a
  HTF Liquidity» — grafico con **4H Liquidity**, **BSL** e **Market Structure Shift**:
  guardare a sinistra, sul timeframe superiore, la liquidità già spazzata.
- **Slide 8**: «ENTER / at the Retracement into an FVG and TARGET Nearest Liquidity» —
  scritta «SELL HERE!» con 4H Liquidity, BSL e FVG: entrata al ritracciamento sull'FVG,
  target sulla liquidità più vicina.
- **Slide 9**: «TAKE PROFIT HIT! / there it is!» — grafico con 4H Liquidity, BSL, FVG e
  «Equal Lows Liquidity»: il target viene preso.
- **Slide 10**: «FOLLOW @ICT / FOR MORE KNOWLEDGE» — chiusura.

*(Nota: la slide 6 è scritta in maiuscoletto spezzato nell'immagine: «[AS] WE CAN SEE /
[IT] CLOSED with a WICK!».)*

## Regole esplicite (come evitare il fakeout)

1. **Aspettare la chiusura del corpo della candela** (*candle body close*), non giudicare
   la rottura mentre la candela è aperta. Il confronto della slide 5 è esplicito: con
   «1:24 min left to close» la rottura sembra valida, a candela chiusa («5min candle close»)
   non lo è.
2. **Se la candela chiude solo con il wick oltre il livello** è una **liquidity sweep**
   (respingimento), non una rottura di struttura: «It was a Liquidity Sweep!».
3. **Guardare a sinistra sul timeframe superiore**: verificare se il prezzo ha già spazzato
   liquidità HTF (es. **4H Liquidity**) prima di considerare valida la rottura.
4. **Dopo lo shift, entrare al ritracciamento sull'FVG** (non sulla gamba), con
   **target sulla liquidità più vicina**.

## Invalidazioni

- **Rottura giudicata a candela ancora aperta** → falso segnale probabile.
- **Chiusura con solo wick oltre il livello** (corpo dentro) → sweep/respingimento, non
  rottura: l'ingresso long/random su break of structure è da scartare.
- **Nessuna liquidità HTF spazzata a sinistra** → il movimento non ha la conferma del
  timeframe superiore (la slide 7 la presenta come condizione del caso mostrato).
- **Ingresso non al ritracciamento** (entrata sulla gamba di displacement) → fuori modello.

## Timeframe / sessione

- **Timeframe citati**: candela da **5 minuti** come riferimento per la chiusura
  («5min Candle Close») e liquidità **4H** per il controllo a sinistra. Quindi coppia
  operativa: **valutazione su 5m, conferma su 4H**.
- **Sessione/killzone**: non dichiarata.

## Cosa misurare / come verificarlo

- **Metrica "wick vs corpo"** (già usata nel repo per sweep vs liquidity run): una
  candela con **corpo chiuso oltre** il livello = rottura; **solo wick oltre** con corpo
  dentro = sweep. Test dedicato: per ogni segnale di rottura, calcolare se il corpo chiude
  oltre il livello alla chiusura della candela.
- **Test "nessun giudizio a candela aperta"**: nessun segnale deve essere emesso prima
  della chiusura della candela di riferimento (5m). È il test più importante del post.
- **Test "liquidità HTF a sinistra"**: prima di uno short come nell'esempio, controllare
  che esista una liquidità 4H già spazzata a sinistra; misurare in quanti dei nostri
  segnali questa condizione è soddisfatta.
- **Test "target = liquidità più vicina"**: verificare che il target sia posto sulla
  liquidità più vicina (nell'esempio, gli «Equal Lows»), non a una distanza fissa.
- **Confronto con il file esistente** `liquidity-sweep-vs-liquidity-run.md`: qui la
  distinzione è declinata come *filtro antidefakeout* (chiudi col wick = sweep), con la
  conferma in più del timeframe superiore.