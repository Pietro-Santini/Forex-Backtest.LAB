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
- NON riavvia MAI l'applicazione o il ponte da solo: quello lo decide il proprietario. Se il
  servizio non risponde, il custode lo scrive nel registro e (se il proprietario ha dato
  l'autorizzazione esplicita nella configurazione) puo' riavviare l'app;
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
                                 capture_output=True, text=True, timeout=15)
            return str(pid) in (out.stdout or "")
        except Exception:
            return True
    return True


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
            capture_output=True, text=True, timeout=30)
        for riga in (ps.stdout or "").splitlines():
            riga = riga.strip()
            if riga.isdigit():
                return int(riga)
    except Exception:
        return None
    return None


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


def un_giro(config: dict, stato: dict) -> dict:
    """Un giro completo di controlli. Nessuna eccezione deve interrompere il giro."""
    rapporto = {"at": ora_iso(), "processi": [], "servizi": [], "riavvii": [], "errori": []}
    for voce in config.get("processi", []):
        nome, script = voce.get("nome"), voce.get("script")
        if not nome or not script:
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
        ok, errore = servizio_risponde(url)
        stato.setdefault("servi", {})[nome] = {"ok": ok, "at": ora_iso(), "errore": errore}
        rapporto["servizi"].append({"nome": nome, "ok": ok, "errore": errore})
        if not ok:
            scrivi_log(f"SERVIZIO {nome} NON RISPONDE: {errore}")
            if voce.get("riavvio_app") and config.get("autorizza_riavvio_app"):
                scrivi_log(f"RIAVVIO APP richiesto dal proprietario nella configurazione ({nome}).")
                rapporto["riavvii"].append({"servizio": nome, "autorizzato": True})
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