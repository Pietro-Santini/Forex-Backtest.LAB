# -*- coding: utf-8 -*-
"""Banco del calcolo A2: misura COMPORTAMENTO su casi con numeri noti,
costruiti a mano. Non cerca stringhe nel sorgente.

Esecuzione:
    python -m pytest laboratorio/ricerca_strategie/a2_misure_test.py -q
"""

import os
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

import a2_misure as A  # noqa: E402


def t(profit, **kw):
    """Trade minimo, con i campi che servono al caso."""
    d = {
        "profit": profit,
        "symbol": "XAUUSD",
        "side": "BUY",
        "volume": 0.1,
        "priceOpen": 2000.0,
        "sl": 1990.0,
        "tp": 2020.0,
        "timeOpen": 1795755635,
        "timeClose": 1795756967,
        "_stato": "calcolato",
        "_mfe": None,
    }
    d.update(kw)
    return d


# ---------------------------------------------------------------- WR e PF
def test_wr_pf_tre_trade_uno_vince_due_perdono():
    # +100, -50, -50 => WR 33.33%, PF = 100 / 100 = 1.00
    esito = A.wr_pf([t(100.0), t(-50.0), t(-50.0)])
    assert esito["n"] == 3
    assert esito["vincenti"] == 1
    assert esito["perdenti"] == 2
    assert esito["wr"] == pytest.approx(100.0 / 3.0)
    assert esito["pf"] == pytest.approx(1.0)


def test_profit_zero_non_e_un_vincente():
    # +10, 0 => WR 50%, PF non calcolabile (nessun perdente)
    esito = A.wr_pf([t(10.0), t(0.0)])
    assert esito["vincenti"] == 1
    assert esito["piatti"] == 1
    assert esito["wr"] == pytest.approx(50.0)
    assert esito["pf"] is None  # denominatore zero: dichiarato, non "infinito"


def test_wr_pf_lista_vuota():
    esito = A.wr_pf([])
    assert esito["n"] == 0
    assert esito["wr"] is None
    assert esito["pf"] is None


# ---------------------------------------------------------------- filtri
def test_misura_filtro_scarta_un_perdente():
    # base: +100, -50, -50 (WR 33.33, PF 1.00). Scarto il primo -50:
    # restano +100, -50 => WR 50%, PF = 100/50 = 2.00
    trades = [t(100.0), t(-50.0), t(-50.0)]
    r = A.misura_filtro(trades, lambda x: x["profit"] != -50.0 or x is trades[1], "prova")
    # il predicato tiene tutto tranne trades[2]
    assert r["scartati"] == 1
    assert r["rimasti"] == 2
    assert r["prima"]["wr"] == pytest.approx(100.0 / 3.0)
    assert r["dopo"]["wr"] == pytest.approx(50.0)
    assert r["prima"]["pf"] == pytest.approx(1.0)
    assert r["dopo"]["pf"] == pytest.approx(2.0)
    assert r["vincenti_scartati"] == 0
    assert r["perdenti_scartati"] == 1


def test_misura_filtro_scarta_un_vincente():
    trades = [t(100.0), t(-50.0), t(-50.0)]
    i_vincente = 0
    r = A.misura_filtro(trades, lambda x: x is not trades[i_vincente], "via il vincente")
    assert r["scartati"] == 1
    assert r["rimasti"] == 2
    assert r["vincenti_scartati"] == 1
    assert r["perdenti_scartati"] == 0
    assert r["dopo"]["wr"] == pytest.approx(0.0)
    assert r["dopo"]["pf"] == pytest.approx(0.0)


# ---------------------------------------------------------------- percentili
def test_percentili_nearest_rank_su_dieci_valori():
    v = list(range(1, 11))  # 1..10
    ps = A.percentili(v)
    assert ps[10] == 1
    assert ps[25] == 3
    assert ps[50] == 5
    assert ps[75] == 8
    assert ps[90] == 9
    assert ps["_n"] == 10


def test_percentili_ignorano_i_none_e_lista_vuota():
    ps = A.percentili([None, 2.0, None, 4.0])
    assert ps["_n"] == 2
    assert ps[50] == 2.0
    assert A.percentili([])[50] is None


# ---------------------------------------------------------------- rischio (trappola Number(null))
def test_rischio_sl_mancante_o_non_positivo_e_none():
    assert A.rischio(t(1.0, sl=None)) is None
    assert A.rischio(t(1.0, sl=0.0)) is None
    assert A.rischio(t(1.0, sl=2000.0)) is None  # distanza zero: non e' un rischio


def test_rischio_e_distanza_assoluta_nei_due_versi():
    assert A.rischio(t(1.0, side="BUY", priceOpen=2000.0, sl=1990.0)) == pytest.approx(10.0)
    assert A.rischio(t(1.0, side="SELL", priceOpen=2000.0, sl=2010.0)) == pytest.approx(10.0)


def test_rr_teorico_e_mancanza_di_tp():
    # TP a 2020, SL a 1990, entry 2000 => 20/10 = 2.0
    assert A.rr_teorico(t(1.0)) == pytest.approx(2.0)
    assert A.rr_teorico(t(1.0, tp=None)) is None


def test_sl_percento_e_pip_per_asset():
    xau = t(1.0, symbol="XAUUSD", priceOpen=2000.0, sl=1990.0)
    assert A.sl_percento(xau) == pytest.approx(0.5)          # 10 su 2000 = 0.5%
    assert A.sl_pip(xau) == pytest.approx(100.0)             # pip XAUUSD = 0.1
    eur = t(1.0, symbol="EURUSD", priceOpen=1.10000, sl=1.09800)
    assert A.sl_pip(eur) == pytest.approx(20.0)              # 0.002 / 0.0001


# ---------------------------------------------------------------- mfe_r
def test_mfe_r_calcolato_da_mfe_e_rischio():
    # mfe 5 in prezzo, rischio 10 => 0.5 R
    assert A.mfe_r_di(t(1.0, _mfe=5.0)) == pytest.approx(0.5)


def test_mfe_r_mancante_quando_manca_mfe():
    assert A.mfe_r_di(t(1.0, _mfe=None)) is None


def test_mfe_r_mancante_quando_manca_lo_sl():
    assert A.mfe_r_di(t(1.0, _mfe=5.0, sl=None)) is None


def test_non_calcolabile_escluso_dal_percorso_anche_con_mfe_presente():
    # se il MFE/MAE dice 'non_calcolabile', il percorso non esiste:
    # non si usa il numero anche se per qualche motivo fosse scritto
    x = t(1.0, _mfe=0.0, _stato="non_calcolabile")
    assert A.mfe_r_di(x) is None
    assert A.sottoinsieme_percorso([x]) == []


def test_sottoinsieme_percorso_tiene_solo_i_calcolabili_con_rischio():
    buono = t(1.0, _mfe=5.0, positionId=1)
    senza_sl = t(1.0, _mfe=5.0, sl=None, positionId=2)
    noncalc = t(1.0, _mfe=5.0, _stato="non_calcolabile", positionId=3)
    ids = [x["positionId"] for x in A.sottoinsieme_percorso([buono, senza_sl, noncalc])]
    assert ids == [1]


# ---------------------------------------------------------------- dati veri (conteggi noti)
def test_conteggi_sui_file_veri():
    trades, base = A.carica()
    assert len(trades) == 816
    assert base["calcolati_n"] == 764
    assert base["non_calcolabili_n"] == 52
    assert sum(1 for x in trades if x["_stato"] == "calcolato") == 764
    # 3 trade 'calcolato' senza SL valido => base del percorso 761
    assert len(A.sottoinsieme_percorso(trades)) == 761
    # nessun mfe_r scritto nel file: lo calcoliamo noi
    assert sum(1 for x in trades if x.get("mfe_r") is not None) == 0

# ------------------------------------------------ soglia N>=30 e conteggi (revisore, 9 dicembre 2026)
def test_mediana_sotto_la_soglia_e_numero_non_dato():
    # La regola del rapporto: sotto N=30 il numero non si da'. Con 29 valori non deve uscire
    # nessuna mediana; con 30 si'.
    assert A.mediana_con_n([float(i) for i in range(29)], 30) is None
    assert A.mediana_con_n([float(i) for i in range(30)], 30) == 14.5
    # valori mancanti non contano come valori: 40 righe ma tutte None non fanno un N
    assert A.mediana_con_n([None] * 40, 30) is None


def test_composizione_del_percorso_sui_file_veri():
    # 761 con percorso = 460 perdenti + 286 vincenti + 15 piatti (profit == 0 non e' un vincente)
    trades, base = A.carica()
    p = A.sottoinsieme_percorso(trades)
    assert len(p) == 761
    assert sum(1 for x in p if x["profit"] < 0) == 460
    assert sum(1 for x in p if x["profit"] > 0) == 286
    assert sum(1 for x in p if x["profit"] == 0) == 15


def test_i_tre_senza_sl_del_percorso_sono_i_tre_senza_sl_del_raw():
    # 764 calcolati - 3 senza SL = 761: i tre esclusi devono essere esattamente quelli del RAW
    trades, base = A.carica()
    calcolati = [x for x in trades if x["_stato"] == "calcolato"]
    senza_sl = sorted(x["positionId"] for x in calcolati if x.get("sl") is None)
    assert len(senza_sl) == 3
    assert senza_sl == [152979646479, 153002402476, 153002611421]
    nel_percorso = {x["positionId"] for x in A.sottoinsieme_percorso(trades)}
    for pid in senza_sl:
        assert pid not in nel_percorso
