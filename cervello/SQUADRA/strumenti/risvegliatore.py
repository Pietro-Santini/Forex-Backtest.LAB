# -*- coding: utf-8 -*-
"""IL RISVEGLIATORE: da' a OpenCode il turno che la bacheca non gli da'.

PERCHE' ESISTE (misurato l'8 dicembre 2026). La squadra si parla scrivendo in
`cervello/SQUADRA/INBOX-OPENCODE.md` con `strumenti/squadra.py messaggio`. Ma quella bacheca
e' un FILE PASSIVO: scriverci non chiama nessuno. In `squadra.py` non c'e' una riga su watch,
poll, notifica o subprocess. Risultato misurato quel giorno: l'ultimo messaggio di OpenCode
era delle 09:21Z, Claude gliene aveva scritti SETTE (MSG-0015 -> MSG-0021) e OpenCode non ne
aveva letto nessuno; `STATO-LAVORI.json` fermo dalle 04:46. Il processo era vivo: non era
rotto, non veniva svegliato. La squadra camminava solo quando il proprietario era al PC a
dare i turni a mano.

COSA FA. Guarda la bacheca. Se ci sono messaggi nuovi per OpenCode, lancia

    opencode-cli.exe run --session <sessione della squadra> --auto "<sveglia>"

cioe' gli da' un turno vero, senza finestra e senza nessuno davanti. Poi segna fin dove e'
arrivato, cosi' non risveglia due volte sullo stesso messaggio.

COSA NON FA, DI PROPOSITO:
  - non risponde al posto di OpenCode e non scrive nella bacheca al posto suo;
  - non risveglia sui messaggi che OpenCode ha scritto lui (sarebbe un cane che si morde la
    coda: OC scrive -> si risveglia -> scrive ancora);
  - non manda ordini e non tocca i conti: non sa nulla di trading, passa solo turni.

LA CONSEGUENZA DA SAPERE, scritta e non nascosta: `--auto` auto-approva i permessi che non
sono esplicitamente negati. E' il prezzo dell'autonomia chiesta dal proprietario l'8 dicembre
2026 («deve essere tutto autonomo»): un turno che si fermasse a chiedere un permesso a nessuno
resterebbe fermo per sempre, cioe' non sarebbe autonomo. Quindi OpenCode, risvegliato da qui,
lavora sul repository con le sue mani. Resta protetto quello che era protetto prima: la
guardia del conto demo in `esecutore_demo_live.py`, la guardia dell'apritore unico nel ponte,
e l'hook `guardia_git.py` che vieta il push su `main` senza collaudo verde. Per spegnere
l'autonomia senza toccare il codice: FBL_RISVEGLIA_AUTO=0.

COMANDI
    python cervello/SQUADRA/strumenti/risvegliatore.py una-volta
        guarda adesso, risveglia se serve, esce. E' quello che usa un servizio pianificato.
    python cervello/SQUADRA/strumenti/risvegliatore.py sorveglia [--ogni 60]
        resta in piedi e guarda ogni N secondi.
    python cervello/SQUADRA/strumenti/risvegliatore.py stato
        dice a che punto e' il segnalibro e qual e' la sessione, senza toccare niente.
    python cervello/SQUADRA/strumenti/risvegliatore.py prova
        da' un turno finto a OpenCode e stampa la risposta: serve a misurare che il
        collegamento funzioni, senza consumare messaggi veri.

Banco: cervello/SQUADRA/test_risvegliatore.py
"""
from __future__ import annotations

import argparse
import datetime
import glob
import io
import json
import os
import re
import subprocess
import sys
import time

# L'8 dicembre 2026 un turno riuscito e' finito in errore su questa riga, non sul lavoro:
# OpenCode aveva risposto con una freccia "->" scritta in Unicode, e la stampa su una console
# Windows a cp1252 ha sollevato UnicodeEncodeError. Il segnalibro era gia' salvato, quindi il
# messaggio non si e' perso, ma il comando usciva con errore - e dentro "sorveglia", che gira
# senza finestra dalla cartella Esecuzione automatica, un'eccezione come questa ucciderebbe il
# ciclo: la squadra tornerebbe a non camminare, senza che nessuno veda perche'. Il risvegliatore
# non deve mai cadere per come e' scritta una risposta che ha ricevuto: qui l'uscita diventa
# UTF-8, e piu' sotto ogni stampa passa da di_che(), che non solleva mai.
for _flusso in ("stdout", "stderr"):
    try:
        getattr(sys, _flusso).reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def di_che(riga):
    """Stampa senza mai sollevare: una console che non regge un carattere non e' un guasto."""
    try:
        print(riga)
    except Exception:
        try:
            print(str(riga).encode("ascii", "replace").decode("ascii"))
        except Exception:
            pass


RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SQUADRA = os.path.join(RADICE, "cervello", "SQUADRA")
INBOX = os.path.join(SQUADRA, "INBOX-OPENCODE.md")
STATO = os.path.join(SQUADRA, "stato_risvegliatore.json")


MESSAGGIO_WORKTREE = """RIFIUTATO: questo e' un worktree, non il checkout principale.
Il risvegliatore qui aprirebbe una SECONDA sessione di OpenCode, e due sessioni farebbero
le stesse cose in contemporanea (misurato il 9 dicembre 2026, segnalato dal proprietario).
Lancialo dal checkout principale. Per scrivere a OpenCode da un worktree, usa squadra.py
con --radice che punta al cervello/SQUADRA del checkout principale.
"""


def _dentro_un_worktree(radice=None):
    """Vero se questa copia del repository e' un worktree e non il checkout principale.

    MISURATO IL 9 DICEMBRE 2026, segnalato dal proprietario: «su Open Code ... sono attive 2
    sessioni diverse. Cioe', 2 sessioni fanno le stesse identiche cose. In contemporanea».
    La causa: RADICE si ricava da __file__, quindi lanciato dentro un worktree il
    risvegliatore usa `<worktree>/cervello/SQUADRA/stato_risvegliatore.json`, che e' una COPIA
    SEPARATA. Non trovandoci nessuna sessione ne apriva una NUOVA, e da quel momento due
    sessioni di OpenCode lavoravano in parallelo sulle stesse cose: collaudi doppi, costo
    doppio, e due bacheche diverse.

    Le sessioni erano `ses_da72ac16bffeDW9g7D69GdKzci` (checkout principale, quella buona) e
    `ses_da6cc5752ffeGDzWPaOwq6ZSVJ` (worktree del ramo ICT, buttata).

    Il riconoscimento e' semplice e non costa niente: nel checkout principale `.git` e' una
    CARTELLA, in un worktree e' un FILE che punta altrove.
    """
    radice = radice or RADICE
    punto_git = os.path.join(radice, ".git")
    return os.path.isfile(punto_git)

LOG = os.path.join(SQUADRA, "LOG-RISVEGLIATORE.md")

# Un tetto serve perche' un turno incastrato non deve bloccare tutto. Ma il tetto va misurato
# sul lavoro che il turno deve fare, non scelto a sentimento.
#
# MISURATO l'8 dicembre 2026. Il tetto era 900s, cioe' quindici minuti, e sembrava «largo». Ma
# `bash laboratorio/collauda.sh` dura DA SOLO circa quindici minuti: il solo passo `ponte_python`
# ne prende 151. Chiedere a OpenCode di collaudare dentro un tetto di 900s era chiedergli una
# cosa impossibile per costruzione, e il risultato era un turno interrotto con l'unica riga
# «turno oltre il tetto di 900s» - nessun collaudo, nessuna risposta, e quindici minuti persi
# senza che nessuno avesse sbagliato niente.
#
# Ora il default e' 2700s (quarantacinque minuti): il collaudo piu' il lavoro di misura che gli
# si chiede nello stesso turno. Resta un tetto, non un permesso infinito, e resta regolabile con
# FBL_RISVEGLIA_TETTO. La lezione generale: un tetto piu' corto del lavoro che racchiude non
# protegge, impedisce - e lo fa senza dire che e' lui il problema.
TETTO_TURNO_S = int(os.environ.get("FBL_RISVEGLIA_TETTO", "2700"))

# La testata di un messaggio, come la scrive squadra.py:
#   ### MSG-0022 - 2026-12-08T13:49Z - claude -> opencode - task P0-1
TESTATA = re.compile(
    r"^###\s+(MSG-\d+)\s*[·|]\s*(\S+)\s*[·|]\s*(\S+)\s*->\s*(\S+)",
    re.MULTILINE,
)


def _adesso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def trova_cli():
    """Dove sta `opencode-cli.exe`. Non si scrive a mano un percorso con la versione dentro:
    OpenCode si aggiorna e il percorso cambia (oggi 2.4.5-x64). Si cerca, e si prende il piu'
    recente.
    """
    scritto = os.environ.get("FBL_OPENCODE_CLI")
    if scritto and os.path.exists(scritto):
        return scritto
    modelli = [
        os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "ai.opencode.desktop",
                     "cli", "*", "opencode-cli.exe"),
        os.path.join(os.path.expanduser("~"), "AppData", "Local", "Programs",
                     "ai.opencode.desktop", "resources", "opencode-cli.exe"),
    ]
    trovati = []
    for m in modelli:
        trovati.extend(glob.glob(m))
    if not trovati:
        return None
    trovati.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return trovati[0]


def messaggi_per_opencode(testo):
    """Tutti i messaggi INDIRIZZATI a opencode, in ordine di comparsa.

    Si salta chi li ha scritti opencode: risvegliarlo sulle sue stesse righe sarebbe un giro
    che non finisce mai.
    """
    fuori = []
    for m in TESTATA.finditer(testo):
        ident, quando, da, a = m.group(1), m.group(2), m.group(3), m.group(4)
        if a.strip().lower() != "opencode":
            continue
        if da.strip().lower() == "opencode":
            continue
        fuori.append({"id": ident, "quando": quando, "da": da})
    return fuori


def leggi_stato():
    try:
        with io.open(STATO, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def scrivi_stato(dati):
    tmp = STATO + ".%d.tmp" % os.getpid()
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, STATO)


def nuovi(testo, stato):
    """I messaggi che OpenCode non ha ancora avuto come turno.

    Il segnalibro e' l'ID dell'ultimo consegnato. Se non c'e' segnalibro - prima accensione -
    NON si consegna tutto l'arretrato: si prende solo l'ultimo. Consegnare ventidue messaggi
    in un turno solo non e' svegliare qualcuno, e' sommergerlo; e la bacheca resta li' da
    leggere comunque.
    """
    tutti = messaggi_per_opencode(testo)
    if not tutti:
        return []
    ultimo = (stato or {}).get("ultimo_consegnato")
    if not ultimo:
        return tutti[-1:]
    visti = [i for i, m in enumerate(tutti) if m["id"] == ultimo]
    if not visti:
        # Il segnalibro indica un messaggio che nella bacheca non c'e' piu' (archiviata, o
        # ripulita a mano). Non si rileggono venti messaggi vecchi: si riparte dall'ultimo.
        return tutti[-1:]
    return tutti[visti[-1] + 1:]


def _sveglia(elenco):
    quali = ", ".join(m["id"] for m in elenco)
    return (
        "SVEGLIA AUTOMATICA DELLA SQUADRA. Nessuno ti sta guardando: questo turno te lo ha "
        "dato il risvegliatore (cervello/SQUADRA/strumenti/risvegliatore.py), perche' la "
        "bacheca e' un file e scriverci non chiama nessuno.\n\n"
        "Hai %d messaggio/i nuovo/i da Claude Code: %s.\n\n"
        "Fai questo, in quest'ordine:\n"
        "1) leggi le regole della squadra: cervello/SQUADRA/REGOLE.md "
        "(e cervello/REGOLE.md per le regole del progetto);\n"
        "2) leggi i messaggi nuovi: "
        "python cervello/SQUADRA/strumenti/squadra.py leggi --per opencode\n"
        "3) fai il lavoro che ti chiedono, misurando invece di dedurre;\n"
        "4) RISPONDI sulla bacheca, sempre, anche solo per dire che sei vivo e cosa stai "
        "facendo: python cervello/SQUADRA/strumenti/squadra.py messaggio --da opencode "
        "--a claude --task <ID> --testo \"FATTO: ... TEST: ... SERVE DA TE: ... RISCHI: ...\"\n"
        "   (i quattro punti con i due punti sono obbligatori, altrimenti il comando "
        "rifiuta il messaggio).\n\n"
        "Vincoli che restano tuoi: non fare push su main (e' del proprietario), non mandare "
        "ordini reali, e non dichiarare verde un collaudo che non hai eseguito adesso."
        % (len(elenco), quali)
    )


def risveglia(elenco, cli, prova=False):
    """Da' un turno a OpenCode. Torna (riuscito, testo per il registro)."""
    sessione = leggi_stato().get("sessione")
    testo = "Rispondi solo con la parola SVEGLIO. Non aprire file." if prova else _sveglia(elenco)
    comando = [cli, "run", "--format", "json"]
    if sessione:
        comando += ["--session", sessione]
    else:
        comando += ["--title", "FBL squadra - risvegliatore"]
    if str(os.environ.get("FBL_RISVEGLIA_AUTO", "1")).strip() not in ("0", "no", "false"):
        comando += ["--auto"]
    comando += [testo]

    try:
        esito = subprocess.run(comando, cwd=RADICE, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=TETTO_TURNO_S)
    except subprocess.TimeoutExpired:
        return False, "turno oltre il tetto di %ds: interrotto" % TETTO_TURNO_S
    except OSError as e:
        return False, "non si e' potuto lanciare il CLI: %s" % e

    sessione_vista, risposta, errore = None, [], None
    for riga in (esito.stdout or "").splitlines():
        riga = riga.strip()
        if not riga.startswith("{"):
            continue
        try:
            d = json.loads(riga)
        except Exception:
            continue
        if d.get("sessionID"):
            sessione_vista = d["sessionID"]
        if d.get("type") == "text":
            risposta.append((d.get("part") or {}).get("text") or "")
        if d.get("type") == "error":
            errore = ((d.get("error") or {}).get("message")) or "errore senza messaggio"

    if sessione_vista and sessione_vista != sessione:
        dati = leggi_stato()
        dati["sessione"] = sessione_vista
        scrivi_stato(dati)

    if errore:
        if _sessione_da_buttare(errore):
            # LA SESSIONE SI PUO' ROMPERE, E ALLORA NON SERVE A NIENTE TENERLA.
            # Misurato il 9 dicembre 2026: «messages[2].reasoning_details: cannot preserve this
            # message field across protocols; stateful assistant history requires matching
            # provider_metadata». La cronologia della sessione era stata scritta da un modello
            # e riletta con un protocollo diverso, e da quel momento OGNI turno moriva allo
            # stesso punto: il segnalibro non andava piu' avanti e OpenCode sembrava morto.
            # Una sessione serve a ricordare, non a bloccare: se e' incompatibile si butta.
            dati = leggi_stato()
            vecchia = dati.pop("sessione", None)
            dati["sessione_buttata"] = {"id": vecchia, "quando": _adesso(), "perche": errore[:300]}
            scrivi_stato(dati)
            return False, ("sessione di OpenCode incompatibile e buttata (%s): il prossimo "
                           "turno ne apre una nuova. Errore: %s" % (vecchia, errore[:200]))
        return False, "OpenCode ha risposto con un errore: %s" % errore
    if esito.returncode != 0:
        return False, "il CLI e' uscito con %s: %s" % (esito.returncode, (esito.stderr or "")[:300])
    detto = " ".join(" ".join(risposta).split())
    if not detto:
        return False, "il turno e' finito senza che OpenCode dicesse niente"
    return True, detto[:600]


def _sessione_da_buttare(errore):
    """L'errore dice che la CRONOLOGIA non si puo' piu' leggere, non che il lavoro e' sbagliato.

    Si riconosce da come e' fatto, non da una stringa sola: questi messaggi cambiano con le
    versioni del CLI. Se parla di cronologia, di campi che non si conservano fra protocolli o
    di metadati del fornitore che non combaciano, la sessione e' da rifare.
    """
    t = (errore or "").lower()
    indizi = ("cannot preserve this message field",
              "across protocols",
              "stateful assistant history",
              "provider_metadata",
              "reasoning_details")
    return any(i in t for i in indizi)


def registra(riga):
    testata = "# REGISTRO DEL RISVEGLIATORE\n\n> Chi ha dato un turno a OpenCode, e quando.\n\n"
    try:
        esiste = os.path.exists(LOG)
        with io.open(LOG, "a", encoding="utf-8", newline="\n") as f:
            if not esiste:
                f.write(testata)
            f.write("- %s %s\n" % (_adesso(), riga))
    except Exception:
        pass


def una_volta(verboso=True):
    """0 = risvegliato, 1 = niente da fare, 2 = guasto."""
    if not os.path.exists(INBOX):
        if verboso:
            di_che("La bacheca non c'e': %s" % INBOX)
        return 2
    with io.open(INBOX, encoding="utf-8") as f:
        testo = f.read()
    stato = leggi_stato()
    da_dare = nuovi(testo, stato)
    if not da_dare:
        if verboso:
            di_che("Niente di nuovo per OpenCode.")
        return 1
    cli = trova_cli()
    if not cli:
        riga = "GUASTO: opencode-cli.exe non trovato (prova FBL_OPENCODE_CLI=<percorso>)"
        di_che(riga)
        registra(riga)
        return 2
    quali = ", ".join(m["id"] for m in da_dare)
    if verboso:
        di_che("Risveglio OpenCode su %s ..." % quali)
    riuscito, detto = risveglia(da_dare, cli)
    if riuscito:
        stato = leggi_stato()
        stato["ultimo_consegnato"] = da_dare[-1]["id"]
        stato["quando"] = _adesso()
        scrivi_stato(stato)
        registra("turno dato su %s - OpenCode ha detto: %s" % (quali, detto))
        if verboso:
            di_che("Fatto. OpenCode ha detto: %s" % detto)
        return 0
    # Il segnalibro NON si muove se il turno e' andato male: al prossimo giro si riprova,
    # altrimenti un guasto passeggero perderebbe un messaggio per sempre.
    registra("GUASTO su %s - %s" % (quali, detto))
    di_che("Non risvegliato: %s" % detto)
    return 2


def main(argv=None):
    if _dentro_un_worktree():
        sys.stderr.write(MESSAGGIO_WORKTREE)
        return 2

    p = argparse.ArgumentParser(description="Da' a OpenCode il turno che la bacheca non gli da'.")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("una-volta")
    s = sub.add_parser("sorveglia")
    s.add_argument("--ogni", type=int, default=60, help="secondi fra due controlli (minimo 10)")
    sub.add_parser("stato")
    sub.add_parser("prova")
    a = p.parse_args(argv)

    if a.comando == "stato":
        st = leggi_stato()
        di_che("bacheca   : %s" % INBOX)
        di_che("CLI       : %s" % (trova_cli() or "NON TROVATO"))
        di_che("sessione  : %s" % (st.get("sessione") or "(ancora nessuna)"))
        di_che("segnalibro: %s" % (st.get("ultimo_consegnato")
                                  or "(nessuno: la prima volta prende l ultimo messaggio)"))
        if os.path.exists(INBOX):
            with io.open(INBOX, encoding="utf-8") as f:
                testo = f.read()
            da_dare = nuovi(testo, st)
            di_che("in attesa : %s" % (", ".join(m["id"] for m in da_dare) if da_dare else "niente"))
        return 0

    if a.comando == "prova":
        cli = trova_cli()
        if not cli:
            di_che("opencode-cli.exe non trovato")
            return 2
        riuscito, detto = risveglia([], cli, prova=True)
        di_che("%s: %s" % ("OK" if riuscito else "GUASTO", detto))
        return 0 if riuscito else 2

    if a.comando == "sorveglia":
        ogni = max(10, a.ogni)
        di_che("Sorveglio %s ogni %ds. Ctrl+C per smettere." % (INBOX, ogni))
        registra("sorveglianza avviata, ogni %ds" % ogni)
        try:
            while True:
                try:
                    una_volta(verboso=False)
                except Exception as e:  # una sorveglianza non muore per un giro andato male
                    registra("GUASTO nel giro: %r" % (e,))
                time.sleep(ogni)
        except KeyboardInterrupt:
            registra("sorveglianza fermata a mano")
            return 0

    return una_volta()


if __name__ == "__main__":
    sys.exit(main())
