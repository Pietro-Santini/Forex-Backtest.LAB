"""Bias giornaliero operativo da struttura + PDH/PDL + premium/discount.

REGOLA IN PAROLE SEMPLICI
Il bias giornaliero (long/short/neutro) si ricava combinando:
- struttura recente: ultimo BOS/CHoCH (direzione del mercato);
- posizione rispetto a PDH/PDL: sopra PDH = forza, sotto PDL = debolezza, dentro = neutro;
- zona premium/discount del dealing range: comprare in discount, vendere in premium.

Se i segnali concordano -> bias chiaro. Se confliggono -> neutro.

Non e' un segnale di ingresso: e' il contesto (bias) per filtrare i setup.

FONTE
ICT: daily bias / directional bias da PD array matrix + premium/discount.
Riferimenti interni: dealing-range-pd-array-matrix.md, REGOLE-OPERATIVE.md.
"""

from __future__ import annotations

from ._base import Contesto, iso, limita, oggetto

# --- attivazione e parametri ---
ATTIVO = True
NOME = "daily_bias"
FAMIGLIA = "contesto"
DESCRIZIONE = "Bias giornaliero operativo (long/short/neutro) da struttura + PDH/PDL + premium/discount"
FONTE_POST = "Studio ICT-STUDIO dealing-range-pd-array-matrix.md / premium-discount (daily bias)"
TETTO_MS = 10.0
FINESTRA_BARRE = 300
MAX_OGGETTI = 2
INCREMENTALE = True


def calcola(stato: Contesto) -> list[dict]:
    """Calcola bias giornaliero operativo."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    if len(coda) < 5:
        return []
    prezzo = float(coda[-1]["c"])
    ts = iso(int(coda[-1]["t"]))

    pdh, pdl, pdh_pdl_fonte = _pdh_pdl(stato)
    prezzo_vs = _posizione_vs_pdh_pdl(prezzo, pdh, pdl)

    zona_pd, eq, pd_fonte = _zona_premium_discount(stato, prezzo)

    ultima_struttura, dir_struttura, struttura_utc = _ultima_struttura(stato)

    score, segnali = _score(dir_struttura, prezzo_vs, zona_pd)
    if score >= 2:
        bias = "long"
        confidenza = "alta" if score == 3 else "media"
    elif score <= -2:
        bias = "short"
        confidenza = "alta" if score == -3 else "media"
    else:
        bias = "neutro"
        confidenza = "bassa"

    motivo = (
        f"Bias {bias} (score {score:+d}): struttura={ultima_struttura}({dir_struttura:+d}), "
        f"prezzo_vs_pdh_pdl={prezzo_vs}, zona_premium_discount={zona_pd}, prezzo={prezzo:.5f}"
    )
    if pdh is not None and pdl is not None:
        motivo += f", PDH={pdh:.5f} PDL={pdl:.5f}"

    out = [oggetto(
        NOME, stato.timeframe, ts,
        pdl if pdl is not None else prezzo,
        pdh if pdh is not None else prezzo,
        motivo,
        confidenza,
        FONTE_POST,
        bias=bias,
        prezzo_vs_pdh_pdl=prezzo_vs,
        zona_premium_discount=zona_pd,
        ultima_struttura=ultima_struttura,
        ultima_struttura_utc=struttura_utc,
        direzione_struttura=dir_struttura,
        confidenza_score=score,
        prezzo=prezzo,
        pdh=pdh,
        pdl=pdl,
        equilibrio=eq,
        segnali=segnali,
        fonti={"pdh_pdl": pdh_pdl_fonte, "premium_discount": pd_fonte},
    )]
    return limita(out, MAX_OGGETTI)


def _pdh_pdl(stato: Contesto) -> tuple[float | None, float | None, str]:
    oggetti = sorted(stato.oggetti("prev_day_high_low"), key=lambda o: str(o.get("barra_utc") or ""))
    if not oggetti:
        return None, None, ""
    o = oggetti[-1]
    pdh = o.get("high", o.get("prezzo_b"))
    pdl = o.get("low", o.get("prezzo_a"))
    return (_f(pdh), _f(pdl), str(o.get("giorno") or o.get("barra_utc") or ""))


def _f(v):
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def _posizione_vs_pdh_pdl(prezzo: float, pdh: float | None, pdl: float | None) -> str:
    if pdh is None or pdl is None:
        return "sconosciuto"
    if prezzo > pdh:
        return "above_pdh"
    if prezzo < pdl:
        return "below_pdl"
    return "inside"


def _zona_premium_discount(stato: Contesto, prezzo: float) -> tuple[str, float | None, str]:
    # preferisci premium_discount esplicito
    pd = sorted(stato.oggetti("premium_discount"), key=lambda o: str(o.get("barra_utc") or ""))
    if pd:
        o = pd[-1]
        zona = str(o.get("zona") or "")
        eq = _f(o.get("equilibrio"))
        if not zona and eq is not None:
            zona = "premium" if prezzo > eq else "discount" if prezzo < eq else "equilibrio"
        return (zona or "sconosciuto", eq, "premium_discount")
    dr = sorted(stato.oggetti("dealing_range"), key=lambda o: str(o.get("barra_utc") or ""))
    if dr:
        o = dr[-1]
        lato = str(o.get("lato") or "")
        eq = _f(o.get("equilibrio"))
        if not lato and eq is not None:
            lato = "premium" if prezzo > eq else "discount" if prezzo < eq else "equilibrio"
        return (lato or "sconosciuto", eq, "dealing_range")
    return ("sconosciuto", None, "")


def _ultima_struttura(stato: Contesto) -> tuple[str, int, str | None]:
    eventi = []
    for nome in ("bos", "choch"):
        for o in stato.oggetti(nome):
            eventi.append((str(o.get("barra_utc") or ""), nome, int(o.get("direzione", 0) or 0)))
    if not eventi:
        return "nessuna", 0, None
    eventi.sort(key=lambda x: x[0])
    ts, nome, direzione = eventi[-1]
    label = f"{nome}_{'long' if direzione == 1 else 'short' if direzione == -1 else 'nd'}"
    return label, direzione, ts


def _score(dir_struttura: int, prezzo_vs: str, zona_pd: str) -> tuple[int, dict]:
    segnali: dict[str, int] = {}

    if dir_struttura == 1:
        segnali["struttura"] = 1
    elif dir_struttura == -1:
        segnali["struttura"] = -1
    else:
        segnali["struttura"] = 0

    if prezzo_vs == "above_pdh":
        segnali["pdh_pdl"] = 1
    elif prezzo_vs == "below_pdl":
        segnali["pdh_pdl"] = -1
    else:
        segnali["pdh_pdl"] = 0  # inside/sconosciuto

    # in premium conviene cercare short, in discount long (bias operativo)
    if zona_pd == "discount":
        segnali["premium_discount"] = 1
    elif zona_pd == "premium":
        segnali["premium_discount"] = -1
    else:
        segnali["premium_discount"] = 0

    return sum(segnali.values()), segnali
