"""Test comportamentali Cap. 3.15/16: motivo chiusura normalizzato e attribuzione strategia.

Misura il comportamento (output/funzioni), non il testo del sorgente.
"""
import importlib.util
import os

QUI = os.path.dirname(os.path.abspath(__file__))


def _carica(nome_file, nome_mod):
    spec = importlib.util.spec_from_file_location(nome_mod, os.path.join(QUI, nome_file))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


norm = _carica("normalizza_record_apprendimento.py", "norm_mc")
ml = _carica("ml_post_trade.py", "ml_post_trade_mc")
oss = _carica("osserva_trade_live.py", "osserva_trade_live_mc")


def test_normalizza_motivo_chiusura_categorie_esplicite():
    # TP
    assert norm.normalizza_motivo_chiusura("TP") == "TP"
    assert norm.normalizza_motivo_chiusura("target struttura raggiunto (deal: TP)") == "TP"
    assert norm.normalizza_motivo_chiusura("Take Profit hit") == "TP"
    # SL
    assert norm.normalizza_motivo_chiusura("SL") == "SL"
    assert norm.normalizza_motivo_chiusura("stop struttura colpito (deal: SL)") == "SL"
    assert norm.normalizza_motivo_chiusura("stop out broker") == "SL"
    # manuale
    assert norm.normalizza_motivo_chiusura("chiusura manuale utente") == "manuale"
    assert norm.normalizza_motivo_chiusura("CLOSED_BY_CLIENT") == "manuale"
    # struttura invalidata
    assert norm.normalizza_motivo_chiusura("struttura invalidata: prezzo sotto swing") == "struttura invalidata"
    # altro / non disponibile
    assert norm.normalizza_motivo_chiusura("chiusura broker motivo=EXPIRED") == "altro"
    assert norm.normalizza_motivo_chiusura("dato non disponibile") is None
    assert norm.normalizza_motivo_chiusura(None) is None


def test_normalizza_record_aggiunge_motivo_chiusura_normalizzato():
    rec = {"ticket": 1, "motivo_chiusura": "stop struttura colpito (deal: SL)", "esito": "LOSS"}
    out, info = norm.normalizza_record(rec)
    assert out["motivo_chiusura_normalizzato"] == "SL"
    assert info["motivo_chiusura_ora_popolato"] is True
    # idempotente
    out2, info2 = norm.normalizza_record(out)
    assert out2["motivo_chiusura_normalizzato"] == "SL"
    assert info2["modificato"] is False


def test_ml_post_trade_record_espone_motivo_chiusura_normalizzato(monkeypatch):
    monkeypatch.setattr(ml, "attribuisci_strategia", lambda pos, sorgenti: ("breakout", {"tecnica": "ICT_FVG", "confidenza": 0.8}, "registro"))
    monkeypatch.setattr(ml, "sessione_da_utc", lambda ts, s1=None, s2=None: ("Londra", "stimata"))
    monkeypatch.setattr(ml, "analisi_post_apertura", lambda pos, sorgenti: {"per_timeframe": {}, "sintesi": {}})
    monkeypatch.setattr(ml, "costo_round_trip", lambda pos, sorgenti: {"costo_price": 0.1})
    monkeypatch.setattr(ml, "proposte_miglioramento", lambda *a, **k: [])
    monkeypatch.setattr(ml, "esito_e_lezione", lambda *a, **k: ({"esito": "WIN", "r_multiple": 1.5, "motivo_chiusura": "target struttura raggiunto (deal: TP)"}, "ok"))
    monkeypatch.setattr(ml, "concetti_da_formazione", lambda f: ["FVG"])
    pos = {"ticket": 1, "asset": "XAUUSD", "lato": "BUY", "lotti": 0.1, "ingresso": 2000, "sl": 1990, "tp": 2020,
           "pnl_netto_eur": 50, "stato": "CHIUSA", "apertura_utc": "2026-01-01T08:00:00Z", "chiusura_utc": "2026-01-01T09:00:00Z",
           "apertura_ts": 1000, "chiusura_ts": 2000, "extra": {}, "fonte": "broker"}
    rec = ml.costruisci_record(pos, {"candele": {}}, {})
    assert rec["motivo_chiusura_normalizzato"] == "TP"
    assert rec["motivo_chiusura"] == "target struttura raggiunto (deal: TP)"


def test_osserva_trade_live_evento_chiusura_normalizza_motivo():
    deal = {"positionId": 123, "symbol": "XAUUSD", "priceOpen": 2000, "priceClose": 2010,
            "profit": 10, "swap": 0, "commission": 0, "fee": 0, "timeOpen": 1000, "timeClose": 2000,
            "reason": "TP"}
    snap = {"price_open": 2000, "sl": 1990, "tp": 2010, "side": "BUY", "point": 0.01, "volume": 0.1, "symbol": "XAUUSD", "time": 1000}
    ev = oss.evento_chiusura(deal, snap, {str(123): "pb5A"}, "2026-01-01T00:00:00Z")
    assert ev["motivo_chiusura_normalizzato"] == "TP"
    assert ev["strategia"] == "pb5A"


def test_osserva_trade_live_mappa_attribuzione_legge_aperture_registro(tmp_path):
    # schema apertura_live_coda: registro con "aperture" (non "tentativi")
    reg = {"schema": "x", "aperture": [{"ticket": 999, "strategia": "valid_bos_pullback_pb5A", "nome_formazione": "valid_bos_pullback"}]}
    (tmp_path / "REGISTRO_TRADE_LIVE.json").write_text(__import__("json").dumps(reg), encoding="utf-8")
    mappa = oss.mappa_attribuzione(tmp_path)
    assert mappa.get("999") == "valid_bos_pullback"


def test_ml_post_trade_attribuisce_da_registro_aperture():
    # quando il registro usa schema "aperture" (apertura_live_coda) il ticket deve essere attribuito
    pos = {"ticket": 555, "apertura_ts": 1000, "ingresso": 2000, "sl": 1990, "tp": 2020, "lato": "BUY", "asset": "XAUUSD"}
    sorgenti = {"fonti": {"registro": {"aperture": [{"ticket": 555, "nome_formazione": "valid_bos_pullback", "strategia": "valid_bos_pullback_pb5A"}], "tentativi": []}, "opportunita": []}}
    nome, dettaglio, fonte = ml.attribuisci_strategia(pos, sorgenti)
    assert nome == "valid_bos_pullback"
    assert "ticket esatto" in fonte
