"""
Bridge locale MT5 — Forex Backtest LAB
STEP: health check, login, info conto, lettura posizioni reali, apertura/chiusura/modifica
ordini VERI sul conto MT5 collegato (controllo completo, come richiesto).

ATTENZIONE — DENARO VERO: gli endpoint /order/* e /positions parlano con un conto MT5 reale
(anche se demo). Non c'è alcuna simulazione qui: un ordine inviato da /order/market VIENE
ESEGUITO SUL BROKER. Le conferme "sei sicuro?" sono lato app (app.html), non qui: questo file
esegue esattamente quello che gli viene chiesto, senza ulteriori controlli di prudenza oltre a
quelli tecnici (simbolo esistente, volume nei limiti, connessione attiva).

Richiede: un terminale MetaTrader 5 installato su QUESTO PC (solo Windows).
Comunica con lui via IPC locale tramite il pacchetto ufficiale MetaTrader5.

Installazione:
    pip install fastapi uvicorn MetaTrader5

Avvio:
    uvicorn bridge:app --reload --port 8000

Test rapido:
    GET  http://127.0.0.1:8000/health
    POST http://127.0.0.1:8000/connect   {"login": 12345678, "password": "...", "server": "NomeBroker-Demo"}
    GET  http://127.0.0.1:8000/account
    GET  http://127.0.0.1:8000/positions
    POST http://127.0.0.1:8000/order/market  {"symbol": "EURUSD", "side": "BUY", "volume": 0.10}
    POST http://127.0.0.1:8000/order/close   {"ticket": 123456789}
    POST http://127.0.0.1:8000/order/modify  {"ticket": 123456789, "sl": 1.0800, "tp": 1.0950}
"""

import ctypes
import datetime
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import asyncio  # Fase 4: il ciclo di lettura dei segnali gira su un event loop suo, in un thread
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import MetaTrader5 as mt5
import traceback

# ===================== UN SOLO LOCK PER TUTTE LE CHIAMATE AL MODULO MetaTrader5 =====
#
# SEGNALATO dal proprietario (2 dicembre 2026): «il ponte MT5 continua a bloccarsi senza alcun
# motivo da un momento all'altro... ogni tot minuti si pianta e il custode non lo fa ripartire
# in automatico». MISURATO: /health mostra mt5_connesso: false con il processo del ponte vivo e
# rispondente — non e' il processo che muore, e' MT5 che risulta scollegato dentro un processo
# altrimenti sano. Causa plausibile: il ponte viene interrogato in parallelo da piu' processi di
# sfondo PIU' l'app stessa; FastAPI esegue le rotte sincrone `def` in un threadpool, quindi le
# chiamate arrivano DAVVERO in parallelo da thread diversi. La libreria Python di MetaTrader5 non
# e' documentata come thread-safe (un solo canale IPC verso il terminale): chiamate concorrenti
# (positions_get, account_info, history_deals_get, order_send, initialize, login, shutdown, ecc.)
# possono far incepparsi quel canale.
#
# CURA: ogni chiamata mt5.* passa SEMPRE da qui, qualunque sia la rotta che la richiede. Invece
# di modificare a mano ciascuno dei ~70 punti del file che scrivono `mt5.qualcosa(...)`, il modulo
# importato sopra viene sostituito con un involucro (_Mt5LockingProxy) che intercetta OGNI
# attributo: se e' una funzione, la chiamata vera passa dentro `with _mt5_api_lock:`; se e' una
# costante (es. mt5.TRADE_ACTION_DEAL) viene restituita cosi' com'e', senza lock (non serve: non
# tocca il terminale). Risultato: non puo' mai partire piu' di una chiamata alla volta verso il
# terminale MT5, da nessun punto del file, anche nei punti che verranno aggiunti in futuro.
#
# RLock, non Lock semplice: alcune funzioni che tengono gia' il lock (es.
# _mt5_ripristina_se_necessario, vedi sotto) chiamano al loro interno mt5.shutdown(),
# mt5.initialize(), mt5.login() — che ripassano TUTTE dal proxy e quindi ritentano di prendere
# lo stesso lock. Con un threading.Lock normale (non reentrant) questo sarebbe un deadlock
# immediato sullo stesso thread. Con RLock lo stesso thread puo' riacquisirlo senza bloccarsi;
# resta comunque impossibile che DUE thread diversi siano dentro una chiamata mt5.* insieme.
_mt5_api_lock = threading.RLock()

# MISURATO DAL VIVO (3 dicembre 2026, 13:40): il ponte smetteva di rispondere PERFINO a /health,
# che pure non aspetta MT5. netstat: decine di connessioni CLOSE_WAIT sulla porta 8000. Causa:
# FastAPI esegue le rotte `def` in un gruppo FISSO di thread (~40). Qui sotto ogni chiamata mt5.*
# aspettava il lock SENZA LIMITE: bastava una sola chiamata appesa (il primo initialize() dopo
# l'avvio del terminale e' stato misurato a 33 s, e puo' durare di piu') perche' il polling
# dell'app (/positions, /orders, /account piu' volte al secondo) riempisse tutti i thread in coda
# sul lock. Senza thread liberi nessuna richiesta riceveva risposta: il launcher restava su
# "Sto avviando", il login su "connessione bridge MT5 in corso", e il custode, non avendo
# risposta da /health, riavviava tutto ogni 2 minuti, con altri initialize() che si sommavano.
# CURA: si aspetta il lock al massimo _MT5_LOCK_ATTESA_MAX_S, poi si rinuncia con Mt5Occupato
# PRIMA di toccare il terminale (quindi e' sempre sicuro, anche per gli ordini: non parte niente).
# La richiesta fallisce in fretta e il thread torna libero; il prossimo polling riprova.
_MT5_LOCK_ATTESA_MAX_S = 8


class Mt5Occupato(RuntimeError):
    """Il terminale MT5 e' impegnato da un'altra chiamata da troppo tempo: questa non e' partita."""


class _Mt5LockingProxy:
    """Involucro attorno al modulo MetaTrader5: ogni funzione che espone viene chiamata sotto
    _mt5_api_lock, cosi' nessuna chiamata al terminale MT5 puo' mai partire in parallelo con
    un'altra, da qualunque punto del ponte arrivi. Le costanti (interi, stringhe) passano senza
    lock: non toccano il terminale e non hanno bisogno di essere serializzate."""

    def __init__(self, modulo_vero):
        object.__setattr__(self, "_modulo_vero", modulo_vero)

    def __getattr__(self, nome):
        valore = getattr(object.__getattribute__(self, "_modulo_vero"), nome)
        if callable(valore):
            def _chiamata_serializzata(*args, **kwargs):
                # Tetto sull'attesa: vedi _MT5_LOCK_ATTESA_MAX_S sopra. RLock: lo stesso thread
                # che lo tiene gia' (es. il ripristino) lo riprende subito, senza attendere.
                if not _mt5_api_lock.acquire(timeout=_MT5_LOCK_ATTESA_MAX_S):
                    raise Mt5Occupato(
                        "MT5 occupato da un'altra operazione da oltre %d s: %s non eseguita"
                        % (_MT5_LOCK_ATTESA_MAX_S, nome))
                try:
                    # NON INOLTRARE MAI **kwargs VUOTO (3 dicembre 2026, MISURATO): con Python 3.14 la libreria
                    # MetaTrader5 rifiuta order_check/order_send chiamate come f(*args, **{}) con -2 'Unnamed
                    # arguments not allowed' - e' il "canale ordini rotto" visto per giorni, NON un guasto del
                    # processo. f(*args) senza kwargs funziona. Test: laboratorio/ponte/test_kwargs_vuoti_mt5.py.
                    return valore(*args, **kwargs) if kwargs else valore(*args)
                finally:
                    _mt5_api_lock.release()
            _chiamata_serializzata.__name__ = getattr(valore, "__name__", nome)
            return _chiamata_serializzata
        return valore

    def __setattr__(self, nome, valore):
        setattr(object.__getattribute__(self, "_modulo_vero"), nome, valore)

    def __delattr__(self, nome):
        # TROVATO IN CI (3 dicembre 2026): senza questo, il monkeypatch.setattr(bridge.mt5, ...,
        # raising=False) dei test funziona all'avvio ma il teardown di pytest, per togliere un
        # attributo che prima non esisteva sul modulo vero, chiama delattr(bridge.mt5, nome).
        # Senza un __delattr__ che inoltri, Python usa quello di default (object.__delattr__),
        # che cerca l'attributo SUL PROXY stesso (mai impostato li', _setattr__ lo scrive solo
        # sul modulo vero) e fallisce con AttributeError - rompendo il test SUCCESSIVO, non
        # quello che ha fatto il monkeypatch. Stesso schema di __setattr__ sopra.
        delattr(object.__getattribute__(self, "_modulo_vero"), nome)

    def __bool__(self):
        return bool(object.__getattribute__(self, "_modulo_vero"))


mt5 = _Mt5LockingProxy(mt5)
# Chi e' "il PC" e chi no, per tutti e tre i servizi (vedi il blocco ACCESSO DA ALTRI DISPOSITIVI).
# Import OBBLIGATORIO: se manca, il servizio non parte - meglio che partire senza controllo.
import accesso_condiviso as _accesso

# ===================== LOG SU FILE QUANDO NON C'È UNA CONSOLE (modalità --windowed) =====
# PyInstaller compilato con --windowed (nessuna finestra nera: vedi build_exe.bat) imposta
# sys.stdout e sys.stderr a None quando il programma non è lanciato da un terminale — un
# qualsiasi print()/log successivo altrimenti farebbe crashare l'intero servizio con
# "AttributeError: 'NoneType' object has no attribute 'write'". Li rediriggiamo su un file
# di log accanto all'eseguibile: resta uno strumento di diagnostica anche senza finestra
# visibile, coerente col comportamento richiesto (servizio invisibile in background, mai
# una finestra che l'utente possa vedere o dover gestire).
# UN TETTO AL LOG, E LA CHIAVE FUORI DAL DISCO.
#
# MISURATO sul computer del proprietario (6 novembre 2026): ForexBacktestLAB.log era arrivato a
# 91 MB e 1.023.510 righe. Il file si apriva in append e non veniva MAI ruotato, quindi cresceva
# per sempre: su un disco con poco spazio libero e' una cosa che prima o poi ferma l'applicazione,
# e per diagnosticare un difetto un file da 91 MB e' inutilizzabile.
#
# CHE COSA C'ERA DENTRO, contato invece che immaginato:
#     /positions        ~295.000 righe
#     /orders           ~286.000
#     /account          ~279.000
#     /health            ~29.000
#     /account_history   ~17.000
# cioe' l'88% del file era il NOSTRO polling RIUSCITO: l'app interroga MT5 tre volte al secondo e
# uvicorn scrive una riga per ogni chiamata. Il disturbo esterno che bussava su /v1/models era
# l'1%: zittire quello non avrebbe risolto niente. (L'avevo dato per colpevole a occhio, e la
# misura mi ha smentito: e' il motivo per cui in questo progetto si conta prima di curare.)
#
# E UNA COSA PIU' SERIA: in circa 250.000 di quelle righe compariva "?chiave=..." in chiaro, cioe'
# la chiave condivisa del ponte scritta su disco. Un log non e' il posto di una chiave.
#
# LA CURA STA ALL'ULTIMO CANCELLO - la scrittura del file - e non nei logger di uvicorn: uvicorn
# riconfigura il logging da se' quando parte (dictConfig), e un filtro messo sui suoi logger
# potrebbe venire spazzato via senza che nessuno se ne accorga. Qui invece passa TUTTO quello che
# finisce nel file, da qualunque libreria, e non c'e' modo di rompere uvicorn.
# Tre regole, in ordine:
#   1. la chiave diventa "chiave=***" SEMPRE, anche sulle righe che si tengono;
#   2. le righe del polling RIUSCITO (2xx/304 su quelle rotte) non si scrivono. Gli errori SI':
#      4xx e 5xx sono esattamente cio' che si va a cercare quando qualcosa si rompe;
#   3. oltre il tetto il file si ruota tenendo UNA copia precedente (.1): c'e' sempre un pezzo di
#      storia, ma lo spazio occupato ha un massimo.
_LOG_MAX_BYTE = 5 * 1024 * 1024          # 5 MB, piu' la copia .1: al massimo ~10 MB in tutto
_LOG_RE_CHIAVE = re.compile(r"([?&]chiave=)[^&\s\"]+")
# Riga di accesso di uvicorn: '... "GET /positions HTTP/1.1" 200 OK'. Si scarta SOLO se la rotta e'
# una di quelle ad alta frequenza E l'esito e' buono.
_LOG_RE_RUMORE = re.compile(
    r"\"(?:GET|POST|HEAD) /(?:positions|orders|account|account_history|health|news|v1/models)\b[^\"]*\""
    r"\s+(?:2\d\d|304)\b"
)


class _LogConTetto(object):
    """Il file di log con la chiave mascherata, il polling riuscito tolto e un tetto di spazio.

    Finisce in sys.stdout e sys.stderr, quindi deve comportarsi come il file che sostituisce:
    tutto cio' che non e' ridefinito qui viene delegato al file vero (encoding, isatty, fileno...).
    Non solleva MAI: un log che fa crashare il servizio e' peggio di nessun log."""

    def __init__(self, percorso):
        self._percorso = percorso
        self._resto = ""
        self._fh = open(percorso, "a", buffering=1, encoding="utf-8", errors="replace")
        try:
            self._scritti = os.path.getsize(percorso)
        except Exception:
            self._scritti = 0

    def __getattr__(self, nome):
        # Attenzione: __getattr__ viene chiamato solo per cio' che non esiste sull'oggetto, quindi
        # self._fh (impostato in __init__) non ci passa e non si crea una ricorsione.
        return getattr(self._fh, nome)

    def _ruota(self):
        """Chiude, sposta su .1 (sovrascrivendo la .1 precedente) e riapre vuoto. Su Windows un
        file aperto non si puo' rinominare: per questo si chiude prima."""
        try:
            self._fh.close()
        except Exception:
            pass
        try:
            vecchio = self._percorso + ".1"
            if os.path.exists(vecchio):
                os.remove(vecchio)
            os.replace(self._percorso, vecchio)
        except Exception:
            pass
        try:
            self._fh = open(self._percorso, "a", buffering=1, encoding="utf-8", errors="replace")
            self._scritti = 0
            self._fh.write("--- log ruotato: la parte precedente sta in ForexBacktestLAB.log.1 ---\n")
        except Exception:
            pass

    def write(self, testo):
        try:
            if not testo:
                return 0
            # Le righe arrivano anche a pezzi (prima il messaggio, poi il terminatore): si decide
            # per RIGA INTERA, altrimenti si scarterebbe mezzo messaggio e il file diventerebbe
            # illeggibile proprio quando serve.
            self._resto += testo
            if "\n" not in self._resto:
                return len(testo)
            pezzi = self._resto.split("\n")
            self._resto = pezzi.pop()
            tenute = []
            for riga in pezzi:
                riga = _LOG_RE_CHIAVE.sub(r"\1***", riga)
                if _LOG_RE_RUMORE.search(riga):
                    continue
                tenute.append(riga)
            if tenute:
                blocco = "\n".join(tenute) + "\n"
                self._fh.write(blocco)
                self._scritti += len(blocco)
                if self._scritti >= _LOG_MAX_BYTE:
                    self._ruota()
            return len(testo)
        except Exception:
            return len(testo or "")

    def flush(self):
        try:
            self._fh.flush()
        except Exception:
            pass


_LOG_FILE_PATH = None
if getattr(sys, "frozen", False) and sys.stdout is None:
    try:
        _LOG_FILE_PATH = os.path.join(os.path.dirname(sys.executable), "ForexBacktestLAB.log")
        _log_fh = _LogConTetto(_LOG_FILE_PATH)
        sys.stdout = _log_fh
        sys.stderr = _log_fh
    except Exception:
        # Nessun posto scrivibile per il log (permessi, disco pieno...): meglio un "pozzo"
        # che assorbe ogni print() senza mai far crashare il servizio per questo.
        import io
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        _LOG_FILE_PATH = None

# ===================== LOG PERSISTENTE SU DISCO (bridge.log) =====================
_BRIDGE_LOG_PATH = os.path.join(
    os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
    else os.path.dirname(os.path.abspath(__file__)),
    "bridge.log",
)


def _log_bridge(msg):
    """Scrive su bridge.log (best-effort) E fa il print. Mai sollevare."""
    try:
        with open(_BRIDGE_LOG_PATH, "a", encoding="utf-8", errors="replace") as _f:
            _f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
            _f.flush()
    except Exception:
        pass
    try:
        print(msg)
    except Exception:
        pass


def _installa_excepthook_bridge():
    try:
        import traceback as _tb

        def _hook(exc_type, exc_value, exc_tb):
            try:
                _log_bridge("ECCEZIONE NON GESTITA: " + "".join(_tb.format_exception(exc_type, exc_value, exc_tb)))
            except Exception:
                pass
            try:
                sys.__excepthook__(exc_type, exc_value, exc_tb)
            except Exception:
                pass

        sys.excepthook = _hook

        def _thread_hook(args):
            try:
                _log_bridge("ECCEZIONE IN THREAD %s: %s" % (getattr(args, "thread", "?"), getattr(args, "exc_value", "?")))
                _log_bridge("".join(_tb.format_exception(args.exc_type, args.exc_value, args.exc_traceback)))
            except Exception:
                pass

        threading.excepthook = _thread_hook
    except Exception:
        pass


# ===================== FASE 4: LETTURA DEI SEGNALI (dal ponte segnali, porta 8769) ==========
# Il ponte ordini non decide ancora da solo, ma da oggi PUO' vedere i segnali: si collega al
# WebSocket del ponte segnali (che e' suo figlio, lo ha avviato lui) come fa la pagina, e ne
# tiene l'ultimo arrivato. Senza questo, la "decisione nel ponte" non avrebbe niente da decidere.
#
# Scelte, e perche':
#   - canale UNICO: /ws/segnali, lo stesso della pagina. Un canale apposta per il ponte sarebbe
#     un secondo posto dove i segnali si possono guastare da soli;
#   - la riconnessione ci pensa un sonno di 5 secondi: se il ponte segnali non e' ancora su
#     (parte dopo), si riprova invece di morire;
#   - MAI bloccare l'ordine: se il canale segnali non c'e', il ponte continua a eseguire gli
#     ordini che la pagina manda. I segnali in piu' non sono un permesso di smettere di lavorare.
_PORTA_SEGNALI_LETTA = 8769
_ultimo_segnale_ricevuto: Optional[dict] = None
_ws_segnali_task = None


def _ultimo_segnale() -> Optional[dict]:
    """L'ultimo segnale arrivato dal ponte segnali, o None se non ne e' arrivato nessuno."""
    return _ultimo_segnale_ricevuto


def _segnala_segnale(seg: dict) -> None:
    """Punto unico dove un segnale entra nel ponte ordini. Oggi lo mette da parte e basta;
    quando entrera' la decisione, sara' qui che decidera' cosa farne.

    Il filtro "e' davvero un segnale?" sta QUI e non nel ciclo, per una ragione secca: questo e'
    l'unica porta da cui i segnali entrano. Se il controllo stesse solo nel ciclo, la prossima
    cosa che chiama `_segnala_segnale` - un endpoint, la Fase 5, un ritardo - potrebbe passare un
    messaggio di servizio (un ack, un "ultimo_id") e farlo diventare un ordine. Trovato dal test
    il 31 ottobre 2026: `_segnala_segnale({"azione": "ultimo_id"})` veniva accolto come segnale.
    """
    global _ultimo_segnale_ricevuto
    if not isinstance(seg, dict):
        return
    if not (seg.get("strumento") or seg.get("direzione")):
        return
    _ultimo_segnale_ricevuto = seg
    try:
        _log_bridge("[Segnali] arrivato: " + str(seg.get("strumento")) + " " + str(seg.get("direzione")))
    except Exception:
        pass


async def _ascolta_segnali_loop() -> None:
    """Si collega al WebSocket dei segnali e rilegge l'ultimo id dopo ogni messaggio, come fa
    la pagina: senza, un ricollegamento perderebbe gli ultimi segnali gia' valutati."""
    import json as _json
    import websockets

    while True:
        try:
            uri = "ws://127.0.0.1:%d/ws/segnali" % _PORTA_SEGNALI_LETTA
            async with websockets.connect(uri, open_timeout=3) as ws:
                try:
                    _log_bridge("[Segnali] canale collegato sulla porta %d" % _PORTA_SEGNALI_LETTA)
                except Exception:
                    pass
                while True:
                    grezzo = await ws.recv()
                    try:
                        m = _json.loads(grezzo)
                    except Exception:
                        continue
                    if not isinstance(m, dict):
                        continue
                    seg = m.get("segnale") or m.get("signal") or m
                    if isinstance(seg, dict) and (seg.get("strumento") or seg.get("direzione")):
                        _segnala_segnale(seg)
                    try:
                        if m.get("id") is not None:
                            await ws.send(_json.dumps({"ultimo_id": m.get("id")}))
                    except Exception:
                        pass
        except Exception:
            # Canale non ancora su, o caduto: si riprova. Non e' un errore da gridare, il ponte
            # segnali parte DOPO questo processo.
            await asyncio.sleep(5)


def _avvia_ascolto_segnali() -> None:
    """Best-effort: se il canale non si apre, il ponte lavora lo stesso.

    Perche' un THREAD e non `asyncio.ensure_future`: questa funzione viene chiamata dal blocco
    principale, che e' sincrono - non c'e' nessun event loop in giro - e `ensure_future` senza
    loop attivo solleva "no running event loop". Cioe' l'ascolto non sarebbe partito MAI, e
    l'errore sarebbe finito nel log senza che nessuno lo vedesse. Un thread con il suo loop
    funziona da qualunque punto chiami, sincrono o asincrono che sia.
    """
    global _ws_segnali_task
    if _ws_segnali_task is not None:
        return
    try:
        _ws_segnali_task = threading.Thread(
            target=lambda: asyncio.run(_ascolta_segnali_loop()),
            name="fbl-lettura-segnali", daemon=True)
        _ws_segnali_task.start()
    except Exception as e:
        _ws_segnali_task = None
        try:
            _log_bridge("[Segnali] ascolto non avviato (non bloccante): %s" % e)
        except Exception:
            pass


def _ferma_ascolto_segnali() -> None:
    """Il thread e' daemon e il loop gira per sempre: "fermarlo" significa togliere il riferimento
    e lasciare che il processo esca. Non si tocca l'event loop da qui - chiamare cancel() su un
    task che gira su un altro loop e' il modo piu' rapido per far cadere il ponte."""
    global _ws_segnali_task
    _ws_segnali_task = None

_installta = _installa_excepthook_bridge()

# ===================== AUTOTRADING DISATTIVATO AL CAMBIO CONTO =====================
# Comportamento del TERMINALE MT5 stesso (non un bug nostro, non c'è modo di disattivarlo via
# API): ogni volta che mt5.login() cambia l'account attivo su un terminale già avviato, MT5
# spegne da solo il pulsante "AutoTrading"/"Trading algoritmico" nella barra degli strumenti,
# per sicurezza — così un EA/script non continua a operare subito su un conto diverso da quello
# per cui l'avevi attivato, senza che un umano lo confermi di nuovo. Il pacchetto Python
# MetaTrader5 non espone NESSUNA funzione per riaccenderlo (mt5.terminal_info().trade_allowed è
# di sola lettura): l'unico modo "ufficiale" è cliccare il pulsante a mano (o premere Ctrl+E) nel
# terminale, dopo ogni switch di conto.
# Qui sotto un tentativo BEST-EFFORT di farlo comunque in automatico, inviando quella stessa
# scorciatoia (Ctrl+E) alla finestra del terminale via pywinauto — SOLO se al momento risulta
# davvero spento (mai un tocco se è già acceso, per non rischiare di spegnerlo per errore).
# Limiti onesti: funziona solo su Windows (il terminale desktop MT5 esiste solo lì), richiede
# "pip install pywinauto", e dipende dal titolo della finestra del terminale (deve contenere
# "MetaTrader 5" — vero per la stragrande maggioranza dei broker, ma non garantito per tutti) e
# dal fatto che quella finestra sia raggiungibile/attivabile su questo desktop in questo momento
# (es. non minimizzata in modo anomalo, nessun'altra finestra modale sopra). Se qualcosa non va,
# NON blocca /connect: la connessione resta comunque valida, e /connect segnala sempre nella
# risposta se il trading algoritmico risulta acceso o ancora spento, così l'app può dirlo chiaro
# invece di dare per scontato che sia andato tutto bene.
def _try_reenable_autotrading():
    """Ritorna None se non c'era nulla da fare (già acceso) o se il tentativo è stato inviato
    senza errori, altrimenti una stringa che spiega ESATTAMENTE dove si è fermato — niente più
    fallimenti silenziosi: /connect la restituisce all'app così il motivo si vede subito nella
    barra di stato, invece di dover indovinare (vedi anche test_autotrading.py per un giro di
    diagnosi più dettagliato, finestra per finestra)."""
    try:
        term = mt5.terminal_info()
        if term is None:
            return "terminal_info() non disponibile (nessun terminale collegato?)"
        if term.trade_allowed:
            return None  # già acceso: non tocchiamo nulla
    except Exception as e:
        return f"errore leggendo terminal_info(): {e}"

    try:
        import pywinauto  # noqa: F401
    except Exception as e:
        return f"pywinauto non installato/non importabile ({e}) — esegui: pip install pywinauto"

    try:
        from pywinauto import Desktop
        windows = Desktop(backend="win32").windows()
        if len(windows) == 0:
            return ("0 finestre di primo livello viste in assoluto — questo bridge gira quasi "
                    "certamente in una sessione/window station diversa da quella del desktop dove "
                    "vedi MT5 (es. avviato come servizio Windows, da Attività pianificate, o in una "
                    "sessione Remote Desktop disconnessa): da lì MT5 non è raggiungibile in nessun "
                    "modo. Avvia il bridge in un prompt dei comandi/PowerShell aperto DIRETTAMENTE "
                    "sul desktop dove vedi il terminale.")
        titles_seen = []
        target = None
        for w in windows:
            try:
                title = w.window_text()
            except Exception:
                title = ""
            try:
                cls = w.class_name()
            except Exception:
                cls = ""
            if title:
                titles_seen.append(title)
            # Cerchiamo sia nel titolo sia nel nome-classe: il nome-classe di MT5 di solito
            # contiene "MetaQuotes"/"MetaTrader" ed è spesso leggibile anche quando Windows (UIPI)
            # blocca la lettura del TITOLO per una finestra con privilegi diversi dai nostri.
            hay = f"{title} {cls}".lower()
            if "metatrader" in hay or "metaquotes" in hay:
                target = w
                break
        if target is None:
            shown = "; ".join(titles_seen[:12]) if titles_seen else "(nessuna finestra con titolo leggibile)"
            return (f"nessuna finestra riconoscibile come MT5 (né per titolo né per nome-classe) — "
                    f"finestre CON titolo leggibile viste ora: {shown}. Se MT5 è aperto ma non "
                    f"compare nemmeno come finestra a titolo vuoto, il sospetto principale è un "
                    f"conflitto di privilegi (MT5 come Amministratore, questo bridge no, o "
                    f"viceversa): esegui anche il bridge con lo stesso livello di MT5.")
    except Exception as e:
        return f"errore enumerando le finestre: {e}"

    try:
        target.set_focus()
    except Exception as e:
        return (f"set_focus() sulla finestra MT5 fallito: {e} — causa più comune: MT5 gira come "
                f"Amministratore mentre questo bridge no (o viceversa); Windows blocca l'invio di "
                f"tasti tra processi con privilegi diversi. Prova ad avviare ANCHE il bridge come "
                f"Amministratore.")

    try:
        target.type_keys("^e")
    except Exception as e:
        return f"type_keys('^e') fallito: {e}"

    return None  # inviato senza eccezioni: il chiamante rilegge subito trade_allowed per conferma


def _finestra_mt5():
    """La finestra del terminale MT5, o None. Stessa ricerca usata per il trading algoritmico:
    si guarda sia il TITOLO sia il NOME-CLASSE, perche' Windows a volte nasconde il titolo di una
    finestra che gira con privilegi diversi dai nostri, mentre il nome-classe resta leggibile."""
    try:
        from pywinauto import Desktop
        for w in Desktop(backend="win32").windows():
            try:
                titolo = w.window_text()
            except Exception:
                titolo = ""
            try:
                classe = w.class_name()
            except Exception:
                classe = ""
            testo = f"{titolo} {classe}".lower()
            if "metatrader" in testo or "metaquotes" in testo:
                return w
    except Exception:
        return None
    return None


def riduci_terminale_a_icona():
    """RICHIESTO dal proprietario: "quando ci si collega all'account MT5, e anche quando si passa da
    un account all'altro, non deve aprirsi ogni volta il terminale a tutto schermo: forziamolo
    ridotto a icona, cosi' resta nascosto e lavora in background".

    Il terminale DEVE restare aperto - e' lui che esegue gli ordini, il pacchetto Python ci parla
    soltanto - ma non deve prendersi lo schermo. Qui lo si manda giu' nella barra delle
    applicazioni, nient'altro.

    Ritorna None se e' andata, altrimenti una stringa che dice dove si e' fermata: come per il
    trading algoritmico, un tentativo che non riesce NON deve far fallire il collegamento - al
    massimo la finestra resta aperta, che e' esattamente com'era prima.
    """
    try:
        import pywinauto  # noqa: F401
    except Exception as e:
        return f"pywinauto non installato ({e}): la finestra resta come l'ha aperta MT5"
    w = _finestra_mt5()
    if w is None:
        return "nessuna finestra riconoscibile come MT5 da ridurre a icona"
    try:
        # Gia' ridotta: non si tocca. Rifarlo su una finestra gia' giu' su alcuni sistemi la
        # riporta su, che e' l'opposto di quello che serve.
        if hasattr(w, "is_minimized") and w.is_minimized():
            return None
    except Exception:
        pass
    try:
        w.minimize()
        return None
    except Exception as e:
        return f"minimize() sulla finestra MT5 non riuscito: {e}"


# ===================== CHIUSURA COMPLETA ALLA DISCONNESSIONE/CHIUSURA PAGINA =====================
# Richiesto esplicitamente: "non è un'app, è un servizio" — quando l'utente disconnette (pulsante
# Disconnetti) o chiude semplicemente la pagina app.html, deve sparire TUTTO: la sessione IPC con
# MT5 (già gestita da mt5.shutdown(), sotto), la FINESTRA del terminale MT5 stesso, e questo stesso
# processo bridge — niente lasciato acceso in background che l'utente debba notare o richiudere lui.
#
# ATTENZIONE — onestamente, questa è l'azione più aggressiva di tutto il file: MT5 è un programma
# di terze parti che l'utente potrebbe avere aperto ANCHE per altro (altri grafici, script/EA in
# esecuzione, un altro conto). .close() invia un WM_CLOSE "gentile" — lo stesso della X in alto a
# destra: se MT5 ha qualcosa da salvare può mostrare un suo popup e restare aperto — mai un kill
# forzato, ma resta comunque una chiusura che l'utente non ha chiesto in quell'istante specifico,
# solo perché ha cliccato "Disconnetti" o chiuso una scheda del browser. Fallisce sempre in
# silenzio: la disconnessione IPC sopra è già avvenuta ed è la parte che conta davvero.
def _try_close_mt5_terminal():
    try:
        from pywinauto import Desktop
        for w in Desktop(backend="win32").windows():
            try:
                title = w.window_text()
            except Exception:
                title = ""
            try:
                cls = w.class_name()
            except Exception:
                cls = ""
            hay = f"{title} {cls}".lower()
            if "metatrader" in hay or "metaquotes" in hay:
                try:
                    w.close()
                except Exception:
                    pass
    except Exception:
        pass  # pywinauto assente/altro problema: non deve mai far fallire /disconnect per questo
    # BUG RISOLTO ("disconnettersi da MT5 mi slogga dall'account ma non chiude davvero il
    # terminale/l'applicazione"): il .close() "gentile" sopra dipende da pywinauto e dal
    # RICONOSCERE la finestra giusta dal suo titolo/classe — se pywinauto manca nell'eseguibile,
    # se il terminale del broker usa un titolo senza "MetaTrader"/"MetaQuotes" (rebranding), o se
    # .close() viene semplicemente ignorato dal terminale, la finestra restava aperta: l'unico
    # effetto visibile era mt5.shutdown() che chiude la sessione IPC (il terminale appare quindi
    # "sloggato", ma la sua finestra resta lì). Come richiesto esplicitamente, la disconnessione
    # deve chiudere DAVVERO tutto: qui sotto un secondo tentativo, con un breve respiro prima per
    # dare tempo alla chiusura gentile di completarsi da sola (così un terminale che si stava già
    # chiudendo non viene interrotto a metà inutilmente).
    time.sleep(1.0)
    # Preferito: chiusura PRECISA per percorso completo (mt5_terminal_exe_path, catturato in
    # /connect da terminal_info().path) — termina solo il processo del terminale a cui questo
    # bridge si è davvero connesso, senza toccare un eventuale ALTRO terminale MT5 che l'utente
    # avesse aperto per un motivo diverso (stesso identico rischio già segnalato sopra per .close(),
    # qui evitato con Stop-Process filtrato per Path invece che un taskkill "alla cieca" per nome).
    closed_precisely = False
    if mt5_terminal_exe_path:
        try:
            escaped_path = mt5_terminal_exe_path.replace("'", "''")
            ps_cmd = (
                f"Get-Process | Where-Object {{ $_.Path -eq '{escaped_path}' }} "
                f"| Stop-Process -Force"
            )
            r = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_cmd],
                capture_output=True,
                timeout=8,
            )
            closed_precisely = r.returncode == 0
        except Exception:
            pass
    if not closed_precisely:
        # Ultimo ripiego, meno preciso: nessun percorso noto (es. bridge riavviato dopo /connect,
        # o PowerShell non disponibile) — termina QUALUNQUE terminal64.exe/terminal.exe in
        # esecuzione sul PC. Onestamente: questo PUÒ chiudere anche un altro terminale MT5 aperto
        # dall'utente per un motivo diverso — usato solo quando la chiusura precisa sopra non è
        # stata possibile, mai come primo tentativo.
        for exe_name in ("terminal64.exe", "terminal.exe"):
            try:
                subprocess.run(
                    ["taskkill", "/IM", exe_name, "/F"],
                    capture_output=True,
                    timeout=5,
                )
            except Exception:
                pass  # nessun processo con quel nome, taskkill assente, o altro: mai far fallire /disconnect per questo


# ===================== SPEGNIMENTO CON GRAZIA =====================
#
# SEGNALATO dal proprietario, due volte: «ogni minimo aggiornamento io devo sempre riavviare
# l'applicazione e il pacchetto di installazione per poter continuare a inviare ordini, ricevere
# segnali eccetera. Questo non puo' succedere, perche' se effettuo un aggiornamento e non sono a
# casa, non posso avviare il pacchetto sul PC».
#
# LA CAUSA, e non erano i test. L'app, uscendo, manda un beacon a /disconnect, e /disconnect
# spegne MT5, il terminale, il processo dei dati e questo stesso processo. Ma l'evento del browser
# che fa partire quel beacon ('pagehide') scatta ANCHE per una semplice ricarica: aggiornare la
# pagina era indistinguibile dal chiuderla. Il commento in app.html lo dichiarava perfino come
# «limite onesto, non aggirabile lato browser» - ed e' vero che dal browser non si distingue, ma
# la decisione non va presa li': va presa QUI, dove si puo' aspettare e vedere se qualcuno torna.
#
# LA REGOLA: «la pagina e' andata via» non vuol dire «spegniti». Si avvia un conto alla rovescia;
# se un client torna a farsi vedere - e una ricarica torna in un paio di secondi - lo spegnimento
# si ANNULLA. Se invece la pagina e' stata chiusa per davvero, nessuno torna e allo scadere si
# spegne tutto come prima: nessun processo lasciato acceso a sua insaputa, che era il motivo per
# cui questo spegnimento era stato chiesto.
#
# COMPATIBILITA' NELLE DUE DIREZIONI, di proposito: la grazia si chiede con `?grazia=1`, quindi
# un'app vecchia con un ponte nuovo si comporta come sempre (spegnimento immediato), e un'app
# nuova con un ponte vecchio pure (il parametro viene ignorato). Nessuna delle due combinazioni
# si rompe mentre gli aggiornamenti si rincorrono.
SECONDI_DI_GRAZIA = 90
_grazia_timer = None
_grazia_lock = threading.Lock()
_mt5_order_lock = threading.Lock()

# ===================== LOCK TRA PROCESSI CON mt5_feed_server.py (3 dicembre 2026 notte) =====
# MISURATO dal vivo: un ordine inviato in isolamento (nessun'altra richiesta a bridge.py nello
# stesso istante) falliva comunque con lo stesso errore MT5 incoerente ("Unnamed arguments not
# allowed"). Il lock _mt5_api_lock qui sopra protegge solo le chiamate FATTE DA bridge.py: non
# protegge da mt5_feed_server.py, un PROCESSO SEPARATO con una sua connessione MT5 indipendente
# (vedi il commento in testa a mt5_feed_server.py), che interroga il terminale per i prezzi ogni
# 150-250ms. I due processi condividono lo STESSO terminale MT5 sottostante: le chiamate
# dell'uno possono incepparsi con quelle dell'altro, esattamente come accadeva PRIMA del 2
# dicembre fra i thread DENTRO un solo processo (vedi _Mt5LockingProxy sopra) - stesso difetto
# noto del pacchetto Python di MetaTrader5, qui fra due processi invece che fra due thread.
#
# CURA: un file di lock, nella stessa cartella dove vive gia' mt5_credenziali.bin (stesso posto
# per entrambi gli eseguibili, frozen o no - vedi _cartella_dati_bot()). bridge.py lo crea
# appena prima di mandare un ordine vero (order_send) e lo toglie subito dopo; mt5_feed_server.py
# lo controlla prima di OGNI sua chiamata mt5.* e, se lo trova fresco, aspetta un istante invece
# di interrogare il terminale nello stesso momento. Niente IPC vero fra i due processi: solo un
# file, letto/scritto sul disco locale, che non richiede nessuna porta o rete in piu'.
# Percorso calcolato PIGRO (non al caricamento del modulo): _cartella_dati_bot() e' definita
# piu' sotto nel file e non esiste ancora a questo punto dell'esecuzione.
def _mt5_ordine_lock_file():
    return os.path.join(_cartella_dati_bot(), "_mt5_ordine_in_corso.lock")


def _mt5_ordine_lock_cross_processo():
    """Context manager: segnala a mt5_feed_server.py che un ordine vero sta per partire, cosi'
    non interroga il terminale nello stesso istante. Scrive e toglie SEMPRE il file, anche se
    l'invio solleva un'eccezione (try/finally)."""
    import contextlib

    @contextlib.contextmanager
    def _cm():
        percorso = _mt5_ordine_lock_file()
        try:
            with open(percorso, "w", encoding="utf-8") as f:
                f.write(str(time.time()))
        except OSError:
            pass  # il lock e' solo una cortesia verso l'altro processo: non deve bloccare l'ordine
        try:
            yield
        finally:
            try:
                os.remove(percorso)
            except OSError:
                pass
    return _cm()

# UNA SOLA FOTOGRAFIA PER TUTTE LE FINESTRE APERTE (15 novembre 2026).
#
# SEGNALATO dal proprietario (voce 9 delle finestre duplicate): «la chiusura e' gia' lenta di suo,
# e con duplicate aperte rallenta ancora di piu'. Le chiusure devono essere istantanee. Le
# duplicate non devono rallentare il sistema.»
#
# MISURATO il 15 novembre con tre pagine vere e un ponte finto che conta le richieste: OGNI
# finestra interroga il ponte per conto suo, una volta al secondo, su tre rotte diverse.
#     una finestra  ..... ~27 letture in 6 secondi
#     tre finestre  ..... ~83 letture in 6 secondi   (/positions 7 + /orders 7 + /account 7, a testa)
# Verso il terminale MT5 queste chiamate sono per natura seriali: una richiesta di chiusura
# mandata in mezzo a quel flusso si mette in coda dietro le letture delle altre finestre. Non e'
# la pagina a essere lenta - closeTrade() nella pagina misura 2,5 ms e non peggiora con le
# duplicate aperte - e' il ponte che sta rispondendo a tre finestre che chiedono la stessa cosa.
#
# LA CURA, tutta da questo lato: se piu' finestre chiedono la stessa fotografia nello stesso
# quarto di secondo, a MT5 si va UNA volta sola e la risposta si serve a tutte. Le finestre
# chiedono una volta al secondo, quindi un quarto di secondo di eta' non si vede: nessuna
# finestra riceve un dato piu' vecchio di quanto gia' riceverebbe fra due giri.
#
# PERCHE' NON SI E' TOLTA LA LETTURA ALLE DUPLICATE, che sarebbe la cura ovvia: le posizioni
# REALI del broker (mt5RealPositions, usata in 38 punti dell'app) NON viaggiano sul canale fra
# finestre, quindi una duplicata ha bisogno davvero della propria lettura. Toglierla vorrebbe
# dire cambiare il protocollo fra finestre e il percorso dei dati di un conto vero: troppo
# rischio per il guadagno, e comunque lascerebbe una duplicata cieca se si chiude la madre.
#
# SICUREZZA: dopo QUALUNQUE operazione di trading la fotografia si butta subito (vedi il filtro
# _foto_scade_dopo_le_operazioni). Vale anche quando l'operazione FALLISCE o resta con esito
# sconosciuto - e' proprio il caso in cui si vuole rileggere dal vivo.
_FOTO_TTL = 0.25
_foto_lock = threading.Lock()
_foto_dati = {}
_foto_epoca = 0


def _foto(nome, produci):
    """Chiama `produci()` al massimo una volta ogni _FOTO_TTL secondi, per tutti i chiamanti.

    Il lucchetto si tiene anche DURANTE la chiamata a MT5, di proposito: due finestre che
    arrivano insieme non devono fare due letture: la seconda aspetta la prima e si prende la
    stessa risposta. Verso MT5 sarebbero comunque state servite una dopo l'altra.
    """
    with _foto_lock:
        v = _foto_dati.get(nome)
        if v is not None and v[2] == _foto_epoca and (time.monotonic() - v[0]) < _FOTO_TTL:
            return v[1]
        valore = produci()
        _foto_dati[nome] = (time.monotonic(), valore, _foto_epoca)
        return valore


def _foto_scadi():
    """Butta tutte le fotografie: la prossima lettura torna a MT5 davvero."""
    global _foto_epoca
    with _foto_lock:
        _foto_epoca += 1
        _foto_dati.clear()


def _spegni_tutto_adesso():
    """Quello che /disconnect ha sempre fatto: MT5, terminale, processo dati, e questo processo."""
    global mt5_connected
    try:
        mt5.shutdown()
    except Exception:
        pass
    mt5_connected = False
    try:
        _try_close_mt5_terminal()
    except Exception:
        pass
    try:
        _ferma_custode_mt5_feed()  # PRIMA di spegnere il servizio, o il custode lo riaccende
    except Exception:
        pass
    try:
        _stop_mt5_feed_server()
    except Exception:
        pass
    try:
        _stop_mt5_order_worker()
    except Exception:
        pass
    print("[Ponte] Nessun client e' tornato: spengo MT5 e il servizio.")
    os._exit(0)


def _programma_spegnimento(secondi=SECONDI_DI_GRAZIA):
    global _grazia_timer
    with _grazia_lock:
        if _grazia_timer is not None:
            _grazia_timer.cancel()
        _grazia_timer = threading.Timer(secondi, _spegni_tutto_adesso)
        _grazia_timer.daemon = True
        _grazia_timer.start()
    print("[Ponte] La pagina e' andata via: spengo fra %d secondi, "
          "a meno che non torni qualcuno." % secondi)


def _annulla_spegnimento():
    """Chiamata a OGNI richiesta: se c'era uno spegnimento in attesa, qualcuno e' tornato."""
    global _grazia_timer
    with _grazia_lock:
        if _grazia_timer is None:
            return False
        _grazia_timer.cancel()
        _grazia_timer = None
    print("[Ponte] Un client e' tornato: spegnimento annullato, il collegamento MT5 resta.")
    return True


def spegnimento_in_attesa():
    """Solo per i test e per /health: c'e' un conto alla rovescia in corso?"""
    with _grazia_lock:
        return _grazia_timer is not None


app = FastAPI(title="Forex Backtest LAB — Bridge MT5")

# CORS aperto: l'app gira su GitHub Pages (dominio diverso da localhost), quindi il
# browser deve poter chiamare questo bridge da lì. In seguito si potrà restringere
# a solo l'origine reale dell'app, se si vuole irrigidire la sicurezza.
app.add_middleware(CORSMiddleware, **_accesso.opzioni_cors())   # vedi opzioni_cors(): rete privata


@app.middleware("http")
async def _foto_scade_dopo_le_operazioni(request: Request, call_next):
    """Dopo qualunque operazione di trading, la fotografia condivisa si butta.

    Sta QUI, in un posto solo, e non dentro le nove rotte che aprono, chiudono, modificano e
    annullano: una rotta nuova aggiunta domani e' coperta senza doversene ricordare. Si butta
    anche quando l'operazione e' fallita o e' rimasta con esito sconosciuto, che e' proprio il
    caso in cui bisogna rileggere dal vivo.
    """
    risposta = await call_next(request)
    try:
        if request.method != "GET" and request.url.path.startswith(("/order", "/position")):
            _foto_scadi()
    except Exception:
        pass
    return risposta


@app.middleware("http")
async def _torna_qualcuno(request: Request, call_next):
    # Il segnale di "la pagina e' tornata" non va inventato: e' una richiesta qualsiasi. L'app, a
    # pagina caricata, interroga /health e il resto entro un attimo. Si esclude solo la richiesta
    # di spegnimento stessa, che altrimenti annullerebbe il conto alla rovescia che sta chiedendo.
    if not request.url.path.rstrip("/").endswith("/disconnect"):
        _annulla_spegnimento()
    return await call_next(request)

# Stato minimo: sappiamo solo se siamo attualmente collegati a un terminale MT5.
mt5_connected = False
# IL CANALE "TRADING" PUO' GUASTARSI SENZA STACCARE IL CANALE "DATI" (3 dicembre 2026 notte).
#
# MISURATO DAL VIVO: con mt5_connected=True e account_info()/positions_get() che rispondono
# benissimo, order_send() di questo PROCESSO tornava SEMPRE None ("Unnamed arguments not
# allowed"), su qualunque richiesta - apertura, modifica SL, chiusura. Una connessione MT5
# NUOVA, in un processo Python appena avviato, eseguiva la STESSA richiesta al primo colpo.
# Anche rifare shutdown()+initialize()+login() DENTRO questo stesso processo (la cura di
# stanotte, mt5_connected=False forzato su esito ignoto) NON basta: riprovato dal vivo, lo
# stesso identico ordine e' tornato a fallire subito dopo un "ripristino" riuscito. La rottura
# e' quindi nel PROCESSO, non nella connessione che si puo' rifare al suo interno - serve
# l'unica cosa che nei due banchi di prova ha sempre funzionato: un processo NUOVO.
#
# _mt5_canale_trading_rotto lo segna una vera chiamata order_send() che torna None (non un
# rifiuto: quello e' un canale che FUNZIONA e dice no). /health lo verifica con un
# mt5.order_check() - stessa IPC di order_send, ma che NON esegue nessun ordine - e se e'
# ancora rotto risponde 503. Il proprietario ha GIA' autorizzato esplicitamente ("vai vai ti
# autorizzo", 1 dicembre 2026) il riavvio automatico di ForexBacktestLAB.exe quando /health
# risulta non rispondente (custode_processi.py, autorizza_riavvio_app=true): bastava che
# /health si accorgesse del guasto vero per far scattare una cura gia' pronta, gia' testata,
# gia' autorizzata - mai il terminale MT5, solo questo processo (vedi
# cervello/NON-INTERROMPERE-MAI-MT5.md: qui si restituisce un servizio che non esegue PIU'
# NESSUN ordine da solo, non se ne interrompe uno in corso).
_mt5_canale_trading_rotto = False
# Percorso completo (cartella + eseguibile) del terminale MT5 a cui siamo REALMENTE connessi ora,
# catturato in /connect da mt5.terminal_info().path appena il login riesce — usato da
# _try_close_mt5_terminal() per chiudere PRECISAMENTE quel processo (e nessun altro) alla
# disconnessione, invece di terminare "alla cieca" ogni terminal64.exe in esecuzione sul PC (che
# potrebbe chiudere anche un altro terminale MT5 aperto dall'utente per un motivo diverso).
mt5_terminal_exe_path = None


# ===================== SERVIRE L'APP (app.html + icone/manifest) =====================
# Aggiunto per l'installer distribuibile: prima bridge.py era SOLO un'API (il file
# app.html si apriva a parte, a doppio click o via un .bat separato). Ora bridge.py
# sa anche servire app.html e i suoi asset (manifest.json, icone, service worker) da
# solo, così un utente che scarica l'installer ottiene un'unica cosa che, avviata,
# apre direttamente il browser sulla app — niente doppio programma da capire.
# Questo NON cambia in nulla il flusso attuale "uvicorn bridge:app --reload" +
# app.html aperto via file:// (quel flusso resta identico a prima): è puro aggiunto.
def _app_base_dir():
    """Cartella da cui servire app.html e i suoi asset. Quando gira come .exe creato
    con PyInstaller, i file aggiunti con --add-data vengono estratti in una cartella
    temporanea indicata da sys._MEIPASS; in sviluppo (python bridge.py, o uvicorn
    bridge:app) è semplicemente la cartella di questo file .py."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


_BASE_DIR = _app_base_dir()
_APP_HTML_PATH = os.path.join(_BASE_DIR, "app.html")

# ===================== L'APP SI AGGIORNA DA SOLA, ANCHE APERTA DALL'ICONA =====================
#
# SEGNALATO dal proprietario piu' volte: «ogni aggiornamento non arriva», «dice che aggiorna e poi
# la versione non cambia», «devo reinstallare il pacchetto». E si vedeva anche di riflesso: mi ha
# segnalato come difetti tre cose che erano gia' state corrette e pubblicate.
#
# LA CAUSA, e non era il meccanismo web (quello e' fatto bene: updateViaCache:'none', controllo
# ogni mezz'ora, ricarica automatica se l'utente ha premuto Aggiorna). Era QUESTO file: aperta
# dall'icona, la pagina non viene dal sito - la serve il ponte, e la serviva da `sys._MEIPASS`,
# cioe' la cartella temporanea dove PyInstaller estrae i file CONGELATI DENTRO L'ESEGUIBILE al
# momento della compilazione. Quella copia non la cambia nessun aggiornamento web, per
# costruzione: l'unico modo di aggiornarla era reinstallare il Setup. Il service worker, il
# pannello Versione e il pulsante Aggiorna lavoravano tutti su un file immutabile.
#
# ADESSO: all'avvio il ponte scarica app.html e sw.js dal sito pubblicato in una cartella
# scrivibile, e serve quella copia se e' valida e piu' recente. Senza rete, o se il download non
# convince, resta la copia congelata: l'app parte sempre.
#
# TRE REGOLE, perche' un aggiornatore che sbaglia e' peggio di nessun aggiornatore:
#  1. LA COPPIA O NIENTE. app.html e sw.js si sostituiscono insieme: sw.js porta il numero di
#     versione che il pannello legge, quindi un app.html nuovo con un sw.js vecchio farebbe dire
#     all'app di essere vecchia e terrebbe acceso il pulsante Aggiorna per sempre - esattamente
#     il difetto segnalato, da un'altra porta.
#  2. MAI INDIETRO. Se la versione scaricata e' piu' VECCHIA di quella congelata, si tiene la
#     congelata: una rete che risponde con una copia vecchia (cache di un proxy) non deve
#     retrocedere l'applicazione di chi la usa.
#  3. SI CONTROLLA CHE SIA UN'APP. Un file da 200 byte che dice "404" ha HTTP 200 su certi
#     hosting: si accetta solo un app.html grande e chiuso da </html>, e un sw.js con CACHE_NAME.
SITO_APP = "https://pietro-santini.github.io/Forex-Backtest.LAB/"
_FILE_AGGIORNABILI = ("app.html", "sw.js", "login.html")


def _cartella_app_aggiornata():
    """Cartella scrivibile dove tenere la copia aggiornata. Accanto all'eseguibile quando si
    puo' (cosi' si vede, e si cancella a mano se qualcosa va storto), altrimenti nei dati
    locali dell'utente: Program Files e' di sola lettura per un utente normale."""
    candidate = []
    if getattr(sys, "frozen", False):
        candidate.append(os.path.join(os.path.dirname(sys.executable), "app_aggiornata"))
    candidate.append(os.path.join(os.environ.get("LOCALAPPDATA")
                                  or os.path.expanduser("~"),
                                  "ForexBacktestLAB", "app_aggiornata"))
    for c in candidate:
        try:
            os.makedirs(c, exist_ok=True)
            prova = os.path.join(c, ".prova")
            with open(prova, "w", encoding="utf-8") as f:
                f.write("ok")
            os.remove(prova)
            return c
        except Exception:
            continue
    return None


_CARTELLA_APP = _cartella_app_aggiornata()


def _versione_da_sw(testo):
    """Il numero di versione come lo scrive sw.js: forex-backtest-lab-v2.0.14 -> (2,0,14)."""
    import re
    m = re.search(r"forex-backtest-lab-v([0-9][0-9.]*)", testo or "")
    if not m:
        return None
    try:
        return tuple(int(x) for x in m.group(1).split("."))
    except Exception:
        return None


def _versione_di(cartella):
    try:
        with open(os.path.join(cartella, "sw.js"), encoding="utf-8") as f:
            return _versione_da_sw(f.read())
    except Exception:
        return None


def _versione_da_app_html(testo):
    """Estrae FBL_VERSIONE da app.html: const FBL_VERSIONE='2.2.12';"""
    import re
    m = re.search(r"const FBL_VERSIONE='([0-9][0-9.]*)", testo or "")
    if not m:
        return None
    try:
        return tuple(int(x) for x in m.group(1).split("."))
    except Exception:
        return None


def _versione_da_app_html_file(percorso_file):
    try:
        with open(percorso_file, encoding="utf-8") as f:
            return _versione_da_app_html(f.read())
    except Exception:
        return None


def _coppia_valida(cartella):
    """La cartella contiene un'app servibile? (regola 3, piu' la coppia completa)"""
    try:
        html = os.path.join(cartella, "app.html")
        swj = os.path.join(cartella, "sw.js")
        if not (os.path.exists(html) and os.path.exists(swj)):
            return False
        if os.path.getsize(html) < 500 * 1024:
            return False
        with open(html, encoding="utf-8", errors="ignore") as f:
            f.seek(max(0, os.path.getsize(html) - 4096))
            if "</html>" not in f.read():
                return False
        with open(swj, encoding="utf-8", errors="ignore") as f:
            if "CACHE_NAME" not in f.read():
                return False
        return True
    except Exception:
        return False


def percorso_app(nome):
    """Il file da servire: la copia aggiornata quando e' valida e non piu' vecchia di quella
    congelata, altrimenti la congelata. Chiamata a ogni richiesta: niente stato da invalidare."""
    base = os.path.join(_BASE_DIR, nome)
    if not _CARTELLA_APP or not _coppia_valida(_CARTELLA_APP):
        return base
    # NUOVA REGOLA: app.html e sw.js nella cartella aggiornata devono avere la STESSA
    # versione, altrimenti si serve dal congelato per evitare mismatch come
    # app.html v2.2.2 con sw.js v2.2.3 (misurato il 9 novembre 2026).
    v_app = _versione_da_app_html_file(os.path.join(_CARTELLA_APP, "app.html"))
    v_sw = _versione_di(_CARTELLA_APP)
    if v_app is not None and v_sw is not None and v_app != v_sw:
        return base  # coppia divisa: serve dal congelato
    nuova, vecchia = v_sw, _versione_di(_BASE_DIR)
    if nuova and vecchia and nuova < vecchia:
        return base                      # regola 2: mai indietro
    agg = os.path.join(_CARTELLA_APP, nome)
    return agg if os.path.exists(agg) else base


def scarica_app_aggiornata(timeout=20):
    """Scarica la coppia dal sito. Restituisce (esito, messaggio). Scrive solo se TUTTA la coppia
    e' arrivata ed e' valida: si scarica in file temporanei e si rinomina alla fine (regola 1)."""
    if not _CARTELLA_APP:
        return False, "nessuna cartella scrivibile per la copia aggiornata"
    temporanei = {}
    try:
        for nome in _FILE_AGGIORNABILI:
            req = urllib.request.Request(SITO_APP + nome,
                                         headers={"Cache-Control": "no-cache",
                                                  "Pragma": "no-cache"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if getattr(r, "status", 200) != 200:
                    return False, "%s: HTTP %s" % (nome, getattr(r, "status", "?"))
                dati = r.read()
            tmp = os.path.join(_CARTELLA_APP, nome + ".tmp")
            with open(tmp, "wb") as f:
                f.write(dati)
            temporanei[nome] = tmp
        # Validazione sui file temporanei, PRIMA di sostituire quelli buoni.
        prova = os.path.join(_CARTELLA_APP, ".prova_coppia")
        os.makedirs(prova, exist_ok=True)
        for nome, tmp in temporanei.items():
            os.replace(tmp, os.path.join(prova, nome))
        if not _coppia_valida(prova):
            return False, "la copia scaricata non sembra l'app (dimensione o contenuto)"
        scaricata = _versione_di(prova)
        congelata = _versione_di(_BASE_DIR)
        if scaricata and congelata and scaricata < congelata:
            return False, "dal sito e' arrivata la %s, piu' vecchia della %s installata: tengo quella installata" % (
                ".".join(map(str, scaricata)), ".".join(map(str, congelata)))
        for nome in _FILE_AGGIORNABILI:
            os.replace(os.path.join(prova, nome), os.path.join(_CARTELLA_APP, nome))
        try:
            os.rmdir(prova)
        except Exception:
            pass
        return True, "app aggiornata alla %s" % (".".join(map(str, scaricata)) if scaricata else "versione dal sito")
    except Exception as e:
        return False, "%s" % e
    finally:
        for tmp in temporanei.values():
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except Exception:
                pass


def _aggiorna_app_in_sottofondo():
    """All'avvio, in un thread a parte: il ponte deve partire subito anche senza rete."""
    ok, msg = scarica_app_aggiornata()
    print("[AppAggiornata] %s" % msg)


def versione_servita():
    """Che versione sta servendo il ponte, e da dove: lo dice /health, cosi' non si deve
    indovinare guardando lo schermo."""
    agg = bool(_CARTELLA_APP and _coppia_valida(_CARTELLA_APP))
    sorgente = _CARTELLA_APP if (agg and percorso_app("sw.js").startswith(str(_CARTELLA_APP))) else _BASE_DIR
    v = _versione_di(sorgente)
    return {
        "versione": ".".join(map(str, v)) if v else None,
        "da": "copia aggiornata" if sorgente == _CARTELLA_APP else "copia installata",
        "cartella_aggiornamenti": _CARTELLA_APP,
    }



# ===================== AVVIO AUTOMATICO DEL SERVIZIO DATI MT5 (mt5_feed_server.py) =====
# app.html, quando un conto MT5 è collegato, prende il grafico (storico+candela in corso) da un
# SECONDO servizio separato (mt5_feed_server.py, porta 8001) — tenuto apposta in un processo a
# parte da QUESTO bridge (che esegue gli ordini reali), così un bug nel canale dati ad alta
# frequenza non può mai toccare l'esecuzione ordini: vedi il commento in cima a
# mt5_feed_server.py per il motivo completo di questa separazione.
# Prima l'utente doveva avviarlo a mano in una seconda finestra: qui lo facciamo partire da soli,
# insieme a questo bridge, così l'esperienza resta "un solo programma" come per bridge.py stesso
# — SENZA fondere i due processi (restano due processi Windows separati anche così, l'isolamento
# non cambia, cambia solo CHI lo avvia). Attivo SOLO quando questo bridge gira come .exe
# installato o via "python bridge.py" diretto (lo stesso ramo `if __name__=="__main__"` più in
# fondo a questo file) — MAI con "uvicorn bridge:app --reload" in sviluppo, che non passa da lì:
# in quel caso resta il flusso manuale già documentato in mt5_feed_server.py.
_mt5_feed_proc = None


def _mt5_feed_server_exe_path():
    """Trova l'eseguibile del servizio dati MT5. Da .exe installato: è un secondo file
    (Mt5FeedServer.exe) installato ACCANTO a questo stesso .exe (non dentro _MEIPASS, che è solo
    l'estrazione temporanea dei dati di QUESTO bridge — vedi _app_base_dir) — creato dallo stesso
    build_exe.bat con una seconda chiamata a PyInstaller, vedi lì. In sviluppo, invece, è lo
    script .py stesso nella stessa cartella di bridge.py, lanciato con l'interprete Python
    corrente (sys.executable, in quel caso il vero python.exe)."""
    if getattr(sys, "frozen", False):
        candidate = os.path.join(os.path.dirname(sys.executable), "Mt5FeedServer.exe")
        return candidate if os.path.isfile(candidate) else None
    candidate = os.path.join(_BASE_DIR, "mt5_feed_server.py")
    return candidate if os.path.isfile(candidate) else None


def _spazza_cartelle_temporanee(budget_secondi=3.0):
    r"""Cancella le cartelle %TEMP%\_MEI* rimaste indietro da esecuzioni precedenti.

    PERCHE' ESISTONO. Gli eseguibili onefile scompattano i loro file in una cartella temporanea e
    la cancellano all'uscita: a farlo e' l'AVVIATORE, il processo padre. Fino al 11 novembre 2026
    la pulizia anti-orfano uccideva anche il proprio avviatore (taskkill per NOME), e quella
    cartella restava sul disco per sempre.
    MISURATE sul PC del proprietatore: 367 cartelle per 17,8 GB, con 20-40 nuove al giorno, su un
    disco con 39 GB liberi. Fermata la perdita alla radice, restano quelle vecchie: nessuno le
    cancella, e un disco pieno rallenta tutto il computer.

    PRUDENZA, perche' qui si cancella roba sul disco di qualcun altro:
      - la cartella di QUESTO processo non si tocca mai (sys._MEIPASS);
      - si saltano le cartelle toccate da meno di un'ora: potrebbero essere di un programma vivo;
      - se una cartella e' in uso Windows rifiuta, e noi tiriamo dritto senza lamentarci;
      - c'e' un budget di tempo: l'avvio non si blocca mai per fare pulizia.
    Torna (quante, quanti byte) per poterlo scrivere nel log e misurarlo in un banco."""
    import time as _time
    quante = 0
    byte = 0
    if os.name != "nt":
        return (0, 0)
    inizio = _time.monotonic()
    try:
        import shutil as _sh
        import tempfile as _tf
        base = _tf.gettempdir()
        mia = getattr(sys, "_MEIPASS", "")
        mia = os.path.normcase(os.path.abspath(mia)) if mia else ""
        for nome in os.listdir(base):
            if _time.monotonic() - inizio > budget_secondi:
                break
            if not nome.startswith("_MEI"):
                continue
            via = os.path.join(base, nome)
            if not os.path.isdir(via):
                continue
            if mia and os.path.normcase(os.path.abspath(via)) == mia:
                continue
            try:
                if _time.time() - os.path.getmtime(via) < 3600:
                    continue
            except OSError:
                continue
            peso = 0
            try:
                for radice, _dirs, file in os.walk(via):
                    for f in file:
                        try:
                            peso += os.path.getsize(os.path.join(radice, f))
                        except OSError:
                            pass
            except Exception:
                pass
            try:
                _sh.rmtree(via, ignore_errors=False)
                quante += 1
                byte += peso
            except Exception:
                pass   # in uso, permessi, o sparita mentre guardavamo: non e' un problema nostro
    except Exception:
        pass
    return (quante, byte)


def _pid_dei_nostri():
    """I PID VIVI dei nostri eseguibili, in questo istante.
    Serve a distinguere un ORFANO della sessione precedente da un figlio che abbiamo appena
    creato noi: una fotografia presa PRIMA di avviare i servizi contiene solo i primi."""
    vivi = set()
    if os.name != "nt":
        return vivi
    for exe_name in ("ForexBacktestLAB.exe", "Mt5FeedServer.exe", "SegnaliBridge.exe"):
        try:
            r = subprocess.run(
                ["tasklist", "/FI", f"IMAGENAME eq {exe_name}", "/FO", "CSV", "/NH"],
                capture_output=True, timeout=5, text=True,
            )
            for riga in (r.stdout or "").splitlines():
                parti = [p.strip().strip('"') for p in riga.split('","')]
                if len(parti) >= 2 and parti[0].lower().endswith(".exe"):
                    try:
                        vivi.add(int(parti[1]))
                    except ValueError:
                        pass
        except Exception:
            pass   # tasklist assente o altro: meglio una fotografia vuota che un avvio bloccato
    return vivi


def _kill_stale_instances(solo_pid=None, aspetta_porte=True):
    """BUG RISOLTO ("dopo aver aggiornato con l'installer, il freeze delle candele è ricomparso"):
    ForexBacktestLAB.exe si riavvia da solo ad OGNI accesso a Windows (chiave di registro in
    installer.iss) ed è anche lanciato una seconda volta subito dopo l'installazione ([Run] in
    installer.iss) — ma nessuno dei due punti uccideva mai un'istanza precedente ancora viva.
    Risultato reale osservato: l'utente aveva già un ForexBacktestLAB.exe (e il suo
    Mt5FeedServer.exe figlio) partito al login precedente, con dentro il codice VECCHIO
    (pre-fix); ha poi rieseguito l'installer, che ha sovrascritto i file su disco e rilanciato
    l'app — ma il processo NUOVO, con il codice aggiornato, trovava le porte 8000/8001 già
    occupate, falliva il bind (vedi "[Errno 10048] ... di norma è consentito un solo utilizzo di
    ogni indirizzo di socket" nei log) e si chiudeva silenziosamente, lasciando IN VITA proprio
    quello vecchio: app.html continuava quindi a parlare con la versione pre-fix, e il freeze
    tornava — non perché la correzione fosse sbagliata, ma perché non stava girando affatto.
    Fix: a OGNI avvio, prima di fare qualunque altra cosa, termina qualsiasi ALTRA istanza di
    questi due eseguibili (per nome — sono nomi specifici di questa app, non generici, quindi
    filtrare solo per nome è sicuro qui, a differenza del taskkill su terminal64.exe più sopra)
    così l'istanza appena avviata (sempre la più recente) sostituisce sempre quella precedente
    invece di arrendersi in sua presenza. Confinato a .exe su Windows: in sviluppo
    (python bridge.py) non serve, e "taskkill" non esiste comunque altrove."""
    if not getattr(sys, "frozen", False) or os.name != "nt":
        return
    own_pid = os.getpid()
    # IL PROPRIO AVVIATORE NON SI UCCIDE (11 novembre 2026). In modalita' onefile il processo che
    # scompatta i file in %TEMP%\_MEI* si chiama ESATTAMENTE come questo e ha un PID diverso: il
    # filtro "PID ne <mio>" non lo protegge, e ucciderlo lascia quella cartella sul disco per
    # sempre, perche' e' lui che la cancella all'uscita. MISURATE sul PC del proprietatore 359
    # cartelle per 17,4 GB, 20-40 nuove al giorno.
    try:
        ppid = os.getppid()
    except Exception:
        ppid = 0
    # TUTTI I SERVIZI, non solo due. MISURATO sul PC del proprietatore (9 novembre 2026):
    # chiudendo e riaprendo l'app restavano in piedi DUE Mt5FeedServer e DUE SegnaliBridge —
    # segno che questa pulizia ne chiudeva uno e lasciava l'altro. L'elenco e' lo STESSO
    # dell'installer (installer.iss, procedura UccidiTutti): se le due strade uccidono due
    # elenchi diversi, prima o poi una lascia un orfano di troppo.
    if solo_pid is not None:
        # GIRO MIRATO: si chiudono SOLO i processi che erano gia' vivi PRIMA che avviassimo i
        # nostri. MISURATO (11 novembre 2026): il secondo giro di pulizia, fatto DOPO
        # _start_mt5_feed_server() e _avvia_ascolto_segnali(), uccideva per nome i servizi che
        # questa stessa istanza aveva appena creato; poi il custode vedeva la 8001 muta e li
        # faceva rinascere. Nel log si legge due volte "servizio dati MT5 avviato", con due PID
        # diversi. Il "figlio arrivato in ritardo" che il secondo giro doveva chiudere era il
        # nostro.
        for _pid in solo_pid:
            if _pid in (own_pid, ppid):
                continue
            try:
                subprocess.run(["taskkill", "/F", "/PID", str(_pid)], capture_output=True, timeout=5)
            except Exception:
                pass
    else:
        for exe_name in ("ForexBacktestLAB.exe", "Mt5FeedServer.exe", "SegnaliBridge.exe"):
            _filtri = ["/FI", f"PID ne {own_pid}"]
            if ppid:
                _filtri += ["/FI", f"PID ne {ppid}"]
            try:
                subprocess.run(
                    ["taskkill", "/F", "/IM", exe_name] + _filtri,
                    capture_output=True,
                    timeout=5,
                )
            except Exception:
                pass  # taskkill assente, nessun processo con quel nome, o altro: mai bloccare l'avvio per questo
    # E SI ASPETTA CHE LE PORTE SI LIBERINO DAVVERO. taskkill torna appena ha CHIESTO la
    # chiusura, non quando e' avvenuta: MISURATO dallo stesso pomeriggio, l'istanza nuova
    # trovava la porta 8000 ancora in mano a quella vecchia, il bind falliva e si riprovava
    # ogni 2 secondi - la finestra dava "non risponde" per una decina di secondi, e il
    # proprietatore lo vedeva come un crash. L'attesa vera costa qualche decimo di secondo
    # all'avvio e toglie di mezzo quel "mi crasha quando chiudo e riapro".
    if aspetta_porte:
        for _porta in (8000, 8001):   # 8000 = il ponte, 8001 = il servizio dati (vedi __main__)
            _aspetta_porta_libera(_porta)


def _aspetta_porta_libera(porta, secondi=10):
    """Aspetta CHE DAVVERO: torna True se la porta smette di rispondere, False se resta
    occupata dopo l'attesa. Non solleva mai - l'avvio non si blocca per questo."""
    try:
        import time as _time
        for _ in range(secondi * 5):
            if not _servizio_gia_vivo(porta):
                return True
            _time.sleep(0.2)
        return False
    except Exception:
        return False


def _chi_tiene_la_porta(porta):
    """Chi e' il processo che tiene questa porta, in chiaro ("PID 9916 - nomeprocesso").

    SERVE A DIRE UNA COSA UTILE INVECE DI "NON RISPONDE". Misurato sul PC del proprietatore
    (8-9 novembre 2026): le porte 8000, 8001 e 8769 erano in mano a un processo che NON era
    uno dei nostri (PID 9916, legato all'IP di Tailscale), mentre il servizio vero girava su
    127.0.0.1. Due cose diverse che a schermo sembrano uguali: una si cura chiudendo un
    programma estraneo, l'altra riavviando il nostro. Senza il nome del colpevole si indovina.
    Windows-only: netstat e taskkill non esistono altrove, e li' non serve nulla."""
    if os.name != "nt":
        return ""
    try:
        import subprocess as _sp
        import re as _re
        cerca = f":{int(porta)} "
        r = _sp.run(["netstat", "-ano"], capture_output=True, text=True, timeout=8)
        pid = ""
        pid_altrove = ""
        dove_altrove = ""
        # L'INDIRIZZO CONTA, NON SOLO IL NUMERO DI PORTA (11 novembre 2026).
        # MISURATO: questa funzione prendeva la PRIMA riga LISTENING che contenesse ":8000 ",
        # senza guardare SU QUALE INDIRIZZO. Sul PC del proprietatore la prima e' sempre quella di
        # Tailscale (100.x.y.z), mentre il nostro servizio sta su 127.0.0.1. Cosi' il 9 novembre
        # il messaggio ha accusato "PID 9916 - Tailscale", quel nome e' finito nel diario come
        # causa del crash, e ci e' rimasto due giorni senza essere mai stato misurato.
        # Il nostro servizio ascolta SOLO in locale (accesso_condiviso.host_di_ascolto): chi tiene
        # la porta su un altro indirizzo non ci da' nessun fastidio e non va accusato.
        for riga in (r.stdout or "").splitlines():
            if cerca not in riga or "LISTENING" not in riga.upper():
                continue
            m = _re.search(r"(\d+)\s*$", riga.strip())
            if not m:
                continue
            campi = riga.split()
            indirizzo = campi[1].rsplit(":", 1)[0] if len(campi) > 1 else ""
            if indirizzo in ("127.0.0.1", "0.0.0.0", "[::1]", "[::]"):
                pid = m.group(1)
                break
            if not pid_altrove:
                pid_altrove = m.group(1)
                dove_altrove = indirizzo
        if not pid:
            # Nessuno occupa la porta DOVE ci serve. Se qualcuno la tiene altrove lo si scrive nel
            # log, perche' l'informazione non vada persa, ma NON si restituisce un colpevole: chi
            # legge il messaggio deve poter credere al nome che ci trova.
            if pid_altrove:
                try:
                    _log_bridge("[Porte] la %s e' libera su 127.0.0.1; c'e' un ascolto su %s "
                                "(PID %s) che non ci riguarda." % (porta, dove_altrove, pid_altrove))
                except Exception:
                    pass
            return ""
        t = _sp.run(["tasklist", "/FI", f"PID eq {pid}", "/NH", "/FO", "CSV"],
                    capture_output=True, text=True, timeout=8)
        nome = ""
        for riga in (t.stdout or "").splitlines():
            if riga.strip() and "," in riga:
                nome = riga.split(",")[0].strip().strip('"')
                break
        return f"PID {pid}" + (f" - {nome}" if nome else "")
    except Exception:
        return ""


def _dici_porta_occupata(porta):
    """Dice UNA VOLTA CHI tiene la porta, e poi tace.

    Misurato sul PC del proprietatore (9 novembre 2026): chiudendo e riaprendo l'app, il bind
    sulla porta 8000 falliva e si riprovava ogni 2 secondi. Il log si riempiva dello stesso
    errore, e la cosa utile - che la porta era in mano a un processo che NON era uno dei nostri
    (PID 9916, Tailscale) - non si leggeva. La notizia si dice una volta: dopo, cento righe
    identiche non aggiungono niente al log e tolgono spazio a tutto il resto."""
    global _porta_occupata_detta
    if _porta_occupata_detta:
        return
    _porta_occupata_detta = True
    colpevole = ""
    try:
        colpevole = _chi_tiene_la_porta(porta)
    except Exception:
        colpevole = ""
    _log_bridge(
        "la porta %d e' occupata%s. L'app ripeta' fra 2 secondi: se non si libera, chiudi quel "
        "processo e riapri l'applicazione."
        % (porta, (" da " + colpevole) if colpevole else ""))


_porta_occupata_detta = False   # per non ripetere a ogni giro la stessa notizia


def _servizio_gia_vivo(porta, timeout=0.4):
    """C'e' gia' qualcuno in ascolto su questa porta del computer? Una connessione TCP e basta:
    piu' veloce e piu' affidabile di una richiesta HTTP, e non importa CHI risponde - se la porta
    e' presa, avviarne un altro non serve comunque a niente."""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            return s.connect_ex(("127.0.0.1", int(porta))) == 0
    except Exception:
        return False


def _start_mt5_feed_server():
    """Best-effort, non blocca mai l'avvio di QUESTO bridge se qualcosa non va (file mancante,
    porta 8001 già occupata da un'istanza precedente non chiusa bene, ecc.): l'esecuzione ordini
    reali non deve mai dipendere dalla riuscita di questo avvio accessorio. Se il file non c'è
    (installer più vecchio non ancora rigenerato, o sviluppo senza mt5_feed_server.py copiato
    accanto) resta semplicemente spento: app.html se ne accorge da sola (vedi
    "Servizio dati MT5 ... non raggiungibile" in loadLiveHistoryFromMt5) e torna a Capital.com
    per il grafico, senza che l'utente debba far nulla di diverso."""
    global _mt5_feed_proc
    if _mt5_feed_proc is not None and _mt5_feed_proc.poll() is None:
        return  # già in esecuzione (es. riconnessione senza riavviare tutto il bridge)
    # NON SE NE AVVIA UN SECONDO SE UNO RISPONDE GIA'.
    # Il controllo qui sopra conosce solo i processi avviati da QUESTA istanza del ponte: se un
    # ponte precedente e' morto male (chiuso di forza, crash, spegnimento a meta'), il suo
    # servizio dati resta vivo e questo ne lancerebbe un altro - che per di piu' non riuscirebbe
    # nemmeno a prendere la porta 8001. Un processo in piu' che non serve a niente, e un sospetto
    # in piu' quando si cerca la causa di un rallentamento.
    # Nota su cosa NON e' un doppione: gli eseguibili sono "onefile", quindi nel Gestione
    # attivita' ogni programma compare SEMPRE due volte (un avviatore da poche decine di K e il
    # processo vero). Quello e' normale e non consuma niente: il doppione vero e' quello che
    # questo controllo evita.
    if _servizio_gia_vivo(8001):
        print("[Mt5Feed] servizio dati MT5 gia' attivo sulla porta 8001: non ne avvio un altro.")
        return
    target = _mt5_feed_server_exe_path()
    if not target:
        print("[Mt5Feed] Mt5FeedServer.exe/mt5_feed_server.py non trovato accanto al bridge: "
              "servizio dati MT5 per il grafico non avviato (l'app userà comunque Capital.com).")
        return
    try:
        if getattr(sys, "frozen", False):
            cmd = [target]
        else:
            cmd = [sys.executable, "-m", "uvicorn", "mt5_feed_server:app", "--port", "8001"]
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # 0 su piattaforme non-Windows
        _mt5_feed_proc = subprocess.Popen(
            cmd,
            cwd=_BASE_DIR if not getattr(sys, "frozen", False) else os.path.dirname(target),
            creationflags=creationflags,
        )
        print(f"[Mt5Feed] servizio dati MT5 avviato (pid {_mt5_feed_proc.pid}) su http://127.0.0.1:8001/")
    except Exception as e:
        print(f"[Mt5Feed] avvio del servizio dati MT5 fallito (non bloccante): {e}")


def _stop_mt5_feed_server():
    """Simmetrico ad _start_mt5_feed_server(): chiamato alla disconnessione/chiusura di QUESTO
    bridge (vedi /disconnect e il blocco pagehide lato app.html) così non resta un processo
    invisibile acceso in background dopo che l'utente ha chiuso tutto — stessa filosofia già
    applicata a bridge.py stesso e al terminale MT5 (_try_close_mt5_terminal)."""
    global _mt5_feed_proc
    if _mt5_feed_proc is None:
        return
    try:
        if _mt5_feed_proc.poll() is None:
            _mt5_feed_proc.terminate()
    except Exception:
        pass
    _mt5_feed_proc = None


# ===================== WORKER SEPARATO PER L'INVIO ORDINI (mt5_order_worker.py, porta 8002) ===
# MISURATO la notte del 3 dicembre 2026: il canale "ordini" della libreria MetaTrader5, dentro
# QUESTO processo (bridge.py) che vive per ore, puo' rompersi da solo (order_send() torna None,
# "Unnamed arguments not allowed") senza che account_info()/positions_get() se ne accorgano. Un
# mt5.shutdown()+initialize()+login() fatto QUI DENTRO non lo ripara - provato dal vivo, l'ordine
# seguente fallisce identico. Funziona SOLO un processo NUOVO. Percio' l'invio ordini vero (non
# le letture) si manda a mt5_order_worker.py, un processo piccolo e usa-e-getta: quando si rompe,
# lo si uccide e lo si fa ripartire in un secondo - SENZA toccare grafico/pannelli/il resto di
# QUESTO bridge, che non si riavvia mai per questo motivo (vedi _worker_order_send() piu' sotto,
# e _canale_trading_ancora_rotto() che ora chiede la conferma A LUI, non piu' a questo processo).
_mt5_order_worker_proc = None
_ORDER_WORKER_PORTA = 8002


def _mt5_order_worker_exe_path():
    """Stessa logica di _mt5_feed_server_exe_path() qui sopra: da .exe installato cerca
    Mt5OrderWorker.exe accanto a questo stesso eseguibile; in sviluppo usa lo script .py nella
    stessa cartella di bridge.py, con l'interprete Python corrente."""
    if getattr(sys, "frozen", False):
        candidate = os.path.join(os.path.dirname(sys.executable), "Mt5OrderWorker.exe")
        return candidate if os.path.isfile(candidate) else None
    candidate = os.path.join(_BASE_DIR, "mt5_order_worker.py")
    return candidate if os.path.isfile(candidate) else None


def _start_mt5_order_worker():
    """Best-effort, non blocca mai l'avvio di bridge.py: se il worker non parte, l'invio ordini
    lo scopre alla prima chiamata (_worker_order_send tornera' "esito ignoto") e lo riprova al
    giro successivo - mai un crash di QUESTO processo per questo."""
    global _mt5_order_worker_proc
    if _mt5_order_worker_proc is not None and _mt5_order_worker_proc.poll() is None:
        return  # gia' in esecuzione
    if _servizio_gia_vivo(_ORDER_WORKER_PORTA):
        print("[OrderWorker] worker ordini gia' attivo sulla porta 8002: non ne avvio un altro.")
        return
    target = _mt5_order_worker_exe_path()
    if not target:
        print("[OrderWorker] Mt5OrderWorker.exe/mt5_order_worker.py non trovato accanto al "
              "bridge: l'invio ordini restera' fermo finche' non viene rigenerato l'installer.")
        return
    try:
        if getattr(sys, "frozen", False):
            cmd = [target]
        else:
            cmd = [sys.executable, "-m", "uvicorn", "mt5_order_worker:app",
                   "--port", str(_ORDER_WORKER_PORTA)]
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        _mt5_order_worker_proc = subprocess.Popen(
            cmd,
            cwd=_BASE_DIR if not getattr(sys, "frozen", False) else os.path.dirname(target),
            creationflags=creationflags,
        )
        print(f"[OrderWorker] worker ordini avviato (pid {_mt5_order_worker_proc.pid}) "
              f"su http://127.0.0.1:{_ORDER_WORKER_PORTA}/")
    except Exception as e:
        print(f"[OrderWorker] avvio del worker ordini fallito (non bloccante): {e}")


def _stop_mt5_order_worker():
    """Simmetrico ad _start_mt5_order_worker(): chiamato alla disconnessione/chiusura di questo
    bridge, stessa filosofia di _stop_mt5_feed_server()."""
    global _mt5_order_worker_proc
    if _mt5_order_worker_proc is None:
        return
    try:
        if _mt5_order_worker_proc.poll() is None:
            _mt5_order_worker_proc.terminate()
    except Exception:
        pass
    _mt5_order_worker_proc = None


def _riavvia_mt5_order_worker():
    """Uccide e rifa' partire SOLO il worker ordini: la cura vera per il canale ordini rotto
    (vedi il commento sopra _mt5_order_worker_proc). Chiamata da _worker_order_send() quando
    l'ordine appena tentato e' tornato con esito ignoto o il worker non ha risposto affatto -
    MAI per ritentare QUELL'ordine (resta rifiutato, come da regola), solo per presentare un
    processo pulito al PROSSIMO tentativo, qualunque esso sia."""
    global _mt5_order_worker_proc
    try:
        if _mt5_order_worker_proc is not None and _mt5_order_worker_proc.poll() is None:
            _mt5_order_worker_proc.terminate()
            try:
                _mt5_order_worker_proc.wait(timeout=3)
            except Exception:
                _mt5_order_worker_proc.kill()
    except Exception:
        pass
    _mt5_order_worker_proc = None
    _start_mt5_order_worker()


_last_worker_order_error = None


def _worker_order_send(request: dict, timeout: float = 8.0):
    """Manda `request` al worker ordini (porta 8002) invece di chiamare mt5.order_send() in
    QUESTO processo - vedi il commento sopra _mt5_order_worker_proc per il perche'. Stesso
    contratto che _send_trying_fillings()/_send_and_check() gia' si aspettavano da
    mt5.order_send(): torna un oggetto con .retcode/.order/.deal/.price/.volume/.comment in
    caso di risposta, o None per "esito ignoto" (mai un'eccezione che risalga a chi chiama).
    Su QUALUNQUE esito ignoto - worker irraggiungibile, timeout, o lui stesso dice che MT5 non
    ha risposto - il worker viene riavviato subito, cosi' il PROSSIMO tentativo (mai questo)
    trova un processo pulito."""
    import types
    global _last_worker_order_error

    # PRIMA DI INVIARE: il worker e' gia' collegato a MT5? (3 dicembre 2026, MISURATO: il primo
    # initialize() di un processo dura 33-97 s e lo congela tutto.) Senza questo controllo un
    # ordine arrivato in quel minuto andava in timeout, veniva dato per "esito ignoto" e il worker
    # veniva RIAVVIATO - cioe' rimandato a rifare da capo lo stesso collegamento lento, senza
    # diventare mai pronto. Qui non e' partito niente: si rifiuta in chiaro e non si riavvia nulla.
    if not _worker_pronto():
        raise Mt5Occupato("Il collegamento del servizio ordini a MetaTrader 5 e' ancora in corso "
                          "(il primo dopo l'avvio puo' richiedere un paio di minuti). Nessun "
                          "ordine e' stato inviato: riprova tra poco.")

    corpo = json.dumps({"request": request}).encode("utf-8")
    richiesta = urllib.request.Request(
        f"http://127.0.0.1:{_ORDER_WORKER_PORTA}/order/send",
        data=corpo, headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(richiesta, timeout=timeout) as resp:
            dati = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        _last_worker_order_error = f"worker non raggiungibile: {exc}"
        _stampa_custode(f"[OrderWorker] richiesta ordine fallita, riavvio il worker: {exc}")
        _riavvia_mt5_order_worker()
        return None
    esito = dati.get("esito")
    if esito is None:
        _last_worker_order_error = dati.get("last_error")
        _stampa_custode(f"[OrderWorker] esito ignoto riportato dal worker, lo riavvio: "
                        f"{dati.get('last_error')}")
        _riavvia_mt5_order_worker()
        return None
    _last_worker_order_error = None
    return types.SimpleNamespace(**esito)


def _worker_pronto(timeout: float = 2.0) -> bool:
    """GET /pronto sul worker: non tocca MT5. Falso anche se non risponde (processo congelato nel
    suo primo collegamento) o se e' un worker vecchio senza questa rotta: in quel caso si prova
    /health, come prima."""
    try:
        with urllib.request.urlopen(
            f"http://127.0.0.1:{_ORDER_WORKER_PORTA}/pronto", timeout=timeout
        ) as resp:
            return bool(json.loads(resp.read().decode("utf-8")).get("pronto"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return _worker_canale_ordini_vivo()
        return False
    except Exception:
        return False


def _worker_canale_ordini_vivo() -> bool:
    """GET /health sul worker ordini: stessa IPC di order_send() ma che non esegue nulla. Usata
    da _canale_trading_ancora_rotto() per confermare se il guasto e' ancora li' PRIMA di dire al
    custode di intervenire - ora che a inviare ordini e' il worker, la conferma deve chiedersi a
    lui, non piu' al processo di bridge.py."""
    try:
        with urllib.request.urlopen(
            f"http://127.0.0.1:{_ORDER_WORKER_PORTA}/health", timeout=3
        ) as resp:
            dati = json.loads(resp.read().decode("utf-8"))
        return bool(dati.get("ok"))
    except Exception:
        return False


# ===================== CUSTODE DEL SERVIZIO DATI MT5 (mt5_feed_server.py, porta 8001) =====
# SEGNALATO dal proprietario il 30 ottobre 2026, con i numeri alla mano (ore 09:17, sul suo PC):
#   servizio Ordini (computer, tramite il server): risponde in 319 ms
#   servizio Grafico (computer): il computer non risponde in 355 ms
#   servizio Segnali (server): risponde in 434 ms
# Cioe' il ponte degli ordini era vivo e inoltrava benissimo, mentre la porta 8001 - il servizio
# dati del grafico - era morta. Il server (Tailscale) non c'entrava niente: senza la 8001 l'app
# resta su Capital.com per il grafico, e ci resterebbe per sempre.
#
# LA CAUSA NON ERA L'AVVIO: `_start_mt5_feed_server()` qui sopra funziona, ma viene chiamata UNA
# VOLTA SOLA, nel blocco `if __name__ == "__main__"` in fondo a questo file. Se
# `Mt5FeedServer.exe` muore DOPO - un crash, la memoria, Windows che chiude il processo, un
# `_kill_stale_instances()` partito da un'altra istanza del ponte - nessuno se ne accorge e la
# porta resta muta finche' l'utente non riavvia tutta l'app a mano. Non mancava una cura
# all'avvio: mancava qualcuno che controllasse se il servizio ERA ANCORA vivo. Questo e' quel
# qualcuno.
#
# COSI' FUNZIONA: un thread daemon, ogni `_SECONDI_CUSTODE_MT5_FEED` secondi (15, meno dei 30 con
# cui app.html ritenta da solo la strada: se la porta torna a rispondere l'app se ne accorge e
# ricarica il grafico - le due metà' combaciano). Se la porta non risponde, si richiama
# `_start_mt5_feed_server()`, che e' GIA' la difesa giusta: controlla lei se la porta e' viva
# (non si avvia un secondo servizio), ritorna subito se il processo di questa istanza e' ancora in
# vita, e stampa e basta se il file non c'e'.
#
# CHI HA DIRITTO AL RIAVVIO, E CHI NO: il custode non e' un rianimatore universale. Se il servizio
# dati l'ha avviato QUESTA istanza (`_mt5_feed_proc` valorizzato: l'ha partito lei, o almeno ci ha
# provato) lo tiene in vita. Altrimenti lo riavvia solo se MT5 e' collegato, perche' e' l'unico
# caso in cui il grafico serve davvero. In tutti gli altri casi - servizio spento di proposito da
# `_stop_mt5_feed_server()` alla disconnessione, o avanzato da un altro ponte - NON tocca niente:
# il resto del programma deve poter spegnere i processi senza che un thread in sottofondo li
# riaccenda, e "come fanno a esserci tre processi dell'applicazione accesi?" e' gia' stato un
# dubbio del proprietario.
#
# E SI SPEGNE COL PONTE, in due modi: il thread e' daemon, e `_ferma_custode_mt5_feed()` viene
# chiamata nei punti di uscita (`_spegni_tutto_adesso` e /disconnect) - cosi' la chiusura e'
# dichiarata invece che affidata alla sola morte del processo, e soprattutto viene PRIMA di
# `_stop_mt5_feed_server()`, altrimenti il custode riaccenderebbe il giro dopo quello che la
# disconnessione ha appena spento.
_SECONDI_CUSTODE_MT5_FEED = 15     # tra un controllo e l'altro: sotto i 30 s con cui ritenta l'app
_TENTATIVI_CUSTODE_MT5_FEED = 8    # limite ai tentativi: meglio otto provi chiari che un martello
_custode_stop = threading.Event()
_custode_thr = None
_custode_tentativi = 0
_custode_avvisato = False
_custode_lock = threading.Lock()


def _stampa_custode(testo):
    """Un print che non puo' far cadere niente. Il custode gira in sottofondo per tutta la vita del
    ponte: se `print` solleva (stdout chiuso, disco pieno sul file di log) l'esecuzione ordini NON
    deve saperlo. Si dice al giro dopo, o non si dice: mai per questo il thread muore."""
    try:
        print(testo)
    except Exception:
        pass


def _custode_un_giro():
    """UN controllo della porta 8001. Ritorna una parola che dice com'e' andata, invece di
    obbligare chi prova a leggere il testo stampato (o, peggio, il codice). Valori:
      "vivo":       la porta risponde, niente da fare (e il contatore si azzera);
      "spento":     la porta e' muta ma non e' roba di questa istanza: non si tocca niente;
      "senza_file": bisognerebbe riavviare, ma il file del servizio non esiste: ditto una volta sola;
      "riavviato":  la porta era muta e si e' chiamato `_start_mt5_feed_server()`;
      "arinreso":   limite di tentativi raggiunto: ditto una volta sola, e non si chiama piu';
      "errore":     qualcosa ha sollevato: stampato, e il custode resta vivo per il giro dopo."""
    global _custode_tentativi, _custode_avvisato
    try:
        if _servizio_gia_vivo(8001):
            with _custode_lock:
                era_muta = _custode_tentativi > 0 or _custode_avvisato
                _custode_tentativi = 0
                _custode_avvisato = False
            if era_muta:
                _stampa_custode("[Mt5Feed] custode: la porta 8001 risponde di nuovo, "
                                "il grafico torna ai dati di MT5.")
            return "vivo"
        if _mt5_feed_proc is None and not mt5_connected:
            return "spento"  # non l'ha avviato questa istanza e MT5 non e' collegato: non tocca a noi
        if _mt5_feed_server_exe_path() is None:
            # Il file non c'e', quindi non c'e' NIENTE da tentare: ogni tentativo in piu'
            # stamparebbe la stessa riga per sempre. Una volta, e poi silenzio: l'app continua su
            # Capital.com per il grafico, come gia' fa da sola.
            with _custode_lock:
                prima_volta = not _custode_avvisato
                _custode_avvisato = True
            if prima_volta:
                _stampa_custode("[Mt5Feed] custode: servizio dati MT5 non trovato accanto al ponte "
                                "(installer da rigenerare, o sviluppo senza mt5_feed_server.py): "
                                "non insisto, l'app usera' Capital.com per il grafico.")
            return "senza_file"
        # Arrivati al tetto NON si chiama piu' l'avvio: il contatore resta dov'e' e il giro
        # seguente esce subito, senza toccare niente. Intanto il ciclo continua a guardare la
        # porta: se un giorno torna a rispondere, tutto si azzera e il custode riprende a vivere.
        with _custode_lock:
            if _custode_tentativi >= _TENTATIVI_CUSTODE_MT5_FEED:
                return "arinreso"
        _start_mt5_feed_server()
        with _custode_lock:
            _custode_tentativi += 1
            fatti = _custode_tentativi
            arreso = fatti >= _TENTATIVI_CUSTODE_MT5_FEED
            da_dire = None
            if arreso and not _custode_avvisato:
                _custode_avvisato = True
                da_dire = ("[Mt5Feed] custode: %d tentativi e la porta 8001 non risponde ancora. "
                           "Non insisto oltre: continuo a controllare la porta, ma non riprovo ad "
                           "avviare il servizio - l'app usera' Capital.com finche' il ponte non "
                           "viene riavviato." % fatti)
        if da_dire:
            _stampa_custode(da_dire)
        return "arinreso" if arreso else "riavviato"
    except Exception as e:
        _stampa_custode("[Mt5Feed] custode: controllo del servizio dati fallito (non bloccante): %s" % e)
        return "errore"


def _custode_mt5_feed_server(intervallo=_SECONDI_CUSTODE_MT5_FEED):
    """Il thread vero e proprio: un giro, un'attesa, un altro giro, per tutta la vita del ponte.
    L'attesa e' fatta su un Event e non con time.sleep, cosi' `_ferma_custode_mt5_feed()` lo
    sveglia subito invece di lasciarlo dormire fino alla scadenza."""
    while not _custode_stop.is_set():
        try:
            _custode_un_giro()
        except Exception as e:
            # Difesa doppia, di proposito: `_custode_un_giro()` chiude gia' il suo corpo in
            # try/except, ma SE una volta dovesse scappare qualcosa il thread non deve morire - un
            # custode morto e' peggio di nessun custode, perche' sembra che tutto funzioni.
            _stampa_custode("[Mt5Feed] custode: giro interrotto (non bloccante): %s" % e)
        _custode_stop.wait(intervallo)


def _avvia_custode_mt5_feed():
    """Un thread solo, e solo se non ce n'e' gia' uno vivo: viene chiamata una volta nel blocco
    principale, subito dopo `_start_mt5_feed_server()`."""
    global _custode_thr
    with _custode_lock:
        if _custode_thr is not None and _custode_thr.is_alive():
            return False
        _custode_stop.clear()
        _custode_thr = threading.Thread(target=_custode_mt5_feed_server, daemon=True)
        _custode_thr.start()
    _stampa_custode("[Mt5Feed] custode avviato: controllo della porta 8001 ogni %d s."
                    % _SECONDI_CUSTODE_MT5_FEED)
    return True


def _ferma_custode_mt5_feed():
    """Chiede al custode di smettere. Da solo il thread e' daemon e morirebbe col processo, ma la
    chiusura va DETTA: viene chiamata prima di `_stop_mt5_feed_server()` (disconnessione,
    spegnimento) cosi' il servizio dati spento di proposito non viene riacceso il giro dopo."""
    _custode_stop.set()

# BUG RISOLTO ("premo F5 e torna il vecchio problema già corretto, ma con CTRL+SHIFT+R va tutto
# bene"): FileResponse/StaticFiles di default NON mandano alcun header Cache-Control, quindi il
# browser applica il SUO caching euristico sulla risposta di "/" (app.html) e di "sw.js" — su un
# refresh normale (F5) Chrome può decidere di riusare la copia locale già in cache SENZA nemmeno
# contattare il server, anche se nel frattempo è stata pubblicata una app.html nuova con un fix
# vero: l'utente continua quindi a eseguire codice vecchio senza alcun errore visibile, e il
# refresh forzato (CTRL+SHIFT+R, che ignora sempre la cache) "risolve" tutto — non perché il fix
# fosse sbagliato, ma perché F5 non lo stava nemmeno scaricando. Il service worker (sw.js) rende
# la cosa ancora più subdola: se anche SOLO sw.js resta in cache stale, il browser non si accorge
# mai che ne esiste una versione nuova (il controllo di aggiornamento confronta byte per byte il
# sw.js scaricato, ma se quel download stesso è servito dalla cache non vede mai la differenza),
# quindi il service worker vecchio resta attivo indefinitamente. Fix: servire "/" e "/sw.js" con
# header espliciti che vietano al browser qualunque caching euristico — vanno sempre validati (o
# riscaricati) ad ogni richiesta, esattamente come ci si aspetta durante lo sviluppo attivo di
# un'app che viene aggiornata di frequente. manifest.json/icone restano sulla StaticFiles normale
# più sotto: cambiano raramente ed essere cache-friendly lì non fa danno.
_NO_CACHE_HEADERS = {
    "Cache-Control": "no-cache, no-store, must-revalidate",
    "Pragma": "no-cache",
    "Expires": "0",
}


@app.get("/")
def serve_app():
    if not os.path.exists(percorso_app("app.html")):
        raise HTTPException(
            status_code=500,
            detail=f"app.html non trovato in \"{_BASE_DIR}\" — per l'uso in sviluppo questa "
                   f"rotta è opzionale (continua pure ad aprire app.html direttamente col "
                   f"doppio click/il lanciatore .bat); per l'installer, app.html va copiato "
                   f"nella stessa cartella di bridge.py PRIMA di creare l'eseguibile.",
        )
    return FileResponse(percorso_app("app.html"), headers=_NO_CACHE_HEADERS)


@app.get("/app.html")
def serve_app_html():
    """La pagina si apre anche DIRETTAMENTE, non solo dalla radice: il guscio pywebview la chiede
    con http://127.0.0.1:8000/app.html, e cosi' la aprono PowerShell, i preferiti, chi prova a
    mano. SENZA QUESTA ROTTA la richiesta finiva nel mount StaticFiles piu' sotto, che serve dalla
    cartella del PACCHETTO - per un .exe, la copia congelata DENTRO l'eseguibile, vecchia di
    mesi - e non dalla copia aggiornata che percorso_app() sceglierebbe.

    MISURATO sul PC del proprietario (9 novembre 2026): /app.html rispondeva v2.2.2 mentre
    /sw.js - rotta dedicata, quindi aggiornata - rispondeva v2.2.3. Due file dello STESSO
    programma da due posti diversi: la pagina girava vecchia e il service worker nuovo, e il
    pannello versione (che legge sw.js) diceva una cosa mentre il codice che girava era un
    altro. Da qui il "sembrava risolto e invece no": le cure pubblicate non giravano affatto.

    Ora /app.html e / escono dallo stesso posto: la coppia non puo' piu' dividersi."""
    p = percorso_app("app.html")
    if not os.path.exists(p):
        raise HTTPException(status_code=500, detail="app.html non trovato")
    return FileResponse(p, headers=_NO_CACHE_HEADERS)


@app.get("/sw.js")
def serve_service_worker():
    """Rotta dedicata (invece di lasciarlo alla StaticFiles generica più sotto) SOLO per poter
    forzare gli header no-cache di cui sopra: è il file la cui staleness fa più danno di tutti,
    vedi il commento sopra _NO_CACHE_HEADERS."""
    # La copia aggiornata, se c'e': sw.js porta il numero di versione che il pannello legge,
    # quindi va SEMPRE dalla stessa parte di app.html - vedi la regola della coppia sopra.
    sw_path = percorso_app("sw.js")
    if not os.path.exists(sw_path):
        raise HTTPException(status_code=404, detail="sw.js non trovato")
    return FileResponse(sw_path, media_type="application/javascript", headers=_NO_CACHE_HEADERS)

@app.get("/login.html")
def serve_login_page():
    """La pagina di accesso: il logout la richiede (location.replace('login.html')) e, dopo un
    logout, l'app deve poterci tornare. Senza questa rotta il ponte rispondeva 404 e l'utente
    restava chiuso fuori. Si serve dalla cartella del pacchetto (sempre presente), con gli
    stessi header no-cache di app.html. Cura del 6 novembre 2026 (login bloccato dopo logout)."""
    path = os.path.join(_BASE_DIR, "login.html")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="login.html non trovato")
    return FileResponse(path, media_type="text/html", headers=_NO_CACHE_HEADERS)


# ===================== DATI LIVE DEL MONITOR IN SOLA LETTURA =====================
# Autorizzazione esplicita del proprietario (30 novembre 2026): far arrivare all'app i dati del
# monitor live tramite UNA GET. Questa rotta NON scrive nulla, NON fa POST, NON invia ordini e
# NON parla con MT5: legge soltanto il file prodotto da laboratorio/ricerca_strategie/
# monitor_live_opportunita.py. Il contenuto e' passato attraverso cosi' com'e' (elenco completo),
# senza ricalcoli e senza tagli: chi decide e' l'app, non il ponte.
_NOME_OPPORTUNITA_LIVE = "OPPORTUNITA_LIVE.json"
_REL_OPPORTUNITA_LIVE = os.path.join(
    "laboratorio", "ricerca_strategie", "risultati", _NOME_OPPORTUNITA_LIVE)
_NOME_ANALISI_ICT_LIVE = "ANALISI_ICT_LIVE.json"
_REL_ANALISI_ICT_LIVE = os.path.join(
    "laboratorio", "ricerca_strategie", "risultati", _NOME_ANALISI_ICT_LIVE)


def _radice_progetto():
    """Radice del repository sorgente: questo file sta in <radice>/installer_build/build/."""
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _percorso_opportunita_live():
    """Risolve il file del monitor senza dare per scontato da dove giri il ponte.

    Ordine: (1) override esplicito FBL_OPPORTUNITA_LIVE (percorso completo, utile per chi ha
    l'installer e tiene il monitor in un'altra cartella, e per i test): se e' dichiarato fa
    FEDE, anche se il file non c'e', altrimenti un file vecchio del repository maschererebbe
    il dato mancante; (2) FALLBACK DEL PROPRIETARIO: il suo checkout del progetto nella home,
    perche' il Setup installato gira da AppData\\Local\\Programs e li' il JSON del repo non
    c'e' - NON e' un percorso universale, e' una convenzione di questa macchina; (3) radice
    del progetto calcolata da __file__ (sviluppo sorgente); (4) cartella di lavoro corrente.
    Se nessun percorso automatico esiste si restituisce il principale: la rotta risponde
    ok=false invece di inventare un dato.
    """
    override = (os.environ.get("FBL_OPPORTUNITA_LIVE") or "").strip()
    if override:
        return override
    # Fallback del proprietario, non regola generale: la home si chiede a Path.home(), mai
    # scritta a mano. Se il sistema non sa dove sia la home, si passa oltre senza rompere
    # la rotta (valgono ancora i due fallback sorgente).
    try:
        from pathlib import Path
        radice_home = str(Path.home() / "Documents" / "GitHub" / "Forex-Backtest.LAB")
    except (OSError, RuntimeError):
        radice_home = None
    principale = os.path.join(_radice_progetto(), _REL_OPPORTUNITA_LIVE)
    candidati = ([os.path.join(radice_home, _REL_OPPORTUNITA_LIVE)] if radice_home else []) + [
        principale, os.path.join(os.getcwd(), _REL_OPPORTUNITA_LIVE)]
    for candidato in candidati:
        if os.path.isfile(candidato):
            return candidato
    return principale


def _percorso_analisi_ict_live():
    """Risolve ANALISI_ICT_LIVE.json con la stessa logica di _percorso_opportunita_live():
    override esplicito (FBL_ANALISI_ICT_LIVE) -> checkout del proprietario nella home ->
    radice sorgente -> cartella di lavoro corrente."""
    override = (os.environ.get("FBL_ANALISI_ICT_LIVE") or "").strip()
    if override:
        return override
    try:
        from pathlib import Path
        radice_home = str(Path.home() / "Documents" / "GitHub" / "Forex-Backtest.LAB")
    except (OSError, RuntimeError):
        radice_home = None
    principale = os.path.join(_radice_progetto(), _REL_ANALISI_ICT_LIVE)
    candidati = ([os.path.join(radice_home, _REL_ANALISI_ICT_LIVE)] if radice_home else []) + [
        principale, os.path.join(os.getcwd(), _REL_ANALISI_ICT_LIVE)]
    for candidato in candidati:
        if os.path.isfile(candidato):
            return candidato
    return principale


def _carica_analisi_asset_ict(voce_riassunto: dict):
    """Legge il file per-asset (risultati/analisi_ict/<ASSET>.json) indicato dal riassunto.

    MISURATO (2 dicembre 2026): da quando analista_ict.py scompone il file monolitico da
    40 MB in un file per asset (scrittura atomica per ciascuno), ANALISI_ICT_LIVE.json non
    porta piu' gli oggetti ICT per intero, solo un contatore e il percorso del file vero. Qui
    si ricostruisce lo stesso dizionario COMPLETO per asset che l'app si aspettava prima del
    cambio (oggetti_per_tf, oggetti, confluenze), leggendo il file figlio - senza inventare
    nulla: se il file figlio manca o e' invalido si ritorna None, il chiamante lo tratta come
    "dato non disponibile" per quell'asset, non un errore per tutti."""
    _percorso_file = voce_riassunto.get("file") if isinstance(voce_riassunto, dict) else None
    if not _percorso_file:
        return None
    _radice = os.path.dirname(_percorso_analisi_ict_live())
    _percorso_asset = os.path.join(_radice, os.path.basename(os.path.dirname(_percorso_file)),
                                   os.path.basename(_percorso_file))
    try:
        with open(_percorso_asset, "r", encoding="utf-8") as _f:
            _analisi = json.load(_f)
        return _analisi if isinstance(_analisi, dict) else None
    except (OSError, ValueError, UnicodeDecodeError):
        return None


@app.get("/live/analisi-ict")
def live_analisi_ict():
    """Analisi ICT multi-timeframe scritta da analista_ict.py --loop. GET, sola lettura.

    Formato: {"ok":true,"fonte":"ANALISI_ICT_LIVE.json","generato_utc":...,"asset":{...},
              "errori":{...}}. Stessa scelta di /live/opportunita: file mancante o invalido
    -> HTTP 200 con ok=false, mai un dato inventato. Header no-store: il browser non deve
    servire un'analisi vecchia di quella scritta dal loop.

    ANALISI_ICT_LIVE.json e' oggi un RIASSUNTO (un file per asset separato, per non riscrivere
    40 MB ogni giro): questa rotta ricostruisce per l'app lo stesso "asset" completo di
    sempre, rileggendo ciascun file figlio - stesso shape in uscita, nessuna modifica per chi
    la consuma."""
    _errore = None
    try:
        with open(_percorso_analisi_ict_live(), "r", encoding="utf-8") as _f:
            _dati = json.load(_f)
        if not isinstance(_dati, dict) or not isinstance(_dati.get("asset"), dict):
            _errore = "ANALISI_ICT_LIVE.json non contiene l'analisi per asset"
    except FileNotFoundError:
        _errore = "ANALISI_ICT_LIVE.json non trovata: nessuna analisi ICT live disponibile"
    except (ValueError, UnicodeDecodeError):
        _errore = "ANALISI_ICT_LIVE.json non valido: nessuna analisi ICT live disponibile"
    except OSError as _e:
        _errore = "lettura di ANALISI_ICT_LIVE.json non riuscita: %s" % type(_e).__name__

    if _errore:
        _risposta = {"ok": False, "errore": _errore, "asset": {}}
    else:
        _asset_completo = {}
        for _sym, _voce in (_dati.get("asset") or {}).items():
            if isinstance(_voce, dict) and "oggetti" in _voce:
                _asset_completo[_sym] = _voce          # formato vecchio, mai scomposto
                continue
            _analisi_vera = _carica_analisi_asset_ict(_voce)
            if _analisi_vera is not None:
                _asset_completo[_sym] = _analisi_vera
        _risposta = {
            "ok": True,
            "fonte": _NOME_ANALISI_ICT_LIVE,
            "generato_utc": _dati.get("generato_utc"),
            "asset": _asset_completo,
            "errori": _dati.get("errori", {}),
        }
    return JSONResponse(content=_risposta, headers=_NO_CACHE_HEADERS)


@app.get("/live/opportunita")
def live_opportunita():
    """Elenco completo delle opportunita' del monitor. GET, sola lettura, nessun effetto.

    Formato: {"ok":true,"fonte":"OPPORTUNITA_LIVE.json","aggiornato_utc":<dal JSON>,
              "conteggio":N,"opportunita":[...]}.
    Il JSON scritto dal monitor e' una lista di voci con `timestamp_utc`: `aggiornato_utc` e'
    quindi il massimo timestamp presente nel file, non l'orologio del ponte. Se in futuro il
    monitor scrivesse un oggetto con `aggiornato_utc` e `opportunita`, si legge quel campo.

    SCELTA DI STATO: file mancante o invalido -> HTTP 200 con ok=false ed elenco vuoto. L'app
    riceve sempre lo stesso shape e puo' dire "dato non disponibile" senza gestire un 503.
    Header no-store espliciti, come per /app.html: il browser non deve mai servire un elenco
    vecchio di quello che il monitor ha scritto.
    """
    _errore = None
    try:
        with open(_percorso_opportunita_live(), "r", encoding="utf-8") as _f:
            _dati = json.load(_f)
        if isinstance(_dati, dict):
            _elenco = _dati.get("opportunita")
            if _elenco is None:
                _elenco = _dati.get("opportunita_live")
            _aggiornato = _dati.get("aggiornato_utc")
        elif isinstance(_dati, list):
            _elenco = _dati
            _stampi = [v.get("timestamp_utc") for v in _elenco
                       if isinstance(v, dict) and isinstance(v.get("timestamp_utc"), str)]
            _aggiornato = max(_stampi) if _stampi else None
        else:
            _elenco, _aggiornato = None, None
        if not isinstance(_elenco, list):
            _errore = "OPPORTUNITA_LIVE.json non contiene un elenco di opportunita'"
    except FileNotFoundError:
        _errore = "OPPORTUNITA_LIVE.json non trovata: nessun dato live disponibile"
    except (ValueError, UnicodeDecodeError):
        _errore = "OPPORTUNITA_LIVE.json non valido: nessun dato live disponibile"
    except OSError as _e:
        _errore = "lettura di OPPORTUNITA_LIVE.json non riuscita: %s" % type(_e).__name__

    if _errore:
        _risposta = {"ok": False, "errore": _errore, "opportunita": []}
    else:
        _risposta = {
            "ok": True,
            "fonte": _NOME_OPPORTUNITA_LIVE,
            "aggiornato_utc": _aggiornato,
            "conteggio": len(_elenco),
            "opportunita": _elenco,
        }
    return JSONResponse(content=_risposta, headers=_NO_CACHE_HEADERS)


class ConnectRequest(BaseModel):
    login: int
    password: str
    server: str


# Credenziali MT5 tenute in memoria del processo: servono a riconnettersi da solo quando il
# collegamento IPC cade, senza chiedere all'utente di chiudere e riavviare tutto. Non vengono
# mai scritte nei log o nelle risposte HTTP.
#
# DAL 2 DICEMBRE 2026 (notte), su richiesta esplicita del proprietario, una copia cifrata vive
# anche su disco (vedi _credenziali_mt5_salva/_credenziali_mt5_carica, piu' sotto, e il
# commento lungo sopra _CREDENZIALI_MT5_FILE): serve a ricollegarsi da solo anche dopo un
# riavvio del PONTE, che prima svuotava questo dizionario e lasciava MT5 scollegato finche'
# qualcuno non riapriva la pagina. Il pulsante "Disconnetti" resta efficace su entrambe le
# copie: cancella questa E il file su disco (vedi /disconnect).
_MT5_CREDENZIALI = {"login": None, "password": None, "server": None}


class OrderRequest(BaseModel):
    symbol: str
    side: str  # 'BUY' o 'SELL'
    volume: float
    sl: Optional[float] = None
    tp: Optional[float] = None
    comment: Optional[str] = None


class CloseRequest(BaseModel):
    ticket: int
    motivo: Optional[str] = None   # detto da chi chiude: es. «struttura invalidata, chiusura in profitto»


class ModifyRequest(BaseModel):
    ticket: int
    sl: Optional[float] = None
    tp: Optional[float] = None


class PendingOrderRequest(BaseModel):
    symbol: str
    side: str  # 'BUY' o 'SELL'
    kind: str  # 'LIMIT' o 'STOP'
    volume: float
    price: float  # prezzo di entrata
    sl: Optional[float] = None
    tp: Optional[float] = None
    comment: Optional[str] = None


class CancelPendingRequest(BaseModel):
    ticket: int


class ModifyPendingRequest(BaseModel):
    ticket: int
    price: Optional[float] = None
    sl: Optional[float] = None
    tp: Optional[float] = None


_bridge_account_last = {"login": None, "server": None, "changed_at": None}

# Tetto (millisecondi) per initialize()/login() dentro _mt5_tenta_ripristino_corpo: vedi il
# commento li' dentro per il motivo (3 dicembre 2026).
_MT5_RIPRISTINO_TIMEOUT_MS = 10000

# Tetto (SECONDI, non millisecondi) per chi aspetta il risultato da _mt5_ripristina_se_necessario
# (/positions, prima di ogni ordine). Vedi il commento su _mt5_ripristina_se_necessario per il
# motivo per cui serve anche questo, oltre al tetto sopra (3 dicembre 2026).
_MT5_RIPRISTINO_ATTESA_MAX_S = 12

_mt5_recovery_lock_avvio = threading.Lock()
_mt5_recovery_in_corso = False
_mt5_recovery_evento = threading.Event()
_mt5_recovery_esito = {"ok": False}


def _mt5_tenta_ripristino_corpo():
    """Il vero tentativo di ripristino (chiudi/riapri/login con le credenziali in RAM). Chiamato
    SOLO da _mt5_avvia_o_aggancia_ripristino, mai direttamente: vedi li' per il motivo.

    MISURATO (1 dicembre 2026, sera): SEGNALATO dal proprietario come "il ponte si interrompe
    da un momento all'altro... quando provo a riconnettermi mi dice che il servizio non
    risponde e non riparte in automatico". Causa: questa funzione usciva SUBITO con `return
    False` se `mt5_connected` era GIA' False — cioe' proprio nel caso che dovrebbe guarire. Il
    blocco di recupero qui sotto (chiudi/riapri/login con le credenziali in RAM) era quindi
    raggiungibile SOLO quando mt5_connected era ancora True ma account_info() gia' None: una
    volta che una qualunque chiamata precedente aveva gia' messo mt5_connected a False (per un
    initialize()/login() falliti una singola volta, es. un blip di rete), NESSUNA chiamata
    successiva a /health o /positions tentava mai piu' di recuperare da sola - serviva per
    forza un /connect manuale completo dall'app, che e' esattamente il punto dove l'utente
    vedeva "il servizio non risponde". Ora si tenta SEMPRE il recupero con le credenziali in
    RAM quando non si e' connessi, non solo quando lo si era un istante fa. Il pulsante
    "Disconnetti" resta efficace: cancella le credenziali in RAM (vedi /disconnect), quindi
    qui sotto non trova nulla con cui riprovare e resta correttamente disconnesso.
    """
    # Tutto il blocco di recupero (shutdown/initialize/login) deve restare atomico: con il solo
    # _mt5_api_lock preso per ogni singola chiamata mt5.* (vedi _Mt5LockingProxy sopra), un altro
    # thread potrebbe intromettersi A META' di una riconnessione (es. fra lo shutdown() e
    # l'initialize() successivo) e trovare il terminale momentaneamente spento. Prendendo qui
    # _mt5_api_lock per l'intera funzione, le chiamate mt5.* fatte da dentro (che ripassano dal
    # proxy) lo riacquisiscono sullo stesso thread: va bene solo perche' e' un RLock.
    global mt5_connected
    with _mt5_api_lock:
        try:
            if mt5_connected:
                info = mt5.account_info()
                if info is not None:
                    return True
            # O non eravamo connessi (es. un tentativo precedente era gia' fallito), o lo eravamo
            # ma account_info() e' None: il canale e' caduto. Non basta un initialize() sopra uno
            # stato sporco: si chiude e si riapre, poi si fa il login con le credenziali in RAM.
            cre = _MT5_CREDENZIALI
            if cre.get("login") is None or not cre.get("password") or not cre.get("server"):
                # La RAM e' vuota (es. il ponte e' appena ripartito dopo un riavvio): prima di
                # arrendersi, si prova il file su disco cifrato con DPAPI. Se non c'e' o non si
                # decifra (altro PC/utente, o un "Disconnetti" che l'ha cancellato) si resta
                # correttamente scollegati, come prima di questa cura.
                caricate = _credenziali_mt5_carica()
                if not caricate:
                    mt5_connected = False
                    return False
                _MT5_CREDENZIALI.update(caricate)
                cre = _MT5_CREDENZIALI
            try:
                mt5.shutdown()
            except Exception:
                pass
            # MISURATO (3 dicembre 2026): senza un tetto, initialize()/login() possono restare
            # bloccati per minuti quando il canale verso il broker e' nello stato guasto gia'
            # diagnosticato - e qui sopra si tiene _mt5_api_lock per TUTTA la funzione (deliberato,
            # vedi il commento sopra), quindi ogni altra richiesta nel processo (anche /health e
            # /positions di un'altra pagina) resta bloccata con lui, non solo questa. Il tetto
            # (10s, lo stesso accettato dal pacchetto MetaTrader5 in millisecondi) libera il lock
            # comunque, anche quando il login al broker non ce la fa.
            if not mt5.initialize(timeout=_MT5_RIPRISTINO_TIMEOUT_MS):
                mt5_connected = False
                return False
            if not mt5.login(login=cre["login"], password=cre["password"], server=cre["server"],
                              timeout=_MT5_RIPRISTINO_TIMEOUT_MS):
                mt5_connected = False
                return False
            mt5_connected = True
            return True
        except Exception:
            mt5_connected = False
            return False


def _mt5_avvia_o_aggancia_ripristino():
    """Fa partire _mt5_tenta_ripristino_corpo in un thread a parte se non ce n'e' gia' uno in
    corso, altrimenti si aggancia a quello gia' partito (un solo tentativo vero alla volta,
    chiunque lo chieda). Ritorna (evento, esito): `evento` si pone a 1 quando il tentativo
    finisce, `esito["ok"]` dice se e' andato bene - vedi _mt5_ripristina_se_necessario() e
    _mt5_avvia_ripristino_in_background() per come si usano."""
    global _mt5_recovery_in_corso
    with _mt5_recovery_lock_avvio:
        if not _mt5_recovery_in_corso:
            _mt5_recovery_in_corso = True
            _mt5_recovery_evento.clear()

            def _corpo():
                global _mt5_recovery_in_corso
                try:
                    _mt5_recovery_esito["ok"] = _mt5_tenta_ripristino_corpo()
                finally:
                    with _mt5_recovery_lock_avvio:
                        _mt5_recovery_in_corso = False
                    _mt5_recovery_evento.set()

            threading.Thread(target=_corpo, daemon=True, name="mt5-ripristino").start()
    return _mt5_recovery_evento, _mt5_recovery_esito


# MISURATO (2 dicembre 2026, sera): SEGNALATO dal proprietario come "MT5 si scollega ancora in
# maniera casuale e non si ricollega". Causa: /health chiamava _mt5_ripristina_se_necessario()
# per intero e ASPETTAVA la risposta - compreso, quando MT5 era scollegato, un intero
# shutdown()+initialize()+login() al broker, che puo' richiedere piu' di 8 secondi. Il custode
# interroga /health ogni 60 secondi con un timeout di 8 secondi e, per questo servizio,
# "riavvio_app": true: se il login lento superava quella soglia, il custode leggeva "non
# risponde" e UCCIDEVA l'intero programma - scollegando per davvero un MT5 che magari stava per
# riconnettersi da solo un istante dopo, e fermando il feed server insieme a lui. Il ciclo si
# ripeteva da solo. Cura: il ripristino vero parte in un thread a parte - /health non aspetta
# mai nulla.
def _preriscalda_mt5():
    """Il collegamento a MT5 SUBITO all'avvio, non alla prima richiesta (3 dicembre 2026).

    MISURATO con una sonda a due thread: il PRIMO mt5.initialize() di un processo dura 33-97 s
    con il terminale build 6368, e per tutto quel tempo la libreria tiene il GIL: il processo e'
    congelato, nessuna rotta risponde. Dopo, ogni chiamata (anche un nuovo initialize nello stesso
    processo) dura 0.0 s. Non si puo' evitare, ma si puo' scegliere QUANDO pagarlo: qui, all'avvio,
    mentre la finestra mostra "Sto avviando" (e aspetta fino a 240 s), in parallelo con il feed e il
    worker che fanno lo stesso. Cosi' il login e il primo ordine trovano il collegamento gia' fatto.
    I 2 s iniziali lasciano a uvicorn il tempo di aprire la porta: la finestra e il custode vedono
    il processo vivo e non ne lanciano un altro."""
    time.sleep(2)
    try:
        evento, esito = _mt5_avvia_o_aggancia_ripristino()
        evento.wait()
        if not esito.get("ok"):
            # Nessuna credenziale salvata: ci si aggancia comunque al terminale, cosi' il
            # "Connetti" dell'app trova la parte lenta gia' pagata.
            mt5.initialize()
    except Exception:
        pass


def _mt5_avvia_ripristino_in_background():
    """Usata da /health: fa partire il ripristino se serve (o si aggancia a uno gia' in corso),
    senza mai aspettare il risultato."""
    _mt5_avvia_o_aggancia_ripristino()


# MISURATO (3 dicembre 2026): col solo tetto su initialize()/login() (vedi sopra) il ciclo di
# riavvii del ponte e il blocco del login nell'app NON si fermavano. Causa: account_info() e
# shutdown(), chiamati PRIMA di initialize()/login() dentro _mt5_tenta_ripristino_corpo, non
# accettano nessun parametro di tempo nella libreria MetaTrader5 - quando il canale era davvero
# incastrato, uno di questi due poteva restare bloccato senza limite, prima che il tetto su
# initialize()/login() avesse la possibilita' di intervenire. Cura: chi aspetta il risultato
# (questa funzione, usata da /positions e da ogni ordine) non aspetta mai piu' di
# _MT5_RIPRISTINO_ATTESA_MAX_S secondi, qualunque sia la chiamata mt5.* che si e' incastrata - il
# tentativo vero, se piu' lento di questo, resta comunque in corso in sottofondo (lo stesso
# meccanismo di /health) e puo' finire piu' tardi da solo.
def _mt5_ripristina_se_necessario():
    """Ristabilisce il collegamento MT5 caduto, usando le credenziali date a /connect.

    Ritorna True se MT5 risponde, entro _MT5_RIPRISTINO_ATTESA_MAX_S secondi al massimo. Chiamata
    dal percorso caldo: /positions e prima di ogni ordine."""
    evento, esito = _mt5_avvia_o_aggancia_ripristino()
    evento.wait(timeout=_MT5_RIPRISTINO_ATTESA_MAX_S)
    return bool(esito.get("ok"))


# IMPOSTAZIONI DEL BOT: una copia sul disco del computer, oltre al localStorage del browser.
# Il proprietario ha chiesto che le scelte del Master e dei singoli indicatori restino salvate
# quando riavvia l'app. localStorage puo' essere svuotato (aggiornamento, cache, finestra nuova):
# qui c'e' la copia autorevole, con timestamp, che l'app rilegge all'avvio. Nessuna credenziale.
#
# MISURATO (1 dicembre 2026, sera): SEGNALATO dal proprietario come "le impostazioni del bot
# continuano a resettarsi ai valori di default e non vengono salvate in memoria". Questo file
# usava `_radice_progetto()`, che calcola la cartella risalendo da `__file__` SENZA distinguere
# il caso .exe installato: in modalita' onefile PyInstaller `__file__` sta dentro
# `sys._MEIPASS`, una cartella temporanea NUOVA a ogni singolo avvio (vedi `_app_base_dir()` sopra,
# che invece gestisce correttamente questo caso). Risultato: `dati/impostazioni_bot.json` veniva
# scritto dentro quella cartella temporanea e sparita al riavvio successivo — la copia su disco
# non veniva mai davvero ritrovata, quindi l'app ripartiva sempre dai valori di default.
# Cura: stessa cartella stabile di `_cartella_app_aggiornata()` (accanto all'eseguibile quando
# scrivibile, altrimenti %LOCALAPPDATA%), MAI dentro `sys._MEIPASS`.
def _cartella_dati_bot():
    # FBL_CARTELLA_DATI vince su tutto. Serve a due cose, e la seconda e' la ragione per cui
    # esiste: (1) il proprietario puo' spostare i dati senza ricompilare; (2) i banchi del
    # ponte possono scrivere in una cartella temporanea invece che in quella vera. Fino all'8
    # dicembre 2026 non si poteva, e il risultato era che ogni collaudo CANCELLAVA
    # dati/ordini_ponte.json - il giornale con 500 voci su chi apre le posizioni - senza che
    # nessun test diventasse rosso. Vedi laboratorio/ponte/conftest.py.
    scritta = os.environ.get("FBL_CARTELLA_DATI")
    if scritta and str(scritta).strip():
        c = str(scritta).strip()
        try:
            os.makedirs(c, exist_ok=True)
        except Exception:
            pass
        return c
    if getattr(sys, "frozen", False):
        candidati = [os.path.join(os.path.dirname(sys.executable), "dati"),
                     os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"),
                                  "ForexBacktestLAB", "dati")]
        for c in candidati:
            try:
                os.makedirs(c, exist_ok=True)
                prova = os.path.join(c, ".prova")
                with open(prova, "w", encoding="utf-8") as f:
                    f.write("x")
                os.remove(prova)
                return c
            except Exception:
                continue
        # nessuna delle due scrivibile: si torna al primo candidato, la rotta dira' l'errore
        return candidati[0]
    return os.path.join(_radice_progetto(), "dati")


_IMPOSTAZIONI_BOT_FILE = os.path.join(_cartella_dati_bot(), "impostazioni_bot.json")


# ===================== CREDENZIALI MT5 SU DISCO, CIFRATE (richiesto esplicitamente) ===========
#
# RICHIESTO DAL PROPRIETARIO (2 dicembre 2026, notte), dopo che una sentinella nuova ha
# mostrato MT5 scollegato per piu' di un'ora senza che nulla lo correggesse: «salva le
# credenziali su disco» (cifrate), cosi' il ponte si ricollega da solo dopo un riavvio, senza
# bisogno che una pagina del browser sia aperta a chiamare /connect.
#
# MISURATO quello stesso giorno: le credenziali restavano SOLO in RAM (vedi il commento sopra
# _MT5_CREDENZIALI, "mai su disco, mai nei log" - era la scelta di sicurezza di prima). Il
# custode riavvia il ponte quando /health non risponde, ma /health risponde comunque "ok" anche
# con MT5 scollegato (e' la salute del PONTE, non di MT5): un riavvio del ponte svuota la RAM e
# nessuno se ne accorge finche' non lo si va a controllare a mano. Fra le 20:54 e le 22:11 il
# ponte e' stato riavviato tre volte (due dal custode, una a mano) e MT5 e' rimasto scollegato
# quasi sempre, perche' ogni riavvio perdeva le credenziali e nessuna pagina era aperta per
# rimetterle.
#
# CIFRATURA: DPAPI di Windows (CryptProtectData/CryptUnprotectData), legata all'utente Windows
# CORRENTE su QUESTO PC - nessuna libreria esterna, nessuna password scelta da noi da
# proteggere a sua volta. Un file copiato su un altro PC o letto da un altro utente Windows non
# si decifra: torna None, non un'eccezione che blocca il ponte.
class _DatiCifratiDPAPI(ctypes.Structure):
    _fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _dpapi_proteggi(dati: bytes):
    """Cifra `dati` con CryptProtectData. None se non su Windows o se la cifratura fallisce
    (non deve mai interrompere /connect: il peggio che succede e' non salvare su disco)."""
    if os.name != "nt":
        return None
    try:
        buf_in = ctypes.create_string_buffer(dati, len(dati))
        blob_in = _DatiCifratiDPAPI(len(dati), ctypes.cast(buf_in, ctypes.POINTER(ctypes.c_char)))
        blob_out = _DatiCifratiDPAPI()
        ok = ctypes.windll.crypt32.CryptProtectData(
            ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out))
        if not ok:
            return None
        try:
            return ctypes.string_at(blob_out.pbData, blob_out.cbData)
        finally:
            ctypes.windll.kernel32.LocalFree(blob_out.pbData)
    except Exception:
        return None


def _dpapi_sblocca(dati: bytes):
    """Decifra `dati` cifrati da _dpapi_proteggi. None se non si puo' (altro utente, altro PC,
    file corrotto): mai un'eccezione che blocca il ponte o il ripristino di MT5."""
    if os.name != "nt":
        return None
    try:
        buf_in = ctypes.create_string_buffer(dati, len(dati))
        blob_in = _DatiCifratiDPAPI(len(dati), ctypes.cast(buf_in, ctypes.POINTER(ctypes.c_char)))
        blob_out = _DatiCifratiDPAPI()
        ok = ctypes.windll.crypt32.CryptUnprotectData(
            ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out))
        if not ok:
            return None
        try:
            return ctypes.string_at(blob_out.pbData, blob_out.cbData)
        finally:
            ctypes.windll.kernel32.LocalFree(blob_out.pbData)
    except Exception:
        return None


_CREDENZIALI_MT5_FILE = os.path.join(_cartella_dati_bot(), "mt5_credenziali.bin")


def _credenziali_mt5_salva(login, password: str, server: str) -> None:
    """Chiamata da /connect dopo un login riuscito. Nessuna eccezione deve risalire fino alla
    risposta HTTP: un salvataggio fallito lascia l'app connessa adesso, solo senza il
    ripristino automatico al prossimo riavvio del ponte."""
    try:
        corpo = json.dumps({"login": login, "password": password, "server": server}).encode("utf-8")
        cifrato = _dpapi_proteggi(corpo)
        if cifrato is None:
            _log_bridge("[CredenzialiMT5] salvataggio saltato: DPAPI non disponibile su questo sistema.")
            return
        os.makedirs(os.path.dirname(_CREDENZIALI_MT5_FILE), exist_ok=True)
        with open(_CREDENZIALI_MT5_FILE, "wb") as f:
            f.write(cifrato)
    except Exception as exc:
        _log_bridge("[CredenzialiMT5] salvataggio fallito: %s" % exc)


def _credenziali_mt5_carica():
    """None se non ci sono credenziali salvate, o se non si decifrano su questo PC/utente."""
    try:
        with open(_CREDENZIALI_MT5_FILE, "rb") as f:
            cifrato = f.read()
    except OSError:
        return None
    chiaro = _dpapi_sblocca(cifrato)
    if chiaro is None:
        return None
    try:
        dati = json.loads(chiaro.decode("utf-8"))
        if dati.get("login") and dati.get("password") and dati.get("server"):
            return dati
    except Exception:
        pass
    return None


def _credenziali_mt5_elimina() -> None:
    """Chiamata dal "Disconnetti" manuale: una disconnessione VOLUTA deve restare disconnessa
    anche dopo un riavvio del ponte, non farsi annullare dal file salvato."""
    try:
        os.remove(_CREDENZIALI_MT5_FILE)
    except OSError:
        pass


# ===================== SUPERVISORE DEL CUSTODE: vive DENTRO il ponte, non in un'attivita' =====
# ===================== pianificata di Windows a parte. =====================================
#
# SEGNALATO DAL PROPRIETARIO (2 dicembre 2026, sera): «non dobbiamo pianificarlo come attivita'
# pianificata... quando attiviamo i pulsanti deve attivarsi lo script, se lo disattiviamo si
# disattiva. Non che lo devo avviare io o un meccanismo esterno. E' un problema di fondo». Prima
# il custode (custode_processi.py, che tiene vivi analista/esecutore/monitor/decisore/ecc.)
# partiva SOLO da un'attivita' pianificata "al login": se il custode moriva durante il giorno
# (e' successo: morto alle 19:18, nessuno se ne accorgeva fino alle 21:12, quasi 3 ore di buco),
# nessuno lo rialzava finche' non si rifaceva il login. Cura: il ponte stesso - che il
# proprietario accende e spegne con l'app - tiene vivo il custode con un controllo periodico
# proprio, cosi' l'intera automazione dipende da UN SOLO interruttore: il ponte acceso o spento.
#
# Il custode resta lo stesso script di sempre (gia' testato, gia' con l'anti-doppione): qui si
# avvia SOLO lui come sottoprocesso, non si duplica la sua logica di riavvio dei 7 loop.
#
# Percorso configurabile perche' questo file del ponte e' lo stesso per chi lo installa: senza
# un repository di sviluppo clonato sul computer (il caso normale di un installer), il file di
# configurazione sotto semplicemente non esiste e il supervisore non fa nulla - nessuna
# regressione per nessun altro.
_CUSTODE_CONFIG_FILE = os.path.join(_cartella_dati_bot(), "custode_avvio.json")
_custode_supervisore_avviato = False


def _custode_config():
    try:
        with open(_CUSTODE_CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        if not isinstance(cfg, dict):
            return None
        script = cfg.get("script")
        python_exe = cfg.get("python") or sys.executable
        cwd = cfg.get("cwd") or os.path.dirname(script or "")
        if not script or not os.path.isfile(script):
            return None
        return {"script": script, "python": python_exe, "cwd": cwd}
    except Exception:
        return None


def _custode_vivo(script_path: str) -> bool:
    """Prima tentativo LEGGERO: il custode scrive il proprio pid in custode_processi_pid.txt
    all'avvio (SEGNALATO 2 dicembre 2026, risolto in custode_processi.py); un controllo con
    tasklist su QUEL pid non apre nessuna finestra e non scansiona tutto il sistema. La
    scansione PowerShell completa resta solo come ripiego per una copia del custode troppo
    vecchia per scrivere il file, o se il file manca per qualunque motivo - cosi' la causa di
    fondo (nessun modo leggero di saperlo) e' risolta, non solo nascosta con CREATE_NO_WINDOW."""
    try:
        pid_file = os.path.join(os.path.dirname(script_path), "risultati", "custode_processi_pid.txt")
        with open(pid_file, "r", encoding="utf-8") as f:
            pid = int(f.read().strip())
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                             capture_output=True, text=True, timeout=10,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if str(pid) in (out.stdout or ""):
            return True
    except Exception:
        pass
    try:
        ps = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_Process | "
             "Where-Object { $_.CommandLine -like '*" + os.path.basename(script_path) + "*' } | "
             "Select-Object -ExpandProperty ProcessId"],
            capture_output=True, text=True, timeout=15,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return bool((ps.stdout or "").strip())
    except Exception:
        return False


def _custode_avvia_se_serve():
    cfg = _custode_config()
    if not cfg:
        return
    try:
        if _custode_vivo(cfg["script"]):
            return
        subprocess.Popen([cfg["python"], cfg["script"]], cwd=cfg["cwd"],
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                          close_fds=True)
        _log_bridge("[Custode] avviato dal ponte (non era vivo): " + cfg["script"])
    except Exception as exc:
        _log_bridge("[Custode] avvio fallito: " + str(exc))


def _custode_supervisore_corpo():
    time.sleep(5)  # lascia che il ponte finisca di avviarsi prima del primo controllo
    while True:
        try:
            _custode_avvia_se_serve()
        except Exception:
            pass
        time.sleep(60)


def _avvia_supervisore_custode_se_serve():
    """Un solo thread per processo: chiamata ad ogni avvio del ponte."""
    global _custode_supervisore_avviato
    if _custode_supervisore_avviato:
        return
    _custode_supervisore_avviato = True
    threading.Thread(target=_custode_supervisore_corpo, daemon=True,
                      name="custode-supervisore").start()


_avvia_supervisore_custode_se_serve()
# NOTA: nessuna chiamata di ripristino MT5 qui all'avvio del modulo - e' deliberato. Il
# custode chiama /health ogni 60s (uno dei suoi "servizi" sorvegliati) qualunque cosa succeda,
# e /health gia' avvia _mt5_avvia_ripristino_in_background() quando MT5 non e' connesso (vedi
# piu' sopra): entro un giro del custode (<=60s) da un riavvio del ponte, il ripristino con le
# credenziali salvate su disco parte comunque da solo. Una seconda chiamata qui, a import del
# modulo, sarebbe ridondante e - in un test che importa bridge con un MetaTrader5 finto e un
# file di credenziali reale ancora presente da una sessione precedente - rischierebbe di
# scattare PRIMA che il test possa sostituire il percorso del file, inquinando il banco.


class ImpostazioniBotRequest(BaseModel):
    dati: dict
    salvato_at: Optional[str] = None


@app.get("/impostazioni-bot")
def impostazioni_bot_leggi():
    try:
        if not os.path.isfile(_IMPOSTAZIONI_BOT_FILE):
            return {"ok": True, "dati": None, "salvato_at": None}
        with open(_IMPOSTAZIONI_BOT_FILE, "r", encoding="utf-8") as f:
            corpo = json.load(f)
        return {"ok": True, "dati": corpo.get("dati"), "salvato_at": corpo.get("salvato_at")}
    except Exception as exc:
        return {"ok": False, "dati": None, "salvato_at": None, "errore": str(exc)}


@app.post("/impostazioni-bot")
def impostazioni_bot_salva(body: ImpostazioniBotRequest):
    try:
        cartella = os.path.dirname(_IMPOSTAZIONI_BOT_FILE)
        os.makedirs(cartella, exist_ok=True)
        temporaneo = _IMPOSTAZIONI_BOT_FILE + ".tmp"
        with open(temporaneo, "w", encoding="utf-8") as f:
            json.dump({"dati": body.dati, "salvato_at": body.salvato_at or datetime.datetime.now(datetime.timezone.utc).isoformat()},
                      f, ensure_ascii=False, indent=2)
        os.replace(temporaneo, _IMPOSTAZIONI_BOT_FILE)
        return {"ok": True, "file": _IMPOSTAZIONI_BOT_FILE}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Impossibile salvare le impostazioni del bot: {exc}")


# Il browser calcola i segnali di NOVE meccanismi di apertura (pull back, No-Wick e le sette
# regole del motore: sweep, ifvg_sweep, ifvg_inv, trendline, hs, hs_retest, triangoli). Prima di
# questo endpoint, Python riscriveva da zero la propria lettura dei pattern ICT (monitor_live_
# opportunita.py) invece di leggere i segnali VERI gia' calcolati dall'app - due cervelli diversi
# che potevano non vedere le stesse opportunita'. Qui il browser scrive OGNI candidato, accettato
# o scartato con il motivo, cosi' Python puo' leggere i segnali reali di TUTTI gli indicatori,
# non solo due. Nessun ordine viene deciso qui: e' solo il registro di cosa l'app ha proposto.
_SEGNALI_CANDIDATI_FILE = os.path.join(_cartella_dati_bot(), "segnali_candidati_browser.json")
_SEGNALI_CANDIDATI_TETTO = 1000


class SegnaleCandidatoRequest(BaseModel):
    indicatore: str
    asset: str
    direzione: str
    entry: Optional[float] = None
    sl: Optional[float] = None
    tp: Optional[float] = None
    lots: Optional[float] = None
    chiave: Optional[str] = None
    accettato: bool
    motivo: Optional[str] = None
    tempo: Optional[str] = None


@app.post("/segnali/candidato")
def segnali_candidato_scrivi(body: SegnaleCandidatoRequest):
    try:
        cartella = os.path.dirname(_SEGNALI_CANDIDATI_FILE)
        os.makedirs(cartella, exist_ok=True)
        voci = []
        if os.path.isfile(_SEGNALI_CANDIDATI_FILE):
            try:
                with open(_SEGNALI_CANDIDATI_FILE, "r", encoding="utf-8") as f:
                    voci = json.load(f) or []
            except Exception:
                voci = []
        voce = body.model_dump()
        voce["tempo"] = voce.get("tempo") or datetime.datetime.now(datetime.timezone.utc).isoformat()
        voci.append(voce)
        if len(voci) > _SEGNALI_CANDIDATI_TETTO:
            voci = voci[-_SEGNALI_CANDIDATI_TETTO:]
        temporaneo = _SEGNALI_CANDIDATI_FILE + ".tmp"
        with open(temporaneo, "w", encoding="utf-8") as f:
            json.dump(voci, f, ensure_ascii=False, indent=2)
        os.replace(temporaneo, _SEGNALI_CANDIDATI_FILE)
        return {"ok": True, "totale": len(voci)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Impossibile scrivere il segnale candidato: {exc}")


@app.get("/segnali/candidati")
def segnali_candidati_leggi(dopo: Optional[str] = None):
    try:
        if not os.path.isfile(_SEGNALI_CANDIDATI_FILE):
            return {"ok": True, "voci": []}
        with open(_SEGNALI_CANDIDATI_FILE, "r", encoding="utf-8") as f:
            voci = json.load(f) or []
        if dopo:
            voci = [v for v in voci if str(v.get("tempo") or "") > dopo]
        return {"ok": True, "voci": voci}
    except Exception as exc:
        return {"ok": False, "voci": [], "errore": str(exc)}


def _canale_trading_ancora_rotto() -> bool:
    """Conferma se il guasto misurato il 3 dicembre 2026 notte (order_send che torna None con
    account_info()/positions_get() sani) e' ancora presente. Usata da /health SOLO dopo che un
    vero order_send ha gia' fallito (_mt5_canale_trading_rotto). Da quando l'invio ordini vive
    nel worker separato (mt5_order_worker.py, porta 8002 - vedi il commento sopra
    _mt5_order_worker_proc), la conferma va chiesta A LUI con un order_check() - un order_check()
    fatto QUI, nel processo di bridge.py, non direbbe piu' niente sul canale che conta davvero."""
    return not _worker_canale_ordini_vivo()


import concurrent.futures as _cf

# /health NON DEVE MAI RESTARE SENZA RISPOSTA (3 dicembre 2026, misurato dal vivo): e' la rotta che
# guardano il launcher ("Sto avviando...") e il custode (che riavvia il ponte se tace). Come rotta
# `def` girava nello stesso gruppo di thread delle altre rotte: quando quel gruppo era pieno di
# richieste in coda sul lock MT5, /health non partiva nemmeno. Ora la rotta HTTP e' `async`: gira
# sul ciclo di eventi, non ha bisogno di un thread libero del gruppo, e il lavoro vero (health()
# qui sotto, invariata) va in un piccolo esecutore tutto suo con un tetto di tempo. Se il tetto
# scade si risponde comunque 200 con lo stato noto e "mt5_occupato": il processo e' VIVO, solo
# impegnato, e il custode non deve ucciderlo.
_HEALTH_ESECUTORE = _cf.ThreadPoolExecutor(max_workers=2, thread_name_prefix="health")
_HEALTH_TETTO_S = 5


@app.get("/health")
async def health_http():
    loop = asyncio.get_running_loop()
    try:
        return await asyncio.wait_for(loop.run_in_executor(_HEALTH_ESECUTORE, health),
                                      _HEALTH_TETTO_S)
    except asyncio.TimeoutError:
        if not mt5_connected:
            _mt5_avvia_ripristino_in_background()
        return {"status": "ok", "app": versione_servita(),
                "mt5_connesso": bool(mt5_connected), "mt5_ripristinato": False,
                "mt5_occupato": True}


@app.get("/squadra/stato")
async def squadra_stato_http():
    """Chi sta lavorando al progetto, adesso. SOLA LETTURA: non apre, non chiude, non ordina.

    Chiesta dal proprietario l'8 dicembre 2026, quando il terzo (FreeLLMAPI) e' entrato nella
    squadra: «collegalo al ponte insieme a open code». Il ponte e' la porta unica degli ordini
    ed e' l'unica cosa che gira sempre: e' il posto giusto per dire chi c'e'.

    Nessuno dei tre puo' aprire posizioni da qui. Gli apritori restano quelli che passano la
    guardia `_ensure_apritore_autorizzato`, e i nomi della squadra NON sono fra quelli.
    """
    import urllib.request as _u

    radice = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

    def _eta_minuti(percorso):
        try:
            return round((time.time() - os.path.getmtime(percorso)) / 60.0, 1)
        except Exception:
            return None

    # OpenCode: vive se il risvegliatore gli ha dato un turno di recente. Il suo giornale e'
    # l'unica prova; scrivere nella bacheca non chiama nessuno (misurato l'8 dicembre 2026).
    log_oc = os.path.join(radice, "cervello", "SQUADRA", "LOG-RISVEGLIATORE.md")
    oc = {"nome": "OpenCode", "ruolo": "esegue: collaudi, misure, esplorazione",
          "ultimo_turno_minuti_fa": _eta_minuti(log_oc)}

    # Il terzo: si misura chiedendoglielo, non si deduce.
    terzo = {"nome": "FreeLLMAPI", "ruolo": "lingua: legge, riassume, estrae. Mai i numeri",
             "vivo": False, "modelli": None, "motivo": None}
    try:
        porta_t = 31415
        try:
            with open(os.path.join(os.environ.get("APPDATA", ""), "FreeLLMAPI",
                                   "config.json"), encoding="utf-8") as f:
                porta_t = int(json.load(f).get("port") or porta_t)
        except Exception:
            pass
        with _u.urlopen(f"http://127.0.0.1:{porta_t}/health", timeout=3) as r:
            terzo["vivo"] = r.status == 200
    except Exception as e:
        terzo["motivo"] = f"{type(e).__name__}"

    log_terzo = os.path.join(radice, "cervello", "SQUADRA", "LOG-TERZO.md")
    terzo["ultimo_lavoro_minuti_fa"] = _eta_minuti(log_terzo)

    return {
        "squadra": [
            {"nome": "Claude Code", "ruolo": "decide, corregge, verifica, pubblica"},
            oc,
            terzo,
        ],
        "apritore_unico": "nessuno della squadra puo' aprire posizioni: la guardia e' "
                          "_ensure_apritore_autorizzato sulle rotte /order/*",
        "apritori_bloccati": list(_apritori_bloccati()),
    }


def _challenge_health_snapshot():
    """Stato challenge/funded read-only per /health (nessun lock MT5, nessun ordine)."""
    base = {
        "attiva": False,
        "stato": "sconosciuto",
        "contesto": "sconosciuto",
        "fase": None,
        "limiti_attivi": {},
        "motivo_blocco": None,
        "motivo": None,
        "capitale_iniziale": None,
        "balance_picco": None,
    }
    # 1) import modulo sorgente (repo) se disponibile
    try:
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        cand = [
            os.path.join(root, "laboratorio", "ricerca_strategie"),
            os.path.join(os.getcwd(), "laboratorio", "ricerca_strategie"),
        ]
        for d in cand:
            if d not in sys.path and os.path.isdir(d):
                sys.path.insert(0, d)
        from stato_challenge import carica_stato_challenge, sintesi_challenge_per_health
        return sintesi_challenge_per_health(carica_stato_challenge())
    except Exception:
        pass
    # 2) fallback: lettura diretta JSON (solo lettura)
    try:
        possibili = [
            os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")),
                         "laboratorio", "ricerca_strategie", "risultati", "STATO_CHALLENGE.json"),
            os.path.join(os.getcwd(), "laboratorio", "ricerca_strategie", "risultati", "STATO_CHALLENGE.json"),
        ]
        for pjson in possibili:
            if os.path.exists(pjson):
                with open(pjson, "r", encoding="utf-8") as f:
                    dati = json.load(f)
                if isinstance(dati, dict):
                    limiti = dati.get("limiti_attivi") if isinstance(dati.get("limiti_attivi"), dict) else {}
                    out = dict(base)
                    out.update({
                        "attiva": bool(dati.get("modalita") == "challenge" or dati.get("stato") in ("in_corso", "superata", "funded", "fallita")),
                        "stato": dati.get("stato"),
                        "contesto": dati.get("contesto") or ("funded" if dati.get("stato") == "funded" else "challenge"),
                        "fase": dati.get("fase_nome") or dati.get("contesto"),
                        "fase_dettaglio": {"indice": dati.get("fase", dati.get("fase_corrente")), "nome": dati.get("fase_nome")},
                        "limiti_attivi": {
                            "rischio_per_operazione_pct": limiti.get("rischio_per_operazione_pct", dati.get("rischio_per_operazione_pct")),
                            "max_daily_drawdown_pct": limiti.get("max_daily_drawdown_pct", dati.get("limite_daily_dd_pct")),
                            "max_total_drawdown_pct": limiti.get("max_total_drawdown_pct", dati.get("limite_total_dd_pct")),
                            "dd_cap_pct": limiti.get("max_total_drawdown_pct", dati.get("limite_total_dd_pct")),
                            "max_posizioni_aperte": limiti.get("max_posizioni_aperte"),
                            "max_margine_pct": limiti.get("max_margine_pct"),
                            "min_days": limiti.get("min_days", dati.get("min_days")),
                            "giorni_min": limiti.get("min_days", dati.get("min_days")),
                        },
                        "motivo_blocco": dati.get("motivo"),
                        "motivo": dati.get("motivo"),
                        "capitale_iniziale": dati.get("equity_iniziale"),
                        "balance_picco": dati.get("equity_picco"),
                        "equity_iniziale": dati.get("equity_iniziale"),
                        "equity_picco": dati.get("equity_picco"),
                        "sfida_superata": dati.get("sfida_superata"),
                        "aggiornato_utc": dati.get("aggiornato_utc"),
                    })
                    return out
    except Exception:
        pass
    return base


def health():
    # `app` dice QUALE app il ponte sta servendo e da dove l'ha presa. Serve a non indovinare:
    # il difetto piu' lungo di questo progetto e' stato un utente che usava una versione vecchia
    # senza saperlo, e segnalava difetti gia' corretti.
    #
    # CURA (2 dicembre 2026, sera): questa rotta NON deve mai attendere un ripristino MT5 vero e
    # proprio (shutdown+initialize+login al broker) - vedi la nota sopra
    # _mt5_avvia_ripristino_in_background per il motivo. Se risulta scollegato, il tentativo
    # parte in sottofondo e la risposta riflette lo stato di un istante prima.
    if not mt5_connected:
        _mt5_avvia_ripristino_in_background()
    out = {"status": "ok", "app": versione_servita(),
           "mt5_connesso": bool(mt5_connected),
           "mt5_ripristinato": False}
    try:
        # Stesso motivo: anche questa account_info() passa dal lock unico _mt5_api_lock. Si
        # prova a prenderlo con un tetto breve - se in quel momento e' occupato da un
        # ripristino in corso altrove, si salta senza aspettare: l'ultimo conto noto resta
        # quello di prima, /health risponde comunque entro pochi istanti.
        info = None
        if mt5 and mt5_connected and _mt5_api_lock.acquire(timeout=1.5):
            try:
                info = mt5.account_info()
            finally:
                _mt5_api_lock.release()
        if info is not None:
            login = getattr(info, "login", None)
            server = getattr(info, "server", None)
            login_s = str(login) if login is not None else None
            server_s = str(server) if server is not None else None
            if login_s != _bridge_account_last.get("login") or server_s != _bridge_account_last.get("server"):
                _bridge_account_last["login"] = login_s
                _bridge_account_last["server"] = server_s
                _bridge_account_last["changed_at"] = time.time()
            out["mt5_account"] = {"login": login_s, "server": server_s, "name": str(getattr(info, "name", "") or "")}
            out["mt5_account_changed_at"] = _bridge_account_last.get("changed_at")
    except Exception:
        pass
    # SOLO dopo un vero order_send gia' fallito con esito ignoto: una conferma leggera (nessun
    # ordine eseguito) prima di dire al custode "riavviami" (gia' autorizzato dal proprietario
    # per questo preciso servizio - vedi _mt5_canale_trading_rotto sopra).
    global _mt5_canale_trading_rotto
    try:
        out["challenge"] = _challenge_health_snapshot()
    except Exception:
        out["challenge"] = {"attiva": False, "stato": "errore_lettura", "contesto": "sconosciuto",
                            "fase": None, "limiti_attivi": {}, "motivo_blocco": "errore_lettura",
                            "motivo": "errore_lettura", "capitale_iniziale": None, "balance_picco": None}
    if mt5_connected and _mt5_canale_trading_rotto:
        if _canale_trading_ancora_rotto():
            out["status"] = "degradato"
            out["mt5_canale_trading"] = "rotto"
            raise HTTPException(status_code=503, detail=out)
        _mt5_canale_trading_rotto = False
    return out


@app.post("/aggiorna-app")
def aggiorna_app(request: Request):
    """Riscarica subito app.html+sw.js dal sito. Solo dal computer: da remoto non si tocca
    l'installazione di qualcun altro."""
    if not _accesso.richiesta_locale(request):
        raise HTTPException(status_code=403, detail="L'aggiornamento dell'app si chiede dal computer.")
    ok, msg = scarica_app_aggiornata()
    return {"ok": ok, "messaggio": msg, "app": versione_servita()}


# ===================== AGGIORNARE IL PROGRAMMA, NON SOLO LA PAGINA =====================
#
# SEGNALATO dal proprietario: «quando premiamo aggiorna l'app, carica la nuova impaginazione ma
# non scarica ForexBacktestLAB.exe. Ogni volta devo andare su collegamento, spegnere il terminale
# MT5, premere connetti e mettermi a scaricare i pacchetti a mano. Deve essere un sistema di
# aggiornamento come in qualsiasi altra app del mondo: l'utente preme aggiorna e basta».
#
# Ha ragione anche sulla parte tecnica: un SITO non puo' avviare un programma - lo vieta la
# sicurezza del browser, e per fortuna. Ma QUESTO processo gira gia' sul computer dell'utente,
# con i suoi permessi: avviare un installer e' esattamente il genere di cosa che puo' fare, ed e'
# come si aggiornano tutti i programmi del mondo.
#
# DUE REGALI INASPETTATI, misurati il 28 ottobre 2026 invece di darli per scontati:
#  1. L'installer scrive gia' la versione e la cartella nel registro di Windows
#     (DisplayVersion e InstallLocation sotto la chiave di disinstallazione): il ponte sa quanto
#     e' vecchio senza che si debba inventare un numero di versione da iniettare in compilazione.
#  2. `PrivilegesRequired=lowest` in installer.iss: l'installazione non chiede l'autorizzazione
#     di Windows. Senza quello, un aggiornamento silenzioso sarebbe impossibile - comparirebbe
#     un avviso da confermare, e saremmo punto e a capo.
#
# E UN EFFETTO COLLATERALE CHE VALE DA SOLO: un file scaricato dal BROWSER si porta dietro il
# marchio «arrivato da internet», ed e' quello a far comparire «mantieni il file» e «Windows ha
# protetto il PC». Un file scaricato da qui non ce l'ha. Quindi questo aggiornamento, oltre a
# risparmiare la fatica, fa sparire anche quegli avvisi per chi l'app ce l'ha gia' installata.
_CHIAVE_DISINSTALLAZIONE = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{8F1C6E1A-7B2D-4E3F-9C41-FBLAB00000001}_is1"
URL_PACCHETTO = "https://github.com/pietro-santini/Forex-Backtest.LAB/releases/latest/download/ForexBacktestLAB_Setup.exe"
# Il pacchetto vero pesa quasi 100 MB: sotto i 20 non e' lui, e' una pagina di errore travestita
# o uno scaricamento interrotto. Meglio accorgersene qui che lanciarlo e rompere l'installazione.
_PACCHETTO_MINIMO_BYTE = 20 * 1024 * 1024


def versione_programma_installata():
    """La versione dell'ESEGUIBILE (non della pagina), letta dal registro dove l'ha scritta
    l'installer. None se non si riesce a leggerla: non si inventa un numero, perche' su un
    numero inventato si prenderebbero decisioni vere."""
    try:
        import winreg
        for radice in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(radice, _CHIAVE_DISINSTALLAZIONE) as k:
                    return winreg.QueryValueEx(k, "DisplayVersion")[0]
            except OSError:
                continue
    except Exception:
        pass
    return None


def _tupla(v):
    try:
        return tuple(int(x) for x in str(v).strip().split("."))
    except Exception:
        return None


def aggiorna_programma_dettaglio(timeout=300, versione_voluta=None):
    """Scarica il pacchetto e lo avvia. Torna {ok, messaggio, avviato}.
    
    PERCHE' ESISTE "avviato", OLTRE A "ok" (4 novembre 2026). SEGNALATO dal proprietario:
    "ho premuto il tasto aggiorna e non mi ha chiuso l'applicazione, non mi ha fatto nulla,
    cioe' e' stato molto istantaneo". CAUSA: questa funzione rispondeva ok=True in DUE casi
    diversi - "installazione avviata" e "non c'e' niente da installare" - e l'app guardava solo
    ok. Nel secondo caso mostrava "installazione in corso, l'app si riavvia da sola" e lasciava
    il velo sullo schermo mentre non era partito niente. Un esito vero detto in modo ambiguo e'
    peggio di un errore: l'errore almeno si vede.
    """
    """Scarica il pacchetto di installazione e lo avvia in silenzio. Restituisce (esito, messaggio).

    NON esce da solo: ci pensa l'installer, che usa il Gestore riavvii di Windows per chiudere
    questo processo e sostituire l'eseguibile. Uscire noi per primi lascerebbe l'utente senza
    ponte per tutto il tempo dell'installazione, e senza niente a cui tornare se fallisce."""
    if os.name != "nt":
        return {"ok": False, "avviato": False, "messaggio": "l'aggiornamento del programma vale solo su Windows"}
    installata = versione_programma_installata()

    # CONTRO CHE COSA SI CONFRONTA: LA VERSIONE PUBBLICATA, NON LA PAGINA SUL DISCO.
    #
    # MISURATO sul PC del proprietario il 14 novembre 2026, premendo il pulsante Aggiorna:
    # installata 2.2.46, pubblicata su GitHub 2.2.47, e il ponte ha risposto «sei gia' a posto».
    # Nel log c'e' il POST /aggiorna-programma arrivato, quindi l'app aveva chiesto bene: era
    # questa funzione a rifiutare.
    #
    # LA CAUSA: `pubblicata` veniva letta da `_versione_di(_CARTELLA_APP)`, cioe' dalla COPIA
    # DELLA PAGINA CHE ABBIAMO SUL DISCO - che dopo un aggiornamento riuscito vale sempre quanto
    # il programma installato. Due numeri che si muovono insieme non possono mai dire che c'e'
    # qualcosa di nuovo: il confronto era destinato a rispondere «no» per costruzione.
    # E' la stessa confusione gia' corretta dal lato dell'app («si chiedeva al ponte QUALE COPIA
    # stesse servendo»): la cura era stata applicata solo meta'.
    #
    # Adesso: chi chiama dice CHE VERSIONE vuole installare (l'app la sa, l'ha letta dalla
    # release). Il freno «mai indietro» resta, ma misurato sulla cosa giusta. Senza quel dato si
    # ricade sul vecchio confronto, che e' sbagliato in difetto - non installa quando potrebbe -
    # e quindi non fa danni: non si inventa un aggiornamento che nessuno ha chiesto.
    pubblicata = None
    if versione_voluta:
        try:
            if _tupla(str(versione_voluta)):
                pubblicata = str(versione_voluta)
        except Exception:
            pubblicata = None
    if pubblicata is None:
        try:
            v = _versione_di(_CARTELLA_APP) or _versione_di(_BASE_DIR)
            pubblicata = ".".join(map(str, v)) if v else None
        except Exception:
            pass
    ti, tp = _tupla(installata), _tupla(pubblicata)
    if ti and tp and ti >= tp:
        # OK ma NON avviato: non c'era niente da fare, e dirlo e' il punto di tutta questa cura.
        return {"ok": True, "avviato": False,
                "messaggio": "il programma e' gia' alla %s: non c'e' niente da installare" % installata}

    tmp = os.path.join(tempfile.gettempdir(), "ForexBacktestLAB_Setup_nuovo.exe")
    # IL PACCHETTO SI SCARICA A PEZZI, SU FILE, NON TUTTO IN MEMORIA (12 novembre 2026).
    #
    # SEGNALATO dal proprietario: «ho pigiato il tasto aggiorna e l'app mi e' crashata». E non
    # era la prima volta: lo stesso identico sintomo e' nel commento qui sotto, 3 novembre.
    # MISURATO: il Setup pesa 123 MB. `r.read()` li prendeva TUTTI in memoria in un colpo, e
    # il processo del ponte (97 MB di normale) si gonfiava oltre i 220 - su un computer gia'
    # al 70-85% di memoria occupata. In piu' questa rotta e' sincrona: la pagina resta appesa
    # per tutto il tempo dello scaricamento, uno o due minuti, e Windows la dichiara «non
    # risponde». Il «crash» che si vede e' esattamente questo.
    # Adesso si scrive direttamente su file a blocchi da 1 MB: la memoria usata resta quella di
    # un blocco, qualunque sia la dimensione del pacchetto.
    scaricati = 0
    primi_due = b""
    try:
        req = urllib.request.Request(URL_PACCHETTO, headers={"User-Agent": "ForexBacktestLAB"})
        with urllib.request.urlopen(req, timeout=timeout) as r, open(tmp, "wb") as f:
            while True:
                pezzo = r.read(1048576)
                if not pezzo:
                    break
                if not primi_due:
                    primi_due = pezzo[:2]
                f.write(pezzo)
                scaricati += len(pezzo)
    except Exception as e:
        try:
            os.remove(tmp)      # un pacchetto a meta' non va lasciato sul disco: lo si rilancerebbe
        except Exception:
            pass
        return {"ok": False, "avviato": False, "messaggio": "scaricamento non riuscito: %s" % e}

    # SI CONTROLLA PRIMA DI LANCIARE. Un file troncato o una pagina di errore salvata col nome
    # giusto, avviata come installer, lascerebbe l'installazione a meta': rotta e senza ritorno.
    if scaricati < _PACCHETTO_MINIMO_BYTE:
        try:
            os.remove(tmp)
        except Exception:
            pass
        return {"ok": False, "avviato": False,
                "messaggio": "il file scaricato pesa %.1f MB: non e' il pacchetto" % (scaricati / 1048576.0)}
    if primi_due != b"MZ":
        try:
            os.remove(tmp)
        except Exception:
            pass
        return {"ok": False, "avviato": False, "messaggio": "il file scaricato non e' un programma di Windows"}

    # PRIMA DI LANCIARE L'INSTALLER, SI SPEGNE IL CUSTODE E SI FERMANO I SERVIZI NOI.
    #
    # SEGNALATO DAL PROPRIETARIO (3 novembre 2026): «quando aggiorno, l'applicazione mi da' NON
    # RISPONDE e crasha. Evidentemente quando chiude l'applicazione, fa l'installazione e poi
    # riapre, c'e' qualche servizio che rimane ancora attivo dall'istanza precedente.»
    #
    # CAUSA MISURATA, ed e' scritta nero su bianco in questo stesso file a riga ~519:
    # «_ferma_custode_mt5_feed()  # PRIMA di spegnere il servizio, o il custode lo riaccende».
    # Il custode e' il thread che RIACCENDE Mt5FeedServer.exe appena la porta 8001 smette di
    # rispondere. L'installer (vedi ChiudiProgrammi in installer.iss) uccideva nell'ordine
    # sbagliato: prima SegnaliBridge, poi Mt5FeedServer, e SOLO ALLA FINE questo ponte. Nella
    # finestra fra il secondo e il quarto taskkill il custode e' ancora vivo, si accorge che la
    # 8001 e' muta e **fa rinascere Mt5FeedServer.exe**. Quel figlio sopravvive alla morte del
    # padre, resta orfano con la porta 8001 in mano, e dopo l'installazione il servizio NUOVO non
    # riesce piu' ad aprirla: l'app parte e non trova i dati. Ecco il "non risponde".
    #
    # Qui la corsa si chiude alla radice: il custode muore PRIMA, poi si fermano i servizi con le
    # funzioni ordinate che esistono gia'. Quando l'installer arrivera' coi suoi taskkill non
    # trovera' piu' nessuno da uccidere, e soprattutto nessuno che possa rinascere.
    # Tutto best-effort: se una di queste fallisce, l'installer fa comunque il suo lavoro come
    # prima — non si torna indietro rispetto a oggi, si toglie solo la corsa.
    try:
        _ferma_custode_mt5_feed()
    except Exception:
        pass
    try:
        _stop_mt5_feed_server()
    except Exception:
        pass
    try:
        _stop_mt5_order_worker()
    except Exception:
        pass
    # Il ponte dei segnali si ferma a mano, non con segnali_stop(): quella e' una ROTTA HTTP e
    # solleva HTTPException quando qualcosa non va: qui farebbe fallire l'aggiornamento per un
    # dettaglio che non lo riguarda. Qui conta solo che il processo non resti in piedi.
    try:
        global _processo_segnali
        if _processo_segnali is not None and _processo_segnali.poll() is None:
            try:
                _processo_segnali.terminate()
                _processo_segnali.wait(timeout=5)
            except Exception:
                try:
                    _processo_segnali.kill()
                except Exception:
                    pass
            _processo_segnali = None
    except Exception:
        pass
    # Un attimo perche' Windows rilasci davvero le porte 8001/8769: un socket appena chiuso resta
    # un istante non riassegnabile, ed e' esattamente l'istante in cui l'installer riavvia tutto.
    try:
        time.sleep(1.0)
    except Exception:
        pass

    # /VERYSILENT        nessuna finestra, nessun passaggio da confermare
    # /SUPPRESSMSGBOXES  nessun avviso che resterebbe li' ad aspettare un clic che non arriva
    # /NORESTART         non riavvia il computer per nessun motivo
    # /RESTARTAPPLICATIONS  fa richiudere e riaprire a Windows i programmi che tengono i file
    comando = [tmp, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/RESTARTAPPLICATIONS"]
    try:
        # Staccato da questo processo: deve sopravvivere a noi, visto che il suo primo compito
        # e' proprio chiuderci per poter sostituire l'eseguibile.
        bandiere = 0
        if hasattr(subprocess, "DETACHED_PROCESS"):
            bandiere = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        subprocess.Popen(comando, close_fds=True, creationflags=bandiere)
    except Exception as e:
        return {"ok": False, "avviato": False, "messaggio": "non riesco ad avviare il pacchetto: %s" % e}
    return {"ok": True, "avviato": True,
            "messaggio": "pacchetto scaricato (%.0f MB) e installazione avviata in silenzio" % (scaricati / 1048576.0)}


def aggiorna_programma(timeout=300):
    """La forma di prima, (esito, messaggio): la usano i test e chi non ha bisogno di sapere
    se l'installazione e' partita davvero. Una riga sola, cosi' la logica resta in un posto."""
    d = aggiorna_programma_dettaglio(timeout)
    return d["ok"], d["messaggio"]


@app.get("/versione-programma")
def versione_programma():
    """Quanto e' vecchio l'ESEGUIBILE rispetto alla pagina. Serve all'app per sapere se il
    pulsante «Aggiorna» deve limitarsi a ricaricare o deve anche reinstallare il programma."""
    installata = versione_programma_installata()
    v = _versione_di(_CARTELLA_APP) or _versione_di(_BASE_DIR)
    pubblicata = ".".join(map(str, v)) if v else None
    ti, tp = _tupla(installata), _tupla(pubblicata)
    return {
        "programma": installata,
        "pagina": pubblicata,
        # None quando non si riesce a leggere una delle due: l'app deve poter distinguere
        # «sono allineati» da «non lo so», invece di ricevere un falso rassicurante.
        "da_aggiornare": (None if not (ti and tp) else bool(ti < tp)),
    }


@app.post("/aggiorna-programma")
def aggiorna_programma_rotta(request: Request, versione: str = None):
    """Scarica e installa il programma. Solo dal computer: da remoto non si reinstalla
    l'applicazione di qualcun altro mentre la sta usando.

    `versione` e' quella del pacchetto PUBBLICATO, che la pagina conosce perche' l'ha appena
    letta dalla release. Senza, si ricade sul vecchio confronto con la copia sul disco - che
    sbaglia in difetto (vedi aggiorna_programma_dettaglio)."""
    if not _accesso.richiesta_locale(request):
        raise HTTPException(status_code=403, detail="L'aggiornamento del programma si chiede dal computer.")
    d = aggiorna_programma_dettaglio(versione_voluta=versione)
    # "avviato" e' la risposta alla domanda che l'app deve farsi prima di dire "installazione
    # in corso": e' PARTITO qualcosa? Vedi la nota su aggiorna_programma_dettaglio.
    return {"ok": d["ok"], "avviato": d["avviato"], "messaggio": d["messaggio"],
            "programma": versione_programma_installata()}


# ===================== NEWS — Calendario economico Forex Factory ========================
# Non esiste un'API ufficiale di Forex Factory: usiamo in sola lettura il feed JSON
# settimanale pubblico che FF stesso serve al proprio sito (nessuna chiave richiesta).
# Passa da QUI (bridge.py) e non dal browser per due motivi: evitare CORS lato app.html
# (servita da un'origine diversa), e poter fare caching lato server — il feed ha rate-limit
# per IP (segnalazioni di blocchi Cloudflare in caso di richieste troppo ravvicinate dallo
# stesso indirizzo), quindi più utenti/tab che ricaricano il grafico live NON devono tradursi
# in altrettante richieste al feed.
#
# CACHE ADATTIVA (richiesta esplicita): normalmente 1 ora (il calendario settimanale cambia
# raramente più spesso di così). MA vicino all'orario di un evento — dove forecast/previous
# restano fermi e "actual" compare non appena esce la notizia su Forex Factory — 1 ora sarebbe
# troppo lenta per far comparire l'actual in tempo utile sul grafico. Quindi: se in cache c'è
# un evento la cui data è entro _NEWS_FAST_WINDOW_SECONDS da adesso (prima o dopo), passiamo a
# un TTL molto più corto (_NEWS_FAST_TTL_SECONDS) SOLO finché quella finestra è attiva — non
# interroghiamo il feed più spesso del necessario nel resto della settimana.
#
# NOTA SUI NOMI DEI CAMPI: CONFERMATI con risposte reali del feed (16/09/2026) — title,
# country (codice valuta, o "All" per eventi globali come i summit), date (ISO 8601 con
# offset, es. "2026-09-16T14:00:00-04:00"), impact (Low/Medium/High), forecast/previous
# (stringhe, vuote se non applicabili), actual.
#
# CORREZIONE (la riga precedente qui sopra affermava, senza averlo mai verificato davvero, che
# "actual" si popola da solo quando la notizia esce): FALSO, verificato con una risposta reale
# di questo stesso feed contenente eventi già usciti da ORE (es. un FOMC Statement delle 14:00
# controllato alle 16+) — "actual" restava null anche per quelli. Questo endpoint specifico
# (ff_calendar_thisweek.json) è un calendario/programma, non un feed di risultati: a quanto
# risulta da questa verifica NON riporta mai il valore uscito, per nessun evento passato. Non
# c'è quindi, con QUESTA fonte dati, un modo per mostrare l'"actual" reale nel popup — servirebbe
# una fonte diversa (tipicamente: leggere la pagina HTML vera di Forex Factory, che questo bridge
# evita deliberatamente per non fare scraping, vedi commento in cima a questa sezione). Il
# parsing resta comunque scritto per non rompersi MAI se in futuro un campo dovesse mancare o
# cambiare nome: nel peggiore dei casi quell'evento arriva con campi vuoti al frontend, non causa
# un errore 500 né blocca la cache.
_NEWS_FEED_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
_NEWS_CACHE_TTL_SECONDS = 60 * 60       # 1 ora: refresh normale, lontano da eventi
_NEWS_FAST_TTL_SECONDS = 2 * 60         # 2 minuti: refresh quando un evento è "caldo"
_NEWS_FAST_WINDOW_SECONDS = 20 * 60     # finestra: 20 minuti prima/dopo l'orario schedulato
_news_cache_lock = threading.Lock()
_news_cache = {"events": None, "fetched_at": 0.0, "last_error": None}

# BUG RISOLTO (osservato dal vivo: "/news torna events:[] con error 'HTTP Error 429: Too Many
# Requests'"): la cache qui sopra vive solo in RAM — ad ogni riavvio di questo bridge (capitato
# più volte in una sessione di debug come quella di oggi, ognuna delle quali riparte da cache
# vuota e quindi rifà subito una richiesta al feed) si perde anche l'ultima copia BUONA che il
# fallback su errore (vedi sotto, "stale_events is not None") userebbe per non lasciare l'utente
# a mani vuote. Risultato osservato: dopo una manciata di riavvii ravvicinati durante il debug,
# il feed ha iniziato a rispondere 429 (rate-limit per IP, già previsto nel commento qui sopra)
# e — non essendoci NESSUNA cache pregressa sopravvissuta al riavvio — non c'era proprio nulla
# da servire, nemmeno vecchio. Fix: la cache che funziona si salva anche su disco (un piccolo
# file JSON accanto all'eseguibile, stesso posto/stesso pattern già usato per ForexBacktestLAB.log
# — vedi sopra), e viene ricaricata da lì all'avvio: un riavvio del bridge non azzera più la rete
# di sicurezza, anche se il feed nel frattempo sta rate-limitando. Sempre best-effort: se scrivere
# o leggere il file fallisce per qualunque motivo (permessi, disco pieno, file corrotto), si
# ricade sul comportamento precedente (cache solo in RAM) senza mai far crashare il bridge.
_NEWS_CACHE_FILE_PATH = os.path.join(
    os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else _BASE_DIR,
    "news_cache.json",
)


def _load_news_cache_from_disk():
    try:
        with open(_NEWS_CACHE_FILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        events = data.get("events")
        fetched_at = data.get("fetched_at")
        if isinstance(events, list) and isinstance(fetched_at, (int, float)):
            with _news_cache_lock:
                _news_cache["events"] = events
                _news_cache["fetched_at"] = fetched_at
    except Exception:
        pass  # file assente al primo avvio, corrotto, o illeggibile: si parte senza cache pregressa, come prima di questo fix


def _save_news_cache_to_disk(events, fetched_at):
    try:
        with open(_NEWS_CACHE_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump({"events": events, "fetched_at": fetched_at}, f)
    except Exception:
        pass  # mai bloccare una risposta HTTP riuscita per un problema di scrittura su disco accessorio


_load_news_cache_from_disk()


def _news_event_epoch(date_str: str):
    """Converte il campo 'date' dell'evento in un timestamp Unix, senza mai sollevare
    eccezioni: se il formato non è quello atteso (ISO 8601 con offset), torna None e
    quell'evento viene semplicemente ignorato ai fini del calcolo della finestra 'calda'
    (non influisce sul TTL, ma resta comunque nella lista restituita al frontend)."""
    try:
        return datetime.datetime.fromisoformat(date_str).timestamp()
    except Exception:
        return None


def _news_effective_ttl(events, now: float) -> float:
    """1 ora di norma; scende a _NEWS_FAST_TTL_SECONDS se un qualunque evento in cache cade
    entro _NEWS_FAST_WINDOW_SECONDS da 'now' — cioè sta per uscire o è appena uscito."""
    if events:
        for ev in events:
            epoch = _news_event_epoch(ev.get("date") or "")
            if epoch is not None and abs(now - epoch) <= _NEWS_FAST_WINDOW_SECONDS:
                return _NEWS_FAST_TTL_SECONDS
    return _NEWS_CACHE_TTL_SECONDS


def _normalize_news_event(item: dict) -> Optional[dict]:
    """Estrae solo i campi che ci servono, senza mai sollevare eccezioni per un singolo
    evento malformato (che verrebbe semplicemente scartato con `continue` dal chiamante)."""
    if not isinstance(item, dict):
        return None
    title = item.get("title") or item.get("Name") or item.get("name")
    date_raw = item.get("date") or item.get("Date")
    if not title or not date_raw:
        return None
    return {
        "title": str(title),
        "country": str(item.get("country") or item.get("currency") or item.get("Currency") or ""),
        "date": str(date_raw),
        "impact": str(item.get("impact") or item.get("Impact") or ""),
        "forecast": item.get("forecast", item.get("Forecast")),
        "previous": item.get("previous", item.get("Previous")),
        "actual": item.get("actual", item.get("Actual")),
    }


_HTTP_UA = {"User-Agent": "Mozilla/5.0 (compatible; ForexBacktestLAB/1.0)"}


def _http_get_bytes(url, timeout=10, headers=None):
    """UNICO punto da cui il ponte fa uscire una richiesta HTTP per le notizie.

    Perche' e' una funzione e non una riga dentro i due posti che la usano: perche' il banco di
    prova (`laboratorio/ponte/test_news_actual.py`) la sostituisce e NESSUNA prova tocca la rete
    (il collaudo gira anche su GitHub, dove la rete esterna e' bloccata, e un test che dipende da
    internet e' rosso la' e verde qui - vedi la lezione del 16 ottobre 2026). Una futura aggiunta
    che chiamasse `urllib.request.urlopen` per conto suo sfuggirebbe al banco: la prova
    `test_ogni_richiesta_passa_dal_seam_e_mai_dritta_a_urlopen` esiste esattamente per questo.
    """
    richiesta = urllib.request.Request(url, headers=_HTTP_UA if headers is None else headers)
    with urllib.request.urlopen(richiesta, timeout=timeout) as risposta:
        return risposta.read()


def _fetch_news_from_feed() -> list:
    raw = _http_get_bytes(_NEWS_FEED_URL, timeout=10)
    try:
        parsed = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        # Il feed a volte risponde con una pagina HTML (blocco/rate-limit) invece del JSON
        # atteso: la trattiamo come un fallimento del fetch, gestito da chi chiama (fallback
        # sull'ultima cache buona), non come un crash.
        raise ValueError(f"risposta feed non è JSON valido: {e}")
    if not isinstance(parsed, list):
        raise ValueError("risposta feed non è una lista JSON come atteso")
    events = []
    for item in parsed:
        ev = _normalize_news_event(item)
        if ev is not None:
            events.append(ev)
    return events


@app.get("/news")
def news():
    """Notizie del calendario economico Forex Factory — usate SOLO dal grafico live
    (mai nello storico/backtest: non esiste una fonte affidabile di notizie storiche via
    questo feed). Risponde sempre con 200 e una lista (anche vuota): un feed irraggiungibile
    o malformato non deve mai rompere il grafico dell'utente."""
    now = time.time()
    with _news_cache_lock:
        cached_events = _news_cache["events"]
        age = now - _news_cache["fetched_at"]
        ttl = _news_effective_ttl(cached_events, now)
        if cached_events is not None and age <= ttl:
            return {"events": cached_events, "cached": True, "fetched_at": _news_cache["fetched_at"]}

    try:
        events = _fetch_news_from_feed()
    except Exception as e:
        with _news_cache_lock:
            _news_cache["last_error"] = str(e)
            stale_events = _news_cache["events"]
            stale_ts = _news_cache["fetched_at"]
        if stale_events is not None:
            # Fetch fallito ma abbiamo ancora una cache precedente: meglio dati un po'
            # vecchi che nessun dato.
            return {"events": stale_events, "cached": True, "stale": True,
                    "fetched_at": stale_ts, "warning": str(e)}
        return {"events": [], "cached": False, "error": str(e)}

    with _news_cache_lock:
        _news_cache["events"] = events
        _news_cache["fetched_at"] = now
        _news_cache["last_error"] = None
    _save_news_cache_to_disk(events, now)  # vedi commento sopra _load_news_cache_from_disk
    return {"events": events, "cached": False, "fetched_at": now}


# ============ ACTUAL DELLE NOTIZIE — FONTI UFFICIALI (15 NOVEMBRE 2026) ==================
# Chiesto dal proprietario: «Cerchiamo in qualche modo di prendere in tempo reale l'actual per le
# notizie appena viene pubblicato, che arrivano per le notizie medio/grave, arancioni/gialle/rosse».
# Fra quattro strade ha scelto: fonti ufficiali per i dati che contano.
#
# PERCHE' NON BASTA IL CALENDARIO. `ff_calendar_thisweek.json` e' un PROGRAMMA settimanale e non
# riporta mai l'actual (misurato: un FOMC Statement delle 14:00 controllato dopo le 16 aveva
# ancora `actual: null`). Non e' un problema di frequenza: il ponte scende gia' a 2 minuti di TTL
# vicino a un evento. Quindi serve un'altra fonte, e dev'essere ufficiale: sono i numeri con cui
# si muovono i mercati, e un actual sbagliato e' peggio di un actual mancante.
#
# COSA HO MISURATO DAVVERO, CON RICHIESTE VERE, IL 15 NOVEMBRE 2026 (status, byte, tempo, valore):
#   BLS  api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SA0?startyear=2025&endyear=2026
#        200, 2145 byte, 0,90 s - punto piu' recente 2026-M10 = 337.511 (ottobre 2026)
#   BLS  .../CES0000000001  200, 2117 byte - 2026-M10 = 159293 migliaia (Total nonfarm)
#   BLS  .../CUUR0000SA0L1E 200, 2148 byte - 2026-M10 = 339.921 (CPI senza cibo ed energia)
#   BLS  .../LNS14000000    200, 2227 byte - 2026-M10 = 4.1 (tasso di disoccupazione)
#   BLS  .../CES0500000003  200, 2095 byte - 2026-M10 = 38.00 (retribuzione oraria media)
#   BLS  .../WPSFD4         200, 2562 byte - 2026-M10 = 160.254 (PPI domanda finale, destag.)
#
# LA MISURA CHE HA CAMBIATO LA TABELLA (15 novembre 2026, ore 20:21-20:45 UTC, sempre da questo PC,
# richieste vere con lo stesso indirizzo): il CPI ha DUE serie, e il numero di chi le guarda
# dipende da quale si sceglie.
#   BLS  .../CUSR0000SA0   (indice CPI destagionalizzato)  200, 2145 byte
#        2026-M10 = 337.476, 2026-M09 = 336.298, 2026-M08 = 334.131
#   BLS  .../CUUR0000SA0   (indice CPI NON destagionalizzato) 200, 2145 byte
#        2026-M10 = 337.511, 2026-M09 = 336.940, 2026-M08 = 334.980
#   BLS  .../CUSR0000SA0L1E (Core CPI destagionalizzato) 200, 2148 byte
#        2026-M10 = 339.900, 2026-M09 = 338.896
# A parita' di mese la variazione MENSILE e' diversa:
#        destagionalizzata  337.476 / 336.298 - 1 = +0,350%  -> arrotondato 0,35
#        non destagionaliz. 337.511 / 336.940 - 1 = +0,169%  -> arrotondato 0,17
# Il numero che il mercato e il comunicato BLS chiamano «CPI m/m» e' il DESTAGIONALIZZATO
# (0,35 di ottobre 2026), non 0,17. Per la variazione ANNUA il comunicato usa invece l'indice NON
# destagionalizzato, quindi lo y/y resta su CUUR. Da qui le DUE serie nella tabella: stessa
# famiglia, due calcoli, due indirizzi, due interrogazioni.
# E L'ULTIMA MISURA, FATTA PER SBAGLIO E TENUTA PERCHE' SERVE (15 novembre 2026, dopo le tre
# richieste qui sopra): la quarta risposta BLS e' stata
#     HTTP 200, 224 byte, status REQUEST_NOT_PROCESSED, message "the daily threshold for total
#     number of requests allocated to the user with registration key has been reached"
# cioe' il tetto giornaliero VERO della fonte, raggiunto e detto dalla fonte stessa. Due cose da
# questa misura: (1) il tetto di 25 al giorno non e' una leggenda, si esaurisce in quattro
# richieste se l'indirizzo ne ha gia' fatte altre; (2) e' la forma esatta del rifiuto, e la rotta
# la tratta giusta - diventa un `motivo`, non un valore inventato (vedi _news_actual_bls_punti).
# Con questa misura il confronto sulle retribuzioni orarie (CES0500000003 e' destagionalizzata?)
# resta ipotesi: la quota della giornata era finita. Da rifare, non da indovinare.
#   Fed  federalreserve.gov/feeds/press_all.xml  200, 14607 byte: fra i 20 item c'e'
#        «Federal Reserve issues FOMC statement», Wed, 28 Oct 2026 18:00 GMT, link
#        .../newsevents/pressreleases/monetary20261028a.htm; la pagina (200, 83055 byte) dice
#        «target range for the federal funds rate at 3-3/4 to 4 percent».
#   SCARTATE, con il motivo misurato:
#     - FRED (fred.stlouisfed.org/graph/fredgraph.csv?id=DFF): timeout dopo 15 s da questo PC.
#     - Eurostat prc_hicp_manr: risponde 200 ma e' FERMO a 2025-12 con "updated":"2026-02-06",
#       cioe' undici mesi indietro rispetto agli altri dati: un numero cosi' non e' un actual, e
#       mostrarlo sarebbe peggio di un trattino. Non e' in tabella finche' non si rivede.
#     - la pagina dei limiti della BLS: 403 Forbidden (non ho potuto rileggerla, i limiti sotto
#       sono quelli dichiarati dalla loro documentazione, non misurati da me).
#     - Bank of England / BIS / EIA: gli indirizzi gia' provati erano 404 (vedi
#       cervello/PROGETTO-TABELLA-NOTIZIE.md). Non sono in tabella.
#
# PERCHE' STA NEL PONTE E NON NELL'APP. La cache dev'essere una per computer: piu' finestre
# aperte non devono moltiplicare le richieste. E' l'errore gia' misurato il 15 novembre sul ponte
# MT5 (da ~27 letture in 6 secondi con una finestra a ~83 con tre). E qui c'e' anche un tetto
# giornaliero vero dalla parte della fonte: la BLS, senza chiave, concede 25 interrogazioni al
# giorno per indirizzo IP e 10 anni di dati per interrogazione (documentazione BLS; non l'ho
# esaurito di proposito, avrebbe rotto le prove per il resto della giornata).
#
# QUANTO COSTA, e perche' le cache hanno DUE velocita'. Si chiede solo per eventi High/Medium e
# solo entro +-20 minuti dall'orario (_NEWS_FAST_WINDOW_SECONDS, lo stesso del calendario). Prima
# dell'evento il valore non puo' essere uscito, quindi si guarda poco; appena uscito si guarda
# spesso (2 minuti) per prenderlo in tempo; trovato il dato del mese atteso, la voce diventa
# "definitiva" e si tiene 6 ore. Conti fatti: un giorno di Non-Farm (3 serie) ~9 interrogazioni,
# un giorno di CPI ~6.
# DA RIFARE DOPO LA DIVISIONE IN DUE SERIE DEL CPI (15 novembre 2026). Prima «CPI m/m» e «CPI y/y»
# condividevano un'indice e quindi una lettura: ora no (destagionalizzato qui, non là). Nel giorno
# peggiore - un CPI con m/m E y/y nello stesso minuto, entrambi High, con l'app che bussa per
# tutti i TTL della finestra - sono 11 letture per serie, cioe' 22 per la famiglia CPI. Aggiungendo
# il Non-Farm e la disoccupazione dello stesso giorno la somma sfonda le 25 dichiarate dalla BLS.
# IL TETTO NOSTRO (20) E' LA DIFESA, e ora è piu' utile di prima: chi arriva dopo trova scritto
# «quota raggiunta», che è una risposta onesta, e mai un 403 della fonte lasciato li' a spiegarsi
# da solo. Se un giorno diventasse troppo stretto la strada giusta è una richiesta BLS sola per le
# due serie del CPI (la loro API accetta piu' serie per chiamata), non alzare il tetto.
#
# LA TRAPPOLA CHE RENDE ONESTA QUESTA ROTTA: BLS e' un indice, non "il valore uscito". Se si
# restituisse semplicemente il punto piu' recente, venti minuti PRIMA del CPI si mostrerebbe il
# dato del mese prima come se fosse quello di oggi - un numero giusto con la data sbagliata, che
# e' la cosa peggiore che una tabella di notizie possa fare. Percio' si confronta il periodo del
# dato con il mese ATTESO (il mese precedente l'evento): se non combaciano, `valore` e' None e il
# `motivo` dice quale dato c'e' davvero nella fonte.
_NEWS_ACTUAL_WINDOW_SECONDS = _NEWS_FAST_WINDOW_SECONDS
_NEWS_ACTUAL_BLS_URL = ("https://api.bls.gov/publicAPI/v2/timeseries/data/%s"
                        "?startyear=%d&endyear=%d")
_NEWS_ACTUAL_FED_FEED = "https://www.federalreserve.gov/feeds/press_all.xml"
_NEWS_ACTUAL_TTL_DEFINITIVO = 6 * 60 * 60   # dato del mese atteso gia' trovato: non cambia piu'
_NEWS_ACTUAL_TTL_ERRORE = 2 * 60            # una fonte che sbaglia non si tempesta di richieste
_NEWS_ACTUAL_QUOTA_GIORNO = 20              # nostro tetto, sotto le 25/giorno dichiarate dalla BLS

# ANCHE LA FED HA UN TETTO, E NON ERA DETTO DA NESSUNA PARTE (15 novembre 2026).
# La BLS ha un limite dichiarato e noi ce lo siamo imposto. La Fed non ne dichiara uno, ma la
# realta' dei numeri e' la stessa se non peggio: una lettura del tasso costa DUE richieste (il feed
# dei comunicati + la pagina del comunicato). Con i TTL qui sopra, nella finestra di venti minuti
# intorno a un FOMC sono circa 11 letture, cioe' 22 visite a federalreserve.gov da un solo
# indirizzo IP - e senza un tetto non si ferma niente, perche' l'unico limite era il TTL. Se quel
# sito inizia a rispondere 403/429 (ogni giorno capita a qualcuno), il valore diventerebbe
# irraggiungibile per ore senza che nessuno sappia perche'. Quindi lo stesso contatore della BLS,
# con un numero piu' largo (la Fed non ha limiti dichiarati, il tetto qui e' nostro) e contato a
# LETTURA, non a singola visita: la pagina e il feed sono una sola notizia.
_NEWS_ACTUAL_QUOTA_FED_GIORNO = 40          # letture del comunicato al giorno (~80 visite)
# L'errore sulla Fed si ricorda PIU' a lungo che sulla BLS: una pagina del comunicato che cambia
# forma resta cambiata per settimane, e tornare a chiederla ogni 2 minuti per un pomeriggio sono
# decine di visite inutili verso un sito che non si lamenta: semplicemente chiude.
_NEWS_ACTUAL_TTL_ERRORE_FED = 10 * 60

# LA TABELLA DI CORRISPONDENZA fra il titolo dell'evento nel calendario e la serie ufficiale.
# `parole` sono sottostringhe del titolo in minuscolo (spazi gia' normalizzati), `senza` esclude
# (serve perche' «Core CPI m/m» contiene anche «cpi m/m»), `paese` e' il campo `country` del
# calendario - INDISPENSABILE: «CPI m/m» esiste anche per EUR e GBP, e senza la valuta si
# mostrerebbe il CPI americano sotto un evento europeo.
# `calcolo`: "m/m" e "y/y" = variazione percentuale; "delta" = differenza in migliaia (le serie
# BLS del lavoro sono gia' in migliaia); "livello" = il valore cosi' com'e'.
#
# DUE SERIE PER IL CPI, E NON E' UN DETTAGLIO (misura del 15 novembre 2026 nel commento qui
# sopra): la variazione MENSILE si calcola sull'indice DESTAGIONALIZZATO (CUSR...) e quella
# ANNUA sull'indice NON destagionalizzato (CUUR...). Sono due indirizzi BLS diversi e quindi due
# interrogazioni: «CPI m/m» e «CPI y/y» non condividono piu' la lettura. In compenso il numero
# mostrato e' quello che il mercato chiama con quel nome (0,35 di ottobre 2026, non 0,17).
# La stessa coppia vale per il Core CPI: CUUR0000SA0L1E per lo y/y, CUSR0000SA0L1E per l'm/m
# (misurato: 200, 2148 byte, 2026-M10 = 339.900 su M09 = 338.896).
_NEWS_ACTUAL_REGOLE = [
    {"paese": "USD", "parole": ("core cpi", "m/m"), "senza": (),
     "serie": "CUSR0000SA0L1E", "fonte": "BLS", "calcolo": "m/m", "unita": "%", "fresco": True},
    {"paese": "USD", "parole": ("core cpi", "y/y"), "senza": (),
     "serie": "CUUR0000SA0L1E", "fonte": "BLS", "calcolo": "y/y", "unita": "%", "fresco": True},
    {"paese": "USD", "parole": ("cpi", "m/m"), "senza": ("core",),
     "serie": "CUSR0000SA0", "fonte": "BLS", "calcolo": "m/m", "unita": "%", "fresco": True},
    {"paese": "USD", "parole": ("cpi", "y/y"), "senza": ("core",),
     "serie": "CUUR0000SA0", "fonte": "BLS", "calcolo": "y/y", "unita": "%", "fresco": True},
    {"paese": "USD", "parole": ("non-farm employment change",), "senza": (),
     "serie": "CES0000000001", "fonte": "BLS", "calcolo": "delta", "unita": "migliaia",
     "fresco": True},
    {"paese": "USD", "parole": ("nonfarm payrolls",), "senza": (),
     "serie": "CES0000000001", "fonte": "BLS", "calcolo": "delta", "unita": "migliaia",
     "fresco": True},
    {"paese": "USD", "parole": ("unemployment rate",), "senza": (),
     "serie": "LNS14000000", "fonte": "BLS", "calcolo": "livello", "unita": "%", "fresco": True},
    {"paese": "USD", "parole": ("average hourly earnings", "m/m"), "senza": (),
     "serie": "CES0500000003", "fonte": "BLS", "calcolo": "m/m", "unita": "%", "fresco": True},
    {"paese": "USD", "parole": ("ppi", "m/m"), "senza": ("core",),
     "serie": "WPSFD4", "fonte": "BLS", "calcolo": "m/m", "unita": "%", "fresco": True},
    {"paese": "USD", "parole": ("federal funds rate",), "senza": (),
     "serie": "FOMC statement", "fonte": "Fed", "calcolo": "fed", "unita": "%", "fresco": False},
]

_news_actual_lock = threading.Lock()
# serie -> {"dato": punti BLS oppure esito Fed, "errore": messaggio o None,
#           "letto_il": quando, "definitivo": True se il dato del periodo atteso e' gia' arrivato}
_news_actual_cache = {}
_news_actual_quota = {"giorno": None, "usate": 0}
_news_actual_quota_fed = {"giorno": None, "usate": 0}


def _news_actual_giorno() -> str:
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def _news_actual_quota_verifica(contatore, tetto, testo_tetto):
    """Guarda se il tetto del giorno e' esaurito, SENZA consumare niente.

    LA SEPARAZIONE FRA VERIFICA E CONSUMO ESISTE DAL 15 NOVEMBRE 2026, ed e' la cura di un difetto
    pagato in chiaro: prima un'unica funzione verificava E consumava PRIMA della richiesta. Con una
    fonte che sbaglia (timeout, 500, rate-limit) e un TTL d'errore di 2 minuti, un pomeriggio di
    errori azzerava la giornata: venti risposte negative lasciavano la rotta a dire «quota
    raggiunta» fino a domani, anche se di interrogazioni BUONE ne aveva fatte zero. Un tetto che
    si consuma senza aver preso niente non e' un tetto: e' un modo per restare al buio.
    """
    giorno = _news_actual_giorno()
    with _news_actual_lock:
        if contatore["giorno"] != giorno:
            contatore["giorno"] = giorno
            contatore["usate"] = 0
        if contatore["usate"] >= tetto:
            raise RuntimeError(testo_tetto)


def _news_actual_quota_consuma(contatore):
    """Conta UNA lettura RIUSCITA. Si chiama solo dopo che la fonte ha risposto e la risposta e'
    stata capita: una richiesta fallita non toglie niente a chi viene dopo."""
    giorno = _news_actual_giorno()
    with _news_actual_lock:
        if contatore["giorno"] != giorno:
            contatore["giorno"] = giorno
            contatore["usate"] = 0
        contatore["usate"] += 1


def _news_actual_normalizza(testo) -> str:
    """Minuscolo, spazi compattati, niente spazi insicuri: « CPI  m/m » e «cpi m/m» sono lo stesso
    evento. Non si tolgono «m/m» o «y/y»: sono la differenza fra due numeri diversi."""
    return " ".join(str(testo or "").replace("\u00a0", " ").lower().split())


def _news_actual_regola(titolo, valuta):
    """La riga di tabella che riguarda questo evento, oppure None. L'ordine conta: le regole con
    «core» vengono prima, e quelle generiche escludono «core» per non prenderselo."""
    t = _news_actual_normalizza(titolo)
    v = str(valuta or "").strip().upper()
    for regola in _NEWS_ACTUAL_REGOLE:
        if regola["paese"] != v:
            continue
        if any(p not in t for p in regola["parole"]):
            continue
        if any(p in t for p in regola["senza"]):
            continue
        return regola
    return None


def _news_actual_mese(epoch, indietro=1) -> str:
    """Periodo 'YYYY-MM' di `indietro` mesi prima di epoch: e' il mese che un evento pubblicato
    oggi dovrebbe riportare (il CPI di novembre riporta ottobre)."""
    dt = datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).replace(
        day=1, hour=0, minute=0, second=0, microsecond=0)
    for _ in range(indietro):
        dt = (dt - datetime.timedelta(days=1)).replace(day=1)
    return "%04d-%02d" % (dt.year, dt.month)


def _news_actual_bls_punti(serie, timeout=10):
    """Punti (periodo, valore) della serie BLS, dal piu' recente. Solleva con un messaggio leggibile
    se la fonte risponde male: chi chiama lo trasforma in `motivo`, mai in un errore 500."""
    url = _news_actual_bls_url(serie)
    _news_actual_quota_verifica(
        _news_actual_quota, _NEWS_ACTUAL_QUOTA_GIORNO,
        "quota giornaliera delle fonti ufficiali raggiunta (%d interrogazioni): il valore "
        "torna disponibile domani" % _NEWS_ACTUAL_QUOTA_GIORNO)
    grezzo = _http_get_bytes(url, timeout=timeout)
    try:
        dati = json.loads(grezzo.decode("utf-8", "replace"))
    except ValueError:
        raise ValueError("la BLS ha risposto con qualcosa che non e' JSON "
                         "(blocco, pagina HTML o rate-limit)")
    stato = dati.get("status")
    if stato != "REQUEST_SUCCEEDED":
        messaggio = dati.get("message")
        if isinstance(messaggio, list):
            messaggio = " ".join(str(m) for m in messaggio)
        raise ValueError("la BLS ha risposto %s: %s" % (stato, str(messaggio or "")[:200]))
    try:
        grezzi = dati["Results"]["series"][0]["data"]
    except (KeyError, IndexError, TypeError):
        raise ValueError("la risposta della BLS non ha la forma attesa (Results.series[0].data)")
    punti = []
    for voce in grezzi:
        try:
            periodo = str(voce.get("period") or "")
            valore = voce.get("value")
        except AttributeError:
            continue
        # M13 e' la media annuale, non un mese. "-" e' il segnaposto BLS per "dato non disponibile":
        # e' un valore ASSENTE e non deve diventare zero (la lezione di Number(null) vale anche qui).
        if not re.fullmatch(r"M(0[1-9]|1[0-2])", periodo):
            continue
        if valore in (None, "", "-"):
            continue
        try:
            numero = float(valore)
        except (TypeError, ValueError):
            continue
        punti.append({"periodo": "%s-%s" % (voce.get("year"), periodo[1:]),
                      "valore": numero})
    if not punti:
        raise ValueError("la BLS non ha restituito nessun punto utilizzabile per la serie %s" % serie)
    # LA QUOTA SI CONSUMA QUI, non prima della richiesta (punto 4 della revisione del
    # 15 novembre 2026): venti fallimenti di fila non devono chiudere la giornata a chi arriva dopo.
    _news_actual_quota_consuma(_news_actual_quota)
    return punti


def _news_actual_bls_url(serie) -> str:
    """L'indirizzo vero della serie.

    TRE ANNI DI STORIA, non due: per una variazione ANNUA di un evento di GENNAIO (il CPI di
    gennaio riporta dicembre) serve il dato di DUE anni prima - dicembre di anno-2. Con
    `startyear=anno-1` quel mese non arriva e lo y/y di gennaio era muto («la fonte non ha il dato
    di ...»). Misurato: la BLS senza chiave dà fino a 10 anni per interrogazione, quindi due anni
    in piu' non costano nulla (la richiesta resta una sola)."""
    anno = datetime.datetime.now(datetime.timezone.utc).year
    return _NEWS_ACTUAL_BLS_URL % (serie, anno - 2, anno)


def _news_actual_fed_tasso(timeout=10):
    """L'intervallo obiettivo del federal funds rate, dall'ULTIMO comunicato FOMC.

    Due richieste: il feed dei comunicati (per trovare l'ultimo «FOMC statement») e la pagina del
    comunicato (dove il numero e' scritto in prosa: «target range for the federal funds rate at
    3-3/4 to 4 percent»). Misurato il 15 novembre 2026 sul comunicato del 28 ottobre 2026.
    Restituisce l'estremo SUPERIORE come `valore` (e' la convenzione del calendario) e l'intervallo
    per esteso in `intervallo`, cosi' l'app puo' scrivere «3.75-4.00%» invece di un numero solo.
    Il tetto giornaliero della Fed si guarda PRIMA delle due richieste e si consuma DOPO (punto 4):
    un feed muto non deve costare la giornata.
    """
    import email.utils
    import xml.etree.ElementTree as ET

    _news_actual_quota_verifica(
        _news_actual_quota_fed, _NEWS_ACTUAL_QUOTA_FED_GIORNO,
        "quota giornaliera delle letture della Fed raggiunta (%d letture): il valore torna "
        "disponibile domani" % _NEWS_ACTUAL_QUOTA_FED_GIORNO)
    grezzo = _http_get_bytes(_NEWS_ACTUAL_FED_FEED, timeout=timeout)
    try:
        radice = ET.fromstring(grezzo)
    except ET.ParseError:
        raise ValueError("il feed dei comunicati della Fed non e' XML valido")
    comunicato = None
    for item in radice.iter("item"):
        titolo = (item.findtext("title") or "").strip()
        if "fomc statement" in titolo.lower():
            comunicato = {"titolo": titolo,
                          "link": (item.findtext("link") or "").strip(),
                          "pub": (item.findtext("pubDate") or "").strip()}
            break   # il primo e' il piu' recente: il feed e' in ordine di pubblicazione
    if comunicato is None or not comunicato["link"]:
        raise ValueError("nessun comunicato FOMC nel feed della Fed")

    pagina = _http_get_bytes(comunicato["link"], timeout=timeout)
    testo = re.sub(r"<[^>]+>", " ", pagina.decode("utf-8", "replace"))
    testo = " ".join(testo.split())
    trovato = _RE_FED_TASSO.search(testo)
    if trovato is None:
        raise ValueError("il comunicato FOMC non contiene piu' la frase dell'intervallo obiettivo "
                         "(la pagina e' cambiata): il valore non si inventa")
    frase = trovato.group(1)
    parti = re.split(r"\s+to\s+", frase.strip())
    try:
        numeri = [_news_actual_numero_frazione(p) for p in parti]
    except ValueError:
        raise ValueError("intervallo FOMC non leggibile: «%s»" % frase[:60])
    basso, alto = (min(numeri), max(numeri))
    quando = comunicato["pub"]
    try:
        quando = email.utils.parsedate_to_datetime(comunicato["pub"]).isoformat()
    except (TypeError, ValueError):
        pass  # data illeggibile: si restituisce la stringa del feed, non il 1970
    # Lettura riuscita: ora si consuma (e solo ora).
    _news_actual_quota_consuma(_news_actual_quota_fed)
    return {"valore": round(alto, 4), "unita": "%", "quando": quando,
            "intervallo": "%.2f-%.2f" % (basso, alto),
            "dettaglio": "target range %s percent (%s)" % (frase.strip(), comunicato["titolo"][:80]),
            "url": comunicato["link"]}


# LA REGEX DELL'INTERVALLO, E PERCHE' CAMBIA FORMA (15 novembre 2026).
# Quella di prima era `([0-9][^.;]{0,60}?)`: vietava il PUNTO dentro l'intervallo. Funzionava con
# le frazioni («3-3/4 to 4 percent») ma rifiutava in silenzio un intervallo scritto in decimali
# («3.5 to 3.75 percent»), che e' una forma possibile: il valore spariva e restava solo il motivo
# generico «il comunicato non contiene piu' la frase», cioe' una bugia - la pagina era cambiata
# nel modo sbagliato, non sparita. La regex nuova non vieta piu' il punto e ricostruisce
# l'intervallo da due numeri: frazioni, decimali o interi, «at» o «to».
# MISURATO su pagine vere (HTTP 200, testo ripulito dai tag): 2011-01-26 «at 0 to 1/4 percent»,
# 2016-01-27 «at 1/4 to 1/2 percent», 2019-01-30 «at 2-1/4 to 2-1/2 percent», 2026-10-28
# «at 3-3/4 to 4 percent» (83055 byte): la nuova legge tutte quelle che leggeva la vecchia, e in
# piu' «3.5 to 3.75 percent» che la vecchia perdeva. La formulazione dei comunicati del 2006
# («raise its target for the federal funds rate by 25 basis points to 5 percent») non e' letta da
# NESSUNA delle due: fuori scopo, e' la formulazione dei comunicati di vent'anni fa.
_FED_NUMERO = r"[0-9]+(?:\.[0-9]+)?(?:\s*-\s*[0-9]+)?(?:\s*/\s*[0-9]+)?"
_RE_FED_TASSO = re.compile(
    r"target range for the federal funds rate\s+(?:at|to)?\s+("
    + _FED_NUMERO + r"\s+to\s+" + _FED_NUMERO + r")\s+percent",
    re.I)


def _news_actual_numero_frazione(testo) -> float:
    """«3-3/4» -> 3.75, «1/2» -> 0.5, «4» -> 4.0, «3.50» -> 3.5. Le frazioni si usano nei
    comunicati FOMC e non stanno in nessun campo numerico."""
    s = " ".join(str(testo).replace("\u2013", "-").replace("\u2014", "-").split())
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*-\s*(\d+)\s*/\s*(\d+)", s)
    if m:
        return float(m.group(1)) + float(m.group(2)) / float(m.group(3))
    m = re.fullmatch(r"(\d+)\s*/\s*(\d+)", s)
    if m:
        return float(m.group(1)) / float(m.group(2))
    return float(s)


def _news_actual_dalla_cache(chiave, ttl, ttl_errore):
    """La voce in cache se e' ancora buona, altrimenti None (va riletta). Solleva se l'ultima
    lettura era un ERRORE ancora fresco: una fonte che sbaglia non si tempesta di richieste, ma
    nemmeno si ricorda per sempre - l'errore scade dopo `ttl_errore` (_NEWS_ACTUAL_TTL_ERRORE per
    la BLS, _NEWS_ACTUAL_TTL_ERRORE_FED per la Fed: una pagina di un comunicato che cambia forma
    resta cambiata per settimane, e tornare a chiederla ogni due minuti sono decine di visite
    inutili verso un sito che non si lamenta mai - semplicemente chiude).

    `ttl_errore` è un PARAMETRO e non un valore preso dal modulo: un default sarebbe legato al
    momento in cui la funzione è definita, e chi prova (o chi cura dopo) potrebbe cambiare la
    costante e non vedere niente cambiare - la stessa trappola delle variabili globali.
    Attenzione anche al `min(ttl, ttl_errore)` che c'era qui prima del 15 novembre 2026: con il
    ttl normale a 2 minuti dentro la finestra, il tetto del min() rendeva il TTL d'errore lungo
    della Fed identico a quello della BLS, cioè la cura non curava niente. L'errore si ricorda
    per `ttl_errore` e basta."""
    adesso = time.time()
    with _news_actual_lock:
        voce = _news_actual_cache.get(chiave)
    if voce is None:
        return None
    eta = adesso - voce["letto_il"]
    if voce["errore"] is None:
        if eta <= ttl:
            return voce
        if voce.get("definitivo") and eta <= _NEWS_ACTUAL_TTL_DEFINITIVO:
            return voce
    if voce["errore"] is not None and eta <= ttl_errore:
        raise ValueError(voce["errore"])
    return None


def _news_actual_in_cache(chiave, dato, errore=None):
    with _news_actual_lock:
        _news_actual_cache[chiave] = {"dato": dato, "errore": errore,
                                      "letto_il": time.time(), "definitivo": False}


def _news_actual_leggi_serie(regola, ttl):
    """(punti, dalla_cache) della serie BLS. La cache e' SEPARATA da quella di /news (che deve
    restare identica) e si condivide fra tutti gli eventi che usano la STESSA serie. Non e' piu'
    vero che «CPI m/m» e «CPI y/y» costino una sola interrogazione: dal 15 novembre 2026 usano due
    serie diverse (destagionalizzata per l'm/m, non destagionalizzata per lo y/y) e quindi due
    letture. Si tengono i PUNTI, non il risultato: m/m e y/y sono due calcoli diversi."""
    chiave = regola["serie"]
    voce = _news_actual_dalla_cache(chiave, ttl, _NEWS_ACTUAL_TTL_ERRORE)
    if voce is not None:
        return voce["dato"], True
    try:
        punti = _news_actual_bls_punti(chiave)
    except Exception as errore:
        _news_actual_in_cache(chiave, None, str(errore))
        raise
    _news_actual_in_cache(chiave, punti)
    return punti, False


def _news_actual_leggi_fed(ttl):
    """(esito, dalla_cache) dell'intervallo FOMC. Due richieste a ogni lettura (feed + comunicato):
    vale la pena metterle in cache, altrimenti in venti minuti di finestra sono quaranta visite a
    federalreserve.gov. In piu' c'e' il tetto giornaliero e l'errore lungo, vedi
    _news_actual_fed_tasso e _news_actual_dalla_cache."""
    chiave = "FOMC statement"
    voce = _news_actual_dalla_cache(chiave, ttl, _NEWS_ACTUAL_TTL_ERRORE_FED)
    if voce is not None:
        return voce["dato"], True
    try:
        esito = _news_actual_fed_tasso()
    except Exception as errore:
        _news_actual_in_cache(chiave, None, str(errore))
        raise
    _news_actual_in_cache(chiave, esito)
    return esito, False


def _news_actual_segna_definitivo(chiave):
    """Il dato del periodo atteso e' arrivato: non cambia piu', e per 6 ore non si richiede niente.
    E' questo che tiene le interrogazioni BLS sotto il tetto nei giorni affollati."""
    with _news_actual_lock:
        voce = _news_actual_cache.get(chiave)
        if voce is not None:
            voce["definitivo"] = True
            voce["letto_il"] = time.time()


def _news_actual_ttl(secondi_dopo_evento) -> float:
    """Quanto tenere buona la lettura, in base a quanto siamo vicini all'uscita del dato.
    Prima dell'evento il valore non puo' essere uscito: si guarda poco. Appena uscito si guarda
    spesso, perche' e' li' che serve il tempo reale. Poi si rallenta."""
    if secondi_dopo_evento < 0:
        return 5 * 60
    if secondi_dopo_evento <= 10 * 60:
        return 2 * 60
    if secondi_dopo_evento <= 20 * 60:
        return 5 * 60
    return 10 * 60


def _news_actual_periodo_indietro(periodo, mesi) -> str:
    """«2026-10» meno `mesi` mesi -> «2025-10». Il confronto si fa SUL PERIODO, mai sulla
    posizione nell'elenco: misurato il 15 novembre 2026, nella serie CPI della BLS **manca
    2025-10** (il mese del shutdown americano, in cui i prezzi non sono stati raccolti), quindi
    «il dodicesimo punto all'indietro» e' settembre 2025 e la variazione annua verrebbe calcolata
    contro il mese sbagliato - un numero sbagliato che sembra buono."""
    anno, mese = int(periodo[:4]), int(periodo[5:7])
    totale = anno * 12 + (mese - 1) - int(mesi)
    return "%04d-%02d" % (totale // 12, totale % 12 + 1)


def _news_actual_calcola(punti, regola):
    """Il numero dell'evento a partire dai punti della serie.
    Solleva con un messaggio leggibile se i punti non bastano: mai un numero inventato."""
    calcolo = regola["calcolo"]
    # IL PUNTO CHE CONTA E' QUELLO DEL PERIODO PIU' RECENTE, NON IL PRIMO DELL'ELENCO.
    # Correzione del 15 novembre 2026: qui c'era `ultimo = punti[0]`, cioe' «il primo elemento che
    # la fonte ha messo in risposta», con un commento due righe sopra che prometteva l'opposto.
    # Funziona finche' la BLS risponde in ordine decrescente (cosa che fa, ma che NESSUNA regola
    # obbliga a fare): bastava una risposta in ordine crescente perche' il valore piu' VECCHIO
    # diventasse «il numero di questo evento» - un numero giusto con la data sbagliata, che e' il
    # difetto peggiore che una tabella di notizie possa avere.
    # I periodi sono 'YYYY-MM': ordinarli in ordine alfabetico li mette in ordine cronologico, e
    # l'ultimo e' il massimo SENZA dipendere da come la fonte ha deciso di elencarli.
    ordinati = sorted(punti, key=lambda p: p["periodo"])
    ultimo = ordinati[-1]
    if calcolo == "livello":
        return {"valore": round(ultimo["valore"], 2), "quando": ultimo["periodo"],
                "dettaglio": "valore %s nel %s" % (ultimo["valore"], ultimo["periodo"])}
    if calcolo not in ("delta", "m/m", "y/y"):
        raise ValueError("calcolo sconosciuto: %s" % calcolo)

    salto = 12 if calcolo == "y/y" else 1
    periodo_confronto = _news_actual_periodo_indietro(ultimo["periodo"], salto)
    per_periodo = {p["periodo"]: p["valore"] for p in punti}
    if periodo_confronto not in per_periodo:
        raise ValueError(
            "la fonte non ha il dato di %s (i mesi non sono tutti in fila: e' successo davvero "
            "con l'arresto del governo americano dell'ottobre 2025): senza quel mese il numero "
            "non si puo' calcolare" % periodo_confronto)
    prima_valore = per_periodo[periodo_confronto]
    if calcolo == "delta":
        return {"valore": int(round(ultimo["valore"] - prima_valore)),
                "quando": ultimo["periodo"],
                "dettaglio": "%s su %s (%s)" % (ultimo["valore"], prima_valore, periodo_confronto)}
    if prima_valore == 0:
        raise ValueError("il punto di confronto (%s) e' zero: non si divide" % periodo_confronto)
    variazione = (ultimo["valore"] / prima_valore - 1.0) * 100.0
    return {"valore": round(variazione, 2), "quando": ultimo["periodo"],
            "dettaglio": "indice %s (%s) su %s (%s)"
                         % (ultimo["valore"], ultimo["periodo"], prima_valore, periodo_confronto)}


@app.get("/news/actual")
def news_actual(titolo: str = "", valuta: str = "", quando: str = "", impatto: str = ""):
    """Il VALORE USCITO di un evento del calendario, preso dalla fonte ufficiale.

    Parametri (tutti obbligatori tranne `impatto`, e ogni mancanza ha il suo motivo perche'):
      titolo  - il titolo dell'evento come lo da' il calendario (es. "CPI m/m");
      valuta  - il campo `country` del calendario ("USD"): senza, "CPI m/m" non si sa di che
                paese sia e si mostrerebbe il dato americano sotto un evento europeo;
      quando  - l'orario dell'evento in ISO 8601 con fuso;
      impatto - "High" o "Medium" (accettati anche "alto"/"medio"): per gli altri non si chiede.

    Risponde SEMPRE 200. `valore: null` non e' un guasto: e' il caso normale fuori dalla finestra,
    per una serie che non e' in tabella, o quando la fonte e' indietro - e in quel caso `motivo`
    dice perche', cosi' l'app puo' scrivere «valore uscito non disponibile da questa fonte»
    invece di un trattino muto.

    SULL'ACCESSO, DETTO CHIARO (15 novembre 2026: qui era scritto il contrario, ed era falso).
    Questa rotta NON è senza controllo, e non lo è /news: `accesso_condiviso.installa_controllo_
    chiave` (chiamata una sola volta in fondo a questo file) esenta SOLO /dati/ (che si difende da
    solo con il token Firebase dentro la rotta), /register e /verifica_chiave (consegnano le chiavi
    personali) e, qui, /login.html. Tutto il resto — /news compresa — passa da `motivo_rifiuto`,
    che lascia passare solo chi viene dal PC (richiesta_locale: loopback, senza X-Forwarded-For,
    con Host locale) o chi presenta la chiave condivisa/personale. Quindi dal PC la chiave non si
    chiede, e dal tablet sì: com'è giusto, visto che questa rotta esce su Internet verso la BLS e
    la Fed per conto nostro. Non allarghiamo niente: il commento dice solo la verità.
    """
    risposta = {"titolo": titolo, "valuta": str(valuta or "").upper(), "valore": None,
                "unita": None, "quando": None, "fonte": None, "serie": None, "url": None,
                "dettaglio": None, "letto_il": None, "cache": False, "motivo": None}

    if not str(titolo or "").strip():
        risposta["motivo"] = "manca il titolo dell'evento"
        return risposta
    if not str(valuta or "").strip():
        risposta["motivo"] = ("manca la valuta dell'evento: senza, un titolo come «CPI m/m» non "
                              "si sa di quale paese sia e non si puo' scegliere la fonte")
        return risposta

    impatto_pulito = _news_actual_normalizza(impatto)
    if impatto_pulito not in ("high", "medium", "alto", "medio"):
        risposta["motivo"] = ("la rotta chiede alla fonte solo per gli eventi High e Medium "
                              "(impatto ricevuto: «%s»)" % impatto)
        return risposta

    epoch = _news_event_epoch(quando) if str(quando or "").strip() else None
    if epoch is None:
        risposta["motivo"] = ("orario dell'evento assente o illeggibile: senza, non si puo' sapere "
                              "se il valore puo' essere gia' uscito")
        return risposta

    adesso = time.time()
    scarto = adesso - epoch
    if abs(scarto) > _NEWS_ACTUAL_WINDOW_SECONDS:
        risposta["motivo"] = ("fuori dalla finestra di %d minuti dall'orario dell'evento: non si "
                              "interroga nessuna fonte"
                              % (_NEWS_ACTUAL_WINDOW_SECONDS // 60))
        return risposta

    regola = _news_actual_regola(titolo, valuta)
    if regola is None:
        risposta["motivo"] = ("nessuna fonte ufficiale in tabella per questo evento (titolo/valuta): "
                              "il valore non c'e' e non lo inventiamo")
        return risposta

    risposta["fonte"] = regola["fonte"]
    risposta["serie"] = regola["serie"]
    risposta["unita"] = regola["unita"]
    risposta["url"] = (None if regola["calcolo"] == "fed"
                       else _news_actual_bls_url(regola["serie"]))
    atteso = _news_actual_mese(epoch, 1) if regola.get("fresco") else None

    try:
        if regola["calcolo"] == "fed":
            esito, dalla_cache = _news_actual_leggi_fed(_news_actual_ttl(scarto))
            risposta["cache"] = dalla_cache
        else:
            punti, dalla_cache = _news_actual_leggi_serie(regola, _news_actual_ttl(scarto))
            risposta["cache"] = dalla_cache
            esito = _news_actual_calcola(punti, regola)
    except Exception as errore:
        # Il testo che arriva da fuori non si stampa mai com'e' (console Windows cp1252): qui
        # finisce solo dentro il JSON, che e' UTF-8, e non viene mai scritto su una console.
        risposta["motivo"] = "valore non disponibile da questa fonte: %s" % str(errore)[:300]
        return risposta

    risposta["letto_il"] = adesso
    risposta["dettaglio"] = esito.get("dettaglio")
    risposta["url"] = esito.get("url") or risposta["url"]
    if esito.get("intervallo"):
        risposta["intervallo"] = esito["intervallo"]
    risposta["quando"] = esito.get("quando")

    if atteso is not None and esito.get("quando") != atteso:
        # LA PROVA DI ONESTA': la fonte c'e', risponde, ma il dato che ha dentro e' quello del
        # mese prima. Restituirlo come «il valore di questo evento» sarebbe un numero giusto con
        # la data sbagliata (e succede sia PRIMA dell'uscita sia se la fonte e' in ritardo).
        risposta["motivo"] = ("la fonte ha ancora il dato di %s mentre questo evento riporta %s: "
                              "il valore non e' ancora pubblicato"
                              % (esito.get("quando"), atteso))
        return risposta

    if atteso is not None:
        _news_actual_segna_definitivo(regola["serie"])
    elif regola["calcolo"] == "fed":
        # Il comunicato appena letto e' quello dell'evento (pubblicato dopo l'orario meno 5
        # minuti)? Allora e' il nuovo tasso: non cambia piu' per settimane.
        try:
            pubblicato = datetime.datetime.fromisoformat(str(esito.get("quando") or ""))
            if pubblicato.timestamp() >= epoch - 300:
                _news_actual_segna_definitivo(regola["serie"])
        except (TypeError, ValueError):
            pass  # data illeggibile: si rileggera' al prossimo giro, senza inventare niente
    risposta["valore"] = esito["valore"]
    risposta["unita"] = esito.get("unita") or regola["unita"]
    return risposta


def _find_registered_mt5_terminal() -> bool:
    """Rilevamento best-effort, usato SOLO per scegliere il messaggio d'errore giusto quando
    mt5.initialize() fallisce (mai per bloccare/sostituire initialize(), che resta l'unica fonte
    di verità reale sul collegamento). Ogni terminale MT5 installato si registra scrivendo un
    file "origin.txt" (il percorso d'installazione, in chiaro) dentro una sottocartella di
    %APPDATA%\\MetaQuotes\\Terminal\\ — è lo stesso meccanismo che mt5.initialize() usa da solo
    per trovare un terminale quando non gli passi un path esplicito (come facciamo qui). Se
    questa cartella non esiste o non contiene nessun origin.txt, con buona sicurezza nessun
    terminale MT5 è mai stato installato su questo account Windows: in quel caso "controlla che
    non ci sia un popup aperto" è un messaggio sbagliato e fuorviante, il vero problema è che va
    installato MT5 la prima volta."""
    try:
        appdata = os.environ.get("APPDATA")
        if not appdata:
            return False
        term_root = os.path.join(appdata, "MetaQuotes", "Terminal")
        if not os.path.isdir(term_root):
            return False
        for name in os.listdir(term_root):
            if os.path.isfile(os.path.join(term_root, name, "origin.txt")):
                return True
        return False
    except Exception:
        # In dubbio, non alteriamo il comportamento: niente messaggio "MT5 non installato",
        # si torna al messaggio generico di sempre.
        return False


@app.get("/mt5-terminal-status")
def mt5_terminal_status():
    """Controllo LEGGERO, senza effetti collaterali: dice solo se un terminale MT5 risulta
    registrato su questo PC (vedi _find_registered_mt5_terminal sopra), NON avvia nulla e non
    richiede credenziali. Usato dall'app per il controllo "hai già installato MT5?" PRIMA di
    mostrare i campi di login — così un utente senza terminale non arriva nemmeno a scrivere le
    sue credenziali per poi vedersi rifiutare la connessione."""
    return {"installed": _find_registered_mt5_terminal()}


@app.post("/mt5-launch")
def mt5_launch():
    """Prova ad avviare/agganciare il terminale MT5 SENZA fare login (nessuna credenziale
    coinvolta) — utile per far vedere subito all'utente che il terminale si apre davvero, prima
    di inserire numero conto/password/server. Stessa chiamata initialize() usata da /connect:
    se il terminale non è installato fallisce con lo stesso identico messaggio distinto da lì."""
    try:
        ok = mt5.initialize()
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Eccezione durante l'avvio del terminale MT5:\n" + traceback.format_exc(),
        )
    if not ok:
        if not _find_registered_mt5_terminal():
            raise HTTPException(
                status_code=500,
                detail="Nessun terminale MetaTrader 5 risulta installato su questo PC.",
            )
        raise HTTPException(
            status_code=500,
            detail=f"Impossibile avviare il terminale MT5: {mt5.last_error()} — controlla che non ci sia "
                   f"nessuna finestra/popup aperta in primo piano nel terminale (es. \"Apri un Conto\").",
        )
    # Riduci il terminale a icona dopo l'avvio
    riduci_detail = riduci_terminale_a_icona()
    return {"ok": True, "terminale_ridotto": (riduci_detail is None), "terminale_ridotto_detail": riduci_detail}


# =====================================================================================
# AVVIO DEL PONTE DEI SEGNALI (sale Telegram)
# =====================================================================================
# L'app chiede di avviarlo premendo "Collegamento" nella sezione Telegram: una pagina web non puo'
# lanciare un processo, questo servizio si'. Nessun parametro dal chiamante e un solo script
# possibile: un endpoint locale che esegue comandi arbitrari sarebbe sfruttabile da qualunque
# pagina aperta nel browser.
PORTA_SEGNALI = 8769
_processo_segnali: Optional[subprocess.Popen] = None


def _porta_occupata(porta: int) -> bool:
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", porta)) == 0


def _trova_exe_segnali() -> Optional[str]:
    """SegnaliBridge.exe, se e' stato installato accanto a questo servizio.

    E' la strada preferita: non richiede Python sul PC dell'utente. I sorgenti .py restano un
    ripiego per chi lavora dalla cartella di sviluppo.
    """
    basi = []
    if getattr(sys, "frozen", False):
        basi.append(os.path.dirname(os.path.abspath(sys.executable)))
    basi.append(os.path.dirname(os.path.abspath(__file__)))
    basi.append(os.getcwd())
    for b in basi:
        for c in (os.path.join(b, "SegnaliBridge.exe"),
                  os.path.join(b, "dist", "SegnaliBridge.exe")):
            if os.path.isfile(c):
                return c
    return None


def _trova_script_segnali() -> Optional[str]:
    """segnali_bridge.py nei posti in cui puo' ragionevolmente trovarsi.

    ATTENZIONE al caso impacchettato: con PyInstaller __file__ sta dentro la cartella temporanea
    in cui l'exe si scompatta, non dove l'applicazione e' installata - cercare solo li' accanto
    non troverebbe mai i file veri. La cartella dell'eseguibile va guardata per prima.
    """
    basi = []
    if getattr(sys, "frozen", False):
        basi.append(os.path.dirname(os.path.abspath(sys.executable)))
    basi.append(os.path.dirname(os.path.abspath(__file__)))
    basi.append(os.getcwd())
    candidati = []
    for b in basi:
        candidati.append(os.path.join(b, "segnali_telegram", "segnali_bridge.py"))
        candidati.append(os.path.join(b, "segnali_bridge.py"))
        candidati.append(os.path.join(os.path.dirname(b), "segnali_telegram", "segnali_bridge.py"))
    for c in candidati:
        if os.path.isfile(c):
            return c
    return None


def _trova_python() -> Optional[str]:
    """L'interprete con cui avviarlo.

    Attenzione: impacchettati con PyInstaller, sys.executable NON e' python ma l'eseguibile di
    questo servizio - avviarci uno script non funzionerebbe. Si usa solo se non e' congelato.
    pythonw.exe per primo: non apre nessuna finestra di console.
    """
    import shutil
    # Preferisci sys.executable quando e' un interprete Python reale e utilizzabile.
    eseguibile = getattr(sys, "executable", None)
    if eseguibile:
        try:
            if subprocess.run([eseguibile, "-c", "import sys"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=10).returncode == 0:
                if not getattr(sys, "frozen", False):
                    return eseguibile
        except Exception:
            pass
    if not getattr(sys, "frozen", False):
        return eseguibile
    # Congelato: cerca nel PATH un interprete che abbia i moduli necessari, invece di prendere
    # il primo che capita (che puo' essere lo stub del Microsoft Store o un Python senza librerie).
    moduli = "import telethon, fastapi, uvicorn, websockets"
    scelti = []
    for nome in ("pythonw.exe", "python.exe", "python3", "python"):
        trovato = shutil.which(nome)
        if trovato and trovato not in scelti:
            scelti.append(trovato)
    for candidato in scelti:
        try:
            if subprocess.run([candidato, "-c", moduli],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=60).returncode == 0:
                return candidato
        except Exception:
            continue
    # Nessuno ha gia' i moduli: ripiego sul primo interprete disponibile, che pip potra' popolare.
    for nome in ("pythonw.exe", "python.exe", "python3", "python"):
        trovato = shutil.which(nome)
        if trovato:
            return trovato
    return None


# Diario del ponte dei segnali: SegnaliBridge.exe non ha finestra, e senza questo file un errore
# all'avvio era invisibile ("prova a riavviarlo" e non succede nulla). Le credenziali non ci
# finiscono mai: il ponte non le scrive nel suo diario.
FILE_LOG_SEGNALI = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "ForexBacktestLAB", "segnali", "ponte_segnali.log")


def _coda_log_segnali(righe: int = 30) -> str:
    try:
        with open(FILE_LOG_SEGNALI, encoding="utf-8", errors="replace") as f:
            return "".join(f.readlines()[-righe:]).strip()
    except OSError:
        return ""


@app.get("/segnali-log")
def segnali_log(righe: int = 80):
    return {"ok": True, "file": FILE_LOG_SEGNALI, "testo": _coda_log_segnali(max(1, min(500, righe)))}


def _assicura_librerie_segnali(interprete: str, cartella: str) -> None:
    flag = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    prova = [interprete, "-c", "import telethon, fastapi, uvicorn, websockets"]
    try:
        if subprocess.run(prova, cwd=cartella, timeout=60, creationflags=flag,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
            return
    except Exception:
        pass
    req = os.path.join(cartella, "requirements.txt")
    pacchetti = ["-r", req] if os.path.isfile(req) else ["telethon", "fastapi", "uvicorn", "websockets"]
    try:
        os.makedirs(os.path.dirname(FILE_LOG_SEGNALI), exist_ok=True)
        with open(FILE_LOG_SEGNALI, "a", encoding="utf-8", errors="replace") as log:
            log.write("\n===== %s: librerie del ponte mancanti, le installo con pip =====\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
            log.flush()
            esito = subprocess.run([interprete, "-m", "pip", "install", "--disable-pip-version-check"] + pacchetti,
                                   cwd=cartella, timeout=900, creationflags=flag, stdout=log, stderr=subprocess.STDOUT)
            log.write("===== pip: %s =====\n" % ("fatto" if esito.returncode == 0 else "NON riuscito (codice %s)" % esito.returncode))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Mancano le librerie del ponte dei segnali e non sono riuscito a installarle: %s" % e)
    if subprocess.run(prova, cwd=cartella, timeout=60, creationflags=flag,
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0:
        raise HTTPException(status_code=500, detail="Mancano le librerie del ponte dei segnali (telethon, fastapi, uvicorn, websockets) "
                            "e l'installazione automatica non e' riuscita: guarda il Diario del ponte, oppure dal Prompt dei comandi "
                            "nella cartella segnali_telegram esegui: python -m pip install -r requirements.txt")


@app.post("/segnali-launch")
def segnali_launch(corpo: dict | None = None):
    """Accende il ponte dei segnali su questo computer.

    `solo_syntra`: il ponte legge SOLO l'app Syntra nell'emulatore e non tocca Telegram. Si usa
    quando Telegram gira gia' su un altro ponte (il server), e qui serve solo Syntra - che puo'
    girare unicamente sul computer, perche' legge BlueStacks con ADB.
    """
    global _processo_segnali
    solo_syntra = bool((corpo or {}).get("solo_syntra"))
    if _porta_occupata(PORTA_SEGNALI):
        return {"ok": True, "gia_attivo": True, "messaggio": "Il ponte dei segnali era gia' avviato."}

    # Prima l'eseguibile: e' quello installato dal Setup e non chiede niente al PC dell'utente.
    comando = None
    cartella = None
    exe = _trova_exe_segnali()
    if exe:
        comando = [exe] + (["--solo-syntra"] if solo_syntra else [])
        cartella = os.path.dirname(exe)
    else:
        # Ripiego per la cartella di sviluppo: i sorgenti, con il Python del sistema.
        script = _trova_script_segnali()
        if not script:
            raise HTTPException(
                status_code=404,
                detail="Non trovo il ponte dei segnali: dovrebbe esserci SegnaliBridge.exe "
                       "accanto all'applicazione (lo installa il Setup).",
            )
        interprete = _trova_python()
        if not interprete:
            raise HTTPException(
                status_code=500,
                detail="Trovo i sorgenti del ponte ma non Python per avviarli, e manca "
                       "SegnaliBridge.exe. Reinstalla l'applicazione, oppure installa Python "
                       "da python.org.",
            )
        comando = [interprete, script] + (["--solo-syntra"] if solo_syntra else [])
        cartella = os.path.dirname(script)
        # RICHIESTO ("mancavano le librerie, per questo il collegamento non andava"): coi sorgenti
        # il ponte usa il Python del PC, che puo' non avere telethon & co. Si controlla e, se manca
        # qualcosa, si installa da requirements.txt PRIMA di avviarlo (serve internet, una volta).
        _assicura_librerie_segnali(interprete, cartella)

    # CREATE_NO_WINDOW: il processo parte davvero, ma senza finestra nera a schermo - era proprio
    # questo il punto della richiesta.
    flag = 0
    if os.name == "nt":
        flag = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    log = subprocess.DEVNULL
    try:
        os.makedirs(os.path.dirname(FILE_LOG_SEGNALI), exist_ok=True)
        if os.path.isfile(FILE_LOG_SEGNALI) and os.path.getsize(FILE_LOG_SEGNALI) > 2_000_000:
            os.replace(FILE_LOG_SEGNALI, FILE_LOG_SEGNALI + ".1")
        log = open(FILE_LOG_SEGNALI, "a", encoding="utf-8", errors="replace")
        log.write("\n===== avvio %s: %s =====\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(comando)))
        log.flush()
    except OSError:
        log = subprocess.DEVNULL
    try:
        _processo_segnali = subprocess.Popen(
            comando,
            # La cartella di lavoro e' quella del ponte: e' li' che stanno configurazione.json e
            # il file di sessione (vedi CARTELLA_DATI in segnali_bridge.py).
            cwd=cartella,
            creationflags=flag,
            stdout=log,
            stderr=subprocess.STDOUT if log is not subprocess.DEVNULL else subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Avvio del ponte dei segnali non riuscito:\n" + traceback.format_exc(),
        )

    # Si aspetta che la porta risponda davvero: dire "avviato" e lasciare che l'app trovi il vuoto
    # sarebbe peggio che dire subito che non ce l'abbiamo fatta.
    for _ in range(40):
        time.sleep(0.25)
        if _porta_occupata(PORTA_SEGNALI):
            return {"ok": True, "gia_attivo": False, "messaggio": "Ponte dei segnali avviato."}
        if _processo_segnali.poll() is not None:
            time.sleep(0.3)
            coda = _coda_log_segnali(12)
            raise HTTPException(
                status_code=500,
                detail="Il ponte dei segnali si e' chiuso subito dopo l'avvio (codice %s).%s"
                       % (_processo_segnali.returncode,
                          ("\nUltime righe del suo diario (%s):\n%s" % (FILE_LOG_SEGNALI, coda)) if coda else
                          " Controlla che configurazione.json, accanto all'eseguibile, contenga api_id e api_hash presi da my.telegram.org."),
            )
    raise HTTPException(
        status_code=504,
        detail="Il ponte dei segnali e' stato avviato ma non risponde sulla porta %d." % PORTA_SEGNALI,
    )


@app.post("/segnali-stop")
def segnali_stop():
    """Ferma il ponte dei segnali avviato da qui.

    Si prova prima con la buona educazione (terminate), poi con le maniere forti: un processo che
    non muore lascerebbe la porta occupata, e il prossimo avvio fallirebbe senza che si capisca
    perche' - e' successo davvero, con un ponte vecchio che continuava a rispondere.
    """
    global _processo_segnali
    fermato = False
    if _processo_segnali is not None and _processo_segnali.poll() is None:
        try:
            _processo_segnali.terminate()
            try:
                _processo_segnali.wait(timeout=5)
            except Exception:
                _processo_segnali.kill()
            fermato = True
        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Non sono riuscito a fermare il ponte dei segnali:\n" + traceback.format_exc(),
            )
        _processo_segnali = None

    # Se la porta resta occupata, il ponte era stato avviato in un altro modo (a mano, o da una
    # sessione precedente dell'app): non e' figlio nostro e non lo si tocca - meglio dirlo che
    # andare a chiudere processi altrui.
    if _porta_occupata(PORTA_SEGNALI):
        return {"ok": True, "fermato": fermato, "ancora_attivo": True,
                "messaggio": "Il ponte risponde ancora sulla porta %d: era stato avviato fuori "
                             "dall'app (a mano o da una sessione precedente), quindi non lo chiudo io."
                             % PORTA_SEGNALI}
    return {"ok": True, "fermato": fermato, "ancora_attivo": False,
            "messaggio": "Ponte dei segnali fermato." if fermato else "Il ponte non era in esecuzione."}


# =====================================================================================
# ACCESSO DA ALTRI DISPOSITIVI (telefono, tablet) - SOLO TAILSCALE
# =====================================================================================
# Il servizio ascolta SOLO su 127.0.0.1. Dal telefono ci si arriva con Tailscale Serve, che
# risponde in HTTPS sul dominio del server e gira le richieste qui. Niente porte
# aperte sulla Wi-Fi, niente firewall, e sul tablet si usa il sito normale con lo stesso login.
# Chi e' "il PC" e chi no lo decide accesso_condiviso.richiesta_locale(), la stessa funzione per
# tutti e tre i servizi: con Tailscale Serve anche il tablet arriva da 127.0.0.1, e guardare solo
# l'indirizzo (come si faceva qui) gli avrebbe dato gli ordini senza chiave e perfino la chiave.
# Se il modulo manca l'avvio fallisce, di proposito: meglio un servizio che non parte che uno che
# parte senza controllo.
import secrets

FILE_ACCESSO = _accesso.FILE_ACCESSO


def _percorso_accesso() -> str:
    """Accanto all'eseguibile (o allo script): li' stanno gia' le altre cose locali."""
    if getattr(sys, "frozen", False):
        base = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, FILE_ACCESSO)


def _carica_accesso() -> dict:
    """Legge (e se serve crea) la configurazione dell'accesso remoto.

    La chiave si genera da sola al primo avvio: chiedere all'utente di inventarsene una porterebbe
    a chiavi corte e riusate, che e' il modo piu' rapido per rendere inutile tutto questo.
    """
    percorso = _percorso_accesso()
    dati = {}
    try:
        if os.path.isfile(percorso):
            with open(percorso, "r", encoding="utf-8") as f:
                dati = json.load(f) or {}
    except Exception:
        dati = {}
    cambiato = False
    if not dati.get("chiave"):
        dati["chiave"] = secrets.token_urlsafe(24)
        cambiato = True
    if "rete" not in dati:
        dati["rete"] = False      # spento finche' non lo si accende a mano
        cambiato = True
    if cambiato:
        try:
            with open(percorso, "w", encoding="utf-8") as f:
                json.dump(dati, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    return dati


ACCESSO_REMOTO = _carica_accesso()

# Chi non e' il PC deve presentare la chiave: stesso controllo, stesso file, degli altri due servizi.
_accesso.installa_controllo_chiave(app, percorsi_liberi=("/login.html",))

# ===================== IL CLOUD NOSTRO, SU QUESTO COMPUTER =====================
#
# CHIESTO dal proprietario (4 novembre 2026): "per quanto riguarda il server, accendiamolo e lo
# mettiamo all'interno del nostro disco e sul PC". E il motivo, con i suoi numeri: "ieri su
# Firestore siamo arrivati a 250.000 letture e 122.000 di scritture. O sistemiamo qualcosa
# all'interno che non mi faccia pagare, o se no cambiamo sistema".
#
# COSA AGGIUNGE DAVVERO, oltre a non pagare: quando un documento cambia, Firestore manda agli
# altri dispositivi il documento INTERO (305 KB misurati, 48 KB dopo le cure di questi giorni),
# anche a quello che l'ha appena scritto - sono le letture che si pagano. Qui invece parte
# {nome, versione}: venti byte, e il dispositivo decide se rileggere.
#
# LE ROTTE SONO LE STESSE del server Linux, e il modulo e' lo stesso file: due copie della stessa
# logica divergono sempre.
#
# ATTENZIONE, E VA DETTO (il proprietario ha avvisato che questo computer servira' anche altri
# utenti): l'autenticazione di queste rotte NON e' la chiave condivisa di questo ponte - e' il
# token Firebase personale di ogni utente, verificato contro le chiavi pubbliche di Google, e
# ogni riga del database e' legata all'uid che ne esce. Un uid mandato dal client non si accetta
# da nessuna parte. Per questo /dati scavalca il controllo chiave (vedi accesso_condiviso.py, il
# ramo `request.url.path.startswith("/dati/")`): uno scavalco STRETTO a quel solo prefisso,
# perche' tutto il resto di questo ponte - comprese le rotte che mandano ordini veri su MT5 -
# deve restare dietro la chiave anche quando la porta e' raggiungibile da fuori.
try:
    import documenti_utente as _documenti
    _documenti.registra_router(app)
    print("[Bridge] cloud nostro attivo: i documenti stanno in", _documenti.percorso_db())
except Exception as _e_documenti:  # pragma: no cover
    print("[Bridge] cloud nostro non disponibile:", _e_documenti)


# ORDINI CRIPTO SU KRAKEN FUTURES: sotto /kraken, stessa porta e stessa chiave degli ordini MT5.
# (Binance Futures non e' disponibile ai residenti in Italia: gli ordini cripto passano da Kraken.)
# Le chiavi API restano in kraken_ordini.py (file della cartella dati, cifrato con DPAPI): l'app
# non le rilegge mai. Se il modulo non si carica, MT5 continua a funzionare.
try:
    import kraken_ordini as _kraken
    app.include_router(_kraken.router)
except Exception as _e_kraken:  # pragma: no cover
    print("[Bridge] ordini Kraken non disponibili:", _e_kraken)


def _solo_dal_pc(request: Request, cosa: str) -> None:
    if not _accesso.richiesta_locale(request):
        raise HTTPException(status_code=403, detail=cosa + " solo dal PC.")


def _salva_accesso() -> None:
    try:
        with open(_percorso_accesso(), "w", encoding="utf-8") as f:
            json.dump(ACCESSO_REMOTO, f, ensure_ascii=False, indent=2)
    except Exception:
        raise HTTPException(status_code=500, detail="Non riesco a salvare l'impostazione:\n" + traceback.format_exc())


@app.get("/accesso-remoto")
def accesso_remoto_stato(request: Request):
    """Chiave e stato di Tailscale. Risponde SOLO al PC stesso: la chiave non si chiede da remoto."""
    _solo_dal_pc(request, "Questa informazione si legge")
    return {"ok": True, "chiave": ACCESSO_REMOTO.get("chiave"), "rete": bool(ACCESSO_REMOTO.get("rete")),
            "porte": list(_accesso.PORTE_SERVIZI),
            # Nome da scrivere sul tablet, e se le tre regole di Tailscale Serve ci sono davvero.
            "tailscale": _accesso.stato_tailscale()}


@app.post("/registra-al-server")
def registra_al_server(body: dict, request: Request):
    """Il PC si presenta al server: «mi chiamo cosi' su Tailscale, si entra con questa chiave».

    RICHIESTO dal proprietario (7 ottobre 2026): dal telefono si scrive SOLO il nome del server.
    Perche' valga anche per MT5 - che gira qui, non sul server, e sul server non ci sara' mai - il
    server deve sapere dov'e' questo computer. Glielo diciamo da qui, dove il nome Tailscale e la
    chiave si sanno gia': cosi' non c'e' niente di nuovo da scrivere a mano.

    La chiamata parte dall'app aperta SU QUESTO PC (l'unica a conoscere la chiave del server,
    perche' l'ha scritta l'utente), e per questo si accetta solo da qui.
    """
    _solo_dal_pc(request, "La registrazione al server si fa")
    server = str((body or {}).get("server") or "").strip().lower().rstrip("/")
    chiave_server = str((body or {}).get("chiave_server") or "").strip()
    if not server.endswith(".ts.net") and not server.endswith("github.io"):
        raise HTTPException(status_code=400, detail="Serve il nome del server (finisce con .ts.net o github.io).")
    if not chiave_server:
        raise HTTPException(status_code=400, detail="Serve la chiave del server.")

    ts = _accesso.stato_tailscale()
    mio_nome = str(ts.get("nome") or "").strip().lower()
    if not mio_nome.endswith(".ts.net") and not mio_nome.endswith("github.io"):
        raise HTTPException(status_code=400, detail=(
            "Questo computer non ha ancora un nome di dominio: accendi Tailscale qui, poi riprova "
            "(stato: %s)." % ("non installato" if not ts.get("installato")
                              else ("spento" if not ts.get("attivo") else "senza nome"))))
    if not ACCESSO_REMOTO.get("rete"):
        raise HTTPException(status_code=400, detail=(
            "Prima accendi «Consenti l'accesso dagli altri miei dispositivi»: senza, il server "
            "busserebbe a una porta che non apre."))

    import urllib.error
    import urllib.parse
    import urllib.request
    corpo = json.dumps({"host": mio_nome, "chiave": ACCESSO_REMOTO.get("chiave", "")}).encode("utf-8")
    url = "https://%s:8000/pc/registra?chiave=%s" % (server, urllib.parse.quote(chiave_server))
    req = urllib.request.Request(url, data=corpo, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            esito = json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        dettaglio = ""
        try:
            dettaglio = (json.loads(e.read().decode("utf-8") or "{}") or {}).get("detail") or ""
        except Exception:
            pass
        raise HTTPException(status_code=502, detail="Il server ha rifiutato: " + (dettaglio or str(e)))
    except Exception as e:
        # IL NOME PROVATO VA DETTO. Senza, un nome scritto male e un Tailscale spento danno lo
        # stesso messaggio, e si cerca il guasto dalla parte sbagliata: e' successo davvero il
        # 7 ottobre 2026, e per scoprirlo e' servito chiamare il ponte da fuori.
        if "getaddrinfo" in str(e) or "Name or service not known" in str(e):
            raise HTTPException(status_code=502, detail=(
                "Il nome \"%s\" non esiste su questa rete: quasi sempre e' un carattere sbagliato. "
                "Il nome giusto lo stampa prepara_server.sh, oppure si legge sul server con "
                "`tailscale status`. (Se invece il nome e' giusto, controlla che Tailscale sia "
                "acceso su questo computer.)" % server))
        raise HTTPException(status_code=502, detail=(
            "Server \"%s\" non raggiungibile da questo computer (%s). Tailscale e' acceso qui?"
            % (server, e)))
    return {"ok": True, "host": mio_nome, "server": server, "risposta": esito}


def _agente_pc_config_path() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(base, "ForexBacktestLAB")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "agente_pc.json")


def _agente_pc_carica_config() -> dict:
    try:
        with open(_agente_pc_config_path(), "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _agente_pc_salva_config(d: dict) -> None:
    p = _agente_pc_config_path()
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def _agente_pc_avvio_automatico() -> None:
    try:
        cfg = _agente_pc_carica_config()
        if not cfg.get("attivo"):
            return
        server = str(cfg.get("server") or "").strip()
        utente = str(cfg.get("utente") or "").strip()
        chiave = str(cfg.get("chiave") or "").strip()
        if server and utente and len(chiave) >= 24:
            import agente_pc
            agente_pc.avvia_agente(server, utente, chiave)
    except Exception as e:
        print("[AgentePC] avvio automatico non riuscito: %s" % e)


@app.post("/agente-pc/avvia")
def agente_pc_avvia(body: dict, request: Request):
    """Avvia l'agente PC: connessione in USCITA verso il server (senza porte aperte sul PC)."""
    _solo_dal_pc(request, "Questa impostazione si cambia")
    server = str((body or {}).get("server") or "").strip()
    utente = str((body or {}).get("utente") or "").strip()
    chiave = str((body or {}).get("chiave") or "").strip()
    if not server:
        raise HTTPException(status_code=400, detail="Serve l'indirizzo del server.")
    if not utente or len(chiave) < 24:
        raise HTTPException(status_code=400, detail="Servono utente e una chiave lunga (almeno 24 caratteri).")
    try:
        import agente_pc
        st = agente_pc.avvia_agente(server, utente, chiave)
        try:
            _agente_pc_salva_config({"attivo": True, "server": server, "utente": utente, "chiave": chiave})
        except Exception:
            pass
        return {"ok": True, "agente": st}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/agente-pc/stato")
def agente_pc_stato(request: Request):
    _solo_dal_pc(request, "Questa informazione si legge")
    try:
        import agente_pc
        return {"ok": True, "agente": agente_pc.stato()}
    except Exception as e:
        return {"ok": False, "errore": str(e)}


@app.post("/agente-pc/ferma")
def agente_pc_ferma(request: Request):
    _solo_dal_pc(request, "Questa impostazione si cambia")
    try:
        import agente_pc
        agente_pc.ferma_agente()
        try:
            cfg = _agente_pc_carica_config()
            cfg["attivo"] = False
            _agente_pc_salva_config(cfg)
        except Exception:
            pass
        return {"ok": True, "agente": agente_pc.stato()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/accesso-remoto")
def accesso_remoto_imposta(body: dict, request: Request):
    """Accende o spegne l'accesso: la chiave richiesta E le tre regole di Tailscale Serve insieme.

    Niente riavvio: i servizi non cambiano indirizzo di ascolto (sempre 127.0.0.1), e la
    configurazione la rileggono dal file a ogni richiesta.
    """
    _solo_dal_pc(request, "Questa impostazione si cambia")
    if body.get("rigenera_chiave"):
        ACCESSO_REMOTO["chiave"] = secrets.token_urlsafe(24)
    risposta = {"ok": True, "riavvio_necessario": False}
    if "rete" in body:
        accendi = bool(body.get("rete"))
        if accendi:
            # Prima la chiave pretesa, POI la strada aperta: mai un istante con Tailscale Serve
            # acceso e l'accesso "spento" (che vorrebbe dire 403 a tutti, ma per il motivo sbagliato).
            ACCESSO_REMOTO["rete"] = True
            _salva_accesso()
            risposta["tailscale"] = _accesso.attiva_serve(True)
        else:
            # Al contrario: prima si chiude la strada, poi si smette di accettare la chiave.
            risposta["tailscale"] = _accesso.attiva_serve(False)
            ACCESSO_REMOTO["rete"] = False
            _salva_accesso()
    else:
        _salva_accesso()
    risposta.update({"rete": ACCESSO_REMOTO["rete"], "chiave": ACCESSO_REMOTO["chiave"]})
    return risposta


_MSG_MT5_OCCUPATO_CONNECT = ("MT5 si sta gia' collegando (il primo collegamento dopo l'avvio del "
                             "terminale puo' richiedere fino a un minuto). Riprova tra qualche "
                             "secondo.")


@app.post("/connect")
def connect(body: ConnectRequest):
    global mt5_connected, mt5_terminal_exe_path

    # initialize() avvia/aggancia il terminale MT5 installato su questo PC. Se il terminale ha
    # una finestra modale aperta in primo piano (es. la procedura guidata "Apri un Conto" al
    # primo avvio), il canale IPC può non rispondere e initialize() fallisce: chiudere quella
    # finestra prima di riprovare, di solito, risolve.
    # NOTA DIAGNOSTICA: initialize()/login() del pacchetto MetaTrader5 possono anche sollevare
    # un'eccezione nativa invece di limitarsi a ritornare False — prima questa finiva solo nel
    # log del terminale (500 "nudo", nessun dettaglio nel browser). Ora la catturiamo sempre e
    # la restituiamo nel campo "detail", così compare nel banner rosso dell'app senza dover
    # controllare il prompt dei comandi.
    try:
        init_ok = mt5.initialize()
    except Mt5Occupato:
        # Un ripristino automatico sta gia' collegando MT5 (vedi _MT5_LOCK_ATTESA_MAX_S): non si
        # tocca niente, l'app riprova tra poco e lo trovera' collegato.
        raise HTTPException(status_code=503, detail=_MSG_MT5_OCCUPATO_CONNECT)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Eccezione durante l'avvio del terminale MT5:\n" + traceback.format_exc(),
        )

    if not init_ok:
        # Due cause molto diverse, due messaggi diversi: un utente senza NESSUN terminale MT5
        # installato (caso tipico al primo utilizzo in assoluto) vedeva finora lo stesso messaggio
        # di chi ha il terminale ma con un popup bloccante in primo piano — fuorviante nel primo
        # caso, gli faceva cercare un popup che non esiste.
        if not _find_registered_mt5_terminal():
            raise HTTPException(
                status_code=500,
                detail="Nessun terminale MetaTrader 5 risulta installato su questo PC. Scarica e "
                       "installa il terminale MT5 del tuo broker (o, se non hai ancora un broker, "
                       "quello generico di MetaQuotes), poi riprova a connetterti.",
            )
        raise HTTPException(
            status_code=500,
            detail=f"Impossibile avviare il terminale MT5: {mt5.last_error()} — controlla che non ci sia "
                   f"nessuna finestra/popup aperta in primo piano nel terminale (es. \"Apri un Conto\").",
        )

    try:
        ok = mt5.login(login=body.login, password=body.password, server=body.server)
    except Mt5Occupato:
        # MAI shutdown() qui: chiuderebbe il collegamento che l'altra operazione sta facendo.
        raise HTTPException(status_code=503, detail=_MSG_MT5_OCCUPATO_CONNECT)
    except Exception:
        mt5.shutdown()
        mt5_connected = False
        raise HTTPException(
            status_code=500,
            detail="Eccezione durante il login MT5:\n" + traceback.format_exc(),
        )

    if not ok:
        error = mt5.last_error()
        mt5.shutdown()
        mt5_connected = False
        raise HTTPException(status_code=401, detail=f"Login MT5 fallito: {error}")

    mt5_connected = True
    # Ricordate in RAM per il ripristino automatico, e da ora anche su disco (cifrate DPAPI,
    # richiesto esplicitamente: vedi il commento sopra _CREDENZIALI_MT5_FILE), mai nei log.
    _MT5_CREDENZIALI.update({"login": body.login, "password": body.password, "server": body.server})
    _credenziali_mt5_salva(body.login, body.password, body.server)

    # Tentativo automatico di riaccendere "AutoTrading" se il cambio conto lo ha spento (vedi
    # commento su _try_reenable_autotrading più sopra) — poi si rilegge lo stato VERO, non si
    # assume che il tentativo sia riuscito. autofix_detail spiega ESATTAMENTE dove si è fermato
    # (o resta None se non c'era nulla da fare / il tentativo è stato inviato senza errori).
    autofix_detail = _try_reenable_autotrading()
    # RICHIESTO: subito dopo (e DOPO il tentativo sul trading algoritmico, che ha bisogno della
    # finestra attiva per mandarle Ctrl+E) il terminale torna giu' nella barra delle applicazioni.
    # Vale sia al primo collegamento sia a ogni cambio di conto: /connect passa di qui tutte e due
    # le volte.
    riduci_detail = riduci_terminale_a_icona()
    term = mt5.terminal_info()
    algo_trading = bool(term.trade_allowed) if term is not None else None
    # Catturato qui (connessione appena riuscita, term già letto sopra) per la chiusura precisa
    # in _try_close_mt5_terminal() alla disconnessione — vedi commento sulla variabile globale.
    mt5_terminal_exe_path = None
    if term is not None and getattr(term, "path", None):
        for exe_name in ("terminal64.exe", "terminal.exe"):
            candidate = os.path.join(term.path, exe_name)
            if os.path.isfile(candidate):
                mt5_terminal_exe_path = candidate
                break

    # Dopo un connect riuscito con MT5 collegato, riavvia il feed server (servizio dati MT5,
    # porta 8001) se non e' gia' vivo: best-effort, mai bloccare l'ordine. Vale anche dopo una
    # disconnessione manuale, che ha fermato il custode e il feed server ma ha lasciato il bridge vivo.
    if mt5_connected:
        try:
            _start_mt5_feed_server()
        except Exception as _e:
            _log_bridge("[Connect] riavvio feed server fallito (non bloccante): %s" % _e)
        try:
            _start_mt5_order_worker()
        except Exception as _e:
            _log_bridge("[Connect] avvio worker ordini fallito (non bloccante): %s" % _e)
        try:
            _avvia_custode_mt5_feed()
        except Exception as _e:
            _log_bridge("[Connect] riavvio custode fallito (non bloccante): %s" % _e)

    # DEMO O SOLDI VERI, detto GIA' QUI e non solo da /account (vedi il commento lungo in /account).
    # Serve qui perche' l'app considera la risposta di /connect l'unica fonte sicura del conto
    # collegato (mt5ContoAttivo: /account arriva dal polling e per qualche secondo descrive ancora
    # il conto di prima). Un segnale che arriva nei primi secondi dopo il cambio di conto deve
    # poter sapere SUBITO se quello che ha davanti e' un conto reale. Se la lettura non riesce
    # resta None, e "non lo so" vale come "non abilitare niente da sola".
    _tm = None
    try:
        _ai = mt5.account_info()
        if _ai is not None:
            _tm = getattr(_ai, "trade_mode", None)
    except Exception:
        _tm = None

    # IL NOME DEL SERVER COME LO DICHIARA MT5, non come lo ha digitato l'utente (12 nov 2026).
    #
    # DECISO dal proprietario: "certo e' come la dichiara MT5, non si possono avere interferenze
    # sotto questo aspetto".
    #
    # PERCHE' SERVE: lo stesso conto prendeva DUE identita' diverse secondo da dove l'app lo
    # imparava. Qui, su /connect, tornava `body.server` - cioe' la stringa DIGITATA nel modulo di
    # accesso. Su /account torna `info.server` - quella che dichiara il terminale. La finestra
    # madre impara dalla prima, una finestra duplicata o un altro dispositivo dalla seconda:
    # basta una maiuscola, uno spazio o un suffisso di differenza perche' `login@server` diventi
    # due chiavi, e con due chiavi la prop firm si scorda la challenge, l'interruttore
    # dell'apertura automatica di quel conto non si applica piu' e la domanda "questo conto come
    # lo usi?" riparte da zero.
    #
    # Il campo `server` NON si cambia (chi legge i vecchi non deve rompersi): si AGGIUNGE
    # `server_mt5`, e l'app preferisce quello quando c'e'.
    _server_mt5 = None
    try:
        if _ai is not None:
            _s = getattr(_ai, "server", None)
            if _s:
                _server_mt5 = str(_s)
    except Exception:
        _server_mt5 = None

    return {
        "status": "connected",
        "login": body.login,
        "server": body.server,
        "server_mt5": _server_mt5,
        "trade_mode": _tm,
        "reale": (None if _tm is None else bool(_tm == 2)),
        "algo_trading": algo_trading,
        # Mostrato dall'app SOLO se algo_trading è ancora False: se è tornato già acceso da solo
        # (o il tentativo non era nemmeno necessario), il dettaglio non serve.
        "algo_trading_autofix_detail": (None if algo_trading else autofix_detail),
        # RICHIESTO: il terminale resta ridotto a icona. Se non ci si riesce lo si dice, invece
        # di lasciare la finestra aperta senza spiegare perche'.
        "terminale_ridotto": (riduci_detail is None),
        "terminale_ridotto_detail": riduci_detail,
    }


@app.post("/disconnect")
def disconnect(request: Request):
    global mt5_connected
    # SOLO dal PC. Qui si chiudono MT5, il terminale e questo stesso processo: chiamato dal tablet,
    # nessuno potrebbe piu' riaccenderli se non tornando al computer. Anche con la chiave giusta.
    if not _accesso.richiesta_locale(request):
        raise HTTPException(status_code=403, detail="MT5 e il servizio si spengono dal computer. "
                                                    "Dal tablet puoi chiudere la pagina: sul PC resta tutto acceso.")
    # LA PAGINA SE NE VA: non e' detto che stia chiudendo. Con `?grazia=1` (il beacon di
    # 'pagehide', che scatta anche per una semplice ricarica) si aspetta: vedi SPEGNIMENTO CON
    # GRAZIA sopra. Senza il parametro - i pulsanti "Esci" e "Disconnetti", dove l'intenzione e'
    # dichiarata - si spegne subito, come ha sempre fatto.
    if request.query_params.get("grazia") in ("1", "true", "si"):
        # UN PONTE COLLEGATO A MT5 NON SI SPEGNE PERCHE' LA PAGINA SE NE E' ANDATA.
        #
        # SEGNALATO dal proprietario il 28 ottobre 2026, ed era la TERZA volta sullo stesso
        # punto: «quando avviene una nuova release mi interrompe il collegamento con MT5. I
        # segnali mi arrivano pero' non riesce ad aprire le operazioni. Il programma non puo'
        # interrompere nulla».
        #
        # PERCHE' LA GRAZIA DA SOLA NON BASTAVA: i 90 secondi salvano la RICARICA, perche' chi
        # ricarica torna in due secondi e annulla il conto alla rovescia. Ma se in quel momento
        # la pagina non e' aperta - ed e' il caso suo: il ponte acceso per gli ordini e il
        # browser chiuso - nessuno torna, e allo scadere si spegneva tutto. Da fuori si vedeva
        # esattamente quello che ha descritto: i segnali continuano ad arrivare (li porta un
        # altro processo) e gli ordini non partono piu'.
        #
        # LA REGOLA, e ha la precedenza sulla grazia: collegati a MT5 non si programma NIENTE.
        # Non una grazia piu' lunga - nessuno spegnimento. Un ponte attaccato a un conto non e'
        # un processo dimenticato: e' il processo che sta lavorando, e dall'altra parte ci sono
        # posizioni aperte con il loro stop e il loro target.
        #
        # IL MOTIVO ORIGINALE RESTA SODDISFATTO: lo spegnimento automatico era stato chiesto per
        # non lasciare processi accesi a sua insaputa. Senza MT5 collegato il conto alla
        # rovescia c'e' ancora (sotto), e li' non c'e' niente da perdere. E con MT5 collegato la
        # via d'uscita resta DICHIARATA: «Esci» e «Disconnetti» non chiedono la grazia e
        # spengono tutto subito, come hanno sempre fatto.
        if mt5_connected:
            print("[Ponte] La pagina e' andata via, ma MT5 e' collegato: non spengo niente. "
                  "Per spegnere, «Disconnetti» dall'app.")
            return {"status": "resta_acceso", "perche": "mt5_collegato"}
        _programma_spegnimento()
        return {"status": "spegnimento_programmato", "secondi": SECONDI_DI_GRAZIA}
    # MANUALE (pulsante "Disconnetti"): si disconnette MT5 e si fermano il custode e il feed
    # server, ma il PROCESSO BRIDGE RESTA VIVO - cosi' la riconnessione funziona senza dover
    # riavviare l'applicazione (difetto segnalato: "mi dice sempre di riscaricare i pacchetti").
    # Il grace timer (pagehide, ?grazia=1) resta invariato: vedi sopra.
    try:
        mt5.shutdown()
    except Exception:
        pass
    mt5_connected = False
    # MISURATO (1 dicembre 2026, sera): _mt5_ripristina_se_necessario() ora riprova DAVVERO con
    # le credenziali in RAM anche quando mt5_connected e' gia' False (vedi li' il perche') - senza
    # cancellarle qui, il primo /health o /positions dopo un "Disconnetti" VOLUTO le userebbe per
    # ricollegare MT5 da solo, vanificando il pulsante. Un /connect successivo le rimette.
    _MT5_CREDENZIALI.update({"login": None, "password": None, "server": None})
    _credenziali_mt5_elimina()
    try:
        _try_close_mt5_terminal()
    except Exception:
        pass
    try:
        _ferma_custode_mt5_feed()  # PRIMA di spegnere il servizio, o il custode lo riaccende
    except Exception:
        pass
    try:
        _stop_mt5_feed_server()  # niente processo dati MT5 orfano dopo la disconnessione
    except Exception:
        pass
    try:
        _stop_mt5_order_worker()  # niente worker ordini orfano dopo la disconnessione
    except Exception:
        pass
    _log_bridge("[Disconnect] manuale: MT5 disconnesso, custode e feed server fermati, bridge vivo.")
    return {"status": "disconnected"}


@app.get("/account")
def account():
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")

    info = _foto("account_info", mt5.account_info)
    if info is None:
        raise HTTPException(status_code=500, detail=f"Impossibile leggere il conto: {mt5.last_error()}")

    # RICHIESTO ESPLICITAMENTE: con un conto MT5 collegato l'app deve mostrare capitale e margine
    # libero VERI del conto (non quelli simulati) — aggiunti margin/margin_free/margin_level/profit/
    # credit, letti così come li dà MT5. Campi solo AGGIUNTI: chi leggeva i vecchi non cambia nulla.
    return {
        "login": info.login,
        "server": info.server,
        "balance": info.balance,
        "equity": info.equity,
        "currency": info.currency,
        "leverage": info.leverage,
        "margin": getattr(info, "margin", None),
        "margin_free": getattr(info, "margin_free", None),
        "margin_level": getattr(info, "margin_level", None),
        "profit": getattr(info, "profit", None),
        "credit": getattr(info, "credit", None),
        # DEMO O SOLDI VERI, e detto da MT5 invece che indovinato.
        #
        # RICHIESTO dal proprietario (5 novembre 2026): le aperture automatiche delle sale segnali
        # non devono partire da sole su un conto REALE o prop se non e' lui a spuntarlo. Ma per
        # applicare quella regola l'app deve SAPERE se il conto e' reale, e fino a oggi non lo
        # sapeva: qui tornavano login, server, saldo e margini, mai il tipo di conto. L'unico
        # indizio era il nome del server ("...-Demo"), che e' una CONVENZIONE del broker e non un
        # dato: esistono server reali senza "Live" nel nome e demo senza "Demo". Indovinare il tipo
        # di conto quando la conseguenza e' aprire posizioni con denaro vero non e' accettabile.
        #
        # account_info().trade_mode e' il campo ufficiale di MetaTrader5:
        #   0 = ACCOUNT_TRADE_MODE_DEMO, 1 = ACCOUNT_TRADE_MODE_CONTEST, 2 = ACCOUNT_TRADE_MODE_REAL
        # Si manda il numero grezzo COME LO DA' MT5 e, a fianco, la risposta alla domanda vera.
        # `reale` resta None quando il campo manca (pacchetto MetaTrader5 piu' vecchio): l'app
        # tratta il "non lo so" come "non abilitare niente da sola" - il dubbio deve far scegliere
        # l'utente, non il programma.
        "trade_mode": getattr(info, "trade_mode", None),
        "reale": (None if getattr(info, "trade_mode", None) is None
                  else bool(getattr(info, "trade_mode") == 2)),
    }


# ===================== ORDINI REALI =====================
# Da qui in poi si parla DAVVERO col broker: niente di simulato.

# Traduzione dei codici di ritorno più comuni di order_send() in un messaggio leggibile, così
# l'app può mostrare subito il motivo di un rifiuto invece di un numero nudo.
RETCODE_MESSAGES = {
    10004: "Requote: il prezzo è cambiato, riprova.",
    10006: "Richiesta rifiutata dal broker.",
    10007: "Richiesta annullata dal trader.",
    10008: "Ordine piazzato.",
    10009: "Operazione completata.",
    10010: "Solo una parte della richiesta è stata eseguita.",
    10013: "Richiesta non valida.",
    10014: "Volume non valido per questo simbolo.",
    10015: "Prezzo non valido.",
    10016: "Stop Loss/Take Profit non validi.",
    10017: "Trading disabilitato sul conto.",
    10018: "Mercato chiuso per questo simbolo ora.",
    10019: "Fondi insufficienti per eseguire l'operazione.",
    10020: "Prezzo cambiato.",
    10021: "Nessuna quotazione disponibile per eseguire la richiesta.",
    10025: "Nessuna modifica effettiva richiesta.",
    10026: "Server occupato, riprova.",
    10027: "Trading via Autotrading disabilitato: attiva \"Trading algoritmico\" nella barra "
           "degli strumenti del terminale MT5.",
    10030: "Modalità di esecuzione (filling mode) non supportata dal broker per questo simbolo.",
    10031: "Nessuna connessione col server di trading del broker.",
}


def _deal_reason_labels():
    """Mappa le costanti DEAL_REASON_* del pacchetto MetaTrader5 (numeriche, cambiano significato
    da sole se lette a memoria) a un'etichetta leggibile per il Trade Journal dell'app — usata da
    /deal_reason per dire con CERTEZZA (letto dallo storico deal del broker, non indovinato dal
    prezzo di chiusura) se una posizione reale si è chiusa per SL, TP, Stop Out (margin call del
    broker), chiusura manuale (terminale/mobile/web) o un Expert Advisor. getattr con default None
    perché non tutte le versioni del pacchetto espongono per forza ogni costante."""
    mapping = {}
    for attr, label in (
        ("DEAL_REASON_CLIENT", "MANUAL"),
        ("DEAL_REASON_MOBILE", "MANUAL"),
        ("DEAL_REASON_WEB", "MANUAL"),
        ("DEAL_REASON_EXPERT", "EA"),
        ("DEAL_REASON_SL", "SL"),
        ("DEAL_REASON_TP", "TP"),
        ("DEAL_REASON_SO", "STOP OUT"),
    ):
        val = getattr(mt5, attr, None)
        if val is not None:
            mapping[val] = label
    return mapping


DEAL_REASON_LABELS = _deal_reason_labels()

# ---------------------------------------------------------------------------
# GLI ORDINI CHE QUESTO PONTE HA INVIATO (per dire la verità sul motivo "EA").
#
# SEGNALATO dal proprietario (30 novembre / 1 dicembre 2026), con screenshot: nel Trade Journal
# le posizioni chiuse risultavano "EA", l'etichetta che fa pensare a un robot misterioso sul
# terminale. La verità, misurata e scritta nello stesso endpoint /deal_reason: MT5 classifica
# con reason=EXPERT QUALSIASI ordine passato dall'API del ponte, aperto o chiuso che sia.
# Quindi "EA" qui vuol dire «fatto dal nostro ponte», non «fatto da un EA».
#
# La cura: il ponte registra gli ordini che invia (ticket della posizione + motivo dichiarato
# dal chiamante) e /deal_reason e /history_deals rispondono con quel motivo. Un EXPERT di cui
# il ponte non sa nulla resta "EA": quello è un robot vero sul terminale, e va detto.
# ---------------------------------------------------------------------------
_ORDINI_PONTE_FILE = os.path.join(os.path.dirname(_IMPOSTAZIONI_BOT_FILE), "ordini_ponte.json")
_ORDINI_PONTE = {}
_ORDINI_PONTE_LOCK = threading.Lock()
_ORDINI_PONTE_MAX = 500


def _ponte_ordini_carica():
    global _ORDINI_PONTE
    try:
        if os.path.isfile(_ORDINI_PONTE_FILE):
            dati = json.loads(open(_ORDINI_PONTE_FILE, encoding="utf-8").read())
            if isinstance(dati, dict):
                _ORDINI_PONTE = {str(k): v for k, v in dati.items() if isinstance(v, dict)}
    except Exception:
        _ORDINI_PONTE = {}


def _ponte_ordini_salva():
    try:
        os.makedirs(os.path.dirname(_ORDINI_PONTE_FILE), exist_ok=True)
        temporaneo = _ORDINI_PONTE_FILE + ".tmp"
        with open(temporaneo, "w", encoding="utf-8") as f:
            f.write(json.dumps(_ORDINI_PONTE, ensure_ascii=False))
        os.replace(temporaneo, _ORDINI_PONTE_FILE)
    except Exception:
        pass


def ticket_da_risultato_ordine(result):
    """Ticket posizione da usare come chiave di riconciliazione.

    MISURATO (0-sexies, 3 dicembre 2026): il ponte registrava result.deal ma il sistema
    usa result.order come ticket (restituito da /order/market e usato dal Journal/chiusura).
    Deal e order sono identificativi diversi in MT5: salvare il deal rompe la riconciliazione.
    Regola: preferisci order (ticket posizione/ordine), poi deal come fallback.
    """
    if result is None:
        return None
    for nome in ("order", "deal"):
        valore = getattr(result, nome, None)
        try:
            intero = int(valore)
        except Exception:
            continue
        if intero:
            return intero
    return None


def ponte_registra_ordine(ticket, tipo, motivo=None, *, deal=None, order=None):
    """Ricorda un ordine INVIATO da questo ponte: ticket posizione, tipo (apertura/chiusura),
    motivo dichiarato dal chiamante. Senza motivo resta il fatto che l'ordine e' nostro.
    Salva anche deal/order quando disponibili per riconciliazione (0-sexies)."""
    try:
        ticket = int(ticket)
    except Exception:
        return
    voce = {"tipo": tipo, "motivo": (motivo or None),
            "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    if deal is not None:
        try:
            voce["deal"] = int(deal)
        except Exception:
            pass
    if order is not None:
        try:
            voce["order"] = int(order)
        except Exception:
            pass
    with _ORDINI_PONTE_LOCK:
        _ORDINI_PONTE[str(ticket)] = voce
        # indicizza anche deal/order secondari verso la stessa voce (riconciliazione)
        for extra in (deal, order):
            try:
                extra_i = int(extra)
            except Exception:
                continue
            if extra_i and str(extra_i) != str(ticket):
                _ORDINI_PONTE.setdefault(str(extra_i), {"alias_di": str(ticket), **voce})
        if len(_ORDINI_PONTE) > _ORDINI_PONTE_MAX:
            for k in list(_ORDINI_PONTE.keys())[:-_ORDINI_PONTE_MAX]:
                _ORDINI_PONTE.pop(k, None)
        _ponte_ordini_salva()


def ponte_motivo_chiusura(ticket):
    """Il motivo vero della chiusura, se l'ha chiusa questo ponte; altrimenti None."""
    try:
        chiave = str(int(ticket))
    except Exception:
        return None
    with _ORDINI_PONTE_LOCK:
        voce = _ORDINI_PONTE.get(chiave)
    if not voce or voce.get("tipo") != "chiusura":
        return None
    return voce.get("motivo")


def ponte_ha_chiuso(ticket):
    try:
        chiave = str(int(ticket))
    except Exception:
        return False
    with _ORDINI_PONTE_LOCK:
        voce = _ORDINI_PONTE.get(chiave)
    return bool(voce and voce.get("tipo") == "chiusura")


def ponte_etichetta_chiusura(ticket, label):
    """L'etichetta da mostrare nel Trade Journal per una posizione chiusa.
    «EA» del ponte diventa il motivo dichiarato da chi ha chiuso (es. «struttura invalidata,
    chiusura in profitto»), o «PONTE» se la chiusura è nostra ma il motivo non è stato detto.
    Un EA vero sul terminale resta «EA». SL, TP, MANUAL e STOP OUT non si toccano."""
    if label != "EA":
        return label
    motivo = ponte_motivo_chiusura(ticket)
    if motivo:
        return motivo
    if ponte_ha_chiuso(ticket):
        return "PONTE"
    return label


_ponte_ordini_carica()


# CHI APRE E' UNO SOLO (8 dicembre 2026, decisione del proprietario).
#
# RICHIESTO: "l'esecutore deve essere soltanto uno non possono essere piu' di uno, va
# bene piu' motori ma chi apre e' solo uno".
#
# MISURATO quel giorno nel giornale di questo ponte (dati/ordini_ponte.json, 500 voci), 
# raggruppando per il commento dell'ordine, che e' l'impronta di chi lo manda:
#
#     398  FBL-Demo                      esecutore_demo_live.py   (quello voluto)
#      63  FBL-ANA                       analista_live_aperture.py
#      16  Manuale                       il proprietario dall'app
#      11  FBL-Py-ifvg_inv/hs/trendline  segnali_browser_decisore.py
#       4  Sweeps & IFVG - segnale sweep il bot dentro app.html
#       6  (commento vuoto)              non attribuibile a nessuno
#
# Sul quarto: NON era SegnaliBridge, come avevo creduto prima di leggere il codice.
# app.html (riga ~38974) manda come commento il NOME DELLA STRATEGIA quando apre il suo
# bot interno, e "Manuale" solo per i click diretti del proprietario. Quindi il bot del
# browser e' un apritore a tutti gli effetti, e con l'interruttore master acceso apre
# in parallelo all'esecutore Python.
#
# Cinque mittenti automatici diversi, piu' sei ordini che nessuno sa da dove vengano.
#
# PERCHE' LA GUARDIA STA QUI E NON NEI MOTORI: ogni motore ha la sua, e si e' visto come
# finisce - cinque guardie da tenere allineate a mano sono cinque occasioni di
# dimenticarne una, e il prossimo script nascerebbe scoperto. Questo ponte invece e' la
# PORTA UNICA: nessun ordine raggiunge MT5 senza passare da qui. Una guardia qui vale per
# tutti, compresi i motori che non sono ancora stati scritti.
#
# NON spegne i motori e non cancella codice: i motori possono continuare ad analizzare e a
# proporre. Semplicemente non aprono. L'unificazione dei motori in un solo analista resta
# da fare: questa guardia serve a non fare danni nel frattempo.
#
# Si disattiva senza toccare il codice: FBL_APRITORE_UNICO=0.
# Banco: laboratorio/ponte/test_apritore_unico.py
#
# LA REGOLA E' UNA LISTA DI RIFIUTO, NON DI PERMESSO (corretto l'8 dicembre 2026 dopo una
# misura). La prima versione autorizzava solo i commenti "FBL-Demo" e "Manuale" e rifiutava
# tutto il resto, commento vuoto compreso. Il collaudo ha misurato il danno: due banchi del
# ponte rossi (test_riconnessione_prima_di_rifiutare.py), perche' un ordine a mercato senza
# commento e' legittimo. Con quella regola in produzione il proprietario non avrebbe piu'
# potuto aprire dall'app, e il bot interno di app.html - che manda il NOME DELLA STRATEGIA
# come commento - sarebbe stato zittito senza che nessuno l'avesse deciso.
# Quindi: si bloccano per nome i motori automatici SECONDARI, e passa tutto il resto.
def _apritori_bloccati():
    """I prefissi di commento dei motori che NON possono aprire. Il proprietario li puo'
    cambiare senza ricompilare, perche' un elenco scritto nel sorgente invecchia male.
    """
    grezzo = os.environ.get("FBL_APRITORI_BLOCCATI")
    if grezzo is None:
        # Misurato su dati/ordini_ponte.json (500 voci, campo "motivo" = impronta del
        # mittente): gli apritori erano QUATTRO, non uno.
        #   FBL-ANA  -> analista_live_aperture.py        (63 ordini)
        #   FBL-Py   -> segnali_browser_decisore.py      (11 ordini)
        #   Sweeps   -> SegnaliBridge.exe, segnale sweep  (4 ordini)
        # Restano liberi di aprire, perche' non sono motori secondari:
        #   FBL-Demo -> esecutore_demo_live.py (398 ordini): ha il cancello A2, i profili
        #               di rischio e il custode che lo tiene vivo. E' l'apritore unico.
        #   Manuale, nome di una strategia, commento vuoto -> vengono dall'app, cioe' dal
        #               proprietario o dal bot che lui avvia. Non si zittiscono da qui.
        grezzo = "FBL-ANA,FBL-Py,Sweeps,FBL-PB5A,FBL-Terzo,FBL-Squadra"
    return tuple(x.strip() for x in str(grezzo).split(",") if x.strip())


def _guardia_apritore_unico_attiva():
    return str(os.environ.get("FBL_APRITORE_UNICO", "1")).strip() not in ("0", "no", "false")



def _estrai_conto_cfg_da_payload_impostazioni(payload):
    """Estrae blocco conto da payload impostazioni_bot.

    impostazioni_bot_leggi() ritorna {"ok":..., "dati": {...impostazioni...}, "salvato_at":...}.
    Quindi il conto sta in payload["dati"]["conto"] (annidato), non in payload["conto"].
    """
    if not isinstance(payload, dict):
        return None
    dati = payload.get("dati")
    if isinstance(dati, dict):
        conto = dati.get("conto") if isinstance(dati.get("conto"), dict) else dati.get("challenge")
        if isinstance(conto, dict):
            return conto
    # compatibilita' se qualcuno passa gia' il dict impostazioni diretto
    conto = payload.get("conto") if isinstance(payload.get("conto"), dict) else payload.get("challenge")
    return conto if isinstance(conto, dict) else None


def _baseline_giorno_utc(percorso_baseline, giorno_utc, balance_corrente):
    """Legge/scrive baseline giornaliera UTC (policy MSG-0067).

    Ritorna (equity_start_giorno, baseline_creata_ora, errore).
    - se file manca/rotto o e' di giorno diverso: scrive baseline col balance corrente e ritorna creata_ora=True
    - se file del giorno corrente: ritorna valore letto, creata_ora=False
    """
    def _n(x):
        try:
            v = float(x)
            return v if v == v and abs(v) != float('inf') else None
        except Exception:
            return None
    giorno = str(giorno_utc or "").strip()
    bal = _n(balance_corrente)
    if not giorno:
        return None, False, "giorno UTC non valido"
    obj = None
    try:
        if percorso_baseline and os.path.isfile(percorso_baseline):
            with open(percorso_baseline, "r", encoding="utf-8") as f:
                obj = json.load(f)
    except Exception:
        obj = None
    if isinstance(obj, dict) and str(obj.get("giorno") or "").strip() == giorno:
        esg = _n(obj.get("equity_start_giorno"))
        if esg is not None:
            return esg, False, None
    # baseline mancante/vecchia/rotta: scriverla col balance corrente e lasciar passare
    if bal is None:
        return None, False, "balance corrente non disponibile per baseline"
    nuovo = {
        "giorno": giorno,
        "equity_start_giorno": bal,
        "scritto_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    try:
        cartella = os.path.dirname(percorso_baseline)
        if cartella:
            os.makedirs(cartella, exist_ok=True)
        tmp = percorso_baseline + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(nuovo, f, ensure_ascii=False)
        os.replace(tmp, percorso_baseline)
    except Exception as e:
        return None, False, f"impossibile scrivere baseline: {e}"
    return bal, True, None


def _valuta_blocco_challenge_ponte(conto_cfg, equity, balance, posizioni_aperte,
                                  equity_start_giorno=None, giorno_corrente_chiave=None,
                                  stato_precedente=None, margine_usato_pct=None,
                                  rischio_operazione_pct=None):
    """Valuta se la challenge/limiti conto devono bloccare un'apertura (puro, testabile).

    Policy (MSG-0057):
      (a) profilo NON leggibile -> NON bloccare, loggare "profilo conto non leggibile"
      (b) profilo = libero -> MAI rifiutare
      (c) profilo = challenge MA stato/equity NON misurabile -> RIFIUTARE
    Wiring (MSG-0061): puo_aprire_nuova_posizione(cfg, stato_dict, posizioni_aperte,...)
    dove stato_dict e' il dict intero restituito da valuta_stato_challenge.
    """
    if not isinstance(conto_cfg, dict):
        return {"blocca": False, "motivo": "profilo conto non leggibile (policy a)", "policy": "a"}
    modalita = str(conto_cfg.get("modalita") or conto_cfg.get("profilo") or "libero").strip().lower()
    if modalita in ("", "libero", "free"):
        return {"blocca": False, "motivo": "profilo libero", "policy": "b"}
    if modalita != "challenge":
        return {"blocca": False, "motivo": f"profilo conto non leggibile (modalita={modalita!r}) (policy a)", "policy": "a"}

    def _n(x):
        try:
            v = float(x)
            return v if v == v and abs(v) != float('inf') else None
        except Exception:
            return None

    eq = _n(equity)
    bal = _n(balance)
    if eq is None or bal is None:
        return {"blocca": True, "motivo": "profilo challenge: equity/balance non misurabile (policy c)", "policy": "c"}

    esg = _n(equity_start_giorno)
    prev = stato_precedente if isinstance(stato_precedente, dict) else {}
    if esg is None:
        esg = _n(prev.get("equity_start_giorno"))
    if esg is None:
        return {"blocca": True, "motivo": "profilo challenge: equity_start_giorno non misurabile (policy c)", "policy": "c"}

    try:
        from regole_challenge import config_conto_da_impostazioni, valuta_stato_challenge, puo_aprire_nuova_posizione as _puo
    except Exception:
        try:
            from laboratorio.ricerca_strategie.regole_challenge import config_conto_da_impostazioni, valuta_stato_challenge, puo_aprire_nuova_posizione as _puo
        except Exception as e:
            return {"blocca": True, "motivo": f"profilo challenge: regole_challenge non disponibili ({e}) (policy c)", "policy": "c"}

    cfg = config_conto_da_impostazioni({"conto": conto_cfg})
    if str(cfg.get("modalita")) != "challenge":
        return {"blocca": False, "motivo": "profilo libero", "policy": "b"}

    eq_iniziale = _n(prev.get("equity_iniziale")) or _n(conto_cfg.get("capitale_iniziale")) or _n(cfg.get("capitale_iniziale")) or esg
    eq_picco = _n(prev.get("equity_picco"))
    if eq_picco is None:
        eq_picco = max(eq, esg, eq_iniziale)
    giorno = giorno_corrente_chiave or prev.get("giorno_corrente_chiave")
    stato = valuta_stato_challenge(cfg, eq_iniziale, eq, eq_picco, esg, giorno, prev)
    ok, motivo = _puo(cfg, stato, int(_n(posizioni_aperte) or 0), margine_usato_pct, rischio_operazione_pct)
    if ok:
        return {"blocca": False, "motivo": motivo, "policy": "ok", "stato": stato.get("stato")}
    return {"blocca": True, "motivo": motivo, "policy": "limite", "stato": stato.get("stato")}


def _valuta_blocco_challenge_ponte_runtime(payload_impostazioni, equity, balance, posizioni_aperte,
                                           percorso_baseline, giorno_utc, stato_precedente=None):
    """Valutazione runtime con policy baseline giorno (MSG-0067)."""
    conto = _estrai_conto_cfg_da_payload_impostazioni(payload_impostazioni)
    if not isinstance(conto, dict):
        return {"blocca": False, "motivo": "profilo conto non leggibile (policy a)", "policy": "a"}
    modalita = str(conto.get("modalita") or conto.get("profilo") or "libero").strip().lower()
    if modalita in ("", "libero", "free"):
        return {"blocca": False, "motivo": "profilo libero", "policy": "b"}
    if modalita != "challenge":
        return {"blocca": False, "motivo": f"profilo conto non leggibile (modalita={modalita!r}) (policy a)", "policy": "a"}

    def _n(x):
        try:
            v = float(x)
            return v if v == v and abs(v) != float('inf') else None
        except Exception:
            return None
    eq = _n(equity)
    bal = _n(balance)
    if eq is None or bal is None:
        return {"blocca": True, "motivo": "profilo challenge: equity/balance non misurabile (policy c)", "policy": "c"}

    esg, creata, err = _baseline_giorno_utc(percorso_baseline, giorno_utc, bal)
    if err and esg is None:
        # se non si riesce neanche a creare baseline perche' balance mancante sarebbe gia' sopra; qui e' errore scrittura
        # ma balance c'e': in caso di errore scrittura trattiamo come fail-closed in challenge (dato non misurabile)
        return {"blocca": True, "motivo": f"profilo challenge: baseline giorno non misurabile ({err}) (policy c)", "policy": "c"}
    if creata:
        return {"blocca": False, "motivo": "baseline giorno UTC scritta (primo ordine del giorno): passa", "policy": "baseline_creata", "equity_start_giorno": esg}

    return _valuta_blocco_challenge_ponte(
        conto_cfg=conto,
        equity=eq, balance=bal, posizioni_aperte=posizioni_aperte,
        equity_start_giorno=esg, giorno_corrente_chiave=giorno_utc,
        stato_precedente=stato_precedente,
    )


def _ensure_limiti_challenge_ok(rotta):
    """Guardia challenge sulla porta unica ordini (MSG-0057/0067)."""
    try:
        payload = impostazioni_bot_leggi()
    except Exception:
        payload = None
    conto = _estrai_conto_cfg_da_payload_impostazioni(payload)
    if not isinstance(conto, dict):
        try:
            print("[ChallengeGuard] profilo conto non leggibile (policy a) - nessun blocco")
        except Exception:
            pass
        return
    modalita = str(conto.get("modalita") or conto.get("profilo") or "libero").strip().lower()
    if modalita in ("", "libero", "free"):
        return

    equity = balance = None
    pos_n = None
    try:
        import MetaTrader5 as _mt5
        ai = _mt5.account_info()
        if ai is not None:
            equity = getattr(ai, 'equity', None)
            balance = getattr(ai, 'balance', None)
        poss = _mt5.positions_get()
        if poss is not None:
            pos_n = len(poss)
    except Exception:
        pass

    giorno_utc = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%d")
    percorso_baseline = os.path.join(_cartella_dati_bot(), "baseline_giorno.json")
    esito = _valuta_blocco_challenge_ponte_runtime(
        payload_impostazioni=payload,
        equity=equity, balance=balance, posizioni_aperte=pos_n,
        percorso_baseline=percorso_baseline,
        giorno_utc=giorno_utc,
        stato_precedente=None,
    )
    if esito.get("blocca"):
        raise HTTPException(403, f"Blocco challenge/limiti conto ({rotta}): {esito.get('motivo')}")
    return

def _ensure_apritore_autorizzato(comment, rotta):
    """Rifiuta un ordine che dichiari un motore secondario come mittente."""
    if not _guardia_apritore_unico_attiva():
        return
    bloccati = _apritori_bloccati()
    testo = str(comment or "").strip()
    if not testo:
        return
    colpevole = next((pfx for pfx in bloccati if testo.startswith(pfx)), None)
    if colpevole is None:
        return
    motivo = (
        "Ordine rifiutato: chi apre le posizioni e' uno solo. "
        f"Il commento dichiarato e' {testo!r}, cioe' il motore {colpevole}, "
        "che puo' analizzare e proporre ma non aprire. "
        "Per cambiare elenco: FBL_APRITORI_BLOCCATI. Per disattivare: FBL_APRITORE_UNICO=0."
    )
    try:
        print("[ApritoreUnico] RIFIUTATO su %s: commento=%r motore=%s"
              % (rotta, testo, colpevole))
    except Exception:
        pass
    raise HTTPException(status_code=409, detail=motivo)


def _ensure_trading_allowed():
    """Controllo veloce PRIMA di chiamare order_send(): se AutoTrading/trading sul conto non è
    permesso, order_send() del pacchetto MetaTrader5 può restare bloccato invece di rispondere
    subito con un errore chiaro — meglio fermarsi qui con un messaggio utile che lasciare
    appesa la richiesta (e il browser) senza spiegazioni."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=503, detail="MT5 non connesso: ripristino automatico non riuscito")
    term = mt5.terminal_info()
    if term is not None and not term.trade_allowed:
        raise HTTPException(
            status_code=400,
            detail="Trading algoritmico disattivato nel terminale: attiva il pulsante "
                   "\"AutoTrading\"/\"Trading algoritmico\" nella barra degli strumenti "
                   "principale di MT5 (deve diventare verde), poi riprova.",
        )
    acc = mt5.account_info()
    if acc is not None and not acc.trade_allowed:
        raise HTTPException(
            status_code=400,
            detail="Il trading non è permesso su questo conto in questo momento (conto in "
                   "sola lettura, o trading disabilitato dal broker/server).",
        )


def _ensure_symbol(symbol: str):
    """Verifica che il simbolo esista per questo broker/conto e lo rende visibile/selezionabile
    per il trading (un simbolo non "spuntato" nel Market Watch del terminale può rifiutare gli
    ordini pur esistendo)."""
    info = mt5.symbol_info(symbol)
    if info is None:
        raise HTTPException(
            status_code=404,
            detail=f"Simbolo '{symbol}' non trovato su questo broker/conto. Il nome esatto del "
                   f"simbolo può variare da broker a broker (es. suffissi come .m o .a): "
                   f"controlla il Market Watch del terminale MT5.",
        )
    if not info.visible:
        if not mt5.symbol_select(symbol, True):
            raise HTTPException(status_code=500, detail=f"Impossibile selezionare il simbolo '{symbol}': {mt5.last_error()}")
        info = mt5.symbol_info(symbol)
    return info


def _volume_leggibile(v) -> str:
    """Un numero come lo scriverebbe una persona: 0.1, non 0.1000000000000000055."""
    try:
        return ("%.8f" % float(v)).rstrip("0").rstrip(".") or "0"
    except Exception:
        return str(v)


def _round_volume(info, volume: float) -> float:
    """Porta il volume sul passo del simbolo SENZA MAI FARLO CRESCERE.

    IL VOLUME ESEGUITO E' <= DI QUELLO RICHIESTO. Sempre. Non e' un dettaglio tecnico: e' la
    regola che tiene il rischio dentro quello che l'utente ha scelto.

    COM'ERA (trovato con un audit il 17 novembre 2026, non da una segnalazione):
        step = info.volume_step or 0.01
        vol = round(round(volume / step) * step, 8)      # al piu' VICINO, quindi anche in su
        vol = max(info.volume_min, min(info.volume_max, vol))   # e poi ALZATO al minimo
    Su un simbolo con passo o minimo 0,1 - indici e molti CFD cripto - 0,03 lot richiesti
    diventavano 0,1: il rischio scelto moltiplicato per tre, in silenzio. La pagina calcola
    sempre col passo 0,01 (`opz.passo` e' valorizzato solo per Kraken) e non confronta il
    volume tornato con quello chiesto, quindi la differenza non si vedeva da nessuna parte.
    Il commento di prima parlava di «far rifiutare l'intero ordine dal broker»: era scritto
    pensando al rifiuto tecnico, non al rischio. Sono due problemi diversi, e qui vince il
    rischio.

    ORA:
      - si arrotonda PER DIFETTO al passo;
      - il tetto volume_max si applica (ridurre e' sempre sicuro);
      - se quel che resta e' sotto il volume_min del simbolo si RIFIUTA, con un motivo
        scritto che la pagina mostra nel pannello segnali. Alzare al minimo vorrebbe dire
        aprire una posizione piu' grande di quella decisa, e quello non e' un ripiego
        accettabile: meglio un segnale non aperto che una posizione tripla.

    PERCHE' `int(round(q, 9))` E NON UN FLOOR DIRETTO: 0,29 diviso 0,01 in binario fa
    28,999999999999996, e un floor ingenuo tornerebbe 0,28 - una riduzione silenziosa su un
    volume che era GIA' giusto. Il round al nono decimale toglie il rumore del binario, e
    l'int fa il per difetto su un numero pulito.
    """
    step = info.volume_step or 0.01
    minimo = getattr(info, "volume_min", 0.0) or 0.0
    massimo = getattr(info, "volume_max", None)

    volume = float(volume)
    if volume <= 0:
        # I chiamanti rifiutano gia' un volume non positivo ("Volume non valido"): qui non si
        # inventa un minimo, si restituisce zero e la decisione resta loro.
        return 0.0

    passi = int(round(volume / step, 9))
    vol = round(passi * step, 8)
    if massimo:
        vol = min(vol, float(massimo))

    if vol < minimo - 1e-9:
        raise HTTPException(
            status_code=400,
            detail=(
                "Volume troppo piccolo per {sym}: richiesti {ric} lot, ma questo simbolo ha "
                "passo {passo} e minimo {min_}. Arrotondando per difetto resterebbero {vol} lot. "
                "L'ordine NON viene aperto: portarlo al minimo vorrebbe dire aprire una "
                "posizione piu' grande di quella decisa, e il rischio scelto non si tocca. "
                "Alza il rischio della sala, oppure apri a mano la dimensione che vuoi."
            ).format(
                sym=getattr(info, "name", None) or "questo simbolo",
                ric=_volume_leggibile(volume),
                passo=_volume_leggibile(step),
                min_=_volume_leggibile(minimo),
                vol=_volume_leggibile(vol),
            ),
        )
    return vol


def _pick_filling_mode(info):
    """Non tutti i broker accettano tutte le "filling policy". Per doc MQL5: se il bitmask
    filling_mode del simbolo non include né FOK né IOC, l'UNICA modalità valida è
    ORDER_FILLING_RETURN — BUG RISOLTO: qui si ripiegava erroneamente su IOC anche in quel
    caso, che è esattamente ciò che produceva "Unsupported filling mode" (retcode 10030) su
    ogni ordine, sia da bridge.py che da test_order.py."""
    try:
        mode_bits = info.filling_mode
        if mode_bits & mt5.SYMBOL_FILLING_FOK:
            return mt5.ORDER_FILLING_FOK
        if mode_bits & mt5.SYMBOL_FILLING_IOC:
            return mt5.ORDER_FILLING_IOC
    except Exception:
        pass
    return mt5.ORDER_FILLING_RETURN


def _send_trying_fillings(request: dict):
    """Invia l'ordine provando più "filling policy" in sequenza se il broker rifiuta con
    retcode 10030 (Unsupported filling mode): più robusto della sola lettura del bitmask del
    simbolo, che alcuni broker riportano in modo impreciso o incompleto. Si ferma al primo
    successo, o al primo rifiuto con un motivo DIVERSO da 10030 (in quel caso ritentare con
    un'altra modalità non risolverebbe nulla)."""
    candidates = []
    for mode in (request.get("type_filling"), mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_RETURN):
        if mode is not None and mode not in candidates:
            candidates.append(mode)

    last_result = None
    last_exc = None
    for mode in candidates:
        req = dict(request, type_filling=mode)
        try:
            # MISURATO (3 dicembre 2026, tardi nella serata): la causa dell'"ESITO SCONOSCIUTO"
            # NON e' il processo di lunga durata ne' il canale IPC guasto, come si era creduto
            # inizialmente (vedi il vecchio commento qui sotto, lasciato come storia). Con
            # Python 3.14 e MetaTrader5 5.0.6231, order_send/order_check rifiutano un **kwargs
            # VUOTO: f(*args, **{}) torna None con -2 "Unnamed arguments not allowed", mentre
            # f(*args) funziona. Gli intermediari di tutti e tre i processi inoltravano **{} e
            # quindi rompevano l'invio anche in un processo appena nato - per questo riavviare
            # il worker non riparava niente. Ora nessun intermediario inoltra kwargs vuoti
            # (test: laboratorio/ponte/test_kwargs_vuoti_mt5.py).
            # L'invio vero resta nel worker separato mt5_order_worker.py (porta 8002, vedi
            # _worker_order_send()): quando un esito e' davvero ignoto, il worker viene
            # riavviato SOLO per il tentativo successivo, mai per ritentare questo ordine.
            # Il lock cross-processo e' un file (_mt5_ordine_lock_cross_processo), indifferente
            # a quale processo lo tiene: avvisa mt5_feed_server.py di aspettare durante l'invio.
            with _mt5_ordine_lock_cross_processo():
                result = _worker_order_send(req)
        except Exception:
            last_exc = traceback.format_exc()
            continue
        if result is None:
            # ESITO IGNOTO: NON SI RITENTA MAI (12 novembre 2026).
            # Prima qui c'era `continue`, cioe' si rimandava lo stesso ordine con un'altra
            # filling policy. Ma «order_send non ha risposto» NON vuol dire «non e' stato
            # eseguito»: vuol dire che non lo sappiamo. Rimandare una richiesta di trade dopo
            # un esito ignoto puo' DUPLICARLA, e su una chiusura significa aprire la posizione
            # opposta. L'unica risposta onesta e' fermarsi e dirlo: chi chiama deve rileggere
            # posizioni e deal per sapere cos'e' successo davvero. _worker_order_send() ha gia'
            # riavviato da solo il worker ordini per il PROSSIMO tentativo - mai per questo.
            global mt5_connected, _mt5_canale_trading_rotto
            mt5_connected = False
            _mt5_canale_trading_rotto = True
            dettaglio_ultimo = _last_worker_order_error
            dettaglio_ultimo_txt = f" Ultimo errore MT5/worker: {dettaglio_ultimo!r}." if dettaglio_ultimo else ""
            raise HTTPException(
                status_code=502,
                detail=("ESITO SCONOSCIUTO: il terminale non ha risposto all'invio. L'operazione "
                        "potrebbe essere stata eseguita lo stesso. NON e' stata rimandata, per non "
                        "rischiare un doppione: controlla le posizioni prima di riprovare. Il "
                        "worker ordini e' stato riavviato per il prossimo tentativo."
                        + dettaglio_ultimo_txt),
            )
        if result.retcode == mt5.TRADE_RETCODE_DONE or result.retcode == 10010:
            # Un vero order_send e' arrivato fino in fondo: il canale trading funziona di
            # nuovo, qualunque fosse il motivo del guasto precedente.
            _mt5_canale_trading_rotto = False
        if result.retcode == mt5.TRADE_RETCODE_DONE:
            return result
        if result.retcode == 10010:
            # ESEGUITA SOLO IN PARTE: e' un'ESECUZIONE, non un rifiuto (12 novembre 2026).
            # Prima finiva in last_result e usciva come «Ordine rifiutato dal broker»: su una
            # chiusura, meta' posizione era chiusa DAVVERO e chi leggeva credeva di essere
            # ancora dentro per intero. Con type_filling IOC - la seconda modalita' che questa
            # funzione prova sempre - l'esecuzione parziale e' l'esito NORMALE quando la
            # liquidita' non basta: non e' un caso raro. La rotta lo riconosce dal retcode.
            return result
        last_result = result
        if result.retcode != 10030:  # errore diverso da "filling non supportato": non ha senso provare un'altra modalità
            break

    if last_result is not None:
        msg = RETCODE_MESSAGES.get(last_result.retcode, f"codice {last_result.retcode}")
        raise HTTPException(status_code=400, detail=f"Ordine rifiutato dal broker: {msg} (retcode {last_result.retcode})")
    if last_exc:
        raise HTTPException(status_code=500, detail="Eccezione durante l'invio dell'ordine a MT5:\n" + last_exc)
    raise HTTPException(status_code=500, detail=f"order_send non ha risposto: {mt5.last_error()}")


def _send_and_check(request: dict):
    """Invio "semplice" (una sola chiamata, senza provare più filling mode): usato per le
    richieste che non riguardano l'esecuzione di un ordine a mercato/chiusura (es. modifica
    SL/TP via TRADE_ACTION_SLTP, dove il filling mode non si applica)."""
    try:
        # Stessa cura di _send_trying_fillings (vedi il commento lungo li'): l'invio vero avviene
        # nel worker separato (porta 8002), mai in questo processo. Il lock a file contro
        # mt5_feed_server.py resta qui.
        with _mt5_ordine_lock_cross_processo():
            result = _worker_order_send(request)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Eccezione durante l'invio dell'ordine a MT5:\n" + traceback.format_exc(),
        )
    global mt5_connected, _mt5_canale_trading_rotto
    if result is None:
        # Stessa cura di _send_trying_fillings qui sopra: _worker_order_send() ha gia' riavviato
        # da solo il worker ordini per il PROSSIMO tentativo, mai per questo.
        mt5_connected = False
        _mt5_canale_trading_rotto = True
        dettaglio_ultimo = _last_worker_order_error
        dettaglio_ultimo_txt = f" Ultimo errore MT5/worker: {dettaglio_ultimo!r}." if dettaglio_ultimo else ""
        raise HTTPException(status_code=500,
            detail="order_send non ha risposto. Il worker ordini e' stato riavviato per il "
                   "prossimo tentativo." + dettaglio_ultimo_txt)
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        msg = RETCODE_MESSAGES.get(result.retcode, f"codice {result.retcode}")
        raise HTTPException(status_code=400, detail=f"Ordine rifiutato dal broker: {msg} (retcode {result.retcode})")
    _mt5_canale_trading_rotto = False
    return result


# UN TICK E' FRESCO SOLO SE AVANZA (14 novembre 2026). Stessa cura di mt5_feed_server.py, dove
# sta il commento lungo con i numeri. In breve: a mercato chiuso l'ultimo tick resta sempre lo
# stesso, e la sua ETA' - se e' un numero intero di ore - cade sulla griglia della mezz'ora e
# veniva scambiata per un fuso orario (misurato: -15 ore con 27 secondi di residuo). Due
# guardie nuove: nessun server MT5 sta oltre 14 ore da UTC, e un tick vale solo se e' piu'
# nuovo dell'ultimo visto.
# LO SCARTO PIU' A OVEST CHE UN SERVER MT5 PUO' AVERE (21 novembre 2026).
#
# MISURATO sul PC del proprietario, di sabato: /history rispondeva
# "utc_offset_seconds_applied": -9000, cioe' -2h30, e OGNI candela usciva spostata. Nessun broker
# sta a -2h30: quel numero era l'ETA' di un tick fermo da 4 ore e mezza (grezzo = scarto - eta').
# Siccome -9000 e' un multiplo tondo di mezz'ora, passava la griglia; e la guardia sull'eta'
# accettava fino a 24 ore, benche' il commento sopra dicesse gia' "basta superare i 5 minuti".
# Poi finiva scritto su disco e restava sbagliato anche dopo il riavvio.
#
# LA REGOLA, che vale per qualunque broker senza indovinare il suo fuso: grezzo = scarto - eta'.
# Un tick fresco da' lo scarto vero (i server MT5 stanno da UTC+0 in su, EET +2/+3 nella quasi
# totalita'); un tick vecchio da' un numero PIU' PICCOLO di qualunque fuso reale. Sotto UTC-1
# quindi non si sta misurando un fuso: si sta misurando l'eta' di un tick fermo.
_SCARTO_MINIMO_PLAUSIBILE = -3600

_epoch_massimo_visto = 0


def _scarto_fresco_da_epoch(epoch, now) -> Optional[int]:
    """Lo scarto server/UTC misurato da un epoch di tick SOLO se quell'epoch è davvero fresco,
    altrimenti None.

    Guardia del 18/10/2026 contro il difetto MISURATO sul grafico: un tick lasciato indietro da
    8h20 (chiusura giornaliera di XAU/USD alle 04:55 del server, richiesta alle 13:15) veniva
    usato comunque per calcolare lo scarto, e l'ETÀ del vecchio tick si sommava al fuso orario
    reale — tutte le candele spostate di 8h20. Gli orologi dei broker cadono su ore o mezz'ore
    intere (griglia 1800 s): con un epoch fresco il residuo dalla griglia è di secondi (jitter di
    rete/IPC), con un epoch vecchio l'età si somma e il residuo diventa quasi sempre un numero
    a caso — basta superare i 5 minuti. Stessa soglia (300 s) di _estimate_server_offset_seconds.
    """
    global _epoch_massimo_visto
    if not epoch:
        return None
    try:
        e = float(epoch)
    except Exception:
        return None
    # LA PRIMA OSSERVAZIONE SI ACCETTA. Qui per un momento l'avevo resa muta, e il banco
    # test_scarto_server.py ha avuto ragione a protestare: con un tick davvero fresco lo scarto
    # deve essere noto SUBITO, al primo colpo - altrimenti alla prima installazione il grafico
    # resta sfasato finche' non arriva un secondo tick. A reggere il caso di sabato bastano le
    # altre due guardie (le 14 ore, e il tick che deve avanzare).
    avanzato = (_epoch_massimo_visto == 0) or (e > _epoch_massimo_visto)
    if e > _epoch_massimo_visto:
        _epoch_massimo_visto = e
    if not avanzato:
        return None
    grezzo = e - now
    if abs(round(grezzo / 1800.0) * 1800.0) > 14 * 3600:
        return None
    # La guardia respinge: (1) un residuo dalla griglia di mezz'ora troppo grande (non e' un
    # orologio di broker) e (2) un tick VECCHIO, che si riconosce dal numero troppo basso per
    # essere un fuso (vedi _SCARTO_MINIMO_PLAUSIBILE: era "eta' fino a 24 ore", e lasciava
    # passare i -9000 misurati di sabato).
    if abs(grezzo - round(grezzo / 1800.0) * 1800.0) > 300 or round(grezzo / 1800.0) * 1800.0 < _SCARTO_MINIMO_PLAUSIBILE:
        return None
    # Al quarto d'ora come in mt5_feed_server.py (fix 17/10: al minuto le candele "saltavano").
    return int(round(grezzo / 900.0)) * 900


def _scarto_da_un_simbolo_quiunque(now) -> Optional[int]:
    """Cerca un epoch fresco fra i simboli in lista (fino a 60): se anche solo UNO sta quotando
    adesso, il suo orologio serve a misurare lo scarto per TUTTI (sono tutti sullo stesso server
    broker). Ritorna None se non c'è niente di fresco — qui NON si indovina mai: a differenza di
    _estimate_server_offset_seconds (deals), che per non lanciare eccezioni ricade sul valore
    arrotondato "best effort", qui un numero indovinato sposterebbe l'ancoraggio di posizioni e
    ordini pendenti sulla candela sbagliata."""
    global _last_good_server_offset
    try:
        infos = list(mt5.symbols_get() or ())
    except Exception:
        return None
    freshest = None
    for info in infos[:60]:
        try:
            t = getattr(mt5.symbol_info_tick(info.name), "time", 0) or 0
        except Exception:
            continue
        if t and (freshest is None or t > freshest):
            freshest = t
    scarto = _scarto_fresco_da_epoch(freshest, now)
    if scarto is not None:
        _last_good_server_offset = scarto
        _last_good_server_offset_server = _nome_server_broker()
    return scarto


def _scarto_broker_da_calendario(epoch_s: float) -> int:
    """SCARTO DEL SERVER DEL BROKER dall'UTC, dal calendario (21 novembre 2026).

    Il broker (FTMO) segue l'ora dell'Europa orientale: UTC+2 in inverno, UTC+3 quando in Europa
    vige l'ora legale. Quindi lo scarto e' 3 ore dall'ultima domenica di marzo (01:00 UTC) all'ultima
    domenica di ottobre (01:00 UTC), altrimenti 2 ore. Non dipende da tick, da valori salvati o da
    stime: vale anche il sabato e la domenica, quando il mercato non trasmette tick."""
    import datetime as _dt
    _UTC = _dt.timezone.utc
    anno = _dt.datetime.fromtimestamp(epoch_s, _UTC).year
    def _ultima_domenica(mese: int) -> _dt.datetime:
        d = (_dt.datetime(anno, mese + 1, 1, tzinfo=_UTC) if mese < 12 else _dt.datetime(anno + 1, 1, 1, tzinfo=_UTC)) - _dt.timedelta(days=1)
        while d.weekday() != 6:
            d -= _dt.timedelta(days=1)
        return d.replace(hour=1, minute=0, second=0, microsecond=0)
    inizio = _ultima_domenica(3).timestamp()
    fine = _ultima_domenica(10).timestamp()
    return 10800 if inizio <= epoch_s < fine else 7200

def _server_time_offset_seconds(tick) -> int:
    """BUG RISOLTO ("apro una posizione direttamente su MT5 e la freccia/casella di apertura
    non resta ferma sulla candela giusta: continua a spostarsi verso destra man mano che
    arrivano nuove candele"): i campi 'time' restituiti da positions_get()/orders_get() sono
    nell'orologio del SERVER del broker, che per moltissimi broker MT5 NON è UTC (spesso EET,
    UTC+2 o +3, a seconda anche dell'ora legale) — ma l'app li tratta come un vero epoch UTC per
    scegliere su quale candela del grafico (sempre in UTC) disegnare la freccia di apertura. Se
    il server è avanti rispetto a UTC, quel 'time' risulta sempre "nel futuro" rispetto a
    qualunque candela già ricevuta: la ricerca della candela corrispondente si aggancia allora
    sempre all'ULTIMA candela disponibile in quel momento, e siccome il grafico ne riceve di
    nuove in continuazione, l'ancoraggio "insegue" ogni nuova candela invece di restare fermo
    sulla vera candela di apertura. Corretto qui alla radice: calcoliamo lo scarto fra l'orologio
    del server (dato da un tick REALE appena letto, non da un valore statico/presunto — copre
    quindi anche l'ora legale) e l'orologio vero di questa macchina, e lo sottraiamo da 'time'
    prima di restituirlo all'app. Arrotondato al minuto: elimina il jitter di rete/IPC senza
    intaccare la precisione richiesta (le candele sono comunque raggruppate per minuto).

    AGGIORNATO 18/10/2026: il vecchio calcolo usava QUALUNQUE tick, anche uno vecchio di ore:
    l'età del tick si sommava al fuso reale (stesso difetto misurato sul grafico: 8h20). Ora il
    passo è: (1) il tick passato, ma solo se fresco; (2) l'ultimo scarto buono già misurato in
    questo processo (_last_good_server_offset, condiviso con _estimate_server_offset_seconds);
    (3) alla PRIMA chiamata senza memoria, uno scan del Market Watch al massimo una volta al
    minuto (questa funzione gira a ogni polling di 2s dell'app); (4) se proprio non c'è niente di
    fresco, 0 (server = UTC) — più sicuro di un numero indovinato, che ancorerebbe la freccia a
    una candela inventata."""
    global _last_good_server_offset, _ultima_ricerca_scarto
    now = time.time()
    scarto = _scarto_fresco_da_epoch(getattr(tick, "time", None), now)
    if scarto is not None:
        _last_good_server_offset = scarto
        return scarto
    if _last_good_server_offset is not None:
        return _last_good_server_offset
    # Prima misura del processo e tick non fresco: cerca tra gli altri simboli, ma al massimo
    # una volta al minuto — il polling dell'app chiama questa funzione ogni 2s.
    if now - _ultima_ricerca_scarto >= 60.0:
        _ultima_ricerca_scarto = now
        scarto = _scarto_da_un_simbolo_quiunque(now)
        if scarto is not None:
            return scarto
    # Nessun tick fresco e nessuna memoria: prova il valore salvato su disco per questo server.
    ricordato = _scarto_ricordato()
    if ricordato is not None:
        _last_good_server_offset = ricordato
        return ricordato
    # Nessuna misura disponibile: 0 è più sicuro di un calendario assunto (FTMO/EET non vale per tutti i broker).
    return 0


# Ultimo scarto server/UTC misurato con un tick FRESCO (vedi _estimate_server_offset_seconds):
# tenuto in memoria per poterlo riusare quando, in quel momento, nessun simbolo sta quotando
# (mercato chiuso, weekend) e quindi nessun tick è abbastanza recente per rimisurarlo.
_last_good_server_offset = None
_last_good_server_offset_server = None
# Ultimo scan del Market Watch fatto da _server_time_offset_seconds (epoch time): serve a non
# rifare 60 chiamate IPC a ogni giro di polling (2s) quando il mercato è chiuso.
_ultima_ricerca_scarto = 0.0


def _estimate_server_offset_seconds(preferred_symbols=()):
    """BUG RISOLTO ("una posizione aperta con l'app e chiusa dal broker mentre l'app/il PC erano
    spenti non compare mai nel Journal alla riapertura"): /history_deals calcolava lo scarto
    orologio server/UTC con UN SOLO tick, quello del simbolo del PRIMO deal trovato
    (deals[0].symbol) — ma quel primo deal poteva essere un deposito/rettifica (symbol vuoto ->
    nessun tick -> scarto 0), oppure un simbolo non in Market Watch o fermo in quel momento
    (tick assente o vecchio -> scarto sbagliato). Con scarto 0 (o comunque troppo grande) un
    server EET/EEST (UTC+2/+3) faceva risultare la chiusura recente "nel futuro" rispetto ad
    adesso, e il filtro sull'intervallo la scartava in silenzio: proprio le chiusure più recenti,
    quelle che servono, sparivano. Qui si usa invece il tick PIÙ RECENTE tra i simboli dei deal e
    quelli visibili nel Market Watch (fino a 60): basta che UNO stia quotando ora per misurare lo
    scarto con precisione. Arrotondato a 30 minuti (i server broker sono sempre a ore o mezz'ore
    intere) e accettato solo se il tick è davvero fresco (residuo <= 5 min: un tick vecchio ha un
    residuo casuale); altrimenti si riusa l'ultimo scarto buono già misurato in questo processo,
    e solo in mancanza di tutto si ricade sul valore arrotondato "best effort" (mai un'eccezione)."""
    global _last_good_server_offset, _last_good_server_offset_server
    now = time.time()
    server = _nome_server_broker()
    names = []
    for sym in preferred_symbols:
        if sym and sym not in names:
            names.append(sym)
    preferred = set(names)
    try:
        for info in (mt5.symbols_get() or ()):
            if getattr(info, "visible", False) and info.name not in names:
                names.append(info.name)
            if len(names) >= 60:
                break
    except Exception:
        pass
    freshest = None
    for name in names:
        try:
            if name in preferred:
                mt5.symbol_select(name, True)  # senza selezione nel Market Watch non c'è tick
            tick = mt5.symbol_info_tick(name)
        except Exception:
            continue
        t = getattr(tick, "time", 0) if tick is not None else 0
        if t and (freshest is None or t > freshest):
            freshest = t
    if freshest is None:
        if _last_good_server_offset is not None and (_last_good_server_offset_server == server or not server):
            return _last_good_server_offset
        ricordato = _scarto_ricordato()
        return ricordato if ricordato is not None else 0
    raw = freshest - now
    rounded = int(round(raw / 1800.0)) * 1800
    if abs(raw - rounded) <= 300:
        _last_good_server_offset = rounded
        _last_good_server_offset_server = server
        _ricorda_scarto(rounded)
        return rounded
    if _last_good_server_offset is not None and (_last_good_server_offset_server == server or not server):
        return _last_good_server_offset
    ricordato = _scarto_ricordato()
    return ricordato if ricordato is not None else rounded


@app.get("/positions")
def get_positions(response: Response):
    """Posizioni REALMENTE aperte ora sul conto collegato (non simulate).

    DICHIARA DI CHE CONTO E' LA FOTOGRAFIA (11 novembre 2026). Il ponte e' uno solo per
    computer e puo' essere finito su un ALTRO conto mentre l'app (o un'altra pagina) e'
    aperta: senza questa informazione il ricevente taggava le posizioni col conto che
    credeva lui, e sul grafico comparivano due conti insieme - segnalato dal proprietario
    («mi ha scritto sia la posizione dell'account 1 che quella dell'account 2, nello stesso
    grafico»). Il login viaggia negli header, NON nel corpo: il corpo resta la lista nuda
    di sempre, quindi chi la legge ({ok,data}, e tutti gli stub dei banchi) non cambia.
    Se account_info() non risponde, gli header non si mettono: l'app ricade nel
    comportamento di prima invece di ricevere un conto inventato.
    """
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    info_conto = _foto("account_info", mt5.account_info)
    if info_conto is not None:
        response.headers["X-MT5-Login"] = str(info_conto.login)
        response.headers["X-MT5-Server"] = str(getattr(info_conto, "server", "") or "")
    positions = _foto("positions", mt5.positions_get)
    if positions is None:
        # positions_get() restituisce None per un errore INTERNO/temporaneo (l'IPC col terminale
        # ha avuto un intoppo, il terminale era momentaneamente occupato...), MAI per "il conto
        # non ha più posizioni aperte": quel caso restituisce invece una tupla VUOTA (), che qui
        # sotto diventa correttamente out=[]. Confondere i due casi restituendo comunque [] farebbe
        # credere all'app che TUTTE le posizioni reali tracciate si siano chiuse in un colpo solo
        # durante un singolo giro di polling sfortunato — causando un trade fantasma nel Trade
        # Journal (chiuso al prezzo di apertura, 0 P/L) per ognuna. Un errore vero è molto più
        # sicuro: l'app lo tratta già come "nessuna novità in questo giro, riprovo tra 2s" (vedi
        # fetchMt5Positions), senza toccare nulla.
        code, desc = mt5.last_error()
        raise HTTPException(status_code=503, detail=f"positions_get() non disponibile in questo momento (mt5.last_error={code} {desc}) — nessuna posizione toccata, riprovare")
    out = []
    for p in positions:
        # Bid/ask ATTUALI del simbolo (non quelli dell'apertura): servono all'app per calcolare
        # lo spread REALE in questo momento (es. per il tasto Breakeven, che deve tenerne conto
        # per garantire davvero P/L=0 alla chiusura, non lo spread di quando la posizione fu
        # aperta). Se il tick non è disponibile per qualche motivo, restituiamo None: l'app
        # allora tratta lo spread come sconosciuto/zero invece di inventare un numero.
        tick = mt5.symbol_info_tick(p.symbol)
        # Vedi _server_time_offset_seconds(): p.time è nell'orario SERVER del broker (spesso
        # non UTC), va corretto prima di restituirlo perché l'app lo tratta come epoch UTC vero
        # per ancorare la freccia/casella di apertura alla candela giusta.
        out.append({
            "ticket": p.ticket,
            "symbol": p.symbol,
            "side": "BUY" if p.type == mt5.POSITION_TYPE_BUY else "SELL",
            "volume": p.volume,
            "price_open": p.price_open,
            "sl": p.sl if p.sl else None,
            "tp": p.tp if p.tp else None,
            "price_current": p.price_current,
            "bid": tick.bid if tick is not None else None,
            "ask": tick.ask if tick is not None else None,
            "profit": p.profit,
            "swap": p.swap,
            # Scarto robusto (mezz'ora, tick freschi): prima si arrotondava al minuto sull'ultimo
            # tick del simbolo, e con un tick vecchio di 40 secondi l'apertura slittava di un minuto.
            "time": min(_tempo_posizione(p) - _offset_server_cache([p.symbol]), time.time()),
            # Per il PAREGGIO ESATTO (profitto netto 0,00 alla chiusura): commissione del deal di
            # ingresso, valore in valuta del conto di un movimento di 1,0 del prezzo per questo
            # volume, e cifre/passo del simbolo per arrotondare lo stop dalla parte giusta.
            "commission": _commissione_ingresso(p.ticket),
            "valore_punto": _valore_punto(p.symbol, p.type, p.volume, p.price_open),
            # Il margine impegnato da QUESTA posizione. Senza, l'app lo mostrava a zero per tutte
            # le posizioni reali (segnalato: «il margine utilizzato mi da' sempre 0»).
            "margine": _margine_posizione(p.symbol, p.type, p.volume, p.price_open),
            "digits": _cifre_simbolo(p.symbol)[0],
            "point": _cifre_simbolo(p.symbol)[1],
        })
    return out


@app.get("/quote")
def get_quote(symbol: str):
    """Bid/ask corrente di QUALSIASI simbolo, sola lettura, anche senza posizioni aperte su di
    esso. SEGNALATO dal proprietario (2 dicembre 2026): la riprezzatura in sola lettura
    (esecutore_demo_live.py) leggeva bid/ask SOLO da GET /positions (simbolo per simbolo,
    solo quelli con una posizione aperta), quindi un asset senza posizioni risultava sempre
    "nessun tick MT5" anche a mercato aperto e con il feed /history perfettamente vivo per
    quello stesso simbolo — non era il mercato chiuso, era la fonte sbagliata."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    info = _ensure_symbol(symbol)
    tick = mt5.symbol_info_tick(symbol)
    if tick is None or not (tick.ask >= tick.bid > 0):
        raise HTTPException(status_code=503, detail=f"Impossibile leggere la quotazione di {symbol}: {mt5.last_error()}")
    return {
        "symbol": symbol,
        "bid": tick.bid,
        "ask": tick.ask,
        "spread": tick.ask - tick.bid,
        "time": min(tick.time - _offset_server_cache([symbol]), time.time()),
        "digits": info.digits,
    }


_commissioni_cache = {}


def _commissione_ingresso(ticket):
    """Commissione (negativa = costo) dei deal di INGRESSO della posizione. Non cambia piu' dopo
    l'apertura: si legge una volta e si ricorda."""
    if ticket in _commissioni_cache:
        return _commissioni_cache[ticket]
    tot = None
    try:
        deals = mt5.history_deals_get(position=ticket)
        if deals:
            entry_in = getattr(mt5, "DEAL_ENTRY_IN", 0)
            tot = round(sum(float(getattr(d, "commission", 0) or 0) + float(getattr(d, "fee", 0) or 0)
                            for d in deals if d.entry == entry_in), 2)
            _commissioni_cache[ticket] = tot
    except Exception:
        tot = None
    return tot


_valore_punto_cache = {}


_margine_cache = {}


def _margine_posizione(symbol, tipo, volume, prezzo):
    """Il margine che il conto ha impegnato per QUESTA posizione.

    SEGNALATO dal proprietario: «il margine utilizzato mi da' sempre 0, bisogna fargli calcolare
    effettivamente quanto margine e' stato utilizzato da quella singola posizione».
    Il motivo era che nessuno lo chiedeva: le posizioni adottate dal conto MT5 nascevano con
    marginUsed:0 nell'app, con tanto di commento che diceva «il margine vero e' quello del conto
    MT5» - vero, ma non veniva mai letto.

    Lo CALCOLA MT5 (order_calc_margin), non noi: e' il numero del broker, che tiene conto della
    percentuale di margine del simbolo, della leva del conto e del cambio valuta. Una formula
    nostra (valore/leva) darebbe un numero plausibile e diverso da quello vero, che e' il modo
    peggiore di sbagliare - sembra giusto.

    None quando non si sa: l'app mostra «-» invece di inventare uno zero.
    Ricalcolato al massimo ogni 60 secondi per simbolo/lato/volume, come il valore del punto: il
    margine di una posizione aperta non cambia, cambia solo col cambio valuta."""
    chiave = (symbol, tipo, round(float(volume or 0), 4))
    ora = time.time()
    c = _margine_cache.get(chiave)
    if c and ora - c[1] < 60:
        return c[0]
    val = None
    try:
        ordine = mt5.ORDER_TYPE_BUY if tipo == mt5.POSITION_TYPE_BUY else mt5.ORDER_TYPE_SELL
        m = mt5.order_calc_margin(ordine, symbol, float(volume), float(prezzo))
        if m is not None:
            val = float(m)
    except Exception:
        val = None
    _margine_cache[chiave] = (val, ora)
    return val


def _valore_punto(symbol, tipo, volume, prezzo):
    """Profitto nella valuta del conto per un movimento di 1,0 del prezzo, calcolato da MT5
    (order_calc_profit: tiene conto di contract size e cambio valuta). Ricalcolato al massimo ogni
    60 secondi per simbolo/volume/lato: il cambio EUR/USD si muove, ma non ogni due secondi."""
    chiave = (symbol, tipo, round(float(volume or 0), 4))
    ora = time.time()
    c = _valore_punto_cache.get(chiave)
    if c and ora - c[1] < 60:
        return c[0]
    val = None
    try:
        ordine = mt5.ORDER_TYPE_BUY if tipo == mt5.POSITION_TYPE_BUY else mt5.ORDER_TYPE_SELL
        a, b = float(prezzo), float(prezzo) + 1.0
        if ordine == mt5.ORDER_TYPE_SELL:
            a, b = b, a
        r = mt5.order_calc_profit(ordine, symbol, float(volume), a, b)
        val = abs(float(r)) if r is not None else None
    except Exception:
        val = None
    _valore_punto_cache[chiave] = (val, ora)
    return val


def _cifre_simbolo(symbol):
    try:
        info = mt5.symbol_info(symbol)
        if info is not None:
            return int(info.digits), float(info.point)
    except Exception:
        pass
    return None, None


def _tempo_posizione(p) -> float:
    msc = getattr(p, "time_msc", 0) or 0
    return msc / 1000.0 if msc else float(p.time)


@app.get("/deal_reason")
def deal_reason(ticket: int):
    """Motivo REALE per cui la posizione col ticket indicato si è chiusa: SL, TP, STOP OUT
    (margin call del broker), MANUAL (chiusura da terminale/mobile/web, incluso il bottone
    "Chiudi" di questa stessa app — che passa dal terminale allo stesso modo) o EA. Letto dallo
    storico deal del broker (history_deals_get), MAI indovinato dal prezzo — usato dall'app per
    etichettare correttamente il Trade Journal quando una posizione reale si chiude senza che sia
    stata l'app a chiuderla (SL/TP reale colpito, Stop Out, o chiusura fatta a mano in MT5)."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    deals = mt5.history_deals_get(position=ticket)
    if not deals:
        return {"reason": None, "price": None}
    # L'ultimo deal in ordine cronologico per questa posizione DOVREBBE essere quello di CHIUSURA
    # (si chiama questo endpoint solo dopo aver visto la posizione sparire da /positions). Ma se
    # quella "sparizione" era un falso allarme (vedi il commento su positions_get()==None sopra),
    # nello storico di questo ticket esiste ancora SOLO il deal di APERTURA (entry=DEAL_ENTRY_IN):
    # la posizione, in realtà, non si è mai chiusa. Senza questo controllo si restituiva comunque
    # il suo motivo/prezzo come se fosse la chiusura — e siccome un ordine aperto via QUESTA
    # stessa API viene sempre classificato da MT5 con reason=EXPERT (aperto o chiuso che sia),
    # il Journal si ritrovava un trade fantasma "chiuso" ESATTAMENTE al prezzo di apertura
    # (0 pip, 0 P/L) con motivo "EA". segnaliamo questo caso a parte (stillOpen) invece di
    # fingere che sia una chiusura vera.
    last = deals[-1]
    entry_out_values = {v for v in (getattr(mt5, "DEAL_ENTRY_OUT", None), getattr(mt5, "DEAL_ENTRY_OUT_BY", None)) if v is not None}
    if entry_out_values and last.entry not in entry_out_values:
        return {"reason": None, "price": None, "stillOpen": True}
    label = ponte_etichetta_chiusura(ticket, DEAL_REASON_LABELS.get(last.reason, "MT5"))
    # RICHIESTO ESPLICITAMENTE ("sincronizziamo perfettamente aperture e chiusure, non possono
    # esserci errori di visualizzazione"): oltre a motivo e prezzo, i dati VERI del deal. Prima
    # l'app usava come orario di chiusura la candela a schermo quando se ne accorgeva, e ricalcolava
    # il profitto da sola (in dollari, scritto come euro). Ora: orario al millisecondo del deal di
    # uscita e di quello di ingresso (corretti in UTC come /history_deals), profitto NETTO nella
    # valuta del conto (profitto + commissioni + swap + fee di tutti i deal della posizione) e il
    # saldo del conto adesso.
    offset = _offset_server_cache([last.symbol] if getattr(last, "symbol", "") else [])
    now_utc = time.time()
    entry_in_values = {v for v in (getattr(mt5, "DEAL_ENTRY_IN", None),) if v is not None}
    apertura = next((d for d in deals if d.entry in entry_in_values), None) if entry_in_values else deals[0]
    netto = 0.0
    for d in deals:
        netto += float(getattr(d, "profit", 0) or 0) + float(getattr(d, "commission", 0) or 0) \
            + float(getattr(d, "swap", 0) or 0) + float(getattr(d, "fee", 0) or 0)
    saldo = None
    try:
        info = mt5.account_info()
        saldo = float(info.balance) if info is not None else None
    except Exception:
        saldo = None
    return {
        "reason": label,
        "price": last.price,
        "time": min(_tempo_deal(last) - offset, now_utc),
        "time_open": (min(_tempo_deal(apertura) - offset, now_utc) if apertura is not None else None),
        "price_open": (apertura.price if apertura is not None else None),
        "volume": (apertura.volume if apertura is not None else None),
        "profit_net": round(netto, 2),
        "balance": saldo,
    }


def _tempo_deal(d) -> float:
    """Orario del deal in secondi, al millisecondo quando MT5 lo fornisce (time_msc)."""
    msc = getattr(d, "time_msc", 0) or 0
    return msc / 1000.0 if msc else float(d.time)


_offset_misurato_il = 0.0



def _nome_server_broker():
    """Il nome del server come lo dichiara MT5 (es. "FTMO-Demo"), stringa vuota se non si sa."""
    try:
        info = mt5.account_info()
        return str(getattr(info, "server", "") or "")
    except Exception:
        return ""


# =====================================================================================
# LO SCARTO ORARIO DEL BROKER SI RICORDA SU DISCO (14 novembre 2026)
# =====================================================================================
# SEGNALATO dal proprietario, con lo screenshot del grafico: «abbiamo ancora il problema del
# tempo che non si ferma alla chiusura dell'asset, mi mostra 00:48 invece l'asset ha chiuso alle
# 22:00».
#
# MISURATO sul suo PC, di sabato a mercato chiuso: le candele di XAU/USD arrivavano fino alle
# 00:45 locali e NON erano inventate - avevano volume vero (1.056, 626, 739 tick). Erano candele
# giuste, mostrate due ore avanti. Nei log dello stesso giorno, a mercato aperto:
#
#     scarto server/UTC 7200s   12 volte     <- il vero scarto di FTMO (UTC+2, ora solare)
#     scarto server/UTC    0s    2 volte     <- solo DOPO il riavvio di quella notte
#
# LA CAUSA: lo scarto si misura da un tick FRESCO, e a mercato chiuso non c'e' niente di fresco
# da misurare - giustamente, perche' l'eta' di un tick vecchio verrebbe scambiata per il fuso
# orario del broker (difetto del 18 ottobre: 8h20 di eta' spostavano ogni candela di 8h20). La
# riserva c'era gia', ma viveva in una variabile di questo processo: riaprendo l'applicazione nel
# fine settimana si ripartiva da zero, e "zero" vuol dire mostrare l'orologio del server come se
# fosse UTC. Due ore di errore, per tutto il tempo che il mercato resta chiuso.
#
# Adesso l'ultima misura buona si scrive accanto agli altri dati, sotto il NOME DEL SERVER del
# broker: due conti su server diversi non si passano un fuso sbagliato, e cambiando broker non ci
# si porta dietro quello di prima. Il file e' lo stesso per il ponte e per il servizio dati: chi
# dei due misura per primo lo dice all'altro.
#
# ATTENZIONE a non usarlo per aggirare la guardia: un valore ricordato vale SOLO quando non c'e'
# niente di fresco. Appena arriva un tick vero vince lui - compreso il giorno in cui il broker
# passa all'ora legale, che e' proprio il caso in cui il ricordo sarebbe vecchio di un'ora.
_CARTELLA_SCARTO = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"),
                                "ForexBacktestLAB")
_FILE_SCARTO = os.path.join(_CARTELLA_SCARTO, "scarto_server.json")


def _scarto_ricordato():
    """L'ultima misura buona per QUESTO server del broker, se c'e'. None quando non si sa di
    quale server si tratta: un fuso attribuito al broker sbagliato e' peggio di nessun fuso."""
    try:
        server = _nome_server_broker()
        if not server:
            return None
        with open(_FILE_SCARTO, encoding="utf-8") as f:
            dati = json.load(f)
        voce = (dati or {}).get(server)
        if not isinstance(voce, dict):
            return None
        scarto = int(voce.get("scarto"))
        # Il fuso di un server sta fra -12 e +14 ore: fuori di li' il file e' rovinato.
        if abs(scarto) > 14 * 3600:
            return None
        # E non puo' stare a ovest di UTC-1: un valore cosi' e' l'eta' di un tick vecchio scritta
        # su disco da una versione precedente (i -9000 misurati). Si butta, e vale il calendario.
        if scarto < _SCARTO_MINIMO_PLAUSIBILE:
            return None
        return scarto
    except Exception:
        return None


def _ricorda_scarto(scarto):
    """Scrive la misura buona, ma solo se e' cambiata o se e' passato un giorno: non deve
    diventare una scrittura su disco a ogni candela richiesta."""
    try:
        server = _nome_server_broker()
        if not server or scarto is None:
            return
        if int(scarto) < _SCARTO_MINIMO_PLAUSIBILE:
            return          # mai scrivere su disco un numero che non e' un fuso
        try:
            with open(_FILE_SCARTO, encoding="utf-8") as f:
                dati = json.load(f) or {}
        except Exception:
            dati = {}
        if not isinstance(dati, dict):
            dati = {}
        voce = dati.get(server) if isinstance(dati.get(server), dict) else {}
        if voce.get("scarto") == int(scarto) and (time.time() - float(voce.get("quando") or 0)) < 86400:
            return
        dati[server] = {"scarto": int(scarto), "quando": time.time()}
        os.makedirs(_CARTELLA_SCARTO, exist_ok=True)
        tmp = _FILE_SCARTO + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dati, f)
        os.replace(tmp, _FILE_SCARTO)      # mai un file mezzo scritto
    except Exception:
        pass


def _offset_server_cache(preferred_symbols=()):
    """Scarto orologio server/UTC con la misura robusta di _estimate_server_offset_seconds
    (arrotondata alla mezz'ora, solo da tick freschi), ripetuta al massimo ogni 10 minuti: /positions
    la chiede ogni 2 secondi e rileggere 60 tick a ogni giro sarebbe uno spreco."""
    global _offset_misurato_il, _last_good_server_offset, _last_good_server_offset_server
    server = _nome_server_broker()
    if _last_good_server_offset is not None and (_last_good_server_offset_server == server or not server) and time.time() - _offset_misurato_il < 600:
        return _last_good_server_offset
    valore = _estimate_server_offset_seconds(preferred_symbols)
    _offset_misurato_il = time.time()
    if isinstance(valore, (int, float)) and math.isfinite(float(valore)):
        _ricorda_scarto(int(valore))
        _last_good_server_offset = int(valore)
        _last_good_server_offset_server = server
        return int(valore)
    ricordato = _scarto_ricordato()
    if ricordato is not None:
        _last_good_server_offset = ricordato
        _last_good_server_offset_server = server
        return ricordato
    return 0


@app.get("/history_deals")
def get_history_deals(from_ts: int, to_ts: int):
    """RICHIESTO ESPLICITAMENTE (segnalato: una posizione aperta all'1 di notte e chiusa alle 9,
    interamente mentre l'app era spenta, non è mai comparsa né sul grafico né nel Journal):
    /deal_reason serve solo per un ticket GIÀ noto all'app (dopo averlo visto sparire da
    /positions) — qui invece scandiamo lo storico deal per un INTERVALLO di tempo, per scoprire
    posizioni che l'app non ha MAI visto perché sono nate E morte interamente ad app spenta.
    Usato da fetchMt5HistoryDeals() lato app ad ogni riconnessione, con from_ts = l'ultima volta
    che risulta essere stata online.

    Raggruppa i deal per posizione (position_id) e restituisce SOLO le posizioni già CHIUSE
    all'interno dell'intervallo (un deal di apertura + uno di chiusura) — quelle ancora aperte le
    vede già /positions/l'adozione automatica, non vanno ripetute qui. Copre il caso comune (un
    ingresso pieno + un'uscita piena): chiusure parziali multiple o reversal in modalità netting
    (DEAL_ENTRY_INOUT) sono un caso più raro e restano fuori da questa prima versione, non
    inventiamo un comportamento per un caso che non abbiamo potuto verificare su un terminale
    reale.

    TP/SL: i deal MT5 NON li contengono (vivono sugli ORDINI, non sui deal) — letti qui da
    history_orders_get() della stessa posizione, prendendo l'ultimo valore impostato prima della
    chiusura. RICHIESTO ESPLICITAMENTE: se non risultano MAI impostati, restano None — mai
    stimati o indovinati, l'app non disegna alcuna casella in quel caso."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    # Margine ampio (±2 giorni) sull'intervallo passato a history_deals_get(): non c'è modo di
    # verificare qui, senza un terminale reale sottomano, se il pacchetto MetaTrader5 interpreta
    # date_from/date_to nell'orario SERVER del broker o in quello di questa macchina — uno scarto
    # sbagliato in un verso o nell'altro rischierebbe di perdere deal vicini al bordo. Il filtro
    # PRECISO sull'intervallo davvero richiesto avviene più sotto, DOPO aver corretto i timestamp
    # restituiti nel vero orario UTC (stessa identica correzione di /positions, vedi
    # _server_time_offset_seconds): un margine più ampio qui restituisce solo qualche deal extra
    # scartato subito dopo, mai la perdita di un deal vero.
    pad = 2 * 24 * 3600
    date_from = datetime.datetime.utcfromtimestamp(from_ts - pad)
    date_to = datetime.datetime.utcfromtimestamp(to_ts + pad)
    deals = mt5.history_deals_get(date_from, date_to)
    if deals is None:
        code, desc = mt5.last_error()
        raise HTTPException(status_code=503, detail=f"history_deals_get() non disponibile in questo momento (mt5.last_error={code} {desc}) — riprovare")
    if not deals:
        return []
    # Scarto orologio server/UTC calcolato UNA SOLA VOLTA — stesso identico scarto per TUTTI i
    # deal restituiti, perché è l'orologio del server del broker nel suo complesso, non qualcosa
    # che cambia da simbolo a simbolo. BUG RISOLTO: prima si usava il tick del simbolo del PRIMO
    # deal (deals[0]), che poteva essere un deposito (symbol vuoto -> scarto 0) o un simbolo fermo:
    # le chiusure recenti risultavano "nel futuro" e venivano scartate dal filtro qui sotto. Ora
    # si sceglie il tick più fresco fra tutti i simboli disponibili: vedi
    # _estimate_server_offset_seconds().
    offset = _estimate_server_offset_seconds(sorted({d.symbol for d in deals if getattr(d, "symbol", "")}))
    now_utc = int(time.time())

    entry_in_values = {v for v in (getattr(mt5, "DEAL_ENTRY_IN", None),) if v is not None}
    entry_out_values = {v for v in (getattr(mt5, "DEAL_ENTRY_OUT", None), getattr(mt5, "DEAL_ENTRY_OUT_BY", None)) if v is not None}
    # Solo i deal che rappresentano un vero ingresso/uscita di mercato (BUY/SELL): depositi,
    # prelievi, rettifiche contabili (DEAL_TYPE_BALANCE/CREDIT/CHARGE/CORRECTION/BONUS/
    # COMMISSION...) non sono posizioni di trading e vanno ignorati qui.
    trade_type_values = {v for v in (getattr(mt5, "DEAL_TYPE_BUY", None), getattr(mt5, "DEAL_TYPE_SELL", None)) if v is not None}

    by_position = {}
    for d in deals:
        if trade_type_values and d.type not in trade_type_values:
            continue
        by_position.setdefault(d.position_id, []).append(d)

    out = []
    for position_id, ds in by_position.items():
        ds.sort(key=lambda d: d.time)
        opens = [d for d in ds if d.entry in entry_in_values] if entry_in_values else [ds[0]]
        closes = [d for d in ds if d.entry in entry_out_values] if entry_out_values else []
        if closes and not opens:
            # Posizione tenuta aperta più a lungo del margine di ricerca: il deal di CHIUSURA è
            # nell'intervallo ma quello di APERTURA è più vecchio e non è stato restituito.
            # Prima veniva scartata in silenzio (nessuna apertura -> "dati incompleti"): la si
            # ricostruisce ora chiedendo a MT5 TUTTI i deal di quella posizione per numero.
            try:
                full = mt5.history_deals_get(position=position_id)
            except Exception:
                full = None
            if full:
                ds = sorted(
                    [d for d in full if not trade_type_values or d.type in trade_type_values],
                    key=lambda d: d.time,
                )
                opens = [d for d in ds if d.entry in entry_in_values] if entry_in_values else [ds[0]]
                closes = [d for d in ds if d.entry in entry_out_values] if entry_out_values else []
        if not opens or not closes:
            # Nessun deal di chiusura in questo intervallo: posizione ancora aperta (la vede già
            # /positions) oppure dati incompleti ai bordi dell'intervallo — mai inventata qui.
            continue
        open_deal = opens[0]
        close_deal = closes[-1]  # l'ultima uscita in ordine di tempo (copre anche più chiusure parziali)
        # Mai nel futuro: una chiusura/apertura già avvenuta non può essere dopo "adesso". Se lo
        # scarto orologio fosse ancora sbagliato per eccesso, meglio un orario un po' impreciso
        # che una posizione scartata (l'app deduplica comunque per ticket).
        open_time_utc = min(open_deal.time - offset, now_utc)
        close_time_utc = min(close_deal.time - offset, now_utc)
        # Filtro sull'intervallo richiesto (from_ts), sui timestamp ORA corretti in UTC — scarta i
        # deal extra inclusi solo per il margine di ±2 giorni sopra. TOLLERANTE (6 ore di respiro)
        # e SENZA limite superiore: prima il filtro stretto [from_ts, to_ts] scartava in silenzio
        # una chiusura vera appena lo scarto orologio risultava sbagliato; tenere un deal in più è
        # innocuo (l'app scarta i ticket già noti), perderne uno no.
        if close_time_utc < from_ts - 6 * 3600:
            continue
        sl = None
        tp = None
        orders = mt5.history_orders_get(position=position_id)
        if orders:
            for o in sorted(orders, key=lambda o: getattr(o, "time_setup", 0)):
                if getattr(o, "sl", 0):
                    sl = o.sl
                if getattr(o, "tp", 0):
                    tp = o.tp
        reason_pos = ponte_etichetta_chiusura(position_id, DEAL_REASON_LABELS.get(close_deal.reason, "MT5"))
        out.append({
            "positionId": position_id,
            "symbol": open_deal.symbol,
            "side": "BUY" if open_deal.type == getattr(mt5, "DEAL_TYPE_BUY", -1) else "SELL",
            "volume": open_deal.volume,
            "priceOpen": open_deal.price,
            "priceClose": close_deal.price,
            "timeOpen": open_time_utc,
            "timeClose": close_time_utc,
            "sl": sl,
            "tp": tp,
            "profit": sum(d.profit for d in ds),
            "swap": sum(d.swap for d in ds),
            "commission": sum(d.commission for d in ds),
            "reason": reason_pos,
        })
    print(f"[history_deals] finestra {from_ts}..{to_ts}: {len(deals)} deal letti, "
          f"{len(by_position)} posizioni, {len(out)} chiuse restituite (scarto server/UTC {offset}s)")
    return out


@app.get("/account_history")
def get_account_history():
    """RICHIESTO ESPLICITAMENTE: statistiche del conto (P/L, numero trade, win/loss rate, pip,
    ultimo trade chiuso, profitto totale %) calcolate sui dati VERI del conto MT5 collegato,
    non sui trade simulati dell'app. Restituisce TUTTE le posizioni chiuse dello storico del conto
    (dal 2000 a oggi) raggruppando i deal per posizione, più il totale di depositi/prelievi
    (serve per il "profitto totale %" rispetto al capitale versato davvero).

    Più leggero di /history_deals: nessuna chiamata a history_orders_get() per posizione (SL/TP
    non servono per le statistiche). Una posizione è "chiusa" se ha almeno un deal di uscita e non
    risulta più aperta in positions_get() — una chiusura parziale di una posizione ancora aperta
    non viene contata finché non si chiude del tutto (come fa la cronologia di MT5)."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    date_from = datetime.datetime(2000, 1, 1)
    date_to = datetime.datetime.utcfromtimestamp(int(time.time()) + 2 * 24 * 3600)
    deals = mt5.history_deals_get(date_from, date_to)
    if deals is None:
        code, desc = mt5.last_error()
        raise HTTPException(status_code=503, detail=f"history_deals_get() non disponibile in questo momento (mt5.last_error={code} {desc}) — riprovare")
    deals = list(deals or [])
    balance_type = getattr(mt5, "DEAL_TYPE_BALANCE", None)
    trade_types = {v for v in (getattr(mt5, "DEAL_TYPE_BUY", None), getattr(mt5, "DEAL_TYPE_SELL", None)) if v is not None}
    entry_in = {v for v in (getattr(mt5, "DEAL_ENTRY_IN", None),) if v is not None}
    entry_out = {v for v in (getattr(mt5, "DEAL_ENTRY_OUT", None), getattr(mt5, "DEAL_ENTRY_OUT_BY", None), getattr(mt5, "DEAL_ENTRY_INOUT", None)) if v is not None}

    deposits = 0.0
    withdrawals = 0.0
    by_position = {}
    for d in deals:
        if balance_type is not None and d.type == balance_type:
            if d.profit >= 0:
                deposits += d.profit
            else:
                withdrawals += -d.profit
            continue
        if trade_types and d.type not in trade_types:
            continue
        by_position.setdefault(d.position_id, []).append(d)

    still_open = set()
    try:
        for p in (mt5.positions_get() or []):
            still_open.add(p.ticket)
    except Exception:
        pass

    offset = _estimate_server_offset_seconds(sorted({d.symbol for d in deals if getattr(d, "symbol", "")}))
    now_utc = int(time.time())
    closed = []
    for position_id, ds in by_position.items():
        if position_id in still_open:
            continue
        ds.sort(key=lambda d: d.time)
        opens = [d for d in ds if d.entry in entry_in] if entry_in else ds[:1]
        closes = [d for d in ds if d.entry in entry_out]
        if not opens or not closes:
            continue
        open_deal = opens[0]
        close_deal = closes[-1]
        closed.append({
            "positionId": position_id,
            "symbol": open_deal.symbol,
            "side": "BUY" if open_deal.type == getattr(mt5, "DEAL_TYPE_BUY", -1) else "SELL",
            "volume": open_deal.volume,
            "priceOpen": open_deal.price,
            "priceClose": close_deal.price,
            "timeOpen": min(open_deal.time - offset, now_utc),
            "timeClose": min(close_deal.time - offset, now_utc),
            "profit": sum(d.profit for d in ds),
            "swap": sum(d.swap for d in ds),
            "commission": sum(d.commission for d in ds),
            "fee": sum(getattr(d, "fee", 0) or 0 for d in ds),
        })
    closed.sort(key=lambda c: c["timeClose"])
    print(f"[account_history] {len(deals)} deal letti, {len(closed)} posizioni chiuse, depositi {deposits:.2f}, prelievi {withdrawals:.2f}")
    return {"closed": closed, "deposits": deposits, "withdrawals": withdrawals}


@app.post("/order/market")
def order_market(body: OrderRequest):
    """Apre un ordine VERO a mercato sul conto collegato."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    _ensure_apritore_autorizzato(body.comment, "/order/market")
    _ensure_limiti_challenge_ok("/order/market")
    side = body.side.upper()
    if side not in ("BUY", "SELL"):
        raise HTTPException(status_code=400, detail="side deve essere 'BUY' o 'SELL'.")
    if not (body.volume > 0):
        raise HTTPException(status_code=400, detail="Volume non valido.")

    info = _ensure_symbol(body.symbol)
    tick = mt5.symbol_info_tick(body.symbol)
    if tick is None:
        raise HTTPException(status_code=500, detail=f"Impossibile leggere la quotazione di {body.symbol}: {mt5.last_error()}")

    order_type = mt5.ORDER_TYPE_BUY if side == "BUY" else mt5.ORDER_TYPE_SELL
    price = tick.ask if side == "BUY" else tick.bid
    volume = _round_volume(info, body.volume)

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": body.symbol,
        "volume": volume,
        "type": order_type,
        "price": price,
        "deviation": 20,
        "magic": 20260910,
        "comment": (body.comment or "ForexBacktestLAB")[:31],
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": _pick_filling_mode(info),
    }
    if body.sl:
        request["sl"] = body.sl
    if body.tp:
        request["tp"] = body.tp

    with _mt5_order_lock:
     result = _send_trying_fillings(request)
    ponte_registra_ordine(ticket_da_risultato_ordine(result), "apertura", body.comment,
                          deal=getattr(result, "deal", None), order=getattr(result, "order", None))
    return {"ticket": result.order, "deal": result.deal, "price": result.price, "volume": result.volume}


@app.post("/order/market/batch")
def order_market_batch(body: dict):
    """Apre N ordini a mercato in sequenza (thread-safe) in una sola chiamata HTTP.

    Body: {symbol, side, volume, sl?, tps: [tp1, tp2, ...], comment?}
    Restituisce: {tickets: [ticket1, ...], aperti: N, rifiutato: bool}
    Si ferma al primo rifiuto (come faceva il ciclo nell'app): le posizioni gia'
    aperte restano aperte, le successive non vengono tentate.
    """
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    _ensure_apritore_autorizzato(body.get("comment"), "/order/market/batch")
    _ensure_limiti_challenge_ok("/order/market/batch")
    symbol = body.get("symbol")
    side = str(body.get("side", "")).upper()
    if side not in ("BUY", "SELL"):
        raise HTTPException(status_code=400, detail="side deve essere 'BUY' o 'SELL'.")
    volume = body.get("volume")
    if not (isinstance(volume, (int, float)) and volume > 0):
        raise HTTPException(status_code=400, detail="Volume non valido.")
    tps = body.get("tps") or [None]
    if not isinstance(tps, list) or not tps:
        tps = [None]
    sl = body.get("sl")
    comment = (body.get("comment") or "ForexBacktestLAB")[:31]

    info = _ensure_symbol(symbol)
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise HTTPException(status_code=500, detail=f"Impossibile leggere la quotazione di {symbol}: {mt5.last_error()}")

    order_type = mt5.ORDER_TYPE_BUY if side == "BUY" else mt5.ORDER_TYPE_SELL
    price = tick.ask if side == "BUY" else tick.bid
    volume = _round_volume(info, volume)

    tickets = []
    aperti = 0
    rifiutato = False
    for tp in tps:
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "price": price,
            "deviation": 20,
            "magic": 20260910,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": _pick_filling_mode(info),
        }
        if sl:
            request["sl"] = sl
        if tp:
            request["tp"] = tp

        try:
            result = _send_trying_fillings(request)
        except HTTPException:
            rifiutato = True
            break
        except Exception as e:
            rifiutato = True
            break

        if result is None:
            rifiutato = True
            break
        ponte_registra_ordine(ticket_da_risultato_ordine(result), "apertura", comment,
                              deal=getattr(result, "deal", None), order=getattr(result, "order", None))
        tickets.append(result.order)
        aperti += 1

    return {"tickets": tickets, "aperti": aperti, "rifiutato": rifiutato, "price": price}



@app.post("/order/close")
def order_close(body: CloseRequest):
    """Chiude DAVVERO (in tutto o in parte) la posizione col ticket indicato."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    pos_list = mt5.positions_get(ticket=body.ticket)
    if not pos_list:
        raise HTTPException(status_code=404, detail=f"Posizione {body.ticket} non trovata (forse è già chiusa).")
    pos = pos_list[0]
    info = _ensure_symbol(pos.symbol)
    tick = mt5.symbol_info_tick(pos.symbol)
    if tick is None:
        raise HTTPException(status_code=500, detail=f"Impossibile leggere la quotazione di {pos.symbol}: {mt5.last_error()}")

    is_buy = pos.type == mt5.POSITION_TYPE_BUY
    close_type = mt5.ORDER_TYPE_SELL if is_buy else mt5.ORDER_TYPE_BUY
    price = tick.bid if is_buy else tick.ask

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": pos.symbol,
        "volume": pos.volume,
        "type": close_type,
        "position": pos.ticket,
        "price": price,
        "deviation": 20,
        "magic": 20260910,
        "comment": "ForexBacktestLAB close",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": _pick_filling_mode(info),
    }
    result = _send_trying_fillings(request)
    ponte_registra_ordine(body.ticket, "chiusura", body.motivo)
    # IL PARZIALE SI DICHIARA (12 novembre 2026): volume richiesto ed eseguito servono all'app
    # per dire «chiusa a meta'» invece di «chiusa» o, peggio, «rifiutata».
    parziale = (result.retcode == 10010)
    return {
        "ticket": result.order,
        "deal": result.deal,
        "price": result.price,
        "retcode": result.retcode,
        "parziale": parziale,
        "volume_richiesto": pos.volume,
        "volume_eseguito": getattr(result, "volume", None),
        "avviso": (RETCODE_MESSAGES.get(10010) if parziale else None),
    }


@app.post("/order/close/batch")
def order_close_batch(body: dict):
    """Chiude N posizioni in una sola chiamata HTTP (RICHIESTO dal proprietario, 1 dicembre
    2026 notte: quando ci sono piu' posizioni sullo stesso asset - es. piu' SELL su XAUUSD -
    e la struttura cambia prima del target, chiuderle con un'operazione a blocco invece che
    una per una).

    DIVERSO da /order/market/batch: li' un rifiuto ferma i tentativi successivi (le tp
    successive dipendono logicamente dalla prima). Qui ogni ticket e' una posizione GIA'
    aperta e indipendente dalle altre: un rifiuto su un ticket non deve impedire di chiudere
    gli altri, altrimenti una sola posizione bloccata (es. gia' chiusa nel frattempo)
    lascerebbe aperte tutte le altre che si volevano chiudere insieme.

    Body: {"tickets": [int, ...], "motivo": str?}
    Restituisce: {"risultati": [{"ticket","ok","retcode"?,"deal"?,"volume_eseguito"?,
                  "parziale"?,"errore"?}, ...], "chiusi": N, "falliti": N}
    """
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    tickets = body.get("tickets")
    if not isinstance(tickets, list) or not tickets:
        raise HTTPException(status_code=400, detail="tickets deve essere un elenco non vuoto di interi.")
    motivo = body.get("motivo")
    risultati = []
    for ticket in tickets:
        try:
            pos_list = mt5.positions_get(ticket=ticket)
            if not pos_list:
                risultati.append({"ticket": ticket, "ok": False,
                                  "errore": f"Posizione {ticket} non trovata (forse e' gia' chiusa)."})
                continue
            pos = pos_list[0]
            info = _ensure_symbol(pos.symbol)
            tick = mt5.symbol_info_tick(pos.symbol)
            if tick is None:
                risultati.append({"ticket": ticket, "ok": False,
                                  "errore": f"Impossibile leggere la quotazione di {pos.symbol}: {mt5.last_error()}"})
                continue
            is_buy = pos.type == mt5.POSITION_TYPE_BUY
            close_type = mt5.ORDER_TYPE_SELL if is_buy else mt5.ORDER_TYPE_BUY
            price = tick.bid if is_buy else tick.ask
            request = {
                "action": mt5.TRADE_ACTION_DEAL, "symbol": pos.symbol, "volume": pos.volume,
                "type": close_type, "position": pos.ticket, "price": price, "deviation": 20,
                "magic": 20260910, "comment": "ForexBacktestLAB close (blocco)",
                "type_time": mt5.ORDER_TIME_GTC, "type_filling": _pick_filling_mode(info),
            }
            result = _send_trying_fillings(request)
            ponte_registra_ordine(ticket, "chiusura", motivo)
            ok = result.retcode in (10009, 10010)
            risultati.append({
                "ticket": ticket, "ok": ok, "retcode": result.retcode, "deal": result.deal,
                "volume_eseguito": getattr(result, "volume", None),
                "parziale": (result.retcode == 10010),
            })
        except Exception as exc:
            risultati.append({"ticket": ticket, "ok": False, "errore": f"{type(exc).__name__}: {exc}"})
    chiusi = sum(1 for r in risultati if r.get("ok"))
    return {"risultati": risultati, "chiusi": chiusi, "falliti": len(risultati) - chiusi}


@app.post("/order/modify")
def order_modify(body: ModifyRequest):
    """Modifica DAVVERO lo Stop Loss/Take Profit della posizione col ticket indicato. Passare
    0 (o omettere il campo) rimuove il livello corrispondente, come fa il terminale MT5."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    pos_list = mt5.positions_get(ticket=body.ticket)
    if not pos_list:
        raise HTTPException(status_code=404, detail=f"Posizione {body.ticket} non trovata (forse è già chiusa).")
    pos = pos_list[0]

    request = {
        "action": mt5.TRADE_ACTION_SLTP,
        "symbol": pos.symbol,
        "position": pos.ticket,
        "sl": body.sl if body.sl is not None else (pos.sl or 0.0),
        "tp": body.tp if body.tp is not None else (pos.tp or 0.0),
    }
    result = _send_and_check(request)
    return {"ticket": result.order}


# ===================== FASE 5: BREAK-EVEN E MOVE STOP SU TICK =====================
# Break-even: sposta lo Stop Loss sull'entry (o su un livello di profitto) quando la
# posizione è in guadagno. Evita di lasciare lo SL a zero e protegge il capitale.
# Due modalità:
#   - "entry": SL sull'entry price (zero rischio residuo)
#   - "profitto": SL a entry + percentuale del profitto già realizzato
# La chiamata viene rifiutata se MT5 non è connesso o se il trading non è abilito.
@app.post("/order/break-even")
def order_break_even(body: dict):
    """Break-even su una posizione aperta.
    
    Corpo atteso: {"ticket": <int>, "modalità": "entry" | "profitto", "percentuale": <float opzionale>}
    
    modalità "entry": SL spostato esattamente sul prezzo di entry (protezione totale).
    modalità "profitto": SL = entry + (percentuale/100) * (prezzo_corrente - entry).
    Se la posizione è in perdita, la richiesta viene rifiutata.
    """
    ticket = body.get("ticket")
    modalita = body.get("modalità", "entry")
    percentuale = body.get("percentuale", 0)
    
    if not ticket:
        raise HTTPException(status_code=400, detail="Ticket non specificato")
    if modalita not in ("entry", "profitto"):
        raise HTTPException(status_code=400, detail="Modalità must be 'entry' or 'profitto'")
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    
    pos_list = mt5.positions_get(ticket=ticket)
    if not pos_list:
        raise HTTPException(status_code=404, detail=f"Posizione {ticket} non trovata (forse è già chiusa).")
    pos = pos_list[0]
    
    # Lato letto da pos.type (0=BUY, 1=SELL in MT5: POSITION_TYPE_BUY/POSITION_TYPE_SELL).
    # pos.side non esiste sulle posizioni MT5 - bug corretto il 3 dicembre 2026.
    e_buy = pos.type == mt5.POSITION_TYPE_BUY

    # Verifica che la posizione sia in guadagno (per modalità profitto)
    if modalita == "profitto":
        tick = mt5.symbol_info_tick(pos.symbol)
        if tick is None:
            raise HTTPException(status_code=400, detail="Impossibile leggere il prezzo corrente")
        prezzo_corrente = tick.ask if e_buy else tick.bid
        entry = pos.price_open
        profit_pct = ((prezzo_corrente - entry) / entry) * 100 if e_buy else ((entry - prezzo_corrente) / entry) * 100
        if profit_pct < 0:
            raise HTTPException(status_code=400, detail="La posizione è in perdita: break-even non applicabile")

    # Calcolo nuovo SL
    if modalita == "entry":
        nuovo_sl = pos.price_open
    else:  # "profitto"
        # Usa il prezzo corrente come riferimento (letto da tick)
        nuovo_sl = pos.price_open + (percentuale / 100) * (prezzo_corrente - pos.price_open) if e_buy else pos.price_open - (percentuale / 100) * (pos.price_open - prezzo_corrente)

    return order_modify(ModifyRequest(ticket=ticket, sl=nuovo_sl, tp=None))


# ===================== MOVE STOP SU TICK (trailing) =====================
# Sposta lo Stop Loss seguendo il prezzo di mercato "a tick".
# Ogni volta che il prezzo si muove a favore di almeno un tick, lo SL viene spostato
# di un tick nella stessa direzione, bloccando i guadagni man mano che il mercato gira.
# Funzionamento:
#   - Per BUY: se prezzo > SL_attuale + pipSize, SL nuovo = SL_attuale + pipSize
#   - Per SELL: se prezzo < SL_attuale - pipSize, SL nuovo = SL_attuale - pipSize
#   - Lo SL non viene mai mosso indietro (solo in avanti)
#   - La funzione ritorna il nuovo SL impostato (l'app può decidere se confermare)
@app.post("/order/trailing-tick")
def order_trailing_tick(body: dict):
    """Move Stop Loss by one tick following market price.
    
    Corpo atteso: {"ticket": <int>}
    Restituisce: {"ticket": <int>, "nuovo_sl": <float>, "modalità": "BUY"|"SELL"}
    
    La chiamata legge il tick corrente, calcola se il prezzo si è mosso a favore
    di almeno un tick, e in tal caso sposta lo SL di un tick in quella direzione.
    Se il prezzo è contrario, lo SL non cambia (protezione conservativa).
    """
    ticket = body.get("ticket")
    if not ticket:
        raise HTTPException(status_code=400, detail="Ticket non specificato")
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    
    pos_list = mt5.positions_get(ticket=ticket)
    if not pos_list:
        raise HTTPException(status_code=404, detail=f"Posizione {ticket} non trovata (forse è già chiusa).")
    pos = pos_list[0]
    
    # Leggi il tick corrente
    tick = mt5.symbol_info_tick(pos.symbol)
    if tick is None:
        raise HTTPException(status_code=400, detail="Impossibile leggere il prezzo corrente")
    
    pip_size = pm.pip_size(pos.symbol) if 'pm' in dir() else 0.0
    # Import ponte_matematica per pip_size - ma dobbiamo importarlo qui sotto o usare il metodo esistente
    # Useremo il metodo interno al bridge per evitare dipendenze circolari
    
    # Determiniamo pip_size dal simbolo
    try:
        import ponte_matematica as pm_local
        pip_size = pm_local.pip_size(pos.symbol)
    except Exception:
        pip_size = 0.01  # default conservativo
    
    prezzo_corrente = tick.ask if pos.side == 1 else tick.bid  # 1=BUY, 2=SELL
    sl_attuale = pos.sl if pos.sl else 0.0
    
    nuovo_sl = sl_attuale  # di default: non cambiare
    
    if pos.side == 1:  # BUY
        # Se prezzo corrente è sopra SL di almeno un tick, spostiamo SL su SL + 1 tick
        if prezzo_corrente > sl_attuale + pip_size:
            nuovo_sl = sl_attuale + pip_size
    else:  # SELL
        if prezzo_corrente < sl_attuale - pip_size:
            nuovo_sl = sl_attuale - pip_size
    
    # Non spostare SL all'indietro: se il calcolo dà un valore peggiore, teniamo quello attuale
    if nuovo_sl == sl_attuale and pos.sl:
        # C'è uno SL ma il prezzo non si è mosso a favore: non toccarlo
        pass
    elif nuovo_sl == 0 and not pos.sl:
        # Nessuno SL attivo: lasciamo invariato
        pass
    
    return {"ticket": ticket, "nuovo_sl": round(nuovo_sl, 8), "modalità": "BUY" if pos.side == 1 else "SELL"}


# ===================== ORDINI PENDENTI REALI (LIMIT/STOP) =====================
# Stessa logica di /order/market ma con TRADE_ACTION_PENDING invece di TRADE_ACTION_DEAL: non
# esegue subito, piazza un ordine in attesa sul conto vero che scatta da solo quando il prezzo
# raggiunge il livello indicato — esattamente come gli ordini pendenti simulati dell'app, ma
# reale.
_PENDING_ORDER_TYPES = {
    ("BUY", "LIMIT"): "ORDER_TYPE_BUY_LIMIT",
    ("SELL", "LIMIT"): "ORDER_TYPE_SELL_LIMIT",
    ("BUY", "STOP"): "ORDER_TYPE_BUY_STOP",
    ("SELL", "STOP"): "ORDER_TYPE_SELL_STOP",
}
# Inverso, per leggere GET /orders: dal tipo numerico MT5 al side/kind che usa l'app.
_PENDING_ORDER_TYPES_REV = {}
for _key, _attr in _PENDING_ORDER_TYPES.items():
    _val = getattr(mt5, _attr, None)
    if _val is not None:
        _PENDING_ORDER_TYPES_REV[_val] = _key


@app.post("/order/pending")
def order_pending(body: PendingOrderRequest):
    """Crea un ordine PENDENTE VERO (BUY/SELL LIMIT o STOP) sul conto collegato, con lo stesso
    SL/TP impostati a grafico nell'app."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    _ensure_apritore_autorizzato(body.comment, "/order/pending")
    _ensure_limiti_challenge_ok("/order/pending")
    side = body.side.upper()
    kind = body.kind.upper()
    if (side, kind) not in _PENDING_ORDER_TYPES:
        raise HTTPException(status_code=400, detail="side deve essere 'BUY'/'SELL' e kind 'LIMIT'/'STOP'.")
    if not (body.volume > 0):
        raise HTTPException(status_code=400, detail="Volume non valido.")
    if not (body.price and body.price > 0):
        raise HTTPException(status_code=400, detail="Prezzo di entrata non valido.")

    info = _ensure_symbol(body.symbol)
    order_type = getattr(mt5, _PENDING_ORDER_TYPES[(side, kind)])
    volume = _round_volume(info, body.volume)

    request = {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": body.symbol,
        "volume": volume,
        "type": order_type,
        "price": body.price,
        "deviation": 20,
        "magic": 20260910,
        "comment": (body.comment or "ForexBacktestLAB")[:31],
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": _pick_filling_mode(info),
    }
    if body.sl:
        request["sl"] = body.sl
    if body.tp:
        request["tp"] = body.tp

    result = _send_trying_fillings(request)
    return {"ticket": result.order, "price": body.price, "volume": result.volume}


@app.get("/orders")
def get_orders():
    """Ordini PENDENTI realmente in attesa ora sul conto collegato (non simulati) — non ancora
    scattati, per questo separati da /positions."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    orders = _foto("orders", mt5.orders_get)
    if orders is None:
        return []
    out = []
    for o in orders:
        side, kind = _PENDING_ORDER_TYPES_REV.get(o.type, ("?", "?"))
        # Stessa correzione di /positions (vedi _server_time_offset_seconds): o.time_setup è
        # anch'esso nell'orario SERVER del broker, non UTC.
        tick = mt5.symbol_info_tick(o.symbol)
        out.append({
            "ticket": o.ticket,
            "symbol": o.symbol,
            "side": side,
            "kind": kind,
            "volume": o.volume_current,
            "price_open": o.price_open,
            "sl": o.sl if o.sl else None,
            "tp": o.tp if o.tp else None,
            "time_setup": o.time_setup - _server_time_offset_seconds(tick),
        })
    return out


@app.post("/order/cancel")
def order_cancel(body: CancelPendingRequest):
    """Cancella DAVVERO un ordine pendente (non ancora scattato) sul conto collegato."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    request = {
        "action": mt5.TRADE_ACTION_REMOVE,
        "order": body.ticket,
    }
    _send_and_check(request)
    return {"status": "cancelled", "ticket": body.ticket}


@app.post("/order/modify_pending")
def order_modify_pending(body: ModifyPendingRequest):
    """Modifica DAVVERO prezzo di entrata e/o SL/TP di un ordine pendente (non ancora scattato)
    sul conto collegato. Passare 0/omettere un campo lo lascia invariato (a differenza di
    /order/modify sulle posizioni aperte, qui il prezzo di entrata è obbligatorio per MT5: si
    riusa quello attuale se non indicato)."""
    if not _mt5_ripristina_se_necessario():
        raise HTTPException(status_code=400, detail="Non connesso: chiama prima /connect")
    _ensure_trading_allowed()
    ord_list = mt5.orders_get(ticket=body.ticket)
    if not ord_list:
        raise HTTPException(status_code=404, detail=f"Ordine pendente {body.ticket} non trovato (forse è già scattato o cancellato).")
    o = ord_list[0]

    request = {
        "action": mt5.TRADE_ACTION_MODIFY,
        "order": body.ticket,
        "symbol": o.symbol,
        "price": body.price if body.price else o.price_open,
        "sl": body.sl if body.sl is not None else (o.sl or 0.0),
        "tp": body.tp if body.tp is not None else (o.tp or 0.0),
        "type_time": mt5.ORDER_TIME_GTC,
    }
    result = _send_and_check(request)
    return {"ticket": result.order}


# ===================== ASSET STATICI DELL'APP (manifest.json, icone, sw.js...) =====
# Va registrato DOPO tutte le rotte API sopra (/health, /positions, /order/..., ecc.):
# FastAPI/Starlette controlla le rotte nell'ordine in cui sono state definite, quindi
# le rotte API con un percorso esatto (es. "/positions") vengono sempre trovate PRIMA
# di arrivare a questo mount "cattura-tutto" — che quindi si limita a servire i file
# che nessun'altra rotta gestisce già (manifest.json, icon-192.png, sw.js, ecc.), da
# quello stesso _BASE_DIR. Se _BASE_DIR non esiste (caso limite, non dovrebbe succedere
# visto che è la cartella di bridge.py stesso), evitiamo di far crashare l'avvio.
if os.path.isdir(_BASE_DIR):
    app.mount("/", StaticFiles(directory=_BASE_DIR), name="static-assets")


# L'aggiornamento dell'app parte qui, in un thread a parte: il ponte deve essere pronto a
# rispondere subito anche senza rete, e con la rete giu' il download fallisce in silenzio
# lasciando in uso la copia installata. (Non si usa @app.on_event("startup"), deprecato in
# FastAPI: un thread demone all'import fa la stessa cosa senza avvisi.)
try:
    threading.Thread(target=_aggiorna_app_in_sottofondo, daemon=True).start()
except Exception as _e:
    print("[AppAggiornata] non avviato: %s" % _e)


def _imposta_event_loop_policy_windows(piattaforma: str = None) -> bool:
    """Imposta il SelectorEventLoop al posto del ProactorEventLoop su Windows, PRIMA che
    uvicorn.run() crei il proprio event loop (col Proactor, se non lo si previene qui).
    Ritorna True se l'ha impostata, False se non e' Windows (nessun effetto altrove).

    MISURATO (2 dicembre 2026): causa vera, trovata nel log reale (ForexBacktestLAB.log),
    di molti dei crolli del ponte segnalati dal proprietario ("si interrompe da un momento
    all'altro"). 40 occorrenze dello STESSO errore: "Accept failed on a socket" sulla porta
    8000, con "OSError: [WinError 64] Il nome di rete specificato non e' piu' disponibile"
    dentro asyncio\\windows_events.py (IocpProactor.accept -> accept_coro). E' un difetto
    documentato di asyncio su Windows con il ProactorEventLoop (quello che uvicorn usa di
    default su Windows): un adattatore di rete virtuale che va su e giu' (Tailscale, usato
    per l'accesso da altri dispositivi - vedi ACCESSO_REMOTO sopra) rompe la singola
    operazione IOCP di accept() in corso. L'eccezione viene solo loggata da asyncio come
    "Task exception was never retrieved": NON risale fino all'except Exception del ciclo
    uvicorn.run() qui sotto, quindi NON fa ripartire il processo - resta vivo (porta ancora
    LISTENING) ma quella singola accept() non si ripresenta mai piu', e le connessioni
    nuove restano in coda finche' qualcosa non le fa scadere (il "non risponde" osservato).
    CURA: il SelectorEventLoop (basato su select/poll, non su IOCP) non ha questo bug - non
    serve l'accept via IOCP per un server HTTP che non apre sotto-processi/named pipe
    asincroni (le chiamate mt5.* sono bloccanti e sincrone, non passano da qui; verificato
    con grep che questo file non usa mai asyncio.create_subprocess*, l'unica cosa che il
    SelectorEventLoop non sa fare su Windows)."""
    if (piattaforma or sys.platform) != "win32":
        return False
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    return True


if __name__ == "__main__":
    # Eseguito SOLO quando bridge.py (o l'eseguibile compilato da esso) viene avviato
    # direttamente — MAI quando lo si lancia con "uvicorn bridge:app --reload" da riga
    # di comando (quel flusso, usato oggi nello sviluppo/uso personale, resta invariato
    # e non passa da qui). Servizio invisibile in background, come richiesto: NESSUNA
    # finestra console (build_exe.bat usa --windowed) e NESSUN browser aperto in
    # automatico — quest'ultimo, in realtà, non serviva nemmeno prima nel flusso reale:
    # il cliente apre già app.html dal sito (GitHub Pages), non da qui; questo bridge
    # gli parla solo via HTTP su 127.0.0.1 quando quella pagina clicca "Connetti".
    import uvicorn

    _imposta_event_loop_policy_windows()

    PORT = 8000
    _kill_stale_instances()  # PRIMA di tutto: vedi commento sulla funzione — garantisce che questa
                              # istanza (sempre la più recente) sostituisca una eventuale precedente
                              # ancora viva, invece di fallire il bind e lasciarla in esecuzione.
    # E SI PORTA VIA LA SPAZZATURA DELLE VOLTE PRECEDENTI (vedi _spazza_cartelle_temporanee):
    # 17,8 GB misurati sul PC del proprietatore. Budget corto: l'avvio non aspetta la pulizia.
    try:
        _quante, _byte = _spazza_cartelle_temporanee()
        if _quante:
            _log_bridge("[Pulizia] tolte %d cartelle temporanee rimaste indietro (%.1f GB)."
                        % (_quante, _byte / 1073741824.0))
    except Exception:
        pass
    print(f"Forex Backtest LAB — servizio bridge avviato su http://127.0.0.1:{PORT}/ "
          f"(nessuna finestra: log su {_LOG_FILE_PATH or '(nessun file di log disponibile)'})")
    # FOTOGRAFIA PRIMA DI CREARE I NOSTRI: quello che e' vivo ADESSO e' per forza di qualcun
    # altro (una sessione precedente). Il secondo giro di pulizia, piu' sotto, chiudera' solo
    # questi e non i servizi che stiamo per avviare.
    _pid_prima_dei_nostri = _pid_dei_nostri()
    _start_mt5_feed_server()  # vedi commento sulla funzione: best-effort, non blocca questo avvio
    _start_mt5_order_worker()  # idem, per il worker ordini (porta 8002)
    try:
        _avvia_ascolto_segnali()
    except Exception as _e:
        try:
            _log_bridge('[Segnali] avvio ascolto non riuscito (non bloccante): %s' % _e)
        except Exception:
            pass

    _avvia_custode_mt5_feed()  # e adesso qualcuno controlla che la porta 8001 risponda ancora
    try:
        _agente_pc_avvio_automatico()
    except Exception as _e:
        try:
            _log_bridge('[AgentePC] avvio automatico non riuscito (non bloccante): %s' % _e)
        except Exception:
            pass
    # SOLO 127.0.0.1, sempre: dagli altri dispositivi si arriva con Tailscale Serve (vedi
    # accesso_condiviso.py), che parla con questo servizio in locale.
    _host = _accesso.host_di_ascolto()
    if ACCESSO_REMOTO.get("rete"):
        print("  Accesso da altri dispositivi ACCESO (via Tailscale): serve la chiave.")
    # L'ANTI-ORFANO SI RIPETE ANCHE DOPO L'AVVIO DEI SERVIZI: un servizio figlio puo' essere
    # arrivato in ritardo (istanza precedente che stava morendo) e trovarsi la porta occupata
    # da chi abbiamo appena chiuso. Misurato: senza il secondo giro restava il doppione.
    # MA SOLO SUI PID DELLA FOTOGRAFIA, e senza riaspettare le porte (11 novembre 2026): per
    # nome questo giro uccideva i servizi appena avviati qui sopra, e il custode li faceva
    # rinascere subito dopo (nel log "servizio dati MT5 avviato" compare due volte, con due PID).
    # Le attese qui costavano fino a 20 secondi in piu' PRIMA di uvicorn.run, mentre la finestra
    # del programma si arrende dopo 30: sommate alle prime, era il "non risponde" alla riapertura.
    _kill_stale_instances(solo_pid=_pid_prima_dei_nostri, aspetta_porte=False)
    threading.Thread(target=_preriscalda_mt5, daemon=True, name="mt5-preriscaldo").start()
    while True:
        try:
            uvicorn.run(app, host=_host, port=PORT)
            break  # uscita normale (es. segnale di stop): non si riavvia
        except Exception as _e:
            import traceback as _tb
            # CHI TIENE LA PORTA, detto una volta sola: misurato, riprovando ogni 2 secondi in
            # silenzio il log si riempiva dello stesso errore e la cosa utile non si vedeva.
            _testo_errore = str(_e)
            if "10048" in _testo_errore or "address already in use" in _testo_errore.lower():
                _dici_porta_occupata(PORT)
            else:
                _porta_occupata_detta = False
            _log_bridge("uvicorn terminato con errore, riavvio tra 2s: %s" % _e)
            _log_bridge("".join(_tb.format_exception(type(_e), _e, _e.__traceback__)))
            time.sleep(2)
