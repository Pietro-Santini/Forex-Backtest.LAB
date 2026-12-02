"""La sentinella di sistema deve riconoscere i guasti veri e non gridare al lupo per i dettagli.

Qui si misura il COMPORTAMENTO dei singoli controlli con risposte finte: nessun HTTP esce
davvero, nessun file del repo vero viene letto o scritto (tutto su tmp_path).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import sentinella_sistema as ss  # noqa: E402


def test_conto_demo_vero_e_ok(monkeypatch):
    monkeypatch.setattr(ss, "_get_json", lambda url, timeout=8: (
        (True, {"mt5_connesso": True}, "") if url == ss.PONTE_HEALTH
        else (True, {"reale": False, "login": 123, "server": "MetaQuotes-Demo", "equity": 1.0}, "")))
    r = ss.controllo_ponte_e_conto()
    assert r["stato"] == "OK"


def test_conto_reale_e_guasto_bloccante(monkeypatch):
    """Il solo controllo che deve fermare tutto: un conto non dichiarato demo (regola 13)."""
    def finto(url, timeout=8):
        if url == ss.PONTE_HEALTH:
            return True, {"mt5_connesso": True}, ""
        return True, {"reale": True, "login": 1, "server": "x", "equity": 1.0}, ""
    monkeypatch.setattr(ss, "_get_json", finto)
    r = ss.controllo_ponte_e_conto()
    assert r["stato"] == "GUASTO"
    assert "demo" in r["motivo"].lower() or "reale" in r["motivo"].lower()


def test_ponte_che_non_risponde_e_guasto(monkeypatch):
    monkeypatch.setattr(ss, "_get_json", lambda url, timeout=8: (False, None, "TimeoutError: timed out"))
    r = ss.controllo_ponte_e_conto()
    assert r["stato"] == "GUASTO"


def test_mt5_scollegato_e_solo_attenzione(monkeypatch):
    monkeypatch.setattr(ss, "_get_json", lambda url, timeout=8: (True, {"mt5_connesso": False}, ""))
    r = ss.controllo_ponte_e_conto()
    assert r["stato"] == "ATTENZIONE"


def test_processo_morto_e_guasto(monkeypatch):
    cfg = {"processi": [{"nome": "finto", "script": "x.py", "dato": "x.json", "freschezza_max_sec": 60}]}
    stato = {"processi": {"finto": {"pid": 999999}}}
    monkeypatch.setattr(ss.cp, "pid_vivo", lambda pid: False)
    monkeypatch.setattr(ss.cp, "script_in_esecuzione", lambda script: None)
    monkeypatch.setattr(ss.cp, "dato_fresco", lambda percorso, max_sec: True)
    r = ss.controllo_processi_custode(cfg, stato)
    assert r[0]["stato"] == "GUASTO"


def test_processo_vivo_ma_dato_stantio_e_solo_attenzione(monkeypatch):
    cfg = {"processi": [{"nome": "finto", "script": "x.py", "dato": "x.json", "freschezza_max_sec": 60}]}
    stato = {"processi": {"finto": {"pid": 111}}}
    monkeypatch.setattr(ss.cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(ss.cp, "script_in_esecuzione", lambda script: None)
    monkeypatch.setattr(ss.cp, "dato_fresco", lambda percorso, max_sec: False)
    r = ss.controllo_processi_custode(cfg, stato)
    assert r[0]["stato"] == "ATTENZIONE"


def test_pid_vivo_rotto_su_windows_non_da_falso_guasto(monkeypatch):
    """Il caso vero misurato: pid_vivo() sbaglia sempre (WinError 87), ma script_in_esecuzione()
    trova lo stesso lo script in esecuzione: il processo non deve risultare GUASTO."""
    cfg = {"processi": [{"nome": "finto", "script": "x.py", "dato": "x.json", "freschezza_max_sec": 60}]}
    stato = {"processi": {"finto": {"pid": 22268}}}
    monkeypatch.setattr(ss.cp, "pid_vivo", lambda pid: False)
    monkeypatch.setattr(ss.cp, "script_in_esecuzione", lambda script: 22268)
    monkeypatch.setattr(ss.cp, "dato_fresco", lambda percorso, max_sec: True)
    r = ss.controllo_processi_custode(cfg, stato)
    assert r[0]["stato"] == "OK"


def test_file_vitale_fresco_e_ok(tmp_path):
    p = tmp_path / "laboratorio/ricerca_strategie/risultati/OPPORTUNITA_LIVE.json"
    p.parent.mkdir(parents=True)
    p.write_text("{}", encoding="utf-8")
    r = ss.controllo_file_vitali(tmp_path)
    nomi = {c["nome"]: c for c in r}
    assert nomi["opportunita_live"]["stato"] == "OK"
    assert nomi["analisi_ict_live"]["stato"] == "ATTENZIONE"  # non trovato


def test_file_vitale_vecchio_e_attenzione(tmp_path):
    p = tmp_path / "laboratorio/ricerca_strategie/risultati/OPPORTUNITA_LIVE.json"
    p.parent.mkdir(parents=True)
    p.write_text("{}", encoding="utf-8")
    vecchio = time.time() - 10000
    import os
    os.utime(p, (vecchio, vecchio))
    r = ss.controllo_file_vitali(tmp_path)
    nomi = {c["nome"]: c for c in r}
    assert nomi["opportunita_live"]["stato"] == "ATTENZIONE"


def test_log_con_http_400_e_attenzione(tmp_path):
    cartella = tmp_path / "laboratorio/ricerca_strategie/risultati"
    cartella.mkdir(parents=True)
    (cartella / "segnali_browser_decisore_loop.log").write_text(
        "2026-12-02T10:00:00Z ok\n"
        "2026-12-02T10:01:00Z impossibile leggere /positions: HTTPError: HTTP Error 400: Bad Request\n",
        encoding="utf-8")
    r = ss.controllo_errori_recenti_nei_log(tmp_path)
    assert len(r) == 1
    assert r[0]["stato"] == "ATTENZIONE"


def test_log_pulito_non_segnala_nulla(tmp_path):
    cartella = tmp_path / "laboratorio/ricerca_strategie/risultati"
    cartella.mkdir(parents=True)
    (cartella / "esecutore_demo_loop.log").write_text(
        "2026-12-02T10:00:00Z candidate_strutturali: 10, eseguibili: 0, inviate: 0\n", encoding="utf-8")
    r = ss.controllo_errori_recenti_nei_log(tmp_path)
    assert r == []


def test_esegui_giro_non_si_interrompe_se_un_controllo_solleva(monkeypatch):
    """Un controllo che solleva deve diventare GUASTO per QUEL controllo, non far saltare il giro."""
    def rompe():
        raise RuntimeError("rotto apposta")
    monkeypatch.setattr(ss, "controllo_ponte_e_conto", rompe)
    monkeypatch.setattr(ss, "controllo_feed", lambda: {"nome": "feed", "stato": "OK", "motivo": "ok"})
    monkeypatch.setattr(ss, "controllo_processi_custode", lambda: [])
    monkeypatch.setattr(ss, "controllo_file_vitali", lambda: [])
    monkeypatch.setattr(ss, "controllo_errori_recenti_nei_log", lambda: [])
    r = ss.esegui_giro()
    assert r["stato_generale"] == "GUASTO"
    assert any(c["nome"] == "ponte_e_conto" and "rotto apposta" in c["motivo"] for c in r["controlli"])


def test_stato_generale_e_il_peggiore_dei_controlli(monkeypatch):
    monkeypatch.setattr(ss, "controllo_ponte_e_conto", lambda: {"nome": "a", "stato": "OK", "motivo": "ok"})
    monkeypatch.setattr(ss, "controllo_feed", lambda: {"nome": "b", "stato": "ATTENZIONE", "motivo": "x"})
    monkeypatch.setattr(ss, "controllo_processi_custode", lambda: [])
    monkeypatch.setattr(ss, "controllo_file_vitali", lambda: [])
    monkeypatch.setattr(ss, "controllo_errori_recenti_nei_log", lambda: [])
    r = ss.esegui_giro()
    assert r["stato_generale"] == "ATTENZIONE"


def test_scrivi_report_produce_json_e_md_leggibili(tmp_path):
    rapporto = {"schema": ss.SCHEMA, "at": "2026-12-02T00:00:00Z", "stato_generale": "OK",
                "controlli": [{"nome": "x", "stato": "OK", "motivo": "tutto bene"}]}
    ss.scrivi_report(rapporto, tmp_path)
    letto = json.loads((tmp_path / "SENTINELLA_SISTEMA.json").read_text(encoding="utf-8"))
    assert letto["stato_generale"] == "OK"
    md = (tmp_path / "SENTINELLA_SISTEMA.md").read_text(encoding="utf-8")
    assert "tutto bene" in md
    assert "dato non disponibile" not in md
