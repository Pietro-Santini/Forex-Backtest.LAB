# -*- coding: utf-8 -*-
"""Banco dell'inventario file (C-1): misura comportamento su casi costruiti a mano.

Crea una cartella finta con file noti e verifica che l'inventario dica il vero:
stato git, riferimento per nome, esclusione delle cartelle sporche, doppioni per contenuto.

    python -m pytest laboratorio/ricerca_strategie/test_inventario_repo.py -q
"""

import os
import sys
from pathlib import Path

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

import inventario_repo as INV  # noqa: E402


def albero(tmp_path: Path):
    (tmp_path / "laboratorio").mkdir()
    (tmp_path / "laboratorio" / "usato.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "laboratorio" / "usato.py").write_text(
        "import usato\n", encoding="utf-8")   # riferimento interno
    (tmp_path / "laboratorio" / "solo.md").write_text("nota\n", encoding="utf-8")
    (tmp_path / "laboratorio" / "copia_a.txt").write_text("stesso contenuto\n", encoding="utf-8")
    (tmp_path / "laboratorio" / "copia_b.txt").write_text("stesso contenuto\n", encoding="utf-8")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "sporco.js").write_text("y\n", encoding="utf-8")
    (tmp_path / ".claude" / "worktrees").mkdir(parents=True)
    (tmp_path / ".claude" / "worktrees" / "copia.md").write_text("z\n", encoding="utf-8")
    return tmp_path


def test_stato_git_e_riferimenti_misurati_su_cartella_finta(tmp_path):
    albero(tmp_path)
    tracciati = {"laboratorio/usato.py": "tracked", "laboratorio/solo.md": "tracked"}
    nomi = {"usato.py": 1, "solo.md": 0, "copia_a.txt": 0, "copia_b.txt": 0}
    righe = INV.inventario(tmp_path, tracciati=tracciati, nomi=nomi)
    per = {r["percorso"]: r for r in righe}

    assert "laboratorio/usato.py" in per
    assert per["laboratorio/usato.py"]["git"] == "tracked"
    # un file citato da un file tracciato viene marcato, gli altri no
    assert per["laboratorio/usato.py"]["riferito_in_file_tracciati"] == 1
    assert per["laboratorio/solo.md"]["riferito_in_file_tracciati"] == 0
    # non tracciato -> lo stato lo dice, non lo inventa
    assert per["laboratorio/copia_a.txt"]["git"] == "untracked"


def test_cartelle_sporche_e_worktree_esclusi(tmp_path):
    albero(tmp_path)
    righe = INV.inventario(tmp_path, tracciati={}, nomi={})
    percorsi = {r["percorso"] for r in righe}
    assert "node_modules/sporco.js" not in percorsi, "le cartelle sporche non si inventariano"
    assert ".claude/worktrees/copia.md" not in percorsi, "i worktree gonfiano l'inventario: esclusi"
    assert len(percorsi) == 4, percorsi


def test_doppioni_stesso_contenuto_misurati_non_sospettati(tmp_path):
    albero(tmp_path)
    righe = INV.inventario(tmp_path, tracciati={}, nomi={})
    per = {r["percorso"]: r for r in righe}
    # le due copie hanno lo stesso contenuto: il gruppo doppioni vale 2
    assert per["laboratorio/copia_a.txt"]["doppioni_stesso_contenuto"] == 2
    assert per["laboratorio/copia_b.txt"]["doppioni_stesso_contenuto"] == 2
    # il file diverso non e' in nessun gruppo: 0, non 1
    assert per["laboratorio/solo.md"]["doppioni_stesso_contenuto"] == 0


def test_impronta_stabile_per_lo_stesso_contenuto(tmp_path):
    albero(tmp_path)
    righe = INV.inventario(tmp_path, tracciati={}, nomi={})
    per = {r["percorso"]: r for r in righe}
    assert per["laboratorio/copia_a.txt"]["impronta"] == per["laboratorio/copia_b.txt"]["impronta"]
    assert per["laboratorio/copia_a.txt"]["impronta"] != per["laboratorio/solo.md"]["impronta"]


def test_repo_vero_ha_numeri_coerenti(tmp_path):
    # Sulla radice vera: l'inventario deve elencare file che esistono davvero (non ne inventa).
    # Lo stato git si inietta: leggerlo da git qui renderebbe il banco lento senza misurare di piu'.
    radice = Path(QUI).resolve().parents[1]  # .../laboratorio/ricerca_strategie -> radice del repo
    righe = INV.inventario(radice, tracciati={}, nomi={})
    assert len(righe) > 100, "il repository vero ha molti piu' di 100 file fuori dalle cartelle sporche"
    mancanti = [r["percorso"] for r in righe if not (radice / r["percorso"]).exists()]
    assert mancanti == [], mancanti[:3]


def test_stato_git_letto_davvero_sul_repo(tmp_path):
    # git_tracciati() deve trovare i file tracciati (misurato: 0 se git non risponde).
    radice = Path(QUI).resolve().parents[1]   # .../laboratorio/ricerca_strategie -> radice del repo
    tracciati = INV.git_tracciati(radice)
    assert sum(1 for v in tracciati.values() if v == "tracked") > 500, tracciati.get("app.html")