"""Prove di comportamento per la chiusura automatica su conto demo verificato.

REGOLA 14, aggiornata il 4 dicembre 2026 per precisa decisione del proprietario: la
chiusura in perdita e' AMMESSA quando la struttura e' rotta e in invalidazione MISURATA,
con decisione dell'analista e motivo numerico scritto. La vecchia regola "solo in
profitto" resta il comportamento predefinito per i casi NON invalidati (fail-safe).

Nessuna prova usa la rete: /health, /account, /positions, /history e /order/close
sono sostituiti. Le prove verificate "rosse" con le guardie disattivate sono
contrassegnate nel test: se togli demo_ok, la misura della struttura o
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


def _interruttore_stop(monkeypatch, acceso: bool):
    """Accende/spegne il secondo interruttore (FBL_STOP_AUTOMATICO, 4 dicembre 2026).

    Guardia di compatibilita': prima di quella data il modulo ne aveva UNO solo
    (FBL_CHIUSURA_AUTOMATICA comandava anche gli spostamenti di stop), quindi l'attributo
    non esisteva. Le prove devono cadere sul COMPORTAMENTO (lo stop spostato lo stesso),
    non su un attributo mancante.
    """
    if hasattr(cpl, "STOP_ABILITATO"):
        monkeypatch.setattr(cpl, "STOP_ABILITATO", acceso)


def prepara(monkeypatch, tmp_path, pos=None, m1=None, abilitato=False, post=None,
            stop_abilitato=False):
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    # Il file eventi del giorno si calcola da RISULTATI al momento della scrittura: senza
    # questo spostamento una prova scriverebbe nel raccoglimento vero.
    monkeypatch.setattr(cpl, "RISULTATI", tmp_path)
    monkeypatch.setattr(cpl, "ABILITATO", abilitato)
    _interruttore_stop(monkeypatch, stop_abilitato)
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
        # modify SL: corpo = {ticket, sl}
        if "sl" in corpo and "tickets" not in corpo:
            return {"http": 200, "corpo": {"ok": True, "ticket": corpo.get("ticket"), "sl": corpo.get("sl")}}
        # Forma di /order/close/batch (sempre usata da corsa(), anche per un solo ticket).
        risultati = [{"ticket": t, "ok": True, "retcode": 10009} for t in corpo["tickets"]]
        return {"http": 200, "corpo": {"risultati": risultati, "chiusi": len(risultati), "falliti": 0}}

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


def _struttura_misurata():
    """Rottura MISURata dalle candele, non un semplice flag scritto a mano."""
    return cpl.valuta_struttura(POS, candele(True), pip=0.1, ora_ts=ORA)


# --- decisione (rosso se si tolgono le guardie) ---------------------------

def test_conto_non_demo_rifiuta_anche_in_profitto():
    d = cpl.decidi(50.0, {"invalidata": True, "motivo": "rotta"}, False, True, 5)
    assert d["azione"] == "rifiutato"


def test_perdita_con_invalidazione_misurata_chiude_con_motivo_numerico():
    """(b) Decisione del proprietario (4 dicembre 2026): se la struttura e' rotta e si sta
    invalidando, si chiude ANCHE in perdita, ma il motivo deve portare numeri e la firma
    dell'analista. Misurato prima: questa prova era rossa con la regola 14 vecchia."""
    struttura = _struttura_misurata()
    assert struttura["invalidata"] is True
    d = cpl.decidi(-3.0, struttura, True, True, 5)
    assert d["azione"] == "da_chiudere", d
    motivo = d["motivo"]
    for atteso in ("struttura rotta e in invalidazione - decisione analista",
                   "livello rotto 100", "chiusura ultima candela 99.3",
                   "0.1 pip", "-3.00 EUR"):
        assert atteso in motivo, f"manca {atteso!r} in: {motivo}"
    assert "+-" not in motivo, motivo


def test_perdita_senza_misura_non_chiude_fail_safe():
    """Senza livello, chiusura e soglia numerici non c'e' invalidazione MISURATA: solo
    proposta. E' il ripieghi che impedisce di chiudere in perdita su un flag scritto a mano."""
    d = cpl.decidi(-3.0, {"invalidata": True, "motivo": "rotta"}, True, True, 5)
    assert d["azione"] == "proposta" and "misura" in d["motivo"]


def test_perdita_con_invalidazione_misurata_su_conto_non_demo_non_chiude():
    """La chiusura in perdita resta subordinata al conto demo verificato (fail-closed)."""
    d = cpl.decidi(-3.0, _struttura_misurata(), False, True, 5)
    assert d["azione"] == "rifiutato"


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


# --- 11A+/12A: take profit anticipato vicino al TP (4 dicembre 2026) ------

def test_take_profit_anticipato_vicino_tp_struttura_rotta_chiude_con_motivo_numerico():
    """(1) progresso >=0.6, struttura rotta invalidata misurata, chiusura ON => da_chiudere con numeri."""
    struttura = _struttura_misurata()
    d = cpl.decidi(12.0, struttura, True, True, 5, progresso_target=0.72)
    assert d["azione"] == "da_chiudere", d
    motivo = d["motivo"]
    for atteso in ("72.0%", "60%", "livello rotto 100", "chiusura ultima candela 99.3", "12.00 EUR"):
        assert atteso in motivo, f"manca {atteso!r} in: {motivo}"
    assert "take profit anticipato" in motivo.lower(), motivo


def test_vicino_tp_ma_struttura_ok_non_chiude():
    """(2) struttura ok => non chiude (anche se vicino al TP)."""
    v = cpl.valuta_struttura(POS, candele(False), pip=0.1, ora_ts=ORA)
    assert v["invalidata"] is False
    d = cpl.decidi(12.0, v, True, True, 5, progresso_target=0.85)
    assert d["azione"] == "osservato", d


def test_sotto_soglia_tp_non_chiude_anticipatamente():
    """(3) sotto soglia 60% => non scatta la chiusura anticipata per vicino-TP."""
    v = cpl.valuta_struttura(POS, candele(False), pip=0.1, ora_ts=ORA)
    d = cpl.decidi(12.0, v, True, True, 5, progresso_target=0.40)
    assert d["azione"] == "osservato", d
    # anche con struttura rotta: sotto soglia non deve essere etichettato come take-profit anticipato
    struttura_rotta = _struttura_misurata()
    d2 = cpl.decidi(12.0, struttura_rotta, True, True, 5, progresso_target=0.40)
    assert "take profit anticipato" not in d2["motivo"].lower(), d2


def test_stop_profit_protegge_quando_non_chiude_ma_condizione_vale():
    """(4) se non chiude ma condizione protezione vale, propone/sposta stop profit."""
    struttura = _struttura_misurata()
    pos = dict(POS, side="BUY", price_open=100.0, price_current=100.8, tp=101.0, sl=99.5, profit=8.0)
    # progresso = (100.8-100)/(101-100)=0.8 >= 0.6, struttura rotta misurata
    az = cpl.decidi_stop_profit(pos, struttura, progresso_target=0.8, pip=0.1)
    assert az is not None, "deve proporre stop profit"
    assert az["nuovo_sl"] >= 100.0, az  # almeno break-even
    assert az["nuovo_sl"] > 99.5, az   # migliora rispetto a SL attuale
    assert "stop profit" in az["motivo"].lower(), az["motivo"]
    for atteso in ("80.0%", "60%", "livello rotto", "chiusura ultima candela"):
        assert atteso in az["motivo"], f"manca {atteso!r} in: {az['motivo']}"


def test_stop_profit_non_scende_sotto_soglia():
    """Sotto 60% non deve attivare stop profit anticipato per questa regola."""
    struttura = _struttura_misurata()
    pos = dict(POS, side="BUY", price_open=100.0, price_current=100.4, tp=101.0, sl=99.5, profit=4.0)
    az = cpl.decidi_stop_profit(pos, struttura, progresso_target=0.4, pip=0.1)
    assert az is None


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
    # corsa() usa SEMPRE /order/close/batch, anche per un solo ticket (richiesta del
    # proprietario sulla chiusura a blocco): un solo punto di scrittura, non due strade.
    assert chiamate[0][0] == cpl.URL_CLOSE_BATCH
    corpo = chiamate[0][1]
    assert corpo["tickets"] == [POS["ticket"]]
    # Il MOTIVO dichiarato viaggia con la chiusura (richiesta R53 del proprietario): al ponte
    # serve per dire nel Trade Journal perché la posizione è stata chiusa, al posto di "EA".
    assert corpo.get("motivo"), "la chiusura deve dichiarare il motivo: " + json.dumps(corpo, ensure_ascii=False)
    assert "struttura rotta" in corpo["motivo"]
    assert "P/L netto" in corpo["motivo"]
    assert any(e["azione"] == "chiuso" for e in r["eventi"])
    assert json.loads((tmp_path / "stato.json").read_text(encoding="utf-8"))["chiusure"]["2027-01-15"] == 1


def test_corsa_chiude_in_perdita_con_invalidazione_misurata(monkeypatch, tmp_path):
    """(a)+(b) a giro completo: la perdita non blocca la chiusura quando la rottura e'
    misurata sulle candele; il POST viaggia con il motivo numerico scritto."""
    pos_perdente = dict(POS, profit=-4.0)
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, pos=pos_perdente, abilitato=True)
    r = cpl.corsa(fetch, post, ORA)

    assert len(chiamate) == 1 and chiamate[0][0] == cpl.URL_CLOSE_BATCH
    motivo = chiamate[0][1]["motivo"]
    assert "struttura rotta e in invalidazione - decisione analista" in motivo, motivo
    assert "-4.00 EUR" in motivo and "livello rotto" in motivo and "0.1 pip" in motivo
    assert any(e["azione"] == "chiuso" and e["pl_netto_eur"] == -4.0 for e in r["eventi"])


def test_corsa_struttura_intatta_non_chiude(monkeypatch, tmp_path):
    """(c) struttura intatta: nessun POST di chiusura, anche in profitto e con interruttore
    acceso. La chiusura resta una decisione misurata, non un'azione automatica a tempo."""
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True,
                                    m1={"candele": candele(False), "utc_offset_seconds_applied": 7200})
    r = cpl.corsa(fetch, post, ORA)
    assert chiamate == []
    assert any(e["azione"] == "osservato" and "struttura regge" in e["motivo"]
               for e in r["eventi"])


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
        return {"http": 200, "corpo": {"risultati": [
            {"ticket": corpo["tickets"][0], "ok": False, "retcode": 10013,
             "errore": "Ordine rifiutato dal broker (retcode 10013)"}],
            "chiusi": 0, "falliti": 1}}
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


def test_cambio_sessione_solo_prima_non_dopo():
    """(d) N minuti PRIMA del cambio: alle 17:05 UTC la chiusura di Londra (17:00) e'
    gia' passata, quindi non e' un segnale - prima della cura era vero anche dopo."""
    ora_17_05 = int(datetime(2026, 12, 1, 17, 5, tzinfo=timezone.utc).timestamp())
    vicino, motivo = cpl.vicino_cambio_sessione(ora_17_05, finestra_minuti=15)
    assert vicino is False, motivo
    assert "prima" in motivo, motivo


def test_finestra_minuti_e_soglia_progresso_lette_da_un_posto_solo():
    """Le due discipline temporali sono dichiarate nel modulo e lette qui, non riscritte
    dentro la decisione o dentro il giro: il pannello puo' cambiare la finestra, la soglia
    di progresso resta la costante dichiarata (oggi 0,6)."""
    assert cpl.FINESTRA_MINUTI_SESSIONE_DEFAULT == 1
    assert cpl.leggi_finestra_sessione({"finestraMinuti": 1}) == 1
    assert cpl.leggi_finestra_sessione({}) == cpl.FINESTRA_MINUTI_SESSIONE_DEFAULT
    assert cpl.leggi_finestra_sessione({"finestraMinuti": "x"}) == cpl.FINESTRA_MINUTI_SESSIONE_DEFAULT
    assert cpl.SOGLIA_PROGRESSO_SESSIONE == 0.6
    sotto = cpl.decidi(50.0, _struttura_regge(), True, True, 10,
                       vicino_sessione=True, progresso_target=cpl.SOGLIA_PROGRESSO_SESSIONE - 0.01,
                       chiudi_prima_sessione=True)
    sopra = cpl.decidi(50.0, _struttura_regge(), True, True, 10,
                       vicino_sessione=True, progresso_target=cpl.SOGLIA_PROGRESSO_SESSIONE,
                       chiudi_prima_sessione=True)
    assert sotto["azione"] == "osservato" and sopra["azione"] == "da_chiudere"


def test_segnale_sessione_nel_motivo_non_blocca_la_chiusura_per_invalidazione():
    """(d) Il segnale temporale e' un dato della decisione, non un gate: con la struttura
    rotta e misurata si chiude anche in perdita e il motivo lo dichiara."""
    d = cpl.decidi(-3.0, _struttura_misurata(), True, True, 5,
                   vicino_sessione=True,
                   motivo_sessione="chiusura sessione londra tra 1 minuti (UTC, prima del cambio)")
    assert d["azione"] == "da_chiudere", d
    assert "segnale sessione" in d["motivo"], d["motivo"]
    assert "prima del cambio" in d["motivo"], d["motivo"]


def test_corsa_usa_finestra_del_pannello_un_minuto_prima_del_cambio(monkeypatch, tmp_path):
    """Il pannello dice finestraMinuti=1: a 16:59 il segnale c'e', alle 17:01 non c'e'
    piu' (prima si, dopo no). Nessuna rete, nessun POST reale."""
    pos_vicina_target = dict(POS, price_open=2050.0, price_current=2059.0, tp=2060.0)
    fetch_base, post, chiamate = prepara(monkeypatch, tmp_path, pos=pos_vicina_target, abilitato=True)
    impostazioni = {"ok": True, "dati": {
        "generale": {"chiudiPrimaSessione": True},
        "sessioni": {"londra": "09:00-17:00", "finestraMinuti": 1},
    }}

    def fetch(url):
        if url.endswith("/impostazioni-bot"):
            return impostazioni
        return fetch_base(url)

    monkeypatch.setattr(cpl, "valuta_struttura", lambda *a, **k: _struttura_regge())
    prima = int(datetime(2026, 12, 1, 16, 59, tzinfo=timezone.utc).timestamp())
    dopo = int(datetime(2026, 12, 1, 17, 1, tzinfo=timezone.utc).timestamp())
    cpl.corsa(fetch, post, prima)
    assert len(chiamate) == 1, chiamate
    assert "prima del cambio" in chiamate[0][1]["motivo"], chiamate[0][1]["motivo"]
    cpl.corsa(fetch, post, dopo)
    assert len(chiamate) == 1, "dopo il cambio il segnale non deve partire di nuovo"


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


# ===================== CHIUSURA A BLOCCO =====================
# RICHIESTO dal proprietario (1 dicembre 2026, notte): «quando ci sono molte operazioni in
# sell su un asset e vuoi chiuderle prima del target, puoi farlo con un'operazione a blocco».
# Piu' posizioni dello STESSO asset da chiudere nello stesso giro -> UNA sola chiamata
# POST /order/close/batch, non una per ticket.

def test_corsa_raggruppa_piu_posizioni_dello_stesso_asset_in_una_chiamata(monkeypatch, tmp_path):
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(cpl, "RISULTATI", tmp_path)
    monkeypatch.setattr(cpl, "ABILITATO", True)
    # Due interruttori distinti (4 dicembre 2026): questi banchi vogliono TUTTO acceso, quindi
    # anche quello degli spostamenti di stop, che prima era implicitamente lo stesso.
    _interruttore_stop(monkeypatch, True)
    monkeypatch.setattr(cpl, "MAX_CHIUSURE", 20)
    monkeypatch.setattr(cpl, "FINESTRA", 20)

    posizioni_multi = [
        {"ticket": 701, "symbol": "XAUUSD", "type": 1, "profit": 9.0, "swap": 0.0, "commission": 0.0},
        {"ticket": 702, "symbol": "XAUUSD", "type": 1, "profit": 11.0, "swap": 0.0, "commission": 0.0},
        {"ticket": 703, "symbol": "EURUSD", "type": 0, "profit": 5.0, "swap": 0.0, "commission": 0.0},
    ]
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: (posizioni_multi, None, {}))
    monkeypatch.setattr(cpl, "carica_convenzioni",
                        lambda: {"pip_size_dichiarati": {"XAUUSD": 0.1, "EURUSD": 0.0001}})
    monkeypatch.setattr(cpl, "leggi_m1",
                        lambda asset, conv: ({"candele": candele(True, "sell" if asset == "XAUUSD" else "buy"),
                                              "utc_offset_seconds_applied": 7200}, None))

    def fetch(url):
        if url.endswith("/health"):
            return HEALTH
        if url.endswith("/account"):
            return ACCOUNT
        raise AssertionError(f"GET non previsto: {url}")

    chiamate = []

    def fetch_post(url, corpo):
        chiamate.append((url, corpo))
        risultati = [{"ticket": t, "ok": True, "retcode": 10009} for t in corpo["tickets"]]
        return {"http": 200, "corpo": {"risultati": risultati, "chiusi": len(risultati), "falliti": 0}}

    r = cpl.corsa(fetch, fetch_post, ORA)

    # DUE posizioni XAUUSD raggruppate in UNA chiamata, UNA chiamata separata per EURUSD:
    # due chiamate in tutto, non tre (una per ticket come prima).
    assert len(chiamate) == 2, "attese 2 chiamate (una per asset), non una per ticket: " + str(chiamate)
    per_tickets = {tuple(sorted(c[1]["tickets"])): c for c in chiamate}
    assert (701, 702) in per_tickets, "le due posizioni XAUUSD devono essere nella STESSA chiamata"
    assert (703,) in per_tickets, "EURUSD resta in una chiamata separata, non mischiata con XAUUSD"
    assert "a blocco di 2 posizioni" in per_tickets[(701, 702)][1]["motivo"]
    chiuse = {e["ticket"] for e in r["eventi"] if e["azione"] == "chiuso"}
    assert chiuse == {701, 702, 703}


def test_corsa_un_ticket_rifiutato_nel_blocco_non_tocca_gli_altri(monkeypatch, tmp_path):
    """Se il ponte rifiuta UN ticket dentro il blocco, gli altri della stessa chiamata
    restano chiusi: la decisione e' presa dal ponte per ticket, non per tutta la chiamata."""
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(cpl, "RISULTATI", tmp_path)
    monkeypatch.setattr(cpl, "ABILITATO", True)
    # Due interruttori distinti (4 dicembre 2026): questi banchi vogliono TUTTO acceso, quindi
    # anche quello degli spostamenti di stop, che prima era implicitamente lo stesso.
    _interruttore_stop(monkeypatch, True)
    monkeypatch.setattr(cpl, "MAX_CHIUSURE", 20)
    monkeypatch.setattr(cpl, "FINESTRA", 20)

    posizioni_multi = [
        {"ticket": 801, "symbol": "XAUUSD", "type": 1, "profit": 9.0, "swap": 0.0, "commission": 0.0},
        {"ticket": 802, "symbol": "XAUUSD", "type": 1, "profit": 11.0, "swap": 0.0, "commission": 0.0},
    ]
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: (posizioni_multi, None, {}))
    monkeypatch.setattr(cpl, "carica_convenzioni", lambda: {"pip_size_dichiarati": {"XAUUSD": 0.1}})
    monkeypatch.setattr(cpl, "leggi_m1",
                        lambda asset, conv: ({"candele": candele(True, "sell"),
                                              "utc_offset_seconds_applied": 7200}, None))

    def fetch(url):
        if url.endswith("/health"):
            return HEALTH
        if url.endswith("/account"):
            return ACCOUNT
        raise AssertionError(f"GET non previsto: {url}")

    def fetch_post(url, corpo):
        return {"http": 200, "corpo": {"risultati": [
            {"ticket": 801, "ok": False, "retcode": 10013, "errore": "rifiutato dal broker"},
            {"ticket": 802, "ok": True, "retcode": 10009}],
            "chiusi": 1, "falliti": 1}}

    r = cpl.corsa(fetch, fetch_post, ORA)
    per_ticket = {e["ticket"]: e for e in r["eventi"]}
    assert per_ticket[801]["azione"] == "rifiutato"
    assert "rifiutato dal broker" in per_ticket[801]["esito"]
    assert per_ticket[802]["azione"] == "chiuso"


# ===================== ALLINEAMENTO STOP LOSS DI GRUPPO =====================
# RICHIESTO dal proprietario (1 dicembre 2026, notte fonda): quando piu' posizioni dello
# stesso asset/lato hanno SL su prezzi diversi, sono gia' in profitto e la struttura regge
# verso il target, spostare tutti gli stop al livello PIU' VICINO all'entrata (quello che
# perderebbe meno se toccato) - mai se anche una sola e' in perdita o la struttura non e'
# confermata esplicitamente valida.

def _buy(ticket, sl, profit=10.0, price_open=100.0, price_current=103.0, tp=110.0):
    return {"ticket": ticket, "symbol": "XAUUSD", "type": 0, "sl": sl, "tp": tp,
            "price_open": price_open, "price_current": price_current,
            "profit": profit, "swap": 0.0, "commission": 0.0}


def test_livello_sl_piu_vicino_buy_prende_il_piu_alto():
    gruppo = [_buy(1, sl=95.0), _buy(2, sl=97.0), _buy(3, sl=94.0)]
    assert cpl.livello_sl_piu_vicino(gruppo) == 97.0


def test_livello_sl_piu_vicino_sell_prende_il_piu_basso():
    gruppo = [dict(_buy(1, sl=105.0), type=1), dict(_buy(2, sl=103.0), type=1)]
    assert cpl.livello_sl_piu_vicino(gruppo) == 103.0


def test_livello_sl_piu_vicino_senza_sl_dichiarati_e_none():
    gruppo = [_buy(1, sl=None), _buy(2, sl=0)]
    assert cpl.livello_sl_piu_vicino(gruppo) is None


def test_decidi_allinea_stop_sposta_quando_tutto_regge():
    gruppo = [_buy(1, sl=95.0), _buy(2, sl=97.0)]
    r = cpl.decidi_allinea_stop(gruppo, {1: False, 2: False}, {1: 0.5, 2: 0.6})
    assert r is not None
    assert r["nuovo_sl"] == 97.0
    assert r["tickets"] == [1]  # solo il ticket 1 ha bisogno di spostare lo SL


def test_decidi_allinea_stop_niente_se_gia_uguali():
    gruppo = [_buy(1, sl=97.0), _buy(2, sl=97.0)]
    assert cpl.decidi_allinea_stop(gruppo, {1: False, 2: False}, {1: 0.9, 2: 0.9}) is None


def test_decidi_allinea_stop_niente_se_una_sola_posizione():
    gruppo = [_buy(1, sl=97.0)]
    assert cpl.decidi_allinea_stop(gruppo, {1: False}, {1: 0.9}) is None


def test_decidi_allinea_stop_niente_se_anche_una_sola_in_perdita():
    gruppo = [_buy(1, sl=95.0, profit=10.0), _buy(2, sl=97.0, profit=-1.0)]
    assert cpl.decidi_allinea_stop(gruppo, {1: False, 2: False}, {1: 0.9, 2: 0.9}) is None


def test_decidi_allinea_stop_niente_se_struttura_non_confermata_valida():
    gruppo = [_buy(1, sl=95.0), _buy(2, sl=97.0)]
    # None (dato non disponibile) o True (invalidata) contano entrambi come "non confermata regge".
    assert cpl.decidi_allinea_stop(gruppo, {1: None, 2: False}, {1: 0.9, 2: 0.9}) is None
    assert cpl.decidi_allinea_stop(gruppo, {1: True, 2: False}, {1: 0.9, 2: 0.9}) is None


def test_decidi_allinea_stop_niente_se_progresso_insufficiente():
    gruppo = [_buy(1, sl=95.0), _buy(2, sl=97.0)]
    assert cpl.decidi_allinea_stop(gruppo, {1: False, 2: False}, {1: 0.1, 2: 0.9}) is None


def test_corsa_allinea_gli_stop_del_gruppo_in_profitto(monkeypatch, tmp_path):
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(cpl, "RISULTATI", tmp_path)
    monkeypatch.setattr(cpl, "ABILITATO", True)
    # Due interruttori distinti (4 dicembre 2026): questi banchi vogliono TUTTO acceso, quindi
    # anche quello degli spostamenti di stop, che prima era implicitamente lo stesso.
    _interruttore_stop(monkeypatch, True)
    monkeypatch.setattr(cpl, "MAX_CHIUSURE", 20)
    monkeypatch.setattr(cpl, "FINESTRA", 20)

    posizioni_multi = [_buy(901, sl=2040.0, price_open=2050.0, price_current=2056.0, tp=2060.0),
                       _buy(902, sl=2045.0, price_open=2050.0, price_current=2056.0, tp=2060.0)]
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: (posizioni_multi, None, {}))
    monkeypatch.setattr(cpl, "carica_convenzioni", lambda: {"pip_size_dichiarati": {"XAUUSD": 0.1}})
    monkeypatch.setattr(cpl, "leggi_m1",
                        lambda asset, conv: ({"candele": candele(True), "utc_offset_seconds_applied": 7200}, None))
    monkeypatch.setattr(cpl, "valuta_struttura",
                        lambda *a, **k: {"invalidata": False, "lato": "buy", "motivo": "struttura regge: prova"})

    def fetch(url):
        if url.endswith("/health"):
            return HEALTH
        if url.endswith("/account"):
            return ACCOUNT
        raise AssertionError(f"GET non previsto: {url}")

    chiamate = []

    def fetch_post(url, corpo):
        chiamate.append((url, corpo))
        return {"http": 200, "corpo": {"ticket": corpo.get("ticket")}}

    r = cpl.corsa(fetch, fetch_post, ORA)

    # RICHIESTO dal proprietario (3 dicembre 2026 notte): da quando break-even/trailing sono
    # automatici (PASSO 2ter), 902 - gia' a +1.2R da _buy(sl=2045, price_open=2050,
    # price_current=2056) - va in break-even per conto suo, IN PIU' rispetto all'allineamento
    # di gruppo su 901: non e' piu' una sola chiamata, sono due, una per ciascuna cura.
    assert len(chiamate) == 2
    per_ticket = {c[1]["ticket"]: c for c in chiamate}
    assert all(c[0] == cpl.URL_MODIFY for c in chiamate)
    # 902 ha gia' lo SL piu' vicino all'entrata (2045 > 2040 per un BUY): e' 901 che si sposta
    # per l'allineamento di gruppo.
    assert per_ticket[901][1] == {"ticket": 901, "sl": 2045.0}
    # 902: break-even, SL portato a pareggio (entrata 2050 + margine a favore).
    assert per_ticket[902][1]["sl"] > 2050.0
    sl_eventi = [e for e in r["eventi"] if e["azione"] == "sl_allineato"]
    assert len(sl_eventi) == 1 and sl_eventi[0]["ticket"] == 901
    be_eventi = [e for e in r["eventi"] if e["azione"] == "break_even"]
    assert len(be_eventi) == 1 and be_eventi[0]["ticket"] == 902



def test_corsa_allinea_sl_evento_porta_prima_dopo(monkeypatch, tmp_path):
    # Punto 13: lo spostamento SL (allineamento gruppo) deve essere registrato con prima/dopo
    # per rendere ricostruibile lo storico movimenti (collegamento Cap 0B).
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(cpl, "RISULTATI", tmp_path)
    monkeypatch.setattr(cpl, "ABILITATO", True)
    _interruttore_stop(monkeypatch, True)
    monkeypatch.setattr(cpl, "MAX_CHIUSURE", 20)
    monkeypatch.setattr(cpl, "FINESTRA", 20)

    posizioni_multi = [_buy(901, sl=2040.0, price_open=2050.0, price_current=2056.0, tp=2060.0),
                       _buy(902, sl=2045.0, price_open=2050.0, price_current=2056.0, tp=2060.0)]
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: (posizioni_multi, None, {}))
    monkeypatch.setattr(cpl, "carica_convenzioni", lambda: {"pip_size_dichiarati": {"XAUUSD": 0.1}})
    monkeypatch.setattr(cpl, "leggi_m1",
                        lambda asset, conv: ({"candele": candele(True), "utc_offset_seconds_applied": 7200}, None))
    monkeypatch.setattr(cpl, "valuta_struttura",
                        lambda *a, **k: {"invalidata": False, "lato": "buy", "motivo": "struttura regge: prova"})

    def fetch(url):
        if url.endswith("/health"): return HEALTH
        if url.endswith("/account"): return ACCOUNT
        raise AssertionError(url)
    def fetch_post(url, corpo):
        return {"http": 200, "corpo": {"ticket": corpo.get("ticket")}}

    r = cpl.corsa(fetch, fetch_post, ORA)
    sl_eventi = [e for e in r["eventi"] if e["azione"] == "sl_allineato"]
    assert len(sl_eventi) == 1
    ev = sl_eventi[0]
    assert ev["prima"] == {"sl": 2040.0}
    assert ev["dopo"] == {"sl": 2045.0}
    assert ev["prima"]["sl"] != ev["dopo"]["sl"]
    assert isinstance(ev.get("perche"), str) and ev["perche"]

# ===================== ATTRIBUZIONE STRATEGIA PER L'APPRENDIMENTO (R48) =====================
# RICHIESTO dal proprietario (R48, 2 dicembre 2026): il registro di questo script deve
# lasciare gli stessi campi che ml_post_trade.py/apprendimento_ict.py si aspettano per
# imparare (nome_formazione/strategia, motivo preciso, P/L netto), cosi' l'apprendimento
# non trova buchi quando la chiusura/modifica arriva da qui.

def test_strategia_per_ticket_trova_il_nome_formazione(tmp_path):
    percorso = tmp_path / "REGISTRO_TRADE_LIVE.json"
    percorso.write_text(json.dumps({"tentativi": [
        {"ticket": 4242, "nome_formazione": "no_wick_retest"},
    ]}), encoding="utf-8")
    assert cpl.strategia_per_ticket(4242, percorso) == "no_wick_retest"
    assert cpl.strategia_per_ticket("4242", percorso) == "no_wick_retest"


def test_strategia_per_ticket_sconosciuto_e_dato_non_disponibile(tmp_path):
    percorso = tmp_path / "REGISTRO_TRADE_LIVE.json"
    percorso.write_text(json.dumps({"tentativi": [{"ticket": 1, "nome_formazione": "x"}]}),
                        encoding="utf-8")
    assert cpl.strategia_per_ticket(9999, percorso) == cpl.NON_DISP


def test_strategia_per_ticket_file_assente_e_dato_non_disponibile(tmp_path):
    assert cpl.strategia_per_ticket(1, tmp_path / "non_esiste.json") == cpl.NON_DISP


def test_strategia_per_ticket_file_corrotto_e_dato_non_disponibile(tmp_path):
    percorso = tmp_path / "REGISTRO_TRADE_LIVE.json"
    percorso.write_text("{non e' json valido", encoding="utf-8")
    assert cpl.strategia_per_ticket(1, percorso) == cpl.NON_DISP


def test_strategia_per_ticket_none_e_dato_non_disponibile(tmp_path):
    assert cpl.strategia_per_ticket(None, tmp_path / "REGISTRO_TRADE_LIVE.json") == cpl.NON_DISP


def test_corsa_chiusura_porta_la_strategia_nel_registro_eventi(monkeypatch, tmp_path):
    """Una chiusura scritta da questo script deve portare nome_formazione/strategia con se',
    non solo ticket/motivo/P&L: altrimenti l'apprendimento non trova la riga da collegare."""
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    monkeypatch.setattr(cpl, "REGISTRO_TRADE_LIVE", tmp_path / "REGISTRO_TRADE_LIVE.json")
    (tmp_path / "REGISTRO_TRADE_LIVE.json").write_text(json.dumps({"tentativi": [
        {"ticket": POS["ticket"], "nome_formazione": "no_wick_retest"},
    ]}), encoding="utf-8")
    r = cpl.corsa(fetch, post, ORA)
    chiusi = [e for e in r["eventi"] if e["azione"] == "chiuso"]
    assert chiusi and chiusi[0]["strategia"] == "no_wick_retest"
    assert chiusi[0]["nome_formazione"] == "no_wick_retest"
    assert chiusi[0]["pl_netto_eur"] is not None
    assert chiusi[0]["motivo"]


def test_corsa_chiusura_senza_registro_non_inventa_strategia(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    monkeypatch.setattr(cpl, "REGISTRO_TRADE_LIVE", tmp_path / "REGISTRO_TRADE_LIVE.json")
    r = cpl.corsa(fetch, post, ORA)
    chiusi = [e for e in r["eventi"] if e["azione"] == "chiuso"]
    assert chiusi and chiusi[0]["strategia"] == cpl.NON_DISP


def test_corsa_allinea_stop_porta_anche_lui_la_strategia(monkeypatch, tmp_path):
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(cpl, "RISULTATI", tmp_path)
    monkeypatch.setattr(cpl, "ABILITATO", True)
    # Due interruttori distinti (4 dicembre 2026): questi banchi vogliono TUTTO acceso, quindi
    # anche quello degli spostamenti di stop, che prima era implicitamente lo stesso.
    _interruttore_stop(monkeypatch, True)
    monkeypatch.setattr(cpl, "MAX_CHIUSURE", 20)
    monkeypatch.setattr(cpl, "FINESTRA", 20)
    monkeypatch.setattr(cpl, "REGISTRO_TRADE_LIVE", tmp_path / "REGISTRO_TRADE_LIVE.json")
    (tmp_path / "REGISTRO_TRADE_LIVE.json").write_text(json.dumps({"tentativi": [
        {"ticket": 901, "nome_formazione": "ict_fvg"},
    ]}), encoding="utf-8")

    posizioni_multi = [_buy(901, sl=2040.0, price_open=2050.0, price_current=2056.0, tp=2060.0),
                       _buy(902, sl=2045.0, price_open=2050.0, price_current=2056.0, tp=2060.0)]
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: (posizioni_multi, None, {}))
    monkeypatch.setattr(cpl, "carica_convenzioni", lambda: {"pip_size_dichiarati": {"XAUUSD": 0.1}})
    monkeypatch.setattr(cpl, "leggi_m1",
                        lambda asset, conv: ({"candele": candele(True), "utc_offset_seconds_applied": 7200}, None))
    monkeypatch.setattr(cpl, "valuta_struttura",
                        lambda *a, **k: {"invalidata": False, "lato": "buy", "motivo": "struttura regge: prova"})

    def fetch(url):
        if url.endswith("/health"):
            return HEALTH
        if url.endswith("/account"):
            return ACCOUNT
        raise AssertionError(f"GET non previsto: {url}")

    def fetch_post(url, corpo):
        return {"http": 200, "corpo": {"ticket": corpo.get("ticket")}}

    r = cpl.corsa(fetch, fetch_post, ORA)
    sl_eventi = [e for e in r["eventi"] if e["azione"] == "sl_allineato"]
    assert sl_eventi and sl_eventi[0]["strategia"] == "ict_fvg"


def test_corsa_non_allinea_due_volte_lo_stesso_spostamento(monkeypatch, tmp_path):
    """Dedup fra giri: una volta spostato, lo stesso allineamento non si ripete da solo."""
    monkeypatch.setattr(cpl, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cpl, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(cpl, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(cpl, "RISULTATI", tmp_path)
    monkeypatch.setattr(cpl, "ABILITATO", True)
    # Due interruttori distinti (4 dicembre 2026): questi banchi vogliono TUTTO acceso, quindi
    # anche quello degli spostamenti di stop, che prima era implicitamente lo stesso.
    _interruttore_stop(monkeypatch, True)
    monkeypatch.setattr(cpl, "MAX_CHIUSURE", 20)
    monkeypatch.setattr(cpl, "FINESTRA", 20)

    posizioni_multi = [_buy(911, sl=2040.0, price_open=2050.0, price_current=2056.0, tp=2060.0),
                       _buy(912, sl=2045.0, price_open=2050.0, price_current=2056.0, tp=2060.0)]
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: (posizioni_multi, None, {}))
    monkeypatch.setattr(cpl, "carica_convenzioni", lambda: {"pip_size_dichiarati": {"XAUUSD": 0.1}})
    monkeypatch.setattr(cpl, "leggi_m1",
                        lambda asset, conv: ({"candele": candele(True), "utc_offset_seconds_applied": 7200}, None))
    monkeypatch.setattr(cpl, "valuta_struttura",
                        lambda *a, **k: {"invalidata": False, "lato": "buy", "motivo": "struttura regge: prova"})

    def fetch(url):
        if url.endswith("/health"):
            return HEALTH
        if url.endswith("/account"):
            return ACCOUNT
        raise AssertionError(f"GET non previsto: {url}")

    chiamate = []

    def fetch_post(url, corpo):
        chiamate.append((url, corpo))
        return {"http": 200, "corpo": {"ticket": corpo.get("ticket")}}

    stato = cpl.carica_stato()
    primo = cpl.corsa(fetch, fetch_post, ORA, scrivi=False)
    stato["eventi"] = [e["chiave"] for e in primo["eventi"]]
    cpl.salva(stato, primo["eventi"])
    secondo = cpl.corsa(fetch, fetch_post, ORA)
    # Come nel banco sopra: col break-even automatico (PASSO 2ter) il PRIMO giro manda 2
    # chiamate (allineamento di gruppo su 911 + break-even su 912), non piu' 1 - ma il dedup
    # e' quello che qui si vuole provare: il SECONDO giro non deve aggiungerne nessun'altra.
    assert len(chiamate) == 2, "il secondo giro non deve rimandare lo stesso spostamento"
    assert not any(e["azione"] == "sl_allineato" for e in secondo["eventi"])
    assert not any(e["azione"] == "break_even" for e in secondo["eventi"])

# ===================== GIRI SENZA STRUTTURA VALUTABILE =====================
# MISURATO (3 dicembre 2026, dati del proprietario): con il feed storico che non rispondeva
# (169 errori di connessione nello stesso giorno, 27 giri con "dato non disponibile") il
# controllo non agiva - giusto, fail-safe - ma il GIRO non veniva contato da nessuna parte:
# l'autonomia mancata per mancanza dati era invisibile. Cura: rapporto["giri_senza_struttura"],
# contato per giorno nello stato e pubblicato nel rapporto.

def test_corsa_feed_storico_vuoto_conta_il_giro_senza_struttura(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True,
                                    m1={"candele": [], "utc_offset_seconds_applied": 7200})
    r = cpl.corsa(fetch, post, ORA)
    # Senza candele complete non si agisce: zero chiamate, nemmeno con la chiusura accesa.
    assert chiamate == []
    assert all(e["azione"] != "da_chiudere" for e in r["eventi"])
    # ...ma il giro si vede: conta e resta scritto nel rapporto.
    assert r["posizioni_senza_struttura"] == 1, r
    assert r["giri_senza_struttura"] == 1, r
    assert "dato non disponibile" in " ".join(e["motivo"] for e in r["eventi"])


def test_corsa_con_struttura_valutabile_non_conta_nessun_giro_senza(monkeypatch, tmp_path):
    """Il contatore non si riempie a vuoto: con la struttura misurata il rapporto resta a 0,
    altrimenti il numero non distinguerebbe un guasto dal lavoro normale."""
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=False)
    r = cpl.corsa(fetch, post, ORA)
    assert r["giri_senza_struttura"] == 0
    assert r["posizioni_senza_struttura"] == 0


def test_corsa_i_giri_senza_struttura_si_accumulano_nello_stato_del_giorno(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True,
                                    m1={"candele": [], "utc_offset_seconds_applied": 7200})
    for n, secondo in enumerate((60, 120, 180)):
        r = cpl.corsa(fetch, post, ORA + secondo)
        assert r["giri_senza_struttura"] == 1
    assert r["giri_senza_struttura_oggi"] == 3, r
    stato = json.loads((tmp_path / "stato.json").read_text(encoding="utf-8"))
    assert stato["giri_senza_struttura"]["2027-01-15"] == 3


def test_post_modify_rifiutata_senza_interruttore_stop():
    """Il punto di scrittura degli stop ha il SUO interruttore (FBL_STOP_AUTOMATICO), non
    quello della chiusura: spento, la POST /order/modify e' bloccata qui dentro, come giÃ 
    faceva post_close per la chiusura."""
    with pytest.raises(RuntimeError) as errore:
        cpl.post_modify(lambda url, corpo: {"http": 200}, 7, 1910.01, False)
    assert "FBL_STOP_AUTOMATICO" in str(errore.value)


def test_riga_evento_stampa_il_motivo_intero_non_troncato():
    """MISURATO (3 dicembre 2026): main() stampava ``motivo[:150]``. Il log del loop tiene solo
    le ultime 6 righe di stdout: quello che la stampa tagliava era perso per sempre. La
    decisione rifiutata doveva restare leggibile anche a video."""
    motivo = ("break-even: 1.09R percorsi a favore (soglia 1.0R di rischio, non una "
              "percentuale fissa del target), struttura confermata valida verso il target - "
              "stop portato a pareggio (1910.01)")
    assert len(motivo) > 150
    riga = cpl.riga_evento({"azione": "rifiutato", "asset": "EURUSD", "ticket": 152993104566,
                            "pl_netto_eur": 43.15, "motivo": motivo})
    assert motivo in riga, riga
    assert "43.15" in riga and "152993104566" in riga


# ===================== POSIZIONE OPPOSTA APERTA (2.2.179, 4 dicembre 2026) =====================
# L'esecutore scrive REGISTRO_TRADE_LIVE.json tentativi[].posizione_opposta_aperta
# {ticket, side, volume, profit, prezzo}. Prima di chiudere (qui non si apre mai) la
# decisione deve dichiarare se quella posizione viene chiusa o mantenuta, e perche'.

OPPOSTA = {"ticket": 777, "side": "SELL", "volume": 0.1, "profit": 3.0, "prezzo": 100.0}


def _registro_con_opposta(ticket, opposta):
    return {"tentativi": [{"ticket": ticket, "nome_formazione": "ict_fvg",
                           "posizione_opposta_aperta": opposta}]}


def test_posizione_opposta_per_ticket_legge_il_campo_dell_esecutore(tmp_path):
    percorso = tmp_path / "REGISTRO_TRADE_LIVE.json"
    percorso.write_text(json.dumps(_registro_con_opposta(POS["ticket"], OPPOSTA)), encoding="utf-8")
    assert cpl.posizione_opposta_per_ticket(POS["ticket"], percorso) == OPPOSTA
    senza = tmp_path / "senza.json"
    senza.write_text(json.dumps({"tentativi": [{"ticket": POS["ticket"]}]}), encoding="utf-8")
    assert cpl.posizione_opposta_per_ticket(POS["ticket"], senza) is None


def test_corsa_chiusura_dichiara_la_posizione_opposta_mantenuta(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    pos_opposta = {"ticket": 777, "symbol": "XAUUSD", "type": 1, "profit": 3.0,
                   "swap": 0.0, "commission": 0.0}
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: ([POS, pos_opposta], None, {}))
    percorso = tmp_path / "REGISTRO_TRADE_LIVE.json"
    percorso.write_text(json.dumps(_registro_con_opposta(POS["ticket"], OPPOSTA)), encoding="utf-8")
    monkeypatch.setattr(cpl, "REGISTRO_TRADE_LIVE", percorso)

    r = cpl.corsa(fetch, post, ORA)
    chiuse = [c for c in chiamate if c[0] == cpl.URL_CLOSE_BATCH]
    assert len(chiuse) == 1 and chiuse[0][1]["tickets"] == [POS["ticket"]], chiamate
    motivo = chiuse[0][1]["motivo"]
    assert "posizione opposta ticket 777" in motivo, motivo
    assert "MANTENUTA" in motivo and "SELL" in motivo, motivo
    assert "struttura regge" in motivo, "il motivo deve dire PERCHE' e' mantenuta: " + motivo
    assert any(e["ticket"] == POS["ticket"] and "MANTENUTA" in e["motivo"] for e in r["eventi"])


def test_corsa_chiusura_dichiara_la_posizione_opposta_chiusa(monkeypatch, tmp_path):
    """Se anche la posizione opposta ha la struttura invalidata, la decisione dichiara che
    viene chiusa insieme: la dichiarazione arriva nel POST a blocco e nel giornale."""
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    pos_opposta = {"ticket": 777, "symbol": "XAUUSD", "type": 1, "profit": 3.0,
                   "swap": 0.0, "commission": 0.0}
    monkeypatch.setattr(cpl, "leggi_posizioni", lambda login: ([POS, pos_opposta], None, {}))
    percorso = tmp_path / "REGISTRO_TRADE_LIVE.json"
    percorso.write_text(json.dumps(_registro_con_opposta(POS["ticket"], OPPOSTA)), encoding="utf-8")
    monkeypatch.setattr(cpl, "REGISTRO_TRADE_LIVE", percorso)
    # Due misure di rottura coerenti con il lato: qui si prova la DICHIARAZIONE, non il feed.
    def struttura_rotta(pos, *a, **k):
        buy = pos.get("type", 0) == 0
        return {"invalidata": True, "lato": "buy" if buy else "sell",
                "riferimento": 100.0 if buy else 101.0,
                "chiusura_ultima": 99.3 if buy else 101.7,
                "soglia_rumore": 0.01, "pip": 0.1, "motivo": "rottura misurata"}
    monkeypatch.setattr(cpl, "valuta_struttura", struttura_rotta)

    r = cpl.corsa(fetch, post, ORA)
    chiuse = [c for c in chiamate if c[0] == cpl.URL_CLOSE_BATCH]
    assert len(chiuse) == 1 and sorted(chiuse[0][1]["tickets"]) == [777, POS["ticket"]], chiamate
    assert "posizione opposta ticket 777" in chiuse[0][1]["motivo"]
    assert "CHIUSA" in chiuse[0][1]["motivo"], chiuse[0][1]["motivo"]
    assert any(e["ticket"] == 777 and e["azione"] == "chiuso" for e in r["eventi"])

# --- 11A+/12A + cervello unico (4 dicembre 2026) ---------------------------

def test_cervello_stop_profit_con_livelli_precedenti_registra_prima_dopo(monkeypatch, tmp_path):
    """Vicino TP (>=0.6), struttura rotta misurata, livelli precedenti disponibili:
    stop-profit con motivo numerico e prima/dopo (mai peggio SL)."""
    struttura = _struttura_misurata()
    pos = dict(POS, side="BUY", price_open=100.0, price_current=100.8, tp=101.0, sl=99.5, profit=8.0)
    az = cpl.decidi_stop_profit(pos, struttura, progresso_target=0.8, pip=0.1)
    assert az is not None
    assert az["prima"] == 99.5
    assert az["dopo"] == az["nuovo_sl"]
    assert az["dopo"] > az["prima"]  # mai peggiore per BUY
    assert az["livelli_precedenti"].get("livello_invalido") == pytest.approx(100.0)
    assert "livelli precedenti" in az["motivo"].lower()
    assert "80.0%" in az["motivo"]


def test_corsa_vicino_tp_struttura_rotta_registra_decisione_cervello_e_stop_profit(monkeypatch, tmp_path):
    """Integrazione: vicino TP, struttura rotta misurata, livelli precedenti disponibili.
    Se chiusura non inviata (interruttore chiusura OFF ma stop ON), applica stop profit e
    registra decisione_cervello + prima/dopo."""
    pos = {
        "ticket": 555111, "symbol": "XAUUSD", "side": "BUY", "type": 0,
        "price_open": 100.0, "price_current": 100.8, "tp": 101.0, "sl": 99.5,
        "profit": 8.0, "swap": 0.0, "commission": 0.0,
    }
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, pos=pos, abilitato=False,
                                    m1={"candele": candele(True), "utc_offset_seconds_applied": 7200},
                                    stop_abilitato=True)
    r = cpl.corsa(fetch, post, ORA)
    # nessuna chiusura: interruttore chiusura spento
    assert all(c[0] != cpl.URL_CLOSE_BATCH for c in chiamate)
    # ma deve esserci modifica stop (stop profit)
    modify_calls = [c for c in chiamate if c[0] == cpl.URL_MODIFY]
    assert len(modify_calls) == 1, chiamate
    corpo = modify_calls[0][1]
    assert corpo["ticket"] == 555111
    assert corpo["sl"] >= 100.0  # protezione almeno a BE / mai peggiore
    eventi = r["eventi"]
    ev_sl = [e for e in eventi if e.get("azione") == "stop_profit"]
    assert ev_sl, eventi
    e = ev_sl[0]
    assert e["prima"]["sl"] == 99.5
    assert e["dopo"]["sl"] == corpo["sl"]
    assert e["livelli_precedenti"].get("livello_invalido") == pytest.approx(100.0)
    assert e["decisione_cervello"] is not None
    assert e["decisione_cervello"].get("azione") in ("CHIUDI_ANTICIPATA", "ATTIVA_TRAILING", "MUOVI_BE")
    assert "progresso" in (e["decisione_cervello"].get("perche", "").lower() + e["motivo"].lower())
