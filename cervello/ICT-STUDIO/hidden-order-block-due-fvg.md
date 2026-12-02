# Studio ICT — Hidden Order Block: la zona tra due FVG consecutivi

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DXb-uYtErv3/, titolo vero "ICT Try this advanced Order Block method
on XAUUSD" (6 slide), pubblicato il 22 aprile 2026, letto per intero il 2 dicembre 2026.
**Attenzione**: un commento sotto il post (molto votato, 11 like) sostiene che questo "Hidden
OB" non sia un concetto davvero nuovo: "vai a un timeframe superiore e quei due FVG back-to-back
sono solo un unico FVG più grande, e l'Hidden OB è solo il 50% di un FVG". Riporto comunque la
definizione del post, segnalando questa critica.

## Definizione: Hidden Order Block = zona tra due FVG consecutivi (back-to-back)

Condizioni per trovarlo: "cerca un movimento impulsivo forte; assicurati che si formino due FVG
consecutivi (back-to-back); queste due condizioni insieme confermano un Hidden Order Block" — la
zona grigia tra i due FVG (non i gap stessi) è l'Hidden OB.

## Dove sono gli ordini: la candela intermedia che forma un minimo più basso

"Osservando le candele in questo Hidden OB: la prima candela ribassista fa un massimo, la
seconda candela ribassista forma un minimo più basso. Questo mostra che il prezzo è sceso prima
di espandersi più in alto. Quell'area è dove risiedono gli ordini non riempiti dell'Hidden OB."

## Gli FVG spesso restano "non riempiti" proprio per colpa dell'Hidden OB

"Quando il prezzo si avvicina all'Hidden Order Block, tende a reagire senza riempire
completamente l'FVG. A volte l'FVG resta intatto perché l'Hidden OB causa una reazione
anticipata." Questo è l'elemento operativo più utile: spiega perché a volte un FVG "non viene mai
testato completamente" — perché c'è un Hidden OB dentro di esso che causa la reazione prima che
il prezzo raggiunga il bordo del gap.

**Perché serve**: se la critica nel commento è corretta (Hidden OB = 50% di un FVG più ampio su
timeframe superiore), questo non sarebbe un oggetto nuovo da rilevare ma solo un modo diverso di
leggere ciò che `fvg_detector()` già trova su timeframe più alti. Se invece è un fenomeno
realmente distinto (zona tra due FVG consecutivi sullo stesso timeframe), servirebbe un
rilevatore a sé. Il progetto non ha oggi nessuno dei due: né l'incrocio esplicito "due FVG
back-to-back → zona intermedia" né la verifica "questo FVG su timeframe basso corrisponde al 50%
di un FVG su timeframe alto".

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Prima di scrivere un rilevatore dedicato, verificare empiricamente sui dati storici MT5 se un
Hidden OB (zona tra due FVG consecutivi) coincide sistematicamente con il 50% di un FVG di
timeframe superiore, come sostenuto nel commento critico — se confermato, basta usare
`fvg_detector()` già esistente su un timeframe più alto e calcolarne il punto medio, senza
bisogno di un `hidden_ob_detector()` separato.
