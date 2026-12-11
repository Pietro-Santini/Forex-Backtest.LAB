"""AGENTE 22 — motore di event-study sui pattern ricorrenti ICT.

SOLO SIMULAZIONE su candele storiche e sui npz del ponte gia' salvati:
nessun ordine, nessuna GET/POST, nessun conto, nessun ponte avviato.

Il modulo usa i motori condivisi per:
  - aggrega_da_m1()  -> barre M1/M5/M15/M30/H1 senza candele inventate;
  - carica_asset()   -> lettura dei npz del manifesto multi-asset;
  - pip_size()       -> pip verificati dal MANIFESTO-MULTIASSET.json;
  - COMMISSIONE_PER_LOTTO_EURO / SLIPPAGE_PIPS -> costi pieni per lato.

La convenzione di uscita e' quella dichiarata nei motori condivisi:
percorso aperto -> massimo/minimo -> chiusura, stop prima del target,
se stop e target cadono nella stessa candela vince lo stop, buchi non
riempiti. Qui l'esito e' misurato sulle barre del timeframe del segnale
(fino a 20 barre in avanti), non sull'M1, per poter scandire milioni di
candele: e' una dichiarazione esplicita, non una sostituzione silenziosa.

Ogni segnale e' calcolato sulla barra CHIUSA k e vede solo k e il passato.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

# ---------------------------------------------------------------- costi / scala

# Fattori dichiarati (non misurati): euro per 1,00 di movimento di prezzo
# su una "unita'" di size. 1 lotto = 100 once per i metalli, 100.000 unita'
# per il forex. Le conversioni GBP->EUR e JPY->EUR sono approssimazioni
# fisse e dichiarate: servono solo a dare un euro/trade confrontabile.
EURO_PER_UNITA = {
    "XAUUSD": 1.0, "XAGUSD": 1.0,
    "EURUSD": 100000.0, "EURGBP": 100000.0,
    "GBPUSD": 92000.0, "AUDUSD": 92000.0, "NZDUSD": 92000.0,
    "USDCAD": 92000.0, "USDCHF": 92000.0,
    "USDJPY": 620.0, "EURJPY": 620.0, "GBPJPY": 620.0,
    "US30": 1.0, "DJI": 1.0, "US500": 1.0,
}
UNITA_PER_LOTTO = {
    "XAUUSD": 100.0, "XAGUSD": 100.0,
    "EURUSD": 100000.0, "EURGBP": 100000.0, "GBPUSD": 100000.0,
    "AUDUSD": 100000.0, "NZDUSD": 100000.0, "USDCAD": 100000.0,
    "USDCHF": 100000.0, "USDJPY": 100000.0, "EURJPY": 100000.0,
    "GBPJPY": 100000.0, "US30": 1.0, "DJI": 1.0, "US500": 1.0,
}
RISCHIO_EURO = 40.0        # rischio-price Eur per trade, come agente21
RISCHIO_EURO_MAX = 150.0   # tetto sul trade peggiore
LOTTI_MAX = 5.0            # tetto di esposizione (non di numero di posizioni)
COMMISSIONE_LATO = 1.50    # EUR/lotto, dal MANIFESTO-MULTIASSET.json
SLIPPAGE_PIP_LATO = 1.0    # pip, dal MANIFESTO-MULTIASSET.json
CAPITALE = 10000.0
ORIZZONTI = (5, 10, 20)

SESSIONI = ("tutte", "sydney", "tokio", "londra", "newyork",
            "overlap_londra_newyork")

# Nomi usati da questo agente -> nomi della tavola canonica. "tokio" (senza
# doppia o) e' il nome storico di qui: la tavola canonica usa "tokyo".
_NOMI_CANONICI = {
    "sydney": "sydney", "tokio": "tokyo", "londra": "londra",
    "newyork": "newyork", "overlap_londra_newyork": "overlap_londra_ny",
}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from sessioni_mercato import SESSIONI_RICERCA_UTC as _SESSIONI_CANONICHE
except Exception:  # pragma: no cover - ripiego coi valori MISURATI sugli stessi confini
    _SESSIONI_CANONICHE = {}
_RIPIEGO22 = {
    "sydney": (22, 7), "tokyo": (0, 9), "londra": (8, 17),
    "newyork": (13, 22), "overlap_londra_ny": (13, 17),
}
_SESSIONI_MOTORE22 = {
    k: tuple(_SESSIONI_CANONICHE.get(v) or _RIPIEGO22[v]) for k, v in _NOMI_CANONICI.items()
}


def sessione_di(ora: int) -> tuple[str, ...]:
    """Fasce UTC richieste. Le sessioni si sovrappongono: un evento puo'
    appartenere a piu' sessioni, e viene contato in ciascuna.

    FONTE UNICA (punto 13 scaletta, 4 dicembre 2026): i confini non sono più
    riscritti a mano qui (quarta copia divergente) ma letti da
    `sessioni_mercato.py` (`SESSIONI_RICERCA_UTC`), la stessa sorgente del
    percorso live. Convenzione invernale: per l'uso DST-aware la stessa tavola
    si converte con `sessioni_mercato.finestre_trading_utc(istante)`.
    """
    s = _SESSIONI_MOTORE22
    out = ["tutte"]
    for nome in ("sydney", "tokio", "londra", "newyork", "overlap_londra_newyork"):
        a, z = s[nome]
        if a <= z:
            dentro = a <= ora < z
        else:
            dentro = ora >= a or ora < z
        if dentro:
            out.append(nome)
    return tuple(out)


# --------------------------------------------------------------- rolling utils

def _max_prec(a: np.ndarray, w: int) -> np.ndarray:
    """Massimo di a[k-w:k]: esclude la barra corrente (nessun futuro)."""
    out = np.full(len(a), np.nan, dtype=np.float64)
    if w <= 1:
        out[:] = a
        return out
    if len(a) >= w:
        out[w:] = sliding_window_view(a, w)[:len(a) - w].max(axis=1)
    return out


def _min_prec(a: np.ndarray, w: int) -> np.ndarray:
    out = np.full(len(a), np.nan, dtype=np.float64)
    if w <= 1:
        out[:] = a
        return out
    if len(a) >= w:
        out[w:] = sliding_window_view(a, w)[:len(a) - w].min(axis=1)
    return out


def _shifting(a: np.ndarray, j: int) -> np.ndarray:
    """a[k-j]; nan dove non esiste."""
    out = np.full(len(a), np.nan, dtype=np.float64)
    if j < len(a):
        out[j:] = a[:len(a) - j]
    return out


def _any_recent(a: np.ndarray, w: int) -> np.ndarray:
    """OR di a[k-w+1 : k+1]."""
    out = np.zeros(len(a), dtype=bool)
    if len(a) >= w:
        out[w - 1:] = sliding_window_view(a, w)[:len(a) - w + 1].any(axis=1)
    return out


# ------------------------------------------------------------------- la serie

@dataclass
class Serie22:
    nome: str
    simbolo: str
    asset: str
    periodo: str
    minuti: int
    t: np.ndarray
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    i0: np.ndarray
    i1: np.ndarray
    pip: float
    euro_unita: float
    unita_lotto: float
    atr: np.ndarray
    disp: np.ndarray
    swhi: dict
    swlo: dict
    minh: dict
    maxl: dict
    minl6: np.ndarray
    maxh6: np.ndarray
    maxc20: np.ndarray
    minc20: np.ndarray
    minl10: np.ndarray
    fvg_bull: np.ndarray
    fvg_bear: np.ndarray
    engulf_bull: np.ndarray
    engulf_bear: np.ndarray
    gan_bull: np.ndarray
    gan_bear: np.ndarray
    h1_rej_bull: np.ndarray
    h1_rej_bear: np.ndarray
    h1_livello: np.ndarray
    eq: np.ndarray
    prev_asia_hi: np.ndarray
    prev_asia_lo: np.ndarray
    prev_day_hi: np.ndarray
    prev_day_lo: np.ndarray
    prev_poc: np.ndarray
    prev_vah: np.ndarray
    prev_val: np.ndarray
    ora: np.ndarray
    giorno: np.ndarray

    @property
    def n(self) -> int:
        return len(self.t)


def costruisci_serie(m1: dict, minuti: int, simbolo: str, asset: str,
                     periodo: str, nome: str, h1: dict) -> Serie22:
    from motore_comune_backtest import aggrega_da_m1
    from motore_multi_asset import pip_size

    if minuti > 1:
        b = aggrega_da_m1(m1, minuti)
    else:
        b = {
            "t": m1["t"], "o": m1["o"], "h": m1["h"], "l": m1["l"], "c": m1["c"],
            "i0": np.arange(len(m1["t"]), dtype=np.int64),
            "i1": np.arange(1, len(m1["t"]) + 1, dtype=np.int64),
        }
    t = np.asarray(b["t"], dtype=np.int64)
    o = np.asarray(b["o"], dtype=np.float64)
    h = np.asarray(b["h"], dtype=np.float64)
    l = np.asarray(b["l"], dtype=np.float64)
    c = np.asarray(b["c"], dtype=np.float64)
    n = len(t)

    pip = float(pip_size(simbolo))
    tr = np.maximum.reduce([h - l, np.abs(h - _shifting(c, 1)),
                            np.abs(l - _shifting(c, 1))])
    tr[0] = h[0] - l[0]
    atr = np.full(n, np.nan)
    if n >= 14:
        cum = np.concatenate(([0.0], np.cumsum(tr)))
        atr[13:] = (cum[14:] - cum[:-14]) / 14.0
    atr = np.where(np.isfinite(atr) & (atr > 0), atr, np.nan)
    disp = np.divide(h - l, atr, out=np.zeros(n), where=np.isfinite(atr))

    swhi = {L: _max_prec(h, L) for L in (6, 10, 16, 24)}
    swlo = {L: _min_prec(l, L) for L in (6, 10, 16, 24)}
    minh = {M: _min_prec(h, M) for M in (4, 8, 12)}
    maxl = {M: _max_prec(l, M) for M in (4, 8, 12)}
    minl6 = _min_prec(l, 6)
    maxh6 = _max_prec(h, 6)
    maxc20 = _max_prec(c, 20)
    minc20 = _min_prec(c, 20)
    minl10 = _min_prec(l, 10)

    fvg_bull = np.full(n, np.nan)
    fvg_bear = np.full(n, np.nan)
    if n > 2:
        up = l[2:] > h[:-2]
        dn = h[2:] < l[:-2]
        fvg_bull[2:] = np.where(up, h[:-2], np.nan)
        fvg_bear[2:] = np.where(dn, l[:-2], np.nan)

    po, pc = _shifting(o, 1), _shifting(c, 1)
    engulf_bull = (c > o) & (c > po) & (o < pc)
    engulf_bear = (c < o) & (c < po) & (o > pc)

    # Gan — AGGIUNTA NOSTRA: linea a 45 gradi = 1 ATR per barra dallo swing.
    gan_bull = np.full(n, np.nan)
    gan_bear = np.full(n, np.nan)
    W = 24
    if n > W + 1:
        vl = sliding_window_view(l, W)[:n - W]
        vh = sliding_window_view(h, W)[:n - W]
        jl = np.arange(len(vl)) + np.argmin(vl, axis=1)
        jh = np.arange(len(vh)) + np.argmax(vh, axis=1)
        ks = np.arange(W, n)
        ga = np.isfinite(atr[ks])
        gan_bull[ks[ga]] = l[jl[ga]] + atr[ks[ga]] * (ks[ga] - jl[ga])
        gan_bear[ks[ga]] = h[jh[ga]] - atr[ks[ga]] * (ks[ga] - jh[ga])

    # Rifiuto con stop su H1: barra H1 STRETTAMENTE precedente.
    h1_rej_bull = np.zeros(n, dtype=bool)
    h1_rej_bear = np.zeros(n, dtype=bool)
    h1_livello = np.full(n, np.nan)
    ht = np.asarray(h1["t"], dtype=np.int64)
    if len(ht) > 5:
        hh = np.asarray(h1["h"], dtype=np.float64)
        hl = np.asarray(h1["l"], dtype=np.float64)
        ho = np.asarray(h1["o"], dtype=np.float64)
        hc = np.asarray(h1["c"], dtype=np.float64)
        rng = np.maximum(hh - hl, pip * 0.1)
        # Wick di rifiuto evidente: almeno il 55% dell'intervallo della
        # candela (la soglia non e' nei post: e' un parametro di prova).
        reb = (np.minimum(ho, hc) - hl) >= 0.55 * rng
        rbr = (hh - np.maximum(ho, hc)) >= 0.55 * rng
        idx = np.searchsorted(ht, t, side="left") - 1
        ok = idx >= 0
        ii = idx[ok]
        h1_rej_bull[ok] = reb[ii]
        h1_rej_bear[ok] = rbr[ii]
        h1_livello[ok] = np.where(reb[ii], hl[ii], np.where(rbr[ii], hh[ii], np.nan))

    giorno = t // 86400
    ora = (t // 3600) % 24
    giorni = np.unique(giorno)
    pos = np.searchsorted(giorni, giorno)
    prec = pos - 1
    valido = prec >= 0
    valido_i = np.clip(prec, 0, len(giorni) - 1)

    def mappa(valori: np.ndarray, default=np.nan) -> np.ndarray:
        out = np.full(n, default, dtype=np.float64)
        out[valido] = valori[valido_i[valido]]
        return out

    ng = len(giorni)
    asia_hi = np.full(ng, np.nan)
    asia_lo = np.full(ng, np.nan)
    day_hi = np.full(ng, np.nan)
    day_lo = np.full(ng, np.nan)
    ordine = np.argsort(giorno, kind="stable")
    gs = giorno[ordine]
    ini = np.searchsorted(gs, giorni, side="left")
    fin = np.searchsorted(gs, giorni, side="right")
    poc = np.full(ng, np.nan)
    vah = np.full(ng, np.nan)
    val = np.full(ng, np.nan)
    for ii, (ina, fina) in enumerate(zip(ini, fin)):
        if fina <= ina:
            continue
        hi_g = float(np.max(h[ordine[ina:fina]]))
        lo_g = float(np.min(l[ordine[ina:fina]]))
        day_hi[ii], day_lo[ii] = hi_g, lo_g
        sel = ordine[ina:fina]
        asia = (ora[sel] >= 1) & (ora[sel] < 6)
        if asia.any():
            asia_hi[ii] = float(np.max(h[sel[asia]]))
            asia_lo[ii] = float(np.min(l[sel[asia]]))
        # Profilo a TEMPO (TPO approssimato): 32 classi sui closing del giorno.
        cl = c[sel]
        lo_c, hi_c = float(np.min(cl)), float(np.max(cl))
        if hi_c > lo_c:
            counts, edges = np.histogram(cl, bins=np.linspace(lo_c, hi_c, 33))
            if counts.sum() > 0:
                cum = np.cumsum(counts) / counts.sum()
                poc[ii] = 0.5 * (edges[int(np.argmax(counts))] +
                                  edges[int(np.argmax(counts)) + 1])
                val[ii] = edges[int(np.clip(np.searchsorted(cum, 0.15), 0, 32))]
                vah[ii] = edges[int(np.clip(np.searchsorted(cum, 0.85), 0, 32))]
    rng_hi = _max_prec(h, 20)
    rng_lo = _min_prec(l, 20)
    eq = np.where(np.isfinite(rng_hi) & np.isfinite(rng_lo),
                  0.5 * (rng_hi + rng_lo), np.nan)

    return Serie22(
        nome=nome, simbolo=simbolo, asset=asset, periodo=periodo, minuti=minuti,
        t=t, o=o, h=h, l=l, c=c, i0=np.asarray(b["i0"]), i1=np.asarray(b["i1"]),
        pip=pip, euro_unita=EURO_PER_UNITA[simbolo],
        unita_lotto=UNITA_PER_LOTTO[simbolo],
        atr=atr, disp=disp, swhi=swhi, swlo=swlo, minh=minh, maxl=maxl,
        minl6=minl6, maxh6=maxh6, maxc20=maxc20, minc20=minc20, minl10=minl10,
        fvg_bull=fvg_bull, fvg_bear=fvg_bear,
        engulf_bull=engulf_bull, engulf_bear=engulf_bear,
        gan_bull=gan_bull, gan_bear=gan_bear,
        h1_rej_bull=h1_rej_bull, h1_rej_bear=h1_rej_bear, h1_livello=h1_livello,
        eq=eq,
        prev_asia_hi=mappa(asia_hi), prev_asia_lo=mappa(asia_lo),
        prev_day_hi=mappa(day_hi), prev_day_lo=mappa(day_lo),
        prev_poc=mappa(poc), prev_vah=mappa(vah), prev_val=mappa(val),
        ora=ora, giorno=giorno,
    )


# ------------------------------------------------------------------- pattern

PATTERN = {
    "presa_minimi_uguali_sconto":
        "Presa dei minimi uguali e ritorno dalla zona di sconto",
    "presa_massimi_uguali_premio":
        "Presa dei massimi uguali e ritorno dalla zona di premio",
    "range_asiatico_londra":
        "Manipolazione del range asiatico nella sessione di Londra",
    "sweep_cambio_carattere_fvg":
        "Sweep di liquidita' e cambio di carattere su divario di giustizia",
    "gap_giustizia_invertito":
        "Divario di giustizia invertito dopo la presa del livello",
    "blocco_fallito_orientamento":
        "Blocco d'ordine fallito che cambia orientamento",
    "rifiuto_orario_confermato":
        "Rifiuto con stop sul livello importante confermato all'ora",
    "cambio_struttura_corsa_liquidita":
        "Cambio di struttura, corsa forte e presa della liquidita' avversa",
    "candela_avvolge_dopo_sweep":
        "Candela che avvolge dopo lo sweep (aggiunta nostra)",
    "gan_dopo_sweep":
        "Presa della liquidita' con inclinazione di Gan (aggiunta nostra)",
    "ritesto_confine_alto_profilo":
        "Ritesto del confine alto del profilo giornaliero",
    "ritorno_punto_controllo":
        "Ritorno al punto di controllo del profilo giornaliero",
    "innesco_ingressi_anticipati":
        "Innesco che attira ingressi anticipati prima della presa",
    "presa_estremo_giorno_precedente":
        "Presa del massimo o del minimo del giorno precedente",
    "sweep_sessione_newyork":
        "Presa della liquidita' all'apertura della sessione di New York",
    "displacement_da_liquidita_interna":
        "Displacement da liquidita' interna del range",
}
AGGIUNTE = {"candela_avvolge_dopo_sweep": "engulfing",
            "gan_dopo_sweep": "Gan 45 gradi (1 ATR per barra)"}


def _maschere(s: Serie22) -> dict:
    c, o, h, l = s.c, s.o, s.h, s.l
    pip = s.pip
    buf = 2.0 * pip
    tol = 2.0 * pip
    sw_hi, sw_lo = s.swhi[10], s.swlo[10]
    # Equal highs/lows: il livello swing (finestre 10) coincide con il
    # cluster di minimi/massimi delle ultime 6 barre entro la tolleranza.
    eq_livelli = 3.0 * pip
    out = {
        "sweep_up": (l < sw_lo - buf) & (c > sw_lo),
        "sweep_dn": (h > sw_hi + buf) & (c < sw_hi),
        "eqlow": np.abs(sw_lo - s.minl6) <= eq_livelli,
        "eqhigh": np.abs(sw_hi - s.maxh6) <= eq_livelli,
        "mss_up": c > s.minh[8] + buf,
        "mss_dn": c < s.maxl[8] - buf,
        "disp_up": (c > o) & (s.disp >= 1.2),
        "disp_dn": (c < o) & (s.disp >= 1.2),
        "displacement": s.disp >= 1.2,
    }
    # Zone di ingresso (ICT): solo passato, nessun futuro.
    ob_l = np.zeros(s.n, dtype=bool)
    ob_s = np.zeros(s.n, dtype=bool)
    fvg_l = np.zeros(s.n, dtype=bool)
    fvg_s = np.zeros(s.n, dtype=bool)
    brk_l = np.zeros(s.n, dtype=bool)
    brk_s = np.zeros(s.n, dtype=bool)
    for j in range(1, 6):
        po, pc = _shifting(o, j), _shifting(c, j)
        zona_l = np.maximum(po, pc)
        zona_s = np.minimum(po, pc)
        ob_l |= (pc < po) & (c <= zona_l + 10 * buf) & (c >= zona_l - 200 * buf)
        ob_s |= (pc > po) & (c >= zona_s - 10 * buf) & (c <= zona_s + 200 * buf)
        z_bull, z_bear = _shifting(s.fvg_bull, j), _shifting(s.fvg_bear, j)
        fvg_l |= np.isfinite(z_bull) & (c <= z_bull + buf) & (c >= z_bull - 50 * buf)
        fvg_s |= np.isfinite(z_bear) & (c >= z_bear - buf) & (c <= z_bear + 50 * buf)
    for j in range(3, 26):
        zb = _shifting(s.fvg_bear, j)
        zl = _shifting(s.fvg_bull, j)
        fvg_fail_l = np.isfinite(zb) & (s.maxc20 > zb + buf) & (l <= zb + 3 * buf)
        fvg_fail_s = np.isfinite(zl) & (s.minc20 < zl - buf) & (h >= zl - 3 * buf)
        brk_l |= fvg_fail_l
        brk_s |= fvg_fail_s
    out.update({"ob_l": ob_l, "ob_s": ob_s, "fvg_l": fvg_l, "fvg_s": fvg_s,
                "brk_l": brk_l, "brk_s": brk_s})

    # Inducement: piccolo livello (4 barre) che attira ingressi prima del
    # livello significativo (10 barre). Finestre diverse, non la stessa.
    min4 = _min_prec(l, 4)
    max4 = _max_prec(h, 4)
    out["ind_l"] = (min4 > sw_lo) & (min4 < sw_lo + 12 * pip)
    out["ind_s"] = (max4 < sw_hi) & (max4 > sw_hi - 12 * pip)
    out["h1_rej_recent_bull"] = _any_recent(s.h1_rej_bull, 8)
    out["h1_rej_recent_bear"] = _any_recent(s.h1_rej_bear, 8)
    return out


def _candidati(s: Serie22, pid: str, m: dict) -> np.ndarray:
    """Indici delle barre chiuse su cui la regola si e' presentata."""
    c, h, l = s.c, s.h, s.l
    pip = s.pip
    buf = 2.0 * pip
    up, dn = m["sweep_up"], m["sweep_dn"]
    equ = m["eqlow"]
    disu, disd = m["disp_up"], m["disp_dn"]
    mu, md = m["mss_up"], m["mss_dn"]
    base = np.zeros(s.n, dtype=bool)
    if pid == "presa_minimi_uguali_sconto":
        base = up & equ & mu & disu & m["ob_l"] & np.isfinite(s.eq) & (c < s.eq)
    elif pid == "presa_massimi_uguali_premio":
        base = (dn & m["eqhigh"] & md & disd & m["ob_s"] &
                np.isfinite(s.eq) & (c > s.eq))
    elif pid == "range_asiatico_londra":
        sess = (s.ora >= 8) & (s.ora < 17)
        su = sess & np.isfinite(s.prev_asia_lo) & (l < s.prev_asia_lo - buf) & (c > s.prev_asia_lo) & mu & disu
        sd = sess & np.isfinite(s.prev_asia_hi) & (h > s.prev_asia_hi + buf) & (c < s.prev_asia_hi) & md & disd
        base = su | sd
    elif pid == "sweep_cambio_carattere_fvg":
        base = ((up & mu & m["fvg_l"]) | (dn & md & m["fvg_s"])) & m["displacement"]
    elif pid == "gap_giustizia_invertito":
        base = ((up & m["brk_l"]) | (dn & m["brk_s"])) & m["displacement"]
    elif pid == "blocco_fallito_orientamento":
        base = ((up & m["brk_l"] & mu) | (dn & m["brk_s"] & md))
    elif pid == "rifiuto_orario_confermato":
        base = ((up & m["h1_rej_recent_bull"] & mu & disu) |
                (dn & m["h1_rej_recent_bear"] & md & disd))
    elif pid == "cambio_struttura_corsa_liquidita":
        base = ((up & mu & disu) | (dn & md & disd))
    elif pid == "candela_avvolge_dopo_sweep":
        base = ((up & s.engulf_bull) | (dn & s.engulf_bear)) & m["displacement"]
    elif pid == "gan_dopo_sweep":
        base = ((up & np.isfinite(s.gan_bull) & (c < s.gan_bull)) |
                (dn & np.isfinite(s.gan_bear) & (c > s.gan_bear))) & m["displacement"]
    elif pid == "ritesto_confine_alto_profilo":
        base = ((dn & np.isfinite(s.prev_vah) & (h > s.prev_vah + buf) &
                 (c < s.prev_vah) & disd) |
                (up & np.isfinite(s.prev_val) & (l < s.prev_val - buf) &
                 (c > s.prev_val) & disu))
    elif pid == "ritorno_punto_controllo":
        vicino = np.isfinite(s.prev_poc) & (np.abs(c - s.prev_poc) <= 6 * pip)
        base = vicino & m["displacement"]
    elif pid == "innesco_ingressi_anticipati":
        base = ((up & m["ind_l"] & mu) | (dn & m["ind_s"] & md)) & m["displacement"]
    elif pid == "presa_estremo_giorno_precedente":
        base = ((np.isfinite(s.prev_day_lo) & (l < s.prev_day_lo - buf) &
                 (c > s.prev_day_lo) & disu) |
                (np.isfinite(s.prev_day_hi) & (h > s.prev_day_hi + buf) &
                 (c < s.prev_day_hi) & disd))
    elif pid == "sweep_sessione_newyork":
        sess = (s.ora >= 13) & (s.ora < 15)
        base = sess & ((up & disu) | (dn & disd))
    elif pid == "displacement_da_liquidita_interna":
        base = (((np.isfinite(s.eq) & (c > s.eq)) & dn & disd) |
                ((np.isfinite(s.eq) & (c < s.eq)) & up & disu)) & m["displacement"]
    idx = np.flatnonzero(base)
    # 60 barre di riscaldamento e 20 barre di futuro necessarie.
    idx = idx[(idx >= 60) & (idx < s.n - 21)]
    return idx


def direzione(s: Serie22, k: int, pid: str) -> int:
    """Direzione coerente con il pattern (non arbitraria)."""
    c, h, l = s.c[k], s.h[k], s.l[k]
    pip = s.pip
    buf = 2.0 * pip
    if pid in ("presa_minimi_uguali_sconto", "range_asiatico_londra",
               "sweep_cambio_carattere_fvg", "gap_giustizia_invertito",
               "blocco_fallito_orientamento", "rifiuto_orario_confermato",
               "candela_avvolge_dopo_sweep", "gan_dopo_sweep",
               "innesco_ingressi_anticipati", "displacement_da_liquidita_interna"):
        su = l < s.swlo[10][k] - buf and c > s.swlo[10][k]
        if pid == "range_asiatico_londra" and np.isfinite(s.prev_asia_lo[k]):
            su = su or (l < s.prev_asia_lo[k] - buf and c > s.prev_asia_lo[k])
        return 1 if su else -1
    if pid == "presa_massimi_uguali_premio":
        return -1
    if pid == "ritorno_punto_controllo":
        return 1 if c < s.prev_poc[k] else -1
    if pid == "ritesto_confine_alto_profilo":
        if np.isfinite(s.prev_vah[k]) and h > s.prev_vah[k] + buf and c < s.prev_vah[k]:
            return -1
        return 1
    if pid == "presa_estremo_giorno_precedente":
        if np.isfinite(s.prev_day_hi[k]) and h > s.prev_day_hi[k] + buf and c < s.prev_day_hi[k]:
            return -1
        return 1
    return 1 if c > s.o[k] else -1


def livelli(s: Serie22, k: int, d: int, pid: str) -> tuple[float, float, float, str] | None:
    """(ingresso, stop, target, nota). Stop oltre l'invalidazione, target 2R
    oppure liquidita' avversa per la famiglia MSS+corsa. Solo passato."""
    entry = float(s.c[k])
    buf = 2.0 * s.pip
    swlo = s.swlo[10][max(0, k - 2):k + 1]
    swhi = s.swhi[10][max(0, k - 2):k + 1]
    if d == 1:
        stop = float(np.nanmin(swlo) - buf)
        if pid == "range_asiatico_londra" and np.isfinite(s.prev_asia_lo[k]):
            stop = min(stop, float(s.prev_asia_lo[k] - buf))
        if pid == "presa_estremo_giorno_precedente" and np.isfinite(s.prev_day_lo[k]):
            stop = min(stop, float(s.prev_day_lo[k] - buf))
    else:
        stop = float(np.nanmax(swhi) + buf)
        if pid == "range_asiatico_londra" and np.isfinite(s.prev_asia_hi[k]):
            stop = max(stop, float(s.prev_asia_hi[k] + buf))
        if pid == "presa_estremo_giorno_precedente" and np.isfinite(s.prev_day_hi[k]):
            stop = max(stop, float(s.prev_day_hi[k] + buf))
    rischio = abs(entry - stop)
    if not np.isfinite(rischio) or rischio <= 0.5 * s.pip:
        return None
    if (d == 1 and stop >= entry) or (d == -1 and stop <= entry):
        return None
    nota = "stop oltre lo sweep, target a 2R"
    if pid == "cambio_struttura_corsa_liquidita":
        pool = float(np.max(s.h[max(0, k - 40):k + 1])) if d == 1 else \
               float(np.min(s.l[max(0, k - 40):k + 1]))
        target = pool if (pool - entry) * d >= rischio else entry + d * 2.0 * rischio
        nota = "stop oltre lo sweep, target alla liquidita' avversa (min 1R)"
    else:
        target = entry + d * 2.0 * rischio
    return entry, stop, target, nota


def esito_evento(s: Serie22, k: int, entry: float, stop: float,
                 target: float, d: int, n: int = 20) -> dict:
    """Percorso barra per barra: stop prima del target. Ritorna il tipo e
    l'indice della prima barra di chiusura, oppure None se nessuno dei due."""
    fine = min(n, s.n - 1 - k)
    esito, jcolpito = None, None
    for j in range(k + 1, k + 1 + fine):
        if d == 1:
            if s.l[j] <= stop:
                esito, jcolpito = "stop", j
                break
            if s.h[j] >= target:
                esito, jcolpito = "target", j
                break
        else:
            if s.h[j] >= stop:
                esito, jcolpito = "stop", j
                break
            if s.l[j] <= target:
                esito, jcolpito = "target", j
                break
    return {"esito": esito, "j": jcolpito}


def pnl_euro(s: Serie22, entry: float, prezzo_uscita: float, d: int,
             stop: float) -> tuple[float, float, float, float]:
    """Ritorna (pnl_euro, rischio_euro, R, lotti). Costi pieni per lato."""
    rischio_prezzo = abs(entry - stop)
    ep = s.euro_unita
    size = RISCHIO_EURO / max(rischio_prezzo * ep, 1e-9)
    size = min(size, RISCHIO_EURO_MAX / max(rischio_prezzo * ep, 1e-9),
               LOTTI_MAX * s.unita_lotto)
    lotti = size / s.unita_lotto if s.unita_lotto > 0 else 0.0
    comm = 2.0 * COMMISSIONE_LATO * lotti
    slip = SLIPPAGE_PIP_LATO * s.pip
    ingresso = entry + d * slip
    uscita = prezzo_uscita - d * slip
    pnl = d * (uscita - ingresso) * size * ep - comm
    rischio_euro = rischio_prezzo * size * ep
    return pnl, rischio_euro, (pnl / rischio_euro if rischio_euro > 0 else 0.0), lotti


def evento(s: Serie22, k: int, d: int, pid: str, m: dict) -> dict | None:
    liv = livelli(s, k, d, pid)
    if liv is None:
        return None
    entry, stop, target, nota = liv
    colpo = esito_evento(s, k, entry, stop, target, d)
    ore = sessione_di(int(s.ora[k]))
    out = {
        "k": int(k), "t": int(s.t[k]), "d": int(d), "entry": entry,
        "stop": stop, "target": target, "nota": nota,
        "esito_primo": colpo["esito"], "j_primo": colpo["j"],
        "sessioni": ore, "asset": s.asset, "simbolo": s.simbolo,
        "periodo": s.periodo, "fetta": s.nome,
        "timeframe": "H1" if s.minuti == 60 else f"M{s.minuti}",
        "pattern": pid, "nome": PATTERN[pid],
        "aggiunta_nostra": AGGIUNTE.get(pid, ""),
        "rischio_prezzo": abs(entry - stop),
    }
    for N in ORIZZONTI:
        if colpo["j"] is not None and (colpo["j"] - k) <= N:
            tipo = colpo["esito"]
            px = stop if tipo == "stop" else target
            barre = colpo["j"] - k
        else:
            tipo = "neutro"
            px = float(s.c[min(k + N, s.n - 1)])
            barre = N
        pnl, rischio_euro, R, lotti = pnl_euro(s, entry, px, d, stop)
        out[f"esito_{N}"] = tipo
        out[f"pnl_{N}"] = pnl
        out[f"R_{N}"] = R
        out[f"barre_{N}"] = barre
        out[f"lotti_{N}"] = lotti
        out[f"t_uscita_{N}"] = int(s.t[min(k + barre, s.n - 1)])
    return out


def raccoglie_eventi(s: Serie22, pid: str, max_eventi: int = 4000,
                     seed: int = 22001) -> tuple[list[dict], int]:
    """Eventi completi. Se sono troppi, campione deterministico per le
    metriche; il conteggio esatto resta in `eventi_totali`."""
    # Le maschere dipendono solo dalla serie: calcolarle una volta per
    # serie/timeframe, non una volta per pattern.
    cache = getattr(s, "_maschere_cache", None)
    if cache is None:
        cache = _maschere(s)
        s._maschere_cache = cache
    m = cache
    idx = _candidati(s, pid, m)
    totale = len(idx)
    if totale > max_eventi:
        rng = np.random.default_rng(seed + s.minuti * 17 + sum(map(ord, pid)))
        idx = np.sort(rng.choice(idx, size=max_eventi, replace=False))
    ev = []
    for k in idx:
        d = direzione(s, int(k), pid)
        e = evento(s, int(k), d, pid, m)
        if e is not None:
            ev.append(e)
    return ev, totale
