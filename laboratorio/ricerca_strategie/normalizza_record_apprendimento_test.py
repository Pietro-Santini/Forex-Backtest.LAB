#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test comportamentali per normalizza_record_apprendimento (gap 0B).

Misura il comportamento della normalizzazione: non cerca stringhe nel sorgente.
"""

import json

from normalizza_record_apprendimento import (
    candela_apertura_derivata,
    confidenza_derivata,
    normalizza_file,
    normalizza_record,
    normalizza_struttura_file,
)


def test_confidenza_derivata_da_ml_annidato():
    r = {"ml": {"confidenza": 0.82}, "candela_apertura": {"o": 1}}
    v, fonte = confidenza_derivata(r)
    assert v == 0.82
    assert fonte == "ml.confidenza"


def test_confidenza_derivata_da_punteggio_etichetta_registro():
    r = {"confidenza_punteggio": 95, "confidenza_etichetta": "alta"}
    v, fonte = confidenza_derivata(r)
    assert fonte == "confidenza_punteggio/etichetta"
    assert v["punteggio"] == 95
    assert v["etichetta"] == "alta"


def test_confidenza_non_inventata_se_assente():
    r = {"ticket": 1, "asset": "XAUUSD"}
    v, fonte = confidenza_derivata(r)
    assert v is None
    assert fonte is None


def test_candela_derivata_da_campo_alternativo():
    r = {"candle_open": {"open": 1, "high": 2, "low": 0.5, "close": 1.5}}
    v, fonte = candela_apertura_derivata(r)
    assert fonte == "candle_open"
    assert v["open"] == 1


def test_candela_non_inventata_se_solo_barra_utc():
    # barra_utc/prezzo_segnale non sono la candela OHLC: non derivabile con certezza
    r = {"barra_utc": "2026-11-29T23:45:00Z", "prezzo_segnale": 3692.89}
    v, fonte = candela_apertura_derivata(r)
    assert v is None
    assert fonte is None


def test_normalizza_record_popola_top_level_ma_non_sovrascrive():
    r = {"confidenza_punteggio": 70, "confidenza_etichetta": "media", "altro": "x"}
    n, info = normalizza_record(r)
    assert n["confidenza"]["punteggio"] == 70
    assert n["altro"] == "x"
    assert info["confidenza_prima_mancante"] is True
    assert info["confidenza_ora_popolata"] is True
    assert info["modificato"] is True

    # non sovrascrivere confidenza top-level esistente
    r2 = {"confidenza": 0.9, "confidenza_punteggio": 70}
    n2, info2 = normalizza_record(r2)
    assert n2["confidenza"] == 0.9
    assert info2["modificato"] is False


def test_normalizza_record_idempotente():
    r = {"ml": {"confidenza": 55}, "candela": {"o": 1, "h": 2, "l": 0, "c": 1}}
    n1, info1 = normalizza_record(r)
    n2, info2 = normalizza_record(n1)
    assert n1 == n2
    assert info1["modificato"] is True
    assert info2["modificato"] is False
    assert info2["confidenza_prima_mancante"] is False


def test_normalizza_struttura_registro_e_esiti():
    dati = {
        "schema": "x",
        "tentativi": [
            {"confidenza_punteggio": 95, "confidenza_etichetta": "alta", "barra_utc": "2026-01-01T00:00:00Z"},
            {"confidenza_punteggio": 60, "confidenza_etichetta": "bassa"},
        ],
        "trade": [
            {"ticket": 1, "asset": "XAUUSD"},
        ],
    }
    out, report = normalizza_struttura_file(dati)
    # tentativi: confidenza derivabile, candela no
    assert out["tentativi"][0]["confidenza"]["punteggio"] == 95
    assert "candela_apertura" not in out["tentativi"][0]  # non inventata
    assert report["tentativi"]["record_totali"] == 2
    assert report["tentativi"]["confidenza_derivata"] == 2
    assert report["tentativi"]["candela_non_derivabile"] == 2
    # trade: niente derivabile
    assert "confidenza" not in out["trade"][0]
    assert report["trade"]["confidenza_non_derivabile"] == 1
    assert report["trade"]["candela_non_derivabile"] == 1


def test_normalizza_struttura_lista_eventi_top_level():
    eventi = [
        {"tipo": "apertura_nuova", "confidenza": "dato non disponibile", "candela_apertura": None},
        {"tipo": "chiusura_nuova", "confidenza": "dato non disponibile", "candela_apertura": None, "ml": {"confidenza": 0.7}},
    ]
    out, report = normalizza_struttura_file(eventi)
    assert isinstance(out, list)
    assert out[0]["confidenza"] == "dato non disponibile"  # non derivabile: resta com'è
    assert out[1]["confidenza"] == 0.7  # derivata da ml.confidenza
    stats = report["root:list"]
    assert stats["record_totali"] == 2
    assert stats["confidenza_derivata"] == 1
    assert stats["confidenza_non_derivabile"] == 1


def test_normalizza_file_dry_run_non_scrive(tmp_path):
    p = tmp_path / "ESITI_TRADE_CONDIVISI.json"
    originale = {"trade": [{"ticket": 1, "confidenza_punteggio": 88, "confidenza_etichetta": "alta"}]}
    p.write_text(json.dumps(originale, ensure_ascii=False), encoding="utf-8")

    res = normalizza_file(str(p), scrivi=False)
    assert res["cambiato"] is True
    assert res["scritto"] is False
    # file non modificato
    dopo = json.loads(p.read_text(encoding="utf-8"))
    assert dopo == originale
    assert not (tmp_path / "ESITI_TRADE_CONDIVISI.json.bak").exists()


def test_normalizza_file_scrive_con_backup_e_idempotente(tmp_path):
    p = tmp_path / "REGISTRO.json"
    originale = {"tentativi": [{"confidenza_punteggio": 95, "confidenza_etichetta": "alta"}]}
    p.write_text(json.dumps(originale, ensure_ascii=False), encoding="utf-8")

    res1 = normalizza_file(str(p), scrivi=True, backup=True)
    assert res1["scritto"] is True
    assert res1["backup"] == str(p) + ".bak"
    assert (tmp_path / "REGISTRO.json.bak").exists()

    scritto = json.loads(p.read_text(encoding="utf-8"))
    assert scritto["tentativi"][0]["confidenza"]["punteggio"] == 95

    # seconda passata: idempotente, nessuna nuova scrittura
    res2 = normalizza_file(str(p), scrivi=True, backup=True)
    assert res2["cambiato"] is False
    assert res2["scritto"] is False
    scritto2 = json.loads(p.read_text(encoding="utf-8"))
    assert scritto2 == scritto
