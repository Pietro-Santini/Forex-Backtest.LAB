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
from datetime import datetime, timezone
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


# ===================== CHIUSURA ANTICIPATA PRIMA DEL CAMBIO SESSIONE =====================
# RICHIESTO DAL PROPRIETARIO (1 dicembre 2026, notte): analizzare la posizione (profitto,
# distanza dal target) prima del cambio sessione (Sydney/Tokyo/Londra/NewYork) e decidere se
# chiuderla in anticipo. Regola scelta: "sempre a favore, mai a sfavore" - si chiude SOLO se
# gia' in profitto e gia' oltre il 60% della strada verso il take profit; mai in perdita, mai
# su una posizione lontana dal target.

def test_progresso_verso_target_buy_a_meta_strada():
    pos = {"price_open": 100.0, "price_current": 105.0, "tp": 110.0}
    assert cpl.progresso_verso_target(pos) == pytest.approx(0.5)


def test_progresso_verso_target_senza_tp_e_none():
    assert cpl.progresso_verso_target({"price_open": 100.0, "price_current": 105.0, "tp": None}) is None
    assert cpl.progresso_verso_target({"price_open": 100.0, "price_current": 105.0}) is None


def test_progresso_verso_target_dati_non_numerici_e_none():
    assert cpl.progresso_verso_target({"price_open": "x", "price_current": 105.0, "tp": 110.0}) is None


def test_vicino_cambio_sessione_dentro_la_finestra():
    # Londra chiude alle 17:00 UTC nelle fasce di default: 16:50 e' a 10 minuti.
    ora_16_50 = int(datetime(2026, 12, 1, 16, 50, tzinfo=timezone.utc).timestamp())
    vicino, motivo = cpl.vicino_cambio_sessione(ora_16_50, finestra_minuti=15)
    assert vicino is True
    assert "londra" in motivo


def test_vicino_cambio_sessione_fuori_dalla_finestra():
    ora_12_00 = int(datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc).timestamp())
    vicino, motivo = cpl.vicino_cambio_sessione(ora_12_00, finestra_minuti=15)
    assert vicino is False


def test_vicino_cambio_sessione_usa_le_fasce_del_pannello_non_i_default():
    sessioni = {"londra": "09:00-10:00", "finestraMinuti": 15}
    ora_09_58 = int(datetime(2026, 12, 1, 9, 58, tzinfo=timezone.utc).timestamp())
    vicino, motivo = cpl.vicino_cambio_sessione(ora_09_58, sessioni, finestra_minuti=5)
    assert vicino is True
    ora_09_30 = int(datetime(2026, 12, 1, 9, 30, tzinfo=timezone.utc).timestamp())
    vicino2, _ = cpl.vicino_cambio_sessione(ora_09_30, sessioni, finestra_minuti=5)
    assert vicino2 is False, "le fasce del pannello sostituiscono quelle standard, non si sommano"


def test_vicino_cambio_sessione_orario_scritto_male_non_blocca_le_altre():
    sessioni = {"rotta": "non-un-orario", "londra": "09:00-17:00", "finestraMinuti": 15}
    ora = int(datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc).timestamp())
    vicino, motivo = cpl.vicino_cambio_sessione(ora, sessioni, finestra_minuti=15)
    assert vicino is True
    assert "londra" in motivo


def _struttura_regge():
    return {"invalidata": False, "motivo": "struttura regge: prova"}


def test_decidi_chiude_in_anticipo_se_in_profitto_vicino_al_target_e_sessione_vicina():
    r = cpl.decidi(50.0, _struttura_regge(), True, True, 10,
                   vicino_sessione=True, progresso_target=0.75, chiudi_prima_sessione=True)
    assert r["azione"] == "da_chiudere"
    assert "cambio sessione" in r["motivo"]


def test_decidi_non_chiude_in_anticipo_se_lontano_dal_target():
    r = cpl.decidi(50.0, _struttura_regge(), True, True, 10,
                   vicino_sessione=True, progresso_target=0.3, chiudi_prima_sessione=True)
    assert r["azione"] == "osservato"


def test_decidi_non_chiude_in_anticipo_se_non_vicino_a_un_cambio_sessione():
    r = cpl.decidi(50.0, _struttura_regge(), True, True, 10,
                   vicino_sessione=False, progresso_target=0.9, chiudi_prima_sessione=True)
    assert r["azione"] == "osservato"


def test_decidi_non_chiude_in_anticipo_se_interruttore_pannello_spento():
    r = cpl.decidi(50.0, _struttura_regge(), True, True, 10,
                   vicino_sessione=True, progresso_target=0.9, chiudi_prima_sessione=False)
    assert r["azione"] == "osservato"


def test_decidi_non_chiude_in_anticipo_in_perdita_mai_a_sfavore():
    r = cpl.decidi(-10.0, _struttura_regge(), True, True, 10,
                   vicino_sessione=True, progresso_target=0.9, chiudi_prima_sessione=True)
    assert r["azione"] == "osservato", "regola 14: mai chiusura in perdita, nemmeno per sessione"


def test_decidi_cambio_sessione_rispetta_interruttore_globale_e_tetto():
    r = cpl.decidi(50.0, _struttura_regge(), True, False, 10,
                   vicino_sessione=True, progresso_target=0.9, chiudi_prima_sessione=True)
    assert r["azione"] == "proposta"
    assert "FBL_CHIUSURA_AUTOMATICA" in r["motivo"]
    r2 = cpl.decidi(50.0, _struttura_regge(), True, True, 0,
                    vicino_sessione=True, progresso_target=0.9, chiudi_prima_sessione=True)
    assert r2["azione"] == "proposta"
    assert "tetto giornaliero" in r2["motivo"]


def test_decidi_struttura_rotta_vince_sempre_sul_cambio_sessione():
    """Se la struttura e' gia' rotta, la decisione (e il motivo) restano quelli della regola
    14 originale: il cambio sessione e' una ragione IN PIU' per chiudere, mai una in meno."""
    struttura_rotta = {"invalidata": True, "motivo": "rottura misurata"}
    r = cpl.decidi(50.0, struttura_rotta, True, True, 10,
                   vicino_sessione=True, progresso_target=0.1, chiudi_prima_sessione=True)
    assert r["azione"] == "da_chiudere"
    assert "struttura rotta" in r["motivo"]


def test_corsa_chiude_in_anticipo_con_pannello_che_lo_chiede(monkeypatch, tmp_path):
    """Giro completo: il pannello (letto da /impostazioni-bot) chiede chiudiPrimaSessione,
    la posizione e' gia' vicina al target, e siamo dentro la finestra di cambio sessione."""
    pos_vicina_target = dict(POS, price_open=2050.0, price_current=2059.0, tp=2060.0)
    fetch_base, post, chiamate = prepara(monkeypatch, tmp_path, pos=pos_vicina_target, abilitato=True)
    impostazioni = {"ok": True, "dati": {
        "generale": {"chiudiPrimaSessione": True},
        "sessioni": {"londra": "09:00-17:00", "finestraMinuti": 15},
    }}

    def fetch(url):
        if url.endswith("/impostazioni-bot"):
            return impostazioni
        return fetch_base(url)

    monkeypatch.setattr(cpl, "valuta_struttura", lambda *a, **k: _struttura_regge())
    ora_16_55 = int(datetime(2026, 12, 1, 16, 55, tzinfo=timezone.utc).timestamp())
    r = cpl.corsa(fetch, post, ora_16_55)
    assert len(chiamate) == 1
    assert any(e["azione"] == "chiuso" for e in r["eventi"])
    assert any("cambio sessione" in e["motivo"] for e in r["eventi"])
