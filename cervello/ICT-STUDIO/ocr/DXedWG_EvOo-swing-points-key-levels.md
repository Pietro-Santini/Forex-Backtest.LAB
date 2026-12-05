# Swing Points (Key Levels): come si individuano con tre candele e a cosa servono

Appunti originali (parole mie), letti il 5 dicembre 2026 dal post della pagina Instagram pubblica
**@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT), **10 slide**, pubblicato
**23 aprile 2026** (data da `../_BROWSER_BLOCCO_A.md`). Titolo/caption del post: «ICT Mastering swing
points is a game changer». **Estrazione per scansione immagine**: screenshot di ogni slide (1905x2540 px
dalla pagina embed del post) e lettura del testo dentro l'immagine. Nessuna immagine salvata nel repo,
nessun caption copiato, nessuna stringa cercata nel sorgente.

Fonte: https://www.instagram.com/p/DXedWG_EvOo/ — carousel di **10 slide** (il bottone "Avanti" scompare
dopo la decima; la scheda browser precedente ne contava 1 perché il testo era dentro le immagini),
slide 1..10 lette per intero il 5 dicembre 2026. **È il primo file del repository dedicato agli swing
point** (il tema era segnalato come "non isolato in un file").

## Testo delle slide (come appare nelle immagini)

- **Slide 1 (copertina)**: «SWING POINTS (KEY LEVELS)» — firma `@ICT`.
- **Slide 2 (indice)**: «TABLE OF CONTENT
  - Understanding Swing Points
  - How to Identify Them
  - How to Spot Swing Highs
  - How to Spot Swing Lows
  - Importance of Swing Points
  - Swing High Examples
  - Swing Low Examples».
- **Slide 3**: «UNDERSTANDING SWING POINTS
  - Swing points play a key role in trading as they help identify trend, structure, and reversals.
  - Price moves within ranges formed by swing highs and lows.
  - Knowing these levels is important before entering the market.»
- **Slide 4**: «HOW TO IDENTIFY THEM
  - Swing highs and lows are identified using a series of three candles.
  - With candles 1, 2, and 3:
  - Look at the highs to identify a swing high.
  - Look at the lows to identify a swing low.»
- **Slide 5**: «HOW TO SPOT SWING HIGHS
  - Swing High Criteria:
  - Candle 2 should have a higher high than candle 1 and candle 3
  - Candle 1 and 3 highs must be lower than candle 2»
  (note sul grafico: «Focus on the high of candle 1, 2, and 3», «Here green circle indicating the high of
  candle 1, 2, and 3», «High of candle 2 is our Swing High»).
- **Slide 6**: «HOW TO SPOT SWING LOWS
  - Swing Low Criteria:
  - Candle 2 should have a lower low than candle 1 and candle 3
  - Candle 1 and 3 lows must be higher than candle 2»
  (note sul grafico: «Focus on the **low** of candle 1, 2, and 3» (l'OCR ha letto "high", ma lo slide
  parla dei minimi e la nota successiva dice «indicating the low»), «Here green circle indicating the
  low of candle 1, 2, and 3», «Low of candle 2 is our Swing Low»).
- **Slide 7**: «IMPORTANCE OF SWING POINTS
  - Swing Low Role: Indicates a potential bullish shift in price.
  - Swing High Role: Indicates a potential bearish shift in price.»
- **Slide 8**: «SWING HIGH EXAMPLES — Swing Highs / Here red circles indicating the SWING HIGHS».
- **Slide 9**: «SWING LOW EXAMPLES — Swing Lows / Here green circles indicating the SWING LOWS».
- **Slide 10 (chiusura)**: «FOLLOW @ICT FOR MORE KNOWLEDGE».

## Regole operative

1. **Uno swing point è definito da tre candele, e la candella centrale è quella che conta**: swing
   high = la **candela 2 ha il massimo più alto** delle tre; swing low = la **candela 2 ha il minimo
   più basso**. È una definizione locale a 3 barre, non un algoritmo di frattalità con lookback.
2. **Criterio simmetrico, enunciato due volte per chiarezza**: «Candle 1 and 3 highs must be lower than
   candle 2» è la stessa cosa della prima condizione, scritta dal lato delle candele laterali (idem per
   i minimi). In pratica: **la candela centrale deve dominare** le due laterali.
3. **Cosa si guarda**: per i massimi si guardano gli **high** di candela 1, 2, 3; per i minimi i
   **low**. Il post lo sottolinea («Focus on the high…» / «…on the low…»): non i corpi, non le chiusure.
4. **Gli swing point sono "key levels"**: servono a identificare **tre cose insieme** — trend,
   struttura e reversal. Non sono solo supporti/resistenze: sono i mattoni con cui si legge la
   struttura.
5. **Range**: «Price moves within ranges formed by swing highs and lows» — il mercato si muove dentro
   intervalli delimitati da swing alti e bassi successivi.
6. **Ruolo direzionale**: uno **swing low** indica un **possibile passaggio al rialzo**; uno **swing
   high** indica un **possibile passaggio al ribasso**. Attenzione: il post dice "indica un possibile
   shift", non "garantisce".
7. **Prima di entrare serve conoscerli**: «Knowing these levels is important before entering the
   market» — la regola d'uso è: nessun ingresso senza avere identificato gli swing point rilevanti.
8. Convenzione dei colori del post: i **cerchi verdi** indicano i punti osservati (massimi o minimi
   delle tre candele), i **cerchi rossi** negli esempi indicano gli **swing high** confermati.

## Invalidazioni / cosa scarta

- **Candela 2 non dominante**: se candela 1 o 3 ha un massimo più alto (o un minimo più basso), la
  triade **non** produce uno swing point. È un criterio duro, senza eccezioni nel post.
- **Uguaglianza esatta**: il post dice «higher high»/«lower low» (strict). In caso di parità la
  regola non si applica: in laboratorio serve una regola esplicita (parità = esclusione, o tolleranza
  in tick).
- **Lettura sul corpo/chiusura**: il pattern richiede high/low, quindi uno swing identificato sulle
  chiusure non è quello del post.
- **Swing isolato fuori contesto**: un singolo swing point non è né trend né struttura; il post li
  presenta sempre in serie («ranges formed by swing highs and lows»).

## Timeframe / sessione

- **Nessun timeframe dichiarato** e **nessuna sessione**: la definizione è puramente locale (3 candele)
  ed è quindi valida su qualsiasi timeframe. È anzi il mattone più trasversale del blocco.
- Conseguenza pratica: uno swing point su M1 è uno swing point "vero" per la definizione ma
  semanticamente debole; il post non distingue. In laboratorio conviene misurare il peso di uno swing
  in base al timeframe (o all'intervallo che racchiude).

## Cosa misurare / come verificarlo

1. **Implementare la regola a 3 candele** e contare gli swing point prodotti su un anno di dati, per
   timeframe (M1/M5/M15/H1/H4/D1): quanti sono, e quanti sono "utili" (cioè toccati di nuovo dal
   prezzo).
2. **La variante "dominanza"**: misurare quante volte la candela 2 è dominante sia sugli high sia sui
   low (impossibile, ma verificare la simmetria) e come si comportano le triadi con parità.
3. **Il criterio con margine**: introdurre un margine (la candela 2 deve superare di almeno X) e
   vedere quanti swing point "meno rumorosi" si ottengono — il post non lo prevede, ma è la prima
   estensione naturale.
4. **Reazione agli swing point**: quanto spesso il prezzo, tornando su uno swing high/low confermato,
   reagisce? È il test del "key level".
5. **Swing point → struttura**: contare quanti shift di struttura (BOS/CHoCH) il codice rileva usando
  gli swing point così definiti, e confrontarli con una definizione a lookback più lungo (es. 5-10
  candele): quale produce strutture più pulite?
6. ** Difficoltà nota**: con 3 candele, su un mercato laterale si producono swing point a raffica;
   misurare la densità per timeframe per capire quando la definizione degenera.

## Collegamento ai moduli / altri studi

- `../liquidity-gerarchia-timeframe-e-sessione-asiatica.md`, `../mss-valido-quattro-criteri.md`,
  `../liquidity-sweep-and-run.md` — gli swing point come estremi da spazzare e come punti che
  delimitano i range.
- `../judas-swing.md`, `../london-open-model-killzone.md` — l'uso degli swing point dentro una
  sessione.
- `../liquidity-premium-discount.md` — il range fra swing high e swing low è il range su cui si misura
  premium/discount: questo file è la definizione degli estremi.
- `../ict-weekly-profiles.md` — gli swing point come segnaposto del profilo settimanale.
- **Nuovo**: è il primo file del repository che definisce lo swing point in sé (gli altri lo usano come
  dato acquisito).

## Limiti di questo appunto

- **10 slide, definizione minimale**: il post non parla di lookback, di conferma, di timeframe, di
  quanto "conti" uno swing, né di filtri.
- Gli esempi (slide 8-9) sono disegni con cerchi, non dati storici.
- Correzione OCR da segnalare: sullo slide 6 la prima nota dice (nota sul grafico) «high of candle» nel testo
  letto localmente, ma lo slide tratta dei **minimi** e la nota accanto conferma «low»: la regola è sui
  low.
- Verifica visiva fatta sugli slide 5 e 6 (quelli con i criteri); gli altri letti con OCR locale e
  controllati a campione.