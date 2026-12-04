"""Esegue il controllo H24 delle posizioni (invalidazione struttura, chiusura SOLO in
profitto) ogni 30 secondi. Stesso schema di esecutore_demo_loop.py.

MISURATO 1 dicembre 2026 (sera): controllo_posizioni_live.py esiste, con la sua regola §14
gia' scritta e testata (controllo_posizioni_test.py), ma nessuno script lo richiamava mai in
un ciclo: girava solo se qualcuno lo lanciava a mano una volta. Questo file lo fa girare H24,
senza cambiare in nulla la sua logica (fail-closed, solo demo, chiusura solo in profitto).

SEGNALATO dal proprietario (2 dicembre 2026, notte): FBL_CHIUSURA_AUTOMATICA viveva SOLO come
variabile d'ambiente del sistema operativo, letta con default "0" (spento) in
controllo_posizioni_live.py - nessun interruttore nel pannello Bot automatico la controllava,
quindi l'allineamento stop loss e la chiusura per rottura struttura venivano calcolati ma MAI
eseguiti per davvero. Richiesto dal proprietario: un interruttore vero nel pannello, ACCESO di
default. Cura: come esecutore_demo_loop.py/segnali_browser_decisore_loop.py, questo loop legge
ora /impostazioni-bot e mappa generale.chiusuraAutomatica (default true se il pannello non ha
mai salvato nulla, o se la chiave non esiste in un salvataggio vecchio) su
FBL_CHIUSURA_AUTOMATICA; il proprietario lo spegne da lì, non piu' a mano sul sistema.

SEGNALATO dal proprietario (4 dicembre 2026): quell'unico interruttore accendeva INSIEME la
chiusura anticipata e lo spostamento degli stop (break-even/trailing/allineamento), perche'
post_modify era bloccato da FBL_CHIUSURA_AUTOMATICA. Ora sono DUE campi distinti del pannello,
letti qui allo stesso modo: generale.chiusuraAutomatica (chiusura anticipata) e
generale.breakEvenTrailing (spostamento degli stop), entrambi accesi di default.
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
SCRIPT = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "controllo_posizioni_live.py")
LOG = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "risultati", "controllo_posizioni_loop.log")
INTERVALLO = 5  # MISURATO 2 dicembre 2026: con 30s la catena bot arrivava fino a 150s dal
# segnale all'ordine. Stretto qui e negli altri stadi per il "controllo al secondo"
# richiesto dal proprietario.
# MISURATO (2 dicembre 2026): cmd che si apre e chiude di continuo, segnalato dal
# proprietario - vedi esecutore_demo_loop.py per la causa e la cura, stessa qui.
CREATIONFLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)
BRIDGE = "http://127.0.0.1:8000"


def leggi_impostazioni_bot(bridge: str = BRIDGE, timeout: int = 6) -> dict | None:
    """GET /impostazioni-bot in sola lettura. Stessa funzione di esecutore_demo_loop.py."""
    try:
        with urllib.request.urlopen(bridge + "/impostazioni-bot", timeout=timeout) as r:
            corpo = json.loads(r.read().decode("utf-8", errors="replace"))
    except (urllib.error.URLError, ValueError, OSError):
        return None
    if not isinstance(corpo, dict) or not corpo.get("ok") or not isinstance(corpo.get("dati"), dict):
        return None
    return corpo["dati"]


def env_da_impostazioni_py(dati: dict | None, base: dict) -> dict:
    """generale.chiusuraAutomatica -> FBL_CHIUSURA_AUTOMATICA e
    generale.breakEvenTrailing -> FBL_STOP_AUTOMATICO. Due interruttori distinti (4 dicembre
    2026): prima un solo interruttore comandava insieme chiusura anticipata e spostamento
    degli stop, quindi spegnerne uno fermava entrambe le cure.

    Entrambi ACCESI di default (richiesto dal proprietario): restano accesi se il pannello
    non ha mai salvato nulla, o se una chiave salvata prima che esistesse il secondo
    interruttore non lo nomina. Ognuno si spegne SOLO con il proprio false esplicito:
    chiusuraAutomatica=false non tocca gli stop, breakEvenTrailing=false non tocca la
    chiusura."""
    env = dict(base)
    env["FBL_CHIUSURA_AUTOMATICA"] = "1"
    env["FBL_STOP_AUTOMATICO"] = "1"
    if not isinstance(dati, dict):
        return env
    generale = dati.get("generale") or {}
    if generale.get("chiusuraAutomatica") is False:
        env["FBL_CHIUSURA_AUTOMATICA"] = "0"
    if generale.get("breakEvenTrailing") is False:
        env["FBL_STOP_AUTOMATICO"] = "0"
    return env


def main():
    while True:
        ora = datetime.now(timezone.utc).isoformat()
        env = env_da_impostazioni_py(leggi_impostazioni_bot(), os.environ.copy())
        try:
            p = subprocess.run([sys.executable, SCRIPT], cwd=RADICE, env=env,
                               capture_output=True, text=True, timeout=120,
                               creationflags=CREATIONFLAGS)
            righe = [r for r in (p.stdout or "").splitlines() if r.strip()]
            esiti = " | ".join(righe[-6:]) or (p.stderr or "")[-300:]
        except Exception as exc:
            esiti = f"ERRORE {exc}"
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{ora} {esiti}\n")
        time.sleep(INTERVALLO)


if __name__ == "__main__":
    main()
