"""Filtro ingresso A1+A2 — sweep BSL/SSL obbligatorio, BOS casuale vietato.

REGOLA IN PAROLE SEMPLICI
A1: non si entra "a caso" su un BOS. Prima deve esserci una presa di liquidita'
    (liquidity sweep su BSL/SSL: wick oltre il livello e chiusura dentro).
A2: un BOS/MSS senza liquidity hunt precedente e' spesso una trappola.
    Quindi il BOS da solo NON e' un candidato ingresso valido.

FONTE
- cervello/ICT-STUDIO/ocr/DSAXQ7tkk0W-ssl-bsl-liquidity-grab-entry-module.md
  ("NEVER ENTER WITHOUT A LIQUIDITY GRAB"; ingresso dopo sweep + MSS + FVG).
- cervello/ICT-STUDIO/DR4TigNkjkr-how-to-avoid-a-fakeout.md / nota consolidata
  ("Avoid random BOS entries. The market makers love it!").
- cervello/ICT-STUDIO/liquidity-hunt-before-bos.md
  ("liquidity is hunted before the BOS"; "A BOS without a liquidity hunt? That's often a trap.").

COSA FA QUESTO MODULO
Non inventa trade. Etichetta i BOS/CHoCH esistenti:
- se c'e' uno sweep precedente nella finestra -> emette oggetto `a1_sweep_prima_di_bos` (contesto ok)
- se NON c'e' sweep precedente -> emette oggetto `a2_bos_senza_sweep` (blocco ingresso / trappola)
Gli oggetti sono tracciabili (fonte_post, barra_utc, prezzi, motivo).
"""

from __future__ import annotations

from ._base import Contesto, limita, oggetto

ATTIVO = True
NOME = "filtro_a1_a2"
FAMIGLIA = "filtro_ingresso"
DESCRIZIONE = "A1 sweep BSL/SSL obbligatorio + A2 divieto BOS senza liquidity hunt"
FONTE_POST = (
    "DSAXQ7tkk0W ssl-bsl-liquidity-grab-entry-module; "
    "DR4TigNkjkr-how-to-avoid-a-fakeout; DT0I-mLkuoI liquidity-hunt-before-bos"
)
TETTO_MS = 10.0
FINESTRA_BARRE = 400
MAX_OGGETTI = 20
INCREMENTALE = True

# Finestra massima (in barre) entro cui uno sweep deve precedere il BOS.
FINESTRA_SWEEP_BARRE = 60


def _indice_barra(candele: list[dict], t: int) -> int:
    # candele ordinate per tempo; cerca indice per timestamp esatto o piu vicino precedente
    for i, c in enumerate(candele):
        if int(c["t"]) == t:
            return i
    # fallback: ultima barra <= t
    idx = -1
    for i, c in enumerate(candele):
        if int(c["t"]) <= t:
            idx = i
        else:
            break
    return idx


def valuta_bos_rispetto_a_sweep(candele: list[dict], sweep: list[dict], bos: list[dict],
                                finestra_barre: int = FINESTRA_SWEEP_BARRE) -> list[dict]:
    """Ritorna valutazioni A1/A2 per ogni BOS/CHoCH.

    Regola comportamentale:
    - A2: se nessuno sweep e' avvenuto entro `finestra_barre` prima del BOS -> bloccato.
    - A1: se esiste sweep precedente nella finestra -> candidato (serve poi conferma ingresso).
    """
    out = []
    sweep_ts = sorted(int(s.get("t", 0)) for s in sweep if s.get("t"))
    for b in bos:
        t_bos = int(b.get("t", 0) or 0)
        if t_bos <= 0:
            continue
        i_bos = _indice_barra(candele, t_bos)
        if i_bos < 0:
            continue
        i_min = max(0, i_bos - finestra_barre)
        t_min = int(candele[i_min]["t"])
        sweep_precedenti = [t for t in sweep_ts if t_min <= t <= t_bos]
        direzione = b.get("direzione")
        nome_bos = b.get("nome", "bos")
        base = {
            "barra_utc": b.get("barra_utc"),
            "t": t_bos,
            "prezzo_a": b.get("prezzo_a"),
            "prezzo_b": b.get("prezzo_b"),
            "direzione": direzione,
            "bos_nome": nome_bos,
            "fonte_post": FONTE_POST,
        }
        if sweep_precedenti:
            out.append({
                **base,
                "nome": "a1_sweep_prima_di_bos",
                "bloccato": False,
                "motivo": (
                    f"{nome_bos} preceduto da {len(sweep_precedenti)} sweep entro {finestra_barre} barre: "
                    "A1 soddisfatto (sweep presente), A2 non viola."
                ),
                "confidenza": "media",
                "sweep_precedenti": len(sweep_precedenti),
                "ultimo_sweep_t": sweep_precedenti[-1],
            })
        else:
            out.append({
                **base,
                "nome": "a2_bos_senza_sweep",
                "bloccato": True,
                "motivo": (
                    f"{nome_bos} senza liquidity sweep precedente entro {finestra_barre} barre: "
                    "A2 blocca (BOS casuale/trappola senza hunt)."
                ),
                "confidenza": "alta",
                "sweep_precedenti": 0,
                "ultimo_sweep_t": None,
            })
    return out


def calcola(stato: Contesto) -> list[dict]:
    coda, _ = stato.coda(FINESTRA_BARRE)
    # usa oggetti gia' calcolati dal motore (sweep/bos/choch) dal base
    sweep = list(stato.base.get("liquidity_sweep", []))
    bos = list(stato.base.get("bos", [])) + list(stato.base.get("choch", []))
    if not bos:
        return []
    valutazioni = valuta_bos_rispetto_a_sweep(coda if coda else stato.candele, sweep, bos, FINESTRA_SWEEP_BARRE)
    out = []
    for v in valutazioni:
        out.append(oggetto(
            v["nome"], stato.timeframe, v["barra_utc"],
            float(v.get("prezzo_a") or 0), float(v.get("prezzo_b") or 0),
            v["motivo"], v["confidenza"], FONTE_POST,
            direzione=v.get("direzione"), bos_nome=v.get("bos_nome"),
            bloccato=v.get("bloccato"), sweep_precedenti=v.get("sweep_precedenti"),
            ultimo_sweep_t=v.get("ultimo_sweep_t"),
            regola="A1_sweep_obbligatorio+A2_no_bos_casuale",
        ))
    return limita(out, MAX_OGGETTI)
