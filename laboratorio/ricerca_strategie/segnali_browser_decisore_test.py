"""Banco di prova — segnali_browser_decisore.py.

Misura il COMPORTAMENTO (non il testo del sorgente): nessuna prova guarda il codice,
tutte chiamano `esegui()`/`valuta_voce()` con risposte finte del ponte (via monkeypatch
delle funzioni `leggi_candidati`/`leggi_posizioni`, mai una vera `urlopen`) e controllano
l'esito scritto. Zero socket veri: `urllib.request.urlopen` viene anche sostituito con una
funzione che fa fallire il test se qualcuno la chiama davvero, cosi' una prova futura che
dimenticasse il monkeypatch non passerebbe in silenzio.
"""
from __future__ import annotations

import datetime as dt
import importlib
import json
import urllib.error

import pytest

import segnali_browser_decisore as decisore


def _non_chiamare_la_rete(*args, **kwargs):
    raise AssertionError("urlopen reale chiamato: il test doveva isolare la rete")


@pytest.fixture(autouse=True)
def _isola_rete_e_cartelle(tmp_path, monkeypatch):
    """Ogni prova scrive nella sua cartella e non apre MAI un socket vero."""
    monkeypatch.setattr(decisore, "RISULTATI", str(tmp_path))
    monkeypatch.setattr(decisore, "P_CURSORE", str(tmp_path / "SEGNALI_BROWSER_CURSORE.json"))
    monkeypatch.setattr(decisore, "P_DECISIONE_JSON", str(tmp_path / "DECISIONE_FINALE_PY.json"))
    monkeypatch.setattr(decisore, "P_DECISIONE_MD", str(tmp_path / "DECISIONE_FINALE_PY.md"))
    monkeypatch.setattr(decisore, "P_ORDINI_INVIATI", str(tmp_path / "ORDINI_INVIATI_PY.json"))
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", False)
    monkeypatch.setattr(decisore.urllib.request, "urlopen", _non_chiamare_la_rete)
    yield


def _voce(indicatore="pullback", asset="EURUSD", direzione="buy",
          entry=1.1000, sl=1.0975, tp=1.1060, accettato=True, tempo=None, chiave=None, pip_size=None):
    if tempo is None:
        tempo = dt.datetime.now(dt.timezone.utc).isoformat()
    if pip_size is None:
        pip_size = 0.01 if str(asset).upper().startswith("XAU") or str(asset).upper().startswith("XAG") else 0.0001
    return {
        "indicatore": indicatore, "asset": asset, "direzione": direzione,
        "entry": entry, "sl": sl, "tp": tp, "lots": 0.1, "chiave": chiave or f"{indicatore}-1",
        "accettato": accettato, "motivo": None, "tempo": tempo, "pip_size": pip_size,
    }


def _mock_rete(monkeypatch, candidati=None, errore_candidati=None,
                posizioni=(), errore_posizioni=None):
    def _leggi_candidati(dopo):
        return (candidati or [], errore_candidati)

    def _leggi_posizioni():
        return (None if errore_posizioni else list(posizioni), errore_posizioni)

    monkeypatch.setattr(decisore, "leggi_candidati", _leggi_candidati)
    monkeypatch.setattr(decisore, "leggi_posizioni", _leggi_posizioni)


# ----------------------------------------------------------------- prove


def test_segnale_valido_viene_accettato(monkeypatch):
    voce = _voce()  # RR = (1.1030-1.1000)/(1.1000-1.0990) = 3.0
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui(dopo=None)
    assert len(decisioni) == 1
    assert decisioni[0]["accettato"] is True
    assert "ACCETTATO" in decisioni[0]["motivo"]


def test_rr_sotto_soglia_viene_scartato(monkeypatch):
    # RR = (1.1005-1.1000)/(1.1000-1.0990) = 0.5 -> A2 RR
    voce = _voce(entry=1.1000, sl=1.0975, tp=1.1005)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "A2_RIFIUTATO (RR)" in decisioni[0]["motivo"]


def test_dist_pip_sotto_soglia_a2_viene_scartata(monkeypatch):
    # dist_pip = |1.1000-1.0995|/0.0001 = 5 < 6 (FX p10 arrotondato)
    voce = _voce(entry=1.1000, sl=1.0995, tp=1.1030, pip_size=0.0001)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "A2_RIFIUTATO (distanza)" in decisioni[0]["motivo"]
    assert "soglia=6.00" in decisioni[0]["motivo"] or "soglia=6" in decisioni[0]["motivo"]


def test_rr_minimo_disattivato_non_blocca(monkeypatch):
    monkeypatch.delenv("FBL_RR_MINIMO_ATTIVO", raising=False)
    voce = _voce(entry=1.1000, sl=1.0975, tp=1.1045, pip_size=0.0001)  # RR 1.8
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True


def test_rr_minimo_attivo_blocca_sotto_2(monkeypatch):
    monkeypatch.setenv("FBL_RR_MINIMO_ATTIVO", "1")
    monkeypatch.setenv("FBL_RR_MINIMO_TARGET", "2.0")
    voce = _voce(entry=1.1000, sl=1.0975, tp=1.1045, pip_size=0.0001)  # RR 1.8
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "RR_MINIMO" in decisioni[0]["motivo"]


def test_veto_macro_disattivato_non_blocca(monkeypatch):
    monkeypatch.delenv("FBL_MACRO_VETO_ATTIVO", raising=False)
    voce = _voce(entry=1.1000, sl=1.0975, tp=1.1060, pip_size=0.0001)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True


def test_veto_macro_attivo_blocca(monkeypatch):
    monkeypatch.setenv("FBL_MACRO_VETO_ATTIVO", "1")
    monkeypatch.setattr(decisore, "_valuta_veto_macro", lambda **kw: (True, "MACRO_VETO: decisione_rischio=veto eventi=NFP (flag FBL_MACRO_VETO_ATTIVO=1)"))
    voce = _voce(entry=1.1000, sl=1.0975, tp=1.1060, pip_size=0.0001)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "MACRO_VETO" in decisioni[0]["motivo"]


def test_dist_pip_xau_soglia_per_classe_non_20_fisso(monkeypatch):
    # XAUUSD: pip_size 0.1, distanza 15 pip -> sotto vecchio 20 ma sopra nuovo 11 (METALS)
    # entry 3300, sl 3298.5 => dist prezzo 1.5 / 0.1 = 15 pip
    voce = _voce(asset="XAUUSD", entry=3300.0, sl=3298.5, tp=3304.5, pip_size=0.1)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True
    assert "ACCETTATO" in decisioni[0]["motivo"]


def test_pip_size_mancante_dati_mancanti(monkeypatch):
    voce = _voce(entry=1.1000, sl=1.0975, tp=1.1060)
    voce.pop("pip_size", None)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "A2_RIFIUTATO" in decisioni[0]["motivo"]
    assert "dati mancanti" in decisioni[0]["motivo"]


def test_rr_tra_12_e_15_scartato_per_rr_min_decisore(monkeypatch):
    # RR ~1.3 >=1.2 ma <1.5 => messaggio RR_MIN_DECISORE
    voce = _voce(entry=1.1000, sl=1.0975, tp=1.10325, pip_size=0.0001)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "RR_MIN_DECISORE" in decisioni[0]["motivo"]


def test_segnale_troppo_vecchio_viene_scartato(monkeypatch):
    vecchio = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=45)).isoformat()
    voce = _voce(tempo=vecchio)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "vecchio" in decisioni[0]["motivo"]


def test_segnale_senza_tempo_viene_scartato(monkeypatch):
    voce = _voce()
    voce["tempo"] = None
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "SCARTATO" in decisioni[0]["motivo"]


def test_posizione_gia_aperta_stessa_coppia_blocca_regola_12(monkeypatch):
    voce = _voce(indicatore="sweep", asset="EURUSD", direzione="buy")
    posizioni = [{"symbol": "EURUSD", "side": "BUY", "comment": "sweep"}]
    _mock_rete(monkeypatch, candidati=[voce], posizioni=posizioni)
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "§12" in decisioni[0]["motivo"]


def test_posizione_aperta_indicatore_diverso_stesso_asset_resta_prudente(monkeypatch):
    """Nessuna indicazione di indicatore sulla posizione -> si blocca comunque (prudenza)."""
    voce = _voce(indicatore="nowick", asset="EURUSD", direzione="buy")
    posizioni = [{"symbol": "EURUSD", "side": "BUY"}]  # nessun campo che nomini l'indicatore
    _mock_rete(monkeypatch, candidati=[voce], posizioni=posizioni)
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False


def test_posizione_aperta_indicatore_diverso_dichiarato_non_blocca(monkeypatch):
    """La posizione aperta dichiara un indicatore diverso: la coppia è diversa, non blocca."""
    voce = _voce(indicatore="nowick", asset="EURUSD", direzione="buy")
    posizioni = [{"symbol": "EURUSD", "side": "BUY", "comment": "triangoli"}]
    _mock_rete(monkeypatch, candidati=[voce], posizioni=posizioni)
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True


def test_posizione_stesso_asset_direzione_opposta_non_blocca(monkeypatch):
    voce = _voce(indicatore="sweep", asset="EURUSD", direzione="buy")
    posizioni = [{"symbol": "EURUSD", "side": "SELL", "comment": "sweep"}]
    _mock_rete(monkeypatch, candidati=[voce], posizioni=posizioni)
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True


def test_segnale_scartato_dal_browser_viene_ignorato_non_rivalutato(monkeypatch):
    voce = _voce(accettato=False)
    voce["motivo"] = "stop troppo vicino"
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "IGNORATO" in decisioni[0]["motivo"]
    assert "stop troppo vicino" in decisioni[0]["motivo"]


def test_positions_irraggiungibile_scarta_per_prudenza_fail_closed(monkeypatch):
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], errore_posizioni="URLError: connection refused")
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "§12" in decisioni[0]["motivo"] or "non è verificabile" in decisioni[0]["motivo"]


def test_cursore_evita_di_rileggere_le_voci_gia_viste(monkeypatch, tmp_path):
    prima = _voce(chiave="prima", tempo="2026-12-02T10:00:00+00:00")
    seconda = _voce(chiave="seconda", tempo="2026-12-02T10:05:00+00:00")

    chiamate_dopo = []

    def _leggi_candidati(dopo):
        chiamate_dopo.append(dopo)
        if dopo is None:
            return ([prima, seconda], None)
        return ([v for v in [prima, seconda] if str(v["tempo"]) > dopo], None)

    monkeypatch.setattr(decisore, "leggi_candidati", _leggi_candidati)
    monkeypatch.setattr(decisore, "leggi_posizioni", lambda: ([], None))

    prima_corsa = decisore.esegui()
    assert len(prima_corsa) == 2
    assert chiamate_dopo[0] is None

    seconda_corsa = decisore.esegui()
    assert len(seconda_corsa) == 0  # il cursore e' avanzato: nessuna voce nuova da rivalutare
    assert chiamate_dopo[1] == "2026-12-02T10:05:00+00:00"


def test_nove_indicatori_diversi_trattati_allo_stesso_modo(monkeypatch):
    """Nessun trattamento speciale per pullback/nowick: stessa regola per tutti e nove."""
    indicatori = [
        "pullback", "nowick", "sweep", "ifvg_sweep", "ifvg_inv",
        "trendline", "hs", "hs_retest", "triangoli",
    ]
    candidati = [_voce(indicatore=i, asset="EURUSD", chiave=i) for i in indicatori]
    _mock_rete(monkeypatch, candidati=candidati, posizioni=[])
    decisioni = decisore.esegui()
    assert len(decisioni) == len(indicatori)
    assert all(d["accettato"] for d in decisioni)
    motivi = {d["motivo"].split(" ", 1)[0] for d in decisioni}
    assert motivi == {"ACCETTATO"}  # stesso esito, stesso schema di motivo per tutti


def test_nessuna_post_viene_mai_fatta(monkeypatch):
    """Il modulo non ha nessuna funzione di invio reale: lo stub non chiama la rete."""
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    # anche con la variabile accesa, la funzione di invio e' uno stub che non fa nulla
    monkeypatch.setenv("FBL_ORDINI_DEMO", "1")
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True
    # urlopen e' sostituito con una funzione che fa fallire il test se chiamata:
    # arrivare qui senza eccezioni e' la prova che non e' partita nessuna richiesta di rete.


def test_rr_non_calcolabile_senza_prezzi_viene_scartato(monkeypatch):
    voce = _voce(entry=None, sl=None, tp=None)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "A2_RIFIUTATO" in decisioni[0]["motivo"]
    assert "dati mancanti" in decisioni[0]["motivo"]


# --------------------------------------------------- PASSO 9: invio reale (solo demo)


def _conto_demo_ok():
    return {"trade_mode": 0, "reale": False, "login": decisore.LOGIN_DEMO_ATTESO,
            "server": decisore.SERVER_DEMO_ATTESO}


def _mock_conto(monkeypatch, account=None, errore_account=None, health_ok=True):
    def _get_json(url):
        if url.endswith("/account"):
            return (None, errore_account) if errore_account else (account, None)
        if url.endswith("/health"):
            return ({"status": "ok" if health_ok else "ko"}, None)
        raise AssertionError(f"GET inatteso: {url}")

    monkeypatch.setattr(decisore, "get_json", _get_json)


def _mock_post(monkeypatch, catturate: list, risposta=None, errore=None):
    def _post_json(url, corpo):
        catturate.append((url, corpo))
        return (None, errore) if errore else (risposta or {"ticket": 1}, None)

    monkeypatch.setattr(decisore, "post_json", _post_json)


def test_dry_run_default_non_manda_nulla_anche_con_verdetto_accettato(monkeypatch):
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, account=_conto_demo_ok())
    # ORDINI_DEMO_PY resta False (fixture di default): DRY-RUN
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True
    assert post_chiamate == []


def test_abilitato_ma_conto_reale_non_manda_nulla(monkeypatch):
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    conto = _conto_demo_ok()
    conto["reale"] = True
    _mock_conto(monkeypatch, account=conto)
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True  # il decisore accetta comunque il segnale
    assert post_chiamate == []  # ma l'invio resta fail-closed: conto non demo


def test_abilitato_ma_trade_mode_diverso_da_zero_non_manda_nulla(monkeypatch):
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    conto = _conto_demo_ok()
    conto["trade_mode"] = 2
    _mock_conto(monkeypatch, account=conto)
    decisore.esegui()
    assert post_chiamate == []


def test_abilitato_ma_account_irraggiungibile_non_manda_nulla_fail_closed(monkeypatch):
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, errore_account="URLError: connection refused")
    decisore.esegui()
    assert post_chiamate == []


def test_abilitato_e_conto_demo_verificato_manda_la_post_col_corpo_giusto(monkeypatch):
    voce = _voce(indicatore="pullback", asset="EURUSD", direzione="buy",
                  entry=1.1000, sl=1.0975, tp=1.1060)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, account=_conto_demo_ok())
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True
    assert len(post_chiamate) == 1
    url, corpo = post_chiamate[0]
    assert url.endswith("/order/market")
    assert corpo["symbol"] == "EURUSD"
    assert corpo["side"] == "BUY"
    assert corpo["volume"] == 0.1
    assert corpo["sl"] == 1.0975
    assert corpo["tp"] == 1.1060
    assert "pullback" in corpo["comment"]


def test_stessa_chiave_non_viene_rinviata_in_due_corse_diverse(monkeypatch, tmp_path):
    voce = _voce(chiave="chiave-fissa")
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, account=_conto_demo_ok())

    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisore.esegui()
    assert len(post_chiamate) == 1

    # seconda corsa: stessa chiave, stesso candidato (es. il browser lo riesporta) -> no POST
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    decisore.esegui(dopo=None)
    assert len(post_chiamate) == 1  # non e' salita a 2: dedup su disco, sopravvive al riavvio


def test_verdetto_scartato_non_manda_nulla(monkeypatch):
    voce = _voce(entry=1.1000, sl=1.0990, tp=1.1005)  # RR 0.5, sotto soglia: scartato
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, account=_conto_demo_ok())
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert post_chiamate == []


def test_commento_riporta_il_nome_dell_indicatore_vero_non_ea(monkeypatch):
    for indicatore in ("pullback", "nowick", "sweep"):
        voce = _voce(indicatore=indicatore, chiave=f"chiave-{indicatore}",
                      entry=1.1000, sl=1.0975, tp=1.1060)
        _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
        monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
        post_chiamate = []
        _mock_post(monkeypatch, post_chiamate)
        _mock_conto(monkeypatch, account=_conto_demo_ok())
        decisore.esegui()
        assert len(post_chiamate) == 1, indicatore
        assert indicatore in post_chiamate[0][1]["comment"]
        assert post_chiamate[0][1]["comment"] != "EA"
        assert "EA" not in post_chiamate[0][1]["comment"].upper().replace(indicatore.upper(), "")


def test_segnale_scaduto_non_viene_inviato_anche_se_accettabile(monkeypatch):
    vecchio = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=45)).isoformat()
    voce = _voce(tempo=vecchio)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, account=_conto_demo_ok())
    decisore.esegui()
    assert post_chiamate == []  # scartato per eta' prima ancora di arrivare all'invio


def test_post_rifiutata_dal_ponte_non_registra_la_chiave_come_inviata(monkeypatch):
    voce = _voce(chiave="chiave-rifiutata")
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    _mock_conto(monkeypatch, account=_conto_demo_ok())

    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    _mock_post(monkeypatch, [], errore="URLError: 500 Internal Server Error")
    decisore.esegui()
    assert decisore.leggi_ordini_inviati() == set()  # nessuna POST riuscita: nessuna chiave registrata


def test_health_non_ok_blocca_l_invio(monkeypatch):
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, account=_conto_demo_ok(), health_ok=False)
    decisore.esegui()
    assert post_chiamate == []


# --------------------------------------------- Punto 12: tetto per asset e master (loop)


def test_tetto_per_asset_raggiunto_scarta_anche_se_valido_per_12(monkeypatch):
    """Due posizioni già aperte su EURUSD (indicatori diversi): col tetto a 2, il terzo
    segnale viene scartato per il tetto, anche se §12 (indicatore+asset+direzione) lo
    avrebbe accettato (indicatore diverso, nessun conflitto §12)."""
    voce = _voce(indicatore="sweep", asset="EURUSD", direzione="buy", chiave="nuovo")
    posizioni = [
        {"symbol": "EURUSD", "side": "BUY", "comment": "pullback"},
        {"symbol": "EURUSD", "side": "SELL", "comment": "nowick"},
    ]
    monkeypatch.setattr(decisore, "MAX_POSIZIONI_PER_ASSET", 2)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=posizioni)
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is False
    assert "tetto" in decisioni[0]["motivo"].lower()
    assert "2" in decisioni[0]["motivo"]


def test_tetto_per_asset_non_raggiunto_non_scarta(monkeypatch):
    voce = _voce(indicatore="sweep", asset="EURUSD", direzione="buy", chiave="nuovo")
    posizioni = [{"symbol": "EURUSD", "side": "BUY", "comment": "pullback"}]
    monkeypatch.setattr(decisore, "MAX_POSIZIONI_PER_ASSET", 2)
    _mock_rete(monkeypatch, candidati=[voce], posizioni=posizioni)
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True


def test_tetto_per_asset_zero_significa_nessun_tetto(monkeypatch):
    voce = _voce(indicatore="sweep", asset="EURUSD", direzione="buy", chiave="nuovo")
    posizioni = [
        {"symbol": "EURUSD", "side": "BUY", "comment": "pullback"},
        {"symbol": "EURUSD", "side": "SELL", "comment": "nowick"},
        {"symbol": "EURUSD", "side": "BUY", "comment": "sweep_altro"},
    ]
    # MAX_POSIZIONI_PER_ASSET resta il default (0, nessun pannello): nessuna regressione.
    _mock_rete(monkeypatch, candidati=[voce], posizioni=posizioni)
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True


def test_master_spento_blocca_invio_reale_anche_con_ordini_demo_py_acceso(monkeypatch):
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    monkeypatch.setattr(decisore, "MASTER_SPENTO", True)
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, account=_conto_demo_ok())
    decisioni = decisore.esegui()
    assert decisioni[0]["accettato"] is True  # il verdetto del decisore non cambia
    assert post_chiamate == []  # ma l'invio reale resta bloccato dal master del pannello


def test_master_assente_non_cambia_il_comportamento_di_oggi(monkeypatch):
    """Pannello mai salvato (MASTER_SPENTO resta il default False): invio reale come oggi."""
    voce = _voce()
    _mock_rete(monkeypatch, candidati=[voce], posizioni=[])
    monkeypatch.setattr(decisore, "ORDINI_DEMO_PY", True)
    # MASTER_SPENTO non viene toccato: resta il default letto dall'ambiente (False nei test).
    post_chiamate = []
    _mock_post(monkeypatch, post_chiamate)
    _mock_conto(monkeypatch, account=_conto_demo_ok())
    decisore.esegui()
    assert len(post_chiamate) == 1  # invio reale avviene come prima dell'introduzione del master


# -------------------------------------------- Punto 12: mapping pannello -> ambiente (loop)


def test_loop_rr_minimo_del_pannello_sostituisce_il_default_fisso(monkeypatch):
    import segnali_browser_decisore_loop as loop

    dati = {"generale": {"rrMinimo": 2.0}}
    env = loop.env_da_impostazioni_py(dati, {"ALTRO": "resta"})
    assert env["FBL_RR_MIN_DECISORE"] == "2.0"
    assert env["ALTRO"] == "resta"


def test_loop_tetto_asset_del_pannello_arriva_alla_variabile_del_decisore(monkeypatch):
    import segnali_browser_decisore_loop as loop

    dati = {"generale": {"tettoAsset": 3}}
    env = loop.env_da_impostazioni_py(dati, {})
    assert env["FBL_MAX_POSIZIONI_PER_ASSET_PY"] == "3"


def test_loop_ponte_irraggiungibile_su_impostazioni_bot_nessuna_regressione(monkeypatch):
    import segnali_browser_decisore_loop as loop

    def _urlopen_fallisce(*args, **kwargs):
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(loop.urllib.request, "urlopen", _urlopen_fallisce)
    dati = loop.leggi_impostazioni_bot()
    assert dati is None
    base = {"FBL_RR_MIN_DECISORE": "1.5", "ALTRO": "invariato"}
    env = loop.env_da_impostazioni_py(dati, base)
    assert env == base  # nessun cambiamento: stessi default di sempre


def test_loop_master_false_dal_pannello_imposta_la_variabile_di_blocco(monkeypatch):
    import segnali_browser_decisore_loop as loop

    dati = {"master": False, "generale": {}}
    env = loop.env_da_impostazioni_py(dati, {})
    assert env["FBL_MASTER_BOT_PY"] == "0"


def test_loop_master_assente_non_tocca_la_variabile_di_blocco(monkeypatch):
    import segnali_browser_decisore_loop as loop

    dati = {"generale": {"rrMinimo": 1.8}}  # pannello salvato, ma senza il campo 'master'
    env = loop.env_da_impostazioni_py(dati, {"ESISTENTE": "1"})
    assert "FBL_MASTER_BOT_PY" not in env
    assert env["ESISTENTE"] == "1"


def test_output_scritto_su_disco_contiene_tutte_le_voci(monkeypatch, tmp_path):
    voce1 = _voce(indicatore="pullback", chiave="a")
    voce2 = _voce(indicatore="nowick", chiave="b", entry=1.1, sl=1.099, tp=1.1005)
    _mock_rete(monkeypatch, candidati=[voce1, voce2], posizioni=[])
    decisore.esegui()
    with open(decisore.P_DECISIONE_JSON, "r", encoding="utf-8") as f:
        salvato = json.load(f)
    assert len(salvato) == 2
    with open(decisore.P_DECISIONE_MD, "r", encoding="utf-8") as f:
        testo_md = f.read()
    assert "pullback" in testo_md and "nowick" in testo_md
