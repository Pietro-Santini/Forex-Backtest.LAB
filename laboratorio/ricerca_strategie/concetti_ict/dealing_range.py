"""Dealing Range — il range di riferimento e la sua regola di rinnovo.

REGOLA IN PAROLE SEMPLICI
Un Dealing Range è l'intervallo fra due estremi (Old High e Old Low) dentro cui
vale la divisione premium (sopra il 50%) / discount (sotto il 50%). Il range NON è
fisso: si rinnova quando entrambi i lati di liquidità sono stati presi e il prezzo
mostra un displacement forte. Cioè: finche' la liquidità sopra e quella sotto sono
ancora li', il range vale; quando sono state consumate tutte e due e il prezzo è
uscito con decisione, il range vecchio è finito e ne nasce uno nuovo (quello
formato fra i due sweep).

Questo modulo produce due cose:
1. l'oggetto `dealing_range` corrente, con equilibrio e lato (premium/discount) —
   è il contenitore che dà senso agli altri oggetti dentro di lui;
2. l'oggetto `dealing_range` con `evento: "rinnovo"`, quando la regola di rinnovo
   scatta: usa gli sweep e gli displacement già calcolati dal motore, non li rifà.

Il motore ha già `premium_discount_detector()` (che oggi gira su una lookback fissa
di 200 barre); questo modulo aggiunge ciò che a quel pezzo manca: la regola di
RINNOVO, esplicita nella fonte e non codificata da nessuna parte.

FONTE
cervello/ICT-STUDIO/dealing-range-pd-array-matrix.md ("una volta che entrambi i
lati della liquidità sono stati presi e il prezzo mostra un displacement forte, si
forma un nuovo Dealing Range"; i sette PD Array per lato);
cervello/ICT-STUDIO/liquidity-premium-discount.md; sintesi in REGOLE-OPERATIVE.md.
"""

from __future__ import annotations

from ._base import Contesto, iso, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "dealing_range"
FAMIGLIA = "contesto"
DESCRIZIONE = "range di riferimento con equilibrio premium/discount e regola di rinnovo a due sweep"
FONTE_POST = ("Studio ICT-STUDIO dealing-range-pd-array-matrix.md; liquidity-premium-discount.md; "
              "REGOLE-OPERATIVE.md (Premium/Discount su dealing range)")
TETTO_MS = 30.0
FINESTRA_BARRE = 200         # stessa lookback del premium_discount del motore
MAX_OGGETTI = 3
INCREMENTALE = True

MAX_BARRE_TRA_SWEEP = 60     # i due lati devono essere presi entro questa distanza
MAX_BARRE_DOPO_SWEEP = 15    # quanto aspetto il displacement che conferma il rinnovo


def calcola(stato: Contesto) -> list[dict]:
    """Range corrente + eventuali rinnovi dentro la finestra dichiarata."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    if len(coda) < 5:
        return []
    alto = max(float(c["h"]) for c in coda)
    basso = min(float(c["l"]) for c in coda)
    eq = (alto + basso) / 2.0
    ultimo = float(coda[-1]["c"])
    lato = "premium" if ultimo > eq else "discount" if ultimo < eq else "equilibrio"
    out: list[dict] = [oggetto(
        NOME, stato.timeframe, iso(int(coda[-1]["t"])),
        basso, alto,
        (f"Dealing range {basso:.5f}-{alto:.5f}, equilibrio {eq:.5f}: "
         f"prezzo {ultimo:.5f} in {lato}"),
        "alta", FONTE_POST,
        evento="corrente", equilibrio=eq, prezzo_attuale=ultimo, lato=lato,
        old_high=alto, old_low=basso,
    )]
    for rinnovo in _rinnovi(stato, coda):
        out.append(rinnovo)
    return limita(out, MAX_OGGETTI)


def _rinnovi(stato: Contesto, coda: list[dict]) -> list[dict]:
    """Rinnovo: due sweep di lati opposti ravvicinati + displacement subito dopo."""
    t_min = int(coda[0]["t"])
    t_max = int(coda[-1]["t"])
    # MISURATO (4 dicembre) il difetto: `indice_da_utc` da' l'indice nella serie
    # COMPLETA, ma qui si affetta la CODA (le ultime FINESTRA_BARRE barre). Con una
    # serie lunga (2000 barre, M1 del ciclo vero) lo sweep cadeva dentro la coda per
    # ISTANTE ma il suo indice assoluto era >= len(coda): `coda[a:b+1]` restava vuota
    # e min() sollevava ValueError ("min() iterable argument is empty"). Converto
    # l'indice nella coda e scarto quello che per qualsiasi motivo ne esce.
    offset = len(stato.candele) - len(coda)
    sweep = []
    for o in stato.oggetti("liquidity_sweep"):
        utc = str(o.get("barra_utc") or "")
        if not (iso(t_min) <= utc <= iso(t_max)):
            continue
        indice = stato.indice_da_utc(utc)
        if indice is None:
            continue
        i_coda = indice - offset
        if not (0 <= i_coda < len(coda)):
            continue  # fuori dalla finestra di lavoro: non si puo' rinnovare il range
        tipo = str(o.get("tipo_sweep") or "")
        if tipo not in ("high_sweep", "low_sweep"):
            continue
        sweep.append({"tipo": tipo, "utc": utc, "indice": i_coda,
                      "livello": float(o.get("livello") or 0.0)})
    sweep.sort(key=lambda x: x["indice"])
    displacement = sorted(stato.oggetti("displacement"),
                          key=lambda o: str(o.get("barra_utc") or ""))
    out: list[dict] = []
    for k in range(len(sweep) - 1):
        a, b = sweep[k], sweep[k + 1]
        if a["tipo"] == b["tipo"]:
            continue  # due sweep dallo stesso lato non consumano i due lati
        if b["indice"] - a["indice"] > MAX_BARRE_TRA_SWEEP:
            continue
        # il displacement conferma: nella direzione opposta all'ultimo sweep
        direzione = -1 if b["tipo"] == "high_sweep" else 1
        t_da = b["utc"]
        conferma = None
        for o in displacement:
            if str(o.get("barra_utc") or "") < t_da:
                continue
            if int(o.get("direzione", 0) or 0) != direzione:
                continue
            indice = stato.indice_da_utc(str(o.get("barra_utc") or ""))
            i_dis = None if indice is None else indice - offset
            if i_dis is None or not (0 <= i_dis < len(coda)):
                continue  # displacement fuori dalla finestra: non conferma il rinnovo
            if i_dis - b["indice"] > MAX_BARRE_DOPO_SWEEP:
                continue
            conferma = o
            break
        if conferma is None:
            continue
        fra = coda[a["indice"]:b["indice"] + 1]
        nuovo_basso = min(float(c["l"]) for c in fra)
        nuovo_alto = max(float(c["h"]) for c in fra)
        out.append(oggetto(
            NOME, stato.timeframe, str(conferma.get("barra_utc")),
            nuovo_basso, nuovo_alto,
            (f"Dealing range RINNOVATO: presi i due lati ({a['tipo']} a "
             f"{a['livello']:.5f}, {b['tipo']} a {b['livello']:.5f}) e displacement "
             f"{'ribassista' if direzione == -1 else 'rialzista'} di conferma — nuovo range "
             f"{nuovo_basso:.5f}-{nuovo_alto:.5f}"),
            "alta", FONTE_POST,
            evento="rinnovo", equilibrio=(nuovo_alto + nuovo_basso) / 2.0,
            lato=("premium" if float(coda[-1]["c"]) > (nuovo_alto + nuovo_basso) / 2.0 else "discount"),
            old_high=nuovo_alto, old_low=nuovo_basso,
            sweep_precedente_utc=a["utc"], sweep_precedente_tipo=a["tipo"],
            sweep_utc=b["utc"], sweep_tipo=b["tipo"],
            displacement_utc=str(conferma.get("barra_utc")),
        ))
    return out