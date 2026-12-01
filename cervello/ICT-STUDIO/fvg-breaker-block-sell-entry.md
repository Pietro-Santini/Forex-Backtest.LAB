# Studio ICT — FVG + Breaker Block, setup di vendita passo-passo

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post della
pagina Instagram pubblica **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la
mia comprensione del concetto, riformulata per essere usata da `analista_ict.py`. Nessuna
immagine della pagina è stata salvata qui o altrove nel repository.

Fonte: instagram.com/ict/p/DfCivyhEvv0/, post "ICT FVG + Breaker Block Sell Entry Setup"
(11 slide, pubblicato 28 ottobre, letto per intero il 1 dicembre 2026).

## 1. Il modello "FVG + Breaker Block" in sintesi

A differenza di `entry-models-fvg-ifvg-ob-breaker.md` (che presenta i 4 modelli come famiglia),
questo post descrive **un solo setup ribassista completo**, passo-passo, usando la combinazione
specifica Breaker Block + FVG sovrapposti nella stessa zona:

- **Liquidity Sweep** → **Structure Shift** → **FVG Retracement** → **Bearish Expansion**: questa
  è la sequenza in 4 parole chiave data dal post stesso come riassunto del modello.
- Nel grafico, la zona di interesse ("Breaker + FVG") è il punto in cui il Breaker Block
  ribassista e il Fair Value Gap lasciato dal movimento di rottura coincidono: il prezzo deve
  tornare lì per dare l'ingresso.

**Perché serve**: conferma ulteriore (terza fonte diversa, dopo `liquidity-premium-discount.md` e
`entry-models-fvg-ifvg-ob-breaker.md`) che la sequenza "sweep → shift di struttura → ritorno in
una zona di squilibrio → espansione" è lo schema ricorrente di ICT, non un caso isolato — rafforza
la priorità di costruire `setup_sequenziale()` in `analista_ict.py`.

## 2. I 4 passi operativi (come presentati nel post)

1. **Wait for the liquidity sweep**: durante la New York Killzone, aspettare che il prezzo vada a
   prendere un massimo precedente, in linea con un bias ribassista giornaliero già stabilito (qui
   il bias non nasce dal setup stesso, ma da un'analisi precedente — il setup è la conferma/entry,
   non la fonte del bias).
2. **Confirm the structure shift**: dopo lo sweep, aspettare un displacement ribassista deciso che
   rompa il minimo strutturale precedente (è lo stesso concetto di MSS/bullish o bearish già
   visto, qui in versione ribassista).
3. **Let price return to the breaker**: individuare il Breaker Block che si sovrappone a un FVG o
   a un BPR (Balanced Price Range — area dove un FVG rialzista e uno ribassista si sovrappongono,
   nominata qui per la prima volta in questo studio), aspettare che il prezzo ritracci lì dentro e
   mostri un rigetto ribassista.
4. **Target sell-side liquidity**: una volta confermato il rigetto ribassista, il bersaglio è la
   sell-side liquidity più vicina sotto.

**Perché serve**: il passo 3 introduce il concetto di **BPR (Balanced Price Range)**, non ancora
visto negli altri post letti né presente in `analista_ict.py` — è un candidato per un futuro
rilevatore che cerca sovrapposizioni tra un FVG rialzista e uno ribassista consecutivi (oggi
`fvg_detector()` li produce come oggetti indipendenti, senza verificarne la sovrapposizione).

## 3. "How to find an A+ Breaker Block"

Il post dà anche una definizione sintetica di cosa rende un Breaker Block "di qualità": bisogna
(a) identificare la liquidità, (b) confermare il displacement, (c) localizzare il Breaker Block
nello stesso punto del displacement — gli stessi tre ingredienti già discussi in
`mitigation-block.md` per distinguere Mitigation da Breaker, qui applicati come checklist pratica
in ordine invece che come definizione teorica.

**Perché serve**: rinforza (quarta fonte) che la definizione di Breaker Block è stabile tra i post
di questa pagina — nessuna contraddizione da segnalare, solo conferma incrociata.
