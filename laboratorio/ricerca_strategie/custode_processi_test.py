"""Il CUSTODE non lascia morire i processi che servono (richiesta del proprietario, 1/12/2026).

MISURATO prima della cura: il monitor delle opportunita' era morto da un giorno (PermissionError
su os.replace) e il ponte era morto per `NameError: math` — in tutti e due i casi l'app restava
rotta o con dati fermi, e nessuno lo diceva.

Qui si misura il COMPORTAMENTO del custode con processi e servizi finti: nessun processo viene
avviato davvero, nessun HTTP esce davvero, nessun ordine.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import custode_processi as cp  # noqa: E402


def _config(tmp_path, monkeypatch, extra=None):
    cfg = {
        "intervallo_sec": 60,
        "processi": [
            {"nome": "monitor", "script": "laboratorio/ricerca_strategie/monitor_live_opportunita.py",
             "dato": "laboratorio/ricerca_strategie/risultati/OPPORTUNITA_LIVE.json",
             "freschezza_max_sec": 180},
        ],
        "servizi": [{"nome": "ponte", "url": "http://127.0.0.1:8000/health", "riavvio_app": True}],
        "autorizza_riavvio_app": False,
    }
    if extra:
        cfg.update(extra)
    monkeypatch.setattr(cp, "STATO", tmp_path / "stato.json")
    monkeypatch.setattr(cp, "LOG", tmp_path / "custode.log")
    monkeypatch.setattr(cp, "RISULTATI", tmp_path)
    return cfg


def test_processo_morto_viene_riavviato(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: False)
    monkeypatch.setattr(cp, "script_in_esecuzione", lambda script: None)
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script) or 4321)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    stato = cp.leggi_stato()
    r = cp.un_giro(cfg, stato)
    assert len(avviati) == 1, "il processo morto deve essere riavviato: " + str(avviati)
    assert r["processi"][0]["azione"] == "avviato"
    assert stato["processi"]["monitor"]["pid"] == 4321
    assert any(x["nome"] == "monitor" for x in stato["riavvii"])


def test_dato_stantio_fa_riavviare_il_processo(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)     # il processo è vivo...
    monkeypatch.setattr(cp, "script_in_esecuzione", lambda script: None)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: False)  # ...ma il dato è fermo
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script) or 5555)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert len(avviati) == 1, "dato non fresco = processo riavviato: " + str(avviati)
    assert r["processi"][0]["azione"] == "riavviato_dato_stantio"


def test_processo_vivo_e_dato_fresco_non_viene_toccato(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script))
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert avviati == [], "nessun riavvio se tutto va bene: " + str(avviati)
    assert r["processi"][0]["azione"] == "nessuna"


def test_processo_avviato_da_altri_viene_adottato_non_duplicato(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: False)
    monkeypatch.setattr(cp, "script_in_esecuzione", lambda script: 777)
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script))
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert avviati == [], "un processo gia' vivo non si duplica: " + str(avviati)
    assert r["processi"][0]["azione"] == "adottato"


def test_servizio_rotto_senza_autorizzazione_non_riavvia_l_app(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "Connection refused"))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert r["servizi"][0]["ok"] is False
    assert r["riavvii"][0]["autorizzato"] is False, "senza il si' del proprietario l'app non si tocca"
    assert "autorizzazione" in r["riavvii"][0]["nota"]
    assert (tmp_path / "custode.log").exists()


def test_servizio_rotto_con_autorizzazione_viene_registrato_il_riavvio(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch, {"autorizza_riavvio_app": True})
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "timeout"))
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert r["riavvii"][0]["autorizzato"] is True


def test_stato_rotto_torna_quello_pulito(tmp_path, monkeypatch):
    monkeypatch.setattr(cp, "STATO", tmp_path / "non_esiste.json")
    assert cp.leggi_stato()["schema"] == cp.SCHEMA
    monkeypatch.setattr(cp, "STATO", tmp_path / "sporcizia.json")
    cp.STATO.write_text("{ non json", encoding="utf-8")
    assert cp.leggi_stato()["schema"] == cp.SCHEMA


def test_configurazione_assente_torna_il_default(tmp_path, monkeypatch):
    monkeypatch.setattr(cp, "CONFIG", tmp_path / "non_esiste.json")
    cfg = cp.carica_config()
    assert "processi" in cfg and "servizi" in cfg
    assert cfg["autorizza_riavvio_app"] is False, "il riavvio dell'app non è mai acceso per default"


def test_esecutore_demo_ha_soglia_di_freschezza_sul_proprio_log(tmp_path, monkeypatch):
    """Richiesta del proprietario (1/12/2026): solo l'esecutore ordini si riavvia da solo se si
    blocca (vivo ma fermo), non il ponte o l'applicazione. Il default deve avere una soglia reale
    sul suo log, non piu' 'dato: None' (che non veniva mai considerato stantio)."""
    cfg = cp.DEFAULT_CONFIG
    voce = next(p for p in cfg["processi"] if p["nome"] == "esecutore_demo")
    assert voce["dato"] == "laboratorio/ricerca_strategie/risultati/esecutore_demo_loop.log"
    assert voce["freschezza_max_sec"] > 0
    assert cfg["autorizza_riavvio_app"] is False, "il ponte/app restano fuori da questa cura"


def test_esecutore_bloccato_ma_vivo_viene_riavviato_senza_toccare_il_ponte(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    cfg["processi"] = [
        {"nome": "esecutore_demo", "script": "laboratorio/ricerca_strategie/esecutore_demo_loop.py",
         "dato": "laboratorio/ricerca_strategie/risultati/esecutore_demo_loop.log",
         "freschezza_max_sec": 600},
    ]
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)          # processo vivo...
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: False)  # ...ma log fermo
    avviati = []
    monkeypatch.setattr(cp, "avvia", lambda script: avviati.append(script) or 9999)
    ponte_chiamato = []
    monkeypatch.setattr(cp, "servizio_risponde",
                         lambda url, timeout=8: (ponte_chiamato.append(url), (True, ""))[1])
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert avviati == ["laboratorio/ricerca_strategie/esecutore_demo_loop.py"]
    assert r["processi"][0]["azione"] == "riavviato_dato_stantio"
    assert r["riavvii"] == [], "nessun riavvio di servizi (ponte/app): solo l'esecutore"


def test_nessun_ordine_e_nessun_post_nel_custode(tmp_path, monkeypatch):
    """Il custode non ha alcuna funzione di trading: non puo' scrivere sul conto."""
    vietati = [n for n in dir(cp) if any(
        parola in n.lower() for parola in ("order", "ordine", "trade", "buy", "sell", "close"))]
    assert vietati == [], "il custode non deve avere funzioni di trading: " + str(vietati)


def test_giro_con_eccezione_non_interrompe_il_custode(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)

    def esplodi(percorso, max_sec):
        raise RuntimeError("dato illeggibile")

    monkeypatch.setattr(cp, "dato_fresco", esplodi)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    # un_giro lascia propagare: a catturare è il ciclo del main(), che resta vivo.
    with pytest.raises(RuntimeError):
        cp.un_giro(cfg, cp.leggi_stato())


# MISURATO (1 dicembre 2026, sera): il ramo "autorizzato" esisteva solo come log, nessun codice
# rilanciava davvero l'eseguibile. Queste prove misurano la nuova riavvia_app_exe() e il suo
# collegamento in un_giro(), con `autorizza_riavvio_app` acceso ESPLICITAMENTE (resta false di
# default: la richiesta di riavvio automatico e' una scelta del proprietario, non una conseguenza
# automatica di aver scritto questo codice).

def test_servizio_rotto_con_autorizzazione_chiama_davvero_il_riavvio(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch, {"autorizza_riavvio_app": True,
                                          "riavvio_app_dopo_fallimenti_morto": 1})
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "timeout"))
    monkeypatch.setattr(cp, "porta_in_ascolto", lambda url, timeout=2.0: False)
    chiamate = []
    monkeypatch.setattr(cp, "riavvia_app_exe", lambda nome_exe="ForexBacktestLAB.exe": (
        chiamate.append(nome_exe), (True, "rilanciato finto"))[1])
    r = cp.un_giro(cfg, cp.leggi_stato())
    assert chiamate == ["ForexBacktestLAB.exe"], "il riavvio autorizzato deve chiamare riavvia_app_exe"
    assert r["riavvii"][0]["riuscito"] is True
    assert r["riavvii"][0]["esito"] == "rilanciato finto"


def test_senza_autorizzazione_il_riavvio_non_viene_mai_chiamato(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)  # autorizza_riavvio_app resta False
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "timeout"))
    chiamate = []
    monkeypatch.setattr(cp, "riavvia_app_exe", lambda nome_exe="ForexBacktestLAB.exe": chiamate.append(nome_exe))
    cp.un_giro(cfg, cp.leggi_stato())
    assert chiamate == [], "senza autorizzazione esplicita riavvia_app_exe non va MAI chiamata"


def test_riavvio_ripetuto_rispetta_il_cooldown(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch, {"autorizza_riavvio_app": True, "riavvio_app_cooldown_sec": 300,
                                          "riavvio_app_dopo_fallimenti_morto": 1})
    monkeypatch.setattr(cp, "porta_in_ascolto", lambda url, timeout=2.0: False)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "timeout"))
    chiamate = []
    monkeypatch.setattr(cp, "riavvia_app_exe", lambda nome_exe="ForexBacktestLAB.exe": (
        chiamate.append(nome_exe), (True, "ok"))[1])
    stato = cp.leggi_stato()
    cp.un_giro(cfg, stato)
    cp.un_giro(cfg, stato)  # stesso stato: il secondo giro è entro il cooldown
    assert chiamate == ["ForexBacktestLAB.exe"], "due tentativi ravvicinati devono restare uno solo"


# OCCUPATO NON VUOL DIRE MORTO (3 dicembre 2026, MISURATO): il primo mt5.initialize() di un
# processo dura 33-97 s e congela il ponte (GIL tenuto dalla libreria MetaTrader5). Il custode lo
# riavviava al primo controllo fallito: ogni ponte nuovo veniva ucciso prima di finire il suo
# collegamento, all'infinito.
def _prepara_rotto(tmp_path, monkeypatch, porta_aperta):
    cfg = _config(tmp_path, monkeypatch, {"autorizza_riavvio_app": True, "riavvio_app_cooldown_sec": 0})
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "timeout"))
    monkeypatch.setattr(cp, "porta_in_ascolto", lambda url, timeout=2.0: porta_aperta)
    chiamate = []
    monkeypatch.setattr(cp, "riavvia_app_exe", lambda nome_exe="ForexBacktestLAB.exe": (
        chiamate.append(nome_exe), (True, "ok"))[1])
    return cfg, chiamate


def test_ponte_vivo_ma_occupato_non_si_riavvia_prima_di_sei_minuti(tmp_path, monkeypatch):
    cfg, chiamate = _prepara_rotto(tmp_path, monkeypatch, porta_aperta=True)
    stato = cp.leggi_stato()
    for _ in range(cp.FALLIMENTI_PRIMA_DI_RIAVVIO_OCCUPATO - 1):
        cp.un_giro(cfg, stato)
    assert chiamate == [], "un ponte vivo che si sta collegando a MT5 non va ucciso"
    cp.un_giro(cfg, stato)
    assert chiamate == ["ForexBacktestLAB.exe"], "dopo sei minuti di silenzio si interviene"
    cp.un_giro(cfg, stato)
    assert chiamate == ["ForexBacktestLAB.exe"], "il ponte rilanciato riparte con la pazienza intera"


def test_ponte_morto_si_riavvia_al_secondo_controllo(tmp_path, monkeypatch):
    cfg, chiamate = _prepara_rotto(tmp_path, monkeypatch, porta_aperta=False)
    stato = cp.leggi_stato()
    cp.un_giro(cfg, stato)
    assert chiamate == []
    cp.un_giro(cfg, stato)
    assert chiamate == ["ForexBacktestLAB.exe"]


def test_trova_eseguibile_app_cerca_nei_percorsi_del_setup(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    monkeypatch.delenv("ProgramFiles", raising=False)
    monkeypatch.delenv("ProgramFiles(x86)", raising=False)
    cartella = tmp_path / "local" / "Programs" / "Forex Backtest LAB"
    cartella.mkdir(parents=True)
    esempio = cartella / "ForexBacktestLAB.exe"
    esempio.write_text("finto")
    assert cp.trova_eseguibile_app("ForexBacktestLAB.exe") == esempio


def test_eseguibile_assente_non_rompe_il_giro(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "vuota"))
    monkeypatch.delenv("ProgramFiles", raising=False)
    monkeypatch.delenv("ProgramFiles(x86)", raising=False)
    ok, messaggio = cp.riavvia_app_exe("ForexBacktestLAB.exe")
    assert ok is False
    assert "non trovato" in messaggio


# LA SENTINELLA (1 dicembre 2026, sera): «si interrompe senza motivo, voglio trovare il
# colpevole». Queste prove misurano che la fotografia dei processi/porte si scatta UNA VOLTA
# SOLA, proprio al momento in cui un servizio passa da ok a rotto — non a ogni giro successivo
# (il proprietario avrebbe un log enorme e inutile) e non quando il servizio era gia' rotto dal
# giro precedente (le prove vere sono nell'istante della caduta, non venti minuti dopo).

def test_prima_caduta_di_un_servizio_cattura_le_prove(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "Connection refused"))
    catture = []
    monkeypatch.setattr(cp, "cattura_prove_arresto",
                        lambda nome, url, errore, porta=None: catture.append((nome, porta)))
    stato = cp.leggi_stato()  # nessun "servi" precedente: il servizio "era_ok" per default
    cp.un_giro(cfg, stato)
    assert catture == [("ponte", 8000)], "la prima caduta deve catturare subito le prove"


def test_servizio_gia_rotto_non_cattura_di_nuovo(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "Connection refused"))
    catture = []
    monkeypatch.setattr(cp, "cattura_prove_arresto",
                        lambda nome, url, errore, porta=None: catture.append(nome))
    stato = cp.leggi_stato()
    cp.un_giro(cfg, stato)   # prima caduta: cattura
    cp.un_giro(cfg, stato)   # stesso stato, ancora rotto: NON ricattura
    assert catture == ["ponte"], "una cattura sola per caduta, non una ad ogni giro mentre resta rotto"


def test_servizio_che_torna_su_e_ricade_cattura_di_nuovo(tmp_path, monkeypatch):
    cfg = _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "avvia", lambda script: 1)
    catture = []
    monkeypatch.setattr(cp, "cattura_prove_arresto",
                        lambda nome, url, errore, porta=None: catture.append(nome))
    stato = cp.leggi_stato()
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "rotto"))
    cp.un_giro(cfg, stato)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    cp.un_giro(cfg, stato)  # torna su
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (False, "rotto di nuovo"))
    cp.un_giro(cfg, stato)  # ricade: e' una caduta NUOVA
    assert catture == ["ponte", "ponte"], "ogni caduta nuova (dopo essere tornato su) va catturata"


def test_cattura_prove_arresto_scrive_un_file_con_tasklist_e_netstat(tmp_path, monkeypatch):
    monkeypatch.setattr(cp, "RISULTATI", tmp_path)
    monkeypatch.setattr(cp, "PROVE_ARRESTO_LOG", tmp_path / "sentinella_arresti.log")
    monkeypatch.setattr(cp, "_istantanea_processi_noti", lambda: "ForexBacktestLAB.exe: PID finto 1234")
    monkeypatch.setattr(cp, "_istantanea_porta", lambda porta: f"porta {porta}: nessuno la tiene (finto)")
    cp.cattura_prove_arresto("ponte", "http://127.0.0.1:8000/health", "Connection refused", 8000)
    testo = (tmp_path / "sentinella_arresti.log").read_text(encoding="utf-8")
    assert "ponte NON RISPONDE" in testo
    assert "Connection refused" in testo
    assert "PID finto 1234" in testo
    assert "porta 8000" in testo


def test_cattura_prove_arresto_non_solleva_mai(tmp_path, monkeypatch):
    """Una prova mancata non deve mai bloccare il giro del custode."""
    monkeypatch.setattr(cp, "RISULTATI", tmp_path)

    def esplodi():
        raise RuntimeError("tasklist assente (finto)")

    monkeypatch.setattr(cp, "_istantanea_processi_noti", esplodi)
    monkeypatch.setattr(cp, "LOG", tmp_path / "custode.log")
    cp.cattura_prove_arresto("ponte", "http://127.0.0.1:8000/health", "timeout", 8000)  # non deve sollevare


# --- IL CUSTODE NON PARTE DUE VOLTE (2 dicembre 2026) -----------------------------------------
#
# SEGNALATO dal proprietario: il custode non ha nessun avvio automatico collegato all'app - se
# in futuro parte da un'attivita' pianificata E a mano, due copie scriverebbero nello stesso log
# in contemporanea. Qui si misura che una seconda copia si riconosca e NON parta, senza mai
# scambiare se stessa per "un'altra copia" (il PID proprio va sempre escluso).

class _FintoEsitoPowershell:
    def __init__(self, stdout):
        self.stdout = stdout


@pytest.mark.skipif(os.name != "nt", reason="altra_istanza_del_custode_attiva usa PowerShell, solo Windows")
def test_altra_istanza_esclude_il_proprio_pid(monkeypatch):
    proprio = os.getpid()
    altro = proprio + 1
    monkeypatch.setattr(cp.subprocess, "run",
                         lambda *a, **k: _FintoEsitoPowershell(f"{proprio}\n{altro}\n"))
    assert cp.altra_istanza_del_custode_attiva() == altro


def test_nessuna_altra_istanza_se_c_e_solo_il_proprio_pid(monkeypatch):
    proprio = os.getpid()
    monkeypatch.setattr(cp.subprocess, "run", lambda *a, **k: _FintoEsitoPowershell(f"{proprio}\n"))
    assert cp.altra_istanza_del_custode_attiva() is None


def test_nessun_processo_trovato(monkeypatch):
    monkeypatch.setattr(cp.subprocess, "run", lambda *a, **k: _FintoEsitoPowershell(""))
    assert cp.altra_istanza_del_custode_attiva() is None


def test_powershell_fallito_non_solleva_e_non_blocca(monkeypatch):
    def esplodi(*a, **k):
        raise RuntimeError("powershell assente (finto)")
    monkeypatch.setattr(cp.subprocess, "run", esplodi)
    assert cp.altra_istanza_del_custode_attiva() is None  # non deve sollevare


def test_main_salta_l_avvio_se_un_altra_copia_e_gia_viva(tmp_path, monkeypatch):
    _config(tmp_path, monkeypatch)
    monkeypatch.setattr(cp, "altra_istanza_del_custode_attiva", lambda: 99999)
    monkeypatch.setattr(sys, "argv", ["custode_processi.py"])
    esito = cp.main()
    assert esito == 0
    testo = (tmp_path / "custode.log").read_text(encoding="utf-8")
    assert "AVVIO SALTATO" in testo and "99999" in testo
    assert "AVVIO custode:" not in testo  # non deve essere mai entrato nel giro vero


def test_main_un_giro_ignora_il_controllo_di_doppione(tmp_path, monkeypatch):
    """`--un-giro` e' usato dai banchi di prova stessi (anche questo file lo chiama altrove):
    deve restare possibile anche con un'altra copia "viva" per finta, altrimenti i banchi che
    girano mentre il custode vero e' in esecuzione sul PC del proprietario smetterebbero di
    funzionare."""
    cfg = _config(tmp_path, monkeypatch)
    (tmp_path / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setattr(cp, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr(cp, "altra_istanza_del_custode_attiva", lambda: 99999)
    monkeypatch.setattr(cp, "pid_vivo", lambda pid: True)
    monkeypatch.setattr(cp, "dato_fresco", lambda percorso, max_sec: True)
    monkeypatch.setattr(cp, "servizio_risponde", lambda url, timeout=8: (True, ""))
    monkeypatch.setattr(sys, "argv", ["custode_processi.py", "--un-giro"])
    esito = cp.main()
    assert esito == 0
    testo = (tmp_path / "custode.log").read_text(encoding="utf-8")
    assert "AVVIO custode:" in testo  # e' entrato nel giro vero, nonostante l'altra copia finta