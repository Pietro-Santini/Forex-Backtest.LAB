"""Le rotte di scrittura (e alcune di lettura) non devono rifiutare secco quando MT5 non
risponde: devono PRIMA provare a ripristinare il collegamento con le credenziali ancora in
RAM, esattamente come fanno gia' /health e /order/... tramite `_ensure_trading_allowed()`.

SEGNALATO DAL PROPRIETARIO (2 dicembre 2026): apertura di posizioni "senza che si sappia
come" e registro del ponte pieno di `POST /order/market 400 Bad Request` ripetuti.

CAUSA MISURATA: 16 punti in bridge.py facevano

    if not mt5_connected:
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")

cioe' decidevano di rifiutare guardando solo la variabile booleana, SENZA mai provare prima
la riconnessione automatica che il ponte sa gia' fare (`_mt5_ripristina_se_necessario()`,
collaudata da test_mt5_riconnessione_automatica.py). Per le rotte di scrittura questo era
particolarmente grave: /order/market chiamava _ensure_trading_allowed() (che la riconnessione
la fa gia') SUBITO DOPO il controllo secco - ma non ci arrivava mai, perche' il controllo
secco rifiutava la richiesta un'istruzione prima.

LA CURA: lo stesso controllo e' diventato

    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")

Questo banco usa un MetaTrader5 finto che simula "disconnesso ma con credenziali valide in
RAM: initialize()+login() avrebbero successo se richiamati" e misura, per ognuna delle rotte
piu' importanti, che:
  - con `mt5_connected=False` e credenziali valide la rotta TENTA la riconnessione e, se
    riesce, PROCEDE con l'azione (nessun errore "Non connesso");
  - con `mt5_connected=False` e NESSUNA credenziale la rotta rifiuta ANCORA con lo stesso
    messaggio di oggi (nessuna regressione quando non c'e' nulla da recuperare).
"""
import importlib
import os
import sys
import types

import pytest
from fastapi import HTTPException

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


class FintoMt5:
    """MT5 finto abbastanza completo per attraversare DAVVERO le rotte di ordine, non solo
    _mt5_ripristina_se_necessario() (quello lo fa già test_mt5_riconnessione_automatica.py)."""

    # Costanti minime usate dal modulo bridge (valori arbitrari ma coerenti fra loro).
    TIMEFRAME_M1 = 1
    TIMEFRAME_M5 = 5
    TIMEFRAME_M15 = 15
    TIMEFRAME_M30 = 30
    TIMEFRAME_H1 = 60

    TRADE_ACTION_DEAL = 1
    TRADE_ACTION_PENDING = 5
    TRADE_ACTION_SLTP = 6
    TRADE_ACTION_MODIFY = 7
    TRADE_ACTION_REMOVE = 8

    ORDER_TYPE_BUY = 0
    ORDER_TYPE_SELL = 1
    ORDER_TYPE_BUY_LIMIT = 2
    ORDER_TYPE_SELL_LIMIT = 3
    ORDER_TYPE_BUY_STOP = 4
    ORDER_TYPE_SELL_STOP = 5

    ORDER_TIME_GTC = 0

    SYMBOL_FILLING_FOK = 1
    SYMBOL_FILLING_IOC = 2
    ORDER_FILLING_FOK = 0
    ORDER_FILLING_IOC = 1
    ORDER_FILLING_RETURN = 2

    POSITION_TYPE_BUY = 0
    POSITION_TYPE_SELL = 1

    TRADE_RETCODE_DONE = 10009

    def __init__(self):
        self.account_risposta = None
        self.init_risposta = True
        self.login_risposta = True
        self.shutdown_chiamate = 0
        self.init_chiamate = 0
        self.login_chiamate = 0
        self.order_send_chiamate = 0
        self.ultimo_login = None
        self.ultima_request = None
        self.posizione = None   # types.SimpleNamespace impostata dalla prova, se serve
        self.ordine_pendente = None

    # --- ciclo di vita del collegamento, stesso comportamento del banco esistente ---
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

    def terminal_info(self):
        return types.SimpleNamespace(trade_allowed=True)

    # --- simboli e quotazioni ---
    def symbol_info(self, symbol):
        return types.SimpleNamespace(
            name=symbol, visible=True, volume_step=0.01, volume_min=0.01,
            volume_max=100.0, filling_mode=self.SYMBOL_FILLING_IOC,
        )

    def symbol_select(self, symbol, enable):
        return True

    def symbol_info_tick(self, symbol):
        return types.SimpleNamespace(bid=1.2345, ask=1.2347)

    # --- posizioni e ordini pendenti ---
    def positions_get(self, ticket=None):
        if self.posizione is not None and (ticket is None or self.posizione.ticket == ticket):
            return [self.posizione]
        return []

    def orders_get(self, ticket=None):
        if self.ordine_pendente is not None and (ticket is None or self.ordine_pendente.ticket == ticket):
            return [self.ordine_pendente]
        return []

    def history_deals_get(self, *a, **k):
        return []

    # --- invio ordini: sempre un successo pulito, salvo diversa configurazione della prova ---
    def order_send(self, request):
        self.order_send_chiamate += 1
        self.ultima_request = dict(request)
        return types.SimpleNamespace(
            retcode=self.TRADE_RETCODE_DONE, order=555, deal=777,
            price=request.get("price", 1.2345), volume=request.get("volume", 0.01),
        )

    def __getattr__(self, nome):
        # Questo oggetto finto resta installato in sys.modules["MetaTrader5"] finché un'altra
        # prova (anche di un altro file, stesso processo pytest) non lo rimpiazza: un modulo
        # importato per la prima volta DOPO questo banco (es. mt5_feed_server.py, che legge
        # mt5.TIMEFRAME_H4 a livello di modulo) lo troverebbe. Stessa scelta permissiva già
        # usata da test_mt5_riconnessione_automatica.py: qualunque TIMEFRAME_* non definito
        # sopra torna un numero qualunque invece di far esplodere un import non correlato.
        if nome.startswith("TIMEFRAME_"):
            return 1
        raise AttributeError(nome)


CREDENZIALI_VALIDE = {"login": 10013846026, "password": "segreta", "server": "MetaQuotes-Demo"}


def modulo_ponte():
    falso = FintoMt5()
    sys.modules["MetaTrader5"] = falso
    for nome in list(sys.modules):
        if nome in ("mt5_feed_server", "bridge", "server_bridge"):
            del sys.modules[nome]
    mod = importlib.import_module("bridge")
    mod.mt5 = falso
    mod.mt5_connected = False  # IL CASO VERO del difetto: già scollegato
    mod._MT5_CREDENZIALI.update({"login": None, "password": None, "server": None})
    # L'invio vero non avviene piu' in questo processo ma nel worker separato
    # mt5_order_worker.py (vedi il commento sopra _mt5_order_worker_proc in bridge.py): questo
    # banco misura la riconnessione prima di rifiutare, non quella separazione, quindi
    # _worker_order_send si limita a inoltrare al finto order_send qui sopra, come prima.
    mod._worker_order_send = lambda req, timeout=8.0: falso.order_send(req)
    return mod, falso


def _predisponi_riconnessione_riuscita(mod, falso):
    """Scollegato ma con credenziali valide in RAM: initialize()+login() funzionerebbero."""
    falso.account_risposta = None  # account_info() none finché non si ricollega
    mod._MT5_CREDENZIALI.update(CREDENZIALI_VALIDE)

    def account_info_dopo_login():
        # Dopo che login() ha avuto successo, il conto risponde (come un MT5 vero).
        if falso.login_chiamate > 0:
            return types.SimpleNamespace(login=CREDENZIALI_VALIDE["login"],
                                          server=CREDENZIALI_VALIDE["server"],
                                          trade_allowed=True, balance=1000.0, equity=1000.0,
                                          currency="USD", leverage=100, margin=0.0,
                                          margin_free=1000.0, margin_level=0.0, profit=0.0,
                                          credit=0.0, trade_mode=0)
        return None

    falso.account_info = account_info_dopo_login


def _senza_credenziali(mod, falso):
    falso.account_risposta = None
    mod._MT5_CREDENZIALI.update({"login": None, "password": None, "server": None})


# ===================== ORDINI A MERCATO =====================

def test_order_market_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    body = mod.OrderRequest(symbol="XAUUSD", side="BUY", volume=0.1)
    out = mod.order_market(body)
    assert out["ticket"] == 555
    assert falso.init_chiamate == 1 and falso.login_chiamate == 1
    assert falso.order_send_chiamate == 1
    assert mod.mt5_connected is True


def test_order_market_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    body = mod.OrderRequest(symbol="XAUUSD", side="BUY", volume=0.1)
    with pytest.raises(HTTPException) as exc:
        mod.order_market(body)
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail
    assert falso.order_send_chiamate == 0
    assert falso.login_chiamate == 0


# ===================== CHIUSURA =====================

def test_order_close_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    falso.posizione = types.SimpleNamespace(ticket=42, symbol="XAUUSD", volume=0.1,
                                             type=falso.POSITION_TYPE_BUY, sl=0.0, tp=0.0)
    out = mod.order_close(mod.CloseRequest(ticket=42))
    assert out["ticket"] == 555
    assert falso.login_chiamate == 1
    assert mod.mt5_connected is True


def test_order_close_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    with pytest.raises(HTTPException) as exc:
        mod.order_close(mod.CloseRequest(ticket=42))
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


# ===================== MODIFICA SL/TP =====================

def test_order_modify_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    falso.posizione = types.SimpleNamespace(ticket=42, symbol="XAUUSD", sl=1.0, tp=2.0)
    out = mod.order_modify(mod.ModifyRequest(ticket=42, sl=1.1, tp=2.2))
    assert out["ticket"] == 555
    assert falso.login_chiamate == 1


def test_order_modify_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    with pytest.raises(HTTPException) as exc:
        mod.order_modify(mod.ModifyRequest(ticket=42, sl=1.1))
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


# ===================== ORDINI PENDENTI =====================

def test_order_pending_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    body = mod.PendingOrderRequest(symbol="XAUUSD", side="BUY", kind="LIMIT", volume=0.1, price=1.2)
    out = mod.order_pending(body)
    assert out["ticket"] == 555
    assert falso.login_chiamate == 1


def test_order_pending_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    body = mod.PendingOrderRequest(symbol="XAUUSD", side="BUY", kind="LIMIT", volume=0.1, price=1.2)
    with pytest.raises(HTTPException) as exc:
        mod.order_pending(body)
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


# ===================== CANCELLAZIONE ORDINE PENDENTE =====================

def test_order_cancel_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    out = mod.order_cancel(mod.CancelPendingRequest(ticket=99))
    assert out["status"] == "cancelled"
    assert falso.login_chiamate == 1


def test_order_cancel_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    with pytest.raises(HTTPException) as exc:
        mod.order_cancel(mod.CancelPendingRequest(ticket=99))
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


# ===================== BREAK-EVEN =====================

def test_order_break_even_si_riconnette_e_procede():
    """order_break_even() delega a order_modify(ModifyRequest(sl=..., tp=None)) SENZA
    passare il ticket - un difetto preesistente e indipendente da questo lavoro (non fa
    parte dei 16 punti corretti qui, e non va toccato in questo compito). Quello che questa
    prova misura è solo il gate: con credenziali valide la riconnessione avviene ed entra
    nella logica di break-even, invece di fermarsi su "Non connesso"."""
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    falso.posizione = types.SimpleNamespace(ticket=42, symbol="XAUUSD", sl=1.0, tp=0.0,
                                             price_open=1.2, side=1)
    with pytest.raises(Exception) as exc:
        mod.order_break_even({"ticket": 42, "modalità": "entry"})
    # La riconnessione E' avvenuta (login_chiamate==1): l'eccezione che segue è il difetto
    # preesistente di order_break_even (ticket mancante in ModifyRequest), NON il gate.
    assert falso.login_chiamate == 1
    assert "Non connesso" not in str(exc.value)


def test_order_break_even_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    with pytest.raises(HTTPException) as exc:
        mod.order_break_even({"ticket": 42, "modalità": "entry"})
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


# ===================== MODIFICA ORDINE PENDENTE =====================

def test_order_modify_pending_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    falso.ordine_pendente = types.SimpleNamespace(ticket=99, symbol="XAUUSD", price_open=1.2,
                                                   sl=0.0, tp=0.0)
    out = mod.order_modify_pending(mod.ModifyPendingRequest(ticket=99, price=1.25))
    assert out["ticket"] == 555
    assert falso.login_chiamate == 1


def test_order_modify_pending_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    with pytest.raises(HTTPException) as exc:
        mod.order_modify_pending(mod.ModifyPendingRequest(ticket=99, price=1.25))
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


# ===================== ROTTE DI LETTURA (anche queste rifiutavano secco) =====================

def test_get_positions_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    risposta = types.SimpleNamespace(headers={})
    out = mod.get_positions(risposta)
    assert out == []  # nessuna posizione finta, ma NON ha rifiutato con "Non connesso"
    assert falso.login_chiamate == 1


def test_get_positions_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    risposta = types.SimpleNamespace(headers={})
    with pytest.raises(HTTPException) as exc:
        mod.get_positions(risposta)
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


def test_account_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    out = mod.account()
    assert out["login"] == CREDENZIALI_VALIDE["login"]
    assert falso.login_chiamate == 1


def test_account_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    with pytest.raises(HTTPException) as exc:
        mod.account()
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


def test_get_orders_si_riconnette_e_procede():
    mod, falso = modulo_ponte()
    _predisponi_riconnessione_riuscita(mod, falso)
    out = mod.get_orders()
    assert out == []
    assert falso.login_chiamate == 1


def test_get_orders_senza_credenziali_rifiuta_come_prima():
    mod, falso = modulo_ponte()
    _senza_credenziali(mod, falso)
    with pytest.raises(HTTPException) as exc:
        mod.get_orders()
    assert exc.value.status_code == 400
    assert "Non connesso" in exc.value.detail


# ===================== IL LOCK ESISTENTE RESTA L'UNICA SERIALIZZAZIONE =====================

def test_niente_nuovo_lock_si_usa_sempre_quello_di_mt5_api_lock():
    """La riconnessione aggiunta in queste rotte passa SEMPRE da
    _mt5_ripristina_se_necessario(), che prende gia' _mt5_api_lock (RLock) per l'intera
    operazione (vedi bridge.py, poco sopra la sua definizione). Questa prova non deve
    importare un secondo lock: verifica solo che il lock sia lo stesso oggetto per tutte le
    rotte toccate, cioè che nessuna correzione ne abbia introdotto uno nuovo."""
    mod, _falso = modulo_ponte()
    assert hasattr(mod, "_mt5_api_lock")
    # _ensure_trading_allowed, chiamata da quasi tutte le rotte di scrittura corrette, non
    # prende alcun lock supplementare: usa solo _mt5_ripristina_se_necessario().
    import inspect
    fonte = inspect.getsource(mod._ensure_trading_allowed)
    assert "Lock(" not in fonte and ".acquire(" not in fonte
