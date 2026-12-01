# Studio ICT — AMD + CRT: il modello a tre fasi

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post della
pagina Instagram pubblica **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la
mia comprensione del concetto, riformulata per essere usata da `analista_ict.py`. Nessuna
immagine della pagina è stata salvata qui o altrove nel repository.

Fonte: instagram.com/ict/p/DexzpZZEu-w/, post "ICT AMD & CRT Setup" (3 slide, pubblicato
22 ottobre, letto per intero il 1 dicembre 2026).

## 1. Il modello "AMD + CRT" (candela di riferimento)

Questo post fonde due concetti già visti separatamente in questo studio — il ciclo AMD
(`sessioni-amd-market-bias.md`) e il CRT (Candle Range Theory, citato ma non spiegato in
`entry-models-fvg-ifvg-ob-breaker.md`) — in un unico schema a tre fasi applicato a una singola
candela di riferimento (CRT High/CRT Low = massimo/minimo di quella candela):

1. **Accumulation**: il prezzo stabilisce un range di trading definito (è la candela CRT stessa
   che si forma).
2. **Manipulation**: il prezzo spazza sopra il CRT High, prendendo liquidità, prima di invertire
   — esattamente il meccanismo del Judas Swing (`judas-swing.md`), qui nominato come fase
   "Manipulation" del ciclo AMD invece che con il nome Judas Swing.
3. **Distribution**: il prezzo rompe al ribasso con displacement, lasciando un Fair Value Gap.

**Perché serve**: questo post è la prova più esplicita, tra quelli letti finora, che AMD, Judas
Swing e CRT **sono la stessa idea raccontata con tre vocabolari diversi** (ciclo di mercato,
pattern di sessione, candela di riferimento). Per `analista_ict.py` questo significa che un
singolo rilevatore di sequenza ("sweep di un livello di riferimento → displacement opposto → FVG
residuo") coprirebbe concettualmente tutti e tre, invece di avere bisogno di tre implementazioni
separate — rafforza ulteriormente la priorità del futuro `setup_sequenziale()` già proposto in
`liquidity-premium-discount.md`.

## 2. L'entry model collegato

- **Entry Model**: aspettare che il prezzo ritracci nel Fair Value Gap ribassista lasciato dalla
  fase di Distribution, prima di considerare l'ingresso.
- La sintesi finale del post è la formula **Accumulation → Manipulation → Distribution**, identica
  all'acronimo AMD già descritto in `sessioni-amd-market-bias.md`.

**Perché serve**: conferma che l'FVG lasciato dal displacement (fase Distribution) è il punto di
ingresso standard in quasi tutti i modelli ICT letti finora (Judas Swing, FVG+Breaker, 4H Entry
Module, AMD+CRT) — l'FVG post-displacement è l'elemento più ricorrente di tutto lo studio fatto
finora, più ancora dell'Order Block puro. Da tenere presente se si deve dare un peso di priorità
agli oggetti già rilevati da `fvg_detector()` in una futura logica di scoring delle confluenze.

## Da notare: "what is CRT?" nei commenti

Un commento sotto il post chiede letteralmente "what is crt?" senza ricevere risposta
dall'autore della pagina — segnale che il termine CRT (Candle Range Theory) non è spiegato in
modo autonomo in nessuno dei post letti finora in questo studio, solo usato. Se si trova in futuro
un post dedicato per intero al CRT, va letto con priorità per completare questa lacuna.
