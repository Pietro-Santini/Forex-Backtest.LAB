"""A4 — Modulo decisionale condiviso (live + backtest).

Una sola implementazione delle regole di decisione, usata sia dall'esecutore live
che dal backtest. Nessuna duplicazione di logica.

Funzioni pure, nessun side effect, nessun I/O.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

Decisione = Literal["APRI", "NON_APRIRE", "ATTENDI"]


@dataclass(frozen=True)
class GuardiaStop:
    ok: bool
    motivo: str = ""
    distanza_pip: float | None = None
    minimo_pip: float | None = None


@dataclass(frozen=True)
class GuardiaRR:
    ok: bool
    motivo: str = ""
    rr_calcolato: float | None = None
    minimo_rr: float | None = None


@dataclass(frozen=True)
class Confidenza:
    ok: bool
    punteggio: float | None = None
    soglia: float | None = None
    motivo: str = ""


@dataclass(frozen=True)
class News:
    blocca: bool
    motivo: str = ""
    evento: str | None = None
    finestra_minuti: int | None = None


@dataclass(frozen=True)
class Contesto:
    dati_ok: bool | None = None
    sessione_ok: bool | None = None
    spread_ok: bool | None = None
    motivo: str = ""


def valida_apertura(
    *,
    guardia_stop: GuardiaStop | dict | None,
    guardia_rr: GuardiaRR | dict | None,
    confidenza: Confidenza | dict | None,
    news: News | dict | None,
    contesto: Contesto | dict | None,
) -> tuple[Decisione, str, list[str]]:
    """
    Funzione decisionale UNICA.

    Ritorna: (decisione, motivo_principale, motivi_dettagliati)
    decisione in {"APRI", "NON_APRIRE", "ATTENDI"}
    """
    # Normalizza input dict -> dataclass
    def _to_dc(obj, cls):
        if obj is None:
            return None
        if isinstance(obj, cls):
            return obj
        if isinstance(obj, dict):
            return cls(**obj)
        return None

    gs = _to_dc(guardia_stop, GuardiaStop)
    gr = _to_dc(guardia_rr, GuardiaRR)
    cf = _to_dc(confidenza, Confidenza)
    nw = _to_dc(news, News)
    cx = _to_dc(contesto, Contesto)

    motivi_blocco: list[str] = []
    motivi_attesa: list[str] = []

    # 1. Dati/Contesto mancanti -> ATTENDI (non bloccante definitivo)
    if cx is not None:
        if cx.dati_ok is False:
            motivi_attesa.append(cx.motivo or "dati insufficienti")
        if cx.sessione_ok is False:
            motivi_attesa.append(cx.motivo or "fuori sessione")
        if cx.spread_ok is False:
            motivi_blocco.append(cx.motivo or "spread non accettabile")

    # 2. Blocchi duri -> NON_APRIRE
    if gs is not None and not gs.ok:
        motivi_blocco.append(gs.motivo or "stop non valido")
    if gr is not None and not gr.ok:
        motivi_blocco.append(gr.motivo or "RR non valido")
    if cf is not None and not cf.ok:
        motivi_blocco.append(cf.motivo or "confidenza sotto soglia")
    if nw is not None and nw.blocca:
        motivi_blocco.append(nw.motivo or "news ad alto impatto")

    # 3. Priorità: BLOCCO > ATTESA
    if motivi_blocco:
        return "NON_APRIRE", "bloccato: " + "; ".join(motivi_blocco), motivi_blocco
    if motivi_attesa:
        return "ATTENDI", "attesa: " + "; ".join(motivi_attesa), motivi_attesa

    # 4. Input essenziali mancanti -> ATTENDI (meglio non aprire alla cieca)
    essenziali_mancanti = []
    if gs is None:
        essenziali_mancanti.append("guardia_stop mancante")
    if gr is None:
        essenziali_mancanti.append("guardia_rr mancante")
    if essenziali_mancanti:
        return "ATTENDI", "attesa: " + "; ".join(essenziali_mancanti), essenziali_mancanti

    return "APRI", "controlli superati", []


# --- Helper per costruire gli input da dati grezzi (live/backtest) ---

def guardia_stop_da_dati(
    distanza_stop_prezzo: float | None,
    spread_prezzo: float | None,
    asset: str,
    timeframe: str | None,
    cambi: float | dict | None,
    quota_atr: float = 0.10,
) -> GuardiaStop:
    """Calcola guardia stop usando costi_uscita + ATR (fallback se modulo non dispo)."""
    if not isinstance(distanza_stop_prezzo, (int, float)) or distanza_stop_prezzo <= 0:
        return GuardiaStop(ok=False, motivo="distanza stop mancante/non positiva")
    if not isinstance(spread_prezzo, (int, float)) or spread_prezzo < 0:
        return GuardiaStop(ok=False, motivo="spread mancante/non valido")

    # Tenta import costi_uscita
    try:
        from laboratorio.ricerca_strategie.costi_uscita import distanza_pareggio_netto, atr_mediano
        comm = distanza_pareggio_netto(asset, cambi)
        atr = atr_mediano(asset, timeframe)
    except Exception:
        comm = None
        atr = None

    if comm is None:
        return GuardiaStop(ok=False, motivo=f"commissione/asset non noto per {asset}")
    if atr is None:
        return GuardiaStop(ok=False, motivo=f"ATR non disponibile per {asset} {timeframe}")

    atr_quota = max(0.0, float(quota_atr)) * float(atr)
    minimo = float(spread_prezzo) + float(comm) + atr_quota

    if float(distanza_stop_prezzo) + 1e-12 < minimo:
        return GuardiaStop(
            ok=False,
            motivo=f"stop sotto minimo dinamico ({distanza_stop_prezzo:.5f} < {minimo:.5f})",
            distanza_pip=distanza_stop_prezzo,
            minimo_pip=minimo,
        )
    return GuardiaStop(
        ok=True,
        motivo="stop sopra minimo dinamico",
        distanza_pip=distanza_stop_prezzo,
        minimo_pip=minimo,
    )


def guardia_rr_da_dati(
    rr_calcolato: float | None,
    minimo_rr: float = 1.0,
) -> GuardiaRR:
    if not isinstance(rr_calcolato, (int, float)) or rr_calcolato <= 0:
        return GuardiaRR(ok=False, motivo="RR non calcolabile/non positivo", rr_calcolato=rr_calcolato, minimo_rr=minimo_rr)
    if rr_calcolato < minimo_rr:
        return GuardiaRR(ok=False, motivo=f"RR {rr_calcolato:.2f} < minimo {minimo_rr:.2f}", rr_calcolato=rr_calcolato, minimo_rr=minimo_rr)
    return GuardiaRR(ok=True, motivo="RR ok", rr_calcolato=rr_calcolato, minimo_rr=minimo_rr)


def confidenza_da_dati(
    punteggio: float | None,
    soglia: float = 50.0,
) -> Confidenza:
    if punteggio is None:
        return Confidenza(ok=False, motivo="confidenza non dichiarata", punteggio=None, soglia=soglia)
    try:
        p = float(punteggio)
        s = float(soglia)
        ok = p >= s
        return Confidenza(
            ok=ok,
            motivo=f"confidenza {p:.1f} {'>=' if ok else '<'} soglia {s:.1f}",
            punteggio=p,
            soglia=s,
        )
    except Exception:
        return Confidenza(ok=False, motivo="confidenza non numerica", punteggio=punteggio, soglia=soglia)


def news_da_dati(
    evento_bloccante: dict | None,
    motivo: str = "",
) -> News:
    blocca = evento_bloccante is not None
    return News(
        blocca=blocca,
        motivo=motivo or (str(evento_bloccante) if blocca else ""),
        evento=str(evento_bloccante.get("nome")) if isinstance(evento_bloccante, dict) else None,
    )


def contesto_da_dati(
    dati_ok: bool | None = None,
    sessione_ok: bool | None = None,
    spread_ok: bool | None = None,
    motivo: str = "",
) -> Contesto:
    return Contesto(
        dati_ok=dati_ok,
        sessione_ok=sessione_ok,
        spread_ok=spread_ok,
        motivo=motivo,
    )
