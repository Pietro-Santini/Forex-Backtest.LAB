# -*- coding: utf-8 -*-
"""_imposta_event_loop_policy_windows() — cura per i crolli del ponte con WinError 64.

MISURATO (2 dicembre 2026): 40 occorrenze in ForexBacktestLAB.log di "Accept failed on
a socket" sulla porta 8000 (OSError WinError 64, IocpProactor.accept). E' un difetto di
asyncio su Windows col ProactorEventLoop quando un adattatore di rete virtuale (Tailscale)
va su e giu': il SelectorEventLoop non ne e' affetto. La funzione va chiamata PRIMA di
uvicorn.run() in bridge.py.

Il collaudo di GitHub gira su ubuntu-24.04: l'API 'asyncio.WindowsSelectorEventLoopPolicy'
esiste solo su Windows, quindi il ramo che la usa davvero si prova solo se sys.platform e'
davvero 'win32' — altrove si testa solo che il ramo 'non sono Windows' non la tocchi.
"""
import asyncio
import os
import sys
import types

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))

# MetaTrader5 e' solo per Windows e non c'e' su GitHub (Ubuntu). bridge.py lo importa a
# livello di modulo: si sostituisce con un modulo finto, come fa test_login_html_servito.py -
# ma SOLO se il modulo vero non si importa, altrimenti si rompono gli altri test del ponte
# che girano nello stesso processo pytest e usano le costanti vere di mt5 (es. TIMEFRAME_M5).
#
# MISURATO (3 dicembre 2026 notte): un modulo VUOTO (`types.ModuleType("MetaTrader5")`, senza
# __getattr__ di riserva) qui rompeva test_scarto_broker_calendario.py e test_scarto_ricordato.py,
# collezionati DOPO questo file in ordine alfabetico nello stesso processo pytest: quei file
# trovano "MetaTrader5" gia' in sys.modules e si limitano a rattoppare qualche costante (es. solo
# TIMEFRAME_M1), non tutte quelle che mt5_feed_server.py usa a livello di modulo (TIMEFRAME_M5 e
# le altre). Un __getattr__ che risponde a qualunque TIMEFRAME_* evita di dover elencarle tutte,
# qui e in ogni altro file che le riusa.
class _ModuloMt5Vuoto(types.ModuleType):
    def __getattr__(self, nome):
        if nome.startswith("TIMEFRAME_") or nome.startswith("COPY_TICKS_") or nome.isupper():
            return 0
        raise AttributeError(nome)

try:
    import MetaTrader5  # noqa: F401
except ImportError:
    sys.modules["MetaTrader5"] = _ModuloMt5Vuoto("MetaTrader5")

import bridge


def test_non_windows_nessun_effetto():
    policy_prima = asyncio.get_event_loop_policy()
    assert bridge._imposta_event_loop_policy_windows(piattaforma="linux") is False
    assert asyncio.get_event_loop_policy() is policy_prima


@pytest.mark.skipif(sys.platform != "win32", reason="l'API esiste solo su Windows")
def test_su_windows_imposta_selector_event_loop():
    policy_prima = asyncio.get_event_loop_policy()
    try:
        assert bridge._imposta_event_loop_policy_windows() is True
        assert isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsSelectorEventLoopPolicy)
    finally:
        asyncio.set_event_loop_policy(policy_prima)  # non sporcare gli altri test nello stesso giro
