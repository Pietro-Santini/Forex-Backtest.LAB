"""Aspetta che qualcuno della squadra risponda, e lo dice. Nessuno resta inchiodato.

PERCHE' (9 dicembre 2026, ordine del proprietario). OpenCode aveva finito alle 22:42 e aveva
chiesto una decisione; nessuno se n'e' accorto fino alle 02:59, quando e' stato il proprietario
a dire «qualcosa mi sa che si e' bloccato». Quattro ore perse, e soprattutto: **non deve essere
lui ad accorgersene**. «Deve essere automatica la cosa.»

Come funziona. Questo programma si mette davanti a una casella e NON torna finche' non arriva
un messaggio nuovo (o finche' non scade il tempo). Lanciato in secondo piano da Claude Code,
la sua uscita e' la sveglia: appena OpenCode o il terzo rispondono, CC viene richiamato e
verifica subito, senza che nessuno debba chiederglielo.

Non legge il contenuto per decidere niente: guarda solo se e' comparso un MSG con un numero
piu' alto di quello che c'era quando e' partito. Il giudizio resta di chi legge.
"""
from __future__ import annotations

import argparse
import re
import time
from pathlib import Path

RADICE = Path(__file__).resolve().parents[3]
SQUADRA = RADICE / "cervello" / "SQUADRA"
CASELLA = {"claude": "CLAUDE", "opencode": "OPENCODE", "terzo": "TERZO", "owner": "PROPRIETARIO"}
NUMERO = re.compile(r"^### (MSG-(\d+))\b", re.MULTILINE)


def percorso_casella(per: str) -> Path:
    return SQUADRA / f"INBOX-{CASELLA[per]}.md"


def ultimo_numero(per: str) -> int:
    f = percorso_casella(per)
    if not f.exists():
        return 0
    numeri = [int(n) for _, n in NUMERO.findall(f.read_text(encoding="utf-8", errors="replace"))]
    return max(numeri) if numeri else 0


def _blocco(per: str, numero: int) -> str:
    testo = percorso_casella(per).read_text(encoding="utf-8", errors="replace")
    inizio = testo.find(f"### MSG-{numero:04d}")
    if inizio < 0:
        return ""
    fine = testo.find("\n---\n", inizio)
    return testo[inizio: fine if fine > 0 else len(testo)]


def attendi(per: str, secondi: float, intervallo: float = 10.0) -> dict:
    """Torna appena arriva un messaggio nuovo, o a tempo scaduto. Non decide niente."""
    partenza = ultimo_numero(per)
    scadenza = time.time() + secondi
    while time.time() < scadenza:
        adesso = ultimo_numero(per)
        if adesso > partenza:
            return {"arrivato": True, "numero": adesso, "testo": _blocco(per, adesso)}
        time.sleep(intervallo)
    return {"arrivato": False, "numero": partenza,
            "motivo": f"nessuna risposta in {secondi/60:.0f} minuti: e' un silenzio, "
                      f"non un via libera - va guardato"}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Aspetta una risposta nella casella di qualcuno.")
    p.add_argument("--per", default="claude", choices=sorted(CASELLA))
    p.add_argument("--secondi", type=float, default=3600)
    p.add_argument("--intervallo", type=float, default=10.0)
    a = p.parse_args(argv)
    r = attendi(a.per, a.secondi, a.intervallo)
    if r["arrivato"]:
        corpo = f"RISPOSTA ARRIVATA: MSG-{r['numero']:04d}\n{r['testo'][:4000]}"
    else:
        corpo = f"SILENZIO: {r['motivo']}"
    try:
        print(corpo)
    except UnicodeEncodeError:
        import sys
        sys.stdout.buffer.write(corpo.encode("utf-8", errors="replace"))
        sys.stdout.buffer.write(b"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
