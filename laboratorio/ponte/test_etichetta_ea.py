"""L'etichetta "EA" del Trade Journal dice la verita' (richiesta R53 del proprietario).

SEGNALATO (con screenshot): nel Trade Journal le posizioni comparivano chiuse con motivo "EA",
che fa pensare a un robot misterioso sul terminale. CAUSA MISURATA: MT5 classifica con
reason=EXPERT QUALSIASI ordine passato dall'API del ponte, aperto o chiuso che sia - quindi "EA"
qui vuol dire «fatto dal nostro ponte». La cura: il ponte registra gli ordini che invia col
motivo dichiarato da chi chiude, e /deal_reason e /history_deals rispondono con quel motivo.
Un EXPERT di cui il ponte non sa nulla resta "EA": quello e' un robot vero, e va detto.
"""
import importlib
import os
import sys
import types

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


def _finto_mt5():
    m = types.ModuleType("MetaTrader5")
    m.initialize = lambda *a, **k: True
    m.shutdown = lambda: None
    m.terminal_info = lambda: types.SimpleNamespace(trade_allowed=True)
    m.symbol_info = lambda sym: types.SimpleNamespace(
        name=sym, volume_min=0.01, volume_max=100.0, volume_step=0.01,
        digits=5, point=0.00001, trade_contract_size=100000, visible=True)
    m.symbol_select = lambda sym, visibile: True
    m.symbol_info_tick = lambda sym: types.SimpleNamespace(bid=1.0, ask=1.0001)
    m.account_info = lambda: types.SimpleNamespace(balance=10000.0, equity=10000.0,
                                                   login=1, server="Demo", trade_mode=0,
                                                   trade_allowed=True)
    m.last_error = lambda: (0, "")
    m.history_orders_get = lambda position=None: []
    m.POSITION_TYPE_BUY = 0
    m.ORDER_TYPE_SELL = 1
    m.ORDER_TYPE_BUY = 0
    m.TRADE_ACTION_DEAL = 1
    m.ORDER_TIME_GTC = 1
    m.DEAL_ENTRY_IN = 0
    m.DEAL_ENTRY_OUT = 1
    m.DEAL_ENTRY_OUT_BY = 1
    m.DEAL_REASON_EXPERT = 3
    m.DEAL_REASON_SL = 4
    m.DEAL_REASON_TP = 5
    m.DEAL_REASON_CLIENT = 0
    m.TRADE_RETCODE_DONE = 10009
    m.TRADE_RETCODE_PLACED = 10008
    m.TRADE_RETCODE_DONE_PARTIAL = 10010
    m.ORDER_FILLING_FOK = 1
    m.ORDER_FILLING_IOC = 2
    m.ORDER_FILLING_RETURN = 3
    return m


def _modulo(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "MetaTrader5", _finto_mt5())
    for nome in list(sys.modules):
        if nome == "bridge":
            del sys.modules[nome]
    mod = importlib.import_module("bridge")
    mod.mt5 = _finto_mt5()
    mod.mt5_connected = False
    mod._IMPOSTAZIONI_BOT_FILE = str(tmp_path / "dati" / "impostazioni_bot.json")
    mod._ORDINI_PONTE_FILE = str(tmp_path / "dati" / "ordini_ponte.json")
    mod._ORDINI_PONTE = {}
    return mod


def test_sl_tp_e_manuale_non_si_toccano(tmp_path, monkeypatch):
    mod = _modulo(tmp_path, monkeypatch)
    assert mod.ponte_etichetta_chiusura(123, "SL") == "SL"
    assert mod.ponte_etichetta_chiusura(123, "TP") == "TP"
    assert mod.ponte_etichetta_chiusura(123, "MANUAL") == "MANUAL"
    assert mod.ponte_etichetta_chiusura(123, "STOP OUT") == "STOP OUT"


def test_ea_della_nostra_chiusura_diventa_il_motivo_detto(tmp_path, monkeypatch):
    mod = _modulo(tmp_path, monkeypatch)
    mod.ponte_registra_ordine(555, "chiusura", "struttura rotta: minimo delle 20 candele; P/L netto +13,68 EUR")
    etichetta = mod.ponte_etichetta_chiusura(555, "EA")
    assert "struttura rotta" in etichetta, etichetta
    assert etichetta != "EA", "il motivo del ponte non deve comparire come EA: " + etichetta


def test_ea_della_nostra_chiusura_senza_motivo_diventa_ponte(tmp_path, monkeypatch):
    mod = _modulo(tmp_path, monkeypatch)
    mod.ponte_registra_ordine(556, "chiusura", None)
    assert mod.ponte_etichetta_chiusura(556, "EA") == "PONTE"


def test_ea_sconosciuto_resta_ea_un_robot_vero_va_detto(tmp_path, monkeypatch):
    mod = _modulo(tmp_path, monkeypatch)
    assert mod.ponte_etichetta_chiusura(999, "EA") == "EA"
    assert mod.ponte_ha_chiuso(999) is False
    assert mod.ponte_motivo_chiusura(999) is None


def test_il_registro_sopravvive_al_riavvio_del_ponte(tmp_path, monkeypatch):
    mod = _modulo(tmp_path, monkeypatch)
    mod.ponte_registra_ordine(777, "chiusura", "invalidazione struttura, chiusura in profitto")
    percorso = tmp_path / "dati" / "ordini_ponte.json"
    assert percorso.exists(), "il registro va su disco, non solo in memoria"
    # Riavvio: la memoria si svuota e il registro si rilegge da disco.
    mod._ORDINI_PONTE = {}
    mod._ponte_ordini_carica()
    assert mod.ponte_motivo_chiusura(777) == "invalidazione struttura, chiusura in profitto"
    assert mod.ponte_etichetta_chiusura(777, "EA") == "invalidazione struttura, chiusura in profitto"


def _modulo_con_posizione(tmp_path, monkeypatch, motivo_nel_body):
    """Ponte collegato a un conto finto con UNA posizione aperta e un tick."""
    mod = _modulo(tmp_path, monkeypatch)
    finto = _finto_mt5()
    # Il ripristino del collegamento ha il suo banco (test_mt5_riconnessione_automatica.py):
    # qui si misura l'etichetta, quindi il ponte risulta già collegato.
    monkeypatch.setattr(mod, "_mt5_ripristina_se_necessario", lambda: True)
    pos = types.SimpleNamespace(ticket=4242, symbol="XAUUSD", type=0, volume=0.02,
                                profit=13.68, swap=0.0, commission=0.0)
    finto.positions_get = lambda ticket=None: [pos] if ticket in (None, 4242) else []
    finto.order_send = lambda richiesta: types.SimpleNamespace(
        retcode=10009, order=9001, deal=9002, price=3638.04, volume=0.02, comment="finto")
    mod.mt5 = finto
    mod.mt5_connected = True
    # L'invio vero non avviene piu' in questo processo ma nel worker separato
    # mt5_order_worker.py (vedi il commento sopra _mt5_order_worker_proc in bridge.py): qui si
    # misura l'etichetta, non quella separazione, quindi _worker_order_send si limita a
    # inoltrare al finto order_send qui sopra, esattamente come faceva prima questo stesso test.
    monkeypatch.setattr(mod, "_worker_order_send", lambda req, timeout=8.0: finto.order_send(req))
    corpo = {"ticket": 4242}
    if motivo_nel_body is not None:
        corpo["motivo"] = motivo_nel_body
    return mod, mod.CloseRequest(**corpo)


def test_order_close_registra_la_chiusura_col_motivo(tmp_path, monkeypatch):
    mod, body = _modulo_con_posizione(tmp_path, monkeypatch, "struttura invalidata, chiusura in profitto")
    r = mod.order_close(body)
    assert r["retcode"] == 10009, r
    assert mod.ponte_motivo_chiusura(4242) == "struttura invalidata, chiusura in profitto"
    assert mod.ponte_etichetta_chiusura(4242, "EA") == "struttura invalidata, chiusura in profitto"


def test_order_close_senza_motivo_nel_body_resta_ponte(tmp_path, monkeypatch):
    mod, body = _modulo_con_posizione(tmp_path, monkeypatch, None)
    r = mod.order_close(body)
    assert r["retcode"] == 10009, r
    assert mod.ponte_etichetta_chiusura(4242, "EA") == "PONTE"


def _storico_con_chiusura(finto, reason):
    finto.positions_get = lambda ticket=None: []
    finto.history_deals_get = lambda position=None: [
        types.SimpleNamespace(entry=0, reason=3, price=3630.59, symbol="XAUUSD",
                              profit=0.0, volume=0.02, time_msc=1796098667000),
        types.SimpleNamespace(entry=1, reason=reason, price=3638.04, symbol="XAUUSD",
                              profit=13.68, volume=0.02, time_msc=1796101273000),
    ]


def test_deal_reason_dice_il_motivo_invece_di_ea(tmp_path, monkeypatch):
    mod, body = _modulo_con_posizione(tmp_path, monkeypatch, "invalidazione struttura, chiusura in profitto")
    assert mod.order_close(body)["retcode"] == 10009
    finto = _finto_mt5()
    _storico_con_chiusura(finto, 3)
    mod.mt5 = finto
    r = mod.deal_reason(4242)
    assert r["reason"] == "invalidazione struttura, chiusura in profitto", r


def test_deal_reason_di_un_robot_vero_resta_ea(tmp_path, monkeypatch):
    mod, body = _modulo_con_posizione(tmp_path, monkeypatch, None)
    finto = _finto_mt5()
    _storico_con_chiusura(finto, 3)
    mod.mt5 = finto
    mod.mt5_connected = True
    r = mod.deal_reason(4242)
    assert r["reason"] == "EA", r


def test_deal_reason_di_uno_stop_vero_resta_sl(tmp_path, monkeypatch):
    mod, body = _modulo_con_posizione(tmp_path, monkeypatch, None)
    finto = _finto_mt5()
    _storico_con_chiusura(finto, 4)
    mod.mt5 = finto
    mod.mt5_connected = True
    r = mod.deal_reason(4242)
    assert r["reason"] == "SL", r