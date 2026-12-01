"""Avvia il ciclo H24 dell'analista ICT (analista_ict.py --loop). Wrapper senza argomenti
per il custode dei processi (che lancia gli script con la riga di comando nuda, senza CLI
flag): import diretto di loop(), stesso schema di avvio di esecutore_demo_loop.py.
"""
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import analista_ict as ai  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(ai.loop())
