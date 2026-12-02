# Studio ICT — Silver Bullet: le tre finestre orarie precise (colma una lacuna già nota)

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DbLcHSqimGd/, titolo vero "The ICT Silver Bullet" (8 slide),
pubblicato il 24 luglio 2026, letto per intero il 2 dicembre 2026.

**Importante**: in `quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md` avevo segnalato
che il Silver Bullet Model non aveva ancora orari precisi disponibili. Questo post li fornisce,
ma con un'avvertenza seria: gli orari sono dati in **IST (India Standard Time)**, e i commenti
sotto il post (diversi utenti, incluso uno che segnala "I think time is wrong") mostrano confusione
e disaccordo sulla conversione — un commento dice "3am-4am è il vero Silver Bullet" (presumibilmente
in NY time), un altro nota che IST cambia significato se il trader segue l'ora legale/solare di
New York. Vanno quindi trattati come dato da verificare, non come orari definitivi.

## 1. Le tre finestre "Silver Bullet" (come indicate nel post, in IST)

- **London Open**: 12:30–13:30 IST — "il primo grande evento di liquidità della giornata".
- **New York AM Session**: 19:30–20:30 IST — "la finestra Silver Bullet più attiva e ricercata".
- **New York PM Session**: 23:30–00:30 IST — "l'ultima corsa di liquidità prima della chiusura
  della giornata di trading".

**Perché serve**: conferma che il modello Silver Bullet è **tempo-based**, cioè si applica solo
dentro queste 3 finestre, non in qualunque momento della giornata — "No setup. No trade. Wait
patiently" è la regola esplicita del framework.

## 2. Il framework operativo a 4 passi

1. **Define Market Direction**: usa i grafici H4, H1 e 1H per stabilire il bias direzionale e
   identificare il target di liquidità più probabile.
2. **Wait for the Silver Bullet Window**: nessun trade fuori dalle 3 finestre sopra indicate.
3. **Liquidity First, Confirmation Second**: il prezzo deve prima spazzare liquidità, poi un MSS
   forte conferma la direzione — stessa sequenza sweep→MSS già nota.
4. **Let Price Return to Value**: marca l'FVG creato dal displacement e usa il ritracciamento in
   quell'FVG come zona di esecuzione — stesso schema FVG-come-ingresso già noto.

## 3. Gestione della posizione (elemento utile, parzialmente nuovo)

- Stop loss oltre il punto di invalidazione o lo swing che conferma il setup.
- Target: la prossima liquidità esterna, con RR minimo 1:2.
- **Protect Capital**: una volta che il prezzo consegna 1R, eliminare il rischio portando lo stop
  a breakeven.
- **Scale Out Strategically**: assicurare profitti parziali presto, lasciando il resto puntare a
  obiettivi di liquidità più ampi.

**Perché serve**: la regola "sposta lo stop a breakeven dopo 1R" e "scale out parziale" non erano
ancora state documentate esplicitamente in altri post — sono regole di money management più
specifiche rispetto al semplice RR minimo già noto.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

1. Prima di codificare le 3 finestre orarie, verificare con l'orario reale usato nei dati storici
   del broker MT5 (che fuso usa) la corretta conversione da IST a NY/UTC, visto il disaccordo nei
   commenti — non prendere gli orari IST alla lettera senza prima testarli su dati reali.
2. Valutare una regola di money management `breakeven_dopo_1R()` e uno `scale_out_parziale()` da
   aggiungere alla gestione del trade, oggi non esplicitamente presenti accanto al semplice RR
   minimo.
