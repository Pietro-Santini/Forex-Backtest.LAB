"""
Worker SEPARATO per l'INVIO ORDINI MT5 — Forex Backtest LAB.

PERCHE' ESISTE (misurato la notte del 3 dicembre 2026, causa vera chiarita in serata). Il canale
"ordini" della libreria MetaTrader5 puo' dare order_send()/order_check() = None con -2
"Unnamed arguments not allowed", SENZA che il canale "dati" (account_info()/positions_get()) se
ne accorga. La causa NON e' il processo di lunga durata ne' un IPC guasto, come si era creduto
prima: con Python 3.14 la libreria rifiuta quei metodi quando ricevono un **kwargs VUOTO, e tutti
i nostri intermediari lo inoltravano. Ora non lo inoltrano piu' (test
laboratorio/ponte/test_kwargs_vuoti_mt5.py), quindi un processo nuovo e uno vecchio si comportano
uguale e riavviare il worker non e' piu' la cura.
Questo file resta separato per l'isolamento voluto: un guasto nel canale dati ad alta frequenza
non deve poter bloccare l'esecuzione degli ordini. Se un esito e' davvero ignoto, bridge.py uccide
e fa ripartire questo processo SOLO per il tentativo successivo, mai per ritentare lo stesso
ordine, e senza toccare grafico/pannelli/resto dell'app.

AGGANCIO AL TERMINALE: nessuna credenziale, nessun login qui. Esattamente come
mt5_feed_server.py (leggere il suo commento in cima per il perche' funziona): piu' processi
possono agganciarsi allo STESSO terminale MT5 gia' aperto e gia' loggato, ognuno con la propria
chiamata mt5.initialize() indipendente — mt5.initialize() qui si aggancia in SCRITTURA al
terminale che bridge.py ha gia' connesso. Se il terminale non e' aperto/loggato, le rotte sotto
lo dicono chiaramente invece di eseguire qualcosa.

NESSUN RITENTATIVO QUI DENTRO: un solo tentativo di order_send per richiesta. La regola "esito
ignoto non si ripete mai" (vedi bridge.py, _send_trying_fillings) resta decisa da bridge.py, che
e' l'unico a sapere se un ordine e' gia' stato provato: questo file si limita a riportare
fedelmente cosa ha risposto MT5, incluso "non ha risposto".

Avvio (stesso ambiente Python di bridge.py):
    uvicorn mt5_order_worker:app --port 8002

Test rapido:
    GET  http://127.0.0.1:8002/health
    POST http://127.0.0.1:8002/order/send   corpo: {"request": {...dizionario MT5...}}
"""

import contextlib
import os
import sys
import time
import traceback

from fastapi import FastAPI
from pydantic import BaseModel

# ===================== BUG RISOLTO ("AttributeError: 'NoneType' object has no attribute
# 'isatty'" all'avvio di Mt5OrderWorker.exe, misurato dal proprietario il 3 dicembre 2026) =====
# Stessa identica causa/cura gia' presente in bridge.py e mt5_feed_server.py (vedi i commenti
# gemelli li'): PyInstaller compilato con --windowed imposta sys.stdout/sys.stderr a None quando
# il programma non e' lanciato da un terminale - uvicorn, in fase di avvio, configura il proprio
# logging colorato chiamando sys.stdout.isatty(), che con stdout=None crasha PRIMA che il worker
# arrivi a partire. File nuovo, non aveva mai ereditato la cura: qui con un log proprio
# (Mt5OrderWorker.log) cosi' i tre processi non condividono nulla.
# Il redirect sta QUI, PRIMA del tentativo di "import MetaTrader5" sotto: se quell'import
# fallisce (visto dal vivo il 3 dicembre: /health rispondeva sempre "non agganciato" perche'
# MetaTrader5 non si importava affatto dentro l'exe) il traceback deve finire nel file di log,
# non sparire in un sys.stdout che PyInstaller ha gia' messo a None.
_LOG_WORKER_MAX_BYTE = 5 * 1024 * 1024


def _ruota_log_se_grosso(percorso):
    """Se il log ha passato il tetto lo sposta in .1 e riparte da zero. Non solleva mai: un log
    che impedisce l'avvio del servizio e' peggio di nessun log."""
    try:
        if os.path.exists(percorso) and os.path.getsize(percorso) > _LOG_WORKER_MAX_BYTE:
            vecchio = percorso + ".1"
            try:
                if os.path.exists(vecchio):
                    os.remove(vecchio)
            except OSError:
                pass
            os.replace(percorso, vecchio)
    except Exception:
        pass


if getattr(sys, "frozen", False) and sys.stdout is None:
    try:
        _via_log = os.path.join(os.path.dirname(sys.executable), "Mt5OrderWorker.log")
        _ruota_log_se_grosso(_via_log)
        _log_fh = open(_via_log, "a", buffering=1, encoding="utf-8")
        sys.stdout = _log_fh
        sys.stderr = _log_fh
    except Exception:
        import io
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()

try:
    import MetaTrader5 as mt5
except Exception:
    print("[Mt5OrderWorker] import MetaTrader5 fallito:\n" + traceback.format_exc())
    mt5 = None


app = FastAPI()

# Nessun lock: questo processo serve UN SOLO bridge.py alla volta, che gia' serializza i suoi
# ordini da solo (vedi _mt5_api_lock in bridge.py, che protegge SOLO le chiamate fatte DA
# bridge.py). Qui serve l'ALTRA meta' della stessa protezione, verso gli altri due processi.
_pronto = False

# ===================== LOCK TRA I TRE PROCESSI (3 dicembre 2026, mattina) =====================
# TROVATO dal vivo installando questo worker: ponte e feed smettevano di rispondere insieme,
# a ondate ogni 2-7 minuti, con ordini VERI in corso (i deal del conto salivano nel frattempo) -
# e anche il tablet restava piantato su "connessione al bridge MT5 in corso" durante un'ondata.
# CAUSA: bridge.py e mt5_feed_server.py si scambiano gia' un file di lock di cortesia
# (_mt5_ordine_lock_cross_processo in bridge.py, _attendi_se_ordine_in_corso in
# mt5_feed_server.py) per non toccare insieme il canale IPC del terminale MT5 - lo stesso difetto
# del pacchetto Python, noto da prima di questo worker, qui fra PROCESSI invece che fra thread.
# Questo worker e' un TERZO processo che tocca lo stesso terminale (initialize/account_info ad
# ogni /health e ad ogni /order/send, oltre all'order_send vero) e non partecipava affatto a
# quello scambio: bridge.py scrive il lock SOLO quando manda un ordine vero, ma il worker faceva
# le sue chiamate anche FUORI da quella finestra (es. /health), senza avvisare nessuno e senza
# aspettare se bridge o feed stavano gia' usando il canale in quell'istante.
# CURA: stesso file, stessa cartella (vedi _cartella_dati_condivisa() sotto, identica a quella di
# bridge.py/mt5_feed_server.py). Qui il worker fa ENTRAMBE le meta': aspetta se il lock e' fresco
# (come fa mt5_feed_server.py) PRIMA di ogni sua chiamata mt5.*, poi lo scrive lui stesso per
# tutta la durata della chiamata (come fa bridge.py) - cosi' anche feed e bridge aspettano LUI,
# non solo lui ad aspettare loro.


def _cartella_dati_condivisa():
    """Stessa cartella di bridge.py (_cartella_dati_bot()) e mt5_feed_server.py
    (_cartella_dati_condivisa() li'): accanto all'eseguibile quando frozen, cosi' i tre processi
    vedono lo stesso file senza bisogno di porte o rete in piu'."""
    if getattr(sys, "frozen", False):
        return os.path.join(os.path.dirname(sys.executable), "dati")
    radice = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(radice, "dati")


_MT5_ORDINE_LOCK_FILE = os.path.join(_cartella_dati_condivisa(), "_mt5_ordine_in_corso.lock")
_MT5_ORDINE_LOCK_ETA_MASSIMA_S = 2.0   # un lock piu' vecchio di cosi' e' orfano (crash di un altro processo)
_MT5_ORDINE_LOCK_ATTESA_MASSIMA_S = 1.5


def _attendi_se_ordine_in_corso():
    """Aspetta (al massimo _MT5_ORDINE_LOCK_ATTESA_MASSIMA_S) se bridge.py o mt5_feed_server.py
    stanno usando il canale MT5 in questo stesso istante. Mai per sempre: un lock orfano (un
    crash altrove) e' ignorato dopo _MT5_ORDINE_LOCK_ETA_MASSIMA_S, e qualunque errore nel
    leggerlo non deve fermare questo worker."""
    attesa_iniziata = time.time()
    while time.time() - attesa_iniziata < _MT5_ORDINE_LOCK_ATTESA_MASSIMA_S:
        try:
            eta = time.time() - os.path.getmtime(_MT5_ORDINE_LOCK_FILE)
        except OSError:
            return
        if eta > _MT5_ORDINE_LOCK_ETA_MASSIMA_S:
            return
        time.sleep(0.05)


@contextlib.contextmanager
def _segnala_canale_occupato():
    """Scrive il file di lock per la durata del blocco `with`, cosi' bridge.py e
    mt5_feed_server.py aspettano QUESTO worker esattamente come lui aspetta loro. Scrive e
    toglie SEMPRE il file (try/finally): il lock e' solo una cortesia, non deve mai restare
    scritto per sempre se qualcosa qui dentro solleva un'eccezione."""
    try:
        with open(_MT5_ORDINE_LOCK_FILE, "w", encoding="utf-8") as f:
            f.write(str(time.time()))
    except OSError:
        pass
    try:
        yield
    finally:
        try:
            os.remove(_MT5_ORDINE_LOCK_FILE)
        except OSError:
            pass


def _mt5_call_annuncia(fn, *args, **kwargs):
    """Esegue UNA chiamata mt5.* annunciandola agli altri due processi (scrive il lock per la
    sua durata), SENZA aspettare prima. Per le chiamate che gia' avvengono dentro una finestra
    protetta da bridge.py (/order/send: bridge scrive il lock PRIMA di chiamare questo worker
    e aspetta la risposta HTTP per tutta la sua durata) - aspettare qui sarebbe inutile (il lock
    e' sempre "fresco", scritto da bridge un istante fa) e costerebbe fino a 1,5s di ritardo su
    OGNI invio/modifica ordine per niente: nessuno sta davvero aspettando di entrare."""
    with _segnala_canale_occupato():
        # NON INOLTRARE MAI **kwargs VUOTO (3 dicembre 2026, MISURATO): con Python 3.14 la libreria
        # MetaTrader5 rifiuta order_check/order_send chiamate come f(*args, **{}) con -2 'Unnamed
        # arguments not allowed' - e' il "canale ordini rotto" visto per giorni, NON un guasto del
        # processo. f(*args) senza kwargs funziona. Test: laboratorio/ponte/test_kwargs_vuoti_mt5.py.
        return fn(*args, **kwargs) if kwargs else fn(*args)


def _mt5_call_attendi(fn, *args, **kwargs):
    """Come sopra, ma aspetta PRIMA se il canale e' occupato da qualcun altro. Per le chiamate
    di QUESTO worker che bridge.py NON protegge (ad oggi, solo /health: nessuno scrive il lock
    per lui)."""
    _attendi_se_ordine_in_corso()
    with _segnala_canale_occupato():
        # NON INOLTRARE MAI **kwargs VUOTO (3 dicembre 2026, MISURATO): con Python 3.14 la libreria
        # MetaTrader5 rifiuta order_check/order_send chiamate come f(*args, **{}) con -2 'Unnamed
        # arguments not allowed' - e' il "canale ordini rotto" visto per giorni, NON un guasto del
        # processo. f(*args) senza kwargs funziona. Test: laboratorio/ponte/test_kwargs_vuoti_mt5.py.
        return fn(*args, **kwargs) if kwargs else fn(*args)


def _assicura_connesso() -> bool:
    """True se il terminale risponde. Si aggancia una volta sola, poi si fida finche' regge: un
    mt5.initialize() ripetuto ad ogni richiesta non costa molto ma non serve, e se il terminale
    e' sparito davvero lo si scopre comunque dal prossimo account_info()/order_send() che torna
    None. Chiamata sia da /health (non protetta altrimenti) sia da /order/send (gia' dentro la
    finestra protetta da bridge.py): usa sempre la variante "annuncia" qui, e lascia a /health
    il compito di proteggere le SUE chiamate aggiuntive (symbol_info_tick/order_check) con la
    variante "attendi", visto che quelle non hanno nessun'altra protezione."""
    global _pronto
    if mt5 is None:
        return False
    if _pronto:
        try:
            if _mt5_call_annuncia(mt5.account_info) is not None:
                return True
        except Exception:
            pass
        _pronto = False
    try:
        _pronto = bool(_mt5_call_annuncia(mt5.initialize))
    except Exception:
        _pronto = False
    return _pronto


import asyncio
import concurrent.futures as _cf

# /health risponde SEMPRE (3 dicembre 2026, misurato dal vivo: la porta 8002 restava muta mentre
# il primo initialize() dopo l'avvio del terminale durava 33 s). Rotta async, lavoro vero in un
# esecutore suo con un tetto: se scade si risponde "non ancora pronto", che per bridge.py vuol
# dire esattamente quello, e il processo non viene dato per morto.
_HEALTH_ESECUTORE = _cf.ThreadPoolExecutor(max_workers=1, thread_name_prefix="health")
_HEALTH_TETTO_S = 2.5   # sotto i 3 s con cui bridge.py la interroga (_worker_canale_ordini_vivo)


@app.get("/pronto")
async def pronto():
    """Il worker ha gia' fatto il suo primo collegamento a MT5? Non tocca il terminale. Se il
    processo e' ancora congelato nel primo initialize() (GIL tenuto dalla libreria) questa rotta
    non risponde affatto: per bridge.py anche quello vuol dire "non ancora pronto"."""
    return {"pronto": bool(_pronto)}


@app.get("/health")
async def health_http():
    loop = asyncio.get_running_loop()
    try:
        return await asyncio.wait_for(loop.run_in_executor(_HEALTH_ESECUTORE, health),
                                      _HEALTH_TETTO_S)
    except asyncio.TimeoutError:
        return {"ok": False, "motivo": "MT5 impegnato: il worker e' vivo, non ancora pronto"}


def health():
    """Conferma con mt5.order_check() — stessa IPC di order_send(), ma che NON esegue nessun
    ordine — che il canale ordini di QUESTO processo risponde. Usata da bridge.py per sapere se
    il worker appena (ri)avviato e' gia' pronto. Le chiamate qui sotto sono le SOLE di questo
    worker che bridge.py non protegge con il suo lock (vedi _canale_trading_ancora_rotto in
    bridge.py: chiede QUESTA rotta, non manda un ordine) - per questo usano _mt5_call_attendi,
    non _mt5_call_annuncia."""
    if not _assicura_connesso():
        return {"ok": False, "motivo": "non agganciato al terminale MT5"}
    try:
        tick = _mt5_call_attendi(mt5.symbol_info_tick, "XAUUSD")
        if tick is None:
            return {"ok": False, "motivo": "nessun tick per XAUUSD"}
        richiesta = {
            "action": mt5.TRADE_ACTION_DEAL, "symbol": "XAUUSD", "volume": 0.01,
            "type": mt5.ORDER_TYPE_BUY, "price": tick.ask,
            "type_time": mt5.ORDER_TIME_GTC, "type_filling": mt5.ORDER_FILLING_IOC,
        }
        return {"ok": _mt5_call_attendi(mt5.order_check, richiesta) is not None}
    except Exception as exc:
        return {"ok": False, "motivo": str(exc)}


class OrdineRichiesta(BaseModel):
    request: dict


# Solo i campi che bridge.py legge davvero (vedi i suoi result.retcode/.order/.deal/.price/
# .volume/.comment): un dizionario piatto, mai l'oggetto originale (non serializzabile in JSON
# in modo scontato, e TradeRequest annidato porterebbe dentro roba che a bridge.py non serve).
_CAMPI_ESITO = ("retcode", "deal", "order", "volume", "price", "bid", "ask", "comment",
                "request_id", "retcode_external")


@app.post("/order/send")
def order_send(body: OrdineRichiesta):
    """Un solo tentativo, fedele: non ritenta mai da solo. Risponde SEMPRE con HTTP 200 — la
    distinzione fra "eseguito", "rifiutato dal broker" ed "esito ignoto" sta nel corpo
    (`esito`: dizionario, dizionario con retcode di rifiuto, o null), cosi' bridge.py la legge
    con una sola chiamata invece di dover distinguere anche i codici HTTP."""
    if not _assicura_connesso():
        return {"esito": None, "last_error": ["non agganciato al terminale MT5"]}
    try:
        result = _mt5_call_annuncia(mt5.order_send, body.request)
    except Exception:
        return {"esito": None, "last_error": [traceback.format_exc()]}
    if result is None:
        try:
            errore = list(_mt5_call_annuncia(mt5.last_error))
        except Exception:
            errore = ["sconosciuto"]
        return {"esito": None, "last_error": errore}
    esito = {campo: getattr(result, campo, None) for campo in _CAMPI_ESITO}
    return {"esito": esito}


if __name__ == "__main__":
    import threading
    import uvicorn

    # Collegamento a MT5 SUBITO all'avvio, non al primo ordine: il primo initialize() congela il
    # processo per 33-97 s (misurato, vedi _preriscalda_mt5 in bridge.py).
    def _preriscalda():
        time.sleep(2)   # prima la porta, cosi' chi controlla vede il processo vivo
        try:
            _assicura_connesso()
        except Exception:
            pass

    threading.Thread(target=_preriscalda, daemon=True, name="mt5-preriscaldo").start()
    uvicorn.run(app, host="127.0.0.1", port=8002)
