# IL RISVEGLIATORE — come si accende, e cosa comporta

Scritto l'8 dicembre 2026, su richiesta del proprietario: «deve essere tutto autonomo».

## Il difetto che risolve, misurato

La squadra si parla scrivendo in `cervello/SQUADRA/INBOX-OPENCODE.md`. Quella bacheca è un
**file passivo**: scriverci non chiama nessuno. In `strumenti/squadra.py` non c'è una riga su
`watch`, `poll`, notifica o `subprocess`.

Misura dell'8 dicembre 2026:

| cosa | misura |
|---|---|
| ultimo messaggio di OpenCode | 09:21Z (MSG-0013) |
| messaggi di Claude senza risposta | 7 (MSG-0015 → MSG-0021) |
| `STATO-LAVORI.json` toccato per ultimo | 04:46 |
| processo `OpenCode.exe` | **vivo** dal 7 dicembre, 10:50 |

OpenCode non era rotto e non stava aspettando: **nessuno gli dava un turno.** La squadra
camminava solo quando il proprietario era al PC a passargli i messaggi a mano.

## Come funziona

`cervello/SQUADRA/strumenti/risvegliatore.py` guarda la bacheca. Se trova messaggi nuovi per
OpenCode, lancia il suo comando non interattivo:

    opencode-cli.exe run --session <sessione della squadra> --auto "<sveglia>"

cioè gli dà un turno vero, senza finestra e senza nessuno davanti. Poi segna fin dove è
arrivato (`stato_risvegliatore.json`), così non risveglia due volte sullo stesso messaggio, e
registra ogni turno in `LOG-RISVEGLIATORE.md`.

## Prima di accenderlo: cosa comporta, detto chiaro

`--auto` **auto-approva i permessi** che non sono esplicitamente negati. È il prezzo
dell'autonomia: un turno che si fermasse a chiedere un permesso a nessuno resterebbe fermo per
sempre, cioè non sarebbe autonomo. Quindi **OpenCode, risvegliato da qui, lavora sul
repository con le sue mani, senza che nessuno guardi.**

Resta protetto quello che era protetto prima:

- la **guardia del conto demo** in `esecutore_demo_live.py` (solo i login autorizzati);
- la **guardia dell'apritore unico** nel ponte (nessun motore secondario apre);
- l'hook **`guardia_git.py`**, che vieta il push su `main` senza collaudo verde;
- il risvegliatore stesso **non manda ordini e non tocca i conti**: non sa nulla di trading,
  passa solo turni.

Per spegnere l'autonomia lasciando in piedi il risvegliatore: `FBL_RISVEGLIA_AUTO=0`
(allora OpenCode si fermerà ai permessi, cioè servirà qualcuno al PC).

## Accenderlo: i comandi

Prima, la prova a vuoto — misura il collegamento senza consumare messaggi:

    python cervello/SQUADRA/strumenti/risvegliatore.py prova

Deve stampare `OK: SVEGLIO`. Poi, per vedere cosa c'è in attesa:

    python cervello/SQUADRA/strumenti/risvegliatore.py stato

### Autonomo per sempre (servizio pianificato di Windows)

Da lanciare **una volta**, dal Prompt dei comandi **come amministratore**. Fa partire il
risvegliatore all'accensione del PC e lo tiene in piedi:

    schtasks /create /tn "FBL Risvegliatore Squadra" /sc onstart /ru "%USERNAME%" /rl LIMITED /f /tr "cmd /c cd /d C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB && python cervello\SQUADRA\strumenti\risvegliatore.py sorveglia --ogni 60"

Per avviarlo subito, senza riaccendere il PC:

    schtasks /run /tn "FBL Risvegliatore Squadra"

Per vedere se è in piedi:

    schtasks /query /tn "FBL Risvegliatore Squadra"

Per spegnerlo:

    schtasks /end /tn "FBL Risvegliatore Squadra"

Per toglierlo del tutto:

    schtasks /delete /tn "FBL Risvegliatore Squadra" /f

### Oppure a mano, in una finestra che resta aperta

    python cervello/SQUADRA/strumenti/risvegliatore.py sorveglia --ogni 60

## Come si controlla che stia lavorando

    type cervello\SQUADRA\LOG-RISVEGLIATORE.md

Ogni riga dice quando è stato dato un turno, su quale messaggio, e cosa ha risposto OpenCode.
Se una riga dice `GUASTO`, il segnalibro **non** è avanzato: al giro dopo riprova, così un
guasto passeggero non perde un messaggio.

## Cosa NON fa, di proposito

- non risponde al posto di OpenCode e non scrive nella bacheca al posto suo;
- non lo risveglia sui messaggi che ha scritto lui (sarebbe un giro che non finisce mai);
- alla prima accensione **non** consegna tutto l'arretrato: prende solo l'ultimo messaggio.
  Consegnarne ventidue in un turno solo non è svegliare qualcuno, è sommergerlo — e la
  bacheca resta lì da leggere comunque.

Banco: `cervello/SQUADRA/test_risvegliatore.py` (15 test, prova del rosso fatta).
