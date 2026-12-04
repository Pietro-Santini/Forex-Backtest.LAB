"""RICHIESTO dal proprietario (3 dicembre 2026 notte): break-even e trailing automatici,
veri e funzionanti, con soglia NON fissa (basata su 1R di rischio e sulla struttura, mai una
percentuale del target) e trailing che segue la struttura ICT (mai una distanza fissa in
pip, mai all'indietro). Nessuna prova usa la rete: le funzioni sono pure.

PARTE AGGIUNTA IL 4 DICEMBRE 2026 - MISURATO sui dati del 3 dicembre (9.075 giri dello
stesso giorno, 19 decisioni "rifiutato" nel log del loop, `controllo_posizioni_eventi.json`
a `[]` alle 23:35): una decisione di break-even/trailing RIFIUTATA dal ponte diventava
invisibile, per due cause distinte - `salva()` riscriveva il file eventi con i soli eventi
nuovi del giro (spesso zero), e `main()` stampava il motivo troncato a 150 caratteri. Qui si
misura che il rifiuto lasci invece una riga leggibile nel file del giorno, e che un solo
interruttore non spenga entrambe le cure.
"""
from __future__ import annotations

import json
import sys

import pytest
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import controllo_posizioni_live as cpl  # noqa: E402
import controllo_posizioni_loop as cpl_loop  # noqa: E402


def _buy(price_open=100.0, sl=99.0, price_current=100.0):
    return {"ticket": 1, "symbol": "XAUUSD", "side": "BUY",
            "price_open": price_open, "sl": sl, "price_current": price_current}


def _sell(price_open=100.0, sl=101.0, price_current=100.0):
    return {"ticket": 2, "symbol": "XAUUSD", "side": "SELL",
            "price_open": price_open, "sl": sl, "price_current": price_current}


def _struttura(invalidata=False, riferimento=None):
    return {"invalidata": invalidata, "riferimento": riferimento}


# ===================== distanza_r / progresso_r =====================

def test_distanza_r_none_senza_sl_dichiarato():
    assert cpl.distanza_r({"price_open": 100.0, "sl": None}) is None
    assert cpl.distanza_r({"price_open": 100.0, "sl": 0}) is None


def test_distanza_r_valore_assoluto():
    assert cpl.distanza_r(_buy(price_open=100.0, sl=99.0)) == 1.0
    assert cpl.distanza_r(_sell(price_open=100.0, sl=101.0)) == 1.0


def test_progresso_r_buy_a_favore():
    pos = _buy(price_open=100.0, sl=99.0, price_current=101.0)
    assert cpl.progresso_r(pos) == 1.0


def test_progresso_r_sell_a_favore():
    pos = _sell(price_open=100.0, sl=101.0, price_current=99.0)
    assert cpl.progresso_r(pos) == 1.0


def test_progresso_r_contro_e_negativo():
    pos = _buy(price_open=100.0, sl=99.0, price_current=99.5)
    assert cpl.progresso_r(pos) == -0.5


def test_progresso_r_none_senza_r():
    assert cpl.progresso_r({"price_open": 100.0, "sl": None, "price_current": 101.0,
                            "side": "BUY"}) is None


# ===================== decidi_breakeven =====================

def test_breakeven_nessuna_azione_sotto_soglia_1r():
    pos = _buy(price_open=100.0, sl=99.0, price_current=100.5)  # 0.5R
    assert cpl.decidi_breakeven(pos, _struttura(), pip=0.1) is None


def test_breakeven_nessuna_azione_se_struttura_non_confermata():
    pos = _buy(price_open=100.0, sl=99.0, price_current=102.0)  # 2R
    assert cpl.decidi_breakeven(pos, _struttura(invalidata=True), pip=0.1) is None
    assert cpl.decidi_breakeven(pos, _struttura(invalidata=None), pip=0.1) is None


def test_breakeven_scatta_a_1r_buy_con_margine_a_favore():
    pos = _buy(price_open=100.0, sl=99.0, price_current=101.0)  # esattamente 1R
    azione = cpl.decidi_breakeven(pos, _struttura(invalidata=False), pip=0.1)
    assert azione is not None
    assert azione["nuovo_sl"] > 100.0  # mai contro: margine a favore, non all'entrata esatta


def test_breakeven_scatta_a_1r_sell_con_margine_a_favore():
    pos = _sell(price_open=100.0, sl=101.0, price_current=99.0)  # esattamente 1R
    azione = cpl.decidi_breakeven(pos, _struttura(invalidata=False), pip=0.1)
    assert azione is not None
    assert azione["nuovo_sl"] < 100.0


def test_breakeven_nessuna_azione_se_sl_gia_oltre_il_pareggio():
    pos = _buy(price_open=100.0, sl=100.5, price_current=102.0)  # 2R ma SL gia' oltre
    assert cpl.decidi_breakeven(pos, _struttura(invalidata=False), pip=0.1) is None


# ===================== decidi_trailing =====================

def test_trailing_nessuna_azione_se_non_ancora_in_pareggio():
    pos = _buy(price_open=100.0, sl=99.0, price_current=101.0)  # SL ancora sotto l'entrata
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=100.5), pip=0.1)
    assert azione is None


def test_trailing_segue_la_struttura_buy():
    pos = _buy(price_open=100.0, sl=100.1, price_current=102.0)  # gia' in pareggio
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=101.0), pip=0.1)
    assert azione is not None
    assert azione["nuovo_sl"] < 101.0  # margine di 0,1 pip, mai oltre il riferimento
    assert azione["nuovo_sl"] > pos["sl"]  # solo avanti, mai all'indietro


def test_trailing_segue_la_struttura_sell():
    pos = _sell(price_open=100.0, sl=99.9, price_current=98.0)  # gia' in pareggio
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=99.0), pip=0.1)
    assert azione is not None
    assert azione["nuovo_sl"] > 99.0
    assert azione["nuovo_sl"] < pos["sl"]


def test_trailing_non_arretra_mai_lo_stop():
    pos = _buy(price_open=100.0, sl=101.0, price_current=101.5)  # SL gia' avanti al riferimento
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=100.8), pip=0.1)
    assert azione is None


def test_trailing_nessuna_azione_senza_riferimento():
    pos = _buy(price_open=100.0, sl=100.1, price_current=102.0)
    assert cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=None), pip=0.1) is None


def test_trailing_nessuna_azione_se_struttura_non_confermata():
    pos = _buy(price_open=100.0, sl=100.1, price_current=102.0)
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=True, riferimento=101.0), pip=0.1)
    assert azione is None
# ===================== GIORNALE DEL GIORNO: IL RIFIUTO RESTA LEGGIBILE =====================
# MISURATO (3 dicembre 2026): la decisione di break-even/trailing rifiutata dal ponte non
# lasciava traccia. Due cause distinte e misurate, due cure in controllo_posizioni_live.py:
# il file eventi del giorno in accumulo (controllo_posizioni_eventi_YYYY-MM-DD.json) e il
# motivo stampato intero (riga_evento, al posto del troncamento ``motivo[:150]``).

ORA = 1_800_000_000          # 15 gennaio 2027, istante fisso come negli altri banchi
GIORNO = "2027-01-15"
HEALTH = {"status": "ok", "mt5_account": {"server": "MetaQuotes-Demo"}}
ACCOUNT = {"login": "10013846026", "server": "MetaQuotes-Demo",
           "trade_mode": 0, "reale": False, "balance": 10000.0}


def _candele_m1(rotta: bool) -> list[dict]:
    """Serie M1 a manuale: 40 candele complete, l'ultima chiude sotto il minimo (BUY)."""
    base = ORA - 60 * 60
    out = []
    for i in range(40):
        h, low, close = 101.0, 100.0, 100.5
        if rotta and i == 39:
            h, low, close = 99.6, 99.2, 99.3
        out.append({"t": base + 60 * i, "h": h, "l": low, "c": close})
    return out


def _pos_be(ticket=4242, sl=1900.0, price_current=1920.0, profit=8.0):
    """BUY a +1.0R esatto (entrata 1910, stop 1900, prezzo 1920), struttura che regge:
    decidi_breakeven ha tutto quello che chiede."""
    return {"ticket": ticket, "symbol": "XAUUSD", "side": "BUY", "type": 0,
            "sl": sl, "tp": 1920.0, "price_open": 1910.0, "price_current": price_current,
            "profit": profit, "swap": 0.0, "commission": 0.0}


def _pos_rotta(ticket=4243, profit=12.5):
    """BUY con la struttura rotta e in profitto: la regola 14 la fa chiudere."""
    return {"ticket": ticket, "symbol": "XAUUSD", "side": "BUY", "type": 0,
            "sl": 99.0, "tp": 102.0, "price_open": 100.0, "price_current": 100.5,
            "profit": profit, "swap": 0.0, "commission": 0.0}


def _pos_regge(ticket=4244, profit=5.0):
    """BUY a +1.0R con la struttura che regge: break-even, mai chiusura."""
    return {"ticket": ticket, "symbol": "EURUSD", "side": "BUY", "type": 0,
            "sl": 99.0, "tp": 102.0, "price_open": 100.0, "price_current": 101.0,
            "profit": profit, "swap": 0.0, "commission": 0.0}


def _interruttore_stop(monkeypatch, acceso: bool):
    """Accende/spegne il secondo interruttore (FBL_STOP_AUTOMATICO).

    Guardia di compatibilita': prima del 4 dicembre 2026 il modulo aveva un SOLO
    interruttore, quindi l'attributo non esisteva e le prove qui cadevano sul
    comportamento (lo stop si spostava lo stesso) invece che su un attributo mancante.
    """
    if hasattr(cpl, "STOP_ABILITATO"):
        monkeypatch.setattr(cpl, "STOP_ABILITATO", acceso)


def _prepara(monkeypatch, tmp_path, posizioni, rotta_asset=None, post=None):
    """Giro completo SENZA rete: posizioni e candele finte. Restituisce fetch, fetch_post,
    chiamate. Le azioni decise arrivano dalle candele vere, non da una valuta_struttura
    finta: si misura il comportamento, non una stringa nel codice."""
    monkeypatch.setattr(cpl, "RISULTATI", tmp_path)
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(cpl, "ABILITATO", True)
    _interruttore_stop(monkeypatch, True)
    monkeypatch.setattr(cpl, "MAX_CHIUSURE", 20)
    monkeypatch.setattr(cpl, "FINESTRA", 20)
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: (list(posizioni), None, {}))
    monkeypatch.setattr(cpl, "carica_convenzioni",
                        lambda: {"pip_size_dichiarati": {"XAUUSD": 0.1, "EURUSD": 0.0001}})

    def leggi_m1(asset, conv):
        # La struttura e' misurata sulle candele finte: rotta solo per l'asset detto.
        rotta = (asset == rotta_asset)
        return {"candele": _candele_m1(rotta), "utc_offset_seconds_applied": 7200}, None

    monkeypatch.setattr(cpl, "leggi_m1", leggi_m1)

    def fetch(url):
        if url.endswith("/health"):
            return HEALTH
        if url.endswith("/account"):
            return ACCOUNT
        raise AssertionError(f"GET non previsto: {url}")

    chiamate = []

    def fetch_post(url, corpo):
        chiamate.append((url, corpo))
        if post is not None:
            return post(url, corpo)
        if url == cpl.URL_MODIFY:
            return {"http": 200, "corpo": {"ticket": corpo.get("ticket"),
                                          "sl": corpo.get("sl")}}
        risultati = [{"ticket": t, "ok": True, "retcode": 10009} for t in corpo["tickets"]]
        return {"http": 200, "corpo": {"risultati": risultati, "chiusi": len(risultati),
                                       "falliti": 0}}

    return fetch, fetch_post, chiamate


def test_modify_rifiutata_dal_ponte_resta_leggibile_nel_file_del_giorno(monkeypatch, tmp_path):
    """Il ponte risponde HTTP 400 a /order/modify: la decisione di break-even deve restare
    scritta, con il motivo intero e il codice HTTP, nel file eventi del giorno."""
    rifiuto = {"http": 400, "corpo": {"detail": "invalid stops: stop troppo vicino al mercato"}}
    fetch, post, chiamate = _prepara(monkeypatch, tmp_path, [_pos_be()],
                                     post=lambda u, c: rifiuto)
    r = cpl.corsa(fetch, post, ORA)

    assert [c[0] for c in chiamate] == [cpl.URL_MODIFY], "il break-even prova a spostare lo stop"
    assert any(e["azione"] == "rifiutato" for e in r["eventi"])

    file_giorno = tmp_path / f"controllo_posizioni_eventi_{GIORNO}.json"
    assert file_giorno.exists(), "la decisione rifiutata non ha lasciato nessun file del giorno"
    eventi = json.loads(file_giorno.read_text(encoding="utf-8"))
    rifiutati = [e for e in eventi if e["azione"] == "rifiutato"]
    assert len(rifiutati) == 1, "una sola riga rifiutata, ma leggibile: " + json.dumps(eventi, ensure_ascii=False)
    riga = rifiutati[0]
    # Codice HTTP e testo della risposta: senza questi due dati non si puo' dire se il
    # rifiuto fosse un errore del ponte o una regola del broker.
    assert "HTTP 400" in riga["esito"], riga["esito"]
    assert "invalid stops" in riga["esito"], riga["esito"]
    # Motivo completo, non il troncamento a 150 caratteri: la regola scelta si legge per
    # intero, altrimenti non si sa quale stop fosse stato rifiutato e perche'.
    assert "break-even" in riga["motivo"]
    assert "non una percentuale fissa del target" in riga["motivo"], riga["motivo"]
    assert len(riga["motivo"]) > 150
    assert riga["ticket"] == 4242


def test_i_rifiuti_di_giri_diversi_si_accumulano_nello_stesso_file_del_giorno(monkeypatch, tmp_path):
    """Un secondo giro, un altro ticket, lo stesso rifiuto: il file del giorno deve contenere
    TUTTE le azioni del giorno, non solo quelle dell'ultimo giro (misurato 3 dicembre 2026:
    `controllo_posizioni_eventi.json` era `[]` alle 23:35 dopo 9.075 giri)."""
    rifiuto = {"http": 400, "corpo": {"detail": "invalid stops"}}
    fetch, post, chiamate = _prepara(monkeypatch, tmp_path, [_pos_be(4242)],
                                     post=lambda u, c: rifiuto)
    primo = cpl.corsa(fetch, post, ORA)
    # Secondo giro dello stesso giorno, ticket diverso: stessa struttura, stessa cura.
    fetch2, post2, _ = _prepara(monkeypatch, tmp_path, [_pos_be(4243, sl=1905.0)],
                                post=lambda u, c: rifiuto)
    secondo = cpl.corsa(fetch2, post2, ORA + 120)
    assert primo["nuovi_eventi"] >= 1 and secondo["nuovi_eventi"] >= 1

    eventi = json.loads((tmp_path / f"controllo_posizioni_eventi_{GIORNO}.json").read_text(encoding="utf-8"))
    rifiutati = [e for e in eventi if e["azione"] == "rifiutato"]
    assert {e["ticket"] for e in rifiutati} == {4242, 4243}, eventi
    # Il primo rifiuto non viene cancellato dal secondo giro: e' la cura, misurata sui dati.


def test_interruttore_stop_spento_propone_ma_non_agisce_la_chiusura_resta_attiva(monkeypatch, tmp_path):
    """Due interruttori distinti (4 dicembre 2026): spento quello del break-even, la cura
    viene PROPOSTA e non inviata, mentre la chiusura anticipata - altro interruttore - continua
    a funzionare. Prima del 4 dicembre uno spento valeva per tutti e due."""
    fetch, post, chiamate = _prepara(monkeypatch, tmp_path, [_pos_rotta(), _pos_regge()],
                                     rotta_asset="XAUUSD",
                                     post=lambda u, c: {"http": 400, "corpo": {"detail": "rifiutato"}})
    monkeypatch.setattr(cpl, "ABILITATO", True)
    _interruttore_stop(monkeypatch, False)
    r = cpl.corsa(fetch, post, ORA)

    # La chiusura sulla struttura rotta parte (interruttore chiusura acceso)...
    chiuse = [c for c in chiamate if c[0] == cpl.URL_CLOSE_BATCH]
    assert len(chiuse) == 1 and chiuse[0][1]["tickets"] == [4243]
    # ...e NESSUNO spostamento di stop viene inviato: solo la proposta scritta.
    assert not [c for c in chiamate if c[0] == cpl.URL_MODIFY], chiamate
    be = [e for e in r["eventi"] if e["ticket"] == 4244 and e["azione"] == "proposta"]
    assert be, [e["azione"] for e in r["eventi"]]
    assert "FBL_STOP_AUTOMATICO" in be[0]["esito"], be[0]["esito"]
    assert "break-even" in be[0]["motivo"], be[0]["motivo"]
    # E la proposta resta scritta nel file del giorno, non sparisce con il giro.
    eventi = json.loads((tmp_path / f"controllo_posizioni_eventi_{GIORNO}.json").read_text(encoding="utf-8"))
    assert any(e["ticket"] == 4244 and e["azione"] == "proposta" for e in eventi)


def test_interruttore_stop_acceso_invia_il_break_even_con_il_codice_http(monkeypatch, tmp_path):
    """Il secondo interruttore, acceso, fa arrivare davvero al ponte lo spostamento di stop:
    senza questa prova la cura del 4 dicembre non sarebbe misurabile dall'altro verso."""
    fetch, post, chiamate = _prepara(monkeypatch, tmp_path, [_pos_be()])
    r = cpl.corsa(fetch, post, ORA)
    assert [c[0] for c in chiamate] == [cpl.URL_MODIFY]
    assert chiamate[0][1] == {"ticket": 4242, "sl": pytest.approx(1910.01)}
    assert [e["azione"] for e in r["eventi"] if e["ticket"] == 4242
            and e["azione"] == "break_even"] == ["break_even"]


# ===================== CHIUSURA SU INVALIDAZIONE MISURATA (4 dicembre 2026) =====================
# PRECISAZIONE TESTUALE DEL PROPRIETARIO (4 dicembre 2026): «è l'analista che decide come
# interpretare, io ti sto dando spunti su come deve ragionare le chiusure e gli spostamenti,
# comunque sì chiudi in generale se la struttura è rotta e si sta invalidando».
# La vecchia regola §14 "mai in perdita" e' superata per il caso INVALIDATO CON MISURA:
# la perdita e' ammessa, ma il motivo deve portare i numeri e la decisione dell'analista.

def test_chiusura_in_perdita_con_invalidazione_misurata_arriva_al_ponte(monkeypatch, tmp_path):
    """(b) struttura rotta + P/L negativo: chiude, e il motivo scritto e' numerico."""
    pos = _pos_rotta(ticket=4245, profit=-6.0)
    fetch, post, chiamate = _prepara(monkeypatch, tmp_path, [pos], rotta_asset="XAUUSD")
    r = cpl.corsa(fetch, post, ORA)

    chiuse = [c for c in chiamate if c[0] == cpl.URL_CLOSE_BATCH]
    assert len(chiuse) == 1 and chiuse[0][1]["tickets"] == [4245], chiamate
    motivo = chiuse[0][1]["motivo"]
    for atteso in ("struttura rotta e in invalidazione - decisione analista",
                   "livello rotto 100", "chiusura ultima candela 99.3",
                   "0.1 pip", "-6.00 EUR"):
        assert atteso in motivo, f"manca {atteso!r} nel motivo: {motivo}"
    assert any(e["ticket"] == 4245 and e["azione"] == "chiuso" for e in r["eventi"])


def test_struttura_intatta_non_chiude_nemmeno_con_profitto(monkeypatch, tmp_path):
    """(c) la regola predefinita resta "solo in profitto": struttura che regge -> osservato,
    nessun POST di chiusura anche con profitto e interruttore acceso."""
    pos = _pos_rotta(ticket=4246, profit=8.0)
    fetch, post, chiamate = _prepara(monkeypatch, tmp_path, [pos], rotta_asset=None)
    r = cpl.corsa(fetch, post, ORA)

    assert not [c for c in chiamate if c[0] == cpl.URL_CLOSE_BATCH], chiamate
    assert any(e["ticket"] == 4246 and e["azione"] == "osservato" for e in r["eventi"])


# ===================== FBL_STOP_AUTOMATICO IN PRODUZIONE =====================
# MISURATO il 4 dicembre 2026 con grep su app.html: fblBotDati() salva
# generale.chiusuraAutomatica (riga ~43521) e sessioni.finestraMinuti (~43527), ma NON salva
# generale.breakEvenTrailing. Il loop imposta FBL_STOP_AUTOMATICO=1 di default: con il pannello
# attuale gli spostamenti di stop arrivano davvero al ponte (33 SL sull'argento nella 2.2.179).

def test_stop_automatico_resta_acceso_con_il_pannello_attuale():
    pannello_attuale = {
        "generale": {"chiusuraAutomatica": True, "chiudiPrimaSessione": False},
        "sessioni": {"finestraMinuti": 1},
    }
    env = cpl_loop.env_da_impostazioni_py(pannello_attuale, {})
    assert env["FBL_STOP_AUTOMATICO"] == "1"
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"
