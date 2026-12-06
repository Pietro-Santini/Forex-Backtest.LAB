import csv
import json

from export_posizioni_chiuse_csv import (
    COLONNE,
    ND,
    carica_posizioni_da_ml_post_trade,
    esporta_csv,
    estrai_posizioni_chiuse,
    riga_csv,
)


def _campione():
    return [
        {
            "ticket": 111,
            "asset": "XAUUSD",
            "direzione": "SELL",
            "orario_apertura_utc": "2026-12-05T22:31:47Z",
            "orario_chiusura_utc": "2026-12-05T23:10:00Z",
            "sessione": "Sydney (22-23 UTC)",
            "confidenza": "media",
            "tecnica": "choch_mss",
            "motivo_apertura": "segnale registrato: choch_mss",
            "rr_realizzato": -1.0,
            "pnl_eur": -13.44,
            "esito": "LOSS",
            "stato": "CHIUSA",
            "fonte_posizione": "REGISTRO_TRADE_LIVE",
        },
        {
            "ticket": 222,
            "asset": "EURUSD",
            "direzione": "BUY",
            "apertura_utc": "2026-12-05T10:00:00Z",
            "chiusura_utc": "2026-12-05T11:00:00Z",
            "sessione": "Londra",
            "confidenza": "alta",
            "tecnica": "",  # mancante -> ND
            "perche_aperta": {"motivazione": "breakout confermato"},
            # motivo_apertura assente -> fallback perche_aperta.motivazione
            "rr_realizzato": None,  # mancante -> ND
            "pnl_eur": 5.0,
            "esito": "WIN",
            "stato": "CHIUSA",
            "fonte_posizione": "REGISTRO_TRADE_LIVE",
        },
        {
            "ticket": 333,
            "asset": "GBPUSD",
            "direzione": "BUY",
            "stato": "APERTA",
            "esito": "OPEN",
            "sessione": "NY",
            "confidenza": "bassa",
            "tecnica": "ict",
            "motivo_apertura": "test",
            "rr_realizzato": 0,
            "pnl_eur": 0,
        },
    ]


def test_estrai_solo_chiuse():
    pos = _campione()
    chiuse = estrai_posizioni_chiuse(pos)
    assert len(chiuse) == 2
    assert all(p["stato"] == "CHIUSA" for p in chiuse)
    assert {p["ticket"] for p in chiuse} == {111, 222}


def test_riga_csv_mappa_campi_e_fallback_nd():
    pos = _campione()[1]  # manca tecnica, manca rr_realizzato, motivo in perche_aperta
    r = riga_csv(pos)
    # colonne richieste presenti
    for k in ["motivo_apertura", "sessione", "confidenza", "tecnica", "rr_realizzato", "esito"]:
        assert k in r
    assert r["motivo_apertura"] == "breakout confermato"
    assert r["tecnica"] == ND
    assert r["rr_realizzato"] == ND
    assert r["sessione"] == "Londra"
    assert r["confidenza"] == "alta"
    assert r["esito"] == "WIN"
    assert r["ticket"] == 222
    assert r["asset"] == "EURUSD"
    assert r["direzione"] == "BUY"
    assert r["orario_apertura_utc"] == "2026-12-05T10:00:00Z"
    assert r["pnl_eur"] == 5.0


def test_esporta_csv_crea_file_con_colonne_e_righe(tmp_path):
    src = tmp_path / "ml.json"
    src.write_text(json.dumps({"posizioni": _campione()}), encoding="utf-8")
    posizioni = carica_posizioni_da_ml_post_trade(src)
    chiuse = estrai_posizioni_chiuse(posizioni)

    out = tmp_path / "out" / "posizioni_chiuse_export.csv"
    n = esporta_csv(chiuse, out)

    assert n == 2
    assert out.exists()

    with out.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert list(rows[0].keys()) == COLONNE
    assert len(rows) == 2
    # riga 1
    assert rows[0]["ticket"] == "111"
    assert rows[0]["motivo_apertura"] == "segnale registrato: choch_mss"
    assert rows[0]["rr_realizzato"] == "-1.0"
    assert rows[0]["esito"] == "LOSS"
    # riga 2: fallback/ND
    assert rows[1]["ticket"] == "222"
    assert rows[1]["motivo_apertura"] == "breakout confermato"
    assert rows[1]["tecnica"] == ND
    assert rows[1]["rr_realizzato"] == ND
    assert rows[1]["esito"] == "WIN"


def test_carica_accetta_lista_top_level(tmp_path):
    src = tmp_path / "list.json"
    src.write_text(json.dumps(_campione()), encoding="utf-8")
    pos = carica_posizioni_da_ml_post_trade(src)
    assert len(pos) == 3
