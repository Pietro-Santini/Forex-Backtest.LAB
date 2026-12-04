"""Il CUSTODE: i processi che servono assolutamente restano vivi, sempre.

RICHIESTA DEL PROPRIETARIO (1 dicembre 2026): «facciamo in modo che non avvenga piu' un problema
del genere... i processi dei punti che servono assolutamente, quando l'App e' aperta ma anche
quando l'App e' chiusa, rimangono vivi e si riavviano in automatico quando serve; non puo'
succedere che ci siano questi tipi di errori di dati non freschi o ponti rotti e non in funzione».

MISURATO prima di questo file (1 dicembre 2026):
- il monitor delle opportunita' era MORTO dalle 08:10 del 30 novembre (PermissionError su
  os.replace): il file dati era fermo e l'app diceva «DATI NON FRESCHI» da un giorno;
- il ponte (8000) era morto per `NameError: math` (curato, ma la lezione resta: un processo
  essenziale che muore zitto lascia l'app rotta senza che nessuno lo dica).

COSA FA (e cosa NON fa):
- CONTROLLA a intervalli regolari i processi essenziali dichiarati nella configurazione: se uno
  non gira, lo riavvia con la sua riga di comando;
- controlla anche la FRESCHEZZA del dato: se il file delle opportunita' non si aggiorna da troppo
  tempo, il processo viene riavviato (un processo vivo ma bloccato e' peggio di uno morto);
- controlla i SERVIZI (feed :8001 e ponte :8000) con una GET di sola lettura e scrive l'esito;
- di DEFAULT non riavvia MAI l'applicazione o il ponte da solo: quello lo decide il
  proprietario. Se il servizio non risponde, il custode lo scrive nel registro e, SOLO se
  `autorizza_riavvio_app: true` e' scritto esplicitamente in custode_processi.json (resta
  `false` all'installazione: va acceso a mano dal proprietario), cerca ForexBacktestLAB.exe nei
  percorsi di installazione noti e lo rilancia (con un tempo minimo fra due tentativi,
  `riavvio_app_cooldown_sec`, per non insistere a vuoto se l'eseguibile non riparte). Un
  servizio gia' trovato "non risponde" dal controllo GET e' per definizione gia' fermo: questo
  riavvio non interrompe nulla che stesse funzionando (vedi cervello/NON-INTERROMPERE-MAI-MT5.md);
- nessun POST, nessun ordine, nessuna scrittura nell'applicazione in uso, nessuna credenziale.

Uso:
    python laboratorio/ricerca_strategie/custode_processi.py            # gira e sorveglia
    python laboratorio/ricerca_strategie/custode_processi.py --un-giro  # un giro solo (prove)
    python laboratorio/ricerca_strategie/custode_processi.py --stato    # stampa lo stato e esce

Prove: laboratorio/ricerca_strategie/custode_processi_test.py
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

QUI = Path(__file__).resolve().parent
RISULTATI = QUI / "risultati"
CONFIG = QUI / "custode_processi.json"
STATO = RISULTATI / "custode_processi_stato.json"
LOG = RISULTATI / "custode_processi.log"
PID_FILE = RISULTATI / "custode_processi_pid.txt"
# SEGNALATO (2 dicembre 2026): senza questo file il ponte non aveva modo leggero di sapere se
# il custode e' vivo, e doveva scansionare TUTTI i processi con una query PowerShell ogni 60s
# per sempre (vedi bridge.py: _custode_vivo) - causa di fondo della finestra PowerShell che
# compariva a schermo ogni minuto. Con il PID scritto qui, il ponte fa solo un controllo
# leggero (tasklist su UN pid, senza finestra) invece di interrogare tutto il sistema.
SCHEMA = "custode-processi-1"

DEFAULT_CONFIG = {
    "intervallo_sec": 60,
    # Ripreso misura per misura: il monitor delle opportunita' (dato fresco) e l'esecutore demo.
    "processi": [
        {"nome": "monitor_opportunita",
         "script": "laboratorio/ricerca_strategie/monitor_live_opportunita.py",
         "dato": "laboratorio/ricerca_strategie/risultati/OPPORTUNITA_LIVE.json",
         "freschezza_max_sec": 180},
        # Il proprietario (1 dicembre 2026) ha chiarito: il riavvio automatico che vuole e' SOLO
        # per questa parte (chi esegue gli ordini), non per il ponte o l'applicazione installata
        # (quelli restano "MAI riavviare da solo", vedi REGOLE.md). Soglia sul proprio log: se
        # il processo e' vivo ma smette di scrivere per troppo tempo (bloccato, non solo morto),
        # il custode lo richiama con la sua riga di comando — nessun tocco a ponte/app.
        {"nome": "esecutore_demo",
         "script": "laboratorio/ricerca_strategie/esecutore_demo_loop.py",
         "dato": "laboratorio/ricerca_strategie/risultati/esecutore_demo_loop.log",
         "freschezza_max_sec": 600},
        # controllo_posizioni_live.py (invalidazione struttura, chiusura SOLO in profitto,
        # regola 14) esisteva gia' ma nessuno script lo richiamava mai in un ciclo.
        {"nome": "controllo_posizioni",
         "script": "laboratorio/ricerca_strategie/controllo_posizioni_loop.py",
         "dato": "laboratorio/ricerca_strategie/risultati/controllo_posizioni_loop.log",
         "freschezza_max_sec": 600},
        # analista_ict.py (FVG/IFVG/OB/BOS/CHoCH/confluenze multi-timeframe) esisteva gia'
        # come funzione pura, senza loop ne' scrittura su disco.
        {"nome": "analista_ict",
         "script": "laboratorio/ricerca_strategie/analista_ict_loop.py",
         "dato": "laboratorio/ricerca_strategie/risultati/analista_ict_loop.log",
         "freschezza_max_sec": 600},
        # ml_post_trade.py (sola lettura, motivo reale di chiusura dal broker: SL/TP/EA,
        # attribuzione per strategia/sessione/asset) esisteva gia' come script lanciabile
        # a mano. Richiesta del proprietario (2 dicembre 2026): farlo girare H24, cosi' si
        # "impara dalle operazioni" senza bisogno di rilanciarlo manualmente.
        {"nome": "ml_post_trade",
         "script": "laboratorio/ricerca_strategie/ml_post_trade_loop.py",
         "dato": "laboratorio/ricerca_strategie/risultati/ml_post_trade_loop.log",
         "freschezza_max_sec": 900},
    ],
    "servizi": [
        {"nome": "feed", "url": "http://127.0.0.1:8001/history?symbol=XAUUSD&timeframe=M1&count=1",
         "riavvio_app": False},
        {"nome": "ponte", "url": "http://127.0.0.1:8000/health",
         "riavvio_app": True},
    ],
    # L'agente NON riavvia l'app: per regola lo fa il proprietario. Se il proprietario scrive qui
    # "autorizza_riavvio_app": true (sua decisione esplicita), il custode puo' farlo.
    "autorizza_riavvio_app": False,
}


def ora_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def carica_config(percorso: Path | None = None) -> dict:
    p = percorso or CONFIG
    try:
        dati = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(dati, dict):
            raise ValueError("configurazione non dizionario")
        return dati
    except (OSError, ValueError):
        return dict(DEFAULT_CONFIG)


def scrivi_log(riga: str) -> None:
    RISULTATI.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{ora_iso()} {riga}\n")


def leggi_stato() -> dict:
    try:
        d = json.loads(STATO.read_text(encoding="utf-8"))
        if isinstance(d, dict) and d.get("schema") == SCHEMA:
            return d
    except (OSError, ValueError):
        pass
    return {"schema": SCHEMA, "processi": {}, "servi": {}, "riavvii": [], "eventi": []}


def salva_stato(stato: dict) -> None:
    STATO.parent.mkdir(parents=True, exist_ok=True)
    STATO.write_text(json.dumps(stato, ensure_ascii=False, indent=2), encoding="utf-8")


def pid_vivo(pid) -> bool:
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)                      # esiste?
    except OSError:
        return False
    if os.name == "nt":
        try:
            out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                                 capture_output=True, text=True, timeout=15,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            return str(pid) in (out.stdout or "")
        except Exception:
            return True
    return True


def altra_istanza_del_custode_attiva() -> int | None:
    """PID di UN'ALTRA copia di questo stesso custode_processi.py, se gia' in esecuzione.

    SEGNALATO (2 dicembre 2026): il custode non ha nessun avvio automatico collegato all'app -
    chi lo fa partire a mano (o un'attivita' pianificata) potrebbe farlo partire due volte. Due
    custodi non duplicherebbero i processi figli (ognuno vede lo stesso stato su disco e li
    adotta), ma farebbero il doppio delle letture/riavvii inutilmente e scriverebbero nello
    stesso log in contemporanea. Qui si esclude il PID proprio (os.getpid()), cosi' la prova
    non trova sempre "se stesso" come falso positivo."""
    if os.name != "nt":
        return None
    try:
        ps = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
             "Where-Object { $_.CommandLine -like '*custode_processi.py*' } | "
             "Select-Object -ExpandProperty ProcessId"],
            capture_output=True, text=True, timeout=30,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        for riga in (ps.stdout or "").splitlines():
            riga = riga.strip()
            if riga.isdigit() and int(riga) != os.getpid():
                return int(riga)
    except Exception:
        return None
    return None


def script_in_esecuzione(script: str) -> int | None:
    """PID di un processo python che sta già eseguendo quello script (se c'è)."""
    if os.name != "nt":
        return None
    try:
        ps = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
             "Where-Object { $_.CommandLine -like '*" + script.split("/")[-1] + "*' } | "
             "Select-Object -ExpandProperty ProcessId"],
            capture_output=True, text=True, timeout=30,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        for riga in (ps.stdout or "").splitlines():
            riga = riga.strip()
            if riga.isdigit():
                return int(riga)
    except Exception:
        return None
    return None


# ------------------------------------------------------------------ motori "una corsa"
# AGGIUNTO (4 dicembre 2026): tre motori che servono davvero fanno UNA passata ed escono
# per costruzione (osserva_trade_live.py, esiti_condivisi.py, apertura_live_coda.py: nessuno
# dei tre ha un ciclo interno). Finora il custode non sapeva niente di loro: nessuno li
# avviava, quindi osserva_trade_live era fermo da 19 ore e ESITI_TRADE_CONDIVISI da 3
# giorni, in silenzio. Avviarli con avvia() (processo staccato che deve restare vivo) non
# serve a niente: il processo nasce, fa la sua passata, muore, e il giro dopo il custode lo
# dichiara "processo morto" e lo rifa' nascere ogni minuto, per sempre. Con
# "una_corsa": true la voce viene ESEGUITA dal custode al suo intervallo dichiarato e
# l'esito finisce nel suo log — cosi' si vede che gira. Le voci senza quel campo (gli otto
# processi di prima) seguono esattamente la strada di sempre.
CAMPO_UNA_CORSA = "una_corsa"


def log_predefinito(script: str):
    """Log di un motore "una corsa": stesso nome dello script, suffisso _loop.log."""
    return RISULTATI / (os.path.basename(script)[:-3] + "_loop.log")


def esegui_una_corsa(voce: dict) -> str:
    """Esegue UNA corsa di uno script che non resta in vita e scrive il suo log.

    Restituisce la riga di esito. NON solleva mai: un motore che non parte (file rimosso,
    eccezione) deve fermare la sua corsa, non il giro del custode.
    """
    script = voce.get("script") or ""
    radice = QUI.parent.parent
    log = (radice / voce["log"]) if voce.get("log") else log_predefinito(script)
    timeout = int(voce.get("timeout_sec") or 240)
    try:
        p = subprocess.run([sys.executable, str(radice / script)], cwd=str(radice),
                           env=os.environ.copy(), capture_output=True, text=True,
                           timeout=timeout,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        righe = [r for r in (p.stdout or "").splitlines() if r.strip()]
        esito = " | ".join(righe[-6:]) or (p.stderr or "")[-300:]
        if p.returncode != 0 and "codice" not in esito:
            esito = f"codice {p.returncode}: {esito}"
    except Exception as exc:
        esito = f"ERRORE {type(exc).__name__}: {exc}"
    riga = f"{ora_iso()} {voce.get('nome') or script}: {esito}"
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "a", encoding="utf-8") as f:
            f.write(riga + "\n")
    except OSError as exc:
        scrivi_log(f"LOG UNA CORSA non scritto ({log}): {type(exc).__name__}: {exc}")
    return esito


def avvia(script: str) -> int | None:
    """Avvia un processo Python staccato (sopravvive alla chiusura del custode)."""
    radice = QUI.parent.parent
    try:
        if os.name == "nt":
            subprocess.Popen([sys.executable, str(radice / script)],
                             cwd=str(radice),
                             creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                             | getattr(subprocess, "DETACHED_PROCESS", 0))
            time.sleep(1.0)
            return script_in_esecuzione(script)
        subprocess.Popen([sys.executable, str(radice / script)], cwd=str(radice),
                         start_new_session=True)
        time.sleep(1.0)
        return script_in_esecuzione(script)
    except Exception as exc:
        scrivi_log(f"AVVIO FALLITO {script}: {type(exc).__name__}: {exc}")
        return None


def dato_fresco(percorso: str, max_sec: int) -> bool:
    if not percorso or max_sec <= 0:
        return True
    p = QUI.parent.parent / percorso
    try:
        return (time.time() - p.stat().st_mtime) <= max_sec
    except OSError:
        return False


def servizio_risponde(url: str, timeout: int = 8) -> tuple[bool, str]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return 200 <= r.status < 300, ""
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def porta_in_ascolto(url: str, timeout: float = 2.0) -> bool:
    """La porta del servizio accetta connessioni? Se si', il processo e' VIVO anche se non
    risponde in tempo: e' occupato, non morto."""
    import socket
    try:
        resto = url.split("://", 1)[-1].split("/", 1)[0]
        host, porta = resto.rsplit(":", 1)
        with socket.create_connection((host, int(porta)), timeout=timeout):
            return True
    except Exception:
        return False


# OCCUPATO NON VUOL DIRE MORTO (3 dicembre 2026, MISURATO dal vivo con una sonda a due thread):
# il PRIMO mt5.initialize() di ogni processo dura 33-97 s con il terminale build 6368, e per
# tutto quel tempo la libreria MetaTrader5 tiene il GIL: l'intero processo Python e' congelato,
# nessun thread gira (0 battiti su ~1500 attesi), quindi nemmeno /health puo' rispondere. Il
# custode riavviava il ponte al PRIMO controllo fallito (8 s): uccideva ogni volta un ponte che
# stava finendo di collegarsi, e il nuovo ricominciava da capo, all'infinito. Ora:
#   - porta in ascolto ma nessuna risposta = processo vivo e occupato: si riavvia solo dopo
#     FALLIMENTI_PRIMA_DI_RIAVVIO_OCCUPATO controlli di fila (uno al minuto);
#   - porta chiusa/rifiutata = processo morto: dopo FALLIMENTI_PRIMA_DI_RIAVVIO_MORTO.
FALLIMENTI_PRIMA_DI_RIAVVIO_OCCUPATO = 6
FALLIMENTI_PRIMA_DI_RIAVVIO_MORTO = 2


def fallimenti_necessari(vivo_ma_occupato: bool, config: dict) -> int:
    if vivo_ma_occupato:
        return int(config.get("riavvio_app_dopo_fallimenti_occupato",
                              FALLIMENTI_PRIMA_DI_RIAVVIO_OCCUPATO))
    return int(config.get("riavvio_app_dopo_fallimenti_morto", FALLIMENTI_PRIMA_DI_RIAVVIO_MORTO))


# LA SENTINELLA CHIESTA DAL PROPRIETARIO (1 dicembre 2026, sera): «si interrompe da un momento
# all'altro senza motivo... voglio trovare il colpevole». Finora, quando il ponte smetteva di
# rispondere, restava solo scritto "non risponde": nessuna prova di COSA fosse successo in quel
# momento (il processo era morto? vivo ma bloccato? la porta tenuta da un altro?). Questa
# fotografia si scatta SUBITO, al primo istante in cui /health non risponde, prima che il
# proprietario chiuda e riapra tutto cancellando le tracce. Sola lettura: tasklist e netstat,
# nessuna scrittura sul sistema, nessun ordine.
PROVE_ARRESTO_LOG = RISULTATI / "sentinella_arresti.log"
_NOMI_PROCESSI_NOTI = ("ForexBacktestLAB.exe", "Mt5FeedServer.exe", "Mt5OrderWorker.exe",
                       "SegnaliBridge.exe", "python.exe")


def _istantanea_processi_noti() -> str:
    if os.name != "nt":
        return "(tasklist non disponibile fuori da Windows)"
    righe = []
    for nome in _NOMI_PROCESSI_NOTI:
        try:
            out = subprocess.run(
                ["tasklist", "/FI", f"IMAGENAME eq {nome}", "/FO", "CSV", "/V"],
                capture_output=True, text=True, timeout=15,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            for riga in (out.stdout or "").splitlines()[1:]:  # salta l'intestazione CSV
                if riga.strip():
                    righe.append(f"{nome}: {riga}")
        except Exception as exc:
            righe.append(f"{nome}: tasklist fallito ({type(exc).__name__}: {exc})")
    return "\n".join(righe) if righe else "nessun processo noto trovato in esecuzione"


def _istantanea_porta(porta: int) -> str:
    try:
        out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True, timeout=15,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        righe = [r for r in (out.stdout or "").splitlines() if f":{porta} " in r]
        return "\n".join(righe) if righe else f"porta {porta}: nessuna riga in netstat (nessuno la tiene)"
    except Exception as exc:
        return f"porta {porta}: netstat fallito ({type(exc).__name__}: {exc})"


def cattura_prove_arresto(nome_servizio: str, url: str, errore: str, porta: int | None = None) -> None:
    """Scrive una fotografia dei processi/porte al momento esatto in cui un servizio non
    risponde. Non solleva mai: una prova mancata non deve mai bloccare il giro del custode."""
    try:
        RISULTATI.mkdir(parents=True, exist_ok=True)
        pezzi = [
            f"=== {ora_iso()} — {nome_servizio} NON RISPONDE ({url}) ===",
            f"errore: {errore}",
            "--- processi noti (tasklist) ---",
            _istantanea_processi_noti(),
        ]
        if porta:
            pezzi.append(f"--- chi tiene la porta {porta} (netstat) ---")
            pezzi.append(_istantanea_porta(porta))
        pezzi.append("")
        with open(PROVE_ARRESTO_LOG, "a", encoding="utf-8") as f:
            f.write("\n".join(pezzi) + "\n")
    except Exception as exc:
        try:
            scrivi_log(f"CATTURA PROVE fallita per {nome_servizio}: {type(exc).__name__}: {exc}")
        except Exception:
            pass


# MISURATO (1 dicembre 2026, sera): il ramo "autorizzato" qui sotto esisteva solo come log —
# "RIAVVIO APP richiesto dal proprietario nella configurazione" — nessun codice lo eseguiva
# davvero. Con autorizza_riavvio_app=true (il proprietario lo decide, resta false di default)
# il custode ora sa anche TROVARE e RILANCIARE l'eseguibile installato: cerca ForexBacktestLAB.exe
# nei percorsi standard del Setup (PrivilegesRequired=lowest + {autopf} in installer.iss risolve
# in %LOCALAPPDATA%\Programs quando non gira da amministratore, come sul PC del proprietario; si
# controlla anche Program Files per un'eventuale installazione da amministratore). Riavviare un
# servizio che il controllo GET ha gia' trovato NON RISPONDENTE non interrompe nulla che stesse
# funzionando (vedi cervello/NON-INTERROMPERE-MAI-MT5.md): qui si parte da un ponte gia' morto.
def _percorsi_eseguibile_app(nome_exe: str) -> list[Path]:
    candidati = []
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidati.append(Path(local) / "Programs" / "Forex Backtest LAB" / nome_exe)
    program_files = os.environ.get("ProgramFiles")
    if program_files:
        candidati.append(Path(program_files) / "Forex Backtest LAB" / nome_exe)
    program_files_x86 = os.environ.get("ProgramFiles(x86)")
    if program_files_x86:
        candidati.append(Path(program_files_x86) / "Forex Backtest LAB" / nome_exe)
    return candidati


def trova_eseguibile_app(nome_exe: str = "ForexBacktestLAB.exe") -> Path | None:
    for candidato in _percorsi_eseguibile_app(nome_exe):
        if candidato.is_file():
            return candidato
    return None


def riavvia_app_exe(nome_exe: str = "ForexBacktestLAB.exe") -> tuple[bool, str]:
    """Rilancia l'eseguibile installato (processo staccato, sopravvive al custode). True/messaggio."""
    eseguibile = trova_eseguibile_app(nome_exe)
    if eseguibile is None:
        return False, f"{nome_exe} non trovato nei percorsi di installazione noti"
    try:
        if os.name == "nt":
            subprocess.Popen([str(eseguibile)], cwd=str(eseguibile.parent),
                             creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                             | getattr(subprocess, "DETACHED_PROCESS", 0))
        else:
            subprocess.Popen([str(eseguibile)], cwd=str(eseguibile.parent), start_new_session=True)
        return True, f"rilanciato {eseguibile}"
    except Exception as exc:
        return False, f"rilancio fallito: {type(exc).__name__}: {exc}"


def un_giro(config: dict, stato: dict) -> dict:
    """Un giro completo di controlli. Nessuna eccezione deve interrompere il giro."""
    rapporto = {"at": ora_iso(), "processi": [], "servizi": [], "riavvii": [], "errori": []}
    for voce in config.get("processi", []):
        nome, script = voce.get("nome"), voce.get("script")
        if not nome or not script:
            continue
        if voce.get(CAMPO_UNA_CORSA):
            # Motore "una corsa": niente pid da tenere in vita, si esegue all'intervallo
            # dichiarato e si scrive il suo log (vedi esegui_una_corsa).
            voce_stato = stato.get("processi", {}).setdefault(
                nome, {"pid": None, "script": script, "avviato_il": None,
                       "ultima_corsa": 0.0})
            intervallo = int(voce.get("intervallo_sec") or 900)
            ultima = float(voce_stato.get("ultima_corsa") or 0.0)
            adesso = time.time()
            if adesso - ultima >= intervallo:
                esito = esegui_una_corsa(voce)
                voce_stato["ultima_corsa"] = adesso
                voce_stato["avviato_il"] = ora_iso()
                azione = "corsa_eseguita"
                scrivi_log(f"CORSA {nome}: {esito}")
            else:
                azione = "attesa_intervallo"
            rapporto["processi"].append({"nome": nome, "pid": None, "azione": azione,
                                         "dato_fresco": True,
                                         "intervallo_sec": intervallo,
                                         "prossima_corsa_tra_sec": max(
                                             0, round(intervallo - (adesso - ultima)))})
            continue
        voce_stato = stato.get("processi", {}).setdefault(
            nome, {"pid": None, "script": script, "avviato_il": None})
        pid = voce_stato.get("pid")
        noto = pid_vivo(pid)
        straniero = script_in_esecuzione(script) if not noto else None
        fresco = dato_fresco(voce.get("dato"), voce.get("freschezza_max_sec") or 0)
        azione = "nessuna"
        if not noto and not straniero:
            nuovo = avvia(script)
            azione = "avviato"
            stato["processi"][nome] = {"pid": nuovo, "script": script, "avviato_il": ora_iso()}
            stato.setdefault("riavvii", []).append({"at": ora_iso(), "nome": nome, "perche": "processo morto"})
            scrivi_log(f"RIAVVIO {nome}: processo morto, riavviato (pid {nuovo}).")
        elif straniero:
            stato["processi"][nome] = {"pid": straniero, "script": script, "avviato_il": ora_iso()}
            azione = "adottato"
        elif not fresco:
            nuovo = avvia(script)
            azione = "riavviato_dato_stantio"
            stato["processi"][nome] = {"pid": nuovo, "script": script, "avviato_il": ora_iso()}
            stato.setdefault("riavvii", []).append({"at": ora_iso(), "nome": nome, "perche": "dato non fresco"})
            scrivi_log(f"RIAVVIO {nome}: il dato non si aggiornava da troppo tempo, processo riavviato.")
        rapporto["processi"].append({"nome": nome, "pid": stato["processi"][nome].get("pid"),
                                     "azione": azione, "dato_fresco": fresco})
    for voce in config.get("servizi", []):
        nome, url = voce.get("nome"), voce.get("url")
        if not nome or not url:
            continue
        prima = stato.get("servi", {}).get(nome, {})
        era_ok = prima.get("ok", True)
        ok, errore = servizio_risponde(url)
        di_fila = 0 if ok else int(prima.get("fallimenti_di_fila", 0)) + 1
        vivo_ma_occupato = (not ok) and porta_in_ascolto(url)
        stato.setdefault("servi", {})[nome] = {"ok": ok, "at": ora_iso(), "errore": errore,
                                               "fallimenti_di_fila": di_fila,
                                               "vivo_ma_occupato": vivo_ma_occupato}
        rapporto["servizi"].append({"nome": nome, "ok": ok, "errore": errore})
        if not ok:
            scrivi_log(f"SERVIZIO {nome} NON RISPONDE: {errore}")
            if era_ok:
                # Solo al PRIMO giro in cui si trova rotto: e' l'istante in cui si trovano le
                # prove vere, non venti minuti dopo quando il proprietario ha gia' riavviato
                # tutto e i processi di quel momento non ci sono piu'.
                _porta = None
                try:
                    _porta = int(url.split(":")[-1].split("/")[0])
                except (ValueError, IndexError):
                    pass
                cattura_prove_arresto(nome, url, errore, _porta)
            servono = fallimenti_necessari(vivo_ma_occupato, config)
            if voce.get("riavvio_app") and config.get("autorizza_riavvio_app") and di_fila < servono:
                scrivi_log(f"RIAVVIO APP di {nome} rimandato: "
                           f"{'vivo ma occupato (porta in ascolto)' if vivo_ma_occupato else 'porta chiusa'}"
                           f", {di_fila}/{servono} controlli falliti di fila.")
                rapporto["riavvii"].append({"servizio": nome, "autorizzato": True,
                                            "esito": f"rimandato ({di_fila}/{servono})"})
            elif voce.get("riavvio_app") and config.get("autorizza_riavvio_app"):
                ultimo = stato.setdefault("ultimo_riavvio_app", {}).get(nome)
                cooldown = int(config.get("riavvio_app_cooldown_sec", 120))
                if ultimo and (time.time() - ultimo) < cooldown:
                    scrivi_log(f"RIAVVIO APP di {nome} saltato: gia' tentato da meno di {cooldown}s.")
                    rapporto["riavvii"].append({"servizio": nome, "autorizzato": True,
                                                "esito": "saltato (cooldown)"})
                else:
                    stato["ultimo_riavvio_app"][nome] = time.time()
                    ok_riavvio, messaggio = riavvia_app_exe(voce.get("exe", "ForexBacktestLAB.exe"))
                    # Il ponte appena rilanciato ha diritto alla sua pazienza intera: si riparte da 0.
                    stato["servi"][nome]["fallimenti_di_fila"] = 0
                    scrivi_log(f"RIAVVIO APP {nome} richiesto dal proprietario nella configurazione: "
                               f"{'riuscito' if ok_riavvio else 'FALLITO'} - {messaggio}")
                    stato.setdefault("riavvii", []).append({"at": ora_iso(), "nome": nome,
                                                             "perche": "servizio non risponde",
                                                             "riuscito": ok_riavvio, "messaggio": messaggio})
                    rapporto["riavvii"].append({"servizio": nome, "autorizzato": True,
                                                "esito": messaggio, "riuscito": ok_riavvio})
            else:
                rapporto["riavvii"].append({"servizio": nome, "autorizzato": False,
                                            "nota": "nessun riavvio: serve l'autorizzazione del proprietario"})
    if len(stato.get("riavvii", [])) > 200:
        stato["riavvii"] = stato["riavvii"][-200:]
    salva_stato(stato)
    return rapporto


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--un-giro", action="store_true", help="un giro solo, poi esce")
    ap.add_argument("--stato", action="store_true", help="stampa lo stato e esce")
    args = ap.parse_args()
    config = carica_config()
    if args.stato:
        print(json.dumps(leggi_stato(), ensure_ascii=False, indent=2))
        return 0
    if not args.un_giro:
        altro = altra_istanza_del_custode_attiva()
        if altro is not None:
            scrivi_log(f"AVVIO SALTATO: un'altra copia del custode e' gia' viva (pid {altro}).")
            print(f"[custode_processi] un'altra copia e' gia' viva (pid {altro}): non parto una seconda volta.")
            return 0
    try:
        PID_FILE.parent.mkdir(parents=True, exist_ok=True)
        PID_FILE.write_text(str(os.getpid()), encoding="utf-8")
    except Exception:
        pass
    intervallo = int(config.get("intervallo_sec", 60))
    scrivi_log("AVVIO custode: " + json.dumps({"intervallo": intervallo,
                                               "processi": [p.get("nome") for p in config.get("processi", [])],
                                               "servizi": [s.get("nome") for s in config.get("servizi", [])]}))
    while True:
        try:
            un_giro(config, leggi_stato())
        except Exception as exc:
            scrivi_log(f"GIRO INTERROTTO (il custode resta vivo): {type(exc).__name__}: {exc}")
        if args.un_giro:
            return 0
        time.sleep(intervallo)


if __name__ == "__main__":
    raise SystemExit(main())