# =============================================================================================
# UNA CHIUSURA NON SI RIPROVA ALLA CIECA, E UNA META' NON E' UN RIFIUTO (12 novembre 2026).
#
# SEGNALATO dal proprietario con la misura del pannello prestazioni (11 novembre, 23:36):
#     chiusura: 8 volte, media 5.043 ms, peggiore 8.306 ms, 8 NON RIUSCITE
# Otto chiusure su otto fallite: non riuscire a uscire da una posizione e' la cosa piu' grave di
# tutta la lista.
#
# MISURATO nel codice del ponte, due difetti distinti dentro _send_trying_fillings:
#
# 1. ESECUZIONE PARZIALE RIPORTATA COME RIFIUTO. Solo TRADE_RETCODE_DONE contava come successo.
#    Il retcode 10010 ("Solo una parte della richiesta e' stata eseguita") finiva fra i rifiuti e
#    usciva come «Ordine rifiutato dal broker». Meta' posizione era chiusa DAVVERO e chi leggeva
#    credeva di essere ancora dentro per intero. Con type_filling IOC - la seconda modalita' che
#    la funzione prova SEMPRE - l'esecuzione parziale e' l'esito normale quando la liquidita' non
#    basta: non e' un caso di laboratorio.
#
# 2. ESITO IGNOTO SEGUITO DA UN NUOVO INVIO. Con `order_send` che torna None la funzione faceva
#    `continue`, cioe' rimandava lo stesso ordine con un'altra filling policy: fino a TRE invii.
#    Ma «non ha risposto» non vuol dire «non e' stato eseguito». Su soldi veri un secondo invio
#    puo' duplicare la chiusura, e una chiusura duplicata APRE la posizione opposta.
#
# Le prove misurano il COMPORTAMENTO con un MetaTrader5 finto: nessun ordine vero, nessun
# terminale toccato.
# =============================================================================================
import os
import sys
import types

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))

import pytest


def _bridge():
    if "MetaTrader5" not in sys.modules:
        # Le costanti ORDER_FILLING_*/TRADE_RETCODE_DONE sono gia' qui (non solo nel
        # monkeypatch di _finta_mt5 sotto): se mancano al momento del primo monkeypatch.setattr,
        # questo passa dal proxy _Mt5LockingProxy (bridge.py) fino a questo stub senza trovarle,
        # e il teardown tenta poi un delattr che il proxy non supporta - MISURATO in CI (Linux,
        # dove questo stub e' davvero il primo a definire "MetaTrader5" in sys.modules):
        # AttributeError: '_Mt5LockingProxy' object has no attribute 'TRADE_RETCODE_DONE'.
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


class _Esito:
    """La risposta di MT5 a un order_send, con i campi che il ponte legge."""
    def __init__(self, retcode, order=111, deal=222, price=1.2345, volume=0.10):
        self.retcode, self.order, self.deal = retcode, order, deal
        self.price, self.volume = price, volume


def _finta_mt5(bridge, monkeypatch, esiti):
    """Sostituisce _worker_order_send (non piu' mt5.order_send: l'invio vero vive nel worker
    separato mt5_order_worker.py dal 3 dicembre 2026 notte, vedi il commento sopra
    _mt5_order_worker_proc in bridge.py) - restituisce gli esiti della lista, uno per invio, e
    conta."""
    inviati = []

    def _send(req, timeout=8.0):
        inviati.append(dict(req))
        e = esiti[len(inviati) - 1] if len(inviati) <= len(esiti) else esiti[-1]
        return e

    monkeypatch.setattr(bridge, "_worker_order_send", _send, raising=False)
    for nome, valore in (("ORDER_FILLING_IOC", 1), ("ORDER_FILLING_FOK", 0), ("ORDER_FILLING_RETURN", 2),
                         ("TRADE_RETCODE_DONE", 10009)):
        monkeypatch.setattr(bridge.mt5, nome, valore, raising=False)
    return inviati


# ---------------------------------------------------------------------------------------------
# 1. UNA META' NON E' UN RIFIUTO
# ---------------------------------------------------------------------------------------------
def test_esecuzione_parziale_non_e_un_rifiuto(monkeypatch):
    """IL DIFETTO: con 10010 il ponte rispondeva «Ordine rifiutato dal broker» mentre meta'
    posizione era chiusa davvero. Adesso l'esito torna a chi ha chiesto, che puo' dichiararlo."""
    bridge = _bridge()
    inviati = _finta_mt5(bridge, monkeypatch, [_Esito(10010, volume=0.05)])

    r = bridge._send_trying_fillings({"symbol": "XAUUSD", "volume": 0.10, "type_filling": 0})

    assert r is not None, "un'esecuzione parziale non puo' sparire come se fosse un rifiuto"
    assert r.retcode == 10010, "l'esito deve arrivare intatto a chi chiama: %r" % r.retcode
    assert len(inviati) == 1, (
        "una volta eseguita, anche solo in parte, la richiesta NON va rimandata: invii %d" % len(inviati))


# ---------------------------------------------------------------------------------------------
# 2. ESITO IGNOTO: CI SI FERMA, NON SI RIPROVA
# ---------------------------------------------------------------------------------------------
def test_esito_ignoto_non_fa_rimandare_l_ordine(monkeypatch):
    """IL DIFETTO: `order_send` che torna None faceva provare la filling policy successiva, fino
    a tre invii della stessa chiusura. Su soldi veri un doppione di chiusura APRE la posizione
    opposta. «Non ha risposto» non vuol dire «non e' stato eseguito»."""
    bridge = _bridge()
    inviati = _finta_mt5(bridge, monkeypatch, [None, None, None])

    with pytest.raises(Exception) as errore:
        bridge._send_trying_fillings({"symbol": "XAUUSD", "volume": 0.10, "type_filling": 0})

    assert len(inviati) == 1, (
        "dopo un esito sconosciuto l'ordine NON va rimandato: invii effettivi %d" % len(inviati))
    testo = str(getattr(errore.value, "detail", errore.value))
    assert "SCONOSCIUTO" in testo.upper(), (
        "chi legge deve capire che l'esito e' ignoto, non che l'ordine e' stato rifiutato: %r" % testo)
    assert "controlla le posizioni" in testo.lower(), (
        "va detto cosa fare adesso, cioe' verificare prima di riprovare: %r" % testo)

def test_esito_ignoto_riporta_ultimo_errore_worker(monkeypatch):
    """Quando il worker segnala esito ignoto, il dettaglio deve portare l ultimo errore
    MT5/worker: senza questo la tempesta ESITO SCONOSCIUTO e cieca."""
    bridge = _bridge()
    _finta_mt5(bridge, monkeypatch, [None])
    monkeypatch.setattr(bridge, "_last_worker_order_error", (10013, "Invalid request"), raising=False)

    with pytest.raises(Exception) as errore:
        bridge._send_trying_fillings({"symbol": "EURUSD", "volume": 0.01, "type_filling": 0})

    testo = str(getattr(errore.value, "detail", errore.value))
    assert "SCONOSCIUTO" in testo.upper()
    assert "10013" in testo or "Invalid request" in testo, (
        "il dettaglio deve includere ultimo errore del worker, altrimenti la diagnosi e cieca: %r" % testo)



# ---------------------------------------------------------------------------------------------
# 3. CONTROLLO: un rifiuto vero resta un rifiuto, e il 10030 fa ancora cambiare modalita'
# ---------------------------------------------------------------------------------------------
def test_un_rifiuto_vero_resta_un_rifiuto(monkeypatch):
    """PROVA DI CONTROLLO: le cure non devono trasformare un rifiuto in un successo."""
    bridge = _bridge()
    inviati = _finta_mt5(bridge, monkeypatch, [_Esito(10019)])   # fondi insufficienti

    with pytest.raises(Exception) as errore:
        bridge._send_trying_fillings({"symbol": "XAUUSD", "volume": 0.10, "type_filling": 0})

    testo = str(getattr(errore.value, "detail", errore.value))
    assert "rifiutat" in testo.lower(), "un rifiuto vero va ancora detto come rifiuto: %r" % testo
    assert len(inviati) == 1, "con un motivo diverso da 10030 non si cambia modalita'"


# ---------------------------------------------------------------------------------------------
# 4. ESITO IGNOTO: LA CONNESSIONE SI SEGNA DA RICOLLEGARE (3 dicembre 2026 notte)
#
# MISURATO: la causa vera dietro l'esito ignoto era la connessione MT5 di lunga durata del
# ponte che si guastava sul canale "trading" (order_calc_margin/order_send) restando viva sul
# canale "dati" (account_info) - per cui _mt5_ripristina_se_necessario() non se ne accorgeva
# mai da sola. Ora un esito ignoto forza mt5_connected=False, cosi' il prossimo health/ordine
# fa il ciclo shutdown/initialize/login completo PRIMA di ritentare.
# ---------------------------------------------------------------------------------------------
def test_esito_ignoto_segna_la_connessione_da_ricollegare(monkeypatch):
    bridge = _bridge()
    _finta_mt5(bridge, monkeypatch, [None, None, None])
    bridge.mt5_connected = True

    with pytest.raises(Exception):
        bridge._send_trying_fillings({"symbol": "XAUUSD", "volume": 0.10, "type_filling": 0})

    assert bridge.mt5_connected is False, (
        "un esito ignoto deve forzare la riconnessione al prossimo tentativo")


def test_esito_ignoto_su_invio_semplice_segna_la_connessione_da_ricollegare(monkeypatch):
    bridge = _bridge()
    monkeypatch.setattr(bridge, "_worker_order_send", lambda req, timeout=8.0: None, raising=False)
    bridge.mt5_connected = True

    with pytest.raises(Exception):
        bridge._send_and_check({"symbol": "XAUUSD", "action": "SLTP"})

    assert bridge.mt5_connected is False, (
        "anche _send_and_check (usata per SL/TP) deve segnare la riconnessione su esito ignoto")


# ---------------------------------------------------------------------------------------------
# 5. IL CANALE TRADING ROTTO FA DIRE A /health DI RIAVVIARE L'APP (3 dicembre 2026 notte)
#
# MISURATO DAL VIVO sulla 2.2.169: il fix sopra (mt5_connected=False su esito ignoto) non basta
# - riprovato un ordine identico dopo il "ripristino", falliva di nuovo nello stesso processo.
# Una connessione NUOVA (altro processo) eseguiva lo stesso ordine al primo colpo: il guasto e'
# nel processo, non nella connessione che si puo' rifare al suo interno. Il proprietario ha
# GIA' autorizzato il riavvio automatico di ForexBacktestLAB.exe quando /health non risponde
# (custode_processi.py, autorizza_riavvio_app=true, "vai vai ti autorizzo" del 1 dicembre):
# bastava che /health si accorgesse del guasto vero. Qui si misura solo /health; il riavvio
# vero (custode_processi.py) ha i suoi banchi a parte.
# ---------------------------------------------------------------------------------------------
def test_health_rimane_ok_quando_il_canale_non_e_mai_stato_segnato_rotto(monkeypatch):
    bridge = _bridge()
    bridge.mt5_connected = True
    bridge._mt5_canale_trading_rotto = False
    monkeypatch.setattr(bridge, "_canale_trading_ancora_rotto", lambda: (_ for _ in ()).throw(
        AssertionError("non deve nemmeno provare la conferma se non c'e' stato un vero esito ignoto")))

    out = bridge.health()

    assert out["status"] == "ok"
    assert "mt5_canale_trading" not in out


def test_health_risponde_503_se_il_canale_e_ancora_rotto(monkeypatch):
    bridge = _bridge()
    bridge.mt5_connected = True
    bridge._mt5_canale_trading_rotto = True  # un vero order_send e' gia' tornato None
    monkeypatch.setattr(bridge, "_canale_trading_ancora_rotto", lambda: True)  # confermato

    with pytest.raises(Exception) as errore:
        bridge.health()

    dettaglio = getattr(errore.value, "status_code", None)
    assert dettaglio == 503, "il custode riavvia solo su un /health che NON risponde 2xx"
    corpo = getattr(errore.value, "detail", {})
    assert corpo.get("mt5_canale_trading") == "rotto"


def test_health_si_autocorregge_se_il_canale_si_era_gia_risanato(monkeypatch):
    """Il guasto misurato stanotte non e' per forza permanente: se un ordine successivo (es.
    dal decisore) e' riuscito prima della prossima /health, non si deve chiedere un riavvio
    inutile."""
    bridge = _bridge()
    bridge.mt5_connected = True
    bridge._mt5_canale_trading_rotto = True
    monkeypatch.setattr(bridge, "_canale_trading_ancora_rotto", lambda: False)  # si era risanato

    out = bridge.health()

    assert out["status"] == "ok"
    assert bridge._mt5_canale_trading_rotto is False, (
        "una conferma riuscita deve pulire la bandiera, altrimenti ogni /health riprova per sempre")


def test_un_ordine_riuscito_pulisce_la_bandiera_del_canale_rotto(monkeypatch):
    bridge = _bridge()
    bridge._mt5_canale_trading_rotto = True  # un tentativo precedente era fallito
    _finta_mt5(bridge, monkeypatch, [_Esito(10009)])  # questo invece riesce

    bridge._send_trying_fillings({"symbol": "XAUUSD", "volume": 0.10, "type_filling": 0})

    assert bridge._mt5_canale_trading_rotto is False, (
        "un order_send riuscito e' la prova che il canale funziona di nuovo")


def test_il_filling_non_supportato_fa_ancora_cambiare_modalita(monkeypatch):
    """PROVA DI CONTROLLO: il motivo per cui questa funzione esiste - il retcode 10030 - deve
    continuare a far provare la modalita' successiva, o si rompe la compatibilita' coi broker
    che riportano male il bitmask del simbolo."""
    bridge = _bridge()
    inviati = _finta_mt5(bridge, monkeypatch, [_Esito(10030), _Esito(10009)])

    r = bridge._send_trying_fillings({"symbol": "XAUUSD", "volume": 0.10, "type_filling": 0})

    assert r.retcode == 10009, "al secondo tentativo doveva riuscire"
    assert len(inviati) == 2, "con 10030 si prova la modalita' dopo: invii %d" % len(inviati)
    assert inviati[0]["type_filling"] != inviati[1]["type_filling"], (
        "il secondo invio deve usare una filling policy DIVERSA")
