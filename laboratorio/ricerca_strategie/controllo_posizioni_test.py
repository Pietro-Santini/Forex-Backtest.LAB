"""Prove di comportamento per la regola 14 (chiusura solo demo e solo in profitto).

Nessuna prova usa la rete: /health, /account, /positions, /history e /order/close
sono sostituiti. Le prove verificate "rosse" con le guardie disattivate sono
contrassegnate nel test: se togli demo_ok, il controllo del profitto o
l'interruttore, falliscono.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import controllo_posizioni_live as cpl  # noqa: E402


HEALTH = {"status": "ok", "mt5_account": {"server": "MetaQuotes-Demo"}}
ACCOUNT = {
    "login": "10013846026", "server": "MetaQuotes-Demo",
    "trade_mode": 0, "reale": False, "balance": 10000.0,
}
POS = {
    "ticket": 555111, "symbol": "XAUUSD", "type": 0,
    "profit": 12.5, "swap": 0.0, "commission": 0.0,
}
ORA = 1_800_000_000  # istante fisso per tutte le prove


def candele(rottura: bool, lato: str = "buy") -> list[dict]:
    """Serie M1 a manuale: 40 candele complete, 20 di range 100-101."""
    out = []
    base = ORA - 60 * 60
    for i in range(40):
        if lato == "buy":
            h, low, close = 101.0, 100.0, 100.5
            if rottura and i == 39:
                h, low, close = 99.6, 99.2, 99.3
        else:
            h, low, close = 101.0, 100.0, 100.5
            if rottura and i == 39:
                h, low, close = 101.8, 101.4, 101.7
        out.append({"t": base + 60 * i, "h": h, "l": low, "c": close})
    return out


def prepara(monkeypatch, tmp_path, pos=None, m1=None, abilitato=False, post=None):
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(cpl, "ABILITATO", abilitato)
    monkeypatch.setattr(cpl, "MAX_CHIUSURE", 20)
    monkeypatch.setattr(cpl, "FINESTRA", 20)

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
        return {"http": 200, "corpo": {"ticket": corpo["ticket"], "retcode": 10009}}

    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: ([pos or POS], None, {}))
    monkeypatch.setattr(cpl, "carica_convenzioni",
                        lambda: {"pip_size_dichiarati": {"XAUUSD": 0.1}})
    monkeypatch.setattr(cpl, "leggi_m1",
                        lambda asset, conv: (m1 if m1 is not None
                                             else {"candele": candele(True), "utc_offset_seconds_applied": 7200}, None))
    return fetch, fetch_post, chiamate


# --- demo fail-closed ------------------------------------------------------

def test_conto_reale_blocca():
    ok, motivi = cpl.demo_ok(HEALTH, dict(ACCOUNT, reale=True))
    assert not ok and any("reale" in m for m in motivi)


def test_trade_mode_diverso_da_zero_blocca():
    ok, motivi = cpl.demo_ok(HEALTH, dict(ACCOUNT, trade_mode=1))
    assert not ok and any("trade_mode" in m for m in motivi)


def test_login_diverso_blocca():
    ok, motivi = cpl.demo_ok(HEALTH, dict(ACCOUNT, login="999999"))
    assert not ok and any("login" in m for m in motivi)


def test_demo_dichiarata_passa():
    ok, motivi = cpl.demo_ok(HEALTH, ACCOUNT)
    assert ok and motivi == []


# --- struttura misurata ----------------------------------------------------

def test_candele_in_formazione_escluse():
    complete = cpl.candele_complete(candele(True), ORA)
    assert len(complete) == 40


def test_candela_corrente_non_e_completa():
    c = candele(True)[-1].copy()
    c["t"] = ORA - 10
    assert all(x["t"] != c["t"] for x in cpl.candele_complete(candele(True) + [c], ORA))


def test_buy_invalidato_su_serie_nota():
    v = cpl.valuta_struttura(POS, candele(True), pip=0.1, ora_ts=ORA)
    assert v["invalidata"] is True
    assert v["riferimento"] == pytest.approx(100.0)
    assert v["chiusura_ultima"] == pytest.approx(99.3)


def test_buy_non_invalidato_su_serie_laterale():
    v = cpl.valuta_struttura(POS, candele(False), pip=0.1, ora_ts=ORA)
    assert v["invalidata"] is False
    assert "non raggiunta" in v["motivo"]


def test_sell_invalidato_simmetrico():
    pos = dict(POS, type=1)
    v = cpl.valuta_struttura(pos, candele(True, "sell"), pip=0.1, ora_ts=ORA)
    assert v["invalidata"] is True
    assert v["riferimento"] == pytest.approx(101.0)


def test_dati_insufficienti_non_inventano():
    v = cpl.valuta_struttura(POS, candele(True)[:5], pip=0.1, ora_ts=ORA)
    assert v["invalidata"] is None
    assert "dato non disponibile" in v["motivo"]


def test_lato_letto_dal_campo_side_del_ponte():
    assert cpl.lato_posizione({"side": "SELL"}) == "sell"
    assert cpl.lato_posizione({"side": "BUY", "type": 1}) == "buy"
    v = cpl.valuta_struttura({"side": "SELL"}, candele(True, "sell"), pip=0.1, ora_ts=ORA)
    assert v["invalidata"] is True and v["lato"] == "sell"


def test_lato_sconosciuto_blocca():
    v = cpl.valuta_struttura(dict(POS, type="qualcosa"), candele(True), pip=0.1, ora_ts=ORA)
    assert v["invalidata"] is None and "lato" in v["motivo"]


# --- decisione (rosso se si tolgono le guardie) ---------------------------

def test_conto_non_demo_rifiuta_anche_in_profitto():
    d = cpl.decidi(50.0, {"invalidata": True, "motivo": "rotta"}, False, True, 5)
    assert d["azione"] == "rifiutato"


def test_perdita_vieta_chiusura_ancora_se_invalidata():
    d = cpl.decidi(-3.0, {"invalidata": True, "motivo": "rotta"}, True, True, 5)
    assert d["azione"] == "proposta" and "VIETA" in d["motivo"]


def test_profitto_senza_invalidazione_non_chiude():
    d = cpl.decidi(5.0, {"invalidata": False, "motivo": "regge"}, True, True, 5)
    assert d["azione"] == "osservato"


def test_profitto_invalidazione_interruttore_spento_solo_proposta():
    d = cpl.decidi(5.0, {"invalidata": True, "motivo": "rotta"}, True, False, 5)
    assert d["azione"] == "proposta" and "FBL_CHIUSURA_AUTOMATICA" in d["motivo"]


def test_tetto_giornaliero_blocca():
    d = cpl.decidi(5.0, {"invalidata": True, "motivo": "rotta"}, True, True, 0)
    assert d["azione"] == "proposta" and "tetto" in d["motivo"]


def test_tutte_condizioni_vere_autorizzano():
    d = cpl.decidi(5.0, {"invalidata": True, "motivo": "rotta"}, True, True, 3)
    assert d["azione"] == "da_chiudere"


def test_post_close_rifiutata_senza_interruttore():
    with pytest.raises(RuntimeError):
        cpl.post_close(lambda url, corpo: {"http": 200}, 1, False)


# --- corsa completa --------------------------------------------------------

def test_corsa_modalita_proposta_zero_post(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=False)
    r = cpl.corsa(fetch, post, ORA)
    assert r["demo"] is True and r["posizioni_viste"] == 1
    assert chiamate == [] and r["chiusure_inviate"] == 0
    assert any(e["azione"] == "proposta" for e in r["eventi"])
    assert (tmp_path / "eventi.md").exists()


def test_corsa_chiusura_demo_in_profitto_invia_un_post(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    r = cpl.corsa(fetch, post, ORA)
    assert len(chiamate) == 1
    assert chiamate[0][0] == cpl.URL_CLOSE
    corpo = chiamate[0][1]
    assert corpo["ticket"] == POS["ticket"]
    # Il MOTIVO dichiarato viaggia con la chiusura (richiesta R53 del proprietario): al ponte
    # serve per dire nel Trade Journal perché la posizione è stata chiusa, al posto di "EA".
    assert corpo.get("motivo"), "la chiusura deve dichiarare il motivo: " + json.dumps(corpo, ensure_ascii=False)
    assert "struttura rotta" in corpo["motivo"]
    assert "P/L netto" in corpo["motivo"]
    assert any(e["azione"] == "chiuso" for e in r["eventi"])
    assert json.loads((tmp_path / "stato.json").read_text(encoding="utf-8"))["chiusure"]["2027-01-15"] == 1


def test_corsa_conto_reale_zero_post(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    account_reale = dict(ACCOUNT, reale=True)
    def fetch_reale(url):
        if url.endswith("/health"):
            return HEALTH
        return account_reale
    r = cpl.corsa(fetch_reale, post, ORA)
    assert chiamate == [] and r["demo"] is False
    assert any(e["azione"] == "rifiutato" for e in r["eventi"])


def test_corsa_seconda_esecuzione_non_duplica_eventi(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=False)
    prima = cpl.corsa(fetch, post, ORA)
    seconda = cpl.corsa(fetch, post, ORA)
    assert prima["nuovi_eventi"] == 1 and seconda["nuovi_eventi"] == 0
    assert len(chiamate) == 0


def test_corsa_http_errore_registra_rifiuto(monkeypatch, tmp_path):
    def errore(url, corpo):
        return {"http": 500, "corpo": {"detail": "errore ponte"}}
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True, post=errore)
    r = cpl.corsa(fetch, post, ORA)
    assert len(chiamate) == 1
    assert any(e["azione"] == "rifiutato" and "HTTP 500" in e["esito"] for e in r["eventi"])


def test_http_200_con_retcode_fallito_non_e_chiusura(monkeypatch, tmp_path):
    def risposta_finta(url, corpo):
        return {"http": 200, "corpo": {"retcode": 10013}}
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True, post=risposta_finta)
    r = cpl.corsa(fetch, post, ORA)
    assert len(chiamate) == 1
    assert any(e["azione"] == "rifiutato" and "10013" in e["esito"] for e in r["eventi"])


def test_corsa_dati_history_mancanti_solo_osservato(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    monkeypatch.setattr(cpl, "leggi_m1", lambda asset, conv: (None, "GET /history: HTTP 500"))
    r = cpl.corsa(fetch, post, ORA)
    assert chiamate == []
    assert any(e["azione"] == "osservato" and "HTTP 500" in e["motivo"] for e in r["eventi"])
