# -*- coding: utf-8 -*-
"""Test comportamentali per regole_challenge (conto libero vs prop firm)."""

from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

import regole_challenge as rc  # noqa: E402


def test_conto_libero_non_blocca_apertura_ne_stato():
    cfg = rc.normalizza_config({"modalita": "libero"})
    stato = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=9000,
        equity_picco=10000,
        equity_start_giorno=9500,
        giorno_corrente_chiave="2026-12-04",
        stato_precedente=None,
    )
    assert stato["stato"] == "libero"
    ok, motivo = rc.puo_aprire_nuova_posizione(
        cfg, stato, posizioni_aperte=99, margine_usato_pct=999, rischio_operazione_pct=50
    )
    assert ok is True
    assert "libero" in motivo.lower()


def test_daily_drawdown_viola_porta_a_fallita():
    cfg = rc.normalizza_config(
        {
            "modalita": "challenge",
            "tipo_challenge": "one_step",
            "max_daily_drawdown_pct": 5.0,
            "max_total_drawdown_pct": 10.0,
            "target_profit_pct": 10.0,
        }
    )
    stato = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=9499,  # -5.01% dal start giorno
        equity_picco=10000,
        equity_start_giorno=10000,
        giorno_corrente_chiave="2026-12-04",
    )
    assert stato["stato"] == "fallita"
    assert stato["dd_giornaliero_pct"] >= 5.0
    assert "giornaliero" in (stato["motivo"] or "").lower()


def test_max_drawdown_totale_viola_porta_a_fallita():
    cfg = rc.normalizza_config(
        {
            "modalita": "challenge",
            "tipo_challenge": "one_step",
            "max_daily_drawdown_pct": 5.0,
            "max_total_drawdown_pct": 10.0,
            "target_profit_pct": 10.0,
        }
    )
    stato = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=8999,  # -10.01% totale, ma start giorno uguale a corrente per isolare totale
        equity_picco=10000,
        equity_start_giorno=8999,
        giorno_corrente_chiave="2026-12-04",
    )
    assert stato["stato"] == "fallita"
    assert stato["dd_totale_pct"] >= 10.0
    assert "totale" in (stato["motivo"] or "").lower()


def test_one_step_superata_al_target():
    cfg = rc.normalizza_config(
        {
            "modalita": "challenge",
            "tipo_challenge": "one_step",
            "target_profit_pct": 10.0,
            "max_daily_drawdown_pct": 5.0,
            "max_total_drawdown_pct": 10.0,
        }
    )
    stato = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=11000,
        equity_picco=11000,
        equity_start_giorno=10800,
        giorno_corrente_chiave="2026-12-04",
    )
    assert stato["stato"] == "superata"
    assert stato["profit_pct"] >= 10.0


def test_two_step_avanza_fase_poi_superata():
    cfg = rc.normalizza_config(
        {
            "modalita": "challenge",
            "tipo_challenge": "two_step",
            "fasi": [
                {"nome": "fase1", "target_profit_pct": 8.0, "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0},
                {"nome": "fase2", "target_profit_pct": 5.0, "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0},
            ],
        }
    )
    s1 = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=10800,
        equity_picco=10800,
        equity_start_giorno=10600,
        giorno_corrente_chiave="d1",
    )
    assert s1["stato"] == "in_corso"
    assert s1["fase_corrente"] == 1
    assert s1["fase_nome"] == "fase2"

    s2 = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=10500,
        equity_picco=10800,
        equity_start_giorno=10400,
        giorno_corrente_chiave="d2",
        stato_precedente=s1,
    )
    assert s2["stato"] == "superata"
    assert s2["profit_pct"] >= 5.0


def test_instant_superata_e_fallita():
    cfg = rc.normalizza_config(
        {
            "modalita": "challenge",
            "tipo_challenge": "instant",
            "target_profit_pct": 5.0,
            "max_daily_drawdown_pct": 4.0,
            "max_total_drawdown_pct": 6.0,
        }
    )
    ok = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=10500,
        equity_picco=10500,
        equity_start_giorno=10400,
        giorno_corrente_chiave="d1",
    )
    assert ok["stato"] == "superata"

    ko = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=9399,
        equity_picco=10000,
        equity_start_giorno=9399,
        giorno_corrente_chiave="d1",
    )
    assert ko["stato"] == "fallita"


def test_max_posizioni_blocca():
    cfg = rc.normalizza_config({"modalita": "challenge", "max_posizioni_aperte": 2})
    stato = {"stato": "in_corso"}
    ok, motivo = rc.puo_aprire_nuova_posizione(cfg, stato, posizioni_aperte=2)
    assert ok is False
    assert "posizioni" in motivo.lower()


def test_rischio_per_operazione_sopra_limite_blocca():
    cfg = rc.normalizza_config({"modalita": "challenge", "rischio_per_operazione_pct": 0.5})
    stato = {"stato": "in_corso"}
    ok, motivo = rc.puo_aprire_nuova_posizione(cfg, stato, posizioni_aperte=0, rischio_operazione_pct=1.0)
    assert ok is False
    assert "rischio" in motivo.lower()


def test_margine_max_blocca():
    cfg = rc.normalizza_config({"modalita": "challenge", "max_margine_pct": 30.0})
    stato = {"stato": "in_corso"}
    ok, motivo = rc.puo_aprire_nuova_posizione(cfg, stato, posizioni_aperte=0, margine_usato_pct=35.0)
    assert ok is False
    assert "margine" in motivo.lower()


def test_config_mancante_usa_default_sicuri():
    cfg = rc.normalizza_config(None)
    assert cfg["modalita"] in {"libero", "challenge"}
    assert cfg["rischio_per_operazione_pct"] > 0
    assert cfg["max_posizioni_aperte"] > 0
    assert isinstance(cfg["fasi"], list) and len(cfg["fasi"]) >= 1
    # Non deve esplodere su config vuota
    stato = rc.valuta_stato_challenge({}, 10000, 10000, 10000, 10000, "d1")
    assert "stato" in stato


def test_reset_dopo_fallimento_riparte_da_capo():
    cfg = rc.normalizza_config(
        {
            "modalita": "challenge",
            "tipo_challenge": "one_step",
            "max_daily_drawdown_pct": 5.0,
            "max_total_drawdown_pct": 10.0,
            "target_profit_pct": 10.0,
        }
    )
    fallita = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=8900,
        equity_picco=10000,
        equity_start_giorno=8900,
        giorno_corrente_chiave="d1",
    )
    assert fallita["stato"] == "fallita"
    ok, _ = rc.puo_aprire_nuova_posizione(cfg, fallita, posizioni_aperte=0)
    assert ok is False

    resettata = rc.reset_challenge(fallita, equity_iniziale_nuovo=5000, config=cfg)
    assert resettata["stato"] == "in_corso"
    assert resettata["equity_iniziale"] == 5000

    dopo = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=5000,
        equity_corrente=5050,
        equity_picco=5050,
        equity_start_giorno=5000,
        giorno_corrente_chiave="d2",
        stato_precedente=resettata,
    )
    assert dopo["stato"] == "in_corso"
    ok2, _ = rc.puo_aprire_nuova_posizione(cfg, dopo, posizioni_aperte=0)
    assert ok2 is True
