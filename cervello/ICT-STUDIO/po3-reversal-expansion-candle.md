# Studio ICT — PO3 (Power of Three): AMD dentro una singola candela HTF (colma una lacuna già nota)

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository. Nota: un commento sotto il post contesta la definizione (secondo
`quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md` l'utente c3.trading sosteneva
"Po3 isn't a trading model"); questo post dà comunque la definizione più dettagliata letta finora.

Fonte: instagram.com/ict/p/DbBFW1vivvp/, titolo vero "The beauty of PO3" (8 slide), pubblicato
il 20 luglio 2026, letto per intero il 2 dicembre 2026.

## 1. Definizione precisa: PO3 = AMD dentro una candela di timeframe superiore

"The Power of Three Inside a Higher Timeframe Candle": il punto centrale, non ancora chiarito
altrove nello studio, è che il ciclo Accumulation→Manipulation→Distribution non descrive
l'intera sessione o un range arbitrario, ma **le tre sotto-candele di timeframe inferiore che
compongono una singola candela di timeframe superiore**. Lo schema mostra una grande candela H4
(o simile) affiancata dalle candele più piccole che la "contengono": la prima piccola candela
rossa è Accumulation, la seconda (ribassista più marcata) è Manipulation, le candele verdi finali
sono Distribution.

**Perché serve**: questo chiarisce la relazione tra PO3 e AMD già nota — non sono solo lo stesso
concetto con nome diverso, PO3 specifica *a quale scala* applicarlo: alla composizione interna di
UNA candela HTF, non a un'intera sessione di mercato.

## 2. Elemento nuovo: Types of PO3 (due varianti con "manipolazione" di ampiezza diversa)

Lo schema mostra due varianti del pattern a 3 candele: nella prima la candela di manipolazione
(centrale, rossa) ha un corpo più piccolo e uno stoppino più lungo; nella seconda la
manipolazione è quasi assente/minima prima della distribuzione. Il post non etichetta
esplicitamente le due varianti con nomi propri nella slide, ma le mostra fianco a fianco come
"Types of PO3" — suggerendo che il grado di manipolazione (ampia vs minima) è una variabile del
pattern, non un dettaglio fisso.

## 3. Elemento nuovo: Reversal Expansion Candle

"Le candele di inversione spesso lasciano uno stoppino come prova che la liquidità è stata
presa." Concretamente: la candela che segna il minimo/massimo di un movimento (prima
dell'inversione) ha tipicamente uno stoppino lungo (coerente con il Rejection Block già coperto),
e la candela di espansione successiva (quella che segue, nella direzione dell'inversione) è la
"Reversal Expansion Candle" — la prima candela forte della nuova direzione, identificata come
riferimento operativo a sé.

## 4. Elemento nuovo: Protected Swing legato alla candela di Distribution

A differenza di `trailing-stop-loss-protected-swing.md` (che definiva il Protected Swing in
generale), qui la definizione è più specifica: "cerca un protected swing che forma lo stoppino
della candela di Distribution" — cioè il punto di riferimento per lo stop/Protected Swing è
proprio lo stoppino della candela che inizia la fase di Distribution nel ciclo PO3, non un
generico pivot strutturale.

**Perché serve**: questo collega esplicitamente due concetti già coperti separatamente
(Protected Swing e ciclo AMD/PO3) in un'unica regola operativa precisa — lo stop va ancorato allo
stoppino della candela di Distribution, non a un pivot qualsiasi.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Valutare una funzione `po3_su_candela_htf(candela_htf, candele_ltf_contenute)` che, data una
candela di timeframe superiore e le candele di timeframe inferiore che la compongono, etichetti
esplicitamente quali sotto-candele sono Accumulation/Manipulation/Distribution — e collegare il
Protected Swing/stop allo stoppino della candela di Distribution individuata, invece che a un
pivot generico.
