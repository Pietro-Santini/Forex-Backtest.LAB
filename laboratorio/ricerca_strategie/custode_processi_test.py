"""Il CUSTODE non lascia morire i processi che servono (richiesta del proprietario, 1/12/2026).

MISURATO prima della cura: il monitor delle opportunita' era morto da un giorno (PermissionError
su os.replace) e il ponte era morto per `NameError: math` — in tutti e due i casi l'app restava
rotta o con dati fermi, e nessuno lo diceva.

Qui si misura il COMPORTAMENTO del custode con processi e servizi finti: nessun processo viene
avviato davvero, nessun HTTP esce davvero, nessun ordine.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import custode_processi as cp  # noqa: E402


def _config(tmp_path, monkeypatch, extra=None):
    cfg = {
        "intervallo_sec": 60,
        "processi": [
            {"nome": "monitor", "script": "laboratorio/ricerca_strategie/monitor_live_opportunita.py",
             "dato": "laboratorio/ricerca_strategie/risultati/OPPORTUNITA_LIVE.json",
             "freschezza_max_sec": 180},
        ],
        "servizi": [{"nome": "ponte", "url": "http://127.0.0.1:8000/health", "riavvio_app": True}],
        "autorizza_riavvio_app": False,
    }
    if extra:
        cfg.update(extra)
    monkeypatch.setattr(cp, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cp, "LOG", tmp_path / "custode.log")
    monkeypatch.setattr(cp, "RISULTATI", tmp_path)
    return cfg


def test_processo_morto_viene_riavviato(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: False)
    monkeypatch.setattr(cp, "script_in_esecuzione", lambda script: None)
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script) or 4321)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    stato = cp.leggi_stato()
    r = cp.un_giro(cfg, stato)
    assert len(avviati) == 1, "il processo morto deve essere riavviato: " + str(avviati)
    assert r["processi"][0]["azione"] == "avviato"
    assert stato["processi"]["monitor"]["pid"] == 4321
    assert any(x["nome"] == "monitor" for x in stato["riavvii"])


def test_dato_stantio_fa_riavviare_il_processo(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)     # il processo è vivo...
    monkeypatch.setattr(cp, "script_in_esecuzione", lambda script: None)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: False)  # ...ma il dato è fermo
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script) or 5555)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert len(avviati) == 1, "dato non fresco = processo riavviato: " + str(avviati)
    assert r["processi"][0]["azione"] == "riavviato_dato_stantio"


def test_processo_vivo_e_dato_fresco_non_viene_toccato(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script))
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert avviati == [], "nessun riavvio se tutto va bene: " + str(avviati)
    assert r["processi"][0]["azione"] == "nessuna"


def test_processo_avviato_da_altri_viene_adottato_non_duplicato(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: False)
    monkeypatch.setattr(cp, "script_in_esecuzione", lambda script: 777)
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script))
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert avviati == [], "un processo gia' vivo non si duplica: " + str(avviati)
    assert r["processi"][0]["azione"] == "adottato"


def test_servizio_rotto_senza_autorizzazione_non_riavvia_l_app(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "Connection refused"))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert r["servizi"][0]["ok"] is False
    assert r["riavvii"][0]["autorizzato"] is False, "senza il si' del proprietario l'app non si tocca"
    assert "autorizzazione" in r["riavvii"][0]["nota"]
    assert (tmp_path / "custode.log").exists()


def test_servizio_rotto_con_autorizzazione_viene_registrato_il_riavvio(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch, {"autorizza_riavvio_app": True})
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "timeout"))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert r["riavvii"][0]["autorizzato"] is True


def test_stato_rotto_torna_quello_pulito(tmp_path, monkeypatch):
    monkeypatch.setattr(cp, "STATO", tmp_path / "non_esiste.json")
    assert cp.leggi_stato()["schema"] == cp.SCHEMA
    monkeypatch.setattr(cp, "STATO", tmp_path / "sporcizia.json")
    cp.STATO.write_text("{ non json", encoding="utf-8")
    assert cp.leggi_stato()["schema"] == cp.SCHEMA


def test_configurazione_assente_torna_il_default(tmp_path, monkeypatch):
    monkeypatch.setattr(cp, "CONFIG", tmp_path / "non_esiste.json")
    cfg = cp.carica_config()
    assert "processi" in cfg and "servizi" in cfg
    assert cfg["autorizza_riavvio_app"] is False, "il riavvio dell'app non è mai acceso per default"


def test_esecutore_demo_ha_soglia_di_freschezza_sul_proprio_log(tmp_path, monkeypatch):
    """Richiesta del proprietario (1/12/2026): solo l'esecutore ordini si riavvia da solo se si
    blocca (vivo ma fermo), non il ponte o l'applicazione. Il default deve avere una soglia reale
    sul suo log, non piu' 'dato: None' (che non veniva mai considerato stantio)."""
    cfg = cp.DEFAULT_CONFIG
    voce = next(p for p in cfg["processi"] if p["nome"] == "esecutore_demo")
    assert voce["dato"] == "laboratorio/ricerca_strategie/risultati/esecutore_demo_loop.log"
    assert voce["freschezza_max_sec"] > 0
    assert cfg["autorizza_riavvio_app"] is False, "il ponte/app restano fuori da questa cura"


def test_esecutore_bloccato_ma_vivo_viene_riavviato_senza_toccare_il_ponte(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    cfg["processi"] = [
        {"nome": "esecutore_demo", "script": "laboratorio/ricerca_strategie/esecutore_demo_loop.py",
         "dato": "laboratorio/ricerca_strategie/risultati/esecutore_demo_loop.log",
         "freschezza_max_sec": 600},
    ]
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)          # processo vivo...
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: False)  # ...ma log fermo
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script) or 9999)
    ponte_chiamato = []
    monkeypatch.setattr(cp, "servizio_risponde",
                         lambda url, timeout=8: (ponte_chiamato.append(url), (True, ""))[1])
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert avviati == ["laboratorio/ricerca_strategie/esecutore_demo_loop.py"]
    assert r["processi"][0]["azione"] == "riavviato_dato_stantio"
    assert r["riavvii"] == [], "nessun riavvio di servizi (ponte/app): solo l'esecutore"


def test_nessun_ordine_e_nessun_post_nel_custode(tmp_path, monkeypatch):
    """Il custode non ha alcuna funzione di trading: non puo' scrivere sul conto."""
    vietati = [n for n in dir(cp) if any(
        parola in n.lower() for parola in ("order", "ordine", "trade", "buy", "sell", "close"))]
    assert vietati == [], "il custode non deve avere funzioni di trading: " + str(vietati)


def test_giro_con_eccezione_non_interrompe_il_custode(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)

    def esplodi(percorso, max_sec):
        raise RuntimeError("dato illeggibile")

    monkeypatch.setattr(cp, "dato_fresco", esplodi)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    # un_giro lascia propagare: a catturare è il ciclo del main(), che resta vivo.
    with pytest.raises(RuntimeError):
        cp.un_giro(cfg, cp.leggi_stato())