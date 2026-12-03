"""Nessuna chiamata al modulo MetaTrader5 deve mai partire in parallelo con un'altra.

SEGNALATO dal proprietario (2 dicembre 2026): «il ponte MT5 continua a bloccarsi senza alcun
motivo da un momento all'altro... ogni tot minuti si pianta e il custode non lo fa ripartire in
automatico». MISURATO: /health mostra mt5_connesso: false con il processo del ponte vivo e
rispondente — non e' il processo che muore, e' MT5 che risulta scollegato dentro un processo
altrimenti sano. Causa plausibile: il ponte viene interrogato in parallelo da piu' processi di
sfondo PIU' l'app stessa (FastAPI esegue le rotte sincrone in un threadpool: sono thread VERI, in
parallelo davvero), e la libreria Python di MetaTrader5 non e' documentata come thread-safe.

Questo banco usa un MetaTrader5 finto le cui funzioni dormono un istante e tengono un contatore
delle chiamate IN CORSO: se mai sale sopra 1, qualcosa non e' serializzato e il banco deve
fallire. Lancia thread VERI (non solo chiamate in sequenza).
"""
import concurrent.futures
import importlib
import os
import sys
import threading
import time

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))

DURATA_FINTA = 0.05


class FintoMt5Concorrente:
    """Ogni metodo dorme DURATA_FINTA secondi e, per tutta la durata, incrementa un contatore
    di chiamate in corso. Se due thread sono dentro una chiamata insieme, il contatore sale a
    2 o piu' — ed e' esattamente quello che i test sotto controllano che non succeda mai."""

    def __init__(self):
        self.in_corso = 0
        self.massimo_visto = 0
        self._lock_contatore = threading.Lock()
        self.account_risposta = None
        self.init_risposta = True
        self.login_risposta = True
        self.order_send_risposta = None
        self.shutdown_chiamate = 0
        self.init_chiamate = 0
        self.login_chiamate = 0
        self.positions_chiamate = 0
        self.TIMEFRAME_M1 = 1

    def _entra(self):
        with self._lock_contatore:
            self.in_corso += 1
            self.massimo_visto = max(self.massimo_visto, self.in_corso)

    def _esce(self):
        with self._lock_contatore:
            self.in_corso -= 1

    def _simula(self, risultato=None):
        self._entra()
        try:
            time.sleep(DURATA_FINTA)
            return risultato
        finally:
            self._esce()

    def account_info(self):
        return self._simula(self.account_risposta)

    def positions_get(self, *a, **k):
        self.positions_chiamate += 1
        return self._simula([])

    def shutdown(self):
        self.shutdown_chiamate += 1
        return self._simula()

    def initialize(self, *a, **k):
        self.init_chiamate += 1
        return self._simula(self.init_risposta)

    def login(self, login=None, password=None, server=None, timeout=None):
        self.login_chiamate += 1
        return self._simula(self.login_risposta)

    def order_send(self, request):
        return self._simula(self.order_send_risposta)

    def last_error(self):
        return self._simula("errore finto")

    def __getattr__(self, nome):
        if nome.startswith("TIMEFRAME_") or nome.startswith("TRADE_") or nome.startswith("ORDER_"):
            return 1
        raise AttributeError(nome)


def modulo_ponte():
    """Importa bridge.py fresco e gli installa il FintoMt5Concorrente DENTRO il proxy di
    serializzazione del ponte stesso (_Mt5LockingProxy) — cosi' il banco misura esattamente il
    meccanismo di produzione, non una sostituzione che lo salterebbe."""
    falso = FintoMt5Concorrente()
    sys.modules["MetaTrader5"] = falso
    for nome in list(sys.modules):
        if nome in ("mt5_feed_server", "bridge", "server_bridge"):
            del sys.modules[nome]
    mod = importlib.import_module("bridge")
    # bridge.py avvolge il modulo importato in _Mt5LockingProxy al momento dell'import: lo
    # riusiamo per avvolgere ANCHE il nostro finto, cosi' il test passa dalla stessa strada
    # (stesso _mt5_api_lock) di qualunque rotta vera.
    mod.mt5 = mod._Mt5LockingProxy(falso)
    mod.mt5_connected = True
    mod._MT5_CREDENZIALI.update({"login": 123, "password": "x", "server": "srv"})
    return mod, falso


def _esegui_con_timeout(funzioni, timeout_totale=5.0):
    """Lancia ciascuna funzione in un thread VERO (daemon) e aspetta tutti con un timeout
    esplicito: se un thread resta appeso (deadlock), il test FALLISCE qui invece di restare
    appeso per sempre."""
    thread_list = []
    for f in funzioni:
        t = threading.Thread(target=f, daemon=True)
        thread_list.append(t)
        t.start()
    scadenza = time.monotonic() + timeout_totale
    for t in thread_list:
        rimanente = max(0.0, scadenza - time.monotonic())
        t.join(timeout=rimanente)
        assert not t.is_alive(), "un thread e' rimasto appeso: sospetto deadlock sul lock mt5"


def test_a_due_letture_concorrenti_non_si_sovrappongono():
    mod, falso = modulo_ponte()
    errori = []

    def leggi():
        try:
            mod.mt5.positions_get()
        except Exception as e:  # pragma: no cover - solo diagnostica
            errori.append(e)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(leggi) for _ in range(8)]
        for f in futures:
            f.result(timeout=5.0)

    assert not errori
    assert falso.massimo_visto == 1, (
        f"due chiamate mt5.* si sono sovrapposte: massimo visto = {falso.massimo_visto}"
    )


def test_b_lettura_e_riconnessione_non_si_sovrappongono():
    mod, falso = modulo_ponte()
    mod.mt5_connected = False  # forza _mt5_ripristina_se_necessario a fare shutdown/init/login

    def leggi_piu_volte():
        for _ in range(5):
            mod.mt5.positions_get()

    def riconnetti_piu_volte():
        for _ in range(5):
            mod._mt5_ripristina_se_necessario()

    _esegui_con_timeout([leggi_piu_volte, riconnetti_piu_volte], timeout_totale=5.0)

    assert falso.massimo_visto == 1, (
        f"lettura e riconnessione si sono sovrapposte: massimo visto = {falso.massimo_visto}"
    )
    # la riconnessione e' davvero avvenuta (non e' uscita subito senza fare nulla)
    assert falso.init_chiamate >= 1
    assert falso.login_chiamate >= 1


def test_c_nessun_deadlock_tra_funzioni_diverse():
    """Thread diversi chiamano funzioni diverse che userebbero lo stesso lock (letture,
    riconnessione, account_info): nessuno deve restare appeso."""
    mod, falso = modulo_ponte()

    # Tutto va sullo stesso _mt5_api_lock: con 4 thread x 5 giri x ~5 chiamate finte da
    # DURATA_FINTA secondi, il tempo totale e' per forza la SOMMA (serializzato), non il
    # massimo: il timeout deve tenerne conto, altrimenti il banco segnala un falso deadlock.
    def mix():
        for _ in range(5):
            mod.mt5_connected = False
            mod._mt5_ripristina_se_necessario()
            mod.mt5.account_info()
            mod.mt5.positions_get()

    _esegui_con_timeout([mix, mix, mix, mix], timeout_totale=20.0)
    assert falso.massimo_visto == 1


def test_d_ordine_e_lettura_concorrente_non_si_sovrappongono():
    mod, falso = modulo_ponte()

    def manda_ordini():
        for _ in range(5):
            with mod._mt5_order_lock:
                mod.mt5.order_send({"finto": True})

    def leggi():
        for _ in range(5):
            mod.mt5.positions_get()

    _esegui_con_timeout([manda_ordini, leggi], timeout_totale=5.0)
    assert falso.massimo_visto == 1, (
        f"invio ordine e lettura concorrente si sono sovrapposti: massimo visto = {falso.massimo_visto}"
    )


def test_e_molti_thread_misti_restano_sotto_una_chiamata_alla_volta():
    mod, falso = modulo_ponte()

    def letture():
        for _ in range(8):
            mod.mt5.positions_get()
            mod.mt5.account_info()

    def riconnessioni():
        for _ in range(8):
            mod.mt5_connected = False
            mod._mt5_ripristina_se_necessario()

    def ordini():
        for _ in range(8):
            with mod._mt5_order_lock:
                mod.mt5.order_send({"finto": True})

    _esegui_con_timeout([letture, letture, riconnessioni, ordini, letture], timeout_totale=10.0)
    assert falso.massimo_visto == 1


def test_f_senza_la_cura_il_banco_avrebbe_rilevato_il_sorpasso():
    """Controllo di sanita' del banco stesso: se la serializzazione NON ci fosse (chiamate
    dirette al finto, senza passare dal proxy/lock), due thread concorrenti DEVONO poter
    sovrapporsi almeno una volta su molti tentativi — altrimenti il banco sarebbe un falso
    positivo che non misura nulla."""
    falso = FintoMt5Concorrente()
    barriera = threading.Barrier(4)

    def chiama_senza_lock():
        barriera.wait()
        for _ in range(5):
            falso.positions_get()

    thread_list = [threading.Thread(target=chiama_senza_lock) for _ in range(4)]
    for t in thread_list:
        t.start()
    for t in thread_list:
        t.join(timeout=5.0)

    assert falso.massimo_visto > 1, (
        "il banco finto non rileva sovrapposizioni nemmeno senza lock: "
        "non e' una misura attendibile"
    )
