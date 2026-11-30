"""GET /live/opportunita: elenco live del monitor, in sola lettura.

Il banco misura il COMPORTAMENTO della rotta, non il testo del sorgente: uno shape preciso,
il conteggio preso dal file, l'elenco completo (non troncato), nessuna scrittura, l'assenza di
una rotta che scriva, e il caso in cui il file non c'e' o e' invalido.

Il percorso di prova e' sempre temporaneo (FBL_OPPORTUNITA_LIVE): ne' il file vero del monitor
ne' la cartella dati dell'utente vengono toccati.
"""
import builtins
import importlib
import json
import os
import pathlib
import sys
import types

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(RADICE, "installer_build", "build")
sys.path.insert(0, BUILD)
sys.path.insert(0, os.path.join(BUILD, "segnali_telegram"))


@pytest.fixture
def ponte(monkeypatch, tmp_path):
    """Ponte importato fresco: senza reload arriverebbe quello in cache da un altro banco,
    con le sue dipendenze finte e le sue patch (lezione gia' pagata in questo laboratorio)."""
    if "MetaTrader5" not in sys.modules:
        sys.modules["MetaTrader5"] = types.SimpleNamespace(
            initialize=lambda *a, **k: False, shutdown=lambda: None,
            terminal_info=lambda: None, account_info=lambda: None,
            last_error=lambda: (0, ""))
    if "pywinauto" not in sys.modules:
        sys.modules["pywinauto"] = types.ModuleType("pywinauto")
    monkeypatch.setenv("FBL_DATI", str(tmp_path / "dati"))
    (tmp_path / "dati").mkdir(exist_ok=True)
    # TestClient arriva da "testserver": il controllo di accesso va messo sotto la prova.
    import accesso_condiviso
    monkeypatch.setattr(accesso_condiviso, "motivo_rifiuto", lambda request: None)
    monkeypatch.setenv("FBL_OPPORTUNITA_LIVE", str(tmp_path / "OPPORTUNITA_LIVE.json"))
    import bridge
    return importlib.reload(bridge)


def _voci(quante=3):
    """Voci con la forma del file vero: timestamp UTC esplicito, nessun dato inventato altrove."""
    return [{
        "timestamp_utc": "2026-11-30T0%d:55:29Z" % (i + 1),
        "barra_utc": "2026-11-30T0%d:55:00Z" % (i + 1),
        "asset": asset,
        "timeframe": "M5",
        "nome_formazione": "premium_discount",
        "direzione": 1 if i % 2 == 0 else -1,
        "entry": 100.0 + i,
        "sl": 99.0 + i,
        "tp": 102.0 + i,
        "stato": "osservata",
    } for i, asset in enumerate(("XAUUSD", "US30", "GBPUSD")[:quante])]


def _scrivi(percorso, contenuto):
    percorso.write_text(json.dumps(contenuto, ensure_ascii=False), encoding="utf-8")


def _casa_finta(monkeypatch, tmp_path):
    """Path.home() sotto la prova: nessun test deve leggere la home vera del proprietario."""
    casa = tmp_path / "casa_finta"
    casa.mkdir(exist_ok=True)
    monkeypatch.setattr(pathlib.Path, "home", classmethod(lambda cls: casa))
    return casa


def test_get_risponde_200_con_shape_e_elenco_completo(ponte, tmp_path):
    voci = _voci()
    _scrivi(tmp_path / "OPPORTUNITA_LIVE.json", voci)
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/opportunita")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert set(dato) == {"ok", "fonte", "aggiornato_utc", "conteggio", "opportunita"}
    assert dato["ok"] is True
    assert dato["fonte"] == "OPPORTUNITA_LIVE.json"
    assert dato["aggiornato_utc"] == max(v["timestamp_utc"] for v in voci)
    assert dato["conteggio"] == len(voci)
    assert dato["opportunita"] == voci, "l'elenco va passato intero, non riassunto"


def test_header_no_store_ed_assenza_di_scritture(ponte, monkeypatch, tmp_path):
    percorso = tmp_path / "OPPORTUNITA_LIVE.json"
    _scrivi(percorso, _voci(2))
    prima = percorso.read_bytes()
    mtime_prima = percorso.stat().st_mtime_ns
    scritture = []
    apripvero = builtins.open

    def apri_spia(file, mode="r", *args, **kwargs):
        if any(c in mode for c in "wax+"):
            scritture.append((str(file), mode))
        return apripvero(file, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", apri_spia)
    from fastapi.testclient import TestClient
    client = TestClient(ponte.app)

    r = client.get("/live/opportunita")
    post = client.post("/live/opportunita")

    assert r.status_code == 200, r.text
    assert "no-store" in r.headers.get("cache-control", ""), (
        "il browser non deve poter servire un elenco vecchio: " + str(r.headers))
    assert scritture == [], "la rotta non deve aprire nulla in scrittura: " + str(scritture)
    assert percorso.read_bytes() == prima, "il file del monitor non va modificato"
    assert percorso.stat().st_mtime_ns == mtime_prima, "il file del monitor non va riscritto"
    assert post.status_code == 405, "non deve esistere una strada per scrivere sulla rotta"


def test_file_mancante_da_ok_false_con_elenco_vuoto(ponte):
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/opportunita")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["ok"] is False
    assert dato["opportunita"] == []
    assert isinstance(dato["errore"], str) and dato["errore"]
    assert "conteggio" not in dato and "fonte" not in dato


def test_file_invalido_non_inventa_dati(ponte, tmp_path):
    (tmp_path / "OPPORTUNITA_LIVE.json").write_text("{non e' json", encoding="utf-8")
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/opportunita")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["ok"] is False
    assert dato["opportunita"] == []
    assert "non valido" in dato["errore"], dato


def test_percorso_risolto_dalla_radice_del_progetto(ponte, monkeypatch, tmp_path):
    """Senza override e con home vuota, il file si trova rispetto alla radice sorgente."""
    monkeypatch.delenv("FBL_OPPORTUNITA_LIVE", raising=False)
    _casa_finta(monkeypatch, tmp_path)  # controllo: la home non deve nascondere la radice
    destinazione = (tmp_path / "laboratorio" / "ricerca_strategie" / "risultati"
                    / "OPPORTUNITA_LIVE.json")
    destinazione.parent.mkdir(parents=True)
    voci = _voci(2)
    _scrivi(destinazione, voci)
    monkeypatch.setattr(ponte, "_radice_progetto", lambda: str(tmp_path))
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/opportunita")

    assert r.status_code == 200, r.text
    assert r.json()["opportunita"] == voci
    assert r.json()["conteggio"] == 2


def test_fallback_dalla_home_senza_variabile_ambiente(ponte, monkeypatch, tmp_path):
    """Il Setup gira da AppData\\Local\\Programs: senza FBL_OPPORTUNITA_LIVE il file va
    trovato nel checkout del proprietario sotto la home. La home e' finta, nessun file reale
    viene letto o scritto; la radice sorgente e' vuota per essere sicuri che vinca la home."""
    monkeypatch.delenv("FBL_OPPORTUNITA_LIVE", raising=False)
    casa = _casa_finta(monkeypatch, tmp_path)
    destinazione = (casa / "Documents" / "GitHub" / "Forex-Backtest.LAB"
                    / "laboratorio" / "ricerca_strategie" / "risultati" / "OPPORTUNITA_LIVE.json")
    destinazione.parent.mkdir(parents=True)
    voci = _voci(2)
    _scrivi(destinazione, voci)
    radice_vuota = tmp_path / "sorgente_senza_file"
    radice_vuota.mkdir()
    monkeypatch.setattr(ponte, "_radice_progetto", lambda: str(radice_vuota))
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/opportunita")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["ok"] is True, dato
    assert dato["opportunita"] == voci
    assert dato["conteggio"] == len(voci)
