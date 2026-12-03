# -*- coding: utf-8 -*-
"""IL CANALE ORDINI ROTTO SI RIPARA SOLO CON UN PROCESSO NUOVO (3 dicembre 2026, notte).

MISURATO dal vivo quella notte, su MT5 demo reale, con tre connessioni diverse allo stesso
terminale gia' loggato:
  - connessione fresca (un python -c isolato, mai usato per nient'altro): order_send esegue
    SEMPRE, retcode 10009, apertura e chiusura comprese;
  - stessa connessione, dentro bridge.py (processo vivo da ore): order_send torna None,
    "Unnamed arguments not allowed", SENZA che account_info()/positions_get() se ne accorgano;
  - bridge.py dopo essersi "riconnesso" da solo (mt5.shutdown()+initialize()+login() nello
    STESSO processo): l'ordine seguente fallisce IDENTICO. Il canale ordini non si ripara
    dall'interno di un processo che l'ha gia' rotto.

Cura: l'invio vero non avviene piu' dentro bridge.py, ma in un processo separato e usa-e-getta
(mt5_order_worker.py, porta 8002) che bridge.py uccide e fa ripartire quando il canale si rompe
- vedi il commento sopra _mt5_order_worker_proc in bridge.py. Questi test misurano il
COMPORTAMENTO di quel collegamento (_worker_order_send/_worker_canale_ordini_vivo), non la
presenza di una stringa nel codice: cosa torna a chi chiama, e se il worker viene davvero
riavviato quando l'esito e' ignoto o il worker non risponde affatto.
"""
import json
import os
import sys
import types

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


def _bridge():
    if "MetaTrader5" not in sys.modules:
        sys.modules["MetaTrader5"] = types.SimpleNamespace(
            initialize=lambda *a, **k: False, shutdown=lambda: None,
            terminal_info=lambda: None, account_info=lambda: None, last_error=lambda: (0, ""),
            order_send=lambda req: None,
            ORDER_FILLING_IOC=1, ORDER_FILLING_FOK=0, ORDER_FILLING_RETURN=2,
            TRADE_RETCODE_DONE=10009)
    if "pywinauto" not in sys.modules:
        sys.modules["pywinauto"] = types.ModuleType("pywinauto")
    import bridge
    return bridge


import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _worker_gia_pronto(monkeypatch):
    """Dal 3 dicembre 2026 _worker_order_send chiede prima /pronto al worker (vedi il test in
    fondo a questo file). Questi test parlano di cosa succede DOPO: il worker e' gia' pronto."""
    monkeypatch.setattr(_bridge(), "_worker_pronto", lambda timeout=2.0: True)


class _RispostaFinta:
    """Sta al posto dell'oggetto che urllib.request.urlopen() restituisce: basta .read()."""
    def __init__(self, corpo: dict):
        self._bytes = json.dumps(corpo).encode("utf-8")

    def read(self):
        return self._bytes

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


# ---------------------------------------------------------------------------------------------
# 1. UN ESITO VERO ARRIVA INTATTO A CHI CHIAMA
# ---------------------------------------------------------------------------------------------
def test_worker_order_send_passa_lesito_vero(monkeypatch):
    bridge = _bridge()
    riavvii = []
    monkeypatch.setattr(bridge, "_riavvia_mt5_order_worker", lambda: riavvii.append(1))
    monkeypatch.setattr(bridge.urllib.request, "urlopen",
        lambda req, timeout=None: _RispostaFinta(
            {"esito": {"retcode": 10009, "order": 111, "deal": 222, "price": 1.2345, "volume": 0.1}}))

    r = bridge._worker_order_send({"symbol": "XAUUSD", "volume": 0.1})

    assert r is not None
    assert r.retcode == 10009 and r.order == 111 and r.deal == 222
    assert not riavvii, "un esito riuscito non deve far riavviare nulla"


# ---------------------------------------------------------------------------------------------
# 2. ESITO IGNOTO RIPORTATO DAL WORKER: None a chi chiama, E il worker si riavvia
# ---------------------------------------------------------------------------------------------
def test_worker_order_send_su_esito_ignoto_riavvia_il_worker(monkeypatch):
    bridge = _bridge()
    riavvii = []
    monkeypatch.setattr(bridge, "_riavvia_mt5_order_worker", lambda: riavvii.append(1))
    monkeypatch.setattr(bridge.urllib.request, "urlopen",
        lambda req, timeout=None: _RispostaFinta({"esito": None, "last_error": ["finto"]}))

    r = bridge._worker_order_send({"symbol": "XAUUSD", "volume": 0.1})

    assert r is None, "esito ignoto: mai inventare un risultato"
    assert len(riavvii) == 1, (
        "il worker va riavviato SUBITO, cosi' il prossimo tentativo trova un processo pulito")


# ---------------------------------------------------------------------------------------------
# 3. IL WORKER NON RISPONDE AFFATTO (irraggiungibile/timeout): STESSO TRATTAMENTO
# ---------------------------------------------------------------------------------------------
def test_worker_order_send_su_worker_irraggiungibile_riavvia_e_torna_none(monkeypatch):
    bridge = _bridge()
    riavvii = []
    monkeypatch.setattr(bridge, "_riavvia_mt5_order_worker", lambda: riavvii.append(1))

    def _urlopen_rotto(req, timeout=None):
        raise OSError("connessione rifiutata")
    monkeypatch.setattr(bridge.urllib.request, "urlopen", _urlopen_rotto)

    r = bridge._worker_order_send({"symbol": "XAUUSD", "volume": 0.1})

    assert r is None
    assert len(riavvii) == 1, (
        "un worker irraggiungibile e' esattamente il caso che questa separazione deve curare")


# ---------------------------------------------------------------------------------------------
# 4. NESSUN RITENTATIVO QUI: una sola chiamata a urlopen per ogni _worker_order_send
# ---------------------------------------------------------------------------------------------
def test_worker_order_send_non_ritenta_mai_da_solo(monkeypatch):
    """La regola "esito ignoto non si ripete mai" resta di chi chiama (_send_trying_fillings/
    _send_and_check): questa funzione deve fare UN SOLO tentativo verso il worker, mai inventarsi
    un retry proprio - altrimenti un ordine potrebbe essere mandato due volte senza che
    _send_trying_fillings se ne accorga."""
    bridge = _bridge()
    monkeypatch.setattr(bridge, "_riavvia_mt5_order_worker", lambda: None)
    chiamate = []

    def _urlopen_conta(req, timeout=None):
        chiamate.append(1)
        return _RispostaFinta({"esito": None})
    monkeypatch.setattr(bridge.urllib.request, "urlopen", _urlopen_conta)

    bridge._worker_order_send({"symbol": "XAUUSD", "volume": 0.1})

    assert len(chiamate) == 1


# ---------------------------------------------------------------------------------------------
# 5. _worker_canale_ordini_vivo RISPECCHIA FEDELMENTE /health DEL WORKER
# ---------------------------------------------------------------------------------------------
def test_worker_canale_ordini_vivo_legge_il_campo_ok(monkeypatch):
    bridge = _bridge()
    monkeypatch.setattr(bridge.urllib.request, "urlopen",
        lambda req, timeout=None: _RispostaFinta({"ok": True}))
    assert bridge._worker_canale_ordini_vivo() is True

    monkeypatch.setattr(bridge.urllib.request, "urlopen",
        lambda req, timeout=None: _RispostaFinta({"ok": False, "motivo": "finto"}))
    assert bridge._worker_canale_ordini_vivo() is False


def test_worker_canale_ordini_vivo_falso_se_worker_irraggiungibile(monkeypatch):
    bridge = _bridge()

    def _urlopen_rotto(req, timeout=None):
        raise OSError("connessione rifiutata")
    monkeypatch.setattr(bridge.urllib.request, "urlopen", _urlopen_rotto)

    assert bridge._worker_canale_ordini_vivo() is False


# ---------------------------------------------------------------------------------------------
# 6. _canale_trading_ancora_rotto CHIEDE AL WORKER, NON PIU' A SE STESSO
#
# MISURATO: con l'invio ordini spostato nel worker, un order_check() fatto nel processo di
# bridge.py non direbbe piu' niente sul canale che conta davvero (bridge.py non manda piu'
# ordini). La conferma deve passare da _worker_canale_ordini_vivo().
# ---------------------------------------------------------------------------------------------
def test_canale_trading_ancora_rotto_usa_il_worker(monkeypatch):
    bridge = _bridge()
    monkeypatch.setattr(bridge, "_worker_canale_ordini_vivo", lambda: True)
    assert bridge._canale_trading_ancora_rotto() is False, (
        "worker vivo = canale non rotto")

    monkeypatch.setattr(bridge, "_worker_canale_ordini_vivo", lambda: False)
    assert bridge._canale_trading_ancora_rotto() is True, (
        "worker morto/non risponde = canale ancora rotto")


# ---------------------------------------------------------------------------------------------
# 7. IL WORKER (mt5_order_worker.py) E' FEDELE: UN SOLO TENTATIVO, ESITO VERO O NULL
# ---------------------------------------------------------------------------------------------
def _worker_app():
    if "MetaTrader5" not in sys.modules or not hasattr(sys.modules["MetaTrader5"], "ORDER_TYPE_BUY"):
        sys.modules["MetaTrader5"] = types.SimpleNamespace(
            initialize=lambda *a, **k: True, account_info=lambda: object(),
            symbol_info_tick=lambda s: types.SimpleNamespace(ask=1.0, bid=1.0),
            order_check=lambda r: object(), order_send=lambda r: None, last_error=lambda: (1, "finto"),
            TRADE_ACTION_DEAL=1, ORDER_TYPE_BUY=0, ORDER_TIME_GTC=0, ORDER_FILLING_IOC=1)
    sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))
    import mt5_order_worker
    return mt5_order_worker


def test_mt5_order_worker_order_send_riporta_lesito_vero(monkeypatch):
    from fastapi.testclient import TestClient
    worker = _worker_app()
    monkeypatch.setattr(worker, "_assicura_connesso", lambda: True)
    monkeypatch.setattr(worker.mt5, "order_send",
        lambda req: types.SimpleNamespace(retcode=10009, order=1, deal=2, volume=0.1,
                                           price=1.0, bid=1.0, ask=1.0, comment="ok",
                                           request_id=1, retcode_external=0))
    client = TestClient(worker.app)

    r = client.post("/order/send", json={"request": {"symbol": "XAUUSD"}})

    assert r.status_code == 200
    corpo = r.json()
    assert corpo["esito"]["retcode"] == 10009
    assert corpo["esito"]["order"] == 1


def test_mt5_order_worker_order_send_su_esito_ignoto_risponde_null_non_eccezione(monkeypatch):
    from fastapi.testclient import TestClient
    worker = _worker_app()
    monkeypatch.setattr(worker, "_assicura_connesso", lambda: True)
    monkeypatch.setattr(worker.mt5, "order_send", lambda req: None)
    monkeypatch.setattr(worker.mt5, "last_error", lambda: (-2, "Unnamed arguments not allowed"))
    client = TestClient(worker.app)

    r = client.post("/order/send", json={"request": {"symbol": "XAUUSD"}})

    assert r.status_code == 200, "la distinzione sta nel corpo, non nel codice HTTP"
    corpo = r.json()
    assert corpo["esito"] is None
    assert "Unnamed arguments not allowed" in str(corpo["last_error"])


def test_mt5_order_worker_order_send_senza_terminale_non_esegue_nulla(monkeypatch):
    from fastapi.testclient import TestClient
    worker = _worker_app()
    monkeypatch.setattr(worker, "_assicura_connesso", lambda: False)
    chiamate = []
    monkeypatch.setattr(worker.mt5, "order_send", lambda req: chiamate.append(1))
    client = TestClient(worker.app)

    r = client.post("/order/send", json={"request": {"symbol": "XAUUSD"}})

    assert r.json()["esito"] is None
    assert not chiamate, "senza terminale agganciato non si deve nemmeno provare order_send"


# ---------------------------------------------------------------------------------------------
# WORKER ANCORA NEL SUO PRIMO COLLEGAMENTO (3 dicembre 2026, MISURATO: il primo initialize() di
# un processo dura 33-97 s e lo congela tutto). Prima un ordine arrivato in quel minuto andava in
# timeout, diventava "esito ignoto" e RIAVVIAVA il worker, rimandandolo a ricollegarsi da capo:
# il worker non diventava mai pronto. Ora: nessun invio, nessun riavvio, errore chiaro.
# ---------------------------------------------------------------------------------------------
def test_worker_non_pronto_nessun_invio_e_nessun_riavvio(monkeypatch):
    bridge = _bridge()
    monkeypatch.setattr(bridge, "_worker_pronto", lambda timeout=2.0: False)
    riavvii, inviati = [], []
    monkeypatch.setattr(bridge, "_riavvia_mt5_order_worker", lambda: riavvii.append(1))
    monkeypatch.setattr(bridge.urllib.request, "urlopen",
                        lambda req, timeout=None: inviati.append(req))
    with pytest.raises(bridge.Mt5Occupato):
        bridge._worker_order_send({"symbol": "XAUUSD", "volume": 0.1})
    assert inviati == [], "con il worker non pronto l'ordine non deve partire"
    assert riavvii == [], "un worker che si sta collegando non va riavviato"


def test_worker_pronto_legge_la_rotta_pronto(monkeypatch):
    bridge = _bridge()
    monkeypatch.undo()  # togliere la finta della fixture: qui si prova la funzione vera
    viste = []

    def _apri(req, timeout=None):
        viste.append(req if isinstance(req, str) else req.full_url)
        return _RispostaFinta({"pronto": True})

    monkeypatch.setattr(bridge.urllib.request, "urlopen", _apri)
    assert bridge._worker_pronto() is True
    assert viste and viste[0].endswith("/pronto")

    def _muto(req, timeout=None):
        raise TimeoutError("congelato nel primo initialize")

    monkeypatch.setattr(bridge.urllib.request, "urlopen", _muto)
    assert bridge._worker_pronto() is False
