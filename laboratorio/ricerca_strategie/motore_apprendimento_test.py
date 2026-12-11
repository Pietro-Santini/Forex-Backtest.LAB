"""Motore di apprendimento — prove sul collegamento con esecutore_demo_live.py.

Prove comportamentali: nessun ordine viene inviato (DRY-RUN), nessuna POST. Un gruppo
copre parametri_strategia() (sola lettura di risultati/PARAMETRI_STRATEGIA.json,
fail-safe su file assente/malformato), l'altro copre il suo effetto dentro valuta()
(strategia disattivata, RR minimo e distanza minima effettivi sostituiti SOLO se il
file contiene quella chiave).

AGGIONTO (4 dicembre 2026): il terzo gruppo misura il DIFETTO misurato prima — le chiavi
dei due lati non si incontravano. Il motore raggruppava per
posizioni[].strategia.nome_formazione (oggi 'dato non disponibile' per tutte le 65 chiuse),
l'esecutore cerca il nome vero della formazione: una chiave NON_ATTRIBUITA non incontra
mai un'opportunita' reale. Qui si misura che la funzione chiave_strategia() del motore,
con lo STESSO ordine di campi dell'esecutore, dia per ogni opportunita' reale lo stesso
nome che l'esecutore cerca — e che una chiave senza riscontro non generi parametri.
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

mod = importlib.import_module("esecutore_demo_live")
motore = importlib.import_module("motore_apprendimento")

BARRA = "2026-11-30T01:45:00Z"


def opp(**campi) -> dict:
    base = {
        "timestamp_utc": "2026-11-30T01:52:41Z",
        "barra_utc": BARRA,
        "asset": "XAUUSD",
        "timeframe": "M15",
        "sessione": "London (07-16 UTC)",
        "nome_formazione": "choch_mss",
        "direzione": 1,
        "in_formazione": True,
        "livelli": {},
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


def prezzi() -> dict:
    return {"XAUUSD": {"prezzo": 3690.0, "timestamp_utc": BARRA, "fonte": "prova"}}


def valuta_segnale(segnale: dict) -> dict:
    return mod.valuta(segnale, prezzi(), {}, 10, 0, 10000.0, {}, None, None, None)


# --------------------------------------------------------------------- parametri_strategia


def test_file_assente_restituisce_dizionario_vuoto(tmp_path):
    percorso = tmp_path / "non_esiste.json"
    assert mod.parametri_strategia("X", "XAUUSD", percorso=str(percorso)) == {}


def test_senza_strategia_o_asset_restituisce_vuoto(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {"X::XAUUSD": {"attiva": False}}}),
                         encoding="utf-8")
    assert mod.parametri_strategia(None, "XAUUSD", percorso=str(percorso)) == {}
    assert mod.parametri_strategia("X", "", percorso=str(percorso)) == {}


def test_json_malformato_non_lancia_eccezioni(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text("{ non e' json valido", encoding="utf-8")
    assert mod.parametri_strategia("X", "XAUUSD", percorso=str(percorso)) == {}


def test_chiave_corrispondente_restituisce_la_voce(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"attiva": False, "motivo": "prova"},
    }}), encoding="utf-8")
    voce = mod.parametri_strategia("choch_mss", "XAUUSD", percorso=str(percorso))
    assert voce == {"attiva": False, "motivo": "prova"}


def test_chiave_con_sessione_vince_su_quella_senza(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"rr_min": 2.0},
        "choch_mss::XAUUSD::Londra": {"rr_min": 1.2},
    }}), encoding="utf-8")
    voce = mod.parametri_strategia("choch_mss", "XAUUSD", "Londra", percorso=str(percorso))
    assert voce["rr_min"] == 1.2


def test_chiave_assente_restituisce_vuoto(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {"ALTRO::EURUSD": {"attiva": False}}}),
                         encoding="utf-8")
    assert mod.parametri_strategia("choch_mss", "XAUUSD", percorso=str(percorso)) == {}


# --------------------------------------------------------------------- effetto dentro valuta()


def test_senza_file_comportamento_identico_a_prima(monkeypatch, tmp_path):
    """Fail-safe: file inesistente -> nessuna regressione, stessa soglia di sempre."""
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(tmp_path / "assente.json"))
    riga = valuta_segnale(opp())
    assert riga["esito"] == "DRY-RUN"
    assert "motore di apprendimento" not in (riga.get("motivo") or "")


def test_strategia_disattivata_non_invia(monkeypatch, tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"attiva": False, "motivo": "campione sfavorevole misurato"},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp())
    assert riga["esito"] == "NON INVIATO"
    assert "motore di apprendimento" in riga["motivo"]
    assert "campione sfavorevole misurato" in riga["motivo"]


def test_rr_min_effettivo_sostituisce_il_globale(monkeypatch, tmp_path):
    """RR del segnale e' 2.0 (tp 3710, entry 3690, sl 3680 -> rr=2.0). Con rr_min
    appreso a 2.5 il segnale va scartato per RR sotto soglia; con rr_min globale
    (1.5 di default) lo stesso segnale passerebbe questo controllo."""
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"rr_min": 2.5, "motivo": "prova"},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp())
    assert riga["esito"] == "SCARTATO"
    assert "RR" in riga["motivo"] and "2.5" in riga["motivo"]


def test_distanza_min_pip_effettiva_sostituisce_il_globale(monkeypatch, tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"distanza_min_pip": 2000, "motivo": "prova"},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp())
    assert riga["esito"] == "SCARTATO"
    assert "distanza entry-stop" in riga["motivo"]


def test_sessione_qualificata_usata_quando_presente(monkeypatch, tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"rr_min": 1.0},
        "choch_mss::XAUUSD::London (07-16 UTC)": {"rr_min": 2.5},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp(sessione="London (07-16 UTC)"))
    assert riga["esito"] == "SCARTATO"
    assert "2.5" in riga["motivo"]


# ------------------------------------------- chiavi che si incontrano (motore <-> esecutore)


def _opportunita_reali() -> list[dict]:
    percorso = QUI / "risultati" / "OPPORTUNITA_LIVE.json"
    if not percorso.exists():
        pytest.skip("opportunita reali non presenti in questa copia del repository")
    grezzo = json.loads(percorso.read_text(encoding="utf-8"))
    lista = grezzo if isinstance(grezzo, list) else (grezzo.get("opportunita") or [])
    opportunita = [o for o in lista if isinstance(o, dict)]
    if not opportunita:
        pytest.skip("opportunita reali vuote in questa copia del repository")
    return opportunita


def test_chiave_strategia_del_motore_e_quella_dell_esecutore_si_incontrano():
    """MISURATO: prima della cura il motore raggruppava per
    posizioni[].strategia.nome_formazione (oggi 'dato non disponibile' per tutte le 65
    chiuse) mentre l'esecutore cerca il nome vero della formazione: le chiavi non si
    incontravano MAI. Ora esiste UNA SOLA funzione, con lo stesso ordine di campi
    (regola, nome_regola, strategia, nome_formazione): per ogni opportunita' reale il
    nome deciso dal motore deve essere identico a quello cercato dall'esecutore."""
    opportunita = _opportunita_reali()
    assert opportunita, "nessuna opportunita' reale da misurare"
    diversi = [(motore.chiave_strategia(o), mod.nome_strategia(o))
               for o in opportunita
               if motore.chiave_strategia(o) != mod.nome_strategia(o)]
    assert diversi == [], (
        "la chiave del motore e quella cercata dall'esecutore devono coincidere: " + str(diversi))


def test_la_chiave_generata_dal_motore_e_quella_che_leggerebbe_l_esecutore(tmp_path):
    """Il nome deciso dal motore, messo nella chiave che il motore genera, deve essere
    trovato dall'esecutore con il nome che lui legge dalla STESSA opportunita': la chiave
    generata e la chiave cercata sono la stessa stringa."""
    opportunita = _opportunita_reali()
    campione = opportunita[0]
    nome = motore.chiave_strategia(campione)
    asset = str(campione.get("asset") or "")
    # il formato della chiave e' lo stesso su entrambi i lati
    assert motore.chiave(nome, asset) == f"{nome}::{asset}"
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        motore.chiave(nome, asset): {"attiva": False, "motivo": "campione sfavorevole"},
    }}), encoding="utf-8")
    voce = mod.parametri_strategia(mod.nome_strategia(campione), asset, percorso=str(percorso))
    assert voce.get("attiva") is False, (
        "la chiave generata dal motore deve essere trovata dall'esecutore, non essere "
        "lettera morta")


def test_ordine_dei_campi_della_chiave_condivisa():
    """Stesso ordine dichiarato dell'esecutore (campo_strategia): regola, nome_regola,
    strategia, nome_formazione. Se l'ordine cambiasse, una opportunita' che dichiara due
    campi verrebbe letta in modo diverso dai due lati."""
    candidata = opp(nome_formazione="choch_mss", regola="regola_del_proprietario",
                    nome_regola="", strategia="")
    assert motore.chiave_strategia(candidata) == "regola_del_proprietario"
    assert mod.nome_strategia(candidata) == "regola_del_proprietario"
    assert motore.chiave_strategia(opp(nome_regola="seconda", nome_formazione="choch_mss")) \
        == "seconda"
    assert motore.chiave_strategia(opp(strategia="terza", nome_formazione="choch_mss")) \
        == "terza"


def test_dato_non_disponibile_non_e_una_strategia():
    """Un nome mancante o 'dato non disponibile' non deve mai diventare una chiave con
    cui spegnere una strategia vera."""
    assert motore.chiave_strategia(opp(nome_formazione="dato non disponibile")) \
        == motore.NON_ATTRIBUITA
    assert motore.chiave_strategia(opp(nome_formazione="")) == motore.NON_ATTRIBUITA


def test_chiave_non_attribuita_non_genera_parametri_neanche_sopra_soglia():
    """TETTO DI PRUDENZA: posizioni chiuse sopra soglia, tutte a stop loss, nessuna strategia
    attribuita — prima della cura questo gruppo generava un parametro
    "NON_ATTRIBUITA::XAUUSD" con attiva:false."""
    sopra = motore.SOGLIA_CAMPIONE
    def pos(n):
        return {"stato": "CHIUSA", "asset": "XAUUSD", "ticket": f"T{n}",
                "strategia": {"nome_formazione": "dato non disponibile"},
                "esito_reale": {"esito_dichiarato": "LOSS", "motivo_broker": "SL",
                                "r_realizzato": -1.0, "pnl_netto_eur": -11.0}}
    report = motore.costruisci_report({"posizioni": [pos(i) for i in range(sopra)]},
                                      registro={}, opportunita=[{"nome_formazione": "choch_mss"}])
    assert report["parametri_generati"] == {}, (
        "una chiave NON_ATTRIBUITA non deve generare nessun parametro: " + str(report["parametri_generati"]))
    motivi = [v["motivo"] for v in report["parametri_non_generati"]]
    assert motivi and all("NON_ATTRIBUITA" in m for m in motivi), motivi
    assert any(v["parametro_generato"] is False
               for v in report["chiavi_non_corrispondenti"])


def test_collegamento_per_ticket_genera_la_chiave_giusta():
    """Appena l'esecutore scrivera' il ticket (oggi nullo per colpa del canale ordini),
    la posizione chiusa viene attribuita al segnale del registro per ticket esatto, e la
    chiave generata e' quella che l'esecutore cerca."""
    sopra = motore.SOGLIA_CAMPIONE
    def pos(n):
        return {"stato": "CHIUSA", "asset": "XAUUSD", "ticket": f"T{n}",
                "strategia": {"nome_formazione": "dato non disponibile"},
                "esito_reale": {"esito_dichiarato": "LOSS", "motivo_broker": "SL",
                                "r_realizzato": -1.0, "pnl_netto_eur": -11.0}}
    registro = {"tentativi": [{"ticket": f"T{n}", "asset": "XAUUSD", "direzione_testo": "SELL",
                               "barra_utc": "2026-12-03T10:00:00Z",
                               "nome_formazione": "choch_mss"} for n in range(sopra)]}
    report = motore.costruisci_report({"posizioni": [pos(i) for i in range(sopra)]},
                                      registro=registro)
    gruppi = {(g["strategia"], g["asset"]) for g in report["gruppi"]}
    assert ("choch_mss", "XAUUSD") in gruppi, gruppi
    assert report["parametri_generati"], "con la strategia attribuita e il campione sopra soglia il parametro deve nascere"
    assert motore.chiave("choch_mss", "XAUUSD") in report["parametri_generati"]
    assert report["n_posizioni_collegate_al_segnale"] == sopra


def test_senza_ticket_nel_registro_non_si_attribuisce_niente():
    """Oggi tutti i 7442 tentativi del registro hanno ticket nullo: il collegamento non
    puo' attribuire niente, e il motore deve dirlo invece di inventare."""
    sopra = motore.SOGLIA_CAMPIONE
    def pos(n):
        return {"stato": "CHIUSA", "asset": "XAUUSD", "ticket": 153000000000 + n,
                "strategia": {"nome_formazione": "dato non disponibile"},
                "esito_reale": {"esito_dichiarato": "LOSS", "motivo_broker": "SL",
                                "r_realizzato": -1.0, "pnl_netto_eur": -11.0}}
    registro = {"tentativi": [{"ticket": None, "asset": "XAUUSD", "direzione_testo": "SELL",
                               "barra_utc": "2026-12-03T10:00:00Z",
                               "nome_formazione": "choch_mss"} for _ in range(40)]}
    report = motore.costruisci_report({"posizioni": [pos(i) for i in range(sopra)]},
                                      registro=registro)
    assert report["n_posizioni_collegate_al_segnale"] == 0
    assert report["registro"]["senza_ticket"] == 40
    assert report["parametri_generati"] == {}


# ------------------------------ integrazione cervello decisioni (15A/16A)


def test_cervello_parametri_sotto_campione_minimo_non_applica():
    """Sotto campione minimo il cervello NON applica e restituisce decisione tracciata."""
    decisione = motore.decisione_parametro_via_cervello(
        parametro="rr_min",
        prima=1.5,
        dopo=2.0,
        campione=5,
        campione_minimo=25,
        asset="XAUUSD",
        strategia="choch_mss",
        motivo="test sotto campione",
    )
    assert decisione["applicata"] is False
    assert decisione["motivo_blocco"] == "campione_insufficiente"
    assert decisione["prima"] == 1.5
    assert decisione["dopo"] == 1.5  # non applicato: resta il prima
    assert isinstance(decisione["perche"], str) and decisione["perche"].strip()
    assert decisione["campione"] == 5


def test_cervello_parametri_sopra_soglia_applica_con_prima_dopo_perche():
    """Sopra soglia e guardrail ok: applicato con prima/dopo/perche tracciati."""
    decisione = motore.decisione_parametro_via_cervello(
        parametro="rr_min",
        prima=1.5,
        dopo=2.0,
        campione=30,
        campione_minimo=25,
        asset="XAUUSD",
        strategia="choch_mss",
        motivo="R medio debole, alzo RR minimo",
    )
    assert decisione["applicata"] is True
    assert decisione["motivo_blocco"] is None
    assert decisione["prima"] == 1.5
    assert decisione["dopo"] == 2.0
    assert "alzo RR minimo" in decisione["perche"]
    assert decisione["campione"] == 30
    assert decisione["parametro_richiesto"] == "rr_min"
    assert decisione["parametro_cervello"] == "rr_min"
    assert decisione["regola_guardrail"] == "guardrail_superati"


def test_cervello_parametri_pausa_dopo_stop_minuti_mappata():
    """Il nome pausa_dopo_stop_minuti viene accettato e mappato al cervello."""
    decisione = motore.decisione_parametro_via_cervello(
        parametro="pausa_dopo_stop_minuti",
        prima=0,
        dopo=30,
        campione=40,
        campione_minimo=25,
        asset="EURUSD",
        strategia="choch_mss",
        motivo="pausa prudente dopo stop",
    )
    assert decisione["applicata"] is True
    assert decisione["parametro_richiesto"] == "pausa_dopo_stop_minuti"
    assert decisione["parametro_cervello"] == "pausa_dopo_stop"
    assert decisione["dopo"] == 30
    assert decisione["prima"] == 0


def test_report_scrive_decisioni_cervello_tracciate():
    """Quando il motore genera un parametro, il report contiene decisioni_cervello tracciate."""
    sopra = motore.SOGLIA_CAMPIONE
    def pos(n):
        return {"stato": "CHIUSA", "asset": "XAUUSD", "ticket": f"T{n}",
                "strategia": {"nome_formazione": "dato non disponibile"},
                "esito_reale": {"esito_dichiarato": "LOSS", "motivo_broker": "SL",
                                "r_realizzato": -1.0, "pnl_netto_eur": -11.0}}
    registro = {"tentativi": [{"ticket": f"T{n}", "asset": "XAUUSD", "direzione_testo": "SELL",
                               "barra_utc": "2026-12-03T10:00:00Z",
                               "nome_formazione": "choch_mss"} for n in range(sopra)]}
    report = motore.costruisci_report({"posizioni": [pos(i) for i in range(sopra)]},
                                      registro=registro)

    assert "decisioni_cervello" in report
    decisioni = report["decisioni_cervello"]
    assert isinstance(decisioni, list) and len(decisioni) >= 1

    # ogni decisione deve essere tracciata (prima/dopo/perche/campione/applicata)
    trovata_attiva = False
    for d in decisioni:
        assert "prima" in d
        assert "dopo" in d
        assert "perche" in d and str(d["perche"]).strip()
        assert "campione" in d
        assert "applicata" in d
        assert "regola" in d
        assert d.get("modulo") == "parametri"
        if d.get("parametro_richiesto") == "attiva":
            trovata_attiva = True
            assert d["applicata"] is True
            assert d["prima"] is True
            assert d["dopo"] is False
            assert d["campione"] == sopra
    assert trovata_attiva, "deve esserci una decisione cervello per il parametro attiva"

    # la decisione deve essere presente anche nel gruppo
    gruppo = [g for g in report["gruppi"] if g["strategia"] == "choch_mss"][0]
    assert gruppo["decisioni_cervello"]
    assert gruppo["decisioni_cervello"][0]["applicata"] is True


def test_report_sotto_soglia_non_genera_decisioni_cervello_ne_parametri():
    """Sotto soglia: nessun parametro e nessuna decisione cervello (non si propone correzione)."""
    def pos(i):
        return {"stato": "CHIUSA", "asset": "XAUUSD", "ticket": f"S{i}",
                "strategia": {"nome_formazione": "choch_mss"},
                "esito_reale": {"esito_dichiarato": "WIN", "motivo_broker": "TP",
                                "r_realizzato": 2.0, "pnl_netto_eur": 10.0}}
    report = motore.costruisci_report({"posizioni": [pos(i) for i in range(3)]},
                                      registro={}, opportunita=[])
    assert report["parametri_generati"] == {}
    assert report["decisioni_cervello"] == []

# ------------------------------ regola 11: almeno 30 operazioni prima di migliorare


def test_regola11_sotto_30_nessun_miglioramento_sopra_30_si():
    """Regola 11 (LISTA MAIN): nessun miglioramento/parametro prima di 30 operazioni
    per indicatore/strategia. 29 trade = solo lezione, 30 trade = correzione applicabile."""
    assert motore.MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE == 30
    assert motore.SOGLIA_CAMPIONE >= 30

    def pos(n):
        return {"stato": "CHIUSA", "asset": "XAUUSD", "ticket": f"R11_{n}",
                "strategia": {"nome_formazione": "dato non disponibile"},
                "esito_reale": {"esito_dichiarato": "LOSS", "motivo_broker": "SL",
                                "r_realizzato": -1.0, "pnl_netto_eur": -11.0}}
    registro = {"tentativi": [{"ticket": f"R11_{n}", "asset": "XAUUSD", "direzione_testo": "SELL",
                               "barra_utc": "2026-12-03T10:00:00Z",
                               "nome_formazione": "choch_mss"} for n in range(40)]}

    sotto = motore.costruisci_report({"posizioni": [pos(i) for i in range(29)]},
                                     registro=registro)
    assert sotto["parametri_generati"] == {}
    assert sotto["gruppi"][0]["sopra_soglia_campione"] is False
    assert sotto["gruppi"][0]["statistiche"]["n_chiuse"] == 29
    # il motivo deve essere dichiarato, non silenzioso
    assert any("sotto soglia" in str(b.get("motivo", "")).lower()
               for b in sotto["parametri_non_generati"])

    sopra = motore.costruisci_report({"posizioni": [pos(i) for i in range(30)]},
                                     registro=registro)
    assert sopra["gruppi"][0]["sopra_soglia_campione"] is True
    assert sopra["gruppi"][0]["statistiche"]["n_chiuse"] == 30
    # campione sopra soglia e strategia attribuita: il motore puo' applicare il miglioramento
    assert motore.chiave("choch_mss", "XAUUSD") in sopra["parametri_generati"]


def test_regola11_variante_sessione_richiede_30_operazioni():
    """Regola 11: anche una variante per sessione (miglioramento) richiede almeno 30 operazioni."""
    assert motore.SOGLIA_CAMPIONE_VARIANTE >= 30
    _t = motore._trade
    pochi = ([_t("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(18)]
             + [_t("LOSS", "SL", -1.0, sessione="Tokyo (00-08)") for _ in range(12)]
             + [_t("WIN", "TP", 2.0, sessione="Tokyo (00-08)") for _ in range(3)])
    stat_pochi = motore.statistiche(pochi)
    assert motore.variante_per_sessione(pochi, stat_pochi) is None

    abbastanza = ([_t("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(30)]
                  + [_t("LOSS", "SL", -1.0, sessione="Tokyo (00-08)") for _ in range(12)]
                  + [_t("WIN", "TP", 2.0, sessione="Tokyo (00-08)") for _ in range(3)])
    stat_abbastanza = motore.statistiche(abbastanza)
    v = motore.variante_per_sessione(abbastanza, stat_abbastanza)
    assert v is not None and v[0] == "Londra (08-13)"


def test_collegamento_ticket_contato_anche_se_nome_gia_presente(tmp_path, monkeypatch):
    # Posizioni con nome_formazione gia' presente (attribuite per nome) MA ticket collegabile al registro.
    ml = {"posizioni": [
        {"stato": "CHIUSA", "asset": "XAUUSD", "ticket": "1001",
         "strategia": {"nome_formazione": "choch_mss"},
         "esito_reale": {"pnl_netto_eur": -10.0, "r_realizzato": -1.0, "motivo_chiusura": "sl"}},
        {"stato": "CHIUSA", "asset": "XAUUSD", "ticket": "1002",
         "strategia": {"nome_formazione": "choch_mss"},
         "esito_reale": {"pnl_netto_eur": -10.0, "r_realizzato": -1.0, "motivo_chiusura": "sl"}},
    ]}
    registro = {"tentativi": [
        {"ticket": "1001", "asset": "XAUUSD", "direzione": "long", "nome_formazione": "choch_mss"},
        {"ticket": "1002", "asset": "XAUUSD", "direzione": "long", "nome_formazione": "choch_mss"},
    ]}
    # Registro su disco: costruisci_report deve leggerlo anche se i nomi sono gia' attribuiti.
    reg_path = tmp_path / "REGISTRO_TRADE_LIVE.json"
    reg_path.write_text(json.dumps(registro), encoding="utf-8")
    opp_path = tmp_path / "OPPORTUNITA_LIVE.json"
    opp_path.write_text(json.dumps([]), encoding="utf-8")
    monkeypatch.setattr(motore, "P_REGISTRO", str(reg_path))
    monkeypatch.setattr(motore, "P_OPPORTUNITA", str(opp_path))
    report = motore.costruisci_report(ml)
    assert report["registro"]["con_ticket"] == 2
    assert report["n_posizioni_collegate_al_segnale"] == 2


def test_statistiche_winrate_e_sl_con_dati_reali_none_e_motivo_lungo():
    # Caso reale misurato: esito_dichiarato=None per 104/104 trade live, motivo_broker
    # a volte stringa lunga "fallimento: chiusura per stop loss..." (con pnl talvolta >0).
    # Il win_rate non deve restare 0% quando ci sono trade con pnl>0, e lo sl_rate deve
    # riconoscere le chiusure SL anche quando il motivo e' una stringa lunga.
    trades = [
        {"esito_reale": {"esito_dichiarato": None, "motivo_broker": "SL", "pnl_netto_eur": -40.0, "r_realizzato": -1.0, "durata_minuti": 10}},
        {"esito_reale": {"esito_dichiarato": None, "motivo_broker": "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)", "pnl_netto_eur": 5.0, "r_realizzato": 0.13, "durata_minuti": 5}},
        {"esito_reale": {"esito_dichiarato": None, "motivo_broker": "TP", "pnl_netto_eur": 20.0, "r_realizzato": 1.2, "durata_minuti": 30}},
        {"esito_reale": {"esito_dichiarato": None, "motivo_broker": "manuale", "pnl_netto_eur": 1.0, "r_realizzato": 0.05, "durata_minuti": 2}},
    ]
    stat = motore.statistiche(trades)
    # 3 trade su 4 hanno pnl>0 (incluso lo "stop loss" con slippage positiva e il manuale)
    assert stat["win_rate"] == 0.75
    # 2 su 4 sono chiusure per stop loss (esatto o stringa lunga)
    assert stat["sl_rate"] == 0.5
    # 1 su 4 take profit
    assert stat["tp_rate"] == 0.25
