"""
Worker SEPARATO per l'INVIO ORDINI MT5 — Forex Backtest LAB.

PERCHE' ESISTE (misurato la notte del 3 dicembre 2026). Il canale "ordini" della libreria
MetaTrader5, dentro un processo di lunga durata come bridge.py, puo' rompersi da solo:
order_send() torna None con un errore MT5 incoerente ("Unnamed arguments not allowed"), SENZA
che il canale "dati" (account_info()/positions_get()) se ne accorga minimamente. Un
mt5.shutdown()+mt5.initialize()+mt5.login() fatto DENTRO LO STESSO PROCESSO non lo ripara:
provato dal vivo, l'ordine seguente fallisce allo stesso modo. L'UNICA cosa che lo ripara e' un
processo NUOVO — una connessione MT5 appena nata, mai usata per nient'altro, apre e chiude
ordini subito, sempre. Questo file e' apposta piccolo e usa-e-getta: bridge.py lo uccide e lo fa
ripartire in un secondo quando il canale ordini si rompe, SENZA toccare grafico/pannelli/resto
dell'app, che restano nel processo di bridge.py — mai riavviato per questo motivo.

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

import os
import sys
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
# ordini da solo (vedi _mt5_api_lock/_mt5_ordine_lock_cross_processo in bridge.py) prima di
# chiamare qui. Aggiungerne un altro qui non protegge niente in piu'.
_pronto = False


def _assicura_connesso() -> bool:
    """True se il terminale risponde. Si aggancia una volta sola, poi si fida finche' regge: un
    mt5.initialize() ripetuto ad ogni richiesta non costa molto ma non serve, e se il terminale
    e' sparito davvero lo si scopre comunque dal prossimo account_info()/order_send() che torna
    None."""
    global _pronto
    if mt5 is None:
        return False
    if _pronto:
        try:
            if mt5.account_info() is not None:
                return True
        except Exception:
            pass
        _pronto = False
    try:
        _pronto = bool(mt5.initialize())
    except Exception:
        _pronto = False
    return _pronto


@app.get("/health")
def health():
    """Conferma con mt5.order_check() — stessa IPC di order_send(), ma che NON esegue nessun
    ordine — che il canale ordini di QUESTO processo risponde. Usata da bridge.py per sapere se
    il worker appena (ri)avviato e' gia' pronto."""
    if not _assicura_connesso():
        return {"ok": False, "motivo": "non agganciato al terminale MT5"}
    try:
        tick = mt5.symbol_info_tick("XAUUSD")
        if tick is None:
            return {"ok": False, "motivo": "nessun tick per XAUUSD"}
        richiesta = {
            "action": mt5.TRADE_ACTION_DEAL, "symbol": "XAUUSD", "volume": 0.01,
            "type": mt5.ORDER_TYPE_BUY, "price": tick.ask,
            "type_time": mt5.ORDER_TIME_GTC, "type_filling": mt5.ORDER_FILLING_IOC,
        }
        return {"ok": mt5.order_check(richiesta) is not None}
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
        result = mt5.order_send(body.request)
    except Exception:
        return {"esito": None, "last_error": [traceback.format_exc()]}
    if result is None:
        try:
            errore = list(mt5.last_error())
        except Exception:
            errore = ["sconosciuto"]
        return {"esito": None, "last_error": errore}
    esito = {campo: getattr(result, campo, None) for campo in _CAMPI_ESITO}
    return {"esito": esito}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8002)
