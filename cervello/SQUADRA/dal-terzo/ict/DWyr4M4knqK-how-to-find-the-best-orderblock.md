<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DWyr4M4knqK-how-to-find-the-best-orderblock.md. DA RILEGGERE prima di farne una regola. -->

## Concetto  
Best Order Block (qualità)

## Che cosa dice  
Gli Order Block di qualità devono includere uno spostamento netto dopo un sweep di liquidità, un Fair Value Gap vicino alla zona OB, un’origine da un PD Array precedente e l’assenza di livelli non mitigati sopra o sotto sull’higher timeframe. Lo spostamento deve essere immediato e appuntato, non graduale, per mantenere la forza dell’OB. Il Fair Value Gap deve essere posizionato correttamente rispetto alla direzione dell’OB: un FVG dell’HTF sulla posizione errata esclude lo setup. Tutti questi elementi devono allinearsi con il bias direzionale del 4H.

## Timeframe  
4H, 1H, 15M, 3M, 1M

## Struttura di mercato  
liquidità (sweep), order block, Fair Value Gap (FVG), PD Array, higher timeframe (HTF)

## Proposta per renderlo misurabile  
Un OB è "di qualità" se si verifica una candela di breakout (dopo lo sweep) che chiude al di sopra o al di sotto della media del range della precedente 3-5 candele, con un FVG che entra entro un terzo del range dell’OB e un PD Array che mostra un’area di rifiuto precedente con almeno 2 cancellazioni consecutive. La condizione "nessun livello non mitigato" può essere controllata verificando l’assenza di swing high/low non superati entro due sessioni oltre l’OB.

## Cosa il testo NON dice  
Non specifica chei di mercato o orari precisi per lo sweep né fornisce soglie numeriche per "vicino" (es. ATR, percentuale del range) o per "troppo tempo" prima dell’inversione.