"""Agente 11 — famiglie di segnali per USDCAD / USDCHF / EURGBP (solo simulazione).

Il contratto e' quello del motore comune: `segnale(i, barre, contesto)` riceve
solo il passato fino alla barra `i` INCLUSO e restituisce None oppure
{"dir", "barra", "prezzo", "stop", "nota"}. Nessun futuro, nessun ordine.

Famiglie implementate:
  - liquidita  : sweep di equal highs/lows e IFVG (gap invalidato);
  - sessioni   : opening-range breakout nelle fasce UTC dichiarate;
  - profilo    : POC / VAH / VAL del giorno UTC precedente (TPO su close);
  - struttura  : BOS e pullback su swing confermati;
  - indicatori : SMA cross, breakout ATR, engulfing;
  - combo      : struttura + sessione, liquidita + profilo.

Gli orari UTC sono letti in sola lettura da `agente2_motore.py` (che li ha
a sua volta tratti da app.html `VP_IND_SESSIONS_DEFAULT` convertiti in UTC).
Lo stato incrementale sta in `contesto["cache"]`: non si copia mai l'intera
serie a ogni passo, come richiesto dal motore in modalita' live.
"""
from __future__ import annotations

import math
import os
import sys
from typing import Any, Callable

import numpy as np

PIP = 0.0001  # USDCAD, USDCHF, EURGBP: digits 5, pip 0,0001 (MANIFESTO-MULTIASSET)

# FONTE UNICA (punto 13 scaletta, 4 dicembre 2026): la tavola non è più riscritta
# qui (era la terza copia) ma importata da `sessioni_mercato.py`
# (`SESSIONI_RICERCA_UTC`), stessa sorgente del percorso live. Per un uso
# DST-aware: `sessioni_mercato.finestre_trading_utc(istante)`.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sessioni_mercato import SESSIONI_RICERCA_UTC as _SESSIONI_CANONICHE  # noqa: E402

SESSIONI_UTC = {k: _SESSIONI_CANONICHE[k] for k in (
    "sydney", "tokyo", "londra", "newyork", "overlap_londra_ny",
    "asia_00_07", "londra_07_12", "overlap_12_16", "ny_16_21", "ponte_13_21",
)}

FAMIGLIE = ("liquidita", "sessioni", "profilo", "struttura", "indicatori", "combo")

VARIANTI: dict[str, tuple[str, ...]] = {
    "liquidita": ("sweep", "ifvg"),
    "sessioni": ("londra", "newyork", "tokyo", "sydney", "overlap_londra_ny"),
    "profilo": ("vah_break", "val_retest", "poc_retest"),
    "struttura": ("bos_pullback", "bos_struttura"),
    "indicatori": ("sma_cross", "atr_break", "engulfing"),
    "combo": ("struttura_sessione", "liquidita_profilo"),
}

# Stop di riferimento in pip, usato solo per normalizzare il sizing in euro.
STOP_RIFERIMENTO_PIP = {
    "liquidita": 15.0,
    "sessioni": 25.0,
    "profilo": 20.0,
    "struttura": 50.0,
    "indicatori": 30.0,
    "combo": 30.0,
}


def in_sessione(ora: int, nome: str | None) -> bool:
    """Fascia UTC inclusiva a sinistra, esclusiva a destra; gestisce il ponte notte."""
    if nome is None:
        return True
    a, b = SESSIONI_UTC[nome]
    if a <= b:
        return a <= ora < b
    return ora >= a or ora < b


def _minuti_tf(tf: str) -> int:
    testo = str(tf).upper().lstrip("M")
    try:
        return max(1, int(testo))
    except ValueError:
        return 15


def aggiorna(contesto: dict, barre: dict) -> dict[str, list[float]]:
    """Costruisce il buffer incrementale delle osservazioni, solo passato.

    In replay aggiunge un'osservazione per barra del timeframe chiusa; in live
    aggiunge l'ultima candela M1 della barra in formazione. Il timestamp globale
    e' sempre disponibile e viene usato come chiave: nessun dato viene letto due
    volte e nessun dato futuro entra nel buffer.
    """
    cache = contesto["cache"]
    buf = cache.setdefault("buffer", {"t": [], "h": [], "l": [], "c": []})
    tbar = int(barre["t"][int(contesto["i"])])
    live = bool(contesto.get("in_formazione"))
    ts = tbar if not live else tbar + 60 * (len(barre["c"]) - 1)
    if buf["t"] and ts <= buf["t"][-1]:
        return buf
    h, l, c = float(barre["h"][-1]), float(barre["l"][-1]), float(barre["c"][-1])
    for chiave, valore in (("t", ts), ("h", h), ("l", l), ("c", c)):
        buf[chiave].append(valore)
    if len(buf["t"]) > 160:
        for chiave in buf:
            del buf[chiave][:-160]

    giorni = cache.setdefault("osservazioni_giornaliere", {})
    giorni.setdefault(ts // 86400, []).append((h, l, c))
    if len(giorni) > 4:
        for giorno in sorted(giorni)[:-4]:
            giorni.pop(giorno, None)
    return buf


def profilo_giorno_precedente(contesto: dict, numero_bin: int = 20) -> dict | None:
    """TPO sulle osservazioni del giorno UTC precedente: POC, VAH, VAL.

    Il profilo viene calcolato una sola volta per giorno e tenuto in cache.
    Non usa mai le osservazioni del giorno corrente.
    """
    cache = contesto["cache"]
    tbar = int(barre_t(contesto))
    giorno = tbar // 86400 - 1
    profili = cache.setdefault("profili", {})
    if giorno in profili:
        return profili[giorno]
    oss = cache.get("osservazioni_giornaliere", {}).get(giorno, [])
    if len(oss) < 30:
        return None
    prezzi = [x[2] for x in oss]
    lo, hi = min(prezzi), max(prezzi)
    larghezza = hi - lo
    if larghezza <= 0 or not math.isfinite(larghezza):
        return None
    bins = [0] * numero_bin
    for prezzo in prezzi:
        indice = int((prezzo - lo) / larghezza * numero_bin)
        bins[min(numero_bin - 1, max(0, indice))] += 1
    centro = max(range(numero_bin), key=lambda k: bins[k])
    poc = lo + (centro + 0.5) * larghezza / numero_bin
    obiettivo = 0.70 * sum(bins)
    accumulato = bins[centro]
    sinistra = destra = centro
    while accumulato < obiettivo and (sinistra > 0 or destra < numero_bin - 1):
        a = bins[sinistra - 1] if sinistra > 0 else -1
        d = bins[destra + 1] if destra < numero_bin - 1 else -1
        if d >= a and destra < numero_bin - 1:
            destra += 1
            accumulato += bins[destra]
        elif sinistra > 0:
            sinistra -= 1
            accumulato += bins[sinistra]
        else:
            break
    profilo = {
        "poc": poc,
        "val": lo + sinistra * larghezza / numero_bin,
        "vah": lo + (destra + 1) * larghezza / numero_bin,
        "low": lo,
        "high": hi,
        "osservazioni": len(oss),
    }
    profili[giorno] = profilo
    if len(profili) > 4:
        for vecchio in sorted(profili)[:-4]:
            profili.pop(vecchio, None)
    return profilo


def barre_t(contesto: dict) -> int:
    return int(contesto["cache"]["buffer"]["t"][-1])


def _attr(buf: dict, periodo: int = 20) -> float:
    n = min(periodo, len(buf["c"]))
    if n < 2:
        return 0.0
    valori = [buf["h"][i] - buf["l"][i] for i in range(len(buf["h"]) - n, len(buf["h"]))]
    return float(np.mean(valori))


def _esito(direzione: int, prezzo: float, stop: float, nota: str,
           i: int, contesto: dict, cooldown: int = 3) -> dict | None:
    """Filtri comuni: cooldown, distanza minima dello stop e lato corretto."""
    cache = contesto["cache"]
    ultimo = cache.get("ultimo_segnale", -10**9)
    if int(i) - ultimo < cooldown:
        return None
    if not (math.isfinite(prezzo) and prezzo > 0 and math.isfinite(stop) and stop > 0):
        return None
    if (direzione == 1 and stop >= prezzo) or (direzione == -1 and stop <= prezzo):
        return None
    cache["ultimo_segnale"] = int(i)
    return {"dir": direzione, "barra": int(i), "prezzo": float(prezzo),
            "stop": float(stop), "nota": nota}


def fabbrica(famiglia: str, variante: str, opzioni: dict | None = None) -> Callable:
    """Restituisce `segnale(i, barre, contesto)` per una famiglia/variante."""
    if famiglia not in FAMIGLIE:
        raise ValueError(f"Famiglia sconosciuta: {famiglia}")
    if variante not in VARIANTI[famiglia]:
        raise ValueError(f"Variante {variante!r} non valida per {famiglia}")
    op = dict(opzioni or {})

    def segnale(i: int, barre: dict, contesto: dict):
        buf = aggiorna(contesto, barre)
        c, h, l = buf["c"], buf["h"], buf["l"]
        n = len(c)
        if n < 25:
            return None
        ts = buf["t"][-1]
        ora = (ts // 3600) % 24
        pip = float(op.get("pip", PIP))
        prezzo = float(c[-1])
        minuti = _minuti_tf(contesto.get("tf", "M15"))
        cooldown = int(op.get("cooldown", 3))
        sessione = op.get("sessione")

        if famiglia == "sessioni" and not in_sessione(ora, variante):
            return None
        if famiglia == "combo" and variante == "struttura_sessione":
            sessione = sessione or "overlap_londra_ny"
            if not in_sessione(ora, sessione):
                return None
        if sessione is not None and famiglia not in ("sessioni", "combo"):
            if not in_sessione(ora, sessione):
                return None

        # ---------------------------------------------------------- liquidita
        if famiglia == "liquidita":
            lookback = int(op.get("lookback", 20))
            if variante == "sweep":
                fine = n - 1
                inizio = max(0, fine - lookback)
                massimo = max(h[inizio:fine])
                minimo = min(l[inizio:fine])
                candela = max(h[-1] - l[-1], 0.2 * pip)
                if h[-1] > massimo and c[-1] < massimo:
                    stop = h[-1] + 0.25 * candela
                    return _esito(-1, prezzo, stop, "sweep_equal_highs", i, contesto, cooldown)
                if l[-1] < minimo and c[-1] > minimo:
                    stop = l[-1] - 0.25 * candela
                    return _esito(1, prezzo, stop, "sweep_equal_lows", i, contesto, cooldown)
                return None
            # IFVG: il gap viene colmato e la chiusura torna dall'altra parte.
            if h[-2] < l[-1] and c[-1] > h[-2]:
                stop = l[-1] - 0.3 * (h[-1] - l[-1])
                return _esito(1, prezzo, stop, "ifvg_rialzista", i, contesto, cooldown)
            if l[-2] > h[-1] and c[-1] < l[-2]:
                stop = h[-1] + 0.3 * (h[-1] - l[-1])
                return _esito(-1, prezzo, stop, "ifvg_ribassista", i, contesto, cooldown)
            return None

        # ----------------------------------------------------------- sessioni
        if famiglia == "sessioni":
            giorno = ts // 86400
            or_n = 15 if contesto.get("in_formazione") else max(3, 15 // minuti)
            chiave = (giorno, variante)
            stati = contesto["cache"].setdefault("sessioni", {})
            stato = stati.setdefault(chiave, {"n": 0, "high": -np.inf, "low": np.inf, "fatto": None})
            if stato["n"] < or_n:
                stato["high"] = max(stato["high"], h[-1])
                stato["low"] = min(stato["low"], l[-1])
                stato["n"] += 1
                return None
            if len(stati) > 8:
                for vecchio in sorted(stati)[:-8]:
                    stati.pop(vecchio, None)
            if stato["fatto"] is not None:
                return None
            if c[-1] > stato["high"]:
                stato["fatto"] = 1
                return _esito(1, prezzo, float(stato["low"]),
                              f"or_break_{variante}", i, contesto, cooldown)
            if c[-1] < stato["low"]:
                stato["fatto"] = -1
                return _esito(-1, prezzo, float(stato["high"]),
                              f"or_break_{variante}", i, contesto, cooldown)
            return None

        # ------------------------------------------------------------- profilo
        if famiglia == "profilo" or (famiglia == "combo" and variante == "liquidita_profilo"):
            profilo = profilo_giorno_precedente(contesto)
            if profilo is None:
                return None
            poc, vah, val = profilo["poc"], profilo["vah"], profilo["val"]
            if variante in ("vah_break", "liquidita_profilo"):
                if variante == "liquidita_profilo":
                    lookback = int(op.get("lookback", 20))
                    massimo = max(h[max(0, n - 1 - lookback):n - 1])
                    minimo = min(l[max(0, n - 1 - lookback):n - 1])
                    sweep_up = h[-1] > massimo and c[-1] < massimo and c[-1] > vah
                    sweep_dn = l[-1] < minimo and c[-1] > minimo and c[-1] < val
                else:
                    precedente = c[-2]
                    sweep_up = precedente <= vah < c[-1]
                    sweep_dn = precedente >= val > c[-1]
                distanza = max(0.5 * _attr(buf), 8.0 * pip)
                if sweep_up:
                    return _esito(1, prezzo, prezzo - distanza, "vah_break", i, contesto, cooldown)
                if sweep_dn:
                    return _esito(-1, prezzo, prezzo + distanza, "val_break", i, contesto, cooldown)
                return None
            if variante == "val_retest":
                distanza = max(0.5 * _attr(buf), 8.0 * pip)
                if l[-1] <= val * 1.0005 and c[-1] > val and c[-2] <= val:
                    return _esito(1, prezzo, min(val - distanza, prezzo - pip),
                                  "val_retest_long", i, contesto, cooldown)
                if h[-1] >= vah * 0.9995 and c[-1] < vah and c[-2] >= vah:
                    return _esito(-1, prezzo, max(vah + distanza, prezzo + pip),
                                  "vah_retest_short", i, contesto, cooldown)
                return None
            # poc_retest: attraversa il POC e torna indietro sulla stessa candela.
            if l[-1] < poc < h[-1]:
                if c[-1] > poc and c[-2] <= poc:
                    return _esito(1, prezzo, min(l[-1] - 0.2 * pip, prezzo - pip),
                                  "poc_retest_long", i, contesto, cooldown)
                if c[-1] < poc and c[-2] >= poc:
                    return _esito(-1, prezzo, max(h[-1] + 0.2 * pip, prezzo + pip),
                                  "poc_retest_short", i, contesto, cooldown)
            return None

        # ----------------------------------------------------------- struttura
        if famiglia == "struttura" or (famiglia == "combo" and variante == "struttura_sessione"):
            lookback = int(op.get("lookback", 40))
            conferma = int(op.get("conferma", 3))
            fine = n - 1 - conferma
            inizio = max(0, fine - lookback)
            if fine <= inizio:
                return None
            massimo = max(h[inizio:fine + 1])
            minimo = min(l[inizio:fine + 1])
            atr = _attr(buf)
            if variante == "bos_struttura":
                if c[-1] > massimo and c[-2] <= massimo:
                    return _esito(1, prezzo, min(minimo, prezzo - pip),
                                  "bos_up_stop_struttura", i, contesto, cooldown)
                if c[-1] < minimo and c[-2] >= minimo:
                    return _esito(-1, prezzo, max(massimo, prezzo + pip),
                                  "bos_down_stop_struttura", i, contesto, cooldown)
                return None
            # bos_pullback: dopo il BOS serve un ritorno verso il livello rotto.
            distanza = max(0.4 * atr, 8.0 * pip)
            if massimo < prezzo < massimo + distanza and h[-1] > c[-1] and c[-1] > c[-2]:
                stop = min(massimo - distanza, prezzo - pip)
                return _esito(1, prezzo, stop, "bos_pullback_long", i, contesto, cooldown)
            if minimo > prezzo > minimo - distanza and l[-1] < c[-1] and c[-1] < c[-2]:
                stop = max(minimo + distanza, prezzo + pip)
                return _esito(-1, prezzo, stop, "bos_pullback_short", i, contesto, cooldown)
            return None

        # ---------------------------------------------------------- indicatori
        if famiglia == "indicatori":
            if variante == "sma_cross":
                veloce = int(op.get("veloce", 10))
                lenta = int(op.get("lenta", 40))
                if n < lenta + 1:
                    return None
                f = float(np.mean(c[-veloce:]))
                s = float(np.mean(c[-lenta:]))
                fp = float(np.mean(c[-veloce - 1:-1]))
                sp = float(np.mean(c[-lenta - 1:-1]))
                distanza = max(0.5 * _attr(buf), 8.0 * pip)
                if f > s and fp <= sp:
                    return _esito(1, prezzo, prezzo - distanza, "sma_cross_up", i, contesto, cooldown)
                if f < s and fp >= sp:
                    return _esito(-1, prezzo, prezzo + distanza, "sma_cross_dn", i, contesto, cooldown)
                return None
            if variante == "atr_break":
                lookback = int(op.get("lookback", 20))
                massimo = max(h[-lookback - 1:-1])
                minimo = min(l[-lookback - 1:-1])
                atr = _attr(buf)
                if atr <= 0:
                    return None
                if h[-1] > massimo + 0.3 * atr:
                    return _esito(1, prezzo, prezzo - max(atr, 10.0 * pip),
                                  "atr_breakout_up", i, contesto, cooldown)
                if l[-1] < minimo - 0.3 * atr:
                    return _esito(-1, prezzo, prezzo + max(atr, 10.0 * pip),
                                  "atr_breakout_dn", i, contesto, cooldown)
                return None
            # engulfing
            if c[-1] > h[-2] and l[-1] < c[-2] and c[-1] > l[-1]:
                return _esito(1, prezzo, l[-1] - 0.2 * pip, "engulfing_up", i, contesto, cooldown)
            if c[-1] < l[-2] and h[-1] > c[-2] and c[-1] < h[-1]:
                return _esito(-1, prezzo, h[-1] + 0.2 * pip, "engulfing_dn", i, contesto, cooldown)
            return None

        return None

    segnale.__name__ = f"agente11_{famiglia}_{variante}"
    return segnale
