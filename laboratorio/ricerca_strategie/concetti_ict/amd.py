"""AMD — Accumulation, Manipulation, Distribution (il ciclo Power of Three).

REGOLA IN PAROLE SEMPLICI
Tre fasi, nell'ordine, sempre le stesse:
1. ACCUMULAZIONE — il prezzo si mette in un range stretto e ci resta (costruisce
   liquidità sopra e sotto: gli stop di chi è within e gli ordini di chi aspetta);
2. MANIPOLAZIONE — il prezzo esce dal range spazzando uno dei due lati. Sembra un
   breakout vero, è una trappola;
3. DISTRIBUZIONE — il prezzo prende la direzione OPPOSTA a quella appena spazzata
   con un movimento deciso (displacement). Quello è il movimento vero.

Il motore ha già le costanti di questo modello (ACC_MULT, N_ACC, dichiarate
"ampiezza accumulazione AMD") ma nessun rilevatore che le usi: misurato, nei file
per asset non esiste nessun oggetto AMD. Questo modulo è quel rilevatore.

FONTE
cervello/ICT-STUDIO/sessioni-amd-market-bias.md (ciclo AMD sulle sessioni);
cervello/ICT-STUDIO/amdx-model-quattro-fasi.md (Q1-Q4, con Distribuzione ed
Espansione separate); cervello/ICT-STUDIO/amd-crt-tre-fasi.md (AMD su una singola
candela di riferimento); sintesi in REGOLE-OPERATIVE.md.
"""

from __future__ import annotations

from ._base import Contesto, iso, limita, oggetto, range_mediano

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "amd"
FAMIGLIA = "cicli"
DESCRIZIONE = "range di accumulazione, sweep di un lato (manipolazione), displacement opposto (distribuzione)"
FONTE_POST = ("Studio ICT-STUDIO sessioni-amd-market-bias.md; amdx-model-quattro-fasi.md; "
              "amd-crt-tre-fasi.md; REGOLE-OPERATIVE.md (Modello AMD/AMDX a fasi)")
TETTO_MS = 25.0
FINESTRA_BARRE = 80          # accumulazione + manipolazione + distribuzione
MAX_OGGETTI = 4
INCREMENTALE = True

N_ACC = 20                   # barre della fase di accumulazione (stessa costante del motore)
ACC_MULT = 3.0               # il range è "stretto" se la sua ampiezza sta entro 3 × la mediana
MAX_BARRE_DISTRIBUZIONE = 6  # quante barre aspetto il displacement dopo la manipolazione
DISP_MULT = 1.8              # displacement = 1.8 × ampiezza mediana (stessa costante del motore)
TOLL_PIP = 0.5               # penetrazione minima oltre il bordo del range, in pip


def calcola(stato: Contesto) -> list[dict]:
    """Ultimo ciclo AMD completato dentro la finestra di lavoro (il piu' recente)."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    tol = TOLL_PIP * stato.pip
    n = len(coda)
    if n < N_ACC + 3:
        return []
    out: list[dict] = []
    # scandisco da destra a sinistra: mi interessa il ciclo più recente
    for fine_acc in range(n - 3, N_ACC - 1, -1):
        acc = coda[fine_acc - N_ACC:fine_acc]
        acc_alto = max(float(c["h"]) for c in acc)
        acc_basso = min(float(c["l"]) for c in acc)
        ampiezza = acc_alto - acc_basso
        mediana = range_mediano(acc, len(acc))
        if mediana <= 0 or ampiezza > ACC_MULT * mediana:
            continue  # non è un range stretto: è un trend, non un'accumulazione
        manipolazione = None
        indice_manip = -1
        direzione = 0
        for i in range(fine_acc, min(fine_acc + MAX_BARRE_DISTRIBUZIONE, n)):
            c = coda[i]
            if float(c["h"]) > acc_alto + tol:
                manipolazione, indice_manip, direzione = c, i, -1   # sweep sopra → distribuzione al ribasso
                break
            if float(c["l"]) < acc_basso - tol:
                manipolazione, indice_manip, direzione = c, i, 1    # sweep sotto → distribuzione al rialzo
                break
        if manipolazione is None:
            continue
        # distribuzione: displacement che chiude oltre il bordo opposto del range
        for j in range(indice_manip + 1, min(indice_manip + 1 + MAX_BARRE_DISTRIBUZIONE, n)):
            c = coda[j]
            rng = float(c["h"]) - float(c["l"])
            if rng < DISP_MULT * mediana:
                continue
            if direzione == -1 and float(c["c"]) < acc_basso:
                out.append(_oggetto(stato, acc, manipolazione, c, direzione,
                                    acc_alto, acc_basso, rng, mediana))
                return out
            if direzione == 1 and float(c["c"]) > acc_alto:
                out.append(_oggetto(stato, acc, manipolazione, c, direzione,
                                    acc_alto, acc_basso, rng, mediana))
                return out
    return out


def _oggetto(stato, acc, manipolazione, distribuzione, direzione,
             acc_alto, acc_basso, rng, mediana) -> dict:
    t_acc = int(acc[0]["t"])
    t_man = int(manipolazione["t"])
    t_dis = int(distribuzione["t"])
    return oggetto(
        NOME, stato.timeframe, iso(t_dis),
        acc_basso, acc_alto,
        (f"AMD {'ribassista' if direzione == -1 else 'rialzista'}: accumulazione "
         f"{iso(t_acc)} [{acc_basso:.5f}-{acc_alto:.5f}], manipolazione {iso(t_man)} "
         f"({'sopra' if direzione == -1 else 'sotto'} il range), distribuzione "
         f"{iso(t_dis)} con displacement {rng:.5f} > {DISP_MULT} × {mediana:.5f}"),
        "alta", FONTE_POST,
        direzione=direzione,
        fase_accumulazione_utc=iso(t_acc), accumulazione_basso=acc_basso,
        accumulazione_alto=acc_alto,
        fase_manipolazione_utc=iso(t_man),
        wick_manipolazione=(float(manipolazione["h"]) if direzione == -1
                            else float(manipolazione["l"])),
        fase_distribuzione_utc=iso(t_dis), range_distribuzione=rng,
        soglia_displacement=DISP_MULT * mediana,
    )