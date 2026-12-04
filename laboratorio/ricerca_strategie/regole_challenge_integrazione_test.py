# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import esecutore_demo_live as mod
from regole_challenge import normalizza_config, valuta_stato_challenge
from stato_challenge import aggiorna_stato_challenge, carica_stato_challenge, salva_stato_challenge


def opp(**campi):
    base = {
        "timestamp_utc": "2026-12-03T10:16:41Z",
        "barra_utc": "2026-12-03T10:15:00Z",
        "asset": "XAUUSD",
        "timeframe": "M5",
        "sessione": "London (07-16 UTC)",
        "nome_formazione": "choch_mss",
        "direzione": 1,
        "in_formazione": True,
        "livelli": {},
        "motivo": "prova",
        "entry": 3690.0,
        "sl": 3680.0,
        "tp": 3710.0,
        "rr": 2.0,
        "pip_size": 0.01,
        "valore_unita_euro": 100.0,
        "checklist": {"passo_01": {"esito": "ok", "nota": "prova"}},
        "confidenza": {"punteggio": 95, "etichetta": "alta"},
    }
    base.update(campi)
    return base


def prezzi():
    return {"XAUUSD": {"prezzo": 3690.0, "timestamp_utc": "2026-12-03T10:15:00Z", "fonte": "prova"}}


def conto_demo(equity=10000.0, balance=10000.0, margin=0.0):
    return {
        "ok": True,
        "account": {
            "login": "10013846026",
            "server": "MetaQuotes-Demo",
            "trade_mode": 0,
            "reale": False,
            "equity": equity,
            "balance": balance,
            "margin": margin,
            "currency": "EUR",
        },
        "controlli": {"login": "10013846026", "server": "MetaQuotes-Demo", "equity": equity, "valuta": "EUR"},
        "motivi": [],
    }


def stato_ok(cfg, equity_corrente=10000.0, equity_iniziale=10000.0, equity_picco=10000.0, equity_start_giorno=10000.0):
    return valuta_stato_challenge(cfg, equity_iniziale, equity_corrente, equity_picco, equity_start_giorno, "2026-12-04", {})


def test_conto_libero_non_blocca(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 70.0)
    cfg = {"modalita": "libero"}
    r = mod.valuta(opp(), prezzi(), {}, slot=10, inviati_oggi=0, equity=10000.0,
                   posizioni_per_asset={}, posizioni=[], reg={}, segnali_gia_visti=set(),
                   config_conto=cfg, stato_challenge_valutato={"stato": "libero"},
                   conto_snapshot=conto_demo())
    assert r["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert r["conto_modalita"] == "libero"


def test_challenge_dd_superato_blocca(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 70.0)
    cfg = {"modalita": "challenge", "max_daily_drawdown_pct": 5, "max_total_drawdown_pct": 10,
           "target_profit_pct": 10, "tipo_challenge": "one_step"}
    st = stato_ok(cfg, equity_corrente=9400.0, equity_iniziale=10000.0, equity_picco=10000.0, equity_start_giorno=10000.0)
    assert st["stato"] == "fallita"
    r = mod.valuta(opp(), prezzi(), {}, slot=10, inviati_oggi=0, equity=9400.0,
                   posizioni_per_asset={}, posizioni=[], reg={}, segnali_gia_visti=set(),
                   config_conto=cfg, stato_challenge_valutato=st, conto_snapshot=conto_demo(equity=9400.0))
    assert r["esito"] == "NON INVIATO"
    assert "challenge" in (r["motivo"] or "").lower()
    assert r["challenge_stato"] == "fallita"


def test_challenge_max_posizioni_blocca(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 70.0)
    cfg = {"modalita": "challenge", "max_posizioni_aperte": 2, "max_total_drawdown_pct": 10,
           "max_daily_drawdown_pct": 5, "target_profit_pct": 10}
    st = stato_ok(cfg)
    r = mod.valuta(opp(), prezzi(), {}, slot=10, inviati_oggi=0, equity=10000.0,
                   posizioni_per_asset={"XAUUSD": 1, "EURUSD": 1}, posizioni=[], reg={}, segnali_gia_visti=set(),
                   config_conto=cfg, stato_challenge_valutato=st, conto_snapshot=conto_demo())
    assert r["esito"] == "NON INVIATO"
    assert "max posizioni" in (r["motivo"] or "").lower()


def test_challenge_superata_passa_a_funded_e_consente_aperture_con_limiti(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 70.0)
    # 19C: superata -> funded operativo (limiti funded), non blocco definitivo
    cfg = {
        "modalita": "challenge", "target_profit_pct": 10, "max_daily_drawdown_pct": 5,
        "max_total_drawdown_pct": 10, "passa_a_funded_dopo_superata": True,
        "funded": {"max_posizioni_aperte": 2, "rischio_per_operazione_pct": 0.5,
                   "max_daily_drawdown_pct": 5, "max_total_drawdown_pct": 10},
    }
    st = stato_ok(cfg, equity_corrente=11100.0, equity_iniziale=10000.0, equity_picco=11100.0, equity_start_giorno=10000.0)
    assert st["stato"] == "funded"
    assert st["contesto"] == "funded"
    r = mod.valuta(opp(), prezzi(), {}, slot=10, inviati_oggi=0, equity=11100.0,
                   posizioni_per_asset={}, posizioni=[], reg={}, segnali_gia_visti=set(),
                   config_conto=cfg, stato_challenge_valutato=st, conto_snapshot=conto_demo(equity=11100.0))
    assert r["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert r["challenge_stato"] == "funded"


def test_challenge_funded_blocca_se_limite_posizioni_funded_superato(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 70.0)
    cfg = {
        "modalita": "challenge", "target_profit_pct": 10, "max_daily_drawdown_pct": 5,
        "max_total_drawdown_pct": 10, "passa_a_funded_dopo_superata": True,
        "funded": {"max_posizioni_aperte": 1, "rischio_per_operazione_pct": 0.5,
                   "max_daily_drawdown_pct": 5, "max_total_drawdown_pct": 10},
    }
    st = stato_ok(cfg, equity_corrente=11100.0, equity_iniziale=10000.0, equity_picco=11100.0, equity_start_giorno=10000.0)
    assert st["stato"] == "funded"
    r = mod.valuta(opp(), prezzi(), {}, slot=10, inviati_oggi=0, equity=11100.0,
                   posizioni_per_asset={"XAUUSD": 1}, posizioni=[], reg={}, segnali_gia_visti=set(),
                   config_conto=cfg, stato_challenge_valutato=st, conto_snapshot=conto_demo(equity=11100.0))
    assert r["esito"] == "NON INVIATO"
    assert "max posizioni" in (r["motivo"] or "").lower()
    assert "funded" in (r["motivo"] or "").lower()


def test_challenge_superata_senza_funded_resta_bloccata_compat(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 70.0)
    cfg = {"modalita": "challenge", "target_profit_pct": 10, "max_daily_drawdown_pct": 5,
           "max_total_drawdown_pct": 10, "passa_a_funded_dopo_superata": False}
    st = stato_ok(cfg, equity_corrente=11100.0, equity_iniziale=10000.0, equity_picco=11100.0, equity_start_giorno=10000.0)
    assert st["stato"] == "superata"
    r = mod.valuta(opp(), prezzi(), {}, slot=10, inviati_oggi=0, equity=11100.0,
                   posizioni_per_asset={}, posizioni=[], reg={}, segnali_gia_visti=set(),
                   config_conto=cfg, stato_challenge_valutato=st, conto_snapshot=conto_demo(equity=11100.0))
    assert r["esito"] == "NON INVIATO"
    assert "superata" in (r["motivo"] or "").lower()


def test_rischio_per_operazione_da_config_cappato(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 70.0)
    # rischio globale 0.5%, challenge chiede 0.25% -> deve usare 0.25% (cap)
    monkeypatch.setattr(mod, "RISCHIO_FRAZIONE", 0.005)
    cfg = {"modalita": "challenge", "rischio_per_operazione_pct": 0.25,
           "max_daily_drawdown_pct": 5, "max_total_drawdown_pct": 10, "target_profit_pct": 10}
    st = stato_ok(cfg)
    r = mod.valuta(opp(), prezzi(), {}, slot=10, inviati_oggi=0, equity=10000.0,
                   posizioni_per_asset={}, posizioni=[], reg={}, segnali_gia_visti=set(),
                   config_conto=cfg, stato_challenge_valutato=st, conto_snapshot=conto_demo())
    assert r["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert r["rischio_percentuale"] == 0.25
    # con 0.25% di 10000 = 25 EUR, distanza 10, valore_unita 100 => 0.02 lotti (grezzo 0.025 floor passo 0.01)
    assert r["lotti"] == 0.02
    assert r["rischio_euro"] <= 25.01


def test_fail_safe_challenge_senza_stato_blocca(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 70.0)
    cfg = {"modalita": "challenge"}
    # nessuno stato passato => fail-safe
    r = mod.valuta(opp(), prezzi(), {}, slot=10, inviati_oggi=0, equity=10000.0,
                   posizioni_per_asset={}, posizioni=[], reg={}, segnali_gia_visti=set(),
                   config_conto=cfg, stato_challenge_valutato=None, conto_snapshot=conto_demo())
    assert r["esito"] == "NON INVIATO"
    assert "fail-safe" in (r["motivo"] or "").lower()


def test_stato_challenge_persistito(tmp_path):
    percorso = tmp_path / "STATO_CHALLENGE.json"
    cfg = normalizza_config({"modalita": "challenge", "max_daily_drawdown_pct": 5, "max_total_drawdown_pct": 10, "target_profit_pct": 10})
    st = valuta_stato_challenge(cfg, 10000, 9600, 10000, 10000, "2026-12-04", {})
    salvato = aggiorna_stato_challenge(st, percorso=str(percorso))
    assert percorso.exists()
    caricato = carica_stato_challenge(str(percorso))
    assert caricato["stato"] == "in_corso"
    assert caricato["equity_iniziale"] == 10000
    assert caricato["equity_picco"] == 10000
    assert salvato["aggiornato_utc"]


def test_valuta_e_persisti_fail_safe_senza_equity_in_challenge(tmp_path, monkeypatch):
    monkeypatch.setattr(mod, "PERCORSO_STATO_CHALLENGE", str(tmp_path / "STATO_CHALLENGE.json"))
    cfg = {"modalita": "challenge", "max_daily_drawdown_pct": 5, "max_total_drawdown_pct": 10, "target_profit_pct": 10}
    conto = {"account": {"equity": None, "balance": None, "margin": None}}
    st = mod.valuta_e_persisti_challenge(cfg, conto, percorso_stato=str(tmp_path / "STATO_CHALLENGE.json"))
    assert st["stato"] == "in_corso"
    assert st.get("blocco_fail_safe") is True
    assert "fail-safe" in (st.get("motivo") or "").lower()
    assert (tmp_path / "STATO_CHALLENGE.json").exists()
