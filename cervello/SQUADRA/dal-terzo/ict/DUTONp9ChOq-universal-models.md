<!-- scheda proposta dal terzo (FreeLLMAPI), modello nvidia/nemotron-3-ultra-550b-a55b, da DUTONp9ChOq-universal-models.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Universal Models (MXM / Market eXtension Models) — classificazione dei movimenti di prezzo in tre modelli universali basati su IRL/ERL e Premium/Discount.

## Che cosa dice
Il framework identifica tre unici modelli di comportamento del prezzo validi su ogni sessione, coppia e timeframe: Continuation (IRL → ERL), Retracement (ERL → IRL) e Reversal (ERL → ERL). Ogni modello descrive il percorso della liquidità: dalla liquidità interna verso quella esterna per la continuazione, il ritorno dalla liquidità esterna a quella interna per il ritracciamento, e il fallimento della continuazione con cambio di struttura verso l'ERL opposto per l'inversione. La regola operativa invariante è che fuori da uno di questi tre modelli non si entra a mercato. La lettura della direzione si fa attraverso l'array Premium/Discount: la continuazione va verso il discount, il ritracciamento riporta dal premium verso l'interno.

## Timeframe
non è nel testo

## Struttura di mercato
IRL (Internal Range Liquidity), ERL (External Range Liquidity), Premium/Discount Array (POP), Range High, Range Low, Market eXtension Models (MXM), struttura di mercato (cambio di struttura per il reversal).

## Proposta per renderlo misurabile
PROPOSTA: etichettare ogni gamba di prezzo verificando se origina da un livello IRL o ERL e se termina sul livello IRL/ERL previsto dal modello (ERL per continuation, IRL per retracement, ERL opposto per reversal). PROPOSTA: richiedere un cambio di struttura confermato (break of structure) dopo il tocco dell'ERL per validare il modello Reversal, altrimenti riclassificare come Continuation.

## Cosa il testo NON dice
Quale timeframe specifico usare per la classificazione (né timeframe di esecuzione né di contesto). Come definire算法icamente i confini del range (Range High/Low) e i livelli IRL/ERL (equal highs/lows, swing, session high/low). Quali criteri precisi costituiscono il "cambio di struttura" per il modello Reversal (numero di candele, close oltre livello, displaced move). Stop loss, target, size, killzone o orari di ingresso. Metriche di performance attese (win rate, R:R) per ciascun modello. Come gestire i casi in cui il prezzo staziona nel range senza raggiungere né IRL né ERL.