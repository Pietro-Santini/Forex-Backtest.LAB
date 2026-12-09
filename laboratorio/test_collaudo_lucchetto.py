# -*- coding: utf-8 -*-
"""Un collaudo alla volta.

Il 9 dicembre 2026 due collaudi partiti insieme (il mio e quello di OpenCode) hanno scritto
sullo stesso laboratorio/risultati/ultimo.md: due intestazioni e due righe «Falliti:», una
verde e una rossa. La pubblicazione si decide da quella riga, quindi un rapporto con due
esiti e' peggio di nessun rapporto. Questo banco tiene fermo il lucchetto.
"""
import os
import shutil
import subprocess
import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCK = os.path.join(RADICE, "laboratorio", "risultati", "collaudo.lock")


def _bash():
    return shutil.which("bash")


@pytest.mark.skipif(not _bash(), reason="serve bash")
def test_secondo_collaudo_si_rifiuta_se_uno_e_in_corso():
    """Con un lucchetto appena fatto, il secondo collaudo non parte: esce 2 e non scrive."""
    gia_presente = os.path.isdir(LOCK)
    if not gia_presente:
        os.makedirs(LOCK)
        with open(os.path.join(LOCK, "pid"), "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
    try:
        p = subprocess.run(
            [_bash(), "laboratorio/collauda.sh"],
            cwd=RADICE, capture_output=True, text=True, timeout=60,
        )
        assert p.returncode == 2, p.stdout[-800:] + p.stderr[-800:]
        assert "COLLAUDO GIA'" in p.stderr
    finally:
        if not gia_presente:
            shutil.rmtree(LOCK, ignore_errors=True)


def test_il_lucchetto_e_scritto_nello_script():
    """Se qualcuno toglie il lucchetto, questo banco diventa rosso."""
    with open(os.path.join(RADICE, "laboratorio", "collauda.sh"), encoding="utf-8") as f:
        testo = f.read()
    assert 'LOCK="$R/collaudo.lock"' in testo
    assert 'mkdir "$LOCK"' in testo
    assert 'rm -rf "$LOCK"' in testo  # rilasciato alla chiusura
    # Il lucchetto NON si misura sul processo: su Windows kill -0 su un PID forestiero
    # risponde sempre no, e lo script partirebbe comunque (misurato il 9 dicembre 2026).
    righe_vive = [r for r in testo.splitlines() if "kill -0" in r and not r.lstrip().startswith("#")]
    assert righe_vive == [], righe_vive
    assert "TETTO_LUCCHETTO_MIN" in testo
