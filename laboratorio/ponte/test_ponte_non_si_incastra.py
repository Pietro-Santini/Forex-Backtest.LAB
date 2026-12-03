"""Una chiamata MT5 appesa non deve mai rendere muti il ponte, il feed o il worker.

MISURATO DAL VIVO (3 dicembre 2026, 13:40, versione 2.2.175 installata): il launcher restava su
"Sto avviando Forex Backtest LAB", il login su "connessione bridge MT5 in corso", e /health del
ponte non rispondeva nemmeno, con decine di connessioni CLOSE_WAIT sulla porta 8000. Il terminale
MT5 era sano: una sonda Python a parte otteneva conto, posizioni e prezzi in 0.0 s, ma il PRIMO
initialize() dopo l'avvio del terminale aveva impiegato 33 s.

LA CAUSA: FastAPI esegue le rotte `def` in un gruppo fisso di thread. Ogni chiamata mt5.* aspettava
il lock MT5 senza limite; con una sola chiamata appesa, il polling dell'app riempiva tutti i thread
in coda sul lock e per /health non restava nessun thread. Il custode leggeva "non risponde" e
riavviava tutto ogni due minuti, aggiungendo altri initialize() in coda.

QUESTO BANCO SORVEGLIA LE DUE CURE:
  1. l'attesa del lock ha un tetto: oltre, la chiamata rinuncia PRIMA di toccare il terminale;
  2. /health (ponte, feed, worker) risponde sempre entro pochi secondi, anche con MT5 incastrato.
"""
import asyncio
import os
import sys
import threading
import time
import types

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))
sys.path.insert(0, QUI)

from test_health_non_bloccante import modulo_ponte  # noqa: E402


def _tieni_lock(lock, quanto_s):
    """Simula una chiamata MT5 appesa in un altro thread: prende il lock e lo tiene."""
    preso = threading.Event()

    def _corpo():
        with lock:
            preso.set()
            time.sleep(quanto_s)

    t = threading.Thread(target=_corpo, daemon=True)
    t.start()
    assert preso.wait(2), "il thread finto non ha preso il lock"
    return t


# ----------------------------------------------------------------------------- PONTE (bridge.py)

def test_ponte_rinuncia_entro_il_tetto_e_non_tocca_il_terminale(monkeypatch):
    mod, falso = modulo_ponte()
    chiamate = []
    falso.positions_get = lambda *a, **k: chiamate.append(1) or ()
    proxy = mod._Mt5LockingProxy(falso)
    monkeypatch.setattr(mod, "_MT5_LOCK_ATTESA_MAX_S", 0.3)

    _tieni_lock(mod._mt5_api_lock, 2.0)
    inizio = time.time()
    with pytest.raises(mod.Mt5Occupato):
        proxy.positions_get()
    durata = time.time() - inizio

    assert durata < 1.0, f"ha aspettato {durata:.2f}s: il tetto non funziona"
    assert chiamate == [], "con il lock occupato la chiamata NON deve arrivare al terminale"


def test_ponte_stesso_thread_rientra_senza_aspettare(monkeypatch):
    """Il ripristino tiene il lock e chiama mt5.* da dentro: non deve mai scattare il tetto."""
    mod, falso = modulo_ponte()
    proxy = mod._Mt5LockingProxy(falso)
    monkeypatch.setattr(mod, "_MT5_LOCK_ATTESA_MAX_S", 0.1)
    with mod._mt5_api_lock:
        assert proxy.initialize() is True


def test_ponte_lock_libero_dopo_ogni_chiamata_anche_se_fallisce():
    mod, falso = modulo_ponte()

    def _esplode(*a, **k):
        raise ValueError("finto")

    falso.history_deals_get = _esplode
    proxy = mod._Mt5LockingProxy(falso)
    with pytest.raises(ValueError):
        proxy.history_deals_get()
    assert mod._mt5_api_lock.acquire(timeout=0.5), "il lock e' rimasto preso dopo un'eccezione"
    mod._mt5_api_lock.release()


def test_ponte_health_risponde_anche_con_mt5_incastrato(monkeypatch):
    mod, _ = modulo_ponte()
    monkeypatch.setattr(mod, "_HEALTH_TETTO_S", 0.5)
    monkeypatch.setattr(mod, "health", lambda: time.sleep(3) or {"status": "ok"})

    inizio = time.time()
    out = asyncio.run(mod.health_http())
    durata = time.time() - inizio

    assert durata < 1.5, f"/health ha impiegato {durata:.2f}s"
    assert out["status"] == "ok", "il processo e' vivo: il custode non deve leggerlo come morto"
    assert out["mt5_occupato"] is True


def test_ponte_health_http_e_async_cioe_non_usa_i_thread_delle_rotte():
    mod, _ = modulo_ponte()
    assert asyncio.iscoroutinefunction(mod.health_http)
    rotte = [r for r in mod.app.routes if getattr(r, "path", None) == "/health"]
    assert len(rotte) == 1 and rotte[0].endpoint is mod.health_http


def test_ponte_connect_con_mt5_occupato_non_chiude_il_collegamento(monkeypatch):
    """Se un ripristino sta gia' collegando, /connect risponde 503 e NON fa shutdown()."""
    mod, falso = modulo_ponte()
    chiusure = []
    falso.shutdown = lambda: chiusure.append(1)
    monkeypatch.setattr(mod, "mt5", mod._Mt5LockingProxy(falso))
    monkeypatch.setattr(mod, "_MT5_LOCK_ATTESA_MAX_S", 0.2)
    _tieni_lock(mod._mt5_api_lock, 1.5)

    corpo = types.SimpleNamespace(login=1, password="p", server="s")
    with pytest.raises(mod.HTTPException) as err:
        mod.connect(corpo)
    assert err.value.status_code == 503
    assert chiusure == []


# ----------------------------------------------------------------------- FEED (mt5_feed_server.py)

def _feed():
    from test_mercato_aperto import _feed as importa
    return importa()


def test_feed_rinuncia_entro_il_tetto(monkeypatch):
    feed = _feed()
    monkeypatch.setattr(feed, "_MT5_LOCK_ATTESA_MAX_S", 0.3)
    chiamate = []
    _tieni_lock(feed._mt5_lock, 2.0)

    inizio = time.time()
    with pytest.raises(feed.HTTPException) as err:
        feed._mt5_call(lambda: chiamate.append(1))
    assert err.value.status_code == 503
    assert time.time() - inizio < 1.0
    assert chiamate == []


def test_feed_health_risponde_anche_con_mt5_incastrato(monkeypatch):
    feed = _feed()
    monkeypatch.setattr(feed, "_HEALTH_TETTO_S", 0.5)
    monkeypatch.setattr(feed, "health", lambda: time.sleep(3) or {"ok": True})
    inizio = time.time()
    out = asyncio.run(feed.health_http())
    assert time.time() - inizio < 1.5
    assert out["occupato"] is True


# --------------------------------------------------------------------- WORKER (mt5_order_worker.py)

def test_worker_health_risponde_prima_del_tetto_del_ponte(monkeypatch):
    from test_worker_ordini_separato import _worker_app
    worker = _worker_app()
    # Il ponte interroga /health del worker con 3 s di timeout: il tetto deve stare sotto.
    assert worker._HEALTH_TETTO_S < 3
    monkeypatch.setattr(worker, "_HEALTH_TETTO_S", 0.5)
    monkeypatch.setattr(worker, "health", lambda: time.sleep(3) or {"ok": True})
    inizio = time.time()
    out = asyncio.run(worker.health_http())
    assert time.time() - inizio < 1.5
    assert out["ok"] is False
