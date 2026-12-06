"""End-to-end comportamentale 0.B: record posizione -> normalizzazione/motivo -> record ML -> consumo apprendimento.

Dimostra il ciclo minimo lato repo (no rete, no MT5, no app/ponte/installer):
- ml_post_trade.costruisci_record produce il record con campi chiave 0.B
- normalizza_record_apprendimento normalizza/deriva motivo_chiusura_normalizzato in modo idempotente
- motore_apprendimento e apprendimento_ict leggono lo stesso record (contratto allineato)
"""
import importlib.util
import os

QUI = os.path.dirname(os.path.abspath(__file__))


def _carica(nome_file, nome_mod):
    spec = importlib.util.spec_from_file_location(nome_mod, os.path.join(QUI, nome_file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_ciclo_apprendimento_end_to_end_record_normalizza_consumo(monkeypatch):
    ml = _carica("ml_post_trade.py", "ml_post_trade_e2e")
    norm = _carica("normalizza_record_apprendimento.py", "normalizza_record_apprendimento_e2e")
    motore = _carica("motore_apprendimento.py", "motore_apprendimento_e2e")
    ict = _carica("apprendimento_ict.py", "apprendimento_ict_e2e")

    # 1) Costruzione record ML da una posizione chiusa (sorgente broker/registro normalizzata)
    monkeypatch.setattr(ml, "attribuisci_strategia", lambda pos, sorgenti: (
        "breakout_londra", {"tecnica": "ICT_FVG", "confidenza": 0.82, "sessione": "Londra (08-13 UTC)"}, "REGISTRO_TRADE_LIVE.json"))
    monkeypatch.setattr(ml, "sessione_da_utc", lambda ts, s1=None, s2=None: ("Londra (08-13 UTC)", "dichiarata dall'opportunita associata"))
    monkeypatch.setattr(ml, "analisi_post_apertura", lambda pos, sorgenti: {"per_timeframe": {}, "sintesi": {"validazione_globale": "dato non disponibile"}})
    monkeypatch.setattr(ml, "costo_round_trip", lambda pos, sorgenti: {"costo_price": 0.1, "costo_eur_stimato": 2.0})
    monkeypatch.setattr(ml, "proposte_miglioramento", lambda *a, **k: {"nota": "ok"})
    monkeypatch.setattr(ml, "esito_e_lezione", lambda *a, **k: ({
        "stato": "CHIUSA",
        "uscita": 1990.0,
        "pnl_netto_eur": -50.0,
        "motivo_broker": "SL",          # motivo reale broker (grezzo)
        "esito_dichiarato": "LOSS",
        "rr_affidabilita": "stimata",
        "durata_minuti": 12,
        "r_realizzato": -1.0,
        "classifica_validazione": None,
        "ragioni": [],
    }, ["chiusura a SL"]))

    pos = {
        "ticket": 123456,
        "asset": "XAUUSD",
        "lato": "BUY",
        "lotti": 0.10,
        "ingresso": 2000.0,
        "sl": 1990.0,
        "tp": 2020.0,
        "pnl_netto_eur": -50.0,
        "stato": "CHIUSA",
        "apertura_utc": "2026-01-01T08:05:00Z",
        "chiusura_utc": "2026-01-01T08:17:00Z",
        "apertura_ts": 1767254700.0,
        "chiusura_ts": 1767255420.0,
        "esito_broker": "SL",
        "uscita": 1990.0,
        "valore_unita_eur": 1.0,
        "digits": 2,
        "extra": {"nome_formazione": "breakout_londra", "motivo_esito": "stop loss hit"},
        "fonte": "ESITI_TRADE_CONDIVISI.json",
    }

    rec = ml.costruisci_record(pos, {"candele": {}}, {"_righe": []})

    # Campi chiave 0.B (misurati sul record prodotto)
    for k in ["orario", "orario_apertura_utc", "motivo_apertura", "motivo_chiusura", "motivo_chiusura_normalizzato",
              "strategia", "tecnica", "esito", "r_multiple", "r", "rr_realizzato", "sessione", "confidenza"]:
        assert k in rec, k
    assert rec["orario"] == "2026-01-01T08:05:00Z"
    assert rec["sessione"] == "Londra (08-13 UTC)"
    assert rec["confidenza"] == 0.82
    assert rec["strategia"]["nome_formazione"] == "breakout_londra"
    assert rec["tecnica"] == "ICT_FVG"
    assert rec["esito"] in ("LOSS", "WIN", "BE", "OPEN")
    assert rec["r_multiple"] == -1.0
    assert rec["r"] == -1.0
    assert rec["rr_realizzato"] == -1.0
    # motivo chiusura: grezzo presente e normalizzato stabile
    assert rec["motivo_chiusura"] not in (None, "", "dato non disponibile")
    assert rec["motivo_chiusura_normalizzato"] == "SL"

    # 2) Normalizzazione idempotente (simula passaggio su record/ML_POST_TRADE)
    doc = {"posizioni": [dict(rec)]}
    normalizzato, report = norm.normalizza_struttura_file(doc)
    rec_n = normalizzato["posizioni"][0]
    assert rec_n["motivo_chiusura_normalizzato"] == "SL"
    assert rec_n["confidenza"] == 0.82
    # idempotenza: seconda passata non modifica
    normalizzato2, report2 = norm.normalizza_struttura_file(normalizzato)
    assert report2["posizioni"]["record_modificati"] == 0
    assert normalizzato2["posizioni"][0] == rec_n

    # 3) Consumo da motore apprendimento (legge ML_POST_TRADE.posizioni)
    ml_doc = {"posizioni": [rec_n]}
    report_motore = motore.costruisci_report(ml_doc, registro={"tentativi": []}, opportunita=[])
    assert report_motore["n_posizioni_chiuse_totali"] == 1
    assert len(report_motore["gruppi"]) == 1
    g = report_motore["gruppi"][0]
    assert g["strategia"] == "breakout_londra"
    assert g["asset"] == "XAUUSD"
    assert g["statistiche"]["n_chiuse"] == 1
    # sotto soglia: nessun parametro generato (tetto prudenza), ma il trade è contato/misurato
    assert report_motore["parametri_generati"] == {}
    assert any(b["strategia"] == "breakout_londra" for b in report_motore["parametri_non_generati"])

    # 4) Consumo da apprendimento_ict (attribuzione + misura su record chiuso)
    analisi = ict.analizza([rec_n], min_campione=1)
    # la chiave viene normalizzata (breakout_londra) ed è attribuita (fonte esplicita)
    assert analisi["non_attribuiti"]["trade_chiusi"] == 0
    assert len(analisi["concetti"]) == 1
    nome_concetto = list(analisi["concetti"].keys())[0]
    blocco = analisi["concetti"][nome_concetto]
    assert blocco["misure"]["trade_chiusi"] == 1
    assert blocco["misure"]["trade_con_pnl"] == 1
    assert blocco["misure"]["pnl_netto_eur"] == -50.0
