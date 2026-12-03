"""Gli intermediari delle chiamate MT5 non devono MAI inoltrare un **kwargs vuoto.

MISURATO il 3 dicembre 2026 sera, con la libreria vera (MetaTrader5 5.0.6231, Python 3.14.7,
terminale build 6368), usando solo order_check (che non esegue nessun ordine):

    mt5.order_check(req)                -> retcode 0 'Done'
    mt5.order_check(*(req,))            -> retcode 0 'Done'
    mt5.order_check(*(req,), **{})      -> None, last_error (-2, 'Unnamed arguments not allowed')

Tutte le letture (positions_get, account_info, copy_rates..., history_deals_get, symbol_info_tick)
funzionano in entrambi i modi: si rompono solo le funzioni che ricevono la richiesta d'ordine.

E' il "canale ordini rotto" inseguito per giorni: _Mt5LockingProxy del ponte, _mt5_call del feed e
_mt5_call_annuncia/_mt5_call_attendi del worker chiamavano tutti fn(*args, **kwargs). Un Python
"pulito" inviava gli ordini, i nostri processi no, e si era concluso (sbagliando) che il canale si
corrompesse nei processi di lunga durata. Il worker separato non poteva guarire niente: aveva lo
stesso intermediario. /health del ponte restava 503 "canale trading rotto".

Da Python non si distingue f(*a) da f(*a, **{}) dentro una funzione finta: per questo qui ci sono
due prove. La prima guarda il sorgente dei quattro intermediari e gira sempre (anche su GitHub).
La seconda usa la LIBRERIA VERA con order_check e gira solo dove c'e' MetaTrader5 con un terminale
collegato; altrove si salta.
"""
import ast
import os
import sys
import threading
import types

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
BUILD = os.path.join(RADICE, "installer_build", "build")
sys.path.insert(0, BUILD)
sys.path.insert(0, QUI)

# (file, funzione) di ogni intermediario che passa chiamate alla libreria MetaTrader5.
INTERMEDIARI = [
    ("bridge.py", "_chiamata_serializzata"),
    ("mt5_feed_server.py", "_mt5_call"),
    ("mt5_order_worker.py", "_mt5_call_annuncia"),
    ("mt5_order_worker.py", "_mt5_call_attendi"),
]


def _funzione(file, nome):
    albero = ast.parse(open(os.path.join(BUILD, file), encoding="utf-8").read())
    for nodo in ast.walk(albero):
        if isinstance(nodo, ast.FunctionDef) and nodo.name == nome:
            return nodo
    raise AssertionError("intermediario %s non trovato in %s" % (nome, file))


@pytest.mark.parametrize("file,nome", INTERMEDIARI)
def test_nessun_intermediario_inoltra_kwargs_senza_controllarli(file, nome):
    """Ogni chiamata con **kwargs deve stare nel ramo 'if kwargs' di un'espressione condizionale,
    con l'alternativa senza kwargs."""
    fn = _funzione(file, nome)
    condizionali = [n for n in ast.walk(fn) if isinstance(n, ast.IfExp)]
    protette = set()
    for c in condizionali:
        if isinstance(c.test, ast.Name) and c.test.id == "kwargs":
            protette.add(id(c.body))
            assert isinstance(c.orelse, ast.Call) and not c.orelse.keywords, (
                "%s:%s: il ramo senza kwargs deve chiamare fn(*args) e basta" % (file, nome))
    for chiamata in [n for n in ast.walk(fn) if isinstance(n, ast.Call)]:
        doppio_asterisco = any(k.arg is None for k in chiamata.keywords)
        if doppio_asterisco:
            assert id(chiamata) in protette, (
                "%s:%s inoltra **kwargs anche quando e' vuoto: con la libreria vera order_send e "
                "order_check falliscono con -2 'Unnamed arguments not allowed'" % (file, nome))


def test_gli_argomenti_per_nome_veri_passano_ancora():
    """La cura non deve perdere i kwargs quando ci sono davvero (es. initialize(timeout=...))."""
    from test_health_non_bloccante import modulo_ponte
    mod, _ = modulo_ponte()
    visti = {}
    falso = types.SimpleNamespace(initialize=lambda *a, **k: visti.update(k) or True)
    assert mod._Mt5LockingProxy(falso).initialize(timeout=10000) is True
    assert visti == {"timeout": 10000}


# --------------------------------------------------------------- con la libreria VERA (se c'e')

def _mt5_vero():
    if os.name != "nt":
        pytest.skip("MetaTrader5 esiste solo su Windows")
    # Altri test di questa cartella mettono un MetaTrader5 FINTO in sys.modules: si carica quello
    # vero direttamente dal disco, senza toccare (ne' rimettere) il finto altrui.
    import importlib.machinery
    import importlib.util
    spec = importlib.machinery.PathFinder.find_spec("MetaTrader5")
    if spec is None:
        pytest.skip("libreria MetaTrader5 non installata")
    finto = sys.modules.get("MetaTrader5")
    try:
        # Il pacchetto importa il suo MetaTrader5._core: per il tempo del caricamento il nome
        # deve puntare al pacchetto vero, poi si rimette com'era.
        vero = importlib.util.module_from_spec(spec)
        sys.modules["MetaTrader5"] = vero
        spec.loader.exec_module(vero)
    except Exception as exc:
        pytest.skip("libreria MetaTrader5 non caricabile: %s" % exc)
    finally:
        if finto is not None:
            sys.modules["MetaTrader5"] = finto
        else:
            sys.modules.pop("MetaTrader5", None)
    if not vero.initialize():
        pytest.skip("nessun terminale MT5 collegato su questo PC")
    tick = vero.symbol_info_tick("XAUUSD")
    if tick is None:
        pytest.skip("XAUUSD non disponibile su questo terminale")
    richiesta = {"action": vero.TRADE_ACTION_DEAL, "symbol": "XAUUSD", "volume": 0.01,
                 "type": vero.ORDER_TYPE_BUY, "price": tick.ask,
                 "type_time": vero.ORDER_TIME_GTC, "type_filling": vero.ORDER_FILLING_IOC}
    return vero, richiesta


def test_libreria_vera_conferma_il_difetto_e_la_cura():
    """order_check NON esegue ordini: verifica soltanto la richiesta."""
    vero, richiesta = _mt5_vero()
    assert vero.order_check(*(richiesta,), **{}) is None, (
        "la libreria non rifiuta piu' **{} vuoto: il difetto misurato il 3 dicembre e' sparito")
    assert vero.order_check(*(richiesta,)) is not None


def test_proxy_del_ponte_con_la_libreria_vera():
    vero, richiesta = _mt5_vero()
    sorgente = open(os.path.join(BUILD, "bridge.py"), encoding="utf-8").read()
    pezzo = sorgente[sorgente.index("_mt5_api_lock = threading.RLock()"):
                     sorgente.index("mt5 = _Mt5LockingProxy(mt5)")]
    spazio = {"threading": threading}
    exec(pezzo, spazio)
    proxy = spazio["_Mt5LockingProxy"](vero)
    esito = proxy.order_check(richiesta)
    assert esito is not None, "order_check dal proxy del ponte: %s" % (vero.last_error(),)
