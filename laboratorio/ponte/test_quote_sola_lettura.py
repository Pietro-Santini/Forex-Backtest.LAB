# -*- coding: utf-8 -*-
"""GET /quote: bid/ask di QUALSIASI simbolo, senza bisogno di una posizione aperta su di esso.

SEGNALATO dal proprietario (2 dicembre 2026): corretto a riprova "impossibile, i dati li
trasmettono correttamente" sulla frase "nessun tick MT5 per l'asset" che appariva per XAGUSD/
US500/USDJPY nella riprezzatura. Misurato nel codice: la sola fonte usata era GET /positions
(symbol_info_tick per ogni posizione APERTA) — un asset senza posizioni non ha mai avuto un modo
di farsi dare un prezzo vivo, a prescindere dal mercato essere aperto o chiuso. /quote chiude il
buco leggendo mt5.symbol_info_tick(symbol) direttamente, come fa già /order/market per aprire un
ordine vero.
"""
import os
import sys
import types

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


def _bridge(tick=None, info=None):
    sys.modules["MetaTrader5"] = types.SimpleNamespace(
        initialize=lambda *a, **k: False, shutdown=lambda: None,
        terminal_info=lambda: None, account_info=lambda: None, last_error=lambda: (0, ""),
        ORDER_TYPE_BUY=0, ORDER_TYPE_SELL=1, POSITION_TYPE_BUY=0, POSITION_TYPE_SELL=1,
        symbol_info=lambda s: info, symbol_info_tick=lambda s: tick,
        symbol_select=lambda s, v: True)
    if "pywinauto" not in sys.modules:
        sys.modules["pywinauto"] = types.ModuleType("pywinauto")
    for m in list(sys.modules):
        if m == "bridge":
            del sys.modules[m]
    import bridge
    bridge.mt5 = sys.modules["MetaTrader5"]
    bridge._mt5_ripristina_se_necessario = lambda: True
    bridge._offset_server_cache = lambda simboli=(): 0
    return bridge


def test_quote_legge_il_tick_senza_posizioni_aperte():
    """Il cuore della cura: nessuna posizione passata, nessuna lista /positions coinvolta."""
    tick = types.SimpleNamespace(bid=44.237, ask=44.257, time=1000.0)
    info = types.SimpleNamespace(visible=True, digits=3)
    bridge = _bridge(tick, info)
    out = bridge.get_quote("XAGUSD")
    assert out["bid"] == 44.237 and out["ask"] == 44.257
    assert round(out["spread"], 6) == round(44.257 - 44.237, 6)
    assert out["symbol"] == "XAGUSD"


def test_quote_senza_tick_e_un_503_non_un_prezzo_inventato():
    bridge = _bridge(tick=None, info=types.SimpleNamespace(visible=True, digits=3))
    import fastapi
    try:
        bridge.get_quote("XAGUSD")
        assert False, "doveva fallire: nessun tick disponibile"
    except fastapi.HTTPException as exc:
        assert exc.status_code == 503


def test_quote_simbolo_inesistente_e_un_404():
    bridge = _bridge(tick=None, info=None)
    import fastapi
    try:
        bridge.get_quote("NONESISTE")
        assert False, "doveva fallire: simbolo non trovato"
    except fastapi.HTTPException as exc:
        assert exc.status_code == 404


def test_la_rotta_e_davvero_registrata():
    sorgente = open(os.path.join(RADICE, "installer_build", "build", "bridge.py"),
                    encoding="utf-8").read()
    assert '@app.get("/quote")' in sorgente, "la rotta deve esistere davvero nel ponte"
