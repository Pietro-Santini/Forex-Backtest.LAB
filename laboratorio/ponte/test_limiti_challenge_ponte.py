# -*- coding: utf-8 -*-
"""LIMITI CHALLENGE NEL PONTE (porta unica ordini).

MSG-0057/0061/0067: guardia nel ponte accanto a _ensure_apritore_autorizzato sulle 3 rotte.
Sorgente profilo/limiti: impostazioni_bot.json blocco "conto" (NON STATO_CHALLENGE.json).

Policy (MSG-0057):
  (a) profilo NON leggibile (file mancante/rotto) -> NON bloccare, loggare "profilo conto non leggibile"
  (b) profilo = libero -> MAI rifiutare, anche con equity assente
  (c) profilo = challenge MA stato/equity NON misurabile -> RIFIUTARE con motivo esplicito

Correzione MSG-0067:
- impostazioni_bot_leggi() ritorna payload annidato {"ok":..,"dati":{...}} => conto in payload["dati"]["conto"]
- baseline giorno in dati/baseline_giorno.json (FBL_CARTELLA_DATI): primo ordine del giorno UTC scrive baseline
  col balance corrente e PASSA; poi valuta. Fail-closed solo per equity/balance illeggibili da MT5.
"""
import json
import os
import sys
import types

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))
sys.path.insert(0, os.path.join(RADICE, "laboratorio", "ricerca_strategie"))


def _bridge():
    if "MetaTrader5" not in sys.modules:
        sys.modules["MetaTrader5"] = types.SimpleNamespace(
            initialize=lambda *a, **k: False, shutdown=lambda: None,
            terminal_info=lambda: None, account_info=lambda: None,
            last_error=lambda: (0, ""))
    if "pywinauto" not in sys.modules:
        sys.modules["pywinauto"] = types.ModuleType("pywinauto")
    import bridge
    return bridge


def test_firma_puo_aprire_richiede_dict_stato_non_config():
    """Banco wiring (MSG-0061): il secondo argomento deve essere il dict stato."""
    from regole_challenge import config_conto_da_impostazioni, valuta_stato_challenge, puo_aprire_nuova_posizione
    cfg = config_conto_da_impostazioni({"conto": {"modalita": "challenge", "tipo_challenge": "one_step",
        "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0, "capitale_iniziale": 10000}})
    stato = valuta_stato_challenge(cfg, 10000, 9400, 10000, 10000, "2026-12-08", {})
    assert stato.get("stato") == "fallita"
    ok, motivo = puo_aprire_nuova_posizione(cfg, stato, 0)
    assert ok is False
    ok_sbagliato, _ = puo_aprire_nuova_posizione(cfg, cfg, 0)
    assert ok_sbagliato is True  # pericolo wiring sbagliato


def test_i_conto_challenge_letto_dal_payload_annidato_vero():
    bridge = _bridge()
    payload = {
        "ok": True,
        "salvato_at": "2026-12-08T00:00:00Z",
        "dati": {
            "conto": {
                "modalita": "challenge",
                "tipo_challenge": "two_step",
                "capitale_iniziale": 10000,
                "max_daily_drawdown_pct": 5.0,
            }
        }
    }
    conto = bridge._estrai_conto_cfg_da_payload_impostazioni(payload)
    assert isinstance(conto, dict)
    assert conto.get("modalita") == "challenge"
    assert conto.get("tipo_challenge") == "two_step"


def test_iv_libero_non_rifiuta_mai_neanche_senza_baseline():
    bridge = _bridge()
    payload = {"ok": True, "dati": {"conto": {"modalita": "libero"}}}
    esito = bridge._valuta_blocco_challenge_ponte_runtime(
        payload_impostazioni=payload,
        equity=None, balance=None, posizioni_aperte=0,
        percorso_baseline="/tmp/non_esiste_baseline.json",
        giorno_utc="2026-12-09",
    )
    assert esito["blocca"] is False
    assert esito["policy"] in ("b", "ok")


def test_v_equity_illeggibile_in_challenge_rifiuta():
    bridge = _bridge()
    payload = {"ok": True, "dati": {"conto": {"modalita": "challenge", "capitale_iniziale": 10000,
                                             "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0}}}
    esito = bridge._valuta_blocco_challenge_ponte_runtime(
        payload_impostazioni=payload,
        equity=None, balance=None, posizioni_aperte=0,
        percorso_baseline="/tmp/non_esiste_baseline.json",
        giorno_utc="2026-12-09",
    )
    assert esito["blocca"] is True
    assert "non misurabile" in esito["motivo"].lower()


def test_ii_primo_ordine_del_giorno_senza_baseline_passa_e_scrive_file(tmp_path):
    bridge = _bridge()
    baseline = tmp_path / "baseline_giorno.json"
    payload = {"ok": True, "dati": {"conto": {"modalita": "challenge", "tipo_challenge": "one_step",
                                             "capitale_iniziale": 10000,
                                             "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0}}}
    esito = bridge._valuta_blocco_challenge_ponte_runtime(
        payload_impostazioni=payload,
        equity=10000, balance=10000, posizioni_aperte=0,
        percorso_baseline=str(baseline),
        giorno_utc="2026-12-09",
    )
    assert esito["blocca"] is False
    assert baseline.exists()
    obj = json.loads(baseline.read_text(encoding="utf-8"))
    assert obj.get("giorno") == "2026-12-09"
    assert float(obj.get("equity_start_giorno")) == 10000.0


def test_vi_baseline_di_ieri_si_riscrive_per_oggi_e_passa(tmp_path):
    bridge = _bridge()
    baseline = tmp_path / "baseline_giorno.json"
    baseline.write_text(json.dumps({"giorno": "2026-12-08", "equity_start_giorno": 9000, "scritto_at": "x"}), encoding="utf-8")
    payload = {"ok": True, "dati": {"conto": {"modalita": "challenge", "tipo_challenge": "one_step",
                                             "capitale_iniziale": 10000,
                                             "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0}}}
    esito = bridge._valuta_blocco_challenge_ponte_runtime(
        payload_impostazioni=payload,
        equity=10000, balance=10000, posizioni_aperte=0,
        percorso_baseline=str(baseline),
        giorno_utc="2026-12-09",
    )
    assert esito["blocca"] is False
    obj = json.loads(baseline.read_text(encoding="utf-8"))
    assert obj.get("giorno") == "2026-12-09"
    assert float(obj.get("equity_start_giorno")) == 10000.0


def test_iii_secondo_ordine_con_dd_giornaliero_oltre_5_rifiuta(tmp_path):
    bridge = _bridge()
    baseline = tmp_path / "baseline_giorno.json"
    baseline.write_text(json.dumps({"giorno": "2026-12-09", "equity_start_giorno": 10000, "scritto_at": "x"}), encoding="utf-8")
    payload = {"ok": True, "dati": {"conto": {"modalita": "challenge", "tipo_challenge": "one_step",
                                             "capitale_iniziale": 10000,
                                             "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0}}}
    esito = bridge._valuta_blocco_challenge_ponte_runtime(
        payload_impostazioni=payload,
        equity=9400, balance=9400, posizioni_aperte=0,
        percorso_baseline=str(baseline),
        giorno_utc="2026-12-09",
    )
    assert esito["blocca"] is True
    assert esito.get("stato") == "fallita" or "daily" in esito.get("motivo", "").lower() or "drawdown" in esito.get("motivo", "").lower()
