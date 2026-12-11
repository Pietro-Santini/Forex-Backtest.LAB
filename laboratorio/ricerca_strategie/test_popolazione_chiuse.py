# -*- coding: utf-8 -*-
"""Banco della POPOLAZIONE CHIUSA UNICA (P0-1, pezzo 1): misura comportamento, non stringhe.

Casi a mano (numeri noti) + invarianti sui file veri.

Esecuzione: python -m pytest laboratorio/ricerca_strategie/test_popolazione_chiuse.py -q
"""

import csv
import os
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

import analisi_esiti_contesto as A  # noqa: E402


def _ml_ha_chiuse_vere():
    try:
        ml = A.load_json(A.P_ML)
    except Exception:
        return False
    return bool(ml) and any(p.get("stato") == "CHIUSA" for p in (ml or {}).get("posizioni", []))


# ML_POST_TRADE.json e' generato solo dal bot live sul PC del proprietario, non e' mai stato
# committato (ne' lo sara': e' dato di conto reale): su un checkout pulito (GitHub, un altro PC)
# non esiste, e la misura sui file veri non avrebbe senso senza chiusure vere da misurare. Stesso
# schema di laboratorio/ponte/test_credenziali_mt5_su_disco.py:_SOLO_WINDOWS.
_SERVE_ML_VERO = pytest.mark.skipif(
    not _ml_ha_chiuse_vere(),
    reason="ML_POST_TRADE.json con chiuse vere non esiste qui (file locale del bot live, mai "
           "committato): la misura sui file veri non e' possibile su questa macchina/CI.")


def riga(ticket, origine, **kw):
    base = {"ticket": ticket, "origine": origine}
    base.update(kw)
    return base


# ---------------------------------------------------------------- merge e dedup (casi a mano)
def test_stesso_ticket_in_due_sorgenti_diventa_una_riga_sola():
    blocchi = [
        [riga("1001", "REGISTRO_TRADE_LIVE", tf="M15", sessione="Londra")],
        [riga("1001", "BROKER_RAW", tf=None, sessione=None, motivo_chiusura="SL")],
    ]
    righe = A.unisci(blocchi)
    assert len(righe) == 1, "un ticket = un trade, anche se compare in due sorgenti"
    assert righe[0]["fonti"] == ["REGISTRO_TRADE_LIVE", "BROKER_RAW"]
    # il campo preso e' quello della prima sorgente che ce l'ha (ordine dichiarato nel codice)
    assert righe[0]["tf"] == "M15"
    assert righe[0]["sessione"] == "Londra"
    # e il campo che la prima non ha viene preso dalla seconda
    assert righe[0]["motivo_chiusura"] == "SL"


def test_un_campo_non_viene_sovrascritto_da_uno_piu_povero():
    blocchi = [
        [riga("7", "ML_POST_TRADE", strategia="sweep M15", tf=None)],
        [riga("7", "BROKER_RAW", strategia=None, tf=None)],
    ]
    r = A.unisci(blocchi)[0]
    assert r["strategia"] == "sweep M15"


def test_mfe_si_aggancia_per_ticket_e_non_inventa_null():
    mfe = {"9": {"mfe": 12.5, "mae": 3.25}}
    blocchi = [[riga("9", "BROKER_RAW")], [riga("10", "REGISTRO_TRADE_LIVE")]]
    righe = A.unisci(blocchi, mfe)
    per = {r["ticket"]: r for r in righe}
    assert per["9"]["mfe"] == 12.5 and per["9"]["mae"] == 3.25
    # ticket senza il calcolo: resta None (numero non dato), mai 0
    assert per["10"]["mfe"] is None


def test_attribuzione_dichiara_chi_ha_il_contesto():
    blocchi = [
        [riga("1", "REGISTRO_TRADE_LIVE")],
        [riga("2", "BROKER_RAW")],
        [riga("3", "VISTI")],
        [riga("1", "BROKER_RAW")],
    ]
    per = {r["ticket"]: r for r in A.unisci(blocchi)}
    assert per["1"]["in_broker"] is True and per["1"]["attribuibile_app"] is True
    assert per["2"]["in_broker"] is True and per["2"]["attribuibile_app"] is False
    # soli ticket visti: non e' il broker e non ha contesto, quindi non e' attribuibile
    assert per["3"]["in_broker"] is False and per["3"]["attribuibile_app"] is False


def test_riga_senza_ticket_fuori():
    blocchi = [[riga(None, "EVENTI_LIVE", asset="XAUUSD")]]
    assert A.unisci(blocchi) == []


# ---------------------------------------------------------------- invarianti sui file veri
@_SERVE_ML_VERO
def test_popolazione_unisce_tutte_le_sorgenti_e_dedup(tmp_path, monkeypatch):
    righe, conteggi = A.carica_tutte()
    # 1. un ticket per riga: nessun duplicato
    tickets = [r["ticket"] for r in righe]
    assert len(tickets) == len(set(tickets)), "ticket ripetuti nella popolazione"
    # 2. ogni chiusa di ML_POST_TRADE deve essere dentro la popolazione
    ml = A.load_json(A.P_ML)
    chiusi_ml = {str(p.get("ticket")) for p in ml.get("posizioni", []) if p.get("stato") == "CHIUSA"}
    assert chiusi_ml, "ML_POST_TRADE senza chiuse: la misura non avrebbe senso"
    assert chiusi_ml.issubset(set(tickets)), "una chiusura di ML manca dalla popolazione"
    # 3. quante sono nel broker deve coincidere col conteggio della sorgente broker
    assert sum(1 for r in righe if r["in_broker"]) == conteggi["BROKER_RAW"]
    # 4. MFE/MAE: lo stesso numero che dice il file baseline (non uno in piu', non uno in meno)
    base = A.load_json(A.P_MFE)
    calcolati = {str(r.get("positionId")) for r in base.get("risultati", [])
                 if (r.get("mfe_mae") or {}).get("stato") == "calcolato"}
    con_mfe = {r["ticket"] for r in righe if r.get("mfe") is not None}
    assert con_mfe == calcolati.intersection(set(tickets))
    assert len(con_mfe) == len(calcolati), "l'aggancio MFE/MAE perde o inventa ticket"
    # 5. il writer produce una riga per ticket (deterministico, stesso dato in ingresso)
    out = tmp_path / "pop.csv"
    monkeypatch.setattr(A, "P_OUT_UNIONE", out)
    A.scrivi_popolazione(righe, conteggi)
    with out.open("r", encoding="utf-8") as f:
        righe_csv = list(csv.DictReader(f))
    csv_tickets = [r["ticket"] for r in righe_csv]
    assert len(csv_tickets) == len(set(csv_tickets)), "ticket ripetuti nel CSV"
    assert len(righe_csv) == len(righe), "il CSV deve avere una riga per ticket della popolazione"
    assert set(csv_tickets) == set(tickets), "il CSV deve contenere esattamente gli stessi ticket"


@_SERVE_ML_VERO
def test_il_csv_delle_73_righe_e_un_sottoinsieme_della_popolazione():
    # La misura che risponde alla domanda di Claude Code: copre o non copre?
    righe, conteggi = A.carica_tutte()
    n_ml = conteggi["ML_POST_TRADE"]
    assert n_ml < len(righe), "se ML contenesse tutta la popolazione, il rapporto sarebbe unico"
    in_entrambi = sum(1 for r in righe if r["attribuibile_app"])
    quota = 100.0 * n_ml / in_entrambi if in_entrambi else 0.0
    assert quota < 100.0, "il CSV delle chiuse di ML non puo' coprire tutte le attribuibili all'app"
    # e il rapporto scritto lo dice (non e' un'opinione del test)
    txt = A.P_OUT_POP_MD.read_text(encoding="utf-8")
    assert "No." in txt.split("## Il CSV P0_1_ESITI_CHIUSI_CONTESTO copre la popolazione?")[1][:400]