"""Esegue l'esecutore ordini demo ogni 30 secondi, con verifiche demo a ogni giro.
Solo simulazione su conto demo MetaQuotes: nessun ordine reale, nessun prelievo.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

RADICE = r"C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB"
SCRIPT = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "esecutore_demo_live.py")
LOG = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "risultati", "esecutore_demo_loop.log")
INTERVALLO = 5  # MISURATO 2 dicembre 2026: con 30s la catena bot arrivava fino a 150s dal
# segnale all'ordine. Stretto qui e negli altri stadi a monte per il "controllo al
# secondo" richiesto dal proprietario.
BRIDGE = "http://127.0.0.1:8000"
# MISURATO (2 dicembre 2026): il proprietario ha segnalato un cmd che si apre e chiude di
# continuo. Causa: questo subprocess.run gira ogni 30 secondi senza dire a Windows di non
# creare una finestra console per il figlio - lampeggia anche quando il processo padre
# (custode_processi.py) e' lui stesso senza console. CREATE_NO_WINDOW lo impedisce
# esplicitamente; 0 su piattaforme diverse da Windows, nessun effetto.
CREATIONFLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def leggi_impostazioni_bot(bridge: str = BRIDGE, timeout: int = 6) -> dict | None:
    """GET /impostazioni-bot in sola lettura. None se non c'e' niente salvato o il ponte
    non risponde: in quel caso il chiamante NON deve cambiare nulla (nessuna regressione
    per chi non ha mai aperto il pannello)."""
    try:
        with urllib.request.urlopen(bridge + "/impostazioni-bot", timeout=timeout) as r:
            corpo = json.loads(r.read().decode("utf-8", errors="replace"))
    except (urllib.error.URLError, ValueError, OSError):
        return None
    if not isinstance(corpo, dict) or not corpo.get("ok") or not isinstance(corpo.get("dati"), dict):
        return None
    return corpo["dati"]


def env_da_impostazioni(dati: dict | None, base: dict) -> dict:
    """Mappa le impostazioni del pannello (se ce ne sono) sulle variabili d'ambiente che
    esecutore_demo_live.py gia' legge. Richiesta del proprietario (1 dicembre 2026): i valori
    del pannello restano quelli, non si torna mai a un default nascosto nel loop. 'tettoGiornaliero'
    a 0 = nessun tetto (passato tale e quale: la regola del tetto 0 vive in esecutore_demo_live.py).
    Senza 'dati' (pannello mai salvato) l'ambiente di base resta invariato: nessuna regressione.

    MISURATO (1 dicembre 2026, sera): il campo 'master' del pannello veniva letto SOLO dal
    motore in-browser (app.html) - questo loop ignorava completamente il campo e teneva
    FBL_ORDINI_DEMO='1' fisso in main(), qualunque fosse lo stato dell'interruttore. Chi apre
    il pannello e spegne il master si aspetta che SMETTA di aprire ordini: non accadeva.
    Con master=false si passa FBL_ORDINI_DEMO='0' (esecutore_demo_live.py smette di inviare,
    ma continua ad analizzare e scrivere il log, come le altre analisi H24): e' la stessa
    bandiera che gia' esiste, non un meccanismo nuovo."""
    env = dict(base)
    if not isinstance(dati, dict):
        return env
    if dati.get("master") is False:
        env["FBL_ORDINI_DEMO"] = "0"
    generale = dati.get("generale") or {}
    if isinstance(generale.get("tettoAsset"), (int, float)):
        env["FBL_MAX_POSIZIONI_PER_ASSET"] = str(int(generale["tettoAsset"]))
    if isinstance(generale.get("tettoGiornaliero"), (int, float)):
        env["FBL_MAX_ORDINI_GIORNO"] = str(int(generale["tettoGiornaliero"]))
    if isinstance(generale.get("rrMinimo"), (int, float)):
        env["FBL_RR_MIN"] = str(generale["rrMinimo"])
    if isinstance(generale.get("rischioPct"), (int, float)) and generale["rischioPct"] > 0:
        env["FBL_RISCHIO_FRAZIONE"] = str(generale["rischioPct"] / 100.0)
    # P0-3 (8 dicembre 2026): il profilo di rischio vince sul numero digitato.
    #
    # generale.rischioPct e' la RICHIESTA dell'utente; profilo_rischio.rischio_applicato_pct
    # e' quello che il regime attivo ammette (libero 1%, prop 0,5-1%). Senza questa lettura un
    # 2% scritto a mano arrivava identico al motore anche in challenge.
    profilo = dati.get("profilo_rischio")
    if isinstance(profilo, dict):
        applicato = profilo.get("rischio_applicato_pct")
        if isinstance(applicato, (int, float)) and applicato > 0:
            env["FBL_RISCHIO_FRAZIONE"] = str(applicato / 100.0)
        if profilo.get("chiave") in ("libero", "prop"):
            env["FBL_PROFILO_RISCHIO"] = str(profilo["chiave"])
        if profilo.get("swing_ammesso") is False:
            env["FBL_SWING_AMMESSO"] = "0"
    # conto/challenge: passa la config al motore (JSON compatto). Il motore legge anche
    # /impostazioni-bot direttamente, ma questo rende esplicito il passaggio.
    conto = dati.get("conto") if isinstance(dati.get("conto"), dict) else dati.get("challenge")
    if isinstance(conto, dict):
        try:
            env["FBL_CONTO_CONFIG_JSON"] = json.dumps(conto, ensure_ascii=False, separators=(",", ":"))
        except Exception:
            pass
    return env


def main():
    while True:
        ora = datetime.now(timezone.utc).isoformat()
        env = os.environ.copy()
        env["FBL_ORDINI_DEMO"] = "1"
        env["FBL_MAX_POSIZIONI_APERTE"] = "100"
        # FBL_RIPREZZA NON va impostato: in quella modalita' lo script processa SOLO le
        # vecchie candidate DRY-RUN e ignora i segnali nuovi, bloccando le aperture H24.
        # Il proprietario ha stabilito che il tetto operativo non e' 50 ordini/giorno:
        # resta solo il tetto di 5 posizioni per asset (somma per simbolo). Questo resta
        # il DEFAULT: se il proprietario ha salvato impostazioni dal pannello (sotto),
        # quelle vincono.
        env["FBL_MAX_ORDINI_GIORNO"] = "500"
        # Regola §12 (non negoziabile): una sola posizione aperta per strategia/asset,
        # multiple solo con scaletta TP dichiarata. FBL_RIPREZZA resta NON impostato.
        env["FBL_UNA_POSIZIONE_PER_STRATEGIA"] = "1"
        # MISURATO 1 dicembre 2026: il pannello del bot (master, tetti, RR minimo) scrive
        # una copia autorevole sul ponte, ma questo loop usava SOLO valori fissi - le scelte
        # del proprietario nel pannello non arrivavano mai al motore che apre gli ordini.
        # Letto in sola lettura; se non c'e' niente salvato l'ambiente di sopra resta identico.
        env = env_da_impostazioni(leggi_impostazioni_bot(), env)
        try:
            p = subprocess.run([sys.executable, SCRIPT], cwd=RADICE, env=env,
                               capture_output=True, text=True, timeout=300,
                               creationflags=CREATIONFLAGS)
            righe = [r for r in (p.stdout or "").splitlines() if r.strip()]
            esiti = " | ".join(righe[-6:])
        except Exception as exc:
            esiti = f"ERRORE {exc}"
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{ora} {esiti}\n")
        time.sleep(INTERVALLO)


if __name__ == "__main__":
    main()
