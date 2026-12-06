"""Punto 53: export/record posizioni bot chiuse deve mostrare strategia e risultato completo."""
import importlib.util, os, json, csv, io

QUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ml_post_trade", os.path.join(QUI, "ml_post_trade.py"))
ml = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ml)

spec2 = importlib.util.spec_from_file_location("export_posizioni_chiuse_csv", os.path.join(QUI, "export_posizioni_chiuse_csv.py"))
ex = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(ex)


def _sorgenti_registro_chiuso():
    # record reale misurato da REGISTRO_TRADE_LIVE.json (ticket 153014903520)
    return {
        "posizioni_raw": [],
        "fonti": {
            "esiti": {"trade": []},
            "registro": {
                "tentativi": [
                    {
                        "ticket": 153014903520,
                        "asset": "XAUUSD",
                        "direzione_testo": "LONG",
                        "nome_formazione": "sweep_liquidita",
                        "strategia": "sweep_liquidita|XAUUSD",
                        "esito_finale": "CHIUSO",
                        "pl": -23.11,
                        "durata_secondi": 45,
                        "stop_toccato": True,
                        "target_toccato": False,
                        "motivo_esito": "fallimento: stop colpito, il deal di chiusura riporta il motivo SL",
                        "prezzo_eseguito": 3761.54,
                        "prezzo_chiusura": 3758.76,
                        "prezzo_segnale": 3761.93,
                        "stop_segnale": 3758.76,
                        "target_segnale": 3768.27,
                        "rischio_euro": 24.21,
                        "lotti": 0.09,
                        "timestamp_rilevamento_utc": "2026-12-04T18:03:07Z",
                        "timestamp_opportunita_utc": "2026-12-04T18:02:51Z",
                        "sessione": "New York (13:00-22:00 UTC)",
                        "confidenza_etichetta": "alta",
                        "confidenza_punteggio": 78,
                        "rr_segnale": 2.0,
                    }
                ]
            },
            "uscita2": {"trade": []},
        },
        "candele": {},
    }


def test_registro_chiuso_mostra_strategia_e_risultato_completo():
    sorgenti = _sorgenti_registro_chiuso()
    pos = ml.normalizza_posizioni(sorgenti, giorni=9999, now_ts=ml.ts_iso("2026-12-06T00:00:00Z"))
    assert len(pos) == 1
    p = pos[0]
    assert p["stato"] == "CHIUSA"
    assert p["esito_broker"] == "SL"
    assert p["perche_chiusa"] == "fallimento: stop colpito, il deal di chiusura riporta il motivo SL"
    assert p["uscita"] == 3758.76
    assert p["durata_secondi"] == 45.0
    assert p["stop_toccato"] is True
    assert p["target_toccato"] is False
    assert p["pnl_netto_eur"] == -23.11
    assert p["extra"]["rr_realizzato"] == -0.9546
    assert p["extra"]["durata_minuti"] == 0.75

    sorgenti_full = {"fonti": sorgenti["fonti"], "candele": {}}
    stats = ml.statistiche_apprese(sorgenti_full)
    rec = ml.costruisci_record(p, sorgenti_full, stats)

    assert rec["tecnica"] == "sweep_liquidita"
    assert rec["strategia"]["nome_formazione"] == "sweep_liquidita"
    assert rec["motivo_chiusura"] == "fallimento: stop colpito, il deal di chiusura riporta il motivo SL"
    assert rec["motivo_chiusura_normalizzato"] == "SL"
    assert rec["rr_realizzato"] == -0.9546
    assert rec["durata_minuti"] == 0.75
    assert rec["prezzo_chiusura"] == 3758.76
    assert rec["stop_toccato"] is True
    assert rec["target_toccato"] is False
    assert rec["esito"] == "LOSS"
    assert rec["esito_reale"]["motivo_broker"] == "SL"
    assert rec["esito_reale"]["durata_minuti"] == 0.75
    assert rec["esito_reale"]["r_realizzato"] == -0.9546


def test_export_csv_mostra_strategia_e_risultato_completo(tmp_path):
    sorgenti = _sorgenti_registro_chiuso()
    pos = ml.normalizza_posizioni(sorgenti, giorni=9999, now_ts=ml.ts_iso("2026-12-06T00:00:00Z"))
    p = pos[0]
    sorgenti_full = {"fonti": sorgenti["fonti"], "candele": {}}
    stats = ml.statistiche_apprese(sorgenti_full)
    rec = ml.costruisci_record(p, sorgenti_full, stats)

    out = tmp_path / "chiuse.csv"
    n = ex.esporta_csv([rec], out)
    assert n == 1
    righe = list(csv.DictReader(out.open(encoding="utf-8")))
    assert len(righe) == 1
    r = righe[0]
    assert r["tecnica"] == "sweep_liquidita"
    assert r["motivo_chiusura"] == "fallimento: stop colpito, il deal di chiusura riporta il motivo SL"
    assert r["prezzo_chiusura"] == "3758.76"
    assert r["durata_minuti"] == "0.75"
    assert r["stop_toccato"] == "True"
    assert r["target_toccato"] == "False"
    assert r["rr_realizzato"] == "-0.9546"
    assert r["pnl_eur"] == "-23.11"
    assert r["esito"] == "LOSS"


def test_export_csv_non_nasconde_strategia_quando_tecnica_nd_ma_nome_presente():
    pos = {
        "ticket": 1, "asset": "XAUUSD", "direzione": "BUY", "stato": "CHIUSA",
        "tecnica": "dato non disponibile",
        "strategia": {"nome_formazione": "order_block", "fonte_attribuzione": "x"},
        "orario_apertura_utc": "2026-01-01T00:00:00Z", "orario_chiusura_utc": "2026-01-01T01:00:00Z",
        "pnl_eur": 10, "esito": "WIN", "rr_realizzato": 1.2,
    }
    r = ex.riga_csv(pos)
    assert r["tecnica"] == "order_block"
