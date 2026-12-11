from __future__ import annotations

import json
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import motore_apprendimento as ma  # noqa: E402
import esecutore_demo_live as es  # noqa: E402


def _report(parametri=None):
    return {
        "schema": ma.SCHEMA,
        "generato_utc": "2026-12-11T00:00:00+00:00",
        "gruppi": [],
        "parametri_generati": parametri or {},
        "parametri_non_generati": [],
        "chiavi_senza_riscontro": [],
        "soglia_campione": 30,
        "soglia_campione_variante": 30,
        "differenza_winrate_variante": 0.15,
        "n_posizioni_totali": 0,
        "n_posizioni_chiuse_totali": 0,
        "n_posizioni_collegate_al_segnale": 0,
        "quante_senza_attribuzione": 0,
        "registro_collegabile": {"per_ticket": 0},
        "disclaimer": "test",
    }


def test_scrittura_versionata_crea_snapshot_e_indice(tmp_path):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    report = _report({"choch_mss::XAUUSD": {"attiva": False, "motivo": "campione sfavorevole"}})
    esito = ma.scrivi_parametri_versionato(report, percorso_parametri=str(p_param), dir_storico=str(p_storico))

    assert esito["versione"] == 1
    assert p_param.exists()
    dati = json.loads(p_param.read_text(encoding="utf-8"))
    assert dati["schema"] == ma.SCHEMA
    assert dati["versione"] == 1
    assert dati["parametri"]["choch_mss::XAUUSD"]["attiva"] is False
    assert "generato_utc" in dati
    assert isinstance(dati.get("fonte_sha256"), str) and len(dati["fonte_sha256"]) == 64

    indice = json.loads((p_storico / "INDICE.json").read_text(encoding="utf-8"))
    assert indice["versione_corrente"] == 1
    assert len(indice["versioni"]) == 1
    snap = p_storico / "v0001.json"
    assert snap.exists()
    snap_dati = json.loads(snap.read_text(encoding="utf-8"))
    assert snap_dati["parametri"] == dati["parametri"]
    # compatibilita' esecutore: legge solo parametri
    voce = es.parametri_strategia("choch_mss", "XAUUSD", percorso=str(p_param))
    assert voce.get("attiva") is False


def test_versione_incrementa_e_snapshot_conserva_precedente(tmp_path):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({"a::XAUUSD": {"attiva": False}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    esito2 = ma.scrivi_parametri_versionato(_report({}),
                                            percorso_parametri=str(p_param), dir_storico=str(p_storico))
    assert esito2["versione"] == 2
    dati = json.loads(p_param.read_text(encoding="utf-8"))
    assert dati["versione"] == 2
    # report valido con 0 parametri sovrascrive a vuoto (comportamento attuale, reversibile)
    assert dati["parametri"] == {}
    v1 = json.loads((p_storico / "v0001.json").read_text(encoding="utf-8"))
    assert "a::XAUUSD" in v1["parametri"]
    indice = json.loads((p_storico / "INDICE.json").read_text(encoding="utf-8"))
    assert [v["versione"] for v in indice["versioni"]] == [1, 2]


def test_rollback_ripristina_versione_precedente(tmp_path):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({"a::XAUUSD": {"attiva": False, "motivo": "x"}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    ma.scrivi_parametri_versionato(_report({}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    esito = ma.rollback_parametri(1, percorso_parametri=str(p_param), dir_storico=str(p_storico))

    assert esito["ripristinata_versione"] == 1
    dati = json.loads(p_param.read_text(encoding="utf-8"))
    assert dati["parametri"]["a::XAUUSD"]["attiva"] is False
    # rollback crea nuova versione/snapshot (tracciabile), non riscrive silenziosamente
    assert dati["versione"] == 3
    assert dati.get("rollback_da_versione") == 2
    indice = json.loads((p_storico / "INDICE.json").read_text(encoding="utf-8"))
    assert indice["versione_corrente"] == 3
    assert indice["versioni"][-1]["tipo"] == "rollback"
    assert indice["versioni"][-1]["ripristinata_versione"] == 1


def test_rollback_ultima_versione(tmp_path):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({"a::XAUUSD": {"attiva": False}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    ma.scrivi_parametri_versionato(_report({"b::XAUUSD": {"attiva": False}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    esito = ma.rollback_parametri("ultima", percorso_parametri=str(p_param), dir_storico=str(p_storico))
    # ultima = versione precedente alla corrente (v1), non la corrente v2
    assert esito["ripristinata_versione"] == 1
    dati = json.loads(p_param.read_text(encoding="utf-8"))
    assert "a::XAUUSD" in dati["parametri"]
    assert "b::XAUUSD" not in dati["parametri"]


def test_scrittura_atomica_non_lascia_temp_e_non_corrompe(tmp_path):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({"a::XAUUSD": {"attiva": False}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    ma.scrivi_parametri_versionato(_report({"b::XAUUSD": {"attiva": False}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    # nessun file temporaneo lasciato
    residui = [p.name for p in tmp_path.iterdir() if p.name.endswith('.tmp')]
    assert residui == []
    # file leggibile
    dati = json.loads(p_param.read_text(encoding="utf-8"))
    assert dati["parametri"]["b::XAUUSD"]["attiva"] is False


def test_lista_versioni(tmp_path):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({}), percorso_parametri=str(p_param), dir_storico=str(p_storico))
    ma.scrivi_parametri_versionato(_report({"a::XAUUSD": {"attiva": False}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    lista = ma.lista_versioni(dir_storico=str(p_storico))
    assert [v["versione"] for v in lista] == [1, 2]


def test_report_malformato_non_sovrascrive(tmp_path):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({"a::XAUUSD": {"attiva": False}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    prima = p_param.read_text(encoding="utf-8")
    for cattivo in (None, {}, {"parametri_generati": None}, {"parametri_generati": []}):
        try:
            ma.scrivi_parametri_versionato(cattivo, percorso_parametri=str(p_param), dir_storico=str(p_storico))
        except ValueError:
            pass
        else:
            raise AssertionError(f"report malformato accettato: {cattivo!r}")
    dopo = p_param.read_text(encoding="utf-8")
    assert dopo == prima
    indice = json.loads((p_storico / "INDICE.json").read_text(encoding="utf-8"))
    assert len(indice["versioni"]) == 1


def test_esecutore_legge_parametri_dopo_versioning(tmp_path):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({"choch_mss::XAUUSD": {"attiva": False, "motivo": "x"}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    # chiave specifica
    voce = es.parametri_strategia("choch_mss", "XAUUSD", percorso=str(p_param))
    assert voce.get("attiva") is False
    # chiave assente -> vuoto
    assert es.parametri_strategia("altro", "XAUUSD", percorso=str(p_param)) == {}
    # file con campi extra non rompe
    dati = json.loads(p_param.read_text(encoding="utf-8"))
    assert dati["versione"] == 1 and "fonte_sha256" in dati



def test_cli_ispeziona_decisione(tmp_path, monkeypatch, capsys):
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({"choch_mss::XAUUSD": {"attiva": False, "motivo": "x"}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    monkeypatch.setattr(ma, "OUT_PARAMETRI", str(p_param))
    monkeypatch.setattr(ma, "DIR_PARAMETRI_STORICO", str(p_storico))
    rc = ma.main(["--ispeziona", "--strategia", "choch_mss", "--asset", "XAUUSD"])
    assert rc == 0
    out = capsys.readouterr().out
    obj = json.loads(out.strip().splitlines()[-1])
    assert obj["strategia"] == "choch_mss"
    assert obj["asset"] == "XAUUSD"
    assert obj["bloccata"] is True
    assert obj["voce"]["attiva"] is False

def test_cli_lista_versioni_e_rollback(tmp_path, monkeypatch):
    # lavora su path isolati senza toccare i risultati reali
    p_param = tmp_path / "PARAMETRI_STRATEGIA.json"
    p_storico = tmp_path / "parametri_strategia_storico"
    ma.scrivi_parametri_versionato(_report({"a::XAUUSD": {"attiva": False}}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    ma.scrivi_parametri_versionato(_report({}),
                                   percorso_parametri=str(p_param), dir_storico=str(p_storico))
    monkeypatch.setattr(ma, "OUT_PARAMETRI", str(p_param))
    monkeypatch.setattr(ma, "DIR_PARAMETRI_STORICO", str(p_storico))
    # lista
    rc = ma.main(["--lista-versioni"])
    assert rc == 0
    # rollback
    rc = ma.main(["--rollback", "1"])
    assert rc == 0
    dati = json.loads(p_param.read_text(encoding="utf-8"))
    assert dati["versione"] == 3
    assert dati["rollback_a_versione"] == 1
    assert dati["parametri"]["a::XAUUSD"]["attiva"] is False
