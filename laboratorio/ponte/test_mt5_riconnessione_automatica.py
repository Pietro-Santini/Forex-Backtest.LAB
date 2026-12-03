"""Auto-ripristino del collegamento MT5 senza riavviare l'app.

SEGNALATO DAL PROPRIETARIO (1 dicembre 2026): «dopo un po' di tempo non risponde piu' il ponte
di collegamento quando vado a cercare di collegarmi con MT5 non riesce proprio a collegarsi, mi
da' errore di connessione, devo per forza chiudere l'applicazione e riavviare tutti i processi;
le aperture automatiche smettono di funzionare».

La cura: /connect ricorda login/server/password SOLO in RAM e `/health`, prima di ogni ordine
e in ogni risposta, prova a ripristinare il collegamento caduto. Niente password su disco o nei
log. Questo banco misura il comportamento con un MetaTrader5 finto.
"""
import importlib
import os
import sys
import types

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


class FintoMt5:
    def __init__(self):
        self.account_risposta = None
        self.init_risposta = True
        self.login_risposta = True
        self.shutdown_chiamate = 0
        self.init_chiamate = 0
        self.login_chiamate = 0
        self.ultimo_login = None
        self.TIMEFRAME_M1 = 1
        self.TIMEFRAME_M5 = 5
        self.TIMEFRAME_M15 = 15
        self.TIMEFRAME_M30 = 30
        self.TIMEFRAME_H1 = 60

    def account_info(self):
        return self.account_risposta

    def shutdown(self):
        self.shutdown_chiamate += 1

    def initialize(self, *a, **k):
        self.init_chiamate += 1
        return self.init_risposta

    def login(self, login=None, password=None, server=None, timeout=None):
        self.login_chiamate += 1
        self.ultimo_login = (login, password, server)
        return self.login_risposta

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
    falso = FintoMt5()
    sys.modules["MetaTrader5"] = falso
    for nome in list(sys.modules):
        if nome in ("mt5_feed_server", "bridge", "server_bridge"):
            del sys.modules[nome]
    # il ponte vero si chiama bridge.py in installer_build/build
    mod = importlib.import_module("bridge")
    mod.mt5 = falso
    mod.mt5_connected = True
    mod._MT5_CREDENZIALI.update({"login": None, "password": None, "server": None})
    return mod, falso


def test_conto_vivo_non_tocca_niente():
    mod, falso = modulo_ponte()
    falso.account_risposta = types.SimpleNamespace(login=123, server="Demo")
    assert mod._mt5_ripristina_se_necessario() is True
    assert falso.shutdown_chiamate == 0 and falso.init_chiamate == 0
    assert mod.mt5_connected is True


def test_collegamento_caduto_si_ripristina_da_solo():
    mod, falso = modulo_ponte()
    falso.account_risposta = None
    mod._MT5_CREDENZIALI.update({"login": 10013846026, "password": "segreta", "server": "MetaQuotes-Demo"})
    assert mod._mt5_ripristina_se_necessario() is True
    assert falso.shutdown_chiamate == 1 and falso.init_chiamate == 1 and falso.login_chiamate == 1
    assert falso.ultimo_login == (10013846026, "segreta", "MetaQuotes-Demo")
    assert mod.mt5_connected is True


def test_senza_credenziali_non_riesce_e_non_finge():
    mod, falso = modulo_ponte()
    falso.account_risposta = None
    assert mod._mt5_ripristina_se_necessario() is False
    assert mod.mt5_connected is False
    assert falso.login_chiamate == 0


def test_initialize_fallito_resta_scollegato():
    mod, falso = modulo_ponte()
    falso.account_risposta = None
    falso.init_risposta = False
    mod._MT5_CREDENZIALI.update({"login": 1, "password": "p", "server": "s"})
    assert mod._mt5_ripristina_se_necessario() is False
    assert mod.mt5_connected is False


def test_login_fallito_resta_scollegato():
    mod, falso = modulo_ponte()
    falso.account_risposta = None
    falso.login_risposta = False
    mod._MT5_CREDENZIALI.update({"login": 1, "password": "p", "server": "s"})
    assert mod._mt5_ripristina_se_necessario() is False
    assert mod.mt5_connected is False


def test_health_dichiara_stato_e_non_perde_password():
    mod, falso = modulo_ponte()
    falso.account_risposta = None
    mod._MT5_CREDENZIALI.update({"login": 1, "password": "NON_MAI_NEL_JSON", "server": "s"})
    out = mod.health()
    assert "NON_MAI_NEL_JSON" not in str(out)
    assert out["status"] == "ok"
    assert "mt5_connesso" in out and "mt5_ripristinato" in out


# MISURATO (1 dicembre 2026, sera): SEGNALATO dal proprietario come "il ponte si interrompe
# senza motivo e quando provo a riconnettermi non risponde". Causa reale: _mt5_ripristina_se_
# necessario() usciva subito con `mt5_connected` gia' a False (il caso che dovrebbe guarire),
# senza mai riprovare con le credenziali ancora in RAM. Nessuno dei test sopra lo misurava:
# tutti partivano da mt5_connected=True (modulo_ponte() lo imposta cosi'). Queste prove
# coprono esattamente il buco.

def test_gia_scollegato_ma_con_credenziali_in_ram_si_ricollega_da_solo():
    mod, falso = modulo_ponte()
    mod.mt5_connected = False  # il caso vero: una chiamata precedente era gia' fallita
    falso.account_risposta = types.SimpleNamespace(login=10013846026, server="MetaQuotes-Demo")
    mod._MT5_CREDENZIALI.update({"login": 10013846026, "password": "segreta", "server": "MetaQuotes-Demo"})
    assert mod._mt5_ripristina_se_necessario() is True, (
        "con le credenziali ancora in RAM, mt5_connected=False NON deve impedire il recupero")
    assert falso.init_chiamate == 1 and falso.login_chiamate == 1
    assert mod.mt5_connected is True


def test_gia_scollegato_senza_credenziali_resta_scollegato_senza_inventare():
    mod, falso = modulo_ponte()
    mod.mt5_connected = False
    falso.account_risposta = None
    assert mod._mt5_ripristina_se_necessario() is False
    assert falso.login_chiamate == 0
    assert mod.mt5_connected is False


def test_disconnetti_manuale_cancella_le_credenziali_cosi_non_si_riaccende_da_solo(monkeypatch):
    """Senza questa pulizia, la cura sopra farebbe ricollegare MT5 al primo /health dopo un
    "Disconnetti" voluto dall'utente - vanificando il pulsante. monkeypatch (non
    un'assegnazione diretta) ripristina _accesso.richiesta_locale da solo a fine prova: senza,
    i banchi di test_server_oracle.py che girano dopo questo nello stesso processo troverebbero
    il controllo della chiave sempre disattivato."""
    mod, falso = modulo_ponte()
    mod.mt5_connected = True
    mod._MT5_CREDENZIALI.update({"login": 10013846026, "password": "segreta", "server": "MetaQuotes-Demo"})
    finta_richiesta = types.SimpleNamespace(query_params={}, client=types.SimpleNamespace(host="127.0.0.1"))
    monkeypatch.setattr(mod._accesso, "richiesta_locale", lambda request: True)
    mod.disconnect(finta_richiesta)
    assert mod._MT5_CREDENZIALI == {"login": None, "password": None, "server": None}
    falso.account_risposta = types.SimpleNamespace(login=10013846026, server="MetaQuotes-Demo")
    assert mod._mt5_ripristina_se_necessario() is False, (
        "dopo Disconnetti non devono restare credenziali con cui ricollegarsi da solo")
    assert falso.login_chiamate == 0
