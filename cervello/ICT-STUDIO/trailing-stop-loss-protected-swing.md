# Studio ICT — Trailing dello stop loss: Protected Swing e range giornaliero residuo

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DedNPc_kv1f/, titolo vero "ICT Trailing Stop Losses" (7 slide),
pubblicato il 13 ottobre 2026, letto per intero il 1 dicembre 2026.

## 1. Il concetto base: il "Protected Swing" come ancora per lo stop loss

Il post introduce il termine "Protected Swing": è lo swing (massimo o minimo) che rimane intatto
dopo che il prezzo lo ha superato proseguendo nel trend — in pratica l'ultimo pivot strutturale
che non è stato ancora rotto in senso contrario. Lo stop loss va posizionato in corrispondenza di
questo swing, non a una distanza fissa in pip.

**Perché serve**: concettualmente è lo stesso oggetto che `swing_points()` già individua (massimi
e minimi strutturali), ma il progetto non ha oggi una funzione che etichetti esplicitamente
quale swing è "protetto" (cioè l'ultimo pivot valido da usare come riferimento per lo stop) man
mano che la struttura avanza.

## 2. Come si aggiorna: ogni nuovo Protected Swing sposta lo stop

Regola operativa: quando si forma un nuovo Protected Swing nella direzione del trade, lo stop si
sposta su quel nuovo livello (mostrato nello schema con tre step di SL che salgono insieme ai
minimi crescenti in un trend rialzista). È un trailing "a gradini" ancorato alla struttura, non
un trailing continuo a distanza fissa.

## 3. Elemento nuovo: la posizione precisa dentro lo swing — lo stoppino della candela HTF

Il punto più specifico del post: lo stop va messo non genericamente "sotto lo swing", ma
esattamente **allo stoppino della candela di timeframe superiore** in cui si trova lo swing
("My preferred Stop Loss location is the Higher Timeframe candle wick, where the structure
offers stronger protection"). Lo schema mostra la candela HTF (rossa/verde grande) che contiene
diverse candele LTF, e lo stop allineato all'estremo di quella candela HTF, non all'estremo delle
singole candele più piccole.

**Perché serve**: `analista_ict.py` non ha una funzione che leghi un livello di stop loss
all'estremo di una candela di timeframe superiore specifica (diversa dal semplice swing LTF) —
oggi lo stop, se calcolato, si baserebbe sugli swing rilevati sul timeframe in analisi, non su
quello superiore.

## 4. Elemento nuovo: quando NON conviene trail lo stop — il range giornaliero residuo (TTFM)

Questa è la parte più originale del post, legata al concetto "TTFM" (Time & Expected Range —
presumibilmente "Time Template For Market" o simile, non esplicitato per esteso nel post):

- **Se resta molto range giornaliero atteso da percorrere** (la fascia verde acqua nello schema è
  ampia e il prezzo è ancora lontano dal massimo/minimo atteso del giorno): ha senso trailare lo
  stop e lasciar correre il trade, perché il mercato ha ancora "spazio" per muoversi.
- **Se il range giornaliero atteso è quasi esaurito** (la fascia gialla stretta, prezzo vicino al
  massimo/minimo atteso): conviene invece **prendere profitto** piuttosto che continuare a trailare
  lo stop, perché il mercato potrebbe non avere più spazio per sviluppare il movimento previsto
  quel giorno — trailare in questa condizione rischia di farsi chiudere la posizione da un
  ritracciamento naturale di fine range invece che da un vero cambio di trend.

**Perché serve**: questo è un elemento che il progetto non ha affatto oggi — `analista_ict.py`
non calcola un "range giornaliero atteso" (basato ad esempio sulla media dei range storici, tipo
ATR giornaliero) né lo confronta con quanto range è già stato "consumato" dalla candela del
giorno in corso, per decidere se continuare a trailare o chiudere.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

1. Aggiungere un concetto esplicito di `protected_swing()` che tracci l'ultimo swing valido man
   mano che la struttura avanza, distinto dal generico `swing_points()`.
2. Valutare una funzione `range_giornaliero_residuo(candela_odierna, media_range_storico)` che
   confronti quanto range è già stato percorso nella giornata rispetto alla media storica, per
   dare un segnale "spazio ancora disponibile" vs "range quasi esaurito" — utile sia per decidere
   se trailare lo stop sia, più in generale, come filtro di rischio a fine giornata.
