#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C-1 — INVENTARIO dei file del repository (misura, sola lettura).

Per ogni file: percorso, dimensione, ultima modifica, se e' tracciato da git, se e' ignorato,
e se il suo NOME compare referenziato da qualche file tracciato (un indizio grezzo di uso, non una
prova: un file puo' essere caricato per nome costruito a pezzi).

Uso:
    python laboratorio/ricerca_strategie/inventario_repo.py [--radice .] [--csv PERCORSO]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

CARTELLE_FUORI = {".git", "node_modules", ".pytest_cache", "__pycache__", ".venv", "venv"}
# I worktree copiano mezzo repository: contarli gonfia l'inventario senza dire niente di utile.
CARTELLE_FUORI |= {"worktrees"}
# Le estensioni che sanno "parlare" di un altro file per nome.
ESTENSIONI_TESTO = (".py", ".mjs", ".js", ".html", ".md", ".json", ".txt", ".sh", ".iss", ".bat", ".cmd", ".yml", ".yaml", ".toml", ".cfg", ".css")


def git_tracciati(radice: Path) -> Dict[str, str]:
    """percorso (relativo) -> stato git ('tracked', 'ignored', 'untracked')."""
    out: Dict[str, str] = {}
    try:
        r = subprocess.run(["git", "ls-files"], cwd=str(radice), capture_output=True, text=True, encoding="utf-8")
        for riga in r.stdout.splitlines():
            if riga.strip():
                out[riga.strip()] = "tracked"
    except Exception:
        pass
    try:
        r = subprocess.run(["git", "status", "--porcelain", "--ignored"], cwd=str(radice),
                           capture_output=True, text=True, encoding="utf-8")
        for riga in r.stdout.splitlines():
            if len(riga) < 4:
                continue
            stato, percorso = riga[:2], riga[3:].strip()
            if stato == "!!":
                out[percorso] = "ignored"
            elif stato.strip() == "??" and percorso not in out:
                out[percorso] = "untracked"
    except Exception:
        pass
    return out


def file_di_testo(radice: Path, fuori=CARTELLE_FUORI):
    for dirpath, dirnames, filenames in os.walk(radice):
        dirnames[:] = [d for d in dirnames if d not in fuori]
        for nome in filenames:
            if not nome.endswith(ESTENSIONI_TESTO):
                continue
            yield Path(dirpath) / nome


def indice_nomi(radice: Path) -> Dict[str, int]:
    """nome file (con estensione) -> in quanti file tracciati il nome compare scritto."""
    tracciati = git_tracciati(radice)
    conta: Dict[str, int] = {}
    for p in file_di_testo(radice):
        rel = str(p.relative_to(radice)).replace("\\", "/")
        if tracciati.get(rel) != "tracked":
            continue
        try:
            testo = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for nome in set(n for n in os.listdir(p.parent) if n.endswith(ESTENSIONI_TESTO)):
            if nome in testo:
                conta[nome] = conta.get(nome, 0) + 1
    return conta


def inventario(radice: Path, tracciati: Optional[Dict[str, str]] = None,
               nomi: Optional[Dict[str, int]] = None) -> List[Dict[str, object]]:
    tracciati = tracciati if tracciati is not None else git_tracciati(radice)
    nomi = nomi if nomi is not None else indice_nomi(radice)
    righe: List[Dict[str, object]] = []
    per_impronta: Dict[str, List[str]] = {}
    for p in sorted(radice.rglob("*")):
        if not p.is_file():
            continue
        if any(parte in CARTELLE_FUORI for parte in p.parts):
            continue
        rel = str(p.relative_to(radice)).replace("\\", "/")
        try:
            st = p.stat()
            contenuto = p.read_bytes()
        except Exception:
            continue
        import hashlib
        impronta = hashlib.sha1(contenuto).hexdigest()[:12]
        per_impronta.setdefault(impronta, []).append(rel)
        righe.append({
            "percorso": rel,
            "byte": st.st_size,
            "modificato_utc": dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).isoformat(),
            "git": tracciati.get(rel, "untracked"),
            "estensioni": p.suffix.lower(),
            "riferito_in_file_tracciati": nomi.get(p.name, 0),
            "impronta": impronta,
        })
    # Doppioni veri: stesso contenuto in piu' percorsi (misurato, non sospettato).
    doppioni = {k: v for k, v in per_impronta.items() if len(v) > 1}
    for r in righe:
        r["doppioni_stesso_contenuto"] = len(doppioni.get(r["impronta"], []))
    return righe


def principale(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Inventario file del repository (sola lettura).")
    ap.add_argument("--radice", default=".")
    ap.add_argument("--csv", default="")
    argomenti = ap.parse_args(argv)
    radice = Path(argomenti.radice).resolve()
    righe = inventario(radice)

    per_est: Dict[str, int] = {}
    per_git: Dict[str, int] = {}
    orfani: List[Dict[str, object]] = []
    doppioni: List[Dict[str, object]] = []
    for r in righe:
        per_est[r["estensioni"]] = per_est.get(r["estensioni"], 0) + 1
        per_git[r["git"]] = per_git.get(r["git"], 0) + 1
        # "orfano grezzo": nessun file tracciato cita il suo nome. Non e' una prova di inutilita'
        # (i nomi possono essere costruiti a pezzi), e' un elenco da guardare, non da cancellare.
        if r["riferito_in_file_tracciati"] == 0:
            orfani.append(r)
        if r["doppioni_stesso_contenuto"] > 1:
            doppioni.append(r)

    print("file totali: %d" % len(righe))
    print("doppioni veri (stesso contenuto in piu' percorsi): %d file in %d gruppi"
          % (len(doppioni), len({r["impronta"] for r in doppioni})))
    for r in doppioni[:10]:
        print("  %-46s x%d" % (r["percorso"][:46], r["doppioni_stesso_contenuto"]))
    print("per stato git: %s" % per_git)
    print("per estensione (prime 10): %s"
          % sorted(per_est.items(), key=lambda x: -x[1])[:10])
    print("file il cui nome non compare in nessun file tracciato: %d" % len(orfani))
    for r in orfani[:25]:
        print("  %-58s %8d byte  %s" % (r["percorso"][:58], r["byte"], r["git"]))

    if argomenti.csv:
        percorso = Path(argomenti.csv)
        percorso.parent.mkdir(parents=True, exist_ok=True)
        with percorso.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(righe[0].keys()) if righe else [])
            w.writeheader()
            for r in righe:
                w.writerow(r)
        print("scritto: %s" % percorso)
    return 0


if __name__ == "__main__":
    sys.exit(principale())