# -*- coding: utf-8 -*-
"""Collaudo mirato: gruppi giusti, file separato, completo intatto."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

RADICE = Path(__file__).resolve().parents[1]
SCRIPT = RADICE / "laboratorio" / "collauda.sh"


def _bash():
    return shutil.which("bash")


def _run(cmd, cwd, env=None):
    e = os.environ.copy()
    if env:
        e.update(env)
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=e, timeout=60)


def _repo_tmp():
    d = Path(tempfile.mkdtemp(prefix="collaudo-mirato-"))
    (d / "laboratorio" / "risultati").mkdir(parents=True)
    (d / "laboratorio").mkdir(exist_ok=True)
    shutil.copy2(SCRIPT, d / "laboratorio" / "collauda.sh")
    _run(["git", "init"], d)
    _run(["git", "config", "user.email", "t@t.test"], d)
    _run(["git", "config", "user.name", "t"], d)
    (d / "base.txt").write_text("x", encoding="utf-8")
    _run(["git", "add", "base.txt"], d)
    _run(["git", "commit", "-m", "base"], d)
    return d


def _gruppi_per_file(relpath: str | None, args=None):
    d = _repo_tmp()
    try:
        if relpath:
            p = d / relpath
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("cambio", encoding="utf-8")
        cmd = [_bash(), "laboratorio/collauda.sh", "--stampa-gruppi"] + (args or [])
        r = _run(cmd, d)
        assert r.returncode == 0, r.stdout + "\n" + r.stderr
        out = r.stdout + "\n" + r.stderr
        info = {}
        for line in out.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                info[k.strip()] = v.strip()
        return info, out
    finally:
        shutil.rmtree(d, ignore_errors=True)


@pytest.mark.skipif(not _bash(), reason="serve bash")
def test_app_html_accende_solo_app_e_motore():
    info, out = _gruppi_per_file("app.html", ["--mirato"])
    attivi = info.get("GRUPPI_ATTIVI", "").split()
    assert "APP" in attivi, out
    assert "MOTORE" in attivi, out
    assert "PONTE" not in attivi, out
    assert "SEGNALI" not in attivi, out
    assert "SQUADRA" not in attivi, out


@pytest.mark.skipif(not _bash(), reason="serve bash")
def test_bridge_accende_ponte_e_motore():
    info, out = _gruppi_per_file("installer_build/build/bridge.py", ["--mirato"])
    attivi = info.get("GRUPPI_ATTIVI", "").split()
    assert "PONTE" in attivi, out
    assert "MOTORE" in attivi, out
    assert "APP" not in attivi, out


@pytest.mark.skipif(not _bash(), reason="serve bash")
def test_file_cervello_accende_solo_motore():
    info, out = _gruppi_per_file("cervello/nota.md", ["--mirato"])
    assert info.get("GRUPPI_ATTIVI", "").split() == ["MOTORE"], out


@pytest.mark.skipif(not _bash(), reason="serve bash")
def test_nessuna_modifica_accende_solo_motore():
    info, out = _gruppi_per_file(None, ["--mirato"])
    assert info.get("GRUPPI_ATTIVI", "").split() == ["MOTORE"], out


@pytest.mark.skipif(not _bash(), reason="serve bash")
def test_mirato_scrive_ultimo_mirato_non_ultimo():
    info, out = _gruppi_per_file("cervello/nota.md", ["--mirato"])
    assert info.get("OUT") == "laboratorio/risultati/ultimo_mirato.md", out
    assert info.get("MIRATO") == "1", out


@pytest.mark.skipif(not _bash(), reason="serve bash")
def test_senza_flag_resta_completo():
    info, out = _gruppi_per_file("app.html", [])
    assert info.get("OUT") == "laboratorio/risultati/ultimo.md", out
    assert info.get("MIRATO") == "0", out


def test_script_contiene_vincoli():
    t = SCRIPT.read_text(encoding="utf-8")
    assert "ultimo_mirato.md" in t
    assert "--mirato" in t
    assert "GRUPPO_CORRENTE=" in t
