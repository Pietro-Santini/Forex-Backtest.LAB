<!-- scheda proposta dal terzo (FreeLLMAPI), modello poolside/laguna-xs-2.1, da DTu_eCukjqS-olhc-ohlc-step-by-step-guide.md. DA RILEGGERE prima di farne una regola. -->

## Concetto
Candele di rifiuto (rejection candles)

## Che cosa dice
Le candele di rifiuto segnano la fine di un movimento espansivo. Questa applicazione vale sia per le candele rialzisti sia per quelle ribassisti. Un segno distintivo è la chiusura all'estremo opposto rispetto all'ombra dominante, indicando un rifiuto del prezzo da una zona chiave. Queste candele si distinguono anche per le ombre lunghe a entrambi i lati, tipiche di un movimento interno di consolidamento prima del rimbalzo o della conclusione di un'espansione.

## Timeframe
1D

## Struttura di mercato
Candela giornaliera con movimento 15m all'interno, ombre (wick), chiusura, massimo, minimo, apertura

## Proposta per renderlo misurabile
Si potrebbe controllare se la chiusura della candela giornaliera si trova entro una percentuale specifica dall'estremo opposto rispetto all'ombra dominante (ad esempio, la chiusura è entro il 20% del range della candela dall'estremo opposto rispetto a quello che ha spinto il rifiuto), identificando un range di puro rifiuto. In alternativa, si potrebbe verificare che l'ombra superiore o inferiore superi un certo numero di ticks rispetto al corpo principale, con la chiusura che rientri in un intervallo specifico rispetto all'estremo opposto.

## Cosa il testo NON dice
Serve una soglia numerica precisa per determinare la percentuale o i tick che distinguishono una candela di rifiuto da una normale candela direzionale, e bisognerebbe specificare il contesto di entry o exit (livelli di stop, target) perché la struttura si applichi efficacemente in un piano di trading.