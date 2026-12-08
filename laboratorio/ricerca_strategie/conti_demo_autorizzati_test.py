# -*- coding: utf-8 -*-
"""PIU' DI UN CONTO DEMO AUTORIZZATO, E MAI UN CONTO REALE.

RICHIESTO dal proprietario l'8 dicembre 2026: «fare funzionante l'analista sul conto ftmo nel
frattempo», «puoi fare switch account piu' volte senza problemi».

MISURATO quel giorno: il terminale MT5 e' passato da MetaQuotes-Demo (10013846026) a FTMO-Demo
(1515430247) alle 09:04:13Z. Da quel momento l'esecutore ha scartato 480 tentativi su 480 con
motivo «login 1515430247 diverso da quello demo atteso 10013846026», e analista_live_aperture
ha scritto nei suoi eventi «rifiutato ... server='FTMO-Demo'; login=1515430247».

Il comportamento era GIUSTO (meglio fermarsi che operare su un conto che non si riconosce) ma
ancorato a un solo numero scritto nel sorgente: ogni cambio di conto spegneva tutto finche'
qualcuno non modificava il codice.

LA DISTINZIONE CHE QUESTI TEST DIFENDONO: `trade_mode == 0` e `reale is False` sono la
protezione vera - "e' un conto demo" - e NON si allargano mai. Login e server sono un
ancoraggio all'identita', e quello puo' essere un elenco.
"""
import importlib
import os
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

FTMO = {"login": "1515430247", "server": "FTMO-Demo", "trade_mode": 0, "reale": False,
        "equity": 9963.7, "currency": "EUR"}
METAQUOTES = {"login": "10013846026", "server": "MetaQuotes-Demo", "trade_mode": 0,
              "reale": False, "equity": 10000.0, "currency": "EUR"}
HEALTH_OK = {"status": "ok"}


def _modulo(monkeypatch, login=None, server=None):
    """Ricarica il modulo: gli elenchi si leggono all'import."""
    if login is None:
        monkeypatch.delenv("FBL_LOGIN_DEMO", raising=False)
    else:
        monkeypatch.setenv("FBL_LOGIN_DEMO", login)
    if server is None:
        monkeypatch.delenv("FBL_SERVER_DEMO", raising=False)
    else:
        monkeypatch.setenv("FBL_SERVER_DEMO", server)
    import esecutore_demo_live
    return importlib.reload(esecutore_demo_live)


def _esito(mod, account, health=None):
    """verifica_conto() interroga il ponte da sola: qui le risposte arrivano da noi,
    cosi' il banco non dipende dal conto davvero collegato al PC."""
    health = HEALTH_OK if health is None else health

    def finto_get_json(url, *a, **k):
        if url.endswith("/account"):
            return account, 200, None
        return health, 200, None

    mod.get_json = finto_get_json
    return mod.verifica_conto()


def _ok_e_motivi(esito):
    return bool(esito.get("ok")), list(esito.get("motivi") or [])


def test_entrambi_i_conti_demo_misurati_sono_autorizzati(monkeypatch):
    """IL TEST CHE CHIUDE IL DIFETTO: l'FTMO non deve piu' fermare l'analista."""
    mod = _modulo(monkeypatch)
    for account in (METAQUOTES, FTMO):
        ok, motivi = _ok_e_motivi(_esito(mod, dict(account)))
        assert ok, f"{account['server']} rifiutato: {motivi}"


def test_un_conto_reale_resta_rifiutato_sempre(monkeypatch):
    """La protezione vera non si e' allargata: niente conti reali, mai."""
    mod = _modulo(monkeypatch)
    reale = dict(FTMO)
    reale["reale"] = True
    ok, motivi = _ok_e_motivi(_esito(mod, reale))
    assert not ok
    assert any("reale" in m for m in motivi), motivi

    altro = dict(FTMO)
    altro["trade_mode"] = 1
    ok2, motivi2 = _ok_e_motivi(_esito(mod, altro))
    assert not ok2
    assert any("trade_mode" in m for m in motivi2), motivi2


def test_un_conto_demo_non_dichiarato_resta_rifiutato(monkeypatch):
    """Non si e' aperta la porta a tutti: solo a quelli in elenco."""
    mod = _modulo(monkeypatch)
    estraneo = {"login": "999999", "server": "AltroBroker-Demo", "trade_mode": 0,
                "reale": False}
    ok, motivi = _ok_e_motivi(_esito(mod, estraneo))
    assert not ok
    assert any("999999" in m for m in motivi), motivi


def test_l_elenco_si_cambia_dall_ambiente(monkeypatch):
    mod = _modulo(monkeypatch, login="1515430247", server="FTMO-Demo")
    ok, _ = _ok_e_motivi(_esito(mod, dict(FTMO)))
    assert ok
    ok2, motivi2 = _ok_e_motivi(_esito(mod, dict(METAQUOTES)))
    assert not ok2, "con l'elenco ristretto all'FTMO, MetaQuotes deve essere rifiutato"


def test_una_virgola_di_troppo_non_autorizza_il_login_vuoto(monkeypatch):
    """`10013846026,` non deve autorizzare un account senza login."""
    mod = _modulo(monkeypatch, login="10013846026,", server="MetaQuotes-Demo,")
    assert "" not in mod.LOGIN_ATTESI, mod.LOGIN_ATTESI
    assert "" not in mod.SERVER_ATTESI, mod.SERVER_ATTESI
