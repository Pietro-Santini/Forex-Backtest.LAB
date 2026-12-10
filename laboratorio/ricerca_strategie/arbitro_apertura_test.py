# -*- coding: utf-8 -*-
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from arbitro_apertura import arbitra_apertura


def test_blocca_quando_stop_non_valido():
    r = arbitra_apertura(
        guardia_stop={"ok": False, "motivi": ["stop troppo vicino"]},
        guardia_rr={"ok": True},
        confidenza={"ok": True},
    )
    assert r["decisione"] == "NON_APRIRE"
    assert "stop troppo vicino" in r["motivo"]


def test_blocca_quando_news_blocca():
    r = arbitra_apertura(
        guardia_stop={"ok": True},
        guardia_rr={"ok": True},
        confidenza={"ok": True},
        news={"blocca": True, "motivo": "evento high impact"},
    )
    assert r["decisione"] == "NON_APRIRE"
    assert "evento high impact" in r["motivo"]


def test_attendi_quando_dati_insufficienti():
    r = arbitra_apertura(
        guardia_stop={"ok": True},
        guardia_rr={"ok": True},
        confidenza={"ok": True},
        contesto={"dati_ok": False, "motivo": "storico M1 incompleto"},
    )
    assert r["decisione"] == "ATTENDI"
    assert "storico M1 incompleto" in r["motivo"]


def test_attendi_se_mancano_guardie_essenziali():
    r = arbitra_apertura(confidenza={"ok": True})
    assert r["decisione"] == "ATTENDI"
    assert "guardia_stop mancante" in r["motivo"]


def test_apri_solo_quando_controlli_superati():
    r = arbitra_apertura(
        guardia_stop={"ok": True},
        guardia_rr={"ok": True},
        confidenza={"ok": True},
        news={"blocca": False},
        contesto={"dati_ok": True, "sessione_ok": True, "spread_ok": True},
    )
    assert r["decisione"] == "APRI"
    assert r["motivo"] == "controlli superati"


def test_blocco_vince_su_attesa():
    r = arbitra_apertura(
        guardia_stop={"ok": False, "motivo": "stop invalido"},
        guardia_rr={"ok": True},
        contesto={"dati_ok": False, "motivo": "dati incompleti"},
    )
    assert r["decisione"] == "NON_APRIRE"
    assert "stop invalido" in r["motivo"]
