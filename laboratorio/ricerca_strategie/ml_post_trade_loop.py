"""Esegue il post-mortem H24 delle posizioni demo (ml_post_trade.py) ogni 5 minuti.
Stesso schema di esecutore_demo_loop.py e controllo_posizioni_loop.py.

MISURATO (2 dicembre 2026): ml_post_trade.py esiste, e' SOLA LETTURA (nessun ordine,
nessuna modifica di stop/target, solo GET), e scrive gia' risultati/ML_POST_TRADE.json/.md
con il motivo reale di chiusura di ogni posizione (motivo_broker: SL/TP/EA, letto dal
broker, non indovinato) e l'attribuzione per strategia/sessione/asset — ma nessuno script
lo richiamava mai in un ciclo: girava solo se qualcuno lo lanciava a mano una volta.
Questo file lo fa girare H24, senza cambiare in nulla la sua logica.

Intervallo piu' lungo (5 minuti, non 30 secondi) perche' ogni corsa legge fino a 10.000
candele M1 per asset dal feed storico: farlo girare come l'esecutore sovraccaricherebbe
il feed senza bisogno, i trade chiusi da studiare non cambiano cosi' in fretta.
"""
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

RADICE = r"C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB"
SCRIPT = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "ml_post_trade.py")
LOG = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "risultati", "ml_post_trade_loop.log")
INTERVALLO = 300
# MISURATO (2 dicembre 2026): cmd che si apre e chiude di continuo, segnalato dal
# proprietario - vedi esecutore_demo_loop.py per la causa e la cura, stessa qui.
CREATIONFLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def main():
    while True:
        ora = datetime.now(timezone.utc).isoformat()
        try:
            p = subprocess.run([sys.executable, SCRIPT], cwd=RADICE, env=os.environ.copy(),
                               capture_output=True, text=True, timeout=240,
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
