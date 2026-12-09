<!-- scheda proposta dal terzo (FreeLLMAPI), modello nvidia/nemotron-3-ultra-550b-a55b, da DU3FqroEuwF-finding-best-order-blocks-in-3-steps.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Selezione degli Order Block ad alta probabilità tramite tre filtri cumulativi (provenienza da PD Array, FVG residuo, assenza di FVG su timeframe superiore).

## Che cosa dice
Il post descrive un metodo in tre passaggi per identificare gli Order Block più affidabili: prima si verifica che l'OB nasca da una PD Array preesistente come un FVG, poi si controlla che la gamba che crea l'OB lasci dietro di sé un Fair Value Gap, infine si accerta che su qualsiasi timeframe superiore non vi sia un FVG aperto sopra o sotto l'OB. I tre criteri devono essere soddisfatti contemporaneamente perché l'OB sia considerato valido. Il testo specifica che si tratta solo di selezione, non di esecuzione o gestione del rischio. La verifica del terzo filtro richiede di guardare a un timeframe qualsiasi superiore a quello operativo.

## Timeframe
Il lavoro si fa sul lower timeframe, ma il filtro 3 si verifica su un timeframe superiore qualsiasi («any timeframe above the timeframe the OB is on»); il post non nomina una coppia fissa (nessun M15/H1 dichiarato).

## Struttura di mercato
Order Block, Fair Value Gap (FVG), PD Array (Premium/Discount Array, vecchi OB, FVG), timeframe superiore.

## Proposta per renderlo misurabile
Si potrebbe etichettare ogni OB rilevato sul timeframe operativo e verificare: (a) se la sua gamba di origine interseca una PD Array precedente (es. FVG storico); (b) se la stessa gamba lascia un FVG non riempito alla formazione; (c) se su un timeframe superiore definito (es. il successivo standard) esiste un FVG aperto sopra/sotto il livello dell'OB. Un OB è "validato" solo se (a) e (b) sono veri e (c) è falso.

## Cosa il testo NON dice
Quale timeframe operativo usare (M5, M15, H1…), quale timeframe superiore controllare per il filtro 3 (il successivo, due livelli su, HTF fisso), definizione precisa di "PD Array precedente" (quali tipi oltre a FVG), regole per confermare che l'OB "regge" (chiusura candela, reazione pip, tempo), gestione dello stop loss, target, killzone o bias di sessione, metriche storiche di win-rate o expectancy per gli OB filtrati vs non filtrati.