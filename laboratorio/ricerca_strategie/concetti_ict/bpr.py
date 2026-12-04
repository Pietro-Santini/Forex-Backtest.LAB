"""BPR — Balanced Price Range: due FVG opposti che si sovrappongono.

REGOLA IN PAROLE SEMPLICI
Un Fair Value Gap è uno squilibrio lasciato da un movimento deciso. Il BPR è la
fascia di prezzo dove uno squilibrio rialzista e uno ribassista si sovrappongono:
dentro quella fascia il prezzo ha lasciato vuoto da ENTRAMBI i lati, quindi è la
zona più "bilanciata" e più reattiva. Operativamente: prendo gli FVG (e gli IFVG,
che sono FVG che hanno capovolto ruolo), e per ogni coppia di versi opposti
verifico se condividono un pezzo di prezzo e se sono vicini nel tempo. Il pezzo
condiviso è il BPR.

FONTE
cervello/ICT-STUDIO/bpr-balanced-price-range.md ("BPR è l'area dove un FVG
rialzista e uno ribassista si sovrappongono... Si verifica quando un IFVG e un FVG
si allineano nella stessa regione di prezzo"); sintesi in REGOLE-OPERATIVE.md
("BPR: sovrapposizione FVG+IFVG").

IPOTESI DICHIARATA — LA ZONA DELL'IFVG
Gli oggetti ifvg prodotti dal motore oggi non conservano i due bordi del gap
originale (hanno prezzo_a = bordo del gap e prezzo_b = chiusura di riconquista).
Qui l'intervallo di un IFVG è ricostruito per approssimazione dai due campi che
ci sono, ed è dichiarato nell'oggetto con `ifvg_approssimato: true`. È un
approssimazione in eccesso (la zona così ottenuta contiene il gap), non una
misura esatta.
"""

from __future__ import annotations

from ._base import Contesto, intervallo, iso, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "bpr"
FAMIGLIA = "zone"
DESCRIZIONE = "fascia di prezzo dove un FVG rialzista e uno ribassista (o un IFVG) si sovrappongono"
FONTE_POST = ("Studio ICT-STUDIO bpr-balanced-price-range.md; "
              "REGOLE-OPERATIVE.md (BPR)")
TETTO_MS = 25.0
FINESTRA_BARRE = 200
MAX_OGGETTI = 6
INCREMENTALE = True

MAX_SQUILIBRI_PER_VERSO = 12   # quanti FVG/IFVG per direzione metto a confronto
MAX_BARRE_DISTANZA = 25        # quanto possono essere lontani nel tempo i due squilibri
MIN_ALTEZZA_PIP = 0.2          # sotto questa altezza la sovrapposizione è trascurabile


def calcola(stato: Contesto) -> list[dict]:
    """Sovrapposizioni fra FVG (e IFVG) di verso opposto nella finestra recente."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    if len(coda) < 5:
        return []
    t_min = int(coda[0]["t"])
    rialzisti = _squilibri(stato, "fvg", 1, t_min, MAX_SQUILIBRI_PER_VERSO)
    rialzisti += _squilibri(stato, "ifvg", 1, t_min, MAX_SQUILIBRI_PER_VERSO)
    ribassisti = _squilibri(stato, "fvg", -1, t_min, MAX_SQUILIBRI_PER_VERSO)
    ribassisti += _squilibri(stato, "ifvg", -1, t_min, MAX_SQUILIBRI_PER_VERSO)
    out: list[dict] = []
    for a in rialzisti:
        for b in ribassisti:
            if abs(a["indice"] - b["indice"]) > MAX_BARRE_DISTANZA:
                continue
            basso = max(a["basso"], b["basso"])
            alto = min(a["alto"], b["alto"])
            if alto - basso < MIN_ALTEZZA_PIP * stato.pip:
                continue  # si sfiorano, non si sovrappongono
            approssimato = a["approssimato"] or b["approssimato"]
            # MISURATO (4 dicembre): l'istante si rileggeva da `coda` con l'indice
            # ASSOLUTO della serie, quindi IndexError con la M1 da 2000 barre del ciclo
            # vero (l'indice assoluto è fuori dalla finestra di lavoro). Ora arriva
            # dall'oggetto, senza toccare la coda.
            out.append(oggetto(
                NOME, stato.timeframe, a["utc"],
                basso, alto,
                (f"BPR {basso:.5f}-{alto:.5f}: {a['nome']} rialzista e {b['nome']} "
                 f"ribassista sovrapposti fra {a['utc']} e {b['utc']}"),
                "media", FONTE_POST,
                direzione=0,  # zona bilanciata: la direzione la dà il contesto premium/discount
                fvg_rialzista_utc=a["utc"], fvg_ribassista_utc=b["utc"],
                altezza=alto - basso, ifvg_approssimato=approssimato,
            ))
    return limita(out, MAX_OGGETTI)


def _squilibri(stato, nome: str, direzione: int, t_min: int,
               quanti: int) -> list[dict]:
    """FVG/IFVG di una direzione dentro la finestra, nei `quanti` piu' recenti."""
    trovati = []
    for o in stato.oggetti(nome):
        if int(o.get("direzione", 0) or 0) != direzione:
            continue
        indice = stato.indice_da_utc(str(o.get("barra_utc") or ""))
        if indice is None or int(stato.candele[indice]["t"]) < t_min:
            continue
        basso, alto = intervallo(o)
        if alto <= basso:
            continue
        trovati.append({
            "nome": nome, "indice": indice, "basso": basso, "alto": alto,
            "utc": str(o.get("barra_utc")), "approssimato": nome == "ifvg",
        })
    trovati.sort(key=lambda x: x["indice"])
    return trovati[-quanti:]