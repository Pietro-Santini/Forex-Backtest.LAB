# -*- coding: utf-8 -*-
"""Il custode deve vivere dentro il ponte, non in un'attivita' pianificata a parte.

SEGNALATO DAL PROPRIETARIO (2 dicembre 2026, sera): il custode partiva SOLO da un'attivita'
pianificata di Windows "al login". Morto alle 19:18, nessuno lo rialzava fino alle 21:12 (quasi
3 ore senza analisi ne' aperture), perche' quel tipo di attivita' non si ripete da sola durante
il giorno. Il proprietario: «non dobbiamo pianificarlo come attivita' pianificata... quando
attiviamo i pulsanti deve attivarsi lo script... non che lo devo avviare io o un meccanismo
esterno». Cura: il ponte stesso tiene vivo il custode con un controllo periodico interno
(_custode_avvia_se_serve), cosi' l'automazione dipende da un solo interruttore: il ponte acceso
o spento. Questo banco misura il comportamento (quando avvia, quando NON avvia), non la
presenza di una stringa nel codice.
"""
import importlib
import json
import os
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


def modulo_ponte():
    for nome in list(sys.modules):
        if nome in ("mt5_feed_server", "bridge", "server_bridge"):
            del sys.modules[nome]
    import types
    falso = types.SimpleNamespace(TIMEFRAME_M1=1)
    sys.modules["MetaTrader5"] = falso
    mod = importlib.import_module("bridge")
    return mod


def test_senza_file_di_configurazione_non_fa_nulla(tmp_path, monkeypatch):
    mod = modulo_ponte()
    monkeypatch.setattr(mod, "_CUSTODE_CONFIG_FILE", str(tmp_path / "non_esiste.json"))
    chiamate = []
    monkeypatch.setattr(mod.subprocess, "Popen", lambda *a, **k: chiamate.append((a, k)))
    mod._custode_avvia_se_serve()
    assert chiamate == [], "senza configurazione non deve avviare nulla (installer normali)"


def test_con_script_assente_non_fa_nulla(tmp_path, monkeypatch):
    mod = modulo_ponte()
    cfg = tmp_path / "custode_avvio.json"
    cfg.write_text(json.dumps({"python": "python.exe", "script": str(tmp_path / "non_c_e.py"),
                                "cwd": str(tmp_path)}), encoding="utf-8")
    monkeypatch.setattr(mod, "_CUSTODE_CONFIG_FILE", str(cfg))
    chiamate = []
    monkeypatch.setattr(mod.subprocess, "Popen", lambda *a, **k: chiamate.append((a, k)))
    mod._custode_avvia_se_serve()
    assert chiamate == []


def test_custode_morto_viene_avviato(tmp_path, monkeypatch):
    mod = modulo_ponte()
    script = tmp_path / "custode_processi.py"
    script.write_text("# finto", encoding="utf-8")
    cfg = tmp_path / "custode_avvio.json"
    cfg.write_text(json.dumps({"python": "C:\\Python314\\python.exe", "script": str(script),
                                "cwd": str(tmp_path)}), encoding="utf-8")
    monkeypatch.setattr(mod, "_CUSTODE_CONFIG_FILE", str(cfg))
    monkeypatch.setattr(mod, "_custode_vivo", lambda percorso: False)
    chiamate = []
    monkeypatch.setattr(mod.subprocess, "Popen", lambda *a, **k: chiamate.append((a, k)))
    mod._custode_avvia_se_serve()
    assert len(chiamate) == 1, "custode morto: deve avviarne uno nuovo"
    args, kwargs = chiamate[0]
    assert str(script) in args[0]
    assert kwargs.get("cwd") == str(tmp_path)


def test_custode_gia_vivo_non_ne_avvia_un_secondo(tmp_path, monkeypatch):
    mod = modulo_ponte()
    script = tmp_path / "custode_processi.py"
    script.write_text("# finto", encoding="utf-8")
    cfg = tmp_path / "custode_avvio.json"
    cfg.write_text(json.dumps({"python": "C:\\Python314\\python.exe", "script": str(script),
                                "cwd": str(tmp_path)}), encoding="utf-8")
    monkeypatch.setattr(mod, "_CUSTODE_CONFIG_FILE", str(cfg))
    monkeypatch.setattr(mod, "_custode_vivo", lambda percorso: True)
    chiamate = []
    monkeypatch.setattr(mod.subprocess, "Popen", lambda *a, **k: chiamate.append((a, k)))
    mod._custode_avvia_se_serve()
    assert chiamate == [], "gia' vivo: non deve avviarne un secondo"
