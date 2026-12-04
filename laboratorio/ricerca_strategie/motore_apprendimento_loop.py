"""Esegue il motore di apprendimento (motore_apprendimento.py) ogni 15 minuti, H24.
Stesso schema di ml_post_trade_loop.py: un processo Python che resta vivo, lancia lo
script in un sottoprocesso separato senza finestra, scrive una riga di log a ogni corsa.

PERCHE' QUESTO FILE ESISTE (misurato il 4 dicembre 2026): il motore di apprendimento
esisteva, era SOLA LETTURA dei dati del trade journal e scriveva gia'
risultati/PARAMETRI_STRATEGIA.json — il file che esecutore_demo_live.py legge con
parametri_strategia() prima di valutare ogni candidata — ma NESSUNO lo chiamava mai in un
ciclo. L'unica esecuzione era il suo selftest dentro collauda.sh (che non scrive niente).
Risultato misurato: risultati/PARAMETRI_STRATEGIA.json NON ESISTEVA, quindi
parametri_strategia() rispondeva sempre {} e il blocco "strategia disattivata dal motore di
apprendimento" (esecutore_demo_live.py, nel corpo di valuta()) era codice morto. Questo
file chiude il buco: il motore gira H24, quindi il file dei parametri esiste e viene
rigenerato per intero a ogni corsa.

COME gira (e cosa NON fa):
- gira dal repository, avviato dal custode dei processi (custode_processi.py, voce
  "motore_apprendimento");
- ogni corsa e' un SOTTOPROCESSO nuovo: se una corsa muore, il ciclo riparte da zero e il
  processo resta vivo (nessuna eccezione deve interrompere il ciclo);
- CREATE_NO_WINDOW: senza questo flag su Windows ogni corsa apriva e chiudeva una finestra
  cmd (difetto gia' segnalato dal proprietetaurio, stessa cura degli altri loop);
- ogni corsa scrive UNA riga con data/ora ISO e l'esito in
  risultati/motore_apprendimento_loop.log: se il log si ferma, il custode lo riavvia.

Il motore non ha bisogno di correre ogni 30 secondi come l'esecutore: i dati che studia
(posizioni chiuse, registro, opportunita') cambiano lentamente, e ogni corsa rilegge
risultati/ML_POST_TRADE.json. Per questo l'intervallo e' di 900 secondi (15 minuti), come
il giro di ml_post_trade_loop e' di 300.

NESSUN ORDINE: questo loop lancia solo letture (JSON su disco). Nessuna POST, nessuna
rete, nessun tocco a MT5, al ponte o all'applicazione.
"""
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

# MISURATO (4 dicembre 2026, rosso del collaudo GitHub): RADICE era il path ASSOLUTO
# "C:\\Users\\pietro\\...\\Forex-Backtest.LAB", quindi sulla macchina del proprietario il
# loop trovava i file e su GitHub/Linux no: il collaudo rosso proprio li'
# (motorello_appreso_cambia_decisione: "motore_apprendimento.py ... assert False").
# La radice si ricava dal file stesso, cosi' vale su qualsiasi macchina e in qualsiasi
# checkout: tre volte dirname da laboratorio/ricerca_strategie/motore_apprendimento_loop.py.
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "motore_apprendimento.py")
LOG = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "risultati",
                   "motore_apprendimento_loop.log")
INTERVALLO = 900
# MISURATO (2 dicembre 2026): cmd che si apre e chiude di continuo, segnalato dal
# proprietario - vedi ml_post_trade_loop.py per la causa e la cura, stessa qui.
CREATIONFLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def una_corsa(timeout: int = 600) -> str:
    """UNA corsa del motore. Restituisce la riga scritta nel log. Non solleva mai:
    un errore qui deve fermare la corsa, non il ciclo H24."""
    ora = datetime.now(timezone.utc).isoformat()
    try:
        p = subprocess.run([sys.executable, SCRIPT], cwd=RADICE, env=os.environ.copy(),
                           capture_output=True, text=True, timeout=timeout,
                           creationflags=CREATIONFLAGS)
        righe = [r for r in (p.stdout or "").splitlines() if r.strip()]
        esito = " | ".join(righe[-6:]) or (p.stderr or "")[-300:]
        if p.returncode != 0 and "ERRORE" not in esito:
            esito = f"codice {p.returncode}: {esito}"
    except Exception as exc:
        esito = f"ERRORE {type(exc).__name__}: {exc}"
    riga = f"{ora} {esito}"
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(riga + "\n")
    except OSError:
        pass
    return riga


def main():
    while True:
        una_corsa()
        time.sleep(INTERVALLO)


if __name__ == "__main__":
    main()