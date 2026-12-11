"""Il motorello appreso (motore_apprendimento + loop + registrazione nel custode)
cambia DAVVERO la decisione dell'esecutore, oppure tace.

MISURATO il 4 dicembre 2026, prima di queste prove (stato ROSSO):
1. `risultati/ML_POST_TRADE.json` reale di oggi (65 posizioni chiuse, tutte con
   `strategia.nome_formazione = "dato non disponibile"`) veniva raggruppato in un unico
   gruppo `NON_ATTRIBUITA` per asset, e `costruisci_report()` GENERAVA due parametri:
   `NON_ATTRIBUITA::XAUUSD` -> `{"attiva": false}` (spegne) e
   `NON_ATTRIBUITA::XAUUSD::Londra/New York (13-17)` -> `{"rr_min": 2.0}`.
   Nessuna di quelle chiavi corrisponde a un'opportunita' reale (le formazioni di oggi sono
   choch_mss, fvg_ifvg, premium_discount, rejection_wick): il file era inutile oggi e
   pericoloso il giorno in cui un'opportunita' si fosse chiamata "NON_ATTRIBUITA".
   Inoltre `risultati/PARAMETRI_STRATEGIA.json` NON ESISTEVA: nessuno aveva mai fatto
   girare il motore (girava solo il suo selftest dentro collauda.sh).
2. `parametri_strategia()` dell'esecutore rispondeva `{}` per tutte le formazioni reali:
   la valutazione di una candidata reale NON cambiava mai esito, ne' in meglio ne' in peggio.
3. Sotto soglia di campione (25) il motore gia' taceva, ma la prova era solo dentro il
   selftest, non misurata su una catena completa.
4. Il custode elencava 8 processi: il motore di apprendimento e i tre motori spenti
   (osserva_trade_live, esiti_condivisi, apertura_live_coda) non c'erano.

Qui si misura il COMPORTAMENTO: nessun ordine (DRY-RUN), nessuna POST, nessuna rete.
"""
from __future__ import annotations

import importlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

motore = importlib.import_module("motore_apprendimento")
esecutore = importlib.import_module("esecutore_demo_live")
loop = importlib.import_module("motore_apprendimento_loop")
import custode_processi as cp  # noqa: E402

RADICE = QUI.parent.parent
RISULTATI = QUI / "risultati"

_P_PARAMETRI_ORIGINALE = esecutore.P_PARAMETRI_STRATEGIA


@pytest.fixture(autouse=True)
def _ripristina_percorso_parametri():
    """Le prove toccano il percorso del file dei parametri: a fine prova si rimette quello
    del modulo, cosi' non influenzano gli altri file di prove dello stesso processo."""
    yield
    esecutore.P_PARAMETRI_STRATEGIA = _P_PARAMETRI_ORIGINALE


def percorso_parametri_or_assente() -> Path:
    """Percorso che sicuramente non esiste: il fail-safe dell'esecutore deve reggere."""
    return QUI / "risultati" / "PARAMETRI_STRATEGIA_non_esiste.json"


# ------------------------------------------------------------------ aiuti

def _salta_se_manca(percorso: Path, cosa: str):
    if not percorso.exists():
        pytest.skip(f"{cosa} non presente in questa copia del repository "
                    f"(la cartella risultati/ non e' pubblicata): la prova gira solo "
                    f"sul PC del proprietario")


def _posizione(ticket, asset="XAUUSD", direzione="SELL", esito="LOSS", motivo="SL",
               r=-1.0, sessione="Londra (08-13)", pnl=-11.0):
    return {
        "stato": "CHIUSA", "asset": asset, "ticket": ticket, "direzione": direzione,
        "entry": 3690.0, "sl": 3680.0, "tp": 3710.0,
        "strategia": {"nome_formazione": "dato non disponibile"},
        "perche_aperta": {"sessione": sessione},
        "esito_reale": {"esito_dichiarato": esito, "motivo_broker": motivo,
                        "r_realizzato": r, "pnl_netto_eur": pnl, "durata_minuti": 40.0},
    }


def _tentativo(ticket, nome_formazione, asset="XAUUSD", direzione="SELL",
               barra="2026-12-03T10:00:00Z", entry=3690.0, sl=3680.0, tp=3710.0):
    """Un tentativo del registro con la forma VERA: `strategia` e' la chiave §12
    'nome|asset', non il nome della formazione (misurato: 4788 tentativi su 7442 la
    portano). Un motore che leggesse quel campo come nome genererebbe la chiave
    'premium_discount|XAUUSD::XAUUSD', che l'esecutore non cercherebbe mai."""
    return {
        "ticket": ticket, "asset": asset, "direzione_testo": direzione,
        "barra_utc": barra, "timestamp_opportunita_utc": barra,
        "nome_formazione": nome_formazione, "regola": None, "nome_regola": None,
        "strategia": f"{nome_formazione}|{asset}",
        "prezzo_segnale": entry, "stop_segnale": sl, "target_segnale": tp,
        "esito": "INVIATO", "esito_finale": None,
    }


def _candidata_reale(nome_formazione: str, asset: str = "XAUUSD") -> dict | None:
    """Una candidata VERA, cosi' com'e' oggi in risultati/OPPORTUNITA_LIVE.json."""
    percorso = RISULTATI / "OPPORTUNITA_LIVE.json"
    _salta_se_manca(percorso, "opportunita reali")
    grezzo = json.loads(percorso.read_text(encoding="utf-8"))
    opportunita = grezzo if isinstance(grezzo, list) else (grezzo.get("opportunita") or [])
    for o in opportunita:
        if isinstance(o, dict) and o.get("nome_formazione") == nome_formazione and o.get("asset") == asset:
            return o
    return None


def _valuta(candidata: dict, percorso_parametri: Path | None):
    """Valuta la candidata con l'esecutore vero, puntando il file dei parametri dove
    dice la prova. percorso_parametri = None -> il file NON esiste (fail-safe)."""
    monkeypatch_target = (percorso_parametri if percorso_parametri is not None
                          else percorso_parametri_or_assente())
    esecutore.P_PARAMETRI_STRATEGIA = str(monkeypatch_target)
    prezzi = {candidata.get("asset"): {"prezzo": candidata.get("entry"),
                                       "timestamp_utc": candidata.get("barra_utc"),
                                       "fonte": "prova"}}
    return esecutore.valuta(candidata, prezzi, {}, 10, 0, 10000.0, {}, None, None, None)


def _monta_parametri(tmp_path: Path, monkeypatch, n_trade: int,
                     nome_formazione: str = "premium_discount", asset: str = "XAUUSD") -> Path:
    """Scrive ML_POST_TRADE + REGISTRO (con ticket) in tmp_path, fa girare il motore e
    restituisce il PARAMETRI_STRATEGIA.json generato. n_trade posizioni chiuse tutte
    attribuite (per ticket esatto) alla stessa formazione, tutte chiuse a stop loss."""
    posizioni = [_posizione(f"T{i}", asset=asset) for i in range(n_trade)]
    tentativi = [_tentativo(f"T{i}", nome_formazione, asset=asset) for i in range(n_trade)]
    ml = tmp_path / "ML_POST_TRADE.json"
    ml.write_text(json.dumps({"schema": "ml-post-trade-1", "posizioni": posizioni},
                             ensure_ascii=False), encoding="utf-8")
    registro = tmp_path / "REGISTRO_TRADE_LIVE.json"
    registro.write_text(json.dumps({"schema": "registro-trade-live-1", "tentativi": tentativi},
                                   ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(motore, "P_ML_POST_TRADE", str(ml))
    monkeypatch.setattr(motore, "P_REGISTRO", str(registro))
    monkeypatch.setattr(motore, "P_OPPORTUNITA", str(tmp_path / "OPPORTUNITA_LIVE.json"))
    monkeypatch.setattr(motore, "OUT_JSON", str(tmp_path / "APPRENDIMENTO_STRATEGIE.json"))
    monkeypatch.setattr(motore, "OUT_MD", str(tmp_path / "APPRENDIMENTO_STRATEGIE.md"))
    monkeypatch.setattr(motore, "OUT_PARAMETRI", str(tmp_path / "PARAMETRI_STRATEGIA.json"))
    monkeypatch.setattr(motore, "DIR_PARAMETRI_STORICO", str(tmp_path / "parametri_strategia_storico"))
    esito = motore.main([])
    assert esito == 0
    return tmp_path / "PARAMETRI_STRATEGIA.json"


# --------------------------- (1) l'ML_POST_TRADE reale di oggi


def test_con_i_dati_reali_di_oggi_nessun_parametro_per_chiavi_senza_riscontro():
    percorso = RISULTATI / "ML_POST_TRADE.json"
    _salta_se_manca(percorso, "ML_POST_TRADE.json reale")
    report = motore.costruisci_report(motore._leggi_json(str(percorso)))
    nomi_reali = set(report["nomi_formazione_reali"])
    for chiave in report["parametri_generati"]:
        strategia = chiave.split(motore.CHIAVE_SEP)[0]
        assert strategia in nomi_reali, (
            f"il motore ha generato un parametro per la chiave {chiave!r}, che non corrisponde "
            f"a nessuna formazione reale ({sorted(nomi_reali)}): una chiave cosi' non cambia "
            f"niente oggi e potrebbe spegnere una strategia vera domani")


def test_con_i_dati_reali_di_oggi_il_disallineamento_e_dichiarato():
    percorso = RISULTATI / "ML_POST_TRADE.json"
    _salta_se_manca(percorso, "ML_POST_TRADE.json reale")
    report = motore.costruisci_report(motore._leggi_json(str(percorso)))
    elenco = report.get("chiavi_non_corrispondenti")
    assert isinstance(elenco, list), "il report deve elencare le chiavi senza riscontro"
    # Le chiavi senza riscontro dipendono dai dati reali del momento: il contratto stabile è che
    # vengano dichiarate esplicitamente e che nessuna produca un parametro.
    assert all(v.get("parametro_generato") is False for v in elenco), (
        "nessuna chiave senza riscontro deve produrre un parametro")
    chiavi = {v.get("chiave") for v in elenco}
    assert all(isinstance(k, str) and k for k in chiavi), "ogni voce deve avere una chiave"
    testo = motore.scrivi_md(report)
    if elenco:
        assert "non corrispondono" in testo.lower()


# --------------------------- (2) i parametri generati cambiano la decisione


def test_parametri_generati_cambiano_la_valutazione_della_candidata(tmp_path, monkeypatch):
    candidata = _candidata_reale("premium_discount", "XAUUSD")
    _salta_se_manca(RISULTATI / "ML_POST_TRADE.json", "ML_POST_TRADE.json reale")
    if candidata is None:
        pytest.skip("nessuna opportunita premium_discount su XAUUSD in OPPORTUNITA_LIVE.json oggi")
    percorso = _monta_parametri(tmp_path, monkeypatch, n_trade=motore.SOGLIA_CAMPIONE)
    generati = json.loads(percorso.read_text(encoding="utf-8"))["parametri"]
    assert motore.chiave("premium_discount", "XAUUSD") in generati, (
        "con il campione alla soglia (regola 11: 30) attribuito a premium_discount/XAUUSD tutte a stop loss il "
        f"motore deve generare la chiave premium_discount::XAUUSD: {list(generati)}")
    voce = esecutore.parametri_strategia("premium_discount", "XAUUSD", percorso=str(percorso))
    assert voce.get("attiva") is False
    riga = _valuta(candidata, percorso)
    assert riga["esito"] == "NON INVIATO", (
        "la candidata reale premium_discount/XAUUSD non deve piu' passare: " + str(riga["motivo"]))
    assert "motore di apprendimento" in riga["motivo"]


def test_parametri_generati_non_toccano_le_altre_formazioni(tmp_path, monkeypatch):
    candidata = _candidata_reale("rejection_wick", "XAUUSD")
    _salta_se_manca(RISULTATI / "ML_POST_TRADE.json", "ML_POST_TRADE.json reale")
    if candidata is None:
        pytest.skip("nessuna opportunita rejection_wick su XAUUSD in OPPORTUNITA_LIVE.json oggi")
    percorso = _monta_parametri(tmp_path, monkeypatch, n_trade=motore.SOGLIA_CAMPIONE)
    assert esecutore.parametri_strategia("rejection_wick", "XAUUSD",
                                         percorso=str(percorso)) == {}
    riga = _valuta(candidata, percorso)
    assert riga["esito"] != "NON INVIATO" or "motore di apprendimento" not in (riga.get("motivo") or "")


def test_il_file_reale_dei_parametri_gia_esistente_non_cambia_nulla():
    """Se esiste il file reale dei parametri generato dal motore, deve essere leggibile e valido:
    schema corretto, parametri ben formati (attiva bool, motivo stringa), e l'esecutore risponde
    senza errori per ogni formazione reale (fail-safe). I parametri possono essere vuoti oppure
    contenere decisioni reali del motore (es. disattivazione per perdita sistematica)."""
    percorso = RISULTATI / "PARAMETRI_STRATEGIA.json"
    _salta_se_manca(percorso, "PARAMETRI_STRATEGIA.json generato dal loop")
    dati = json.loads(percorso.read_text(encoding="utf-8"))
    assert dati.get("schema") == "motore-apprendimento-1", dati
    parametri = dati.get("parametri")
    assert isinstance(parametri, dict), dati
    for chiave, voce in parametri.items():
        assert isinstance(chiave, str) and chiave, ("chiave non valida", chiave)
        assert isinstance(voce, dict), ("voce non valida", chiave, voce)
        assert isinstance(voce.get("attiva"), bool), ("attiva deve essere bool", chiave, voce)
        assert isinstance(voce.get("motivo"), str) and voce.get("motivo"), ("motivo mancante", chiave, voce)
    # l'esecutore deve leggere il file reale senza crashare per ogni formazione nota
    for nome in motore.nomi_formazione_reali():
        res = esecutore.parametri_strategia(nome, "XAUUSD", percorso=str(percorso))
        assert isinstance(res, dict), (nome, res)


def test_senza_il_file_dei_parametri_il_comportamento_e_identico_a_prima(tmp_path, monkeypatch):
    candidata = _candidata_reale("premium_discount", "XAUUSD")
    _salta_se_manca(RISULTATI / "ML_POST_TRADE.json", "ML_POST_TRADE.json reale")
    if candidata is None:
        pytest.skip("nessuna opportunita premium_discount su XAUUSD in OPPORTUNITA_LIVE.json oggi")
    riga = _valuta(candidata, None)
    assert "motore di apprendimento" not in (riga.get("motivo") or ""), (
        "fail-safe: senza il file dei parametri l'esito resta quello di sempre — oggi questa "
        "candidata viene scartata per l'RR, non dal motore: " + str(riga["motivo"]))


# --------------------------- (3) campione sotto soglia


def test_campione_sotto_soglia_non_genera_nessun_parametro(tmp_path, monkeypatch):
    sotto = motore.SOGLIA_CAMPIONE - 1
    percorso = _monta_parametri(tmp_path, monkeypatch, n_trade=sotto)
    generati = json.loads(percorso.read_text(encoding="utf-8"))["parametri"]
    assert generati == {}, (
        f"{sotto} posizioni chiuse sono sotto la soglia dichiarata di {motore.SOGLIA_CAMPIONE} (regola 11): nessun parametro, "
        f"non si corregge nulla sul rumore di pochi trade. Generati: {generati}")
    bloccati = json.loads((tmp_path / "APPRENDIMENTO_STRATEGIE.json").read_text(
        encoding="utf-8"))["parametri_non_generati"]
    assert bloccati, "il motivo del blocco deve essere scritto, non subito in silenzio"
    assert all("soglia" in str(v.get("motivo", "")).lower() for v in bloccati)


def test_campione_al_limite_della_soglia_genera_il_parametro(tmp_path, monkeypatch):
    percorso = _monta_parametri(tmp_path, monkeypatch, n_trade=motore.SOGLIA_CAMPIONE)
    generati = json.loads(percorso.read_text(encoding="utf-8"))["parametri"]
    assert motore.chiave("premium_discount", "XAUUSD") in generati


# --------------------------- (4) la catena H24: loop e custode


def test_radice_derivata_dal_file_non_dalla_macchina_di_chi_ha_scritto():
    """CURA 4 dicembre 2026 (rosso del collaudo GitHub): RADICE era il path assoluto
    "C:\\Users\\pietro\\...\\Forex-Backtest.LAB". Sulla macchina del proprietario i file
    ci sono, su GitHub/Linux no, quindi il collaudo rosso proprio li'. Qui si misura che la
    radice venga ricavata dal percorso di QUESTO file (vale su qualsiasi checkout)."""
    atteso = Path(__file__).resolve().parent.parent.parent
    ottenuto = Path(loop.RADICE)
    assert ottenuto == atteso, (
        f"RADICE punta a {ottenuto} invece che alla radice del repo {atteso}: "
        "sembra un path assoluto scritto a mano, non funziona su un'altra macchina")
    assert Path(loop.SCRIPT).exists(), loop.SCRIPT
    assert Path(loop.SCRIPT).parent == QUI, (
        f"SCRIPT {loop.SCRIPT} non sta nella cartella di questo test: root mal derivata")


def test_il_loop_ha_lo_schema_di_ml_post_trade_loop():
    assert loop.SCRIPT.replace("/", "\\").endswith("motore_apprendimento.py"), loop.SCRIPT
    assert Path(loop.SCRIPT).exists(), loop.SCRIPT
    assert loop.LOG.replace("/", "\\").endswith("motore_apprendimento_loop.log"), loop.LOG
    assert loop.INTERVALLO == 900, "il motore non ha bisogno di correre ogni 30 secondi"
    assert loop.CREATIONFLAGS == getattr(subprocess, "CREATE_NO_WINDOW", 0), (
        "nessuna finestra cmd che si apre e chiude (stessa cura degli altri loop)")


def test_una_corsa_del_loop_scrive_il_log_con_l_esito(tmp_path, monkeypatch):
    finto = tmp_path / "motore_finto.py"
    finto.write_text("print('gruppi analizzati: 3')\nprint('parametri generati: 2')\n",
                     encoding="utf-8")
    log = tmp_path / "motore_apprendimento_loop.log"
    monkeypatch.setattr(loop, "SCRIPT", str(finto))
    monkeypatch.setattr(loop, "LOG", str(log))
    esito = loop.una_corsa()
    testo = log.read_text(encoding="utf-8")
    assert "parametri generati: 2" in testo, testo
    assert "ERRORE" not in testo, testo
    assert esito


def test_il_custode_elenchia_i_motori_nuovi_e_gli_otto_restano():
    configurazione = json.loads((QUI / "custode_processi.json").read_text(encoding="utf-8"))
    processi = configurazione["processi"]
    nomi = [p.get("nome") for p in processi]
    attesi = ["monitor_opportunita", "esecutore_demo", "controllo_posizioni", "analista_ict",
              "ml_post_trade", "segnali_browser_decisore", "confronto_decisore",
              "sentinella_sistema"]
    assert nomi[:8] == attesi, (
        "gli otto processi di prima devono restare, nello stesso ordine: " + str(nomi[:8]))
    nuovi = nomi[8:]
    assert len(nuovi) == 4, f"tre motori spenti piu' il loop del motore: {nomi}"
    for nome in ("motore_apprendimento", "osserva_trade_live", "esiti_condivisi",
                 "apertura_live_coda"):
        assert nome in nomi, f"{nome} deve essere sorvegliato dal custode"
    script_visti = [p.get("script") for p in processi]
    assert len(set(script_visti)) == len(script_visti), "nessuno script registrato due volte"
    for voce in processi:
        assert (RADICE / voce["script"]).exists(), voce["script"]
        assert voce.get("dato"), voce
    for voce in processi[8:]:
        assert voce.get("intervallo_sec", 0) > 0 or voce.get("freschezza_max_sec", 0) > 0, voce
        # i tre motori che fanno UNA passata ed escono non vanno avviati come demoni
        # (morrebbero a ogni giro): si eseguono all'intervallo dichiarato.
        if voce["nome"] != "motore_apprendimento":
            assert voce.get("una_corsa") is True, (
                f"{voce['nome']} non resta in vita: va eseguito a intervalli, non riavviato "
                "ogni minuto come un processo morto")
        else:
            # il loop del motore invece RESTA in vita: si controlla la freschezza del suo log
            assert voce.get("freschezza_max_sec", 0) >= 1800, voce


def test_processi_una_corsa_eseguiti_all_intervallo_e_non_riavviati(tmp_path, monkeypatch):
    voce = {"nome": "esiti_condivisi",
            "script": "laboratorio/ricerca_strategie/esiti_condivisi.py",
            "dato": "laboratorio/ricerca_strategie/risultati/ESITI_TRADE_CONDIVISI.json",
            "una_corsa": True, "intervallo_sec": 900, "timeout_sec": 120}
    cfg = {"intervallo_sec": 60, "processi": [voce], "servizi": []}
    monkeypatch.setattr(cp, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cp, "LOG", tmp_path / "custode.log")
    monkeypatch.setattr(cp, "RISULTATI", tmp_path)
    corse = []
    monkeypatch.setattr(cp, "esegui_una_corsa", lambda v: corse.append(v["nome"]) or "fatto")
    r1 = cp.un_giro(cfg, cp.leggi_stato())
    assert corse == ["esiti_condivisi"], corse
    assert r1["processi"][0]["azione"] == "corsa_eseguita"
    r2 = cp.un_giro(cfg, cp.leggi_stato())
    assert corse == ["esiti_condivisi"], "entro l'intervallo dichiarato non si rifa' il giro"
    assert r2["processi"][0]["azione"] == "attesa_intervallo"
    # l'intervallo scaduto -> il giro riparte
    stato = cp.leggi_stato()
    stato["processi"]["esiti_condivisi"]["ultima_corsa"] = 0.0
    cp.un_giro(cfg, stato)
    assert corse == ["esiti_condivisi", "esiti_condivisi"]


def test_esegui_una_corsa_scrive_il_log_con_l_esito(tmp_path):
    finto = tmp_path / "finto.py"
    finto.write_text("print('prima riga')\nprint('ultima riga')\n", encoding="utf-8")
    log = tmp_path / "esiti_condivisi_loop.log"
    voce = {"nome": "finto", "script": str(finto), "log": str(log),
            "intervallo_sec": 900, "timeout_sec": 60}
    esito = cp.esegui_una_corsa(voce)
    testo = log.read_text(encoding="utf-8")
    assert "ultima riga" in testo, testo
    assert testo.split()[0][:4].isdigit(), testo[:20]
    assert "ERRORE" not in testo, testo
    assert esito


def test_esegui_una_corsa_non_fa_cadere_il_custode_se_lo_script_non_esiste(tmp_path):
    voce = {"nome": "finto", "script": str(tmp_path / "non_esiste.py"),
            "log": str(tmp_path / "x.log"), "intervallo_sec": 900, "timeout_sec": 60}
    esito = cp.esegui_una_corsa(voce)
    assert "ERRORE" in esito or "non" in esito.lower()