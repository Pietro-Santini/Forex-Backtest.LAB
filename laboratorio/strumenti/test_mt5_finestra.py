"""Banco del guardiano della finestra MT5.

Due cose da tenere ferme, e nessuna delle due e' «funziona»: che resti INNOCUO (non chiude
MT5, non manda ordini) e che riduca a ICONA invece di nascondere, perche' una finestra
nascosta sparisce dalla barra e il proprietario non la ritrova piu'.
"""
from __future__ import annotations

import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE / "laboratorio" / "strumenti"))

import mt5_finestra as mf  # noqa: E402

SORGENTE = (RADICE / "laboratorio" / "strumenti" / "mt5_finestra.py").read_text(encoding="utf-8")
COLLAUDO = (RADICE / "laboratorio" / "collauda.sh").read_text(encoding="utf-8")


def test_riduce_a_icona_e_non_nasconde():
    """SW_HIDE toglierebbe la finestra anche dalla barra: non e' quello che e' stato chiesto."""
    assert mf.SW_SHOWMINNOACTIVE == 7
    assert "SW_HIDE" not in SORGENTE
    assert "ShowWindow(hwnd, SW_SHOWMINNOACTIVE)" in SORGENTE


def test_non_chiude_mt5_e_non_manda_ordini():
    for vietato in ("TerminateProcess", "taskkill", "WM_CLOSE", "order_send", "shutdown()"):
        assert vietato not in SORGENTE, f"il guardiano non deve contenere {vietato!r}"


def test_guarda_solo_il_terminale_mt5():
    """Ridurre a icona la finestra sbagliata darebbe piu' fastidio del problema che risolve."""
    assert mf.PROGRAMMA == "terminal64.exe"


def test_fuori_da_windows_non_fa_niente():
    """Il collaudo gira anche su GitHub, dove MT5 non esiste: li' deve tacere, non rompere."""
    assert "if sys.platform == \"win32\"" in SORGENTE
    if sys.platform != "win32":
        assert mf.finestre_mt5() == []
        assert mf.riduci_a_icona() == 0


def test_il_collaudo_accende_e_spegne_il_guardiano():
    """Un guardiano che resta acceso dopo il collaudo terrebbe MT5 giu' anche mentre il
    proprietario la usa: va spento all'uscita, qualunque sia l'uscita."""
    assert "mt5_finestra.py sorveglia" in COLLAUDO
    assert 'kill "$_GUARDIANO_MT5"' in COLLAUDO
    i_kill = COLLAUDO.index('kill "$_GUARDIANO_MT5"')
    i_trap = COLLAUDO.index("trap _chiusura EXIT")
    assert i_kill < i_trap, "lo spegnimento deve stare dentro _chiusura, che e' sul trap EXIT"


def test_su_github_il_guardiano_non_parte():
    """Su CI non c'e' nessuna finestra e nessuno che guarda: un processo in piu' e' solo rischio."""
    assert 'if [ -z "${CI:-}" ]' in COLLAUDO
