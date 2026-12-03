"""POST /order/close/batch: chiude N posizioni in una sola chiamata HTTP.

RICHIESTO dal proprietario (1 dicembre 2026, notte): «quando ci sono molte operazioni in
sell su XAUUSD e vuoi chiuderle prima del target, puoi farlo con un'operazione a blocco,
ti semplifica la chiusura di più posizioni insieme». A differenza di /order/market/batch
(che si ferma al primo rifiuto, perché le tp successive dipendono dalla prima), qui ogni
ticket è una posizione già aperta e indipendente: un rifiuto su uno non deve impedire di
chiudere gli altri.

Il banco misura il comportamento con un MetaTrader5 finto: nessun ordine vero, nessuna rete.
"""
import importlib
import os
import sys
import types

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(RADICE, "installer_build", "build")
sys.path.insert(0, BUILD)


class FintoMt5:
    def __init__(self):
        self.posizioni = {}  # ticket -> SimpleNamespace(symbol, type, volume)
        self.esiti = {}      # ticket -> retcode (default 10009)
        self.chiamate_order_send = []
        self.POSITION_TYPE_BUY = 0
        self.POSITION_TYPE_SELL = 1
        self.ORDER_TYPE_BUY = 0
        self.ORDER_TYPE_SELL = 1
        self.TRADE_ACTION_DEAL = 1
        self.ORDER_TIME_GTC = 1
        self.TRADE_RETCODE_DONE = 10009
        self.ORDER_FILLING_FOK = 1
        self.ORDER_FILLING_IOC = 2
        self.ORDER_FILLING_RETURN = 3

    def initialize(self, *a, **k):
        return True

    def shutdown(self):
        pass

    def terminal_info(self):
        return types.SimpleNamespace(trade_allowed=True)

    def account_info(self):
        return types.SimpleNamespace(balance=10000.0, equity=10000.0, login=1,
                                     server="MetaQuotes-Demo", trade_mode=0, trade_allowed=True)

    def last_error(self):
        return (0, "finto: nessun errore")

    def symbol_info(self, sym):
        return types.SimpleNamespace(name=sym, volume_min=0.01, volume_max=100.0,
                                     volume_step=0.01, digits=2, point=0.01,
                                     trade_contract_size=100, visible=True,
                                     filling_mode=self.ORDER_FILLING_FOK)

    def symbol_select(self, sym, visibile):
        return True

    def symbol_info_tick(self, sym):
        return types.SimpleNamespace(bid=2050.0, ask=2050.2)

    def positions_get(self, ticket=None):
        if ticket is None:
            return tuple(self.posizioni.values())
        pos = self.posizioni.get(ticket)
        return (pos,) if pos is not None else ()

    def order_send(self, request):
        ticket = request.get("position")
        retcode = self.esiti.get(ticket, 10009)
        self.chiamate_order_send.append(dict(request))
        return types.SimpleNamespace(retcode=retcode, order=ticket, deal=90000 + (ticket or 0),
                                     price=request.get("price"), volume=request.get("volume"))


def _posizione(ticket, symbol="XAUUSD", tipo=0, volume=0.1):
    return types.SimpleNamespace(ticket=ticket, symbol=symbol, type=tipo, volume=volume)


@pytest.fixture
def ponte(monkeypatch):
    finto = FintoMt5()
    monkeypatch.setitem(sys.modules, "MetaTrader5", finto)
    for nome in list(sys.modules):
        if nome == "bridge":
            del sys.modules[nome]
    import accesso_condiviso
    monkeypatch.setattr(accesso_condiviso, "motivo_rifiuto", lambda request: None)
    mod = importlib.import_module("bridge")
    mod.mt5 = finto
    mod.mt5_connected = True
    # L'invio vero non avviene piu' in questo processo ma nel worker separato
    # mt5_order_worker.py (vedi il commento sopra _mt5_order_worker_proc in bridge.py): questo
    # banco misura la chiusura a blocco, non quella separazione, quindi _worker_order_send si
    # limita a inoltrare al finto order_send qui sopra, esattamente come prima.
    monkeypatch.setattr(mod, "_worker_order_send", lambda req, timeout=8.0: finto.order_send(req))
    return mod, finto


def _client(mod):
    from fastapi.testclient import TestClient
    return TestClient(mod.app)


def test_chiude_piu_posizioni_in_una_sola_chiamata(ponte):
    mod, finto = ponte
    finto.posizioni[111] = _posizione(111, "XAUUSD", mod.mt5.POSITION_TYPE_SELL, 0.1)
    finto.posizioni[222] = _posizione(222, "XAUUSD", mod.mt5.POSITION_TYPE_SELL, 0.2)
    finto.posizioni[333] = _posizione(333, "XAUUSD", mod.mt5.POSITION_TYPE_SELL, 0.3)

    r = _client(mod).post("/order/close/batch", json={"tickets": [111, 222, 333],
                                                       "motivo": "struttura invalidata"})

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["chiusi"] == 3 and dato["falliti"] == 0
    assert {x["ticket"] for x in dato["risultati"]} == {111, 222, 333}
    assert all(x["ok"] for x in dato["risultati"])
    assert len(finto.chiamate_order_send) == 3


def test_un_rifiuto_non_ferma_gli_altri(ponte):
    """Diverso dall'apertura a blocco: qui ogni ticket e' indipendente."""
    mod, finto = ponte
    finto.posizioni[111] = _posizione(111, "XAUUSD", mod.mt5.POSITION_TYPE_SELL, 0.1)
    finto.posizioni[222] = _posizione(222, "XAUUSD", mod.mt5.POSITION_TYPE_SELL, 0.2)
    finto.esiti[111] = 10013  # richiesta non valida: rifiutato

    r = _client(mod).post("/order/close/batch", json={"tickets": [111, 222]})

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["chiusi"] == 1 and dato["falliti"] == 1
    per_ticket = {x["ticket"]: x for x in dato["risultati"]}
    assert per_ticket[111]["ok"] is False
    assert "10013" in per_ticket[111]["errore"]
    assert per_ticket[222]["ok"] is True


def test_ticket_gia_chiuso_viene_segnalato_non_inventato(ponte):
    mod, finto = ponte
    finto.posizioni[111] = _posizione(111)
    # 222 non esiste: gia' chiusa nel frattempo da un altro giro.

    r = _client(mod).post("/order/close/batch", json={"tickets": [111, 222]})

    assert r.status_code == 200, r.text
    dato = r.json()
    per_ticket = {x["ticket"]: x for x in dato["risultati"]}
    assert per_ticket[111]["ok"] is True
    assert per_ticket[222]["ok"] is False
    assert "non trovata" in per_ticket[222]["errore"]


def test_tickets_vuoto_o_assente_e_errore_400(ponte):
    mod, _finto = ponte
    r1 = _client(mod).post("/order/close/batch", json={"tickets": []})
    r2 = _client(mod).post("/order/close/batch", json={})
    assert r1.status_code == 400
    assert r2.status_code == 400


def test_senza_mt5_connesso_rifiuta_senza_toccare_niente(ponte):
    mod, finto = ponte
    mod.mt5_connected = False
    finto.posizioni[111] = _posizione(111)

    r = _client(mod).post("/order/close/batch", json={"tickets": [111]})

    assert r.status_code == 400
    assert finto.chiamate_order_send == []


def test_motivo_passato_viene_registrato_per_ogni_ticket(ponte):
    mod, finto = ponte
    finto.posizioni[111] = _posizione(111)
    finto.posizioni[222] = _posizione(222)

    _client(mod).post("/order/close/batch",
                      json={"tickets": [111, 222], "motivo": "cambio sessione: profitto vicino al target"})

    assert mod.ponte_etichetta_chiusura(111, "EA") == "cambio sessione: profitto vicino al target"
    assert mod.ponte_etichetta_chiusura(222, "EA") == "cambio sessione: profitto vicino al target"
