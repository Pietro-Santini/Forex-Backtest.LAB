"""Silver Bullet — sweep di liquidità + FVG, solo dentro tre finestre orarie.

REGOLA IN PAROLE SEMPLICI
Il modello Silver Bullet è a tempo: fuori dalle tre finestre non esiste, "No
setup. No trade. Wait patiently". Dentro una finestra la sequenza è sempre la
stessa: 1) il prezzo spazza la liquidità (un massimo o un minimo recente), 2) il
ritorno deciso lascia un Fair Value Gap, 3) quell'FVG è la zona di ingresso — non
il primo movimento, il ritracciamento nello squilibrio.

Questo modulo implementa esattamente quella catena e marca l'FVG trovato come zona
di esecuzione (prezzo_a/prezzo_b sono i bordi del gap). Non genera un ingresso:
genera l'oggetto "silver_bullet" con la sua zona, che il resto del motore (e le
confluenze multi-timeframe) userà come qualunque altro oggetto.

FONTE
cervello/ICT-STUDIO/silver-bullet-finestre-orarie.md (le tre finestre e i 4 passi:
Market Direction → Window → Liquidity First, Confirmation Second → Let Price
Return to Value); cervello/ICT-STUDIO/quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md;
sintesi in REGOLE-OPERATIVE.md.

IPOTESI DICHIARATA — IL FUSO
Gli orari della fonte sono in IST e la fonte stessa li dice contestati. Qui sono
convertiti in UTC (IST = UTC+5:30) e dichiarati in UTC. Da verificare sui dati
reali prima di considerarli una regola fissa.
"""

from __future__ import annotations

from typing import Optional

from ._base import Contesto, finestra_giorno, giorno_utc, intervallo, iso, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "silver_bullet"
FAMIGLIA = "finestre"
DESCRIZIONE = "sweep di un estremo recente + FVG di ritorno, dentro le tre finestre Silver Bullet"
FONTE_POST = ("Studio ICT-STUDIO silver-bullet-finestre-orarie.md; "
              "quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md; "
              "REGOLE-OPERATIVE.md (Silver Bullet)")
TETTO_MS = 30.0
FINESTRA_BARRE = 200         # serve la storia per calcolare gli estremi recenti
MAX_OGGETTI = 6
INCREMENTALE = True

# (nome, inizio, fine) in UTC — conversioni dichiarate nel docstring.
# London Open 12:30-13:30 IST -> 07:00-07:30 UTC
# NY AM Session 19:30-20:30 IST -> 14:00-14:30 UTC
# NY PM Session 23:30-00:30 IST -> 18:00-18:30 UTC
FINESTRE: tuple[tuple[str, str, str], ...] = (
    ("silver_bullet_londra", "07:00", "07:30"),
    ("silver_bullet_ny_am", "14:00", "14:30"),
    ("silver_bullet_ny_pm", "18:00", "18:30"),
)
FINESTRA_LIVELLO = 50        # barre prima della finestra per definire l'estremo da spazzare
MAX_BARRE_DOPO_SWEEP = 10    # quante barre aspetto l'FVG di ritorno
TOLL_PIP = 0.5               # penetrazione minima dell'estremo, in pip


def calcola(stato: Contesto) -> list[dict]:
    """Catena sweep -> FVG dentro ciascuna finestra Silver Bullet presente nella coda."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    tol = TOLL_PIP * stato.pip
    n = len(coda)
    if n < FINESTRA_LIVELLO + 5:
        return []
    out: list[dict] = []
    giorni: dict[int, list[int]] = {}
    for i, c in enumerate(coda):
        giorni.setdefault(giorno_utc(int(c["t"])), []).append(i)
    fvg = stato.oggetti("fvg")
    for gg in sorted(giorni):
        indici_gg = giorni[gg]
        for nome, da, a in FINESTRE:
            inizio, fine = finestra_giorno(gg, da, a)
            dentro = [i for i in indici_gg if inizio <= int(coda[i]["t"]) < fine]
            if not dentro:
                continue
            # estremi della storia che precede la finestra (stesso giorno e giorni prima)
            prima = [coda[i] for i in indici_gg if i < dentro[0]]
            if len(prima) < 5:
                continue
            livello_alto = max(float(c["h"]) for c in prima[-FINESTRA_LIVELLO:])
            livello_basso = min(float(c["l"]) for c in prima[-FINESTRA_LIVELLO:])
            for i in dentro:
                c = coda[i]
                # sweep sopra il massimo recente → Short Side Taken → FVG ribassista
                if float(c["h"]) > livello_alto + tol and float(c["c"]) < livello_alto:
                    zona = _fvg_di_ritorno(stato, fvg, coda, i, -1)
                    if zona is not None:
                        out.append(_oggetto(stato, nome, c, livello_alto, -1, zona, coda, i))
                        break
                # sweep sotto il minimo recente → Long Side Taken → FVG rialzista
                if float(c["l"]) < livello_basso - tol and float(c["c"]) > livello_basso:
                    zona = _fvg_di_ritorno(stato, fvg, coda, i, 1)
                    if zona is not None:
                        out.append(_oggetto(stato, nome, c, livello_basso, 1, zona, coda, i))
                        break
    return limita(out, MAX_OGGETTI)


def _fvg_di_ritorno(stato, fvg: list[dict], coda: list[dict], i: int,
                    direzione: int) -> Optional[tuple[float, float]]:
    """Primo FVG nella direzione del ritorno, creato entro MAX_BARRE_DOPO_SWEEP barre."""
    for o in fvg:
        if int(o.get("direzione", 0)) != direzione:
            continue
        indice = stato.indice_da_utc(str(o.get("barra_utc")))
        if indice is None:
            continue
        if not (i < indice <= i + MAX_BARRE_DOPO_SWEEP):
            continue
        basso, alto = intervallo(o)
        if alto <= basso:
            continue
        return basso, alto
    return None


def _oggetto(stato, nome_finestra, barra_sweep, livello, direzione, zona, coda, i) -> dict:
    basso, alto = zona
    return oggetto(
        NOME, stato.timeframe, iso(int(barra_sweep["t"])),
        basso, alto,
        (f"Silver Bullet {nome_finestra}: sweep del livello {livello:.5f} alle "
         f"{iso(int(barra_sweep['t']))} e FVG di ritorno {basso:.5f}-{alto:.5f} "
         f"(zona di esecuzione)"),
        "alta", FONTE_POST,
        direzione=direzione, finestra=nome_finestra,
        livello_spazzato=livello, wick=float(barra_sweep["h"]) if direzione == -1
        else float(barra_sweep["l"]),
        fvg_basso=basso, fvg_alto=alto,
    )