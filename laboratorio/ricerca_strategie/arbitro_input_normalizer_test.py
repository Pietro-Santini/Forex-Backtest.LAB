# -*- coding: utf-8 -*-
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from arbitro_input_normalizer import normalizza_riga_per_arbitro
from arbitro_apertura import arbitra_apertura


def test_normalizza_confidenza_ok():
    inp = normalizza_riga_per_arbitro({"confidenza_punteggio": 65, "soglia_confidenza": 58})
    assert inp["confidenza"]["ok"] is True
    r = arbitra_apertura(**inp)
    assert r["decisione"] == "ATTENDI"  # mancano guardie


def test_normalizza_news_blocca_da_evento():
    inp = normalizza_riga_per_arbitro({"news": {"evento_bloccante": {"nome": "NFP"}, "motivo": "NFP"}, "guardia_stop": {"ok": True}, "guardia_rr": {"ok": True}, "confidenza_punteggio": 70, "soglia_confidenza": 50})
    assert inp["news"]["blocca"] is True
    r = arbitra_apertura(**inp)
    assert r["decisione"] == "NON_APRIRE"


def test_normalizza_dati_mancanti():
    inp = normalizza_riga_per_arbitro({"motivo": "prezzo vivo non disponibile", "guardia_stop": {"ok": True}, "guardia_rr": {"ok": True}, "confidenza_punteggio": 80, "soglia_confidenza": 50})
    assert inp["contesto"]["dati_ok"] is False
    r = arbitra_apertura(**inp)
    assert r["decisione"] == "ATTENDI"
