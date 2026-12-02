"""Richiama ``apertura_live_coda.py`` ogni 30 secondi fino a 30 trade chiusi.

NON AVVIARE SENZA IL VIA ESPLICITO DEL PROPRIETARIO. Questo file, da solo, non apre e
non chiude nulla: si limita a lanciare lo script di coda, che resta in DRY-RUN finche'
``FBL_VAL_LIVE`` non e' impostata. Se il loop viene avviato con ``FBL_VAL_LIVE=1`` le
corsi figlie sono autorizzate; la variabile viene pero' rimossa subito dopo ogni corsa,
come richiesto dal protocollo. Il loop si ferma da solo se la verifica DEMO fallisce, se
la strategia attiva o il metodo non sono conformi, o se il campione raggiunge 30 trade.

Scrive SOLO ``risultati/apertura_live_loop.log``. Non tocca app.html, ponte, chiavi o
file altrui. Nessuna chiamata /order/close: le posizioni non vengono mai chiuse da qui.

Uso (solo dopo il via):
    python laboratorio/ricerca_strategie/apertura_live_loop.py            # DRY-RUN
    $env:FBL_VAL_LIVE="1"; python ...; Remove-Item Env:FBL_VAL_LIVE      # Autorizzato
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")
SCRIPT = os.path.join(QUI, "apertura_live_coda.py")
REGISTRO = os.path.join(RISULTATI, "apertura_live_trade.json")
LOG = os.path.join(RISULTATI, "apertura_live_loop.log")

INTERVALLO_SECONDI = 30
MAX_GIRI = 2880          # 24 ore di sicurezza: il loop non gira all'infinito
TIMEOUT_CORSA = 300      # secondi, freno tecnico per una singola corsa

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def log(messaggio: str) -> None:
    riga = "%s %s\n" % (dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), messaggio)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8", newline="\n") as f:
        f.write(riga)
        f.flush()
    print(riga, end="")


def leggi_stato() -> dict | None:
    try:
        with open(REGISTRO, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError, UnicodeDecodeError):
        return None


def main() -> int:
    # La variabile viene ricordata e subito tolta dall'ambiente: viene rimessa solo
    # per la singola corsa figlia e rimossa ancora subito dopo il suo ritorno.
    autorizzato = os.environ.pop("FBL_VAL_LIVE", None) == "1"
    modalita = "LIVE autorizzata" if autorizzato else "DRY-RUN"
    log("=== AVVIO LOOP — %s — ogni %d s, stop a 30 trade chiusi ===" % (
        modalita, INTERVALLO_SECONDI))
    log("NOTA: il loop chiude da solo su verifica DEMO/strategia/metodo non conformi; "
        "non chiama mai /order/close.")

    for giro in range(1, MAX_GIRI + 1):
        env = os.environ.copy()
        if autorizzato:
            env["FBL_VAL_LIVE"] = "1"
        else:
            env.pop("FBL_VAL_LIVE", None)
        try:
            proc = subprocess.run(
                [sys.executable, SCRIPT], cwd=QUI, env=env,
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=TIMEOUT_CORSA,
                # MISURATO 2 dicembre 2026: cmd che si apre e chiude di continuo - vedi
                # esecutore_demo_loop.py per la causa e la cura, stessa qui.
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except subprocess.TimeoutExpired:
            log("GIRO %d: corsa figlia scaduta dopo %ds; nessuna azione, riprovo." % (
                giro, TIMEOUT_CORSA))
        else:
            os.environ.pop("FBL_VAL_LIVE", None)   # rimossa subito dopo ogni corsa
            righe = [r.strip() for r in (proc.stdout or "").splitlines() if r.strip()]
            for r in righe[-6:]:
                log("GIRO %d | %s" % (giro, r))
            if proc.returncode != 0:
                log("GIRO %d: codice di uscita %d; %s" % (
                    giro, proc.returncode, (proc.stderr or "").strip()[:300]))

        reg = leggi_stato()
        if not isinstance(reg, dict):
            log("GIRO %d: registro non leggibile; interruzione." % giro)
            return 2
        corsa = reg.get("corsa") or {}
        conteggi = corsa.get("conteggi") or {}
        verifica = corsa.get("verifica_demo") or {}
        chiusi = conteggi.get("trade_chiusi_con_pl")
        if not verifica.get("ok"):
            log("FERMO: verifica DEMO fallita — " + "; ".join(verifica.get("motivi") or []))
            return 3
        blocchi = (corsa.get("problemi_strategia") or []) + (corsa.get("problemi_metodo") or [])
        if blocchi:
            log("FERMO: strategia/metodo non conformi — " + "; ".join(blocchi))
            return 4
        if isinstance(chiusi, int) and chiusi >= 30:
            log("FERMO: campione completato (%d/30 trade chiusi con P/L leggibile)." % chiusi)
            return 0
        if giro == MAX_GIRI:
            log("FERMO: raggiunto il limite di sicurezza di %d giri." % MAX_GIRI)
            return 5
        time.sleep(INTERVALLO_SECONDI)

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        log("FERMO MANUALE: loop interrotto dall'operatore.")
        raise SystemExit(130)
