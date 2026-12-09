## Parte 6 — Come il programma guarda il mercato

Questo capitolo redenefina l'architettura del sistema per adattarsi a una richiesta specifica del proprietario: il programma non deve più eseguire uno scanner su tutti gli asset e tutti i timeframe, ma concentrarsi solo sull'ultima candela in tempo reale. Cambiamenti strutturali importanti: il magazzino dati (OC) tiene in memoria lo storico già scaricato, mentre il carico di lavoro non cresce con il numero di asset, e l'intera logica di valutazione si basa su confronti precisi con la struttura nota. La misurazione avviene attraverso definizioni numeriche, non descrittive, e l'allineamento multi-timeframe non è assumptione ma calcolo.

### Che cosa resta da fare

**6.1** Lo storico deve essere scaricato e mantenuto in background in modo che la struttura passata sia sempre pronta in memoria, accessibile per asset e timeframe tramite un comando specifico.

**6.2** Il sistema deve valutare solo l'ultima candela in fase di formazione, confrontandola con la struttura già nota, garantendo che il carico non cresca con il numero di asset.

**6.3** La lettura della candela deve riconoscere pattern specifici (engulfing, ombre lasciate, assorbimenti, zone respinte) ognuno dei quali deve avere una definizione numerica precisa, non descrittiva.

**6.4** I timeframe multiplo (M5, M15, M30, H1) devono fornire indicazioni chiare sull'allineamento richiedendo un calcolo numerico, non un'ipotesi.

**6.5** Deve essere calcolato e mostrato il bias giornaliero, il trend giornaliero e settimanale, tutti derivati dai dati storici.

**6.6** Gli IFVG storici devono essere definiti con criteri ripetibili per zone di rimbalzo, zones di passaggio e zone «calamita», ogni zona con misurazione oggettiva.

**6.7** Il footprint deve essere costruito esclusivamente sui tick esistenti realmente, con un elenco chiaro degli asset coperti e non coperti.

**6.8** Il ragionamento deve seguire un modello istituzionale: le strategie devono cercare la presa di liquidità, non seguirla, identificando movimenti vere che arrivano dopo la formazione degli stop.