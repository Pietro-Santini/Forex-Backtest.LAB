"""Judas Swing — il primo movimento di sessione che tradisce chi lo segue.

REGOLA IN PAROLE SEMPLICI
Nella finestra di apertura il prezzo fa un primo movimento che sembra direzionale
ma non e' quello vero: nella versione rialzista SCENDE, spazzando la liquidità
sotto il minimo della giornata, e poi inverte e sale davvero; in quella ribassista
sale spazzando il massimo della giornata e poi scende. Il nome viene dal
tradimento. La regola pratica, scritta due volte nella fonte: NON inseguire il
primo movimento — aspettare che il prezzo riveli la direzione vera dopo lo sweep.

Regola operativa di questo modulo, nell'ordine:
1. prendo il minimo (o il massimo) della giornata formato PRIMA della finestra;
2. dentro la finestra cerco una barra la cui ombra buca quel livello;
3. se entro poche barre una candela chiude oltre il corpo della barra dello sweep,
   l'inversione e' confermata e il movimento opposto e' quello vero.

FONTE
cervello/ICT-STUDIO/judas-swing.md (post "Master the ICT Judas Swing", 8 slide);
cervello/ICT-STUDIO/sessioni-amd-market-bias.md (stesso schema, con il nome AMD);
cervello/ICT-STUDIO/REGOLE-OPERATIVE.md (sezione Sessioni e timing).

IPOTESI DICHIARATA — IL FUSO
La fonte dice "dalle 00:00 alle 05:00 ora di New York". Qui la finestra e'
dichiarata in UTC come 05:00-10:00 (New York = UTC-5, ora solare). Da verificare
sui dati reali prima di considerarla una regola fissa.
"""

from __future__ import annotations

from typing import Optional

from ._base import Contesto, giorno_utc, finestra_giorno, iso, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "judas_swing"
FAMIGLIA = "sessioni"
DESCRIZIONE = "sweep del minimo/massimo della giornata nella finestra di apertura, poi inversione confermata"
FONTE_POST = ("Studio ICT-STUDIO judas-swing.md; sessioni-amd-market-bias.md; "
              "REGOLE-OPERATIVE.md (Judas Swing)")
TETTO_MS = 30.0
FINESTRA_BARRE = 1500        # un giorno intero di M1 (1440) con margine
MAX_OGGETTI = 4             # al massimo due direzioni per due giorni
INCREMENTALE = True

FINESTRA_DA = "05:00"        # UTC — vedi IPOTESI sul fuso nel docstring
FINESTRA_A = "10:00"         # UTC
MAX_BARRE_CONFERMA = 5       # quante barre aspetto la conferma dell'inversione
TOLL_PIP = 0.5               # penetrazione minima del livello, in pip


def calcola(stato: Contesto) -> list[dict]:
    """Judas swing rialzista/ribassista: sweep dell'estremo del giorno + inversione."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    toll = TOLL_PIP * stato.pip
    giorni: dict[int, list[dict]] = {}
    for c in coda:
        giorni.setdefault(giorno_utc(int(c["t"])), []).append(c)
    out: list[dict] = []
    for gg in sorted(giorni):
        barre_gg = giorni[gg]
        inizio, fine = finestra_giorno(gg, FINESTRA_DA, FINESTRA_A)
        prima = [c for c in barre_gg if int(c["t"]) < inizio]
        dentro = [c for c in barre_gg if inizio <= int(c["t"]) < fine]
        if not prima or not dentro:
            continue  # senza minimo/massimo del giorno già formato non c'e' tradimento da misurare
        low_giorno = min(float(c["l"]) for c in prima)
        high_giorno = max(float(c["h"]) for c in prima)
        for i, c in enumerate(dentro):
            t_barra = int(c["t"])
            # ── Judas rialzista: spazza sotto il minimo del giorno ──
            if float(c["l"]) < low_giorno - toll:
                conferma = _conferma_sopra(dentro, i, MAX_BARRE_CONFERMA)
                if conferma is not None:
                    out.append(oggetto(
                        NOME, stato.timeframe, iso(t_barra),
                        low_giorno, float(conferma["c"]),
                        (f"Judas rialzista: sweep del minimo del giorno {low_giorno:.5f} "
                         f"(penetrato {low_giorno - float(c['l']):.5f}), inversione confermata a "
                         f"{float(conferma['c']):.5f}"),
                        "alta", FONTE_POST,
                        direzione=1, tipo_judas="rialzista",
                        livello_spazzato=low_giorno, wick_min=float(c["l"]),
                        conferma_utc=iso(int(conferma["t"])),
                    ))
                    break
            # ── Judas ribassista: spazza sopra il massimo del giorno ──
            if float(c["h"]) > high_giorno + toll:
                conferma = _conferma_sotto(dentro, i, MAX_BARRE_CONFERMA)
                if conferma is not None:
                    out.append(oggetto(
                        NOME, stato.timeframe, iso(t_barra),
                        high_giorno, float(conferma["c"]),
                        (f"Judas ribassista: sweep del massimo del giorno {high_giorno:.5f} "
                         f"(penetrato {float(c['h']) - high_giorno:.5f}), inversione confermata a "
                         f"{float(conferma['c']):.5f}"),
                        "alta", FONTE_POST,
                        direzione=-1, tipo_judas="ribassista",
                        livello_spazzato=high_giorno, wick_max=float(c["h"]),
                        conferma_utc=iso(int(conferma["t"])),
                    ))
                    break
    return limita(out, MAX_OGGETTI)


def _conferma_sopra(barre: list[dict], i: int, quante: int) -> Optional[dict]:
    """Prima barra dopo la i che chiude sopra il corpo della barra dello sweep."""
    corpo = max(float(barre[i]["o"]), float(barre[i]["c"]))
    for j in range(i + 1, min(i + 1 + quante, len(barre))):
        if float(barre[j]["c"]) > corpo:
            return barre[j]
    return None


def _conferma_sotto(barre: list[dict], i: int, quante: int) -> Optional[dict]:
    """Prima barra dopo la i che chiude sotto il corpo della barra dello sweep."""
    corpo = min(float(barre[i]["o"]), float(barre[i]["c"]))
    for j in range(i + 1, min(i + 1 + quante, len(barre))):
        if float(barre[j]["c"]) < corpo:
            return barre[j]
    return None