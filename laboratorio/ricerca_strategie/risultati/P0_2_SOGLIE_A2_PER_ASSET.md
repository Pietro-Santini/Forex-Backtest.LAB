# P0-2 - La soglia A2 unica di 20 pip non regge su piu' di un asset

Generato il 2026-12-08T13:37:50.192778+00:00. Conto misurato: **FTMO-Demo 1515430247** (demo), broker FTMO.
Fonte: `GET :8001/symbol-check` e `/history` (M15 e M1, 60 candele, ATR 14).

## Il risultato in una riga

La soglia unica di 20 pip vale fra lo 0,1% dell'ATR M15 (BTCUSD) e il 424% (USDJPY): un fattore 4000 fra l'asset dove non filtra niente e quello dove non passa niente.

## La misura

| asset | pip_size usato | da dove | 20 pip in prezzo | ATR(14) M15 | 20 pip come % di ATR |
| --- | ---: | --- | ---: | ---: | ---: |
| BTCUSD | 0.01000 | ricaduta sul point | 0.20000 | 217.76071 | **0.1%** |
| US30.cash | 0.01000 | ricaduta sul point | 0.20000 | 47.11071 | **0.4%** |
| GER40.cash | 0.01000 | ricaduta sul point | 0.20000 | 27.75000 | **0.7%** |
| XAUUSD | 0.01000 | manifest | 0.20000 | 7.28857 | **2.7%** |
| USOIL.cash | 0.00100 | ricaduta sul point | 0.02000 | 0.37650 | **5.3%** |
| AAPL | 0.01000 | ricaduta sul point | 0.20000 | 0.73786 | **27.1%** |
| DXY.cash | 0.00100 | ricaduta sul point | 0.02000 | 0.04800 | **41.7%** |
| AUDUSD | 0.00001 | ricaduta sul point | 0.00020 | 0.00048 | **42.1%** |
| XAGUSD | 0.01000 | manifest | 0.20000 | 0.16393 | **122.0%** |
| GBPUSD | 0.00010 | manifest | 0.00200 | 0.00075 | **267.9%** |
| EURUSD | 0.00010 | manifest | 0.00200 | 0.00059 | **337.3%** |
| USDJPY | 0.01000 | manifest | 0.20000 | 0.04714 | **424.2%** |

Letta cosi': sotto il 5% la soglia non filtra praticamente nulla, sopra il 100% non
lascia passare nulla. Nessuno dei dodici asset sta in una fascia utile per tutti.

## Difetti trovati

- PIP_SIZE_MANIFEST (analista_ict.py riga 50) contiene 7 asset e NON contiene i nomi del broker FTMO: US30.cash, GER40.cash, USOIL.cash, BTCUSD, DXY.cash, AAPL, AUDUSD. Per questi pip_size() ricade su 10^-digits, che e' il POINT e non il pip.
- Conseguenza misurata su AUDUSD: pip_size 0,00001 contro 0,0001 di EURUSD, cioe' dieci volte piu' piccolo per due coppie forex identiche nella struttura. La soglia in pip vale dieci volte meno su AUDUSD che su EURUSD, senza che nessuno l'abbia deciso.
- guardie_stop_rr_test.py usa XAUUSD pip_size=0,1 mentre PIP_SIZE_MANIFEST dichiara 0,01: due definizioni diverse dello stesso pip dentro lo stesso progetto. Va deciso quale e' quella giusta e resa unica, prima di calibrare qualunque soglia.

## Proposta

Smettere di esprimere la soglia A2 in pip e esprimerla in frazione di ATR dell'asset, misurata sul timeframe su cui si opera. Una soglia in pip e' una soglia in unita' di prezzo, e le unita' di prezzo non sono confrontabili fra oro, indici, crypto e forex. Il numero da scegliere (per esempio 0,20-0,35 dell'ATR M15) va deciso sugli esiti, non a priori: con 20 operazioni chiuse confermate non si puo' ancora fare, e questo file serve a non calibrare nel frattempo un parametro sulla scala sbagliata.

## Limiti dichiarati

- Lo spread non e' in questa misura: /ticks non ha restituito bid/ask. Lo spread e' la META' di P0-2 (spread + ATR) e questo file copre solo l'ATR.
- ATR calcolato su 60 candele, media semplice dei True Range degli ultimi 14: e' una misura della volatilita' DI ADESSO, non una media storica. Va rifatta in piu' momenti della giornata prima di fissare un numero.
- Misura su un solo broker (FTMO-Demo). Spread e tick size cambiano fra broker.
