"""CRT — Candle Range Theory: una candela di riferimento vive il ciclo completo.

REGOLA IN PAROLE SEMPLICI
Una candela qualsiasi è un range: il suo massimo è il CRT High, il suo minimo il
CRT Low. Il ciclo AMD si può leggere tutto dentro quel range piccolo:
1. ACCUMULAZIONE — la candela stessa che si forma;
2. MANIPOLAZIONE — il prezzo buca il CRT High o il CRT Low (prende la liquidità);
3. DISTRIBUZIONE — il prezzo torna indietro e RICHIUDE DENTRO IL CORPO della
   candela di riferimento. Non basta rientrare nel range con le ombre: la fonte
   è esplicita, "close within the previous day's body", non nel range.

La chiusura dentro il corpo è il criterio stringente che distingue il CRT da uno
sweep qualunque: uno stoppino oltre il livello con corpo che richiude dentro è un
rifiuto, non una continuazione.

FONTE
cervello/ICT-STUDIO/crt-daily-m15-chiusura-nel-corpo.md ("close within the previous
day's body",Daily→M15); cervello/ICT-STUDIO/amd-crt-tre-fasi.md (AMD applicato a
una singola candela di riferimento); cervello/ICT-STUDIO/bearish-crt-cinque-zone-reazione.md;
sintesi in REGOLE-OPERATIVE.md ("CRT Daily: chiusura dentro il CORPO").
"""

from __future__ import annotations

from typing import Optional

from ._base import Contesto, iso, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "crt"
FAMIGLIA = "cicli"
DESCRIZIONE = "sweep del CRT High/Low di una candela e richiusura dentro il suo corpo"
FONTE_POST = ("Studio ICT-STUDIO crt-daily-m15-chiusura-nel-corpo.md; amd-crt-tre-fasi.md; "
              "REGOLE-OPERATIVE.md (CRT Daily)")
TETTO_MS = 25.0
FINESTRA_BARRE = 40          # quante candele di riferimento guardo
MAX_OGGETTI = 6
INCREMENTALE = True

MAX_BARRE_SWEEP_E_CONFERMA = 8   # quante barre aspetto lo sweep e la richiusura
MIN_CORPO_PIP = 0.5              # corpo minimo della candela di riferimento, in pip
TOLL_PIP = 0.5                   # penetrazione minima oltre il CRT High/Low, in pip


def calcola(stato: Contesto) -> list[dict]:
    """Per ogni candela di riferimento recente, sweep di un bordo + richiusura nel corpo."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    tol = TOLL_PIP * stato.pip
    n = len(coda)
    out: list[dict] = []
    for i in range(n - 1):
        rif = coda[i]
        corpo_basso = min(float(rif["o"]), float(rif["c"]))
        corpo_alto = max(float(rif["o"]), float(rif["c"]))
        if corpo_alto - corpo_basso < MIN_CORPO_PIP * stato.pip:
            continue  # candela senza corpo: il criterio "dentro il corpo" non significa niente
        finestra = coda[i + 1:i + 1 + MAX_BARRE_SWEEP_E_CONFERMA]
        if not finestra:
            continue
        limite = i + 1 + len(finestra)
        for j in range(i + 1, limite):
            c = coda[j]
            # sweep del CRT High avvenuto in (i, j] e richiusura nel corpo alla barra j
            if any(float(x["h"]) > float(rif["h"]) + tol for x in coda[i + 1:j + 1]):
                if corpo_basso < float(c["c"]) < corpo_alto:
                    out.append(_oggetto(stato, rif, c, -1, "alto"))
                    break
            # sweep del CRT Low avvenuto in (i, j] e richiusura nel corpo alla barra j
            if any(float(x["l"]) < float(rif["l"]) - tol for x in coda[i + 1:j + 1]):
                if corpo_basso < float(c["c"]) < corpo_alto:
                    out.append(_oggetto(stato, rif, c, 1, "basso"))
                    break
    return limita(out, MAX_OGGETTI)


def _oggetto(stato, rif, conferma, direzione: int, lato: str) -> dict:
    corpo_basso = min(float(rif["o"]), float(rif["c"]))
    corpo_alto = max(float(rif["o"]), float(rif["c"]))
    bordo = float(rif["h"]) if lato == "alto" else float(rif["l"])
    return oggetto(
        NOME, stato.timeframe, iso(int(conferma["t"])),
        corpo_basso, corpo_alto,
        (f"CRT {'ribassista' if direzione == -1 else 'rialzista'}: sweep del CRT {lato} "
         f"{bordo:.5f} e richiusura a {float(conferma['c']):.5f} dentro il corpo "
         f"{corpo_basso:.5f}-{corpo_alto:.5f} della candela di riferimento"),
        "alta", FONTE_POST,
        direzione=direzione, lato_sweep=lato,
        riferimento_utc=iso(int(rif["t"])), crt_high=float(rif["h"]), crt_low=float(rif["l"]),
        corpo_basso=corpo_basso, corpo_alto=corpo_alto,
        chiusura=float(conferma["c"]),
    )