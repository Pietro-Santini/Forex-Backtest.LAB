"""GET /live/analisi-ict: analisi ICT multi-timeframe del loop Python, in sola lettura.

Il banco misura il COMPORTAMENTO della rotta (stesso schema di test_live_opportunita.py per
/live/opportunita, che questa rotta rispecchia): shape preciso, dato passato intero, nessuna
scrittura, nessuna rotta che scriva, file mancante o invalido -> ok=false senza inventare nulla.

Il percorso di prova e' sempre temporaneo (FBL_ANALISI_ICT_LIVE): ne' il file vero del loop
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
    if "MetaTrader5" not in sys.modules:
        sys.modules["MetaTrader5"] = types.SimpleNamespace(
            initialize=lambda *a, **k: False, shutdown=lambda: None,
            terminal_info=lambda: None, account_info=lambda: None,
            last_error=lambda: (0, ""))
    if "pywinauto" not in sys.modules:
        sys.modules["pywinauto"] = types.ModuleType("pywinauto")
    monkeypatch.setenv("FBL_DATI", str(tmp_path / "dati"))
    (tmp_path / "dati").mkdir(exist_ok=True)
    import accesso_condiviso
    monkeypatch.setattr(accesso_condiviso, "motivo_rifiuto", lambda request: None)
    monkeypatch.setenv("FBL_ANALISI_ICT_LIVE", str(tmp_path / "ANALISI_ICT_LIVE.json"))
    import bridge
    return importlib.reload(bridge)


def _analisi():
    """Forma del file vero scritto da analista_ict.py::un_ciclo_loop()."""
    return {
        "schema": "analista-ict-live-1",
        "generato_utc": "2026-12-01T23:00:00Z",
        "asset": {
            "XAUUSD": {
                "asset": "XAUUSD", "adesso_ts": 1764633600,
                "oggetti_per_tf": {"M1": 1},
                "oggetti": {"M1": [{
                    "nome": "fvg", "timeframe": "M1", "barra_utc": "2026-12-01T22:59:00Z",
                    "prezzo_a": 2050.1, "prezzo_b": 2050.4,
                    "motivo": "FVG long: gap 2050.10 - 2050.40 = 0.30 pip",
                    "confidenza": "alta", "fonte_post": "Studio 1 post 2 slide 4-6",
                    "direzione": 1,
                }]},
                "confluenze": [],
            },
        },
        "errori": {},
    }


def _scrivi(percorso, contenuto):
    percorso.write_text(json.dumps(contenuto, ensure_ascii=False), encoding="utf-8")


def _casa_finta(monkeypatch, tmp_path):
    casa = tmp_path / "casa_finta"
    casa.mkdir(exist_ok=True)
    monkeypatch.setattr(pathlib.Path, "home", classmethod(lambda cls: casa))
    return casa


def test_get_risponde_200_con_shape_e_dato_intero(ponte, tmp_path):
    analisi = _analisi()
    _scrivi(tmp_path / "ANALISI_ICT_LIVE.json", analisi)
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/analisi-ict")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert set(dato) == {"ok", "fonte", "generato_utc", "asset", "errori"}
    assert dato["ok"] is True
    assert dato["fonte"] == "ANALISI_ICT_LIVE.json"
    assert dato["generato_utc"] == analisi["generato_utc"]
    assert dato["asset"] == analisi["asset"], "l'analisi va passata intera, non riassunta"
    assert dato["errori"] == {}


def test_header_no_store_ed_assenza_di_scritture(ponte, tmp_path):
    percorso = tmp_path / "ANALISI_ICT_LIVE.json"
    _scrivi(percorso, _analisi())
    prima = percorso.read_bytes()
    mtime_prima = percorso.stat().st_mtime_ns
    scritture = []
    apripvero = builtins.open

    def apri_spia(file, mode="r", *args, **kwargs):
        if any(c in mode for c in "wax+"):
            scritture.append((str(file), mode))
        return apripvero(file, mode, *args, **kwargs)

    builtins.open = apri_spia
    try:
        from fastapi.testclient import TestClient
        client = TestClient(ponte.app)
        r = client.get("/live/analisi-ict")
        post = client.post("/live/analisi-ict")
    finally:
        builtins.open = apripvero

    assert r.status_code == 200, r.text
    assert "no-store" in r.headers.get("cache-control", ""), (
        "il browser non deve poter servire un'analisi vecchia: " + str(r.headers))
    assert scritture == [], "la rotta non deve aprire nulla in scrittura: " + str(scritture)
    assert percorso.read_bytes() == prima, "il file del loop non va modificato"
    assert percorso.stat().st_mtime_ns == mtime_prima, "il file del loop non va riscritto"
    assert post.status_code == 405, "non deve esistere una strada per scrivere sulla rotta"


def test_file_mancante_da_ok_false_senza_inventare_asset(ponte):
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/analisi-ict")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["ok"] is False
    assert dato["asset"] == {}
    assert isinstance(dato["errore"], str) and dato["errore"]
    assert "fonte" not in dato and "generato_utc" not in dato


def test_file_invalido_non_inventa_dati(ponte, tmp_path):
    (tmp_path / "ANALISI_ICT_LIVE.json").write_text("{non e' json", encoding="utf-8")
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/analisi-ict")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["ok"] is False
    assert dato["asset"] == {}
    assert "non valido" in dato["errore"], dato


def test_riassunto_con_file_per_asset_viene_ricomposto_intero(ponte, tmp_path):
    """MISURATO (2 dicembre 2026): analista_ict.py non scrive piu' un ANALISI_ICT_LIVE.json da
    40 MB - scompone in un file per asset (risultati/analisi_ict/<ASSET>.json) e lascia un
    riassunto leggero (solo contatori + percorso). La rotta deve ricostruire per l'app lo
    stesso dizionario COMPLETO per asset di sempre, rileggendo il file figlio."""
    analisi_vera = _analisi()["asset"]["XAUUSD"]
    cartella_figli = tmp_path / "analisi_ict"
    cartella_figli.mkdir()
    _scrivi(cartella_figli / "XAUUSD.json", analisi_vera)
    riassunto = {
        "schema": "analista-ict-riassunto-1",
        "generato_utc": "2026-12-01T23:00:00Z",
        "asset": {"XAUUSD": {"asset": "XAUUSD", "file": "analisi_ict/XAUUSD.json",
                              "oggetti_totali": 1, "confluenze_totali": 0,
                              "generato_utc": "2026-12-01T23:00:00Z"}},
        "errori": {},
    }
    _scrivi(tmp_path / "ANALISI_ICT_LIVE.json", riassunto)
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/analisi-ict")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["ok"] is True
    assert dato["asset"]["XAUUSD"] == analisi_vera, (
        "deve tornare l'analisi vera (oggetti/confluenze), non il riassunto: " + str(dato["asset"]))


def test_riassunto_con_file_figlio_mancante_omette_l_asset_senza_inventare(ponte, tmp_path):
    """Un file figlio mancante o rotto non deve far fallire tutta la rotta: quell'asset resta
    fuori da "asset" (dato non disponibile per lui), gli altri restano intatti."""
    riassunto = {
        "schema": "analista-ict-riassunto-1",
        "generato_utc": "2026-12-01T23:00:00Z",
        "asset": {"XAUUSD": {"asset": "XAUUSD", "file": "analisi_ict/XAUUSD.json",
                              "oggetti_totali": 1, "confluenze_totali": 0}},
        "errori": {},
    }
    _scrivi(tmp_path / "ANALISI_ICT_LIVE.json", riassunto)   # nessun file figlio creato
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/analisi-ict")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["ok"] is True
    assert dato["asset"] == {}, "senza il file figlio non si inventa l'analisi: " + str(dato["asset"])


def test_fallback_dalla_home_senza_variabile_ambiente(ponte, monkeypatch, tmp_path):
    """Senza FBL_ANALISI_ICT_LIVE, come il ponte installato, il file va trovato nel checkout
    del proprietario sotto la home (home finta, nessun file reale letto o scritto)."""
    monkeypatch.delenv("FBL_ANALISI_ICT_LIVE", raising=False)
    casa = _casa_finta(monkeypatch, tmp_path)
    destinazione = (casa / "Documents" / "GitHub" / "Forex-Backtest.LAB"
                    / "laboratorio" / "ricerca_strategie" / "risultati" / "ANALISI_ICT_LIVE.json")
    destinazione.parent.mkdir(parents=True)
    analisi = _analisi()
    _scrivi(destinazione, analisi)
    radice_vuota = tmp_path / "sorgente_senza_file"
    radice_vuota.mkdir()
    monkeypatch.setattr(ponte, "_radice_progetto", lambda: str(radice_vuota))
    from fastapi.testclient import TestClient

    r = TestClient(ponte.app).get("/live/analisi-ict")

    assert r.status_code == 200, r.text
    dato = r.json()
    assert dato["ok"] is True, dato
    assert dato["asset"] == analisi["asset"]
