#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""squadra.py - sala operativa dei due agenti (OpenCode e Claude Code).

Unico strumento autorizzato a modificare BOARD.json, BACHECA.md, le caselle
INBOX-*.md e LOG.md. Le regole sono in cervello/SQUADRA/REGOLE.md.

Uso:
    python cervello/SQUADRA/strumenti/squadra.py bacheca
    python cervello/SQUADRA/strumenti/squadra.py stato
    python cervello/SQUADRA/strumenti/squadra.py prossimo --per claude
    python cervello/SQUADRA/strumenti/squadra.py prendi --id P0-2 --per claude
    python cervello/SQUADRA/strumenti/squadra.py chiudi --id P0-2 --esito "..." \
        --test "..." --misura-prima "..." --misura-dopo "..."
    python cervello/SQUADRA/strumenti/squadra.py sblocca --id P0-2 --motivo "..."
    python cervello/SQUADRA/strumenti/squadra.py messaggio --da opencode --a claude \
        --task P0-2 --testo "..."
    python cervello/SQUADRA/strumenti/squadra.py leggi --per claude
    python cervello/SQUADRA/strumenti/squadra.py log --n 20

Exit code 0 = fatto, 2 = richiesta rifiutata (le regole non lo permettono).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

AGENTI = ("opencode", "claude", "terzo", "owner")
STATI = ("da_fare", "in_corso", "fatto", "terminato", "bloccato")
ORDINE_FASI = {"P0": 0, "P1": 1, "P2": 2, "C": 3}
ETICHETTA_AGENTE = {"opencode": "OC", "claude": "CC", "terzo": "TERZO",
                    "owner": "OWNER", "nessuno": "—"}
# Il nome della casella di ciascuno. Dall'8 dicembre 2026 sono tre e si scrivono TUTTI
# fra loro: OC puo' scrivere al terzo senza passare da CC, e il terzo puo' rispondere a
# entrambi. Una squadra in cui due parlano solo tramite il terzo non e' una squadra.
CASELLA = {"opencode": "OPENCODE", "claude": "CLAUDE", "terzo": "TERZO",
           "owner": "PROPRIETARIO"}


class Rifiutato(Exception):
    """La richiesta viola una regola della squadra."""


def adesso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def radice_predefinita() -> Path:
    # strumenti/squadra.py -> cervello/SQUADRA
    return Path(__file__).resolve().parent.parent


def leggi_json(percorso: Path) -> dict:
    with percorso.open("r", encoding="utf-8") as f:
        return json.load(f)


def scrivi_atomico(percorso: Path, testo: str) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(percorso.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(testo)
        os.replace(tmp, percorso)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def scrivi_board(radice: Path, board: dict) -> None:
    board["aggiornato_utc"] = adesso()
    scrivi_atomico(
        radice / "BOARD.json",
        json.dumps(board, ensure_ascii=False, indent=2) + "\n",
    )


def trova(board: dict, id_task: str) -> dict:
    for t in board["task"]:
        if t["id"] == id_task:
            return t
    raise Rifiutato("task '%s' inesistente nella board" % id_task)


def aggiorna_log(radice: Path, riga: str) -> None:
    percorso = radice / "LOG.md"
    if not percorso.exists():
        scrivi_atomico(
            percorso,
            "# LOG della squadra\n\n> Registro automatico di `strumenti/squadra.py`.\n\n",
        )
    with percorso.open("a", encoding="utf-8", newline="\n") as f:
        f.write("- %s %s\n" % (adesso(), riga))


def valida_agente(valore: str, campo: str) -> str:
    if valore not in AGENTI:
        raise Rifiutato(
            "%s '%s' non valido: usa uno di %s" % (campo, valore, ", ".join(AGENTI))
        )
    return valore


def ordina(task: list) -> list:
    return sorted(task, key=lambda t: (ORDINE_FASI.get(t.get("fase", "P2"), 9), t["id"]))


def genera_bacheca(board: dict) -> str:
    righe = [
        "# BACHECA DELLA SQUADRA — stato dei task",
        "",
        "> Generata da `python cervello/SQUADRA/strumenti/squadra.py bacheca`.",
        "> **Non modificare a mano**: la fonte di verità è `BOARD.json`.",
        "",
        "**Aggiornato:** %s" % board.get("aggiornato_utc", "—"),
        "",
        "**Legenda stato:** `da_fare` · `in_corso` · `fatto` (in attesa della verifica di CC) · `terminato` (verificato da CC) · `bloccato`  ",
        "**Legenda owner:** OC = OpenCode · CC = Claude Code · OWNER = proprietario  ",
        "**Legenda sforzo:** S = ≤1 giorno · M = 2-3 giorni · L = 4+ giorni (stima persona)",
        "",
    ]
    for fase in ("P0", "P1", "P2", "C"):
        gruppo = [t for t in ordina(board["task"]) if t.get("fase") == fase]
        if not gruppo:
            continue
        titoli = {
            "P0": "## P0 — primi 30 giorni",
            "P1": "## P1 — 30-90 giorni",
            "P2": "## P2 — 90+ giorni",
            "C": "## C — pulizia e riordino",
        }
        righe += [titoli.get(fase, "## " + fase), ""]
        righe.append("| ID | Attività | Sforzo | Owner | Stato | Dipende da |")
        righe.append("|---|---|---|---|---|---|")
        for t in gruppo:
            owner = ETICHETTA_AGENTE.get(t.get("owner") or "nessuno", t.get("owner"))
            dip = ", ".join(t.get("dipendenze") or []) or "—"
            righe.append(
                "| %s | %s | %s (%s gg) | %s | %s | %s |"
                % (
                    t["id"],
                    t["titolo"],
                    t.get("sforzo", "?"),
                    t.get("giorni", "?"),
                    owner,
                    t["stato"],
                    dip,
                )
            )
        righe.append("")
    righe.append("---")
    righe.append("")
    righe.append(
        "Totale: **%d task** · da_fare %d · in_corso %d · fatto %d · terminato %d · bloccato %d"
        % (
            len(board["task"]),
            sum(1 for t in board["task"] if t["stato"] == "da_fare"),
            sum(1 for t in board["task"] if t["stato"] == "in_corso"),
            sum(1 for t in board["task"] if t["stato"] == "fatto"),
            sum(1 for t in board["task"] if t["stato"] == "terminato"),
            sum(1 for t in board["task"] if t["stato"] == "bloccato"),
        )
    )
    righe.append("")
    return "\n".join(righe)


def cmd_bacheca(radice: Path, _args) -> int:
    board = leggi_json(radice / "BOARD.json")
    scrivi_atomico(radice / "BACHECA.md", genera_bacheca(board))
    print("BACHECA.md rigenerata (%d task)." % len(board["task"]))
    return 0


def cmd_stato(radice: Path, _args) -> int:
    board = leggi_json(radice / "BOARD.json")
    print("Aggiornato: %s" % board.get("aggiornato_utc", "—"))
    for t in ordina(board["task"]):
        owner = ETICHETTA_AGENTE.get(t.get("owner") or "nessuno")
        print("%-6s %-9s %-6s %s" % (t["id"], t["stato"], owner, t["titolo"]))
    return 0


def cmd_prossimo(radice: Path, args) -> int:
    valida_agente(args.per, "--per")
    board = leggi_json(radice / "BOARD.json")
    for t in ordina(board["task"]):
        if t["stato"] != "da_fare":
            continue
        if t.get("owner") not in (None, "nessuno", args.per):
            continue
        if not _dipendenze_fatte(board, t):
            continue
        print(
            "%s · %s · sforzo %s (%s gg)\nDipende da: %s\nPorta: %s"
            % (
                t["id"],
                t["titolo"],
                t.get("sforzo", "?"),
                t.get("giorni", "?"),
                ", ".join(t.get("dipendenze") or []) or "—",
                t.get("porta", "—"),
            )
        )
        return 0
    print("Nessun task libero per %s." % args.per)
    return 0


# "terminato" e' uno stato PIU' avanzato di "fatto": chi dipende da un task terminato deve
# poter partire. Senza questa riga, dare il verdetto finale a un task bloccherebbe tutti i suoi
# dipendenti - il contrario di quello che serve.
def _dipendenze_fatte(board: dict, task: dict) -> bool:
    for dep in task.get("dipendenze") or []:
        if trova(board, dep)["stato"] not in ("fatto", "terminato"):
            return False
    return True


def cmd_prendi(radice: Path, args) -> int:
    valida_agente(args.per, "--per")
    board = leggi_json(radice / "BOARD.json")
    t = trova(board, args.id)
    if t["stato"] == "in_corso" and t.get("owner") != args.per and not args.forza:
        raise Rifiutato(
            "il task %s è già in_corso da %s: serve --forza o un messaggio"
            % (t["id"], t.get("owner"))
        )
    if t["stato"] == "fatto":
        raise Rifiutato("il task %s è già fatto: non si riapre senza l'OWNER" % t["id"])
    if not _dipendenze_fatte(board, t) and not args.forza:
        raise Rifiutato(
            "il task %s dipende da %s, non ancora fatto"
            % (t["id"], ", ".join(t.get("dipendenze") or []))
        )
    t["owner"] = args.per
    t["stato"] = "in_corso"
    t["iniziato_utc"] = t.get("iniziato_utc") or adesso()
    t["blocco"] = None
    scrivi_board(radice, board)
    scrivi_atomico(radice / "BACHECA.md", genera_bacheca(board))
    aggiorna_log(radice, "%s prende %s (%s)" % (args.per, t["id"], t["titolo"]))
    print("%s ora è di %s (in_corso)." % (t["id"], args.per))
    return 0


def cmd_chiudi(radice: Path, args) -> int:
    campi = {
        "--esito": args.esito,
        "--test": args.test,
        "--misura-prima": args.misura_prima,
        "--misura-dopo": args.misura_dopo,
    }
    mancanti = [k for k, v in campi.items() if not (v and str(v).strip())]
    if mancanti:
        raise Rifiutato("mancano %s: un task non si chiude senza numeri" % ", ".join(mancanti))
    board = leggi_json(radice / "BOARD.json")
    t = trova(board, args.id)
    if args.per:
        valida_agente(args.per, "--per")
        if t.get("owner") not in (None, "nessuno", args.per):
            raise Rifiutato("il task %s è di %s, non di %s" % (t["id"], t.get("owner"), args.per))
        t["owner"] = args.per
    t["stato"] = "fatto"
    t["esito"] = args.esito
    t["test"] = args.test
    t["misura_prima"] = args.misura_prima
    t["misura_dopo"] = args.misura_dopo
    t["chiuso_utc"] = adesso()
    t["blocco"] = None
    scrivi_board(radice, board)
    scrivi_atomico(radice / "BACHECA.md", genera_bacheca(board))
    aggiorna_log(
        radice,
        "%s chiude %s · test: %s · prima: %s · dopo: %s"
        % (t.get("owner"), t["id"], args.test, args.misura_prima, args.misura_dopo),
    )
    print("%s chiuso (fatto)." % t["id"])
    return 0


# ===== LA SECONDA VERIFICA (REGOLE.md §2.2, decisa dall'OWNER l'8 dicembre 2026) ==========
#
# "Chiudere non e' finire": un task chiuso resta `fatto` finche' CC non ha RIFATTO le prove da
# se'. Solo allora diventa `terminato`. Se non reggono, torna `da_fare` col motivo scritto.
#
# PERCHE' SOLO CLAUDE: il secondo passaggio esiste per guardare il lavoro con occhi diversi da
# chi l'ha fatto. Se chiunque potesse dare il verdetto finale, il verdetto se lo darebbe chi ha
# lavorato - e sarebbe di nuovo un passaggio solo.
#
# PERCHE' IL MOTIVO DEVE CONTENERE UNA CIFRA: lo impone lo stesso principio del progetto per cui
# `chiudi` rifiuta una chiusura senza numeri. "non va bene" non e' una verifica; "6 test falliti
# su 18" lo e'.
def _motivo_con_numero(motivo: str, campo: str) -> str:
    testo = (motivo or "").strip()
    if not testo:
        raise Rifiutato("serve %s: un verdetto senza motivo non è un verdetto" % campo)
    if not re.search(r"\d", testo):
        raise Rifiutato(
            "%s deve contenere almeno un numero: «%s» è un'impressione, non una misura"
            % (campo, testo)
        )
    return testo


def _riapri_task(t: dict, chi: str, motivo: str) -> None:
    t["stato"] = "da_fare"
    t["riaperto_da"] = chi
    t["riaperto_utc"] = adesso()
    t["motivo_riapertura"] = motivo
    t["verificato_utc"] = adesso()
    t["blocco"] = None


def cmd_verifica(radice: Path, args) -> int:
    valida_agente(args.per, "--per")
    if args.per != "claude":
        raise Rifiutato(
            "il verdetto finale lo dà solo claude (REGOLE.md §2.2): '%s' può fare la prima "
            "verifica funzionale, non l'ultimo passaggio" % args.per
        )
    if args.esito not in ("passato", "riaperto"):
        raise Rifiutato("--esito deve essere 'passato' o 'riaperto', non '%s'" % args.esito)
    motivo = _motivo_con_numero(args.motivo, "--motivo")
    board = leggi_json(radice / "BOARD.json")
    t = trova(board, args.id)
    if t["stato"] not in ("fatto", "terminato"):
        raise Rifiutato(
            "il task %s è '%s': si verifica quello che è stato chiuso, non quello che è ancora "
            "in lavorazione" % (t["id"], t["stato"])
        )
    if args.esito == "passato":
        t["stato"] = "terminato"
        t["verificato_da"] = "claude"
        t["verificato_utc"] = adesso()
        t["verifica_motivo"] = motivo
        t["motivo_riapertura"] = None
    else:
        t["verificato_da"] = "claude"
        t["verifica_motivo"] = motivo
        _riapri_task(t, "claude", motivo)
    scrivi_board(radice, board)
    scrivi_atomico(radice / "BACHECA.md", genera_bacheca(board))
    aggiorna_log(radice, "claude verifica %s · esito: %s · motivo: %s" % (t["id"], args.esito, motivo))
    print("%s verificato da claude: %s (%s)." % (t["id"], args.esito, t["stato"]))
    return 0


# RIAPERTURA FUORI DAL SECONDO PASSAGGIO: serve quando un task chiuso si rivela da rifare per un
# motivo che non viene da una verifica (una decisione dell'OWNER, un dato nuovo). Richiede
# --autorizzato-owner proprio perche' `prendi` rifiuta da sempre di riaprire un task `fatto`
# "senza l'OWNER": quel rifiuto resta, e questo comando e' il modo di dire che l'OWNER ha detto sì.
def cmd_riapri(radice: Path, args) -> int:
    valida_agente(args.per, "--per")
    motivo = _motivo_con_numero(args.motivo, "--motivo")
    if not args.autorizzato_owner:
        raise Rifiutato(
            "un task chiuso non si riapre senza l'OWNER: serve --autorizzato-owner "
            "(e l'OWNER deve averlo detto davvero)"
        )
    board = leggi_json(radice / "BOARD.json")
    t = trova(board, args.id)
    if t["stato"] not in ("fatto", "terminato"):
        raise Rifiutato("il task %s è già '%s': non c'è niente da riaprire" % (t["id"], t["stato"]))
    _riapri_task(t, args.per, motivo)
    scrivi_board(radice, board)
    scrivi_atomico(radice / "BACHECA.md", genera_bacheca(board))
    aggiorna_log(radice, "%s riapre %s (autorizzato OWNER) · motivo: %s" % (args.per, t["id"], motivo))
    print("%s riaperto (da_fare)." % t["id"])
    return 0


def cmd_sblocca(radice: Path, args) -> int:
    if not args.motivo.strip():
        raise Rifiutato("serve --motivo: un blocco senza motivo non è un blocco")
    board = leggi_json(radice / "BOARD.json")
    t = trova(board, args.id)
    if args.per:
        valida_agente(args.per, "--per")
        t["owner"] = args.per
    t["stato"] = "bloccato"
    t["blocco"] = args.motivo
    scrivi_board(radice, board)
    scrivi_atomico(radice / "BACHECA.md", genera_bacheca(board))
    aggiorna_log(radice, "%s bloccato: %s" % (t["id"], args.motivo))
    print("%s segnato come bloccato." % t["id"])
    return 0


def _prossimo_numero_msg(radice: Path) -> int:
    massimo = 0
    for percorso in radice.glob("INBOX-*.md"):
        for m in re.finditer(r"MSG-(\d{4})", percorso.read_text(encoding="utf-8")):
            massimo = max(massimo, int(m.group(1)))
    return massimo + 1


def cmd_messaggio(radice: Path, args) -> int:
    valida_agente(args.da, "--da")
    valida_agente(args.a, "--a")
    if args.a == args.da:
        raise Rifiutato("un messaggio a se stessi non serve: scegli un altro destinatario")
    if not args.testo.strip():
        raise Rifiutato("il messaggio è vuoto")
    campi_obbligatori = ("FATTO:", "TEST:", "SERVE DA TE:", "RISCHI")
    assenti = [c for c in campi_obbligatori if c not in args.testo]
    if assenti:
        raise Rifiutato(
            "il messaggio non ha i punti obbligatori %s (vedi REGOLE.md §5)"
            % ", ".join(assenti)
        )
    board = leggi_json(radice / "BOARD.json")
    if args.task:
        trova(board, args.task)  # solo per validare l'id
    n = _prossimo_numero_msg(radice)
    destinatario = CASELLA[args.a]
    percorso = radice / ("INBOX-%s.md" % destinatario)
    if not percorso.exists():
        scrivi_atomico(
            percorso,
            "# INBOX %s\n\n> Casella scritta da `strumenti/squadra.py`. "
            "Si legge con `leggi --per %s`.\n\n" % (destinatario, args.a),
        )
    blocco = (
        "\n---\n\n### MSG-%04d · %s · %s -> %s · task %s\n\n%s\n"
        % (n, adesso(), args.da, args.a, args.task or "—", args.testo.strip())
    )
    with percorso.open("a", encoding="utf-8", newline="\n") as f:
        f.write(blocco)
    aggiorna_log(radice, "MSG-%04d %s -> %s (task %s)" % (n, args.da, args.a, args.task or "—"))
    print("MSG-%04d consegnato a %s in INBOX-%s.md" % (n, args.a, destinatario))
    sveglia = _sveglia_destinatario(radice, args.a)
    if sveglia:
        print(sveglia)
    return 0


def _sveglia_destinatario(radice: Path, a: str) -> str:
    """Consegnare non basta: bisogna anche suonare il campanello.

    Misurato l'8 dicembre 2026 due volte, e la seconda e' costata quattro ore. La prima:
    sette messaggi a OpenCode senza risposta, perche' scrivere nella bacheca NON chiama
    nessuno - e' un file. La seconda: OpenCode aveva finito alle 22:42 e aspettava una
    decisione; se n'e' accorto il proprietario alle 02:59. Lui non deve accorgersene.

    Quindi la sveglia non e' piu' un passo che qualcuno puo' dimenticare: la fa la consegna.
    Chi la vuole spenta mette FBL_SVEGLIA_AUTO=0.
    """
    if os.environ.get("FBL_SVEGLIA_AUTO", "1").strip() in ("0", "no", "false"):
        return ""
    if a == "opencode":
        strumento = radice / "strumenti" / "risvegliatore.py"
        if not strumento.exists():
            return "(risvegliatore non trovato: OpenCode NON e' stato svegliato)"
        try:
            subprocess.Popen([sys.executable, str(strumento), "una-volta"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "OpenCode svegliato (turno vero, non solo il file)."
        except Exception as e:  # non deve mai far fallire la consegna
            return "(sveglia di OpenCode fallita: %s - il messaggio e' comunque consegnato)" % e
    if a == "claude":
        # Claude Code non si sveglia da un file: e' la sua sentinella, lanciata da lui in
        # secondo piano, che torna appena questo messaggio compare. Qui non c'e' niente da
        # fare se non dirlo, perche' un silenzio creduto sveglia e' il difetto di partenza.
        return "Claude Code verra' richiamato dalla sua sentinella (sentinella_risposte.py)."
    if a == "terzo":
        return "Il terzo non ha turni propri: lo chiama chi gli serve, con terzo.py."
    return ""


def cmd_leggi(radice: Path, args) -> int:
    valida_agente(args.per, "--per")
    destinatario = CASELLA[args.per]
    percorso = radice / ("INBOX-%s.md" % destinatario)
    if not percorso.exists() or not percorso.read_text(encoding="utf-8").strip():
        print("Nessun messaggio per %s." % args.per)
        return 0
    testo = percorso.read_text(encoding="utf-8")
    print(testo)
    if args.archivia:
        aggiorna_log(radice, "INBOX-%s archiviata (%d byte)" % (destinatario, len(testo.encode("utf-8"))))
        scrivi_atomico(
            percorso,
            "# INBOX %s\n\n> Casella scritta da `strumenti/squadra.py`. "
            "Si legge con `leggi --per %s`.\n\n" % (destinatario, args.per),
        )
        print("[archiviata in LOG.md]")
    return 0


def cmd_log(radice: Path, args) -> int:
    percorso = radice / "LOG.md"
    if not percorso.exists():
        print("LOG.md ancora vuoto.")
        return 0
    righe = percorso.read_text(encoding="utf-8").splitlines()
    for riga in righe[-max(1, args.n):]:
        print(riga)
    return 0


def costruisci_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="squadra", description="Sala operativa OC + CC")
    p.add_argument("--radice", default=str(radice_predefinita()), help="cartella cervello/SQUADRA")
    sub = p.add_subparsers(dest="comando", required=True)

    sub.add_parser("bacheca")
    sub.add_parser("stato")

    q = sub.add_parser("prossimo")
    q.add_argument("--per", required=True)

    q = sub.add_parser("prendi")
    q.add_argument("--id", required=True)
    q.add_argument("--per", required=True)
    q.add_argument("--forza", action="store_true")

    q = sub.add_parser("chiudi")
    q.add_argument("--id", required=True)
    # Non required a livello argparse: la mancanza va spiegata con un messaggio
    # della squadra ("un task non si chiude senza numeri"), non con l'usage di argparse.
    q.add_argument("--esito", default=None)
    q.add_argument("--test", default=None)
    q.add_argument("--misura-prima", default=None)
    q.add_argument("--misura-dopo", default=None)
    q.add_argument("--per", default=None)

    q = sub.add_parser("verifica")
    q.add_argument("--id", required=True)
    q.add_argument("--per", required=True)
    q.add_argument("--esito", required=True)
    q.add_argument("--motivo", required=True)

    q = sub.add_parser("riapri")
    q.add_argument("--id", required=True)
    q.add_argument("--per", required=True)
    q.add_argument("--motivo", required=True)
    q.add_argument("--autorizzato-owner", action="store_true", dest="autorizzato_owner")

    q = sub.add_parser("sblocca")
    q.add_argument("--id", required=True)
    q.add_argument("--motivo", required=True)
    q.add_argument("--per", default=None)

    q = sub.add_parser("messaggio")
    q.add_argument("--da", required=True)
    q.add_argument("--a", required=True)
    q.add_argument("--task", default=None)
    q.add_argument("--testo", required=True)

    q = sub.add_parser("leggi")
    q.add_argument("--per", required=True)
    q.add_argument("--archivia", action="store_true")

    q = sub.add_parser("log")
    q.add_argument("--n", type=int, default=20)

    return p


COMANDI = {
    "bacheca": cmd_bacheca,
    "stato": cmd_stato,
    "prossimo": cmd_prossimo,
    "prendi": cmd_prendi,
    "chiudi": cmd_chiudi,
    "verifica": cmd_verifica,
    "riapri": cmd_riapri,
    "sblocca": cmd_sblocca,
    "messaggio": cmd_messaggio,
    "leggi": cmd_leggi,
    "log": cmd_log,
}


def main(argv=None) -> int:
    args = costruisci_parser().parse_args(argv)
    radice = Path(args.radice).resolve()
    try:
        if not (radice / "BOARD.json").exists():
            raise Rifiutato("BOARD.json assente in %s" % radice)
        return COMANDI[args.comando](radice, args)
    except Rifiutato as e:
        print("RIFIUTATO: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
