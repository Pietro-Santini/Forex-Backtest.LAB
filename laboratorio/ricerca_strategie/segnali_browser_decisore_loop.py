"""Esegue il decisore Python (segnali_browser_decisore.py) ogni 30 secondi.

INVIO REALE DEMO (2 dicembre 2026, confermato dal proprietario: «quello deve aprire le
posizioni»): FBL_ORDINI_DEMO_PY si accende SOLO quando il controllo "Python decide ed apre" e'
spuntato nel pannello Bot automatico (fblBotDati().generale.decisorePython, letto da
/impostazioni-bot come master/rrMinimo/tettoAsset). Spento (default) il decisore resta in
DRY-RUN: legge i segnali che il browser esporta, scrive il suo verdetto in
risultati/DECISIONE_FINALE_PY.json/.md, nessun ordine. Acceso, invia davvero (solo conto demo,
verifica fail-closed del conto dentro segnali_browser_decisore.py).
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
SCRIPT = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "segnali_browser_decisore.py")
LOG = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "risultati", "segnali_browser_decisore_loop.log")
INTERVALLO = 5  # MISURATO 2 dicembre 2026: con 30s la catena bot arrivava fino a 150s dal
# segnale all'ordine. Stretto qui e negli altri stadi (monitor_live_opportunita.py,
# esecutore_demo_loop.py, controllo_posizioni_loop.py) per rispettare il "controllo al
# secondo" richiesto dal proprietario.
BRIDGE = "http://127.0.0.1:8000"
# Stessa cura di esecutore_demo_loop.py: niente finestra console che lampeggia.
CREATIONFLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def leggi_impostazioni_bot(bridge: str = BRIDGE, timeout: int = 6) -> dict | None:
    """GET /impostazioni-bot in sola lettura. None se non c'e' niente salvato o il ponte
    non risponde: in quel caso il chiamante NON deve cambiare nulla (nessuna regressione
    per chi non ha mai aperto il pannello). Stessa funzione di esecutore_demo_loop.py."""
    try:
        with urllib.request.urlopen(bridge + "/impostazioni-bot", timeout=timeout) as r:
            corpo = json.loads(r.read().decode("utf-8", errors="replace"))
    except (urllib.error.URLError, ValueError, OSError):
        return None
    if not isinstance(corpo, dict) or not corpo.get("ok") or not isinstance(corpo.get("dati"), dict):
        return None
    return corpo["dati"]


def env_da_impostazioni_py(dati: dict | None, base: dict) -> dict:
    """Punto 12 della lista proprietario: collega il pannello "Bot automatico" al decisore
    Python, come env_da_impostazioni() gia' fa per esecutore_demo_live.py.

    - generale.rrMinimo -> FBL_RR_MIN_DECISORE (RR minimo del decisore).
    - generale.tettoAsset -> FBL_MAX_POSIZIONI_PER_ASSET_PY (tetto posizioni per asset,
      qualunque strategia: numero diverso dalla regola §12 che confronta indicatore+
      asset+direzione).
    - master=false -> FBL_MASTER_BOT_PY="0": blocca SEMPRE l'invio reale del decisore,
      qualunque sia FBL_ORDINI_DEMO_PY. Senza 'dati' (pannello mai salvato) l'ambiente di
      base resta invariato: nessuna regressione.
    - generale.decisorePython=true -> FBL_ORDINI_DEMO_PY="1": SOLO questo controllo accende
      l'invio reale (demo) del decisore. Spento o assente: resta DRY-RUN, qualunque sia
      l'ambiente di base (non si eredita un FBL_ORDINI_DEMO_PY lasciato acceso da una prova
      manuale precedente - il pannello e' sempre l'ultima parola).
    """
    env = dict(base)
    if not isinstance(dati, dict):
        return env
    if dati.get("master") is False:
        env["FBL_MASTER_BOT_PY"] = "0"
    generale = dati.get("generale") or {}
    if isinstance(generale.get("rrMinimo"), (int, float)):
        env["FBL_RR_MIN_DECISORE"] = str(generale["rrMinimo"])
    if isinstance(generale.get("tettoAsset"), (int, float)):
        env["FBL_MAX_POSIZIONI_PER_ASSET_PY"] = str(int(generale["tettoAsset"]))
    env["FBL_ORDINI_DEMO_PY"] = "1" if generale.get("decisorePython") is True else "0"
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
            esiti = " | ".join(righe[-6:]) if righe else (p.stderr or "").strip()[-400:]
        except Exception as exc:
            esiti = f"ERRORE {exc}"
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{ora} {esiti}\n")
        time.sleep(INTERVALLO)


if __name__ == "__main__":
    main()
