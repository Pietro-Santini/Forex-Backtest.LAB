# -*- coding: utf-8 -*-
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from decisione_condivisa_a4 import (
    valida_apertura, GuardiaStop, GuardiaRR, Confidenza, News, Contesto,
    guardia_stop_da_dati, guardia_rr_da_dati, confidenza_da_dati, news_da_dati, contesto_da_dati,
)


def _base_args(**overrides):
    base = dict(
        guardia_stop=GuardiaStop(ok=True),
        guardia_rr=GuardiaRR(ok=True),
        confidenza=Confidenza(ok=True, punteggio=60, soglia=50),
        news=News(blocca=False),
        contesto=Contesto(dati_ok=True, sessione_ok=True, spread_ok=True),
    )
    base.update(overrides)
    return base


def test_apri_controlli_ok():
    dec, motivo, dettagli = valida_apertura(**_base_args())
    assert dec == "APRI"
    assert motivo == "controlli superati"


def test_blocca_stop_non_valido():
    dec, motivo, dettagli = valida_apertura(**_base_args(
        guardia_stop=GuardiaStop(ok=False, motivo="stop troppo vicino"),
    ))
    assert dec == "NON_APRIRE"
    assert "stop troppo vicino" in motivo


def test_blocca_news():
    dec, motivo, dettagli = valida_apertura(**_base_args(
        news=News(blocca=True, motivo="NFP"),
    ))
    assert dec == "NON_APRIRE"
    assert "NFP" in motivo


def test_attendi_dati_mancanti():
    dec, motivo, dettagli = valida_apertura(**_base_args(
        contesto=Contesto(dati_ok=False, motivo="storico M1 incompleto"),
    ))
    assert dec == "ATTENDI"
    assert "storico M1 incompleto" in motivo


def test_attendi_se_guardie_mancanti():
    dec, motivo, dettagli = valida_apertura(**_base_args(
        guardia_stop=None,
        guardia_rr=None,
    ))
    assert dec == "ATTENDI"
    assert "guardia_stop mancante" in motivo


def test_blocco_vince_su_attesa():
    dec, motivo, dettagli = valida_apertura(**_base_args(
        guardia_stop=GuardiaStop(ok=False, motivo="stop invalido"),
        contesto=Contesto(dati_ok=False, motivo="dati incompleti"),
    ))
    assert dec == "NON_APRIRE"
    assert "stop invalido" in motivo


def test_guardia_stop_da_dati_blocca_sotto_minimo():
    gs = guardia_stop_da_dati(
        distanza_stop_prezzo=0.30, spread_prezzo=0.20,
        asset="XAUUSD", timeframe="M1", cambi=1.152, quota_atr=0.10
    )
    assert gs.ok is False
    assert "sotto minimo dinamico" in gs.motivo


def test_guardia_rr_da_dati():
    gr = guardia_rr_da_dati(rr_calcolato=1.5, minimo_rr=1.0)
    assert gr.ok is True
    gr2 = guardia_rr_da_dati(rr_calcolato=0.8, minimo_rr=1.0)
    assert gr2.ok is False


def test_confidenza_da_dati():
    cf = confidenza_da_dati(punteggio=65, soglia=50)
    assert cf.ok is True
    cf2 = confidenza_da_dati(punteggio=40, soglia=50)
    assert cf2.ok is False


def test_news_da_dati():
    nw = news_da_dati({"nome": "NFP"}, "NFP alto impatto")
    assert nw.blocca is True
    nw2 = news_da_dati(None)
    assert nw2.blocca is False


def test_dict_input_normalization():
    dec, motivo, dettagli = valida_apertura(
        guardia_stop={"ok": True},
        guardia_rr={"ok": True},
        confidenza={"ok": True, "punteggio": 70, "soglia": 50},
        news={"blocca": False},
        contesto={"dati_ok": True, "sessione_ok": True, "spread_ok": True},
    )
    assert dec == "APRI"
