"""Esegue il report di confronto (confronto_decisore.py) ogni 60 secondi.

Legge solo file su disco (nessuna rete): aggiorna risultati/CONFRONTO_PYTHON_BROWSER.md/.json
cosi' il proprietario trova sempre un report fresco, senza doverlo lanciare a mano.
"""
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

RADICE = r"C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB"
SCRIPT = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "confronto_decisore.py")
LOG = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "risultati", "confronto_decisore_loop.log")
INTERVALLO = 60
CREATIONFLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def main():
    while True:
        ora = datetime.now(timezone.utc).isoformat()
        try:
            p = subprocess.run([sys.executable, SCRIPT], cwd=RADICE, env=os.environ.copy(),
                               capture_output=True, text=True, timeout=60,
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
