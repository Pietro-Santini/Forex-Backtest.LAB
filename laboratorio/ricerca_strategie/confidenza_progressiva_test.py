# -*- coding: utf-8 -*-
import json

from confidenza_progressiva import (
    LIVELLI,
    soglia_confidenza_progressiva,
    soglia_da_file_jsonl_percorsi,
)


def test_senza_dati_resta_base_70():
    r = soglia_confidenza_progressiva(None)
    assert r["soglia"] == 70.0
    assert r["livello"] == "base"
    r2 = soglia_confidenza_progressiva({"n_chiuse": 0})
    assert r2["soglia"] == 70.0


def test_dati_insufficienti_non_alzano_soglia():
    r = soglia_confidenza_progressiva({"n_chiuse": 10, "win_rate": 0.9, "profit_factor": 2.0, "expectancy_r": 0.5})
    assert r["soglia"] == 70.0
    assert "bloccato" in r["motivazione"]


def test_progressione_misurata_80_85_90_95():
    base = {"n_chiuse": 30, "win_rate": 0.45, "profit_factor": 1.05, "expectancy_r": 0.0}
    assert soglia_confidenza_progressiva(base)["soglia"] == 80.0
    base85 = {"n_chiuse": 60, "win_rate": 0.48, "profit_factor": 1.15, "expectancy_r": 0.05}
    assert soglia_confidenza_progressiva(base85)["soglia"] == 85.0
    base90 = {"n_chiuse": 100, "win_rate": 0.50, "profit_factor": 1.25, "expectancy_r": 0.10}
    assert soglia_confidenza_progressiva(base90)["soglia"] == 90.0
    base95 = {"n_chiuse": 200, "win_rate": 0.53, "profit_factor": 1.40, "expectancy_r": 0.15}
    assert soglia_confidenza_progressiva(base95)["soglia"] == 95.0


def test_un_requisito_mancante_blocca_livello():
    # manca expectancy_r per 85
    r = soglia_confidenza_progressiva({"n_chiuse": 80, "win_rate": 0.55, "profit_factor": 1.5, "expectancy_r": 0.01})
    assert r["soglia"] == 80.0


def test_da_file_jsonl_calcola_soglia_da_r(tmp_path):
    p = tmp_path / "trades.jsonl"
    rows = []
    # 30 trade: 18 win (+1R), 12 loss (-1R) => win 60%, pf 1.5, exp 0.2
    for i in range(18):
        rows.append({"r_multiple": 1.0, "stato": "chiuso"})
    for i in range(12):
        rows.append({"r_multiple": -1.0, "stato": "chiuso"})
    p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    r = soglia_da_file_jsonl_percorsi([str(p)])
    assert r["soglia"] >= 80.0
    assert r["misurato"]["n_chiuse"] == 30


def test_livelli_ordinati():
    assert LIVELLI == (70.0, 80.0, 85.0, 90.0, 95.0)
