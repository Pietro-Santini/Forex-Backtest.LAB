# Studio ICT — Modello LRD (Liquidity Raid & Displacement)

Appunti scritti il 4 dicembre 2026, con parole mie, dopo aver letto il post Instagram pubblico
**@ict** (ID `DWRNdIxEoGB`, ~24-25 marzo 2026, titolo "ICT LRD Model (Liquidity Raid & Displacement)")
tramite fetch testuale. **Non sono copie di caption o immagini**. Il video/slide non è leggibile
dal fetch testuale: la nota formalizza il modello a partire dal nome e dalla sequenza già coerente
con altri materiali ICT dello studio, segnando i limiti.

## Fonte
- ID: `DWRNdIxEoGB`
- Data: ~25 marzo 2026
- Titolo: "ICT LRD Model (Liquidity Raid & Displacement)"
- URL: https://www.instagram.com/p/DWRNdIxEoGB/

## Concetto
LRD denomina una sequenza in due fasi: prima il mercato preleva liquidità oltre un livello ovvio
(raid), poi si muove con energia nella direzione opposta lasciando un displacement. Il raid è la
"scusa" che raccoglie stop/ordini; il displacement è la prova che la mano forte è entrata.

## Regole operative (sequenza)
1. **Identifica la liquidità**: minimo/massimo precedente, equal highs/lows, range evidente.
2. **Attendi il raid**: il prezzo buca quel livello (sweep) ma non deve consolidare oltre.
3. **Cerca il displacement**: ritorno deciso attraverso il livello con candela impulsiva e/o FVG.
4. **Ingresso**: sul ritorno nel POI creato dal displacement (FVG/OB) nella direzione del move.
5. **Stop**: oltre l'estremo del raid; **target**: liquidità opposta / pool successiva.

## Invalidazione
- Il prezzo supera il livello e continua a consolidare/espandere oltre (non è raid, è breakout reale).
- Nessun displacement dopo il raid (movimento lento, nessun FVG) → setup scartato.
- Raid contro il bias HTF senza conferma strutturale.

## Timeframe / sessione
- Non specificati nel testo estratto. Coerente con uso multi-TF: HTF per il livello di liquidità,
  LTF per confermare raid+displacement. Meglio durante killzone Londra/NY.

## Cosa misurare
- Distanza del raid oltre il livello (quanto "profondo" deve essere per essere valido).
- Presenza/ampiezza FVG dopo il raid come proxy di displacement.
- Win rate LRD vs semplice sweep senza displacement.

## Collegamento moduli esistenti
- `modelli-multi-timeframe-cisd-reversal-entry.md` (già cita "liquidity raid" come STEP 2; LRD è la stessa sequenza nominata come modello).
- `liquidity-traps-e-daily-bias.md`, `liquidity-model-stop-losses.md`.
- `fvg-livelli-fill-ce-iofed.md` (POI da FVG post-displacement).
- `crt-daily-m15-chiusura-nel-corpo.md` (CRT affine: sweep/manipolazione + espansione).
- `analista_ict.py`: composizione `liquidity_sweep()` + verifica displacement (`fvg_detector()` / range impulsivo) + entry su POI.

## Limiti
- Contenuto visivo (video/slide) non disponibile via fetch testuale; i dettagli operativi fini (esempi, TF consigliati) non sono verificabili.
- "LRD" qui è trattato come nome della sequenza raid→displacement già nota; non aggiunge regole nuove misurabili senza le slide.
- Rischio di sovrapposizione terminologica con CRT/Po3/Turtle Soup: usare come etichetta di sequenza, non come edge separato senza test.
