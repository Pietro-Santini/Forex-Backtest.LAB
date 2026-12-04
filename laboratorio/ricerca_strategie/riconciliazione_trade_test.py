"""Test comportamentali per riconciliazione_trade.py.

Misurano il comportamento su file finti in tmp_path: nessuna rete, nessuna
scrittura fuori da tmp_path, nessuna dipendenza dai dati live.
"""
from __future__ import annotations

import json
import os

import riconciliazione_trade as rt


def _scrivi(path, nome, contenuto):
    p = os.path.join(str(path), nome)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(contenuto, f, ensure_ascii=False)
    return p


def _registro(tentativi):
    return {"schema": "registro-trade-live-1", "tentativi": tentativi}


def _tentativo(**kw):
    base = {
        "id_opportunita": "abc12345def6",
        "timestamp_opportunita_utc": "2026-12-04T10:00:00Z",
        "asset": "XAUUSD",
        "direzione_testo": "LONG",
        "esito": "INVIATO",
        "ticket": 1001,
        "ordine_commento": "FBL-Demo-abc12345",
        "invio_tentato": True,
    }
    base.update(kw)
    return base


def _ml(posizioni):
    return {"schema": "ml-post-trade-1", "posizioni": posizioni}


def _posizione_ml(**kw):
    base = {
        "ticket": 1001,
        "asset": "XAUUSD",
        "direzione": "BUY",
        "stato": "CHIUSA",
        "apertura_utc": "2026-12-04T10:00:05Z",
        "chiusura_utc": "2026-12-04T10:30:00Z",
        "pnl_eur": 12.5,
    }
    base.update(kw)
    return base


def _eventi(lista):
    return lista


def _evento(**kw):
    base = {
        "id_evento": "AP-1001",
        "tipo": "apertura_nuova",
        "ticket": "1001",
        "asset": "XAUUSD",
        "direzione": "BUY",
        "apertura_utc": "2026-12-04T10:00:05Z",
        "chiusura_utc": "dato non disponibile",
        "pl_eur": None,
        "strategia": "rejection_wick",
        "rilevato_utc": "2026-12-04T10:00:10Z",
    }
    base.update(kw)
    return base


def _ordini_ponte(mappa):
    return mappa


def _percorso_report(tmp_path, nome="RICONCILIAZIONE_FONTI.json"):
    return os.path.join(str(tmp_path), nome)


def test_match_completo_per_chiave_fbl_demo(tmp_path):
    f_reg = _scrivi(tmp_path, "REGISTRO.json", _registro([_tentativo()]))
    f_ponte = _scrivi(tmp_path, "ordini_ponte.json", _ordini_ponte({
        "1001": {"tipo": "apertura", "motivo": None, "at": "2026-12-04T10:00:05Z"}
    }))
    f_ml = _scrivi(tmp_path, "ML.json", _ml([_posizione_ml()]))
    f_ev = _scrivi(tmp_path, "EVENTI.json", _eventi([_evento()]))

    report = rt.riconcilia(
        file_registro=f_reg, file_ordini_ponte=f_ponte,
        file_ml_post_trade=f_ml, file_eventi=f_ev,
        cartella_report=str(tmp_path),
    )

    assert report["riepilogo"]["totale_gruppi"] == 1
    g = report["gruppi"][0]
    assert g["chiave_fbl_demo"] == "FBL-Demo-abc12345"
    assert g["presenza"]["registro"] is True
    assert g["presenza"]["ordini_ponte"] is True
    assert g["presenza"]["ml_post_trade"] is True
    assert g["presenza"]["eventi"] is True
    assert g["mancanti"] == []
    assert report["riepilogo"]["mancanti_per_fonte"]["registro"] == 0
    assert report["riepilogo"]["mancanti_per_fonte"]["ordini_ponte"] == 0

    out = _percorso_report(tmp_path)
    assert os.path.isfile(out)
    with open(out, "r", encoding="utf-8") as f:
        su_disco = json.load(f)
    assert su_disco["riepilogo"]["totale_gruppi"] == 1


def test_fonti_mancanti_riportate_senza_eccezione(tmp_path):
    # Solo registro esiste; le altre 3 fonti assenti.
    f_reg = _scrivi(tmp_path, "REGISTRO.json", _registro([_tentativo()]))
    report = rt.riconcilia(
        file_registro=f_reg,
        file_ordini_ponte=str(tmp_path / "manca_ponte.json"),
        file_ml_post_trade=str(tmp_path / "manca_ml.json"),
        file_eventi=str(tmp_path / "manca_ev.json"),
        cartella_report=str(tmp_path),
    )
    assert report["fonti"]["ordini_ponte"]["esiste"] is False
    assert report["fonti"]["ml_post_trade"]["esiste"] is False
    assert report["fonti"]["eventi"]["esiste"] is False
    g = report["gruppi"][0]
    assert "ordini_ponte" in g["mancanti"]
    assert "ml_post_trade" in g["mancanti"]
    assert "eventi" in g["mancanti"]
    assert report["riepilogo"]["mancanti_per_fonte"]["ordini_ponte"] == 1


def test_join_tramite_ticket_quando_fonte_non_ha_commento(tmp_path):
    # ML ed eventi non hanno commento: devono collegarsi al gruppo FBL-Demo via ticket.
    f_reg = _scrivi(tmp_path, "REGISTRO.json", _registro([_tentativo(ticket=555, ordine_commento="FBL-Demo-abc12345")]))
    f_ponte = _scrivi(tmp_path, "ordini_ponte.json", _ordini_ponte({"555": {"tipo": "apertura", "motivo": "test", "at": "2026-12-04T10:00:05Z"}}))
    f_ml = _scrivi(tmp_path, "ML.json", _ml([_posizione_ml(ticket=555)]))
    f_ev = _scrivi(tmp_path, "EVENTI.json", _eventi([_evento(ticket="555")]))

    report = rt.riconcilia(
        file_registro=f_reg, file_ordini_ponte=f_ponte,
        file_ml_post_trade=f_ml, file_eventi=f_ev,
        cartella_report=str(tmp_path),
    )
    assert report["riepilogo"]["totale_gruppi"] == 1
    g = report["gruppi"][0]
    assert g["chiave_fbl_demo"] == "FBL-Demo-abc12345"
    assert g["presenza"]["ordini_ponte"] is True
    assert g["presenza"]["ml_post_trade"] is True
    assert g["presenza"]["eventi"] is True
    # Il collegamento via ticket va dichiarato esplicitamente.
    fonti_collegate = {m["fonte"] for m in g["collegamenti"] if m.get("via") == "ticket"}
    assert "ordini_ponte" in fonti_collegate
    assert "ml_post_trade" in fonti_collegate
    assert "eventi" in fonti_collegate


def test_ambiguo_ticket_mancante_nel_registro(tmp_path):
    f_reg = _scrivi(tmp_path, "REGISTRO.json", _registro([
        _tentativo(ticket=None, ordine_commento="FBL-Demo-deadbeef", esito="SCARTATO")
    ]))
    f_ponte = _scrivi(tmp_path, "ordini_ponte.json", _ordini_ponte({}))
    f_ml = _scrivi(tmp_path, "ML.json", _ml([]))
    f_ev = _scrivi(tmp_path, "EVENTI.json", _eventi([]))

    report = rt.riconcilia(
        file_registro=f_reg, file_ordini_ponte=f_ponte,
        file_ml_post_trade=f_ml, file_eventi=f_ev,
        cartella_report=str(tmp_path),
    )
    g = report["gruppi"][0]
    assert g["chiave_fbl_demo"] == "FBL-Demo-deadbeef"
    assert any("ticket" in p.lower() for p in g["problemi"])
    assert report["riepilogo"]["ambigui"] >= 1


def test_ambiguo_commento_assente_con_ticket(tmp_path):
    # Record nel registro senza ordine_commento ma con ticket: non può usare FBL-Demo come chiave primaria.
    f_reg = _scrivi(tmp_path, "REGISTRO.json", _registro([
        _tentativo(ticket=2002, ordine_commento=None, esito="INVIATO")
    ]))
    f_ponte = _scrivi(tmp_path, "ordini_ponte.json", _ordini_ponte({"2002": {"tipo": "apertura", "motivo": None, "at": "x"}}))
    f_ml = _scrivi(tmp_path, "ML.json", _ml([_posizione_ml(ticket=2002)]))
    f_ev = _scrivi(tmp_path, "EVENTI.json", _eventi([]))

    report = rt.riconcilia(
        file_registro=f_reg, file_ordini_ponte=f_ponte,
        file_ml_post_trade=f_ml, file_eventi=f_ev,
        cartella_report=str(tmp_path),
    )
    # Deve finire in senza_chiave o in gruppo ticket-only, ma dichiarato esplicito.
    senza = report["senza_chiave"]
    gruppi_ticket = [g for g in report["gruppi"] if g["chiave_tipo"] != "fbl_demo"]
    assert len(senza) + len(gruppi_ticket) >= 1
    # Comunque il problema "commento assente" deve essere dichiarato.
    tutti_problemi = []
    for g in report["gruppi"]:
        tutti_problemi.extend(g.get("problemi", []))
    for s in senza:
        tutti_problemi.extend(s.get("problemi", []))
    assert any("commento" in p.lower() for p in tutti_problemi)
    assert report["riepilogo"]["ambigui"] >= 1


def test_duplicato_stesso_commento_piu_ticket_e_segnalato(tmp_path):
    f_reg = _scrivi(tmp_path, "REGISTRO.json", _registro([
        _tentativo(ticket=3001, ordine_commento="FBL-Demo-dup12345", id_opportunita="dup12345aaa"),
        _tentativo(ticket=3002, ordine_commento="FBL-Demo-dup12345", id_opportunita="dup12345bbb"),
    ]))
    f_ponte = _scrivi(tmp_path, "ordini_ponte.json", _ordini_ponte({}))
    f_ml = _scrivi(tmp_path, "ML.json", _ml([]))
    f_ev = _scrivi(tmp_path, "EVENTI.json", _eventi([]))

    report = rt.riconcilia(
        file_registro=f_reg, file_ordini_ponte=f_ponte,
        file_ml_post_trade=f_ml, file_eventi=f_ev,
        cartella_report=str(tmp_path),
    )
    g = [x for x in report["gruppi"] if x["chiave_fbl_demo"] == "FBL-Demo-dup12345"][0]
    assert any("duplic" in p.lower() for p in g["problemi"])
    assert report["riepilogo"]["ambigui"] >= 1
    # Deve riportare entrambi i ticket collegati, non nasconderne uno.
    ticket = set(str(t) for t in g.get("ticket_collegati", []))
    assert "3001" in ticket
    assert "3002" in ticket


def test_mismatch_asset_diverso_tra_fonti_segnalato(tmp_path):
    f_reg = _scrivi(tmp_path, "REGISTRO.json", _registro([
        _tentativo(ticket=4001, ordine_commento="FBL-Demo-mis12345", asset="XAUUSD")
    ]))
    f_ponte = _scrivi(tmp_path, "ordini_ponte.json", _ordini_ponte({"4001": {"tipo": "apertura", "motivo": None, "at": "x"}}))
    f_ml = _scrivi(tmp_path, "ML.json", _ml([_posizione_ml(ticket=4001, asset="EURUSD")]))
    f_ev = _scrivi(tmp_path, "EVENTI.json", _eventi([]))

    report = rt.riconcilia(
        file_registro=f_reg, file_ordini_ponte=f_ponte,
        file_ml_post_trade=f_ml, file_eventi=f_ev,
        cartella_report=str(tmp_path),
    )
    g = report["gruppi"][0]
    assert any("mismatch" in p.lower() or "incoeren" in p.lower() or "asset" in p.lower()
               for p in g["problemi"])
    assert report["riepilogo"]["mismatch"] >= 1


def test_report_json_scrive_nome_chiaro_in_cartella(tmp_path):
    f_reg = _scrivi(tmp_path, "REGISTRO.json", _registro([]))
    f_ponte = _scrivi(tmp_path, "ordini_ponte.json", _ordini_ponte({}))
    f_ml = _scrivi(tmp_path, "ML.json", _ml([]))
    f_ev = _scrivi(tmp_path, "EVENTI.json", _eventi([]))
    report = rt.riconcilia(
        file_registro=f_reg, file_ordini_ponte=f_ponte,
        file_ml_post_trade=f_ml, file_eventi=f_ev,
        cartella_report=str(tmp_path),
    )
    assert report["schema"] == "riconciliazione-fonti-1"
    atteso = os.path.join(str(tmp_path), "RICONCILIAZIONE_FONTI.json")
    assert os.path.isfile(atteso)
    with open(atteso, "r", encoding="utf-8") as f:
        su_disco = json.load(f)
    assert su_disco["schema"] == "riconciliazione-fonti-1"
    assert "fonti" in su_disco
    assert "riepilogo" in su_disco
    assert "limiti" in su_disco
