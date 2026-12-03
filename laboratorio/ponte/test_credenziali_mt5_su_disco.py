# -*- coding: utf-8 -*-
"""Le credenziali MT5 sopravvivono a un riavvio del ponte (richiesto esplicitamente).

RICHIESTO DAL PROPRIETARIO (2 dicembre 2026, notte), dopo che una sentinella nuova ha trovato
MT5 scollegato da piu' di un'ora senza che nulla lo correggesse: «salva le credenziali su
disco», cosi' il ponte si ricollega da solo dopo un riavvio, senza bisogno che una pagina del
browser sia aperta a richiamare /connect.

MISURATO quello stesso giorno: le credenziali vivevano SOLO in RAM (_MT5_CREDENZIALI). Il
custode riavvia il ponte quando /health non risponde, ma /health risponde "ok" anche con MT5
scollegato (e' la salute del PONTE, non di MT5): tre riavvii in un'ora e mezza hanno svuotato
la RAM tre volte, e MT5 e' rimasto scollegato quasi sempre perche' nessuna pagina era aperta
per rimettere le credenziali.

Qui si misura il COMPORTAMENTO con un MetaTrader5 finto e un file su disco vero (in tmp_path):
nessun ordine, nessuna password nei log, nessuna rete.
"""
import importlib
import os
import sys
import types

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))

# _dpapi_proteggi/_dpapi_sblocca (bridge.py) ritornano sempre None quando os.name != "nt": e'
# CryptProtectData/CryptUnprotectData di Windows, non esiste altrove. I banchi che hanno
# davvero bisogno di una cifratura funzionante sono quindi solo-Windows; quelli che misurano
# il comportamento "senza file"/"file corrotto" restano validi ovunque e NON hanno questo skip.
_SOLO_WINDOWS = pytest.mark.skipif(os.name != "nt", reason="DPAPI (CryptProtectData) esiste solo su Windows")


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


def modulo_ponte(tmp_path):
    falso = FintoMt5()
    sys.modules["MetaTrader5"] = falso
    for nome in list(sys.modules):
        if nome in ("mt5_feed_server", "bridge", "server_bridge"):
            del sys.modules[nome]
    mod = importlib.import_module("bridge")
    mod.mt5 = falso
    mod.mt5_connected = False
    mod._MT5_CREDENZIALI.update({"login": None, "password": None, "server": None})
    # OGNI banco usa un file proprio in tmp_path: mai il file vero dell'installazione.
    mod._CREDENZIALI_MT5_FILE = str(tmp_path / "mt5_credenziali.bin")
    return mod, falso


@_SOLO_WINDOWS
def test_cifra_e_decifra_va_avanti_e_indietro(tmp_path):
    mod, _ = modulo_ponte(tmp_path)
    corpo = b'{"login": 1, "password": "segreta", "server": "s"}'
    cifrato = mod._dpapi_proteggi(corpo)
    assert cifrato is not None, "DPAPI deve essere disponibile su Windows"
    assert b"segreta" not in cifrato, "il file su disco non deve contenere la password in chiaro"
    assert mod._dpapi_sblocca(cifrato) == corpo


@_SOLO_WINDOWS
def test_salva_poi_carica_le_stesse_credenziali(tmp_path):
    mod, _ = modulo_ponte(tmp_path)
    mod._credenziali_mt5_salva(10013846026, "segreta", "MetaQuotes-Demo")
    assert os.path.isfile(mod._CREDENZIALI_MT5_FILE)
    with open(mod._CREDENZIALI_MT5_FILE, "rb") as f:
        contenuto = f.read()
    assert b"segreta" not in contenuto, "il file su disco deve essere cifrato, non testo in chiaro"
    lette = mod._credenziali_mt5_carica()
    assert lette == {"login": 10013846026, "password": "segreta", "server": "MetaQuotes-Demo"}


def test_senza_file_carica_torna_none(tmp_path):
    mod, _ = modulo_ponte(tmp_path)
    assert mod._credenziali_mt5_carica() is None


def test_file_corrotto_torna_none_e_non_solleva(tmp_path):
    mod, _ = modulo_ponte(tmp_path)
    with open(mod._CREDENZIALI_MT5_FILE, "wb") as f:
        f.write(b"non sono dati cifrati validi")
    assert mod._credenziali_mt5_carica() is None


@_SOLO_WINDOWS
def test_elimina_toglie_il_file(tmp_path):
    mod, _ = modulo_ponte(tmp_path)
    mod._credenziali_mt5_salva(1, "p", "s")
    assert os.path.isfile(mod._CREDENZIALI_MT5_FILE)
    mod._credenziali_mt5_elimina()
    assert not os.path.isfile(mod._CREDENZIALI_MT5_FILE)


def test_elimina_senza_file_non_solleva(tmp_path):
    mod, _ = modulo_ponte(tmp_path)
    mod._credenziali_mt5_elimina()  # nessun file: non deve sollevare


@_SOLO_WINDOWS
def test_ripristino_usa_il_file_quando_la_ram_e_vuota(tmp_path):
    """Il caso vero: il ponte riparte (RAM vuota), ma le credenziali erano salvate su disco da
    un /connect precedente — _mt5_ripristina_se_necessario() deve ritrovarle da solo."""
    mod, falso = modulo_ponte(tmp_path)
    mod._credenziali_mt5_salva(10013846026, "segreta", "MetaQuotes-Demo")
    falso.account_risposta = None  # RAM vuota, come dopo un riavvio
    assert mod._mt5_ripristina_se_necessario() is True
    assert falso.ultimo_login == (10013846026, "segreta", "MetaQuotes-Demo")
    assert mod.mt5_connected is True
    assert mod._MT5_CREDENZIALI["login"] == 10013846026, "la RAM va ripopolata, non solo usata una volta"


def test_senza_file_e_senza_ram_resta_scollegato_come_prima(tmp_path):
    mod, falso = modulo_ponte(tmp_path)
    falso.account_risposta = None
    assert mod._mt5_ripristina_se_necessario() is False
    assert mod.mt5_connected is False
    assert falso.login_chiamate == 0


@_SOLO_WINDOWS
def test_connect_riuscito_salva_su_disco(tmp_path):
    mod, falso = modulo_ponte(tmp_path)
    falso.account_risposta = types.SimpleNamespace(trade_mode=0, server="MetaQuotes-Demo")
    corpo = mod.ConnectRequest(login=10013846026, password="segreta", server="MetaQuotes-Demo")
    mod.connect(corpo)
    lette = mod._credenziali_mt5_carica()
    assert lette == {"login": 10013846026, "password": "segreta", "server": "MetaQuotes-Demo"}


def test_disconnect_manuale_cancella_anche_il_file(tmp_path, monkeypatch):
    mod, falso = modulo_ponte(tmp_path)
    mod._credenziali_mt5_salva(10013846026, "segreta", "MetaQuotes-Demo")
    mod.mt5_connected = True
    # Isola gli effetti collaterali di /disconnect non legati a questa prova (terminale, feed
    # server, custode): qui interessa solo che la copia su disco venga tolta.
    monkeypatch.setattr(mod, "_try_close_mt5_terminal", lambda: None)
    monkeypatch.setattr(mod, "_ferma_custode_mt5_feed", lambda: None)
    monkeypatch.setattr(mod, "_stop_mt5_feed_server", lambda: None)
    monkeypatch.setattr(mod, "_accesso", types.SimpleNamespace(richiesta_locale=lambda req: True))
    richiesta = types.SimpleNamespace(query_params={})
    mod.disconnect(richiesta)
    assert mod._credenziali_mt5_carica() is None, \
        "una disconnessione VOLUTA non deve lasciare un file che la annulla al prossimo riavvio"


def test_dpapi_non_decifra_dati_a_caso(tmp_path):
    """Un file palesemente non DPAPI (bytes casuali della lunghezza giusta) deve tornare None,
    non un'eccezione: e' lo stesso caso di un file copiato da un altro PC/utente."""
    mod, _ = modulo_ponte(tmp_path)
    assert mod._dpapi_sblocca(os.urandom(64)) is None
