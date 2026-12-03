"""/health non deve mai attendere un ripristino MT5 vero e proprio.

SEGNALATO DAL PROPRIETARIO (2 dicembre 2026, sera): «MT5 si scollega ancora in maniera casuale
e non si ricollega». MISURATO: /health chiamava _mt5_ripristina_se_necessario() per intero e ne
aspettava la risposta - un login al broker lento (fisiologico, non un errore) poteva superare
il timeout di 8 secondi con cui il custode interroga questa rotta ogni 60 secondi. Il custode,
per il servizio "ponte", ha "riavvio_app": true: leggeva "non risponde" e uccideva l'intero
programma, scollegando per davvero un MT5 che magari stava per riconnettersi da solo un istante
dopo. Questo banco misura che /health torni SEMPRE in pochi istanti, anche quando il login
finto e' lento, usando un MetaTrader5 finto come gli altri banchi di questa cartella.
"""
import importlib
import os
import sys
import time
import types

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


class FintoMt5Lento:
    def __init__(self):
        self.account_risposta = None
        self.login_ritardo_sec = 0.0
        self.login_chiamate = 0
        self.TIMEFRAME_M1 = 1

    def account_info(self):
        return self.account_risposta

    def shutdown(self):
        pass

    def initialize(self, *a, **k):
        return True

    def login(self, login=None, password=None, server=None, timeout=None):
        self.login_chiamate += 1
        time.sleep(self.login_ritardo_sec)
        return True

    def last_error(self):
        return "errore finto"

    def symbol_info(self, *a, **k):
        return None

    def terminal_info(self):
        return types.SimpleNamespace(trade_allowed=True)

    def __getattr__(self, nome):
        if nome.startswith("TIMEFRAME_"):
            return 1
        raise AttributeError(nome)


def modulo_ponte():
    falso = FintoMt5Lento()
    sys.modules["MetaTrader5"] = falso
    for nome in list(sys.modules):
        if nome in ("mt5_feed_server", "bridge", "server_bridge"):
            del sys.modules[nome]
    mod = importlib.import_module("bridge")
    mod.mt5 = falso
    mod.mt5_connected = False
    mod._MT5_CREDENZIALI.update({"login": None, "password": None, "server": None})
    return mod, falso


def test_health_torna_subito_anche_con_login_lento():
    mod, falso = modulo_ponte()
    falso.login_ritardo_sec = 3.0  # piu' del tempo che /health deve mai aspettare
    mod._MT5_CREDENZIALI.update({"login": 1, "password": "p", "server": "s"})

    inizio = time.time()
    out = mod.health()
    durata = time.time() - inizio

    assert durata < 1.0, f"/health ha aspettato {durata:.2f}s: deve rispondere subito"
    assert out["status"] == "ok"
    assert out["mt5_connesso"] is False  # il tentativo e' ancora in corso in sottofondo

    # Il ripristino deve comunque succedere, solo non bloccando la risposta.
    scaduto = time.time() + 5
    while time.time() < scaduto and not mod.mt5_connected:
        time.sleep(0.05)
    assert mod.mt5_connected is True, "il ripristino in sottofondo non e' mai arrivato"
    assert falso.login_chiamate == 1


def test_health_non_avvia_due_ripristini_in_parallelo():
    mod, falso = modulo_ponte()
    falso.login_ritardo_sec = 0.5
    mod._MT5_CREDENZIALI.update({"login": 1, "password": "p", "server": "s"})

    mod.health()
    time.sleep(0.05)
    mod.health()  # un secondo tentativo mentre il primo e' ancora in corso: non deve aggiungersi

    scaduto = time.time() + 5
    while time.time() < scaduto and not mod.mt5_connected:
        time.sleep(0.05)
    assert mod.mt5_connected is True
    assert falso.login_chiamate == 1, "due /health in rapida sequenza non devono avviare due login"
