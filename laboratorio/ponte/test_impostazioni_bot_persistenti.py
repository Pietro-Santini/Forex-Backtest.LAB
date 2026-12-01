"""Le impostazioni del bot sopravvivono al riavvio dell'app: copia autorevole sul ponte.

Il proprietario: «le scelte che facciamo sulle impostazioni del bot automatico devono rimanere
salvate, non che ogni volta devo andare sulle impostazioni e riselezionare tutto».
"""
import importlib
import json
import os
import sys
import types

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


class FintoMt5:
    TIMEFRAME_M1 = 1
    TIMEFRAME_M5 = 5
    TIMEFRAME_M15 = 15
    TIMEFRAME_M30 = 30
    TIMEFRAME_H1 = 60

    def account_info(self):
        return None

    def terminal_info(self):
        return types.SimpleNamespace(trade_allowed=True)

    def __getattr__(self, nome):
        if nome.startswith("TIMEFRAME_"):
            return 1
        raise AttributeError(nome)


def modulo_ponte(tmp_path):
    sys.modules["MetaTrader5"] = FintoMt5()
    for nome in list(sys.modules):
        if nome == "bridge":
            del sys.modules[nome]
    mod = importlib.import_module("bridge")
    mod.mt5 = FintoMt5()
    mod.mt5_connected = False
    mod._MT5_CREDENZIALI.update({"login": None, "password": None, "server": None})
    mod._IMPOSTAZIONI_BOT_FILE = str(tmp_path / "dati" / "impostazioni_bot.json")
    return mod


def test_nessun_file_restituisce_vuoto(tmp_path):
    mod = modulo_ponte(tmp_path)
    r = mod.impostazioni_bot_leggi()
    assert r["ok"] is True and r["dati"] is None and r["salvato_at"] is None


def test_salvataggio_e_rilettura(tmp_path):
    mod = modulo_ponte(tmp_path)
    dati = {"master": True, "generale": {"rischioPct": 0.5}, "indicatori": {"x": {"enabled": True}}}
    r = mod.impostazioni_bot_salva(mod.ImpostazioniBotRequest(dati=dati, salvato_at="2026-12-01T00:00:00Z"))
    assert r["ok"] is True
    letto = mod.impostazioni_bot_leggi()
    assert letto["dati"]["master"] is True
    assert letto["dati"]["indicatori"]["x"]["enabled"] is True
    assert letto["salvato_at"] == "2026-12-01T00:00:00Z"


def test_scrittura_atomica_senza_file_temporaneo(tmp_path):
    mod = modulo_ponte(tmp_path)
    mod.impostazioni_bot_salva(mod.ImpostazioniBotRequest(dati={"master": True}))
    cartella = tmp_path / "dati"
    assert (cartella / "impostazioni_bot.json").exists()
    assert not (cartella / "impostazioni_bot.json.tmp").exists()
