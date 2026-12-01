"""GET/POST /impostazioni-bot: la copia autorevole delle scelte del bot, via HTTP.

RICHIESTA DEL PROPRIETARIO (1 dicembre 2026): «test e verifiche in tempo reale». Le scelte del
bot automatico (master, indicatori, sessioni, rischio) devono sopravvivere al riavvio dell'app: la
copia che comanda è il file del ponte, letto e scritto attraverso QUESTE due rotte.

Il banco misura il comportamento delle rotte, non il testo del sorgente: giro completo POST → GET,
timestamp messo dal ponte quando manca, lettura che non scrive niente, accenti italiani che
sopravvivono, e un file che contiene solo ciò che deve contenere (nessuna credenziale). Il percorso
di prova è sempre temporaneo: né il file vero né la cartella dati dell'utente vengono toccati.
"""
import importlib
import json
import os
import sys
import types

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(RADICE, "installer_build", "build")
sys.path.insert(0, BUILD)


@pytest.fixture
def ponte(monkeypatch, tmp_path):
    """Ponte importato fresco e rotte aperte: il controllo di accesso va messo sotto la prova,
    come negli altri banchi che usano TestClient."""
    if "MetaTrader5" not in sys.modules:
        sys.modules["MetaTrader5"] = types.SimpleNamespace(
            initialize=lambda *a, **k: False, shutdown=lambda: None,
            terminal_info=lambda: None, account_info=lambda: None,
            last_error=lambda: (0, ""))
    import accesso_condiviso
    monkeypatch.setattr(accesso_condiviso, "motivo_rifiuto", lambda request: None)
    import bridge
    mod = importlib.reload(bridge)
    mod._IMPOSTAZIONI_BOT_FILE = str(tmp_path / "dati" / "impostazioni_bot.json")
    (tmp_path / "dati").mkdir(exist_ok=True)
    return mod


def _dati():
    """Una scelta completa del bot, nella forma in cui la manda l'app."""
    return {
        "master": True,
        "generale": {"rischioPct": 0.5, "tettoAsset": 3, "tettoGiornaliero": 5, "rrMinimo": 1.5,
                     "stopMinimo": 0, "scartoMax": 0.2, "chiudiPrimaSessione": False},
        "sessioni": {"sydney": "01:00-08:00", "tokyo": "02:00-09:00", "londra": "09:00-16:00",
                     "newyork": "14:30-00:00", "finestraMinuti": 15,
                     "notizieHighBlocca": True, "notizieHighMinuti": 30},
        "indicatori": {"motore_regole": {"enabled": True, "tf": "M15", "rischioPct": 0.8,
                                          "rrMinimo": 2.5, "stopMinimo": 12,
                                          "nomeStrategia": "BOS su liquidità"}},
        "analisi": {"refreshMs": 15000, "mostraConfronto": True},
        "ml": {"sceltaManuale": False, "ultimoTesto": "dato non disponibile"},
    }


def _cliente(ponte):
    from fastapi.testclient import TestClient
    return TestClient(ponte.app)


def test_get_senza_file_dice_che_non_c_e_niente(ponte):
    r = _cliente(ponte).get("/impostazioni-bot")
    assert r.status_code == 200, r.text
    assert r.json() == {"ok": True, "dati": None, "salvato_at": None}


def test_il_giro_completo_post_e_get(ponte, tmp_path):
    cli = _cliente(ponte)
    dati = _dati()
    r = cli.post("/impostazioni-bot", json={"dati": dati, "salvato_at": "2026-12-01T09:30:00Z"})
    assert r.status_code == 200, r.text
    assert r.json()["ok"] is True

    letto = cli.get("/impostazioni-bot").json()
    assert letto["ok"] is True
    assert letto["dati"] == dati, "le scelte devono tornare intatte, campo per campo"
    assert letto["salvato_at"] == "2026-12-01T09:30:00Z"


def test_salvato_at_assente_viene_messo_dal_ponte(ponte):
    cli = _cliente(ponte)
    cli.post("/impostazioni-bot", json={"dati": {"master": True}})
    letto = cli.get("/impostazioni-bot").json()
    assert letto["salvato_at"], "senza timbro non si può sapere quale copia è più recente"
    # Un timestamp vero, non una stringa qualunque: la pagina ci confronta le date.
    import datetime
    try:
        datetime.datetime.fromisoformat(letto["salvato_at"].replace("Z", "+00:00"))
    except ValueError:
        pytest.fail("il timbro del ponte non è una data leggibile: " + str(letto["salvato_at"]))


def test_la_lettura_non_scrive_niente(ponte, tmp_path):
    cli = _cliente(ponte)
    cli.post("/impostazioni-bot", json={"dati": _dati(), "salvato_at": "2026-12-01T09:30:00Z"})
    percorso = tmp_path / "dati" / "impostazioni_bot.json"
    prima = percorso.read_bytes()
    cli.get("/impostazioni-bot")
    cli.get("/impostazioni-bot")
    assert percorso.read_bytes() == prima, "una lettura non deve riscrivere il file"


def test_gli_accenti_italiani_sopravvivono_al_giro(ponte):
    cli = _cliente(ponte)
    dati = {"indicatori": {"motore_regole": {"nomeStrategia": "BOS su liquidità — sessione NY"}}}
    cli.post("/impostazioni-bot", json={"dati": dati, "salvato_at": "2026-12-01T09:30:00Z"})
    letto = cli.get("/impostazioni-bot").json()
    assert letto["dati"]["indicatori"]["motore_regole"]["nomeStrategia"] == \
        "BOS su liquidità — sessione NY", "il nome della strategia non deve tornare storto"


def test_nel_file_c_e_solo_cio_che_deve_contenere(ponte, tmp_path):
    cli = _cliente(ponte)
    cli.post("/impostazioni-bot", json={"dati": _dati(), "salvato_at": "2026-12-01T09:30:00Z"})
    corpo = json.loads((tmp_path / "dati" / "impostazioni_bot.json").read_text(encoding="utf-8"))
    assert set(corpo) == {"dati", "salvato_at"}, \
        "nel file non devono finire altre chiavi: " + str(sorted(corpo))
    # La copia è delle scelte del bot: nessuna credenziale, in nessuna forma.
    testo = json.dumps(corpo).lower()
    for parola in ("password", "api_key", "apikey", "token", "secret"):
        assert parola not in testo, "nel file delle impostazioni è comparso un campo proibito: " + parola


def test_post_con_dati_vuoti_non_cade(ponte):
    r = _cliente(ponte).post("/impostazioni-bot", json={"dati": {}})
    assert r.status_code == 200, r.text
    assert _cliente(ponte).get("/impostazioni-bot").json()["dati"] == {}


def test_due_finestre_la_seconda_legge_cosa_ha_scritto_la_prima(ponte):
    """Due finestre aperte, una salva e l'altra rilegge: la copia del ponte è una sola."""
    cli = _cliente(ponte)
    cli.post("/impostazioni-bot", json={"dati": _dati(), "salvato_at": "2026-12-01T10:00:00Z"})
    # La seconda finestra salva una scelta diversa, più tardi: è lei che comanda.
    dopo = _dati()
    dopo["generale"]["rischioPct"] = 0.25
    dopo["master"] = False
    cli.post("/impostazioni-bot", json={"dati": dopo, "salvato_at": "2026-12-01T11:00:00Z"})
    letto = cli.get("/impostazioni-bot").json()
    assert letto["dati"]["generale"]["rischioPct"] == 0.25
    assert letto["dati"]["master"] is False
    assert letto["salvato_at"] == "2026-12-01T11:00:00Z", "il timbro è quello dell'ultima scrittura"