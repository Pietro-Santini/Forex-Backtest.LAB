"""Esiti del registro, soglia di confidenza e rifiuti del ponte — prove di comportamento.

DIFETTO MISURATO (3 dicembre 2026, numeri veri del registro):
  - REGISTRO_TRADE_LIVE.json: 7442 righe, 0 con ticket, 0 esito INVIATO; oggi 1588 righe
    (1570 SCARTATO + 18 NON INVIATO), mentre il ponte (ordini_ponte.json) aveva eseguito
    30 aperture con commento FBL-Demo-*. Il registro salvava l'ULTIMA VALUTAZIONE della
    stessa opportunita' riprocessata ("tetto 10 posizioni per asset raggiunto"), non
    l'esito della POST reale.
  - 831 righe con invio_tentato=True, TUTTE sotto SCARTATO (521 con HTTP 502, 310 con
    HTTP 400): gli errori del ponte erano vestiti da scarto interno.
  - Nessun conteggio dei rifiuti del ponte per giorno/ora/asset/tipo di errore.
  - Confidenza: 7447 righe su 7447 con punteggio 95/100 (satura), quindi il punteggio
    non distingueva niente; non esisteva una soglia.

Queste provano le cure: PRONTO_INVIO / INVIATO / RIFIUTATO_PONTE distinti, ticket e deal
dalla risposta del ponte, RIFIUTI_PONTE.md aggiornato a ogni corsa, il giornale
ESITI_POST.jsonl che non perde la prova dell'esecuzione, e la soglia di confidenza
FBL_SOGLIA_CONFIDENZA usata accanto agli altri filtri.

Nessuna prova usa la rete reale: il ponte e' un finto (funzioni gonfiate). Nessun ordine
parte davvero: in modalita' LIVE la POST e' una funzione sostituita.
"""
from __future__ import annotations

import datetime as dt
import importlib
import json
import os
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

mod = importlib.import_module("esecutore_demo_live")

BARRA = "2026-12-03T10:15:00Z"


def ricarica_modulo():
    """Ricarica il modulo: le costanti (SOGLIA_CONFIDENZA e le altre) si rileggono
    dalle variabili d'ambiente, come fa il programma vero a ogni avvio."""
    sys.modules.pop("esecutore_demo_live", None)
    return importlib.import_module("esecutore_demo_live")


def opp(**campi) -> dict:
    """Opportunita' XAUUSD valida: passa tutti i filtri (RR 2, stop 10 pip, nessuno
    scarto col prezzo vivo). La confidenza e' un campo a parte: la decidono le prove."""
    base = {
        "timestamp_utc": "2026-12-03T10:16:41Z",
        "barra_utc": BARRA,
        "asset": "XAUUSD",
        "timeframe": "M5",
        "sessione": "London (07-16 UTC)",
        "nome_formazione": "choch_mss",
        "direzione": 1,
        "in_formazione": True,
        "livelli": {},
        "motivo": "prova",
        "entry": 3690.0,
        "sl": 3680.0,
        "tp": 3710.0,
        "rr": 2.0,
        "pip_size": 0.01,
        "valore_unita_euro": 100.0,
        "checklist": {"passo_01": {"esito": "ok", "nota": "prova"}},
    }
    base.update(campi)
    return base


def confidenza(punteggio, etichetta="media") -> dict:
    return {"punteggio": punteggio, "etichetta": etichetta}


@pytest.fixture(autouse=True)
def niente_scritture_in_risultati(monkeypatch, tmp_path):
    """Nessuna prova deve scrivere dentro risultati/ del progetto: il ponte finto non
    tocca il disco del repository, solo la cartella temporanea della prova."""
    for nome in ("P_ESITI_POST", "P_RIFIUTI_JSON", "P_RIFIUTI_MD"):
        if hasattr(mod, nome):
            monkeypatch.setattr(mod, nome, str(tmp_path / nome))
    yield


def prezzi() -> dict:
    return {"XAUUSD": {"prezzo": 3690.0, "timestamp_utc": BARRA, "fonte": "prova"}}


def valuta_segnale(segnale: dict) -> dict:
    return mod.valuta(segnale, prezzi(), {}, slot=10, inviati_oggi=0, equity=10000.0,
                      posizioni_per_asset={}, posizioni=[], reg={}, segnali_gia_visti=set())


# ============================================================ soglia di confidenza


def test_confidenza_sotto_la_soglia_viene_scartata(monkeypatch):
    """60/100 con soglia 80: il segnale NON parte, con il motivo nello stile esistente."""
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 80.0)
    riga = valuta_segnale(opp(confidenza=confidenza(60)))
    assert riga["esito"] == "SCARTATO"
    assert riga["motivo"] == "confidenza 60/100 sotto la soglia 80"
    assert riga["confidenza_punteggio"] == 60
    assert riga["soglia_confidenza"] == 80


def test_conto_non_ok_logga_arbitro_shadow(monkeypatch, tmp_path):
    """Branch conto non ok: deve comunque registrare shadow arbitro (buco P0-4)."""
    chiamate = []
    monkeypatch.setattr(mod, "_log_arbitro_shadow", lambda riga, fonte: chiamate.append((fonte, riga.get("esito"), riga.get("motivo"))))
    monkeypatch.setattr(mod, "RISULTATI", str(tmp_path))
    monkeypatch.setattr(mod, "P_OPPORTUNITA", str(tmp_path / "OPPORTUNITA_LIVE.json"))
    monkeypatch.setattr(mod, "P_VALID_MD", str(tmp_path / "VALIDAZIONI_LIVE_SALE.md"))
    monkeypatch.setattr(mod, "P_VALID_JSON", str(tmp_path / "VALIDAZIONI_LIVE_SALE.json"))
    monkeypatch.setattr(mod, "P_REG_JSON", str(tmp_path / "REGISTRO_TRADE_LIVE.json"))
    monkeypatch.setattr(mod, "P_REG_MD", str(tmp_path / "REGISTRO_TRADE_LIVE.md"))
    monkeypatch.setattr(mod, "P_REG_CSV", str(tmp_path / "REGISTRO_TRADE_LIVE.csv"))
    monkeypatch.setattr(mod, "P_REPORT", str(tmp_path / "DRY_RUN_REPORT.md"))
    monkeypatch.setattr(mod, "P_RIFIUTI_JSON", str(tmp_path / "RIFIUTI_PONTE.json"))
    monkeypatch.setattr(mod, "P_RIFIUTI_MD", str(tmp_path / "RIFIUTI_PONTE.md"))
    monkeypatch.setattr(mod, "P_ESITI_POST", str(tmp_path / "ESITI_POST.jsonl"))
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(tmp_path / "PARAMETRI_STRATEGIA.json"))
    monkeypatch.setattr(mod, "verifica_conto", lambda *a, **k: {"ok": False, "motivi": ["conto non demo"], "controlli": {}})
    monkeypatch.setattr(mod, "carica_opportunita", lambda: ([opp(confidenza=confidenza(90, "alta"))], 0, None))
    if hasattr(mod, "legge_validazioni"):
        monkeypatch.setattr(mod, "legge_validazioni", lambda: {})
    if hasattr(mod, "leggi_validazioni"):
        monkeypatch.setattr(mod, "leggi_validazioni", lambda: {})
    monkeypatch.setattr(mod, "carica_registro", lambda: {"tentativi": []})
    if hasattr(mod, "ripara_registro_da_giornale"):
        monkeypatch.setattr(mod, "ripara_registro_da_giornale", lambda reg: 0)
    if hasattr(mod, "risolvi_pronto_invio"):
        monkeypatch.setattr(mod, "risolvi_pronto_invio", lambda reg: 0)
    if hasattr(mod, "indice_gia_processati"):
        monkeypatch.setattr(mod, "indice_gia_processati", lambda reg: set())
    if hasattr(mod, "indici_segnale_gia_processati"):
        monkeypatch.setattr(mod, "indici_segnale_gia_processati", lambda reg: set())
    for name in ["registra_snapshot_parametri_corsa", "scrivi_registro", "scrivi_rifiuti", "scrivi_report"]:
        if hasattr(mod, name):
            monkeypatch.setattr(mod, name, lambda *a, **k: None)
    monkeypatch.setattr(mod, "valuta_e_persisti_challenge", lambda *a, **k: {"stato": "ok", "motivo": "ok"})
    monkeypatch.setattr(mod, "RIPREZZA", False)
    # disattiva eventuali dipendenze esterne
    prova = {
        "esito_complessivo": "OK",
        "posizioni_finte": 0,
        "soglia_confidenza": 80,
        "caso_A_XAUUSD": {"esito": "OK", "motivo": "ok", "superata": False},
        "caso_B_EURUSD": {"esito": "OK", "motivo": "ok", "superata": False},
        "caso_C_confidenza": {"esito": "OK", "motivo": "ok", "superata": False},
    }
    for name, val in [("carica_stato_sfida", lambda *a, **k: {}), ("leggi_posizioni", lambda *a, **k: ([], None)), ("conta_posizioni_per_asset", lambda *a, **k: {}), ("carica_opportunita_da_ml_post_trade", lambda *a, **k: []), ("leggi_impostazioni_bot", lambda *a, **k: None), ("config_conto_da_dati_bot", lambda *a, **k: {"modalita": "demo", "tipo_challenge": "demo"}), ("applica_soglia_confidenza", lambda *a, **k: (80, "test")), ("prova_interna_tetto_asset", lambda *a, **k: prova), ("percorso_journal_esiti_post", lambda *a, **k: str(tmp_path / "ESITI_POST.jsonl"))]:
        if hasattr(mod, name):
            monkeypatch.setattr(mod, name, val)
    try:
        mod.main()
    except KeyError:
        # il report finale puo' richiedere chiavi config non rilevanti per questo test;
        # il comportamento sotto test (shadow log) avviene prima.
        pass
    assert len(chiamate) >= 1
    assert chiamate[0][0] == "conto_non_ok"
    assert chiamate[0][1] == "SCARTATO"


def test_veto_macro_disattivato_non_blocca(monkeypatch):
    monkeypatch.delenv("FBL_MACRO_VETO_ATTIVO", raising=False)
    riga = valuta_segnale(opp(confidenza=confidenza(90, "alta")))
    assert riga["esito"] != "SCARTATO" or "MACRO_VETO" not in str(riga.get("motivo"))


def test_rr_minimo_disattivato_non_blocca(monkeypatch):
    monkeypatch.delenv("FBL_RR_MINIMO_ATTIVO", raising=False)
    riga = valuta_segnale(opp(confidenza=confidenza(90, "alta")))
    assert riga["esito"] != "SCARTATO" or "RR_MINIMO" not in str(riga.get("motivo"))


def test_rr_minimo_attivo_blocca_sotto_2(monkeypatch):
    monkeypatch.setenv("FBL_RR_MINIMO_ATTIVO", "1")
    monkeypatch.setenv("FBL_RR_MINIMO_TARGET", "2.0")
    # RR 1.8: distanza 5.0 (>=0.10% floor), tp 3699 => RR 1.8
    riga = valuta_segnale(opp(confidenza=confidenza(90, "alta"), entry=3690.0, sl=3685.0, tp=3699.0))
    assert riga["esito"] == "SCARTATO"
    assert "RR_MINIMO" in str(riga.get("motivo"))


def test_veto_macro_attivo_blocca_apertura(monkeypatch):
    monkeypatch.setenv("FBL_MACRO_VETO_ATTIVO", "1")
    monkeypatch.setattr(mod, "_valuta_veto_macro", lambda **kw: (True, "MACRO_VETO: decisione_rischio=veto eventi=NFP (flag FBL_MACRO_VETO_ATTIVO=1)"))
    riga = valuta_segnale(opp(confidenza=confidenza(90, "alta")))
    assert riga["esito"] == "SCARTATO"
    assert "MACRO_VETO" in str(riga.get("motivo"))


def test_confidenza_sopra_la_soglia_supera_i_filtri(monkeypatch):
    """Lo STESSO segnale con confidenza 90/100 passa: la differenza sta solo nel punteggio."""
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 80.0)
    riga = valuta_segnale(opp(confidenza=confidenza(90, "alta")))
    assert riga["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert "sotto la soglia" not in riga["motivo"]
    assert "confidenza 90/100 (soglia 80)" in riga["motivo"]


def test_confidenza_al_limite_della_soglia_passa(monkeypatch):
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 80.0)
    riga = valuta_segnale(opp(confidenza=confidenza(80)))
    assert riga["esito"] in ("DRY-RUN", "PRONTO_INVIO")


def test_confidenza_non_dichiara_non_blocca(monkeypatch):
    """Senza punteggio non si inventa uno scarto: il rigo resta senza punteggio."""
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 80.0)
    riga = valuta_segnale(opp())
    assert riga["confidenza_punteggio"] is None
    assert riga["esito"] in ("DRY-RUN", "PRONTO_INVIO")


def test_soglia_dalla_variabile_d_ambiente(monkeypatch):
    """FBL_SOGLIA_CONFIDENZA=70: 60 scarta, 75 passa (due confidenze diverse, una soglia)."""
    monkeypatch.setenv("FBL_SOGLIA_CONFIDENZA", "70")
    monkeypatch.setenv("FBL_UNA_POSIZIONE_PER_STRATEGIA", "0")
    edl = ricarica_modulo()
    try:
        assert edl.SOGLIA_CONFIDENZA == 70.0
        segnale_basso = edl.valuta(opp(confidenza=confidenza(60)), prezzi(), {},
                                   slot=10, inviati_oggi=0, equity=10000.0)
        assert segnale_basso["esito"] == "SCARTATO"
        assert "sotto la soglia 70" in segnale_basso["motivo"]
        segnale_alto = edl.valuta(opp(confidenza=confidenza(75)), prezzi(), {},
                                  slot=10, inviati_oggi=0, equity=10000.0)
        assert segnale_alto["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    finally:
        monkeypatch.delenv("FBL_SOGLIA_CONFIDENZA", raising=False)
        monkeypatch.delenv("FBL_UNA_POSIZIONE_PER_STRATEGIA", raising=False)
        ricarica_modulo()


def test_soglia_illeggibile_torna_al_default(monkeypatch):
    """Valore illeggibile -> default del modulo, mai un'invenzione: la scelta resta
    dichiarata e la prova misura il NUMERO del default (70 dal 4 dicembre 2026,
    ricalibrato sui segnali che prendevano 73-78 e venivano respinti con 80)."""
    monkeypatch.setenv("FBL_SOGLIA_CONFIDENZA", "sessanta")
    edl = ricarica_modulo()
    try:
        assert edl.SOGLIA_CONFIDENZA == edl.SOGLIA_CONFIDENZA_DEFAULT == 70.0
    finally:
        monkeypatch.delenv("FBL_SOGLIA_CONFIDENZA", raising=False)
        ricarica_modulo()


def test_report_dice_quanti_segnali_respinge_la_soglia_per_punteggio(tmp_path, monkeypatch):
    """La misura permanente della soglia (4 dicembre 2026): il report conta quanti segnali
    sono stati respinti, per punteggio. Serve a ricalibrare il numero sui dati, non
    sull'impressione: con il default di ieri erano 60 righe a 78 e 16 a 73."""
    monkeypatch.setattr(mod, "P_RIFIUTI_JSON", str(tmp_path / "RIFIUTI_PONTE.json"))
    monkeypatch.setattr(mod, "P_RIFIUTI_MD", str(tmp_path / "RIFIUTI_PONTE.md"))
    righe = [
        {"esito": "SCARTATO", "confidenza_punteggio": 78,
         "motivo": "confidenza 78/100 sotto la soglia 80"},
        {"esito": "SCARTATO", "confidenza_punteggio": 73,
         "motivo": "confidenza 73/100 sotto la soglia 80"},
        {"esito": "INVIATO", "confidenza_punteggio": 95, "motivo": "ticket", "ticket": 1},
    ]
    s = mod.statistiche(righe, lette=3, duplicate=0, gia=0, posizioni_aperte=0, slot=10,
                        conto={}, validazioni={})
    assert s["scartati_per_confidenza"] == {"78": 1, "73": 1}, s["scartati_per_confidenza"]
    assert "95" not in s["scartati_per_confidenza"], "i segnali passati non sono respinti"


def test_soglia_letta_dal_pannello_impostazioni_bot(monkeypatch):
    """Nessuna variabile d'ambiente, pannello con sogliaConfidenza: quella comanda."""
    monkeypatch.delenv("FBL_SOGLIA_CONFIDENZA", raising=False)
    monkeypatch.setattr(mod, "leggi_impostazioni_bot",
                        lambda **kw: {"generale": {"tettoAsset": 5, "sogliaConfidenza": 70}})
    soglia, origine = mod.applica_soglia_confidenza()
    assert soglia == 70.0
    assert "pannello" in origine


def test_variabile_d_ambiente_vince_sul_pannello(monkeypatch):
    """In produzione il loop mette il valore del pannello nell'ambiente: se succede
    che le due strade dicano numeri diversi, comanda la variabile, non il pannello."""
    monkeypatch.setenv("FBL_SOGLIA_CONFIDENZA", "65")
    monkeypatch.setattr(mod, "leggi_impostazioni_bot",
                        lambda **kw: {"generale": {"sogliaConfidenza": 70}})
    soglia, origine = mod.applica_soglia_confidenza()
    assert soglia == 65.0
    assert "ambiente" in origine
    monkeypatch.delenv("FBL_SOGLIA_CONFIDENZA", raising=False)


def test_pannello_senza_il_campo_lascia_il_default(monkeypatch):
    monkeypatch.delenv("FBL_SOGLIA_CONFIDENZA", raising=False)
    monkeypatch.setattr(mod, "leggi_impostazioni_bot",
                        lambda **kw: {"generale": {"tettoAsset": 5, "rrMinimo": 1.5}})
    assert mod.soglia_confidenza_da_pannello({"generale": {"tettoAsset": 5}}) is None
    soglia, _ = mod.applica_soglia_confidenza()
    assert soglia == mod.SOGLIA_CONFIDENZA_DEFAULT


def test_pannello_fuori_scala_viene_ignorato(monkeypatch):
    assert mod.soglia_confidenza_da_pannello({"generale": {"sogliaConfidenza": 140}}) is None
    assert mod.soglia_confidenza_da_pannello({"generale": {"sogliaConfidenza": "ottanta"}}) is None
    assert mod.soglia_confidenza_da_pannello(None) is None


def test_ponte_che_non_risponde_lascia_il_default(monkeypatch):
    monkeypatch.delenv("FBL_SOGLIA_CONFIDENZA", raising=False)
    monkeypatch.setattr(mod, "leggi_impostazioni_bot",
                        lambda **kw: (_ for _ in ()).throw(OSError("ponte spento")))
    soglia, _ = mod.applica_soglia_confidenza()
    assert soglia == mod.SOGLIA_CONFIDENZA_DEFAULT


def test_soglia_anche_sulla_riprezzatura():
    """La riprezzatura non deve rimandare quello che valuta() rifiuta per confidenza."""
    riga = valuta_segnale(opp(confidenza=confidenza(60)))
    conto = {"account": {"balance": 5700.0}}
    monkey_mod = mod
    vecchia = monkey_mod.SOGLIA_CONFIDENZA
    monkey_mod.SOGLIA_CONFIDENZA = 80.0
    try:
        out = mod.riprezza_riga(riga, conto=conto, posizioni=[], slot=10,
                                inviati_oggi=0, reg={})
        assert out["esito"] == "NON INVIATO"
        assert "confidenza 60/100 sotto la soglia 80" in out["motivo"]
        assert out["invio_tentato"] is False
    finally:
        monkey_mod.SOGLIA_CONFIDENZA = vecchia


# ============================================== esiti: PRONTO_INVIO / INVIATO / RIFIUTATO


def ponte_finto(monkeypatch, risposta=None, errore=None, ticket_posizioni=None):
    """Ponte finto: verifica demo ok, POST con l'esito scelto, /positions con ticket."""
    monkeypatch.setattr(mod, "MODALITA", "LIVE")
    monkeypatch.setattr(mod, "verifica_conto", lambda: {
        "ok": True, "motivi": [], "controlli": {"login": "10013846026",
                                                "server": "MetaQuotes-Demo"}})
    chiamate = []

    def falso_post(url, corpo):
        chiamate.append((url, corpo))
        return risposta, errore

    monkeypatch.setattr(mod, "post_json", falso_post)
    monkeypatch.setattr(mod, "ticket_da_posizioni",
                        lambda asset, direzione, commento: ticket_posizioni)
    return chiamate


def test_valuta_in_live_lascia_pronto_invio_non_inviato(monkeypatch):
    """Tutti i filtri superati e la POST sta per partire: PRONTO_INVIO, non INVIATO."""
    monkeypatch.setattr(mod, "MODALITA", "LIVE")
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga["esito"] == "PRONTO_INVIO"
    assert "PRONTO_INVIO" in riga["motivo"]
    assert riga["ticket"] is None


def test_ordine_eseguito_produce_inviato_con_ticket_deal_e_prezzo(monkeypatch):
    """La cura del difetto principale: un ordine eseguito deve finire nel registro
    come INVIATO, col ticket e il deal presi dalla risposta del ponte."""
    chiamate = ponte_finto(
        monkeypatch,
        risposta={"ticket": 152844530297, "deal": 778899, "price": 3690.12,
                  "volume": 0.28},
        errore=None,
    )
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "INVIATO"
    assert esito["ticket"] == 152844530297
    assert esito["deal"] == 778899
    assert esito["prezzo_eseguito"] == 3690.12
    assert esito["volume_eseguito"] == 0.28
    assert esito["invio_tentato"] is True
    assert "ticket 152844530297" in esito["motivo"]
    assert len(chiamate) == 1
    assert chiamate[0][1]["comment"].startswith("FBL-Demo-")


def test_rifiuto_502_del_ponte_non_e_uno_scarto(monkeypatch):
    """Il ponte ha detto no (502): NON SCARTATO, ma RIFIUTATO_PONTE col codice HTTP."""
    ponte_finto(monkeypatch, risposta=None,
                errore="HTTPError: HTTP Error 502: Bad Gateway")
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "RIFIUTATO_PONTE"
    assert esito["esito"] != "SCARTATO"
    assert esito["codice_http_ponte"] == "502"
    assert "HTTP 502" in esito["motivo"]
    assert "502" in str(esito["tipo_errore_ponte"])
    assert esito["invio_tentato"] is True


def test_timeout_del_ponte_non_e_uno_scarto(monkeypatch):
    ponte_finto(monkeypatch, risposta=None, errore="TimeoutError: timed out")
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "RIFIUTATO_PONTE"
    assert esito["codice_http_ponte"] is None
    assert "TimeoutError" in esito["tipo_errore_ponte"]
    assert "ponte ha rifiutato" in esito["motivo"]


def test_risposta_senza_ticket_non_e_uno_scarto(monkeypatch):
    ponte_finto(monkeypatch, risposta={"errore": "volume fuori dai limiti"}, errore=None)
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "RIFIUTATO_PONTE"
    assert "senza ticket" in esito["tipo_errore_ponte"]
    assert esito["ticket"] is None


def test_risposta_perduta_ma_posizione_aperta_torna_inviato(monkeypatch):
    """Il caso che ha prodotto '0 INVIATO': la risposta HTTP e' perduta (502) ma
    l'ordine risulta eseguito in GET /positions, col commento che abbiamo mandato.
    Il rigo deve dire INVIATO col ticket, non SCARTATO."""
    ponte_finto(monkeypatch, risposta=None,
                errore="HTTPError: HTTP Error 502: Bad Gateway",
                ticket_posizioni={"ticket": 152844600900, "prezzo_eseguito": 3690.5,
                                  "volume_eseguito": 0.28})
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "INVIATO"
    assert esito["ticket"] == 152844600900
    assert esito["ticket_recuperato"] is True
    assert "502" in esito["motivo"] and "GET /positions" in esito["motivo"]


def test_dry_run_non_parte_nessuna_post(monkeypatch):
    monkeypatch.setattr(mod, "MODALITA", "DRY-RUN")

    def post_vietata(url, corpo):
        raise AssertionError("POST chiamata in DRY-RUN")

    monkeypatch.setattr(mod, "post_json", post_vietata)
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "DRY-RUN"
    assert esito["invio_tentato"] is False
    assert "nessun POST" in esito["motivo"]


def test_filtri_interni_restano_scartati(monkeypatch):
    """Uno scarto interno resta SCARTATO: non tutto diventa RIFIUTATO_PONTE."""
    monkeypatch.setattr(mod, "SOGLIA_CONFIDENZA", 80.0)
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta"), tp=3690.5))  # RR < 1,5
    assert riga["esito"] == "SCARTATO"
    assert "RR" in riga["motivo"]
    assert riga["codice_http_ponte"] is None
    assert riga["tipo_errore_ponte"] is None


# ================================================== giornale ESITI_POST e riparazione


def test_giornale_ripara_una_riga_rifiutata_dal_ponte(monkeypatch, tmp_path):
    """Il giornale conserva l'esito VERO della POST: una riga RIFIUTATO_PONTE con una
    voce INVIATO per lo stesso id torna INVIATO col ticket."""
    monkeypatch.setattr(mod, "P_ESITI_POST", str(tmp_path / "ESITI_POST.jsonl"))
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    riga["esito"] = "RIFIUTATO_PONTE"
    riga["tipo_errore_ponte"] = "HTTP 502 (HTTPError)"
    riga["codice_http_ponte"] = "502"
    giornale = dict(riga)
    giornale["esito"] = "INVIATO"
    giornale["ticket"] = 152844530297
    mod.giornale_post(giornale, "post_eseguita_recuperata_da_positions")

    reg = {"tentativi": [riga]}
    riparate = mod.ripara_registro_da_giornale(reg)
    assert riparate == 1
    assert reg["tentativi"][0]["esito"] == "INVIATO"
    assert reg["tentativi"][0]["ticket"] == 152844530297


def test_giornale_recupera_il_rigo_perso_prima_del_salvataggio(monkeypatch, tmp_path):
    """Il rigo non era nel registro (processo morto fra POST e salvataggio): il
    giornale lo riscrive, con il suo esito vero."""
    monkeypatch.setattr(mod, "P_ESITI_POST", str(tmp_path / "ESITI_POST.jsonl"))
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    riga["esito"] = "INVIATO"
    riga["ticket"] = 4242
    mod.giornale_post(riga, "post_eseguita")

    reg = {"tentativi": []}
    riparate = mod.ripara_registro_da_giornale(reg)
    assert riparate == 1
    assert len(reg["tentativi"]) == 1
    assert reg["tentativi"][0]["ticket"] == 4242
    assert reg["tentativi"][0]["esito"] == "INVIATO"
    assert reg["tentativi"][0]["riga_recuperata_da_giornale"] is True


def test_giornale_non_tocca_un_rigo_che_ha_gia_il_ticket(monkeypatch, tmp_path):
    monkeypatch.setattr(mod, "P_ESITI_POST", str(tmp_path / "ESITI_POST.jsonl"))
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    riga["esito"] = "INVIATO"
    riga["ticket"] = 111
    mod.giornale_post(riga, "post_eseguita")
    reg = {"tentativi": [riga]}
    assert mod.ripara_registro_da_giornale(reg) == 0
    assert reg["tentativi"][0]["ticket"] == 111


def test_giornale_assente_non_rompe_la_riparazione(monkeypatch, tmp_path):
    monkeypatch.setattr(mod, "P_ESITI_POST", str(tmp_path / "non_esiste.jsonl"))
    assert mod.ripara_registro_da_giornale({"tentativi": []}) == 0


# ============================================================ RIFIUTI_PONTE.md / .json


def riga_rifiuto(asset="XAUUSD", ora="10", codice="502", tipo="HTTP 502 (HTTPError)",
                 giorno="2026-12-03", id_opp="aaaa1111") -> dict:
    return {
        "id_opportunita": id_opp,
        "timestamp_rilevamento_utc": f"{giorno}T{ora}:15:00Z",
        "asset": asset, "direzione_testo": "LONG", "nome_formazione": "choch_mss",
        "esito": "RIFIUTATO_PONTE", "motivo": "PRONTO_INVIO ma il ponte ha rifiutato",
        "codice_http_ponte": codice, "tipo_errore_ponte": tipo, "lotti": 0.28,
    }


def test_rifiuti_ponte_contati_per_giorno_ora_asset_tipo(monkeypatch, tmp_path):
    monkeypatch.setattr(mod, "P_RIFIUTI_JSON", str(tmp_path / "RIFIUTI_PONTE.json"))
    monkeypatch.setattr(mod, "P_RIFIUTI_MD", str(tmp_path / "RIFIUTI_PONTE.md"))
    reg = {"tentativi": [
        riga_rifiuto("XAUUSD", "10", "502", "HTTP 502 (HTTPError)", id_opp="aaaa1111"),
        riga_rifiuto("XAUUSD", "10", "502", "HTTP 502 (HTTPError)", id_opp="aaaa2222"),
        riga_rifiuto("EURUSD", "11", None, "TimeoutError", id_opp="aaaa3333"),
    ]}
    conteggio = mod.aggiorna_rifiuti_ponte(reg)
    assert conteggio["totale_rifiuti"] == 3
    giorno = conteggio["per_giorno"]["2026-12-03"]
    assert giorno["totale"] == 3
    assert giorno["per_ora"]["10"]["totale"] == 2
    assert giorno["per_ora"]["10"]["per_asset"] == {"XAUUSD": 2}
    assert giorno["per_ora"]["11"]["per_tipo"]["TimeoutError [senza codice]"] == 1
    assert giorno["per_asset"]["EURUSD"] == 1
    assert conteggio["per_tipo_errore"]["HTTP 502 (HTTPError) [502]"] == 2
    # i due file sono scritti davvero, e quello leggibile dagli esseri umani contiene
    # giorno, ora, asset e tipo di errore.
    dati = json.loads(Path(mod.P_RIFIUTI_JSON).read_text(encoding="utf-8"))
    assert dati["totale_rifiuti"] == 3
    md = Path(mod.P_RIFIUTI_MD).read_text(encoding="utf-8")
    assert "2026-12-03" in md and "XAUUSD" in md and "HTTP 502" in md and "TimeoutError" in md


def test_rifiuti_ponte_idempotente(monkeypatch, tmp_path):
    """Rilanciare la stessa corsa non deve contare due volte: il numero viene
    ricalcolato da tutto il registro, non incrementato."""
    monkeypatch.setattr(mod, "P_RIFIUTI_JSON", str(tmp_path / "RIFIUTI_PONTE.json"))
    monkeypatch.setattr(mod, "P_RIFIUTI_MD", str(tmp_path / "RIFIUTI_PONTE.md"))
    reg = {"tentativi": [riga_rifiuto()]}
    primo = mod.aggiorna_rifiuti_ponte(reg)
    secondo = mod.aggiorna_rifiuti_ponte(reg)
    assert primo["totale_rifiuti"] == secondo["totale_rifiuti"] == 1


def test_scarti_interni_non_entrano_nei_rifiuti_del_ponte(monkeypatch, tmp_path):
    monkeypatch.setattr(mod, "P_RIFIUTI_JSON", str(tmp_path / "RIFIUTI_PONTE.json"))
    monkeypatch.setattr(mod, "P_RIFIUTI_MD", str(tmp_path / "RIFIUTI_PONTE.md"))
    reg = {"tentativi": [
        {"id_opportunita": "b1", "timestamp_rilevamento_utc": "2026-12-03T10:15:00Z",
         "asset": "XAUUSD", "esito": "SCARTATO", "motivo": "RR 1.0 sotto la soglia"},
        {"id_opportunita": "b2", "timestamp_rilevamento_utc": "2026-12-03T10:16:00Z",
         "asset": "XAUUSD", "esito": "NON INVIATO", "motivo": "tetto posizioni per asset"},
    ]}
    conteggio = mod.aggiorna_rifiuti_ponte(reg)
    assert conteggio["totale_rifiuti"] == 0
    assert "nessun rifiuto registrato" in Path(mod.P_RIFIUTI_MD).read_text(encoding="utf-8")


def test_statistiche_separano_gli_esiti(monkeypatch, tmp_path):
    """Il conteggio del report distingue PRONTO_INVIO, INVIATO e RIFIUTATO_PONTE
    dagli scarti interni."""
    monkeypatch.setattr(mod, "P_RIFIUTI_JSON", str(tmp_path / "RIFIUTI_PONTE.json"))
    monkeypatch.setattr(mod, "P_RIFIUTI_MD", str(tmp_path / "RIFIUTI_PONTE.md"))
    righe = [
        {"esito": "SCARTATO", "motivo": "RR basso", "lotti": 0.1, "rischio_euro": 50},
        {"esito": "PRONTO_INVIO", "motivo": "in partenza", "lotti": 0.1, "rischio_euro": 50},
        {"esito": "INVIATO", "motivo": "ticket", "ticket": 1, "lotti": 0.1, "rischio_euro": 50},
        riga_rifiuto(),
    ]
    s = mod.statistiche(righe, lette=4, duplicate=0, gia=0, posizioni_aperte=0, slot=10,
                        conto={}, validazioni={})
    assert s["pronto_invio"] == 1
    assert s["inviate"] == 1
    assert s["rifiutate_ponte"] == 1
    assert s["scartate"] == 1
    assert s["rifiuti_ponte_per_tipo"] == {"HTTP 502 (HTTPError)": 1}
    assert s["soglia_confidenza"] == mod.SOGLIA_CONFIDENZA


# ================================================== motore di apprendimento nel rigo


def test_motore_apprendimento_logga_chiave_e_voce(monkeypatch, tmp_path):
    """Quando il file dei parametri esiste, il rigo dichiara la chiave cercata e la
    voce trovata: prima 'il file non esiste e non si vede'."""
    percorso = tmp_path / "PARAMETRI_STRATEGIA.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"rr_min": 2.0, "campione": 14},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    appreso = riga["motore_apprendimento"]
    assert appreso["chiave_cercata"] == "choch_mss::XAUUSD"
    assert appreso["voce_trovata"] == {"rr_min": 2.0, "campione": 14}


def test_motore_apprendimento_dice_anche_la_chiave_con_sessione(monkeypatch, tmp_path):
    percorso = tmp_path / "PARAMETRI_STRATEGIA.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD::London (07-16 UTC)": {"rr_min": 2.0},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga["motore_apprendimento"]["chiave_cercata"] == (
        "choch_mss::XAUUSD::London (07-16 UTC)")


def test_senza_file_dei_parametri_il_campo_resta_vuoto(monkeypatch, tmp_path):
    """Nessun file -> nessun dato inventato: il campo resta None, come prima."""
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(tmp_path / "assente.json"))
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga["motore_apprendimento"] is None


def test_motore_apprendimento_con_chiave_assente_dice_nessuna_voce(monkeypatch, tmp_path):
    percorso = tmp_path / "PARAMETRI_STRATEGIA.json"
    percorso.write_text(json.dumps({"parametri": {"ALTRO::EURUSD": {"rr_min": 3.0}}}),
                        encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga["motore_apprendimento"]["chiave_cercata"] == "choch_mss::XAUUSD"
    assert riga["motore_apprendimento"]["voce_trovata"] is None


# ============================================================ prova interna dell'esecutore


def test_prova_interna_include_il_caso_confidenza():
    prova = mod.prova_interna_tetto_asset()
    assert "caso_C_confidenza" in prova
    assert prova["caso_C_confidenza"]["esito"] == "SCARTATO"
    assert "confidenza 60/100 sotto la soglia" in prova["caso_C_confidenza"]["motivo"]
    assert prova["caso_B_EURUSD"]["superata"] is True
    assert prova["esito_complessivo"] == "OK"


# ============================================ esiti dei ticket (aggiorna_esiti)
#
# MISURATO (3 dicembre 2026): finche' nessun rigo aveva un ticket, la funzione
# aggiorna_esiti() non entrava mai nel corpo dopo il controllo "if not pending", e una
# riga che assegnava DUE valori a get_json() (che ne restituisce TRE) non era mai
# esplosa. Con i ticket tornati nel registro, cadeva con "too many values to unpack":
# l'esito finale dei trade non veniva piu' aggiornato.


def test_pronto_invio_sospeso_viene_risolto_da_positions(monkeypatch):
    """La POST era partita e il processo era morto prima di scrivere l'esito: la riga
    resta PRONTO_INVIO finche' una prova non la risolva. GET /positions con il nostro
    commento e' quella prova: se la posizione c'e', l'ordine e' stato ESEGUITO."""
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    riga["esito"] = "PRONTO_INVIO"
    riga["invio_tentato"] = True
    riga["ordine_commento"] = f"FBL-Demo-{riga['id_opportunita'][:8]}"
    reg = {"tentativi": [riga]}
    monkeypatch.setattr(mod, "ticket_da_posizioni",
                        lambda asset, direzione, commento: {
                            "ticket": 152844600900, "prezzo_eseguito": 3690.5,
                            "volume_eseguito": 0.28})
    assert mod.risolvi_pronto_invio(reg) == 1
    assert reg["tentativi"][0]["esito"] == "INVIATO"
    assert reg["tentativi"][0]["ticket"] == 152844600900
    assert "GET /positions" in reg["tentativi"][0]["motivo"]


def test_pronto_invio_senza_posizione_resta_pronto_invio(monkeypatch):
    """Nessuna posizione con quel commento: non si inventa un esito. Resta PRONTO_INVIO,
    che dice la verita' - l'esito della POST non e' noto."""
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    riga["esito"] = "PRONTO_INVIO"
    riga["invio_tentato"] = True
    monkeypatch.setattr(mod, "ticket_da_posizioni", lambda asset, direzione, commento: None)
    reg = {"tentativi": [riga]}
    assert mod.risolvi_pronto_invio(reg) == 0
    assert reg["tentativi"][0]["esito"] == "PRONTO_INVIO"


def test_riga_non_tentata_non_viene_toccata(monkeypatch):
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    reg = {"tentativi": [riga]}  # esito DRY-RUN, nessun invio
    assert mod.risolvi_pronto_invio(reg) == 0
    assert reg["tentativi"][0]["esito"] == "DRY-RUN"


# ============================================ esiti dei ticket (aggiorna_esiti)
    def finto_get(url):
        if "/positions" in url:
            return [{"ticket": 4242, "profit": 12.5, "time": 1700000000}], {}, None
        if "/history_deals" in url:
            return [], {}, None
        return None, {}, "url non prevista"

    monkeypatch.setattr(mod, "get_json", finto_get)
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    riga["esito"] = "INVIATO"
    riga["ticket"] = 4242
    reg = {"tentativi": [riga]}
    aggiornati = mod.aggiorna_esiti(reg)
    assert aggiornati == 1
    assert reg["tentativi"][0]["esito_finale"] == "APERTO"
    assert reg["tentativi"][0]["pl"] == 12.5


def test_esito_finale_chiuso_con_pl_e_motivo(monkeypatch):
    def finto_get(url):
        if "/positions" in url:
            return [], {}, None
        if "/history_deals" in url:
            return [{"positionId": "4242", "profit": 200.0, "swap": 0.0, "commission": -1.5,
                    "timeOpen": 1700000000, "timeClose": 1700003600,
                    "priceClose": 3710.0, "reason": "TP"}], {}, None
        return None, {}, "url non prevista"

    monkeypatch.setattr(mod, "get_json", finto_get)
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    riga["esito"] = "INVIATO"
    riga["ticket"] = 4242
    reg = {"tentativi": [riga]}
    assert mod.aggiorna_esiti(reg) == 1
    chiusa = reg["tentativi"][0]
    assert chiusa["esito_finale"] == "CHIUSO"
    assert chiusa["pl"] == 198.5
    assert chiusa["target_toccato"] is True
    assert "target raggiunto" in chiusa["motivo_esito"]


def test_riga_aperta_viene_ricontrollata_fino_alla_chiusura(monkeypatch):
    """Regressione 4 dic 2026: una riga già marcata APERTO veniva esclusa per sempre,
    quindi il motivo della chiusura (stop/target) non arrivava mai nel registro."""
    # Primo giro: posizione ancora aperta.
    stato = {"fase": "aperta"}

    def finto_get(url):
        if "/positions" in url:
            if stato["fase"] == "aperta":
                return [{"ticket": 4242, "profit": -3.0, "time": 1700000000}], {}, None
            return [], {}, None
        if "/history_deals" in url:
            if stato["fase"] == "chiusa":
                return [{"positionId": "4242", "profit": -50.0, "swap": 0.0, "commission": 0.0,
                        "timeOpen": 1700000000, "timeClose": 1700007200,
                        "priceClose": stato["priceClose"], "reason": "SL"}], {}, None
            return [], {}, None
        return None, {}, "url non prevista"

    monkeypatch.setattr(mod, "get_json", finto_get)
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    riga["esito"] = "INVIATO"
    riga["ticket"] = 4242
    reg = {"tentativi": [riga]}

    assert mod.aggiorna_esiti(reg) == 1
    assert reg["tentativi"][0]["esito_finale"] == "APERTO"

    # Secondo giro: la posizione si è chiusa a stop. La riga APERTO deve essere ricontrollata.
    stato["fase"] = "chiusa"
    stato["priceClose"] = reg["tentativi"][0]["stop_segnale"]
    assert mod.aggiorna_esiti(reg) == 1
    chiusa = reg["tentativi"][0]
    assert chiusa["esito_finale"] == "CHIUSO"
    assert chiusa["stop_toccato"] is True
    assert "stop colpito" in chiusa["motivo_esito"]


# ============================================ filtro notizie High prima della POST
#
# DIFETTO MISURATO (4 dicembre 2026): il pannello salva `sessioni.notizieHighBlocca` e
# `sessioni.notizieHighMinuti` ma nessun modulo del percorso che apre gli ordini li legge;
# la rotta GET /news del ponte (106 eventi, 10 High) non viene mai chiamata prima di una POST.
# Queste prove mettono il programma nelle condizioni segnalate (High a 3 minuti, High a 20,
# Low dentro la finestra, /news muto, finestra del pannello cambiata) e guardano il VERDETTO,
# non il testo del sorgente. Nessun POST reale: la POST e' sempre una funzione sostituita.

ISTANTE_NEWS = dt.datetime(2026, 12, 4, 13, 27, 0, tzinfo=dt.timezone.utc)


def evento_news(titolo="Nonfarm Payrolls", minuti=3, impatto="High", paese="USD") -> dict:
    quando = ISTANTE_NEWS + dt.timedelta(minutes=minuti)
    return {
        "title": titolo, "country": paese,
        "date": quando.strftime("%Y-%m-%dT%H:%M:%S.000Z"), "impact": impatto,
    }


def news_finta(monkeypatch, eventi=None, errore=None, corpo=None) -> list:
    """Ponte finto per /news: conta le GET, fissa l'orologio, pannello con finestra 5."""
    chiamate = []

    def finto_get(url):
        if "/news" in url:
            chiamate.append(url)
            if errore:
                return None, {}, errore
            risposta = corpo if corpo is not None else {
                "events": eventi if eventi is not None else [],
                "cached": True, "fetched_at": ISTANTE_NEWS.timestamp(),
            }
            return risposta, {}, None
        return None, {}, f"url non prevista nel banco: {url}"

    monkeypatch.setattr(mod, "get_json", finto_get)
    monkeypatch.setattr(mod, "istante_notizie", lambda: ISTANTE_NEWS)
    monkeypatch.setattr(mod, "leggi_impostazioni_bot",
                        lambda **kw: {"sessioni": {"notizieHighBlocca": True,
                                                   "notizieHighMinuti": 5}})
    monkeypatch.delenv("FBL_NOTIZIE_HIGH_MINUTI", raising=False)
    monkeypatch.delenv("FBL_NOTIZIE_HIGH_BLOCCA", raising=False)
    mod.azzera_cache_notizie()
    return chiamate


@pytest.fixture(autouse=True)
def cache_notizie_fresca():
    """Ogni prova e' una corsa nuova: la cache /news non si eredita da quella prima."""
    if hasattr(mod, "azzera_cache_notizie"):
        mod.azzera_cache_notizie()
    yield
    if hasattr(mod, "azzera_cache_notizie"):
        mod.azzera_cache_notizie()


def test_notizia_high_entro_la_finestra_blocca_con_numeri(monkeypatch):
    """(a) High tra 3 minuti, finestra 5: NON INVIATO con titolo, orario, distanza, finestra."""
    news_finta(monkeypatch, [evento_news(minuti=3)])
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga["esito"] == "NON INVIATO"
    assert riga["esito"] != "SCARTATO"
    assert riga["invio_tentato"] is False
    assert "Nonfarm Payrolls" in riga["motivo"]
    assert "2026-12-04T13:30:00Z" in riga["motivo"]
    assert "3" in riga["motivo"] and "5 minuti" in riga["motivo"]
    assert riga["news"]["finestra_minuti"] == 5.0
    assert "pannello" in riga["news"]["origine"]
    assert riga["news"]["distanza_minuti"] == 3.0


def test_notizia_high_lontana_dalla_finestra_passa(monkeypatch):
    """(b) Lo STESSO evento High a 20 minuti: fuori finestra, il segnale passa."""
    news_finta(monkeypatch, [evento_news(minuti=20)])
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert riga["news"]["evento_bloccante"] is None
    assert riga["news"]["stato"] == "disponibile"


def test_notizia_low_dentro_la_finestra_passa(monkeypatch):
    """(c) Low a 3 minuti: non e' High, quindi non blocca."""
    news_finta(monkeypatch, [evento_news(minuti=3, impatto="Low", titolo="CPI minore")])
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert riga["news"]["evento_bloccante"] is None


def test_news_muta_non_blocca_e_dichiara_non_disponibile(monkeypatch):
    """(d) /news muto: nessun blocco e nessun evento inventato, ma il rigo lo dice."""
    chiamate = news_finta(monkeypatch, errore="TimeoutError: timed out")
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert riga["news"]["stato"] == "non disponibile"
    assert "TimeoutError" in riga["news"]["motivo"]
    assert riga["news"]["evento_bloccante"] is None
    assert len(chiamate) == 1


def test_finestra_del_pannello_cambia_il_verdetto(monkeypatch):
    """(e) Stessa notizia a 10 minuti: con 5 passa, con 15 del pannello NON INVIATO."""
    chiamate = news_finta(monkeypatch, [evento_news(minuti=10, titolo="CPI", paese="USD")])
    riga5 = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga5["esito"] in ("DRY-RUN", "PRONTO_INVIO")

    monkeypatch.setattr(mod, "leggi_impostazioni_bot",
                        lambda **kw: {"sessioni": {"notizieHighBlocca": True,
                                                   "notizieHighMinuti": 15}})
    mod.azzera_cache_notizie()  # corsa nuova: rilegge pannello e /news
    riga15 = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    assert riga15["esito"] == "NON INVIATO"
    assert "15 minuti" in riga15["motivo"]
    assert "10" in riga15["motivo"]
    assert "CPI" in riga15["motivo"]
    assert len(chiamate) == 2


def test_blocco_notizie_avviene_prima_della_post_in_live(monkeypatch):
    """Il freno non e' un SCARTATO interno ne' un RIFIUTATO_PONTE: la POST non parte."""
    news_finta(monkeypatch, [evento_news(minuti=3)])
    monkeypatch.setattr(mod, "MODALITA", "LIVE")

    def post_vietata(url, corpo):
        raise AssertionError("POST chiamata con una notizia High dentro la finestra")

    monkeypatch.setattr(mod, "post_json", post_vietata)
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "NON INVIATO"
    assert esito["invio_tentato"] is False
    assert esito["ticket"] is None
    assert esito["codice_http_ponte"] is None


def test_riprezzatura_non_invia_con_notizia_high(monkeypatch):
    """Anche la strada della riprezzatura (seconda POST del programma) rispetta il freno."""
    news_finta(monkeypatch, [evento_news(minuti=4)])
    monkeypatch.setattr(mod, "MODALITA", "LIVE")
    monkeypatch.setattr(mod, "ultimo_m1", lambda asset: (
        {"prezzo": 3690.0, "timestamp_utc": "2026-12-04T13:26:00Z", "offset": 0,
         "fonte": "banco", "candele_valide": 3}, None))
    monkeypatch.setattr(mod, "tick_da_posizioni", lambda pos, asset: None)
    monkeypatch.setattr(mod, "tick_da_quote", lambda asset: {
        "bid": 3689.9, "ask": 3690.1, "spread": 0.2, "fonte": "banco"})

    def post_vietata(url, corpo):
        raise AssertionError("POST di riprezzatura con notizia High in finestra")

    monkeypatch.setattr(mod, "post_json", post_vietata)
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta")))
    esito = mod.riprezza_riga(riga, conto={"account": {"balance": 5700.0}},
                              posizioni=[], slot=10, inviati_oggi=0, reg={})
    assert esito["esito"] == "NON INVIATO"
    assert "notizia High" in esito["motivo"]
    assert esito["invio_tentato"] is False


def test_riprezza_riga_a2_distanza_sotto_20_pip(monkeypatch):
    """Riprezzatura: distanza finale < soglia classe (XAUUSD 11 pip) -> A2_RIFIUTATO (distanza) con 'A2 iniziale'."""
    news_finta(monkeypatch, [])
    monkeypatch.setattr(mod, "MODALITA", "LIVE")
    monkeypatch.setattr(mod, "ultimo_m1", lambda asset: (
        {"prezzo": 3690.0, "timestamp_utc": "2026-12-07T19:12:00Z", "offset": 0,
         "fonte": "banco", "candele_valide": 3}, None))
    monkeypatch.setattr(mod, "tick_da_posizioni", lambda pos, asset: None)
    monkeypatch.setattr(mod, "tick_da_quote", lambda asset: {
        "bid": 3689.9, "ask": 3690.1, "spread": 0.2, "fonte": "banco"})
    riga = {
        "id_opportunita": "test_a2_dist",
        "timestamp_opportunita_utc": "2026-12-07T19:10:00Z",
        "barra_utc": "2026-12-07T19:10:00Z",
        "asset": "XAUUSD", "timeframe": "M5", "nome_formazione": "choch_mss",
        "direzione_testo": "LONG", "sessione": "London",
        "prezzo_segnale": 3690.0, "stop_segnale": 3689.90, "target_segnale": 3695.0,
        "pip_size": 0.01, "valore_unita_euro": 100.0,
        "confidenza_punteggio": 95,
    }
    esito = mod.riprezza_riga(riga, conto={"account": {"balance": 5700.0}},
                              posizioni=[], slot=10, inviati_oggi=0, reg={})
    assert esito["esito"] == "NON INVIATO"
    motivo = esito.get("motivo") or ""
    assert "A2_RIFIUTATO (distanza)" in motivo
    assert "A2 iniziale" in motivo
    assert esito["invio_tentato"] is False


def test_riprezza_riga_a2_rr_dati_mancanti(monkeypatch):
    """Riprezzatura: dati mancanti (es. target mancante) -> motivo contiene 'A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti)'."""
    news_finta(monkeypatch, [])
    monkeypatch.setattr(mod, "MODALITA", "LIVE")
    monkeypatch.setattr(mod, "ultimo_m1", lambda asset: (
        {"prezzo": 3690.0, "timestamp_utc": "2026-12-07T19:12:00Z", "offset": 0,
         "fonte": "banco", "candele_valide": 3}, None))
    monkeypatch.setattr(mod, "tick_da_posizioni", lambda pos, asset: None)
    monkeypatch.setattr(mod, "tick_da_quote", lambda asset: {
        "bid": 3689.9, "ask": 3690.1, "spread": 0.2, "fonte": "banco"})
    riga = {
        "id_opportunita": "test_a2_miss",
        "timestamp_opportunita_utc": "2026-12-07T19:10:00Z",
        "barra_utc": "2026-12-07T19:10:00Z",
        "asset": "XAUUSD", "timeframe": "M5", "nome_formazione": "choch_mss",
        "direzione_testo": "LONG", "sessione": "London",
        "prezzo_segnale": 3690.0, "stop_segnale": 3680.0, "target_segnale": None,
        "pip_size": 0.01, "valore_unita_euro": 100.0,
        "confidenza_punteggio": 95,
    }
    esito = mod.riprezza_riga(riga, conto={"account": {"balance": 5700.0}},
                              posizioni=[], slot=10, inviati_oggi=0, reg={})
    assert esito["esito"] == "NON INVIATO"
    motivo = esito.get("motivo") or ""
    assert "A2_RIFIUTATO" in motivo and "dati mancanti" in motivo


def test_una_sola_get_news_per_corsa_con_piu_candidate(monkeypatch):
    """La cache e' per corsa: tre candidate non fanno tre GET /news al ciclo da 5 secondi."""
    chiamate = news_finta(monkeypatch, [evento_news(minuti=20)])
    for minuto in (16, 17, 18):
        riga = valuta_segnale(opp(confidenza=confidenza(95, "alta"),
                                  timestamp_utc=f"2026-12-03T10:{minuto}:41Z"))
        mod.riga_finale(riga)
    assert len(chiamate) == 1


def test_a2_rifiuto_rr_sotto_12(monkeypatch):
    """A2: RR sotto 1.2 viene rifiutato con motivo A2_RIFIUTATO (RR)."""
    # entry 3690, sl 3680 => dist 10 (pip 0.01 => 1000 pips), tp 3701 => RR 1.1
    riga = valuta_segnale(opp(confidenza=confidenza(95, "alta"), tp=3701.0, rr=1.1))
    assert riga["esito"] == "SCARTATO"
    assert "A2_RIFIUTATO (RR)" in (riga.get("motivo") or "")


def test_a2_rifiuto_distanza_pip_sotto_soglia(monkeypatch):
    """A2: distanza in pip sotto soglia classe (XAUUSD 11 pip) => rifiuto A2_RIFIUTATO (distanza)."""
    # pip_size 0.01 => 10 pips => dist_price 0.10. entry 3690, sl 3689.90
    riga = valuta_segnale(
        opp(
            confidenza=confidenza(95, "alta"),
            entry=3690.0,
            sl=3689.90,
            tp=3692.0,
            rr=None,
        )
    )
    assert riga["esito"] == "SCARTATO"
    motivo = riga.get("motivo") or ""
    assert "A2_RIFIUTATO (distanza)" in motivo
    assert "A2 iniziale" in motivo