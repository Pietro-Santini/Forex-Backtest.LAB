<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DUBA5bDkuNS-candle-range-theory-crt.md. DA RILEGGERE prima di farne una regola. -->

# Scheda CRT – Candle Range Theory  

## Concetto  
Candle Range Theory (CRT)

## Che cosa dice  
La teoria afferma che i massimi e i minimi di una candela di riferimento (mensile per lo swing) generano delle zone di premium e discount, cioè aree in cui opera lo Smart Money. Per identificare un ingresso bisogna attendere uno sweep: il prezzo deve toccare il massimo della candela di riferimento senza chiudersi al di sopra. Dopo lo sweep, si passa al timeframe giornaliero, si attende la rottura del punto basso della candela di sweep e infine si entra su FVG o Order Block. La struttura ad alta probabilità include sempre una Liquidity Sweep più un Market Structure Shift (LQS + MSS), mentre una struttura a bassa probabilità manca di entrambi.

## Timeframe  
Mensile → Daily

## Struttura di mercato  
- Candela di riferimento (mensile)  
- CRT High / CRT Low (linee orizzontali sui massimi/minimi della candela)  
- Sweep (movimento che punge il massimo senza romperlo)  
- Breakout (rottura del minimo della candela di sweep)  
- FVG  
- Order Block (OB)  
- Premium/discount  

## Proposta per renderlo misurabile  
Una condizione verificabile su candele potrebbe essere: la candela di sweep tocca la zona del CRT High ma chiude al di sotto (o al di sopra per il minimo), rispettando così il criterio “sweep, not break”. Successivamente, la rottura del minimo della candela di sweep deve avvenire con chiusrura al di sotto per confermare il breakout. Si potrebbe misurare la frequenza con cui tali pattern si presentano e portano a un riempimento dell’FVG o a una reazione dell’OB.

## Cosa il testo NON dice  
- Nessun dettaglio su dimensioni di posizione, stop loss, take profit o rapporto rischio/ricompensa.  
- Nessun riferimento a sessioni di mercato specifiche (es. Londra, New York, Asia).  
- Manca una definizione precisa di “quanto pulito” deve essere lo sweep o di “quante” candele seguono il breakout prima dell’ingresso.