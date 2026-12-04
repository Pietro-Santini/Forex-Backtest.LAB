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
    # 19C: superamento target => funded operativo (non blocco terminale)
    assert stato["stato"] == "funded"
    assert stato["contesto"] == "funded"
    assert stato["sfida_superata"] is True
    assert stato["profit_pct"] >= 10.0


def test_two_step_avanza_fase_poi_superata():
    cfg = rc.normalizza_config(
        {
            "modalita": "challenge",
            "tipo_challenge": "two_step",
            "passa_a_funded_dopo_superata": False,  # compat: mantiene superata terminale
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
    # 17B: la base della fase 2 ? l'equity dopo il superamento della fase 1
    assert s1["equity_base_fase"] == 10800

    # 10500 rispetto alla base fase2 (10800) NON ? +5%: deve restare in corso
    s2_non_basta = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=10500,
        equity_picco=10800,
        equity_start_giorno=10400,
        giorno_corrente_chiave="d2",
        stato_precedente=s1,
    )
    assert s2_non_basta["stato"] == "in_corso"
    assert s2_non_basta["fase_nome"] == "fase2"
    assert s2_non_basta["profit_pct"] < 0  # 10500 vs base 10800

    # 11340 = +5% rispetto alla base fase2 (10800) => superata
    s2 = rc.valuta_stato_challenge(
        cfg,
        equity_iniziale=10000,
        equity_corrente=11340,
        equity_picco=11340,
        equity_start_giorno=11000,
        giorno_corrente_chiave="d3",
        stato_precedente=s1,
    )
    assert s2["stato"] == "superata"
    assert s2["profit_pct"] >= 5.0
    assert s2["equity_base_fase"] == 10800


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
    # 19C: superata => funded operativo
    assert ok["stato"] == "funded"
    assert ok["sfida_superata"] is True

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


def test_17b_fase2_base_e_equity_post_superamento_fase1():
    cfg = rc.normalizza_config({
        "modalita": "challenge",
        "tipo_challenge": "two_step",
        "fasi": [
            {"nome": "fase1", "target_profit_pct": 8.0, "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0},
            {"nome": "fase2", "target_profit_pct": 5.0, "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0},
        ],
        "passa_a_funded_dopo_superata": False,
    })
    # Fase 1: base = equity iniziale challenge
    s0 = rc.valuta_stato_challenge(cfg, 10000, 10000, 10000, 10000, "d0", None)
    assert s0["equity_base_fase"] == 10000
    assert s0["fase_corrente"] == 0

    # Supera fase 1 a 10800 (8% su 10000)
    s1 = rc.valuta_stato_challenge(cfg, 10000, 10800, 10800, 10600, "d1", s0)
    assert s1["fase_corrente"] == 1
    assert s1["equity_base_fase"] == 10800  # base fase2 = equity dopo superamento fase1
    assert s1["equity_iniziale"] == 10000    # iniziale challenge resta invariata

    # Stesso equity 10800 in fase2 => profit 0% sulla base fase2 (non 8% sulla iniziale)
    s1b = rc.valuta_stato_challenge(cfg, 10000, 10800, 10800, 10800, "d2", s1)
    assert s1b["stato"] == "in_corso"
    assert s1b["profit_pct"] == 0.0
    assert s1b["fase_nome"] == "fase2"


def test_18a_drawdown_totale_default_da_equity_iniziale_e_picco_configurabile():
    base = {
        "modalita": "challenge",
        "tipo_challenge": "one_step",
        "max_daily_drawdown_pct": 100.0,  # non interferisce
        "max_total_drawdown_pct": 10.0,
        "target_profit_pct": 100.0,
    }
    # Default: da equity iniziale. equity iniziale 10000, picco 12000, corrente 9500 => -5% da iniziale
    cfg_iniziale = rc.normalizza_config({**base, "total_drawdown_tipo": "iniziale"})
    s_ini = rc.valuta_stato_challenge(cfg_iniziale, 10000, 9500, 12000, 9500, "d1")
    assert s_ini["stato"] == "in_corso"
    assert abs(s_ini["dd_totale_pct"] - 5.0) < 0.01

    # Picco/trailing: 9500 vs picco 12000 => -20.833% => fallita
    cfg_picco = rc.normalizza_config({**base, "total_drawdown_tipo": "picco"})
    s_picco = rc.valuta_stato_challenge(cfg_picco, 10000, 9500, 12000, 9500, "d1")
    assert s_picco["stato"] == "fallita"
    assert s_picco["dd_totale_pct"] > 20.0

    # Default esplicito ? "iniziale"
    cfg_default = rc.normalizza_config(base)
    assert cfg_default["total_drawdown_tipo"] == "iniziale"


def test_19c_superata_passa_a_funded_e_puo_operare_con_limiti_funded():
    cfg = rc.normalizza_config({
        "modalita": "challenge",
        "tipo_challenge": "one_step",
        "target_profit_pct": 10.0,
        "max_daily_drawdown_pct": 5.0,
        "max_total_drawdown_pct": 10.0,
        "max_posizioni_aperte": 2,
        "rischio_per_operazione_pct": 0.5,
        "passa_a_funded_dopo_superata": True,
        "funded": {
            "max_daily_drawdown_pct": 4.0,
            "max_total_drawdown_pct": 8.0,
            "max_posizioni_aperte": 3,
            "rischio_per_operazione_pct": 0.25,
        },
    })
    s = rc.valuta_stato_challenge(cfg, 10000, 11000, 11000, 10800, "d1")
    assert s["stato"] == "funded"
    assert s["contesto"] == "funded"
    assert s["sfida_superata"] is True

    # Pu? aprire in funded se rispetta limiti funded
    ok, motivo = rc.puo_aprire_nuova_posizione(cfg, s, posizioni_aperte=1, rischio_operazione_pct=0.20)
    assert ok is True
    assert "funded" in motivo.lower()

    # Bloccata da limite posizioni funded (3)
    ko_pos, motivo_pos = rc.puo_aprire_nuova_posizione(cfg, s, posizioni_aperte=3)
    assert ko_pos is False
    assert "funded" in motivo_pos.lower()

    # Bloccata da rischio funded (0.25%)
    ko_r, motivo_r = rc.puo_aprire_nuova_posizione(cfg, s, posizioni_aperte=0, rischio_operazione_pct=0.5)
    assert ko_r is False
    assert "rischio" in motivo_r.lower()

    # DD funded viene valutato e pu? fallire
    s_ko = rc.valuta_stato_challenge(cfg, 10000, 9000, 11000, 9000, "d2", s)
    assert s_ko["stato"] == "fallita"
    assert s_ko["contesto"] == "funded"
    assert "funded" in (s_ko["motivo"] or "").lower()


def test_19c_superata_senza_transizione_funded_resta_bloccata_compat():
    cfg = rc.normalizza_config({
        "modalita": "challenge",
        "tipo_challenge": "one_step",
        "target_profit_pct": 10.0,
        "passa_a_funded_dopo_superata": False,
    })
    s = rc.valuta_stato_challenge(cfg, 10000, 11000, 11000, 10800, "d1")
    assert s["stato"] == "superata"
    ok, motivo = rc.puo_aprire_nuova_posizione(cfg, s, posizioni_aperte=0)
    assert ok is False
    assert "superata" in motivo.lower()


def test_20a_nessun_preset_upcomers_hardcoded():
    cfg = rc.normalizza_config(None)
    blob = repr(cfg).lower()
    assert "upcomers" not in blob
    assert "up comer" not in blob
    # default resta generico
    assert cfg["tipo_challenge"] == "one_step"
    assert cfg["modalita"] == "libero"
    # normalizzazione non inietta nomi provider
    cfg2 = rc.normalizza_config({"modalita": "challenge", "tipo_challenge": "two_step"})
    blob2 = repr(cfg2).lower()
    assert "upcomers" not in blob2
    # i nomi fase default sono generici
    assert [f["nome"] for f in cfg2["fasi"]] == ["fase1", "fase2"]


def test_limiti_attivi_espongono_min_days_e_contesto():
    cfg = rc.normalizza_config({
        "modalita": "challenge",
        "tipo_challenge": "two_step",
        "fasi": [
            {"nome": "fase1", "target_profit_pct": 8, "max_daily_drawdown_pct": 5, "max_total_drawdown_pct": 10, "min_days": 3},
            {"nome": "fase2", "target_profit_pct": 5, "max_daily_drawdown_pct": 5, "max_total_drawdown_pct": 10, "min_days": 0},
        ],
    })
    s = rc.valuta_stato_challenge(cfg, 10000, 10000, 10000, 10000, "d1")
    assert s["limiti_attivi"]["min_days"] == 3
    assert s["limiti_attivi"]["contesto"] == "challenge"
    assert s["contesto"] == "challenge"

    # funded espone min_days (0) e contesto funded
    s_funded = {
        "stato": "funded",
        "contesto": "funded",
        "fase_corrente": 1,
        "fase_nome": "funded",
    }
    lim_f = rc._limiti_attivi_funded(cfg)
    assert lim_f["contesto"] == "funded"
    assert lim_f["min_days"] == 0


def test_sintesi_health_challenge_espone_campi_richiesti():
    from stato_challenge import sintesi_challenge_per_health

    stato = {
        "modalita": "challenge",
        "stato": "funded",
        "contesto": "funded",
        "fase": 1,
        "fase_nome": "funded",
        "equity_iniziale": 10000.0,
        "equity_picco": 11200.0,
        "motivo": "Target fase1 raggiunto; passaggio a funded (limiti funded attivi).",
        "sfida_superata": True,
        "limiti_attivi": {
            "rischio_per_operazione_pct": 0.25,
            "max_daily_drawdown_pct": 4.0,
            "max_total_drawdown_pct": 8.0,
            "min_days": 0,
        },
        "aggiornato_utc": "2026-12-04T10:00:00Z",
    }
    h = sintesi_challenge_per_health(stato)
    assert h["attiva"] is True
    assert h["stato"] == "funded"
    assert h["contesto"] == "funded"
    assert h["fase"] == "funded"
    assert h["limiti_attivi"]["rischio_per_operazione_pct"] == 0.25
    assert h["limiti_attivi"]["dd_cap_pct"] == 8.0
    assert h["limiti_attivi"]["giorni_min"] == 0
    assert h["capitale_iniziale"] == 10000.0
    assert h["balance_picco"] == 11200.0
    assert h["motivo_blocco"]

    vuoto = sintesi_challenge_per_health(None)
    assert vuoto["attiva"] is False
    assert vuoto["stato"] is None
