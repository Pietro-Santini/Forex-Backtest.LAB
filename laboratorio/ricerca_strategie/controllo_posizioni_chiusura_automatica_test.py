"""SEGNALATO dal proprietario (2 dicembre 2026, notte): FBL_CHIUSURA_AUTOMATICA viveva solo
come variabile d'ambiente del sistema, senza nessun interruttore nel pannello Bot automatico -
l'allineamento stop loss e la chiusura per rottura struttura venivano calcolati ma mai inviati
per davvero. Richiesto: un interruttore vero, ACCESO di default. Nessuna prova usa la rete:
env_da_impostazioni_py() e' una funzione pura.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import controllo_posizioni_loop as cpl  # noqa: E402


def test_senza_impostazioni_salvate_resta_acceso_di_default():
    env = cpl.env_da_impostazioni_py(None, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_pannello_vuoto_resta_acceso_di_default():
    env = cpl.env_da_impostazioni_py({"generale": {}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_salvataggio_vecchio_senza_la_chiave_resta_acceso():
    """Un pannello salvato prima che esistesse questo interruttore non deve spegnerlo."""
    env = cpl.env_da_impostazioni_py({"generale": {"tettoAsset": 5, "rrMinimo": 1.5}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_spento_esplicito_nel_pannello_spegne_davvero():
    env = cpl.env_da_impostazioni_py({"generale": {"chiusuraAutomatica": False}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "0"


def test_acceso_esplicito_nel_pannello_resta_acceso():
    env = cpl.env_da_impostazioni_py({"generale": {"chiusuraAutomatica": True}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_leggi_impostazioni_bot_torna_none_se_il_ponte_non_risponde():
    assert cpl.leggi_impostazioni_bot(bridge="http://127.0.0.1:1", timeout=1) is None
