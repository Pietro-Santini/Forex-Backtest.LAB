"""Esegue il controllo H24 delle posizioni (invalidazione struttura, chiusura SOLO in
profitto) ogni 30 secondi. Stesso schema di esecutore_demo_loop.py.

MISURATO 1 dicembre 2026 (sera): controllo_posizioni_live.py esiste, con la sua regola §14
gia' scritta e testata (controllo_posizioni_test.py), ma nessuno script lo richiamava mai in
un ciclo: girava solo se qualcuno lo lanciava a mano una volta. Questo file lo fa girare H24,
senza cambiare in nulla la sua logica (fail-closed, solo demo, chiusura solo in profitto).

FBL_CHIUSURA_AUTOMATICA resta a scelta del proprietario (default "0" = solo proposte,
nessun ordine inviato): questo loop NON lo forza, lascia l'ambiente com'e'.
"""
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

RADICE = r"C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB"
SCRIPT = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "controllo_posizioni_live.py")
LOG = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "risultati", "controllo_posizioni_loop.log")
INTERVALLO = 30
# MISURATO (2 dicembre 2026): cmd che si apre e chiude di continuo, segnalato dal
# proprietario - vedi esecutore_demo_loop.py per la causa e la cura, stessa qui.
CREATIONFLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def main():
    while True:
        ora = datetime.now(timezone.utc).isoformat()
        try:
            p = subprocess.run([sys.executable, SCRIPT], cwd=RADICE, env=os.environ.copy(),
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
