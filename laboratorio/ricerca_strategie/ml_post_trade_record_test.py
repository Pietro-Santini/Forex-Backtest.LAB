"""0.B / Cap.3.15-16: il record ML deve esporre campi espliciti per apprendimento."""
import importlib.util, os, sys, types

QUI = os.path.dirname(os.path.abspath(__file__))
# importa modulo
spec = importlib.util.spec_from_file_location("ml_post_trade", os.path.join(QUI, "ml_post_trade.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_costruisci_record_espone_campi_apprendimento(monkeypatch):
    # mock dipendenze pesanti
    monkeypatch.setattr(m, "attribuisci_strategia", lambda pos, sorgenti: ("breakout", {"tecnica":"ICT_FVG","confidenza":0.8,"sessione":"Londra"}, "registro"))
    monkeypatch.setattr(m, "sessione_da_utc", lambda ts, s1=None, s2=None: ("Londra", "stimata"))
    monkeypatch.setattr(m, "analisi_post_apertura", lambda pos, sorgenti: {"per_timeframe":{}, "sintesi":{}})
    monkeypatch.setattr(m, "costo_round_trip", lambda pos, sorgenti: {"costo_price":0.1})
    monkeypatch.setattr(m, "proposte_miglioramento", lambda *a, **k: [])
    monkeypatch.setattr(m, "esito_e_lezione", lambda *a, **k: ({"esito":"WIN","r_multiple":1.5,"motivo_chiusura":"TP"}, "ok"))
    monkeypatch.setattr(m, "concetti_da_formazione", lambda f: ["FVG"])
    pos = {"ticket":1,"asset":"XAUUSD","lato":"BUY","lotti":0.1,"ingresso":2000,"sl":1990,"tp":2020,
           "pnl_netto_eur":50,"stato":"CHIUSA","apertura_utc":"2026-01-01T08:00:00Z","chiusura_utc":"2026-01-01T09:00:00Z",
           "apertura_ts":1000,"chiusura_ts":2000,"extra":{},"fonte":"broker"}
    rec = m.costruisci_record(pos, {"candele":{}}, {})
    # campi richiesti da 0.B
    for k in ["orario","orario_apertura_utc","esito","motivo_apertura","motivo_chiusura","confidenza","tecnica",
              "r_multiple","r","rr_realizzato","sl_spostamenti","be_spostamenti","trailing_spostamenti",
              "storico_sl_be_trailing_disponibile","candela_apertura","strategia","sessione"]:
        assert k in rec, k
    assert rec["orario"] == rec["apertura_utc"]
    assert rec["esito"] == "WIN"
    assert rec["motivo_chiusura"] == "TP"
    assert rec["tecnica"] == "ICT_FVG"
    assert rec["r_multiple"] == 1.5
    assert rec["r"] == 1.5
    assert rec["rr_realizzato"] == 1.5
    assert isinstance(rec["sl_spostamenti"], list)
    assert isinstance(rec["be_spostamenti"], list)
    assert isinstance(rec["trailing_spostamenti"], list)
    assert rec["strategia"]["tecnica"] == "ICT_FVG"


def test_estrai_spostamenti_da_eventi_controllo_per_ticket():
    eventi = [
        {"ticket": 1, "azione": "break_even", "at": "2026-01-01T08:10:00Z",
         "prima": {"sl": 1990.0}, "dopo": {"sl": 2000.1}, "motivo": "be", "esito": "HTTP 200", "chiave": "k1"},
        {"ticket": 2, "azione": "break_even", "at": "2026-01-01T08:11:00Z",
         "prima": {"sl": 1.0}, "dopo": {"sl": 2.0}, "motivo": "altro ticket", "esito": "HTTP 200", "chiave": "k2"},
        {"ticket": 1, "azione": "trailing_stop", "at": "2026-01-01T08:20:00Z",
         "prima": {"sl": 2000.1}, "dopo": {"sl": 2005.0}, "motivo": "trail", "esito": "HTTP 200", "chiave": "k3"},
        {"ticket": 1, "azione": "stop_profit", "at": "2026-01-01T08:30:00Z",
         "prima": {"sl": 2005.0}, "dopo": {"sl": 2010.0}, "motivo": "sp", "esito": "HTTP 200", "chiave": "k4"},
        {"ticket": 1, "azione": "sl_allineato", "at": "2026-01-01T08:40:00Z",
         "prima": {"sl": 2010.0}, "dopo": {"sl": 2012.0}, "motivo": "align", "esito": "HTTP 200", "chiave": "k5"},
        {"ticket": 1, "azione": "break_even", "at": "2026-01-01T08:50:00Z",
         "prima": {"sl": 2012.0}, "dopo": {"sl": 2012.0}, "motivo": "no-op", "esito": "HTTP 200", "chiave": "k6"},
        {"ticket": 1, "azione": "break_even", "at": "2026-01-01T08:10:00Z",
         "prima": {"sl": 1990.0}, "dopo": {"sl": 2000.1}, "motivo": "be dup", "esito": "HTTP 200", "chiave": "k1"},
    ]
    out = m.estrai_spostamenti_da_eventi_controllo(eventi, 1)
    assert [v["chiave"] for v in out["sl_spostamenti"]] == ["k1", "k3", "k4", "k5"]
    assert [v["chiave"] for v in out["be_spostamenti"]] == ["k1"]
    assert [v["chiave"] for v in out["trailing_spostamenti"]] == ["k3"]
    assert all(v["sl_dopo"] != v["sl_prima"] for v in out["sl_spostamenti"])
    out2 = m.estrai_spostamenti_da_eventi_controllo(eventi, 2)
    assert [v["chiave"] for v in out2["sl_spostamenti"]] == ["k2"]


def test_costruisci_record_collega_spostamenti_da_journal_controllo(monkeypatch):
    monkeypatch.setattr(m, "attribuisci_strategia", lambda pos, sorgenti: ("breakout", {"tecnica":"ICT_FVG","confidenza":0.8,"sessione":"Londra"}, "registro"))
    monkeypatch.setattr(m, "sessione_da_utc", lambda ts, s1=None, s2=None: ("Londra", "stimata"))
    monkeypatch.setattr(m, "analisi_post_apertura", lambda pos, sorgenti: {"per_timeframe":{}, "sintesi":{}})
    monkeypatch.setattr(m, "costo_round_trip", lambda pos, sorgenti: {"costo_price":0.1})
    monkeypatch.setattr(m, "proposte_miglioramento", lambda *a, **k: [])
    monkeypatch.setattr(m, "esito_e_lezione", lambda *a, **k: ({"esito":"WIN","r_multiple":1.5,"motivo_chiusura":"TP"}, "ok"))
    monkeypatch.setattr(m, "concetti_da_formazione", lambda f: ["FVG"])
    pos = {"ticket":99,"asset":"XAUUSD","lato":"BUY","lotti":0.1,"ingresso":2000,"sl":1990,"tp":2020,
           "pnl_netto_eur":50,"stato":"CHIUSA","apertura_utc":"2026-01-01T08:00:00Z","chiusura_utc":"2026-01-01T09:00:00Z",
           "apertura_ts":1000,"chiusura_ts":2000,"extra":{},"fonte":"broker"}
    eventi_ctrl = [
        {"ticket": 99, "azione": "break_even", "at": "2026-01-01T08:10:00Z",
         "prima": {"sl": 1990.0}, "dopo": {"sl": 2000.1}, "motivo": "be", "esito": "HTTP 200", "chiave": "k99"},
        {"ticket": 99, "azione": "trailing_stop", "at": "2026-01-01T08:20:00Z",
         "prima": {"sl": 2000.1}, "dopo": {"sl": 2005.0}, "motivo": "trail", "esito": "HTTP 200", "chiave": "k99b"},
    ]
    rec = m.costruisci_record(pos, {"candele":{}, "controllo_posizioni_eventi": eventi_ctrl}, {})
    assert rec["storico_sl_be_trailing_disponibile"] is True
    assert len(rec["sl_spostamenti"]) == 2
    assert len(rec["be_spostamenti"]) == 1
    assert len(rec["trailing_spostamenti"]) == 1
    assert rec["be_spostamenti"][0]["sl_dopo"] == 2000.1


def test_attribuisci_strategia_ticket_mancante_match_unico_senza_inventare():
    # ticket posizione non trovato nel registro, ma esiste UN solo tentativo coerente
    # (asset/direzione/tempo/prezzo vicini) senza ticket: attribuzione unica = sicura.
    pos = {
        "ticket": 999001,
        "asset": "XAUUSD",
        "lato": "SELL",
        "ingresso": 3783.25,
        "sl": 3790.0,
        "tp": 3760.0,
        "apertura_ts": 1796419828,  # 2026-12-04T21:30:28Z
    }
    sorgenti = {"fonti": {"registro": {"tentativi": [
        {"ticket": None, "asset": "XAUUSD", "direzione_testo": "SELL", "nome_formazione": "premium_discount",
         "timestamp_opportunita_utc": "2026-12-04T21:30:17Z", "prezzo_eseguito": 3786.31},
    ]}, "opportunita": []}}
    nome, dettaglio, fonte = m.attribuisci_strategia(pos, sorgenti)
    assert nome == "premium_discount"
    assert fonte.startswith("REGISTRO_TRADE_LIVE.json (match unico senza ticket")
    assert dettaglio["candidati_coerenti"] == 1
    assert dettaglio["nomi_candidati"] == ["premium_discount"]


def test_attribuisci_strategia_ticket_mancante_ambiguo_non_inventa():
    # Due formazioni coerenti nello stesso momento: NON attribuire (caso reale XAUUSD).
    pos = {
        "ticket": 999002,
        "asset": "XAUUSD",
        "lato": "SELL",
        "ingresso": 3783.25,
        "sl": 3790.0,
        "tp": 3760.0,
        "apertura_ts": 1796419828,
    }
    sorgenti = {"fonti": {"registro": {"tentativi": [
        {"ticket": None, "asset": "XAUUSD", "direzione_testo": "SELL", "nome_formazione": "premium_discount",
         "timestamp_opportunita_utc": "2026-12-04T21:30:17Z", "prezzo_eseguito": 3786.31},
        {"ticket": None, "asset": "XAUUSD", "direzione_testo": "SELL", "nome_formazione": "sweep_liquidita",
         "timestamp_opportunita_utc": "2026-12-04T21:29:23Z", "prezzo_eseguito": 3786.31},
    ]}, "opportunita": []}}
    nome, dettaglio, fonte = m.attribuisci_strategia(pos, sorgenti)
    assert nome == m.NON_DISP
    assert fonte == m.NON_DISP
    assert "ambiguit" in dettaglio["motivo"].lower()
    assert set(dettaglio["nomi_candidati"]) == {"premium_discount", "sweep_liquidita"}


def test_attribuisci_strategia_ticket_esatto_vince_su_fallback():
    # Se il ticket esatto esiste, va usato (nessun fallback).
    pos = {"ticket": 555, "asset": "EURUSD", "lato": "BUY", "ingresso": 1.1, "sl": 1.09, "tp": 1.12,
           "apertura_ts": 1764883828}
    sorgenti = {"fonti": {"registro": {"tentativi": [
        {"ticket": 555, "asset": "EURUSD", "direzione_testo": "BUY", "nome_formazione": "choch_mss",
         "timestamp_opportunita_utc": "2026-12-04T21:30:17Z", "prezzo_segnale": 1.1},
        {"ticket": None, "asset": "EURUSD", "direzione_testo": "BUY", "nome_formazione": "altro",
         "timestamp_opportunita_utc": "2026-12-04T21:30:17Z", "prezzo_eseguito": 1.1},
    ]}, "opportunita": []}}
    nome, dettaglio, fonte = m.attribuisci_strategia(pos, sorgenti)
    assert nome == "choch_mss"
    assert "ticket esatto" in fonte


def test_estrai_spostamenti_formato_reale_http200_senza_prima_dopo():
    # formato journal reale (controllo_posizioni_live storico): niente prima/dopo,
    # ma esito "HTTP 200: SL spostato a ..." conferma il movimento.
    eventi = [
        {"ticket": 10, "azione": "trailing_stop", "at": "2026-12-04T11:28:01Z",
         "esito": "HTTP 200: SL spostato a 3750.5", "motivo": "trailing stop ...", "chiave": "k1"},
        {"ticket": 10, "azione": "break_even", "at": "2026-12-04T11:20:00Z",
         "esito": "HTTP 200: SL spostato a 46.154", "motivo": "break-even ...", "chiave": "k2"},
        # rifiutato/proposta non devono contare come movimento reale
        {"ticket": 10, "azione": "trailing_stop", "at": "2026-12-04T11:30:00Z",
         "esito": "HTTP 500: errore", "motivo": "trailing...", "chiave": "k3"},
        {"ticket": 10, "azione": "break_even", "at": "2026-12-04T11:31:00Z",
         "esito": "proposta; non inviato perche' FBL_STOP_AUTOMATICO non e' 1", "motivo": "be...", "chiave": "k4"},
        {"ticket": 11, "azione": "trailing_stop", "at": "2026-12-04T11:28:01Z",
         "esito": "HTTP 200: SL spostato a 99.0", "motivo": "altro ticket", "chiave": "k5"},
    ]
    out = m.estrai_spostamenti_da_eventi_controllo(eventi, 10)
    assert [v["chiave"] for v in out["sl_spostamenti"]] == ["k1", "k2"]
    assert out["trailing_spostamenti"][0]["sl_dopo"] == 3750.5
    assert out["trailing_spostamenti"][0]["sl_prima"] is None
    assert out["be_spostamenti"][0]["sl_dopo"] == 46.154
    # altro ticket isolato
    out11 = m.estrai_spostamenti_da_eventi_controllo(eventi, 11)
    assert len(out11["sl_spostamenti"]) == 1 and out11["sl_spostamenti"][0]["sl_dopo"] == 99.0


def test_carica_sorgenti_cabla_journal_controllo_posizioni_end_to_end(tmp_path, monkeypatch):
    # prepara risultati minimi + journal controllo_posizioni reale (formato HTTP 200)
    risultati = tmp_path / "risultati"
    risultati.mkdir()
    # file sorgenti minimi (mancanti => carica_json_file gestisce stato mancante, ma qui creiamo vuoti)
    for nome in m.FILE_SORGENTI.values():
        (risultati / nome).write_text("{}", encoding="utf-8")
    eventi = [
        {"ticket": 777, "azione": "break_even", "at": "2026-12-04T11:20:00Z",
         "esito": "HTTP 200: SL spostato a 2000.1", "motivo": "be", "chiave": "kbe"},
        {"ticket": 777, "azione": "trailing_stop", "at": "2026-12-04T11:28:01Z",
         "esito": "HTTP 200: SL spostato a 2005.5", "motivo": "trail", "chiave": "ktr"},
    ]
    (risultati / "controllo_posizioni_eventi_2026-12-04.json").write_text(
        __import__("json").dumps(eventi), encoding="utf-8")

    # no rete: opener che fallisce sempre
    class _NoNet:
        def open(self, *a, **k):
            raise OSError("no net in test")
    sorgenti = m.carica_sorgenti(base=str(tmp_path), opener=_NoNet(), giorni=7, includi_controllo_posizioni=True)
    assert isinstance(sorgenti.get("controllo_posizioni_eventi"), list)
    assert len(sorgenti["controllo_posizioni_eventi"]) == 2
    assert sorgenti.get("controllo_posizioni_risultati_dir") == str(risultati)

    # end-to-end: costruisci_record popola i contatori dal journal cablato
    monkeypatch.setattr(m, "attribuisci_strategia", lambda pos, sorgenti: ("breakout", {"tecnica":"ICT_FVG","confidenza":0.8,"sessione":"Londra"}, "registro"))
    monkeypatch.setattr(m, "sessione_da_utc", lambda ts, s1=None, s2=None: ("Londra", "stimata"))
    monkeypatch.setattr(m, "analisi_post_apertura", lambda pos, sorgenti: {"per_timeframe":{}, "sintesi":{}})
    monkeypatch.setattr(m, "costo_round_trip", lambda pos, sorgenti: {"costo_price":0.1})
    monkeypatch.setattr(m, "proposte_miglioramento", lambda *a, **k: [])
    monkeypatch.setattr(m, "esito_e_lezione", lambda *a, **k: ({"esito":"WIN","r_multiple":1.5,"motivo_chiusura":"TP"}, "ok"))
    monkeypatch.setattr(m, "concetti_da_formazione", lambda f: ["FVG"])
    pos = {"ticket":777,"asset":"XAUUSD","lato":"BUY","lotti":0.1,"ingresso":2000,"sl":1990,"tp":2020,
           "pnl_netto_eur":50,"stato":"CHIUSA","apertura_utc":"2026-01-01T08:00:00Z","chiusura_utc":"2026-01-01T09:00:00Z",
           "apertura_ts":1000,"chiusura_ts":2000,"extra":{},"fonte":"broker"}
    rec = m.costruisci_record(pos, sorgenti, {})
    assert rec["storico_sl_be_trailing_disponibile"] is True
    assert len(rec["sl_spostamenti"]) == 2
    assert len(rec["be_spostamenti"]) == 1
    assert len(rec["trailing_spostamenti"]) == 1
    assert {v["sl_dopo"] for v in rec["sl_spostamenti"]} == {2000.1, 2005.5}

    # opt-out: nessun cablaggio quando disabilitato
    sorgenti_off = m.carica_sorgenti(base=str(tmp_path), opener=_NoNet(), giorni=7, includi_controllo_posizioni=False)
    assert sorgenti_off.get("controllo_posizioni_eventi") == []
