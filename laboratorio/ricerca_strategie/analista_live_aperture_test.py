"""Prove di comportamento dell'analista che apre in demo sui punti confermati."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import analista_live_aperture as ala  # noqa: E402

ORA = 1_800_000_000
HEALTH = {"status": "ok", "mt5_account": {"server": "MetaQuotes-Demo"}}
CONTO = {
    "login": "10013846026", "server": "MetaQuotes-Demo",
    "trade_mode": 0, "reale": False, "balance": 10000.0,
}
POSIZIONE = {"ticket": 111, "symbol": "XAUUSD", "side": "BUY", "volume": 0.01}


def serie(confermata=True):
    base = ORA - 60 * 60 * 100
    out = []
    for i in range(60):
        h, low, close = 100.5, 99.5, 100.0
        if i == 55:
            h, low, close = 102.1, 101.9, 102.0
        if i == 56:
            h, low, close = 102.2, 102.0, 102.1
        if i == 57:
            h, low, close = 102.5, 102.25, 102.4
        if i == 58:
            h, low, close = 102.6, 102.3, 102.5
        if i == 59:
            h, low, close = 102.8, (102.25 if confermata else 102.35), 102.7
        out.append({"t": base + 60 * i, "h": h, "l": low, "c": close})
    return out


def prepara(monkeypatch, tmp_path, abilitato=False, posizioni=None, post=None, pip=0.01):
    monkeypatch.setattr(ala, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(ala, "EVENTI_JSON", tmp_path / "eventi.json")
    monkeypatch.setattr(ala, "EVENTI_MD", tmp_path / "eventi.md")
    monkeypatch.setattr(ala, "ABILITATO", abilitato)
    monkeypatch.setattr(ala, "ASSET", ["XAUUSD"])
    monkeypatch.setattr(ala, "MAX_ORDINI", 500)
    monkeypatch.setattr(ala, "MAX_PER_ASSET", 5)
    monkeypatch.setattr(ala, "carica_convenzioni",
                        lambda: {"pip_size_dichiarati": {"XAUUSD": pip}})

    def fetch(url):
        if url.endswith("/health"):
            return HEALTH
        if url.endswith("/account"):
            return CONTO
        raise AssertionError(f"GET non previsto: {url}")

    chiamate = []

    def fetch_post(url, corpo):
        chiamate.append((url, corpo))
        if post is not None:
            return post(url, corpo)
        return {"http": 200, "corpo": {"ticket": 999111, "deal": 1, "price": 102.7}}

    monkeypatch.setattr(ala, "leggi_posizioni", lambda login: (posizioni or [], None, {}))
    monkeypatch.setattr(ala, "leggi_m1",
                        lambda asset, conv: ({"candele": serie(), "utc_offset_seconds_applied": 7200}, None))
    return fetch, fetch_post, chiamate


# --- pure -----------------------------------------------------------------

def test_conto_reale_blocca():
    ok, m = ala.demo_ok(HEALTH, dict(CONTO, reale=True))
    assert not ok and any("reale" in x for x in m)


def test_trade_mode_non_demo_blocca():
    ok, m = ala.demo_ok(HEALTH, dict(CONTO, trade_mode=1))
    assert not ok and any("trade_mode" in x for x in m)


def test_login_sbagliato_blocca():
    ok, m = ala.demo_ok(HEALTH, dict(CONTO, login="999"))
    assert not ok and any("login" in x for x in m)


def test_demo_passa():
    assert ala.demo_ok(HEALTH, CONTO) == (True, [])


def test_candele_in_formazione_escluse():
    assert len(ala.candele_complete(serie(), ORA)) == 60


def test_struttura_trova_bos_e_fvg():
    s = ala.trova_strutture(serie(), ora_ts=ORA)
    assert s["ok"] is True
    assert s["bos"] == 1
    assert s["tipo_zona"] == "FVG"
    assert s["ultima"]["c"] == pytest.approx(102.7)


def test_serie_laterale_non_ha_bos():
    piatte = [{"t": ORA - 60 * (60 - i), "h": 100.5, "l": 99.5, "c": 100.0} for i in range(60)]
    s = ala.trova_strutture(piatte, ora_ts=ORA)
    assert s["ok"] is False and "nessun BOS" in s["motivo"]


def test_zona_non_confermata_non_genera_segnale():
    s = ala.trova_strutture(serie(confermata=False), ora_ts=ORA)
    assert s["ok"] is False and "non toccata" in s["motivo"]


def test_candidato_ha_numeri_coinvolti():
    s = ala.trova_strutture(serie(), ora_ts=ORA)
    c = ala.calcola_candidato(s, 0.01)
    assert c["direzione"] == "BUY"
    assert c["entry"] == pytest.approx(102.7)
    assert round(c["stop"], 4) == 102.599  # livello rotto 102,6 - buffer 0,001
    assert round(c["target"], 4) == 102.902
    assert c["rr"] == pytest.approx(2.0)


def test_validazione_accetta_rr_buono():
    # candidato coerente con A2: stop_pip>=20, rr>=1.2, rr_costi coerente
    c = {"rr": 2.0, "rr_costi": 2.0, "stop_pip": 30.0, "entry": 102.7, "stop": 102.4, "target": 103.3}
    ok, m = ala.valida(c)
    assert ok and m == []


def test_validazione_rifiuta_rr_basso():
    c = {"rr": 1.2, "rr_costi": 1.1, "stop_pip": 10}
    ok, m = ala.valida(c)
    assert not ok
    assert any("A2_RIFIUTATO (distanza)" in x for x in m)


def test_valida_candidato_none_dati_mancanti():
    ok, m = ala.valida(None)
    assert not ok
    assert any("dati mancanti" in x for x in m)


def test_valida_stop_pip_none_dati_mancanti():
    c = {"rr": 2.0, "rr_costi": 2.0, "stop_pip": None}
    ok, m = ala.valida(c)
    assert not ok
    assert any("dati mancanti" in x for x in m)


def test_valida_rr_none_dati_mancanti():
    c = {"rr": None, "rr_costi": None, "stop_pip": 30.0}
    ok, m = ala.valida(c)
    assert not ok
    assert any("dati mancanti" in x for x in m)


def test_valida_stop_pip_15_rr_2_a2_distanza():
    c = {"rr": 2.0, "rr_costi": 2.0, "stop_pip": 15.0}
    ok, m = ala.valida(c)
    assert not ok
    assert any("A2_RIFIUTATO (distanza)" in x for x in m)


def test_valida_stop_pip_30_rr_11_a2_rr():
    c = {"rr": 1.1, "rr_costi": 1.0, "stop_pip": 30.0}
    ok, m = ala.valida(c)
    assert not ok
    assert any("A2_RIFIUTATO (RR)" in x for x in m)


def test_chiave_comprende_candela_assoluta_e_direzione():
    k = ala.chiave_segnale("XAUUSD", "M1", "2026-11-30T08:00:00Z", "BUY", "analista_fvg")
    assert k.count("|") == 4
    assert "2026-11-30T08:00:00Z" in k and "BUY" in k


# --- corsa ----------------------------------------------------------------

def test_dry_run_zero_post_e_proposta(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=False)
    monkeypatch.setattr(ala, "calcola_candidato", lambda s, p: {
        "entry": 102.7, "stop": 102.4, "target": 103.3, "rischio": 0.3,
        "stop_pip": 30.0, "rr": 2.0, "rr_costi": 1.8125, "direzione": "BUY"
    })
    r = ala.corsa(fetch, post, ORA)
    assert r["demo"] is True and r["candidati"] == 1
    assert chiamate == [] and r["ordini_inviati"] == 0
    assert any(e["azione"] == "proposta" for e in r["eventi"])
    assert (tmp_path / "eventi.md").exists()


def test_demo_confermata_invia_un_ordine(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    monkeypatch.setattr(ala, "calcola_candidato", lambda s, p: {
        "entry": 102.7, "stop": 102.4, "target": 103.3, "rischio": 0.3,
        "stop_pip": 30.0, "rr": 2.0, "rr_costi": 1.8125, "direzione": "BUY"
    })
    r = ala.corsa(fetch, post, ORA)
    assert len(chiamate) == 1, r["riepilogo"]
    corpo = chiamate[0][1]
    assert chiamate[0][0] == ala.URL_OPEN
    assert corpo["symbol"] == "XAUUSD" and corpo["side"] == "BUY"
    # CAPITOLO 0A: volume calcolato da sizing 0.5% equity, non fisso 0.01
    assert corpo["volume"] > 0
    assert abs(corpo["volume"] - round(corpo["volume"] / 0.01) * 0.01) < 1e-9  # multiplo del passo
    # equity 10000 * 0.5% = 50 EUR; distanza 0.3; valore_unita XAUUSD 100 => 50/(0.3*100)=1.666... -> 1.66 lotti
    assert corpo["volume"] == pytest.approx(1.66, abs=1e-6)
    assert round(corpo["sl"], 4) == 102.4 and round(corpo["tp"], 4) == 103.3
    assert r["ordini_inviati"] == 1
    assert any(e["azione"] == "aperto" for e in r["eventi"])


def test_conto_reale_zero_post(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    conto_reale = dict(CONTO, reale=True)
    def f(url):
        return HEALTH if url.endswith("/health") else conto_reale
    r = ala.corsa(f, post, ORA)
    assert chiamate == [] and r["demo"] is False
    assert any(e["azione"] == "rifiutato" for e in r["eventi"])


def test_segnali_duplicati_non_riaprono(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    monkeypatch.setattr(ala, "calcola_candidato", lambda s, p: {
        "entry": 102.7, "stop": 102.4, "target": 103.3, "rischio": 0.3,
        "stop_pip": 30.0, "rr": 2.0, "rr_costi": 1.8125, "direzione": "BUY"
    })
    prima = ala.corsa(fetch, post, ORA)
    seconda = ala.corsa(fetch, post, ORA)
    assert prima["ordini_inviati"] == 1 and seconda["ordini_inviati"] == 0
    assert len(chiamate) == 1


def test_tetto_per_asset_blocca(monkeypatch, tmp_path):
    pos = [dict(POSIZIONE, ticket=100 + i) for i in range(5)]
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True, posizioni=pos)
    monkeypatch.setattr(ala, "calcola_candidato", lambda s, p: {
        "entry": 102.7, "stop": 102.4, "target": 103.3, "rischio": 0.3,
        "stop_pip": 30.0, "rr": 2.0, "rr_costi": 1.8125, "direzione": "BUY"
    })
    r = ala.corsa(fetch, post, ORA)
    assert chiamate == []
    assert any(e["azione"] == "bloccato" and "tetto" in e["motivo"] for e in r["eventi"])


def test_http_500_non_segna_la_chiave(monkeypatch, tmp_path):
    def errore(url, corpo):
        return {"http": 500, "corpo": {}}
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True, post=errore)
    monkeypatch.setattr(ala, "calcola_candidato", lambda s, p: {
        "entry": 102.7, "stop": 102.4, "target": 103.3, "rischio": 0.3,
        "stop_pip": 30.0, "rr": 2.0, "rr_costi": 1.8125, "direzione": "BUY"
    })
    r = ala.corsa(fetch, post, ORA)
    assert len(chiamate) == 1
    assert any(e["azione"] == "rifiutato" and "HTTP 500" in e["esito"] for e in r["eventi"])
    stato = json.loads((tmp_path / "stato.json").read_text(encoding="utf-8"))
    assert stato["chiavi"] == []   # il ritento e' la cura


def serie_pullback(confermata=False):
    """BOS a 102,35 su impulso, zona FVG 102,00-102,25, ritorno del prezzo sulla zona:
    il caso reale «rottura e poi pullback». Senza conferma la candela resta sulla zona."""
    out = []
    base = ORA - 60 * 60 * 100
    for i in range(60):
        h, low, c = 100.2, 99.8, 100.0
        if i == 46:
            h, low, c = 102.0, 101.6, 101.9
        if i == 47:
            h, low, c = 102.2, 101.9, 102.1
        if i == 48:
            h, low, c = 102.4, 102.25, 102.35
        if 49 <= i <= 58:
            h, low, c = 102.28, 102.05, 102.22
        if i == 59:
            h, low, c = 102.30, 102.05, (102.40 if confermata else 102.22)
        out.append({"t": base + 60 * i, "h": h, "l": low, "c": c})
    return out


def tocca_senza_chiudere():
    """Ultima candela che tocca la zona ma NON la supera: punto in attesa di conferma."""
    return serie_pullback(False)


def test_punto_in_attesa_non_apre_e_resta_in_coda(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    monkeypatch.setattr(ala, "leggi_m1",
                        lambda asset, conv: ({"candele": tocca_senza_chiudere(),
                                              "utc_offset_seconds_applied": 7200}, None))
    r = ala.corsa(fetch, post, ORA)
    assert chiamate == [] and r["ordini_inviati"] == 0
    assert any(e["azione"] == "in_attesa" for e in r["eventi"])
    stato = json.loads((tmp_path / "stato.json").read_text(encoding="utf-8"))
    assert len(stato["coda"]) == 1, stato.get("coda")


def test_conferma_arrivata_dopo_apre_e_svuota_la_coda(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    serie_m1 = {"candele": tocca_senza_chiudere(), "utc_offset_seconds_applied": 7200}
    monkeypatch.setattr(ala, "leggi_m1", lambda asset, conv: (serie_m1, None))
    primo = ala.corsa(fetch, post, ORA)
    assert primo["ordini_inviati"] == 0 and chiamate == []
    # Al giro dopo il prezzo ha superato la zona: stessa zona, candela nuova.
    serie_m1["candele"] = serie_pullback(True)
    secondo = ala.corsa(fetch, post, ORA + 120)
    assert len(chiamate) == 1, secondo["riepilogo"]
    assert secondo["ordini_inviati"] == 1
    stato = json.loads((tmp_path / "stato.json").read_text(encoding="utf-8"))
    assert stato["coda"] == {}, stato.get("coda")


def test_punto_in_attesa_scade_e_non_lascia_ordini(monkeypatch, tmp_path):
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True)
    monkeypatch.setattr(ala, "ATTESA_MIN", 5)
    monkeypatch.setattr(ala, "leggi_m1",
                        lambda asset, conv: ({"candele": tocca_senza_chiudere(),
                                              "utc_offset_seconds_applied": 7200}, None))
    ala.corsa(fetch, post, ORA)
    lontane = serie_pullback(False)
    lontane[-1] = dict(lontane[-1], l=101.5, c=101.6)
    monkeypatch.setattr(ala, "leggi_m1",
                        lambda asset, conv: ({"candele": lontane,
                                              "utc_offset_seconds_applied": 7200}, None))
    r = ala.corsa(fetch, post, ORA + 600)
    assert chiamate == [] and r["ordini_inviati"] == 0
    stato = json.loads((tmp_path / "stato.json").read_text(encoding="utf-8"))
    assert stato["coda"] == {}, stato.get("coda")
    assert any(e["azione"] == "scaduto" for e in r["eventi"])


def test_contesto_posizioni_riporta_stessa_e_opposta_direzione():
    posizioni = [
        {"ticket": 101, "symbol": "XAUUSD", "side": "BUY", "volume": 0.01,
         "price_open": 2000.0, "sl": 1995.0},
        {"ticket": 102, "symbol": "XAUUSD", "side": "BUY", "volume": 0.02,
         "price_open": 2001.0, "sl": 1996.0},
        {"ticket": 201, "symbol": "XAUUSD", "side": "SELL", "volume": 0.01,
         "price_open": 2005.0, "sl": 2010.0},
        {"ticket": 301, "symbol": "EURUSD", "side": "BUY", "volume": 0.01,
         "price_open": 1.1, "sl": 1.09},
    ]
    ctx = ala.contesto_posizioni(posizioni, "XAUUSD", "BUY")
    assert ctx["posizioni_stessa_direzione"] == 2
    assert ctx["posizioni_opposte"] == 1
    assert ctx["tickets_stessa_direzione"] == [101, 102]
    assert ctx["tickets_opposti"] == [201]
    # rischio: (5*0.01*100) + (5*0.02*100) + (5*0.01*100) = 5 + 10 + 5 = 20
    assert ctx["rischio_aperto_stesso_asset"] == pytest.approx(20.0)
    assert "TP/chiusura anticipata" in ctx["nota_gestione"]
    assert "miste" in ctx["nota_gestione"]


def test_stessa_direzione_non_blocca_apertura_sotto_tetto(monkeypatch, tmp_path):
    # 1 posizione BUY gia' aperta sullo stesso asset: NON deve bloccare (default tetto 10).
    pos = [dict(POSIZIONE, ticket=100, side="BUY")]
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True, posizioni=pos)
    monkeypatch.setattr(ala, "calcola_candidato", lambda s, p: {
        "entry": 102.7, "stop": 102.4, "target": 103.3, "rischio": 0.3,
        "stop_pip": 30.0, "rr": 2.0, "rr_costi": 1.8125, "direzione": "BUY"
    })
    r = ala.corsa(fetch, post, ORA)
    assert len(chiamate) == 1, r["riepilogo"]
    assert r["ordini_inviati"] == 1
    ev_aperto = [e for e in r["eventi"] if e["azione"] == "aperto"]
    assert len(ev_aperto) == 1
    e = ev_aperto[0]
    assert e["posizioni_stessa_direzione"] == 1
    assert e["posizioni_opposte"] == 0
    assert e["tickets_stessa_direzione"] == [100]
    assert e["tickets_opposti"] == []
    assert "stessa direzione" in e["nota_gestione"]


def test_tetto_totale_configurato_blocca_anche_con_direzioni_miste(monkeypatch, tmp_path):
    # Tetto totale 2: 1 BUY + 1 SELL sullo stesso asset => blocco (totale, non direzione).
    pos = [dict(POSIZIONE, ticket=100, side="BUY"), dict(POSIZIONE, ticket=101, side="SELL")]
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True, posizioni=pos)
    monkeypatch.setattr(ala, "MAX_PER_ASSET", 2)
    monkeypatch.setattr(ala, "calcola_candidato", lambda s, p: {
        "entry": 102.7, "stop": 102.4, "target": 103.3, "rischio": 0.3,
        "stop_pip": 30.0, "rr": 2.0, "rr_costi": 1.8125, "direzione": "BUY"
    })
    r = ala.corsa(fetch, post, ORA)
    assert chiamate == []
    ev_blocco = [e for e in r["eventi"] if e["azione"] == "bloccato"]
    assert len(ev_blocco) == 1
    e = ev_blocco[0]
    assert "tetto totale 2" in e["motivo"]
    assert e["posizioni_stessa_direzione"] == 1
    assert e["posizioni_opposte"] == 1
    assert e["tickets_stessa_direzione"] == [100]
    assert e["tickets_opposti"] == [101]


def test_direzione_opposta_non_blocca_ma_contesto_e_chiaro(monkeypatch, tmp_path):
    # Posizione opposta (SELL) mentre il segnale e' BUY: nessun blocco cieco, contesto chiaro.
    pos = [dict(POSIZIONE, ticket=200, side="SELL")]
    fetch, post, chiamate = prepara(monkeypatch, tmp_path, abilitato=True, posizioni=pos)
    monkeypatch.setattr(ala, "calcola_candidato", lambda s, p: {
        "entry": 102.7, "stop": 102.4, "target": 103.3, "rischio": 0.3,
        "stop_pip": 30.0, "rr": 2.0, "rr_costi": 1.8125, "direzione": "BUY"
    })
    r = ala.corsa(fetch, post, ORA)
    assert len(chiamate) == 1
    ev_aperto = [e for e in r["eventi"] if e["azione"] == "aperto"][0]
    assert ev_aperto["posizioni_stessa_direzione"] == 0
    assert ev_aperto["posizioni_opposte"] == 1
    assert ev_aperto["tickets_opposti"] == [200]
    assert "direzione opposta" in ev_aperto["nota_gestione"]
