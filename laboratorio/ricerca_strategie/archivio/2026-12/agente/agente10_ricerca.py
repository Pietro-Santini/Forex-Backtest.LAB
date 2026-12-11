"""AGENTE 10 — AUDUSD e NZDUSD (valute oz), tutte le famiglie, ponte 2026.

SOLO SIMULAZIONE: nessun ordine, nessun POST, nessuna porta 8001, nessuna
modifica ad app.html/sw.js/installer/ponte/memoria del progetto.

Legge PRIMA: LEGGIMI.md, dati/MANIFESTO-MULTIASSET.json, motore_multi_asset.py,
PROMPT-SESSIONI.md (Agente 10 + regola multi), risultati/COMUNICAZIONE.md.

Scrive (solo con prefisso agente10_):
  risultati/agente10_oz.json
  risultati/agente10_metriche.csv
  risultati/agente10_report.md
e accoda 3 righe a risultati/COMUNICAZIONE.md senza cancellare quelle altrui.

Uso:
  python agente10_ricerca.py --cap 24        # prova rapida
  python agente10_ricerca.py                 # corsa completa
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import pickle
import sys
import time
from collections import defaultdict, deque
from datetime import datetime, timezone

import numpy as np

from motore_comune_backtest import (
    CAPITALE_INIZIALE, ParametriUscita, aggrega_da_m1,
)
from motore_multi_asset import (
    backtest_asset, carica_asset, carica_manifesto, pip_size,
)
from motore_scalato import ConfigurazioneScalata, backtest_scalato

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")

ASSET = ("AUDUSD", "NZDUSD")
PERIODO = "ponte_2026"
SEED = 20261129
CAPITALE = CAPITALE_INIZIALE
TARGET_PCT = 10.0
LIMITE_GIORNALIERO_PCT = 5.0
LIMITE_TOTALE_PCT = 10.0
MIN_TRADE = 50
# Passaggio CEST -> CET 2026: ultima domenica di ottobre, alle 01:00 UTC.
DST_FINE_2026 = int(datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc).timestamp())
COMMISSIONE_LOTTO = 1.50
LOTTI = 1.0

# Orari UTC ESPLICITI, non inventati: gli stessi documentati in
# agente2_motore.py, che li deduce da app.html VP_IND_SESSIONS_DEFAULT
# (ora italiana) convertita con offset invernale UTC+1, e dalle fasce UTC
# di ricerca_sweep/ponte_minuti.py. "oz" e' l'unione Sydney+Tokyo.
#
# FONTE UNICA (punto 13 scaletta, 4 dicembre 2026): la tavola non è più riscritta
# qui (era la seconda copia) ma importata da `sessioni_mercato.py`
# (`SESSIONI_RICERCA_UTC`), stessa sorgente del percorso live. Per un uso
# DST-aware: `sessioni_mercato.finestre_trading_utc(istante)`.
sys.path.insert(0, QUI)
from sessioni_mercato import SESSIONI_RICERCA_UTC as _SESSIONI_CANONICHE  # noqa: E402

SESSIONI_UTC = {k: _SESSIONI_CANONICHE[k] for k in (
    "sydney", "tokyo", "oz_22_09", "asia_00_07", "londra", "newyork",
    "overlap_londra_ny", "sydney_apertura", "tokyo_apertura", "tokyo_chiusura",
)}
SESSIONI_UTC = {"nessuno": None, **SESSIONI_UTC}
FONTI_ORARI = [
    "app.html VP_IND_SESSIONS_DEFAULT (sola lettura) -> UTC con offset invernale +1: "
    "Sydney 22-07, Tokyo 00-09, Londra 08-17, New York 13-22",
    "agente2_motore.py: SESSIONI_UTC documentate (gia' convertite)",
    "ricerca_sweep/ponte_minuti.py: fascia 13-21 UTC (variante overlap_londra_ny)",
]

FAMIGLIE = (
    "session_hl", "prevday_hl", "liquidity", "ifvg",
    "profile_tpo", "structure_bos", "patterns", "indicatori",
)
TF_LISTA = ("M5", "M15", "M30")
MINUTI = {"M5": 5, "M15": 15, "M30": 30}
RR_LISTA = (1.5, 2.5)
STOP_LISTA = ("atr", "struttura")
RISCHIO_LISTA = (0.25, 0.50)
COOLDOWN_LISTA = (0, 6)
BE_LISTA = (None, 0.8)
LOOKBACK_LISTA = (10, 20)
VARIANTI_PATTERN = ("pin_bar", "inside_break")
VARIANTI_IND = ("ema_cross", "reversion")


# ----------------------------------------------------------------- indicatori
def rolling_max(x: np.ndarray, n: int) -> np.ndarray:
    out = np.empty(len(x), dtype=np.float64)
    dq: deque[int] = deque()
    for i, v in enumerate(x):
        v = float(v)
        while dq and float(x[dq[-1]]) <= v:
            dq.pop()
        dq.append(i)
        while dq and dq[0] <= i - n:
            dq.popleft()
        out[i] = float(x[dq[0]])
    return out


def rolling_min(x: np.ndarray, n: int) -> np.ndarray:
    out = np.empty(len(x), dtype=np.float64)
    dq: deque[int] = deque()
    for i, v in enumerate(x):
        v = float(v)
        while dq and float(x[dq[-1]]) >= v:
            dq.pop()
        dq.append(i)
        while dq and dq[0] <= i - n:
            dq.popleft()
        out[i] = float(x[dq[0]])
    return out


def ema(x: np.ndarray, periodo: int) -> np.ndarray:
    out = np.empty(len(x), dtype=np.float64)
    k = 2.0 / (periodo + 1.0)
    val = float(x[0])
    out[0] = val
    for i in range(1, len(x)):
        val += k * (float(x[i]) - val)
        out[i] = val
    return out


def in_fascia(ora: int, nome: str) -> bool:
    finestra = SESSIONI_UTC[nome]
    if finestra is None:
        return True
    inizio, fine = finestra
    durata = (fine - inizio) % 24 or 24
    return ((ora - inizio) % 24) < durata


class Precalc:
    """Indicatori CAUSALI calcolati una volta per (serie, timeframe).

    Ogni array all'indice j usa solo barre con indice <= j; i segnali leggono
    sempre l'indice i-1 o array giá pronti, quindi anche in modalita' live non
    può esserci futuro. Le barre in formazione non entrano negli indicatori.
    """

    def __init__(self, m1: dict[str, np.ndarray], minuti: int):
        self.b = aggrega_da_m1(m1, minuti)
        b = self.b
        self.t, self.o, self.h, self.l, self.c = (
            b["t"], b["o"], b["h"], b["l"], b["c"])
        n = len(self.t)
        self.n = n
        self.ora = ((self.t // 3600) % 24).astype(np.int64)
        # Ora "equivalente invernale": durante l'ora legale (fino al 25/10/2026
        # alle 01:00 UTC) l'orario di Roma e' UTC+2, quindi le finestre UTC
        # derivate dall'offset invernale +1 vanno applicate a UTC+1.
        self.ora_dst = ((self.t // 3600
                         + (self.t < DST_FINE_2026).astype(np.int64)) % 24).astype(np.int64)
        self.giorno = self.t // 86400

        prec = np.r_[self.c[0], self.c[:-1]]
        tr = np.maximum(self.h - self.l,
                        np.maximum(np.abs(self.h - prec), np.abs(self.l - prec)))
        cum = np.cumsum(np.r_[0.0, tr])
        atr = np.full(n, np.nan)
        atr[14:] = (cum[15:] - cum[1:n - 13]) / 14.0
        self.atr = np.r_[np.nan, atr[:-1]]          # ATR della barra precedente

        self.ema_f = np.r_[np.nan, ema(self.c, 10)[:-1]]
        self.ema_s = np.r_[np.nan, ema(self.c, 30)[:-1]]
        self.rmax = {}
        self.rmin = {}
        for lb in LOOKBACK_LISTA:
            self.rmax[lb] = np.r_[np.nan, rolling_max(self.h, lb)[:-1]]
            self.rmin[lb] = np.r_[np.nan, rolling_min(self.l, lb)[:-1]]

        # FVG (gap fra barra j-2 e j), causalmente disponibile dalla barra j+1
        self.gap_up_lo = np.full(n, np.nan)
        self.gap_up_hi = np.full(n, np.nan)
        self.gap_dn_hi = np.full(n, np.nan)
        self.gap_dn_lo = np.full(n, np.nan)
        if n > 3:
            up = self.l[2:] > self.h[:-2]
            dn = self.h[2:] < self.l[:-2]
            idx = np.arange(2, n)
            self.gap_up_lo[idx[up]] = self.h[idx[up] - 2]
            self.gap_up_hi[idx[up]] = self.l[idx[up]]
            self.gap_dn_hi[idx[dn]] = self.l[idx[dn] - 2]
            self.gap_dn_lo[idx[dn]] = self.h[idx[dn]]

        # Sessioni: H/L della sessione PRECEDENTE completa, sia con finestre
        # UTC fisse (inverno) sia con finestre corrette per l'ora legale.
        self.sess_hl: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        self.sess_hl_dst: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        for nome, finestra in SESSIONI_UTC.items():
            if finestra is None:
                continue
            self.sess_hl[nome] = self._sessioni(finestra, self.ora)
            self.sess_hl_dst[nome] = self._sessioni(finestra, self.ora_dst)
        self.prev_h, self.prev_l = self._prev_giorno()

        # TPO grezzo (nessun volume nei file): POC/VAH/VAL del giorno precedente
        self.poc, self.vah, self.val = self._tpo_precedente()

    def _sessioni(self, finestra: tuple[int, int],
                  ora: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
        inizio, fine = finestra
        durata = (fine - inizio) % 24 or 24
        ora = self.ora if ora is None else ora
        dentro = ((ora - inizio) % 24) < durata
        ids = np.full(self.n, -1, dtype=np.int64)
        corrente = -1
        for i in range(self.n):
            if dentro[i] and (i == 0 or not dentro[i - 1]):
                corrente += 1
            ids[i] = corrente
        # H/L di ogni run
        hh: dict[int, float] = {}
        ll: dict[int, float] = {}
        for i in range(self.n):
            sid = int(ids[i])
            if sid < 0:
                continue
            hh[sid] = max(hh.get(sid, -np.inf), float(self.h[i]))
            ll[sid] = min(ll.get(sid, np.inf), float(self.l[i]))
        out_h = np.full(self.n, np.nan)
        out_l = np.full(self.n, np.nan)
        for i in range(self.n):
            sid = int(ids[i])
            if sid > 0 and (sid - 1) in hh:
                out_h[i] = hh[sid - 1]
                out_l[i] = ll[sid - 1]
        return out_h, out_l

    def _prev_giorno(self) -> tuple[np.ndarray, np.ndarray]:
        hh: dict[int, float] = {}
        ll: dict[int, float] = {}
        for i in range(self.n):
            g = int(self.giorno[i])
            hh[g] = max(hh.get(g, -np.inf), float(self.h[i]))
            ll[g] = min(ll.get(g, np.inf), float(self.l[i]))
        out_h = np.full(self.n, np.nan)
        out_l = np.full(self.n, np.nan)
        giorni = sorted(hh)
        for k, g in enumerate(giorni):
            if k == 0:
                continue
            sel = self.giorno == g
            out_h[sel] = hh[giorni[k - 1]]
            out_l[sel] = ll[giorni[k - 1]]
        return out_h, out_l

    def _tpo_precedente(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Profilo a 28 bin sulle barre del giorno precedente (TPO, non volume)."""
        poc = np.full(self.n, np.nan)
        vah = np.full(self.n, np.nan)
        val = np.full(self.n, np.nan)
        giorni = np.unique(self.giorno)
        indici: dict[int, np.ndarray] = {}
        for g in giorni:
            indici[int(g)] = np.flatnonzero(self.giorno == g)
        profili: dict[int, tuple[float, float, float]] = {}
        nb = 28
        for g, idx in indici.items():
            if len(idx) < 6:
                continue
            lo = float(np.min(self.l[idx]))
            hi = float(np.max(self.h[idx]))
            if hi <= lo:
                continue
            passo = (hi - lo) / nb
            conteggi = np.zeros(nb, dtype=np.int64)
            for j in idx:
                a = max(0, min(nb - 1, int((float(self.l[j]) - lo) / passo)))
                z = max(0, min(nb - 1, int((float(self.h[j]) - lo) / passo)))
                conteggi[a:z + 1] += 1
            centro = int(np.argmax(conteggi))
            totale = int(conteggi.sum())
            sinistra = destra = centro
            accum = int(conteggi[centro])
            while accum < 0.7 * totale and (sinistra > 0 or destra < nb - 1):
                a = int(conteggi[sinistra - 1]) if sinistra > 0 else -1
                z = int(conteggi[destra + 1]) if destra < nb - 1 else -1
                if z >= a and destra < nb - 1:
                    destra += 1
                    accum += z
                elif sinistra > 0:
                    sinistra -= 1
                    accum += a
                else:
                    break
            profili[int(g)] = (lo + (centro + 0.5) * passo,
                               lo + (destra + 0.5) * passo,
                               lo + (sinistra + 0.5) * passo)
        ordine = sorted(indici)
        for k, g in enumerate(ordine):
            if k == 0:
                continue
            p, va_h, va_l = profili.get(ordine[k - 1], (np.nan, np.nan, np.nan))
            sel = indici[g]
            poc[sel], vah[sel], val[sel] = p, va_h, va_l
        return poc, vah, val


# ----------------------------------------------------------------- segnali
def barra_corrente(barre: dict, i: int) -> tuple[float, float, float, float]:
    """Legge O/H/L/C della barra i in replay e della barra in formazione in live.

    Il wrapper `motore_multi_asset.py`, in live, passa in `barre` le candele M1
    della barra in corso (non un array troncato a i). Si gestiscono entrambe le
    forme senza modificare il motore: in live H/L sono il max/min dell'M1 visto
    finora e C e' l'ultimo close M1, quindi nessun futuro.
    """
    c = barre["c"]
    if len(c) > i:
        return (float(barre["o"][i]), float(barre["h"][i]),
                float(barre["l"][i]), float(c[i]))
    return (float(barre["o"][0]), float(np.max(barre["h"])),
            float(np.min(barre["l"])), float(c[-1]))


def costruisci_segnale(pre: Precalc, cfg: dict, pip: float, size: float,
                       usa_dst: bool = False):
    famiglia = cfg["famiglia"]
    lb = cfg["lookback"]
    variante = cfg["variante"]
    sessione = cfg["sessione"]
    stop_mode = cfg["stop_mode"]
    k_atr = cfg["k_atr"]
    cooldown = cfg["cooldown"]

    def segnale(i, barre, contesto):
        if i < max(50, lb + 3) or i >= pre.n:
            return None
        ora = int(pre.ora_dst[i]) if usa_dst else int(pre.ora[i])
        if not in_fascia(ora, sessione):
            return None
        cache = contesto["cache"]
        ultimo = cache.get("ultima_barra", -(10 ** 9))
        if i - ultimo <= cooldown:
            return None

        aperto, alto, basso, prezzo = barra_corrente(barre, i)
        if not (prezzo > 0 and np.isfinite(prezzo)):
            return None
        direzione = 0
        livello = None

        if famiglia == "session_hl":
            nome = sessione if sessione != "nessuno" else "sydney"
            tabella = pre.sess_hl_dst if usa_dst else pre.sess_hl
            hh = tabella[nome][0][i] if sessione != "nessuno" else pre.prev_h[i]
            ll = tabella[nome][1][i] if sessione != "nessuno" else pre.prev_l[i]
            if np.isfinite(hh) and np.isfinite(ll):
                if prezzo > hh + 2 * pip:
                    direzione, livello = 1, ll
                elif prezzo < ll - 2 * pip:
                    direzione, livello = -1, hh

        elif famiglia == "prevday_hl":
            hh, ll = pre.prev_h[i], pre.prev_l[i]
            if np.isfinite(hh) and np.isfinite(ll):
                if prezzo > hh + 2 * pip:
                    direzione, livello = 1, ll
                elif prezzo < ll - 2 * pip:
                    direzione, livello = -1, hh

        elif famiglia == "liquidity":
            hh, ll = pre.rmax[lb][i], pre.rmin[lb][i]
            if np.isfinite(hh) and np.isfinite(ll):
                if alto > hh and prezzo < hh - pip:
                    direzione, livello = -1, alto + 2 * pip
                elif basso < ll and prezzo > ll + pip:
                    direzione, livello = 1, basso - 2 * pip

        elif famiglia == "ifvg":
            for j in range(i - 6, i - 1):
                if j < 2:
                    continue
                if np.isfinite(pre.gap_up_lo[j]) and prezzo < pre.gap_up_lo[j] - pip:
                    direzione, livello = -1, pre.gap_up_hi[j] + 2 * pip
                    break
                if np.isfinite(pre.gap_dn_hi[j]) and prezzo > pre.gap_dn_hi[j] + pip:
                    direzione, livello = 1, pre.gap_dn_lo[j] - 2 * pip
                    break

        elif famiglia == "profile_tpo":
            p, vah, val = pre.poc[i], pre.vah[i], pre.val[i]
            prec = pre.c[i - 1]
            if np.isfinite(p) and np.isfinite(vah) and np.isfinite(val):
                if variante == "val_retest":
                    if prec <= val < prezzo and p >= val:
                        direzione, livello = 1, val - 3 * pip
                    elif prec >= val > prezzo and p <= val:
                        direzione, livello = -1, val + 3 * pip
                else:
                    if prec <= vah < prezzo and p >= vah:
                        direzione, livello = 1, vah - 3 * pip
                    elif prec >= vah > prezzo and p <= vah:
                        direzione, livello = -1, vah + 3 * pip

        elif famiglia == "structure_bos":
            hh, ll = pre.rmax[lb][i], pre.rmin[lb][i]
            prec = pre.c[i - 1]
            if np.isfinite(hh) and np.isfinite(ll):
                if variante == "pullback":
                    if prec >= hh and prezzo < hh and prezzo > ll + pip:
                        direzione, livello = 1, ll - 2 * pip
                    elif prec <= ll and prezzo > ll and prezzo < hh - pip:
                        direzione, livello = -1, hh + 2 * pip
                else:
                    if prec <= hh < prezzo:
                        direzione, livello = 1, ll - 2 * pip
                    elif prec >= ll > prezzo:
                        direzione, livello = -1, hh + 2 * pip

        elif famiglia == "patterns":
            corpo = abs(prezzo - aperto)
            wick_basso = min(aperto, prezzo) - basso
            wick_alto = alto - max(aperto, prezzo)
            ll, hh = pre.rmin[lb][i], pre.rmax[lb][i]
            if variante == "pin_bar":
                if np.isfinite(ll) and wick_basso > 2.0 * corpo and basso <= ll + 3 * pip:
                    direzione, livello = 1, basso - 2 * pip
                elif np.isfinite(hh) and wick_alto > 2.0 * corpo and alto >= hh - 3 * pip:
                    direzione, livello = -1, alto + 2 * pip
            else:
                if (i >= 2 and pre.h[i - 1] < pre.h[i - 2] and pre.l[i - 1] > pre.l[i - 2]
                        and prezzo > pre.h[i - 1]):
                    direzione, livello = 1, pre.l[i - 1] - 2 * pip
                elif (i >= 2 and pre.h[i - 1] < pre.h[i - 2] and pre.l[i - 1] > pre.l[i - 2]
                      and prezzo < pre.l[i - 1]):
                    direzione, livello = -1, pre.h[i - 1] + 2 * pip

        elif famiglia == "indicatori":
            veloce, lenta = pre.ema_f[i], pre.ema_s[i]
            if variante == "ema_cross":
                pv, pl = pre.ema_f[i - 1], pre.ema_s[i - 1]
                if np.isfinite(veloce) and np.isfinite(lenta):
                    if pv <= pl and veloce > lenta:
                        direzione = 1
                    elif pv >= pl and veloce < lenta:
                        direzione = -1
            else:
                finestra = pre.c[max(0, i - 14):i + 1]
                variazioni = np.diff(finestra)
                guadagni = variazioni[variazioni > 0].sum()
                perdite = -variazioni[variazioni < 0].sum()
                rsi = 100.0 if perdite == 0 else 100.0 - 100.0 / (1.0 + guadagni / perdite)
                if rsi < 30:
                    direzione = 1
                elif rsi > 70:
                    direzione = -1

        if direzione == 0:
            return None

        atr = pre.atr[i]
        if stop_mode == "atr":
            if not np.isfinite(atr):
                return None
            distanza = max(3.0 * pip, k_atr * float(atr))
            stop = prezzo - direzione * distanza
        else:
            if livello is None or not np.isfinite(livello):
                return None
            distanza = abs(prezzo - livello)
            if distanza < 3.0 * pip:
                distanza = 3.0 * pip
                stop = prezzo - direzione * distanza
            else:
                stop = livello
        if (direzione == 1 and stop >= prezzo) or (direzione == -1 and stop <= prezzo):
            return None
        cache["ultima_barra"] = i
        return {"dir": direzione, "barra": i, "prezzo": prezzo,
                "stop": float(stop), "nota": famiglia}

    return segnale


def dimensione_da_rischio(pre: Precalc, cfg: dict, pip: float) -> float:
    """Sizing fisso per configurazione: rischio nominale = frazione del capitale."""
    a = pre.atr[200:600]
    a = a[np.isfinite(a)]
    atr0 = float(np.median(a)) if len(a) else 20.0 * pip
    distanza = max(3.0 * pip, cfg["k_atr"] * atr0) if cfg["stop_mode"] == "atr" else max(4.0 * pip, 2.0 * atr0)
    rischio_euro = CAPITALE * cfg["rischio_pct"] / 100.0
    return float(min(60000.0, max(1000.0, rischio_euro / distanza)))


# ----------------------------------------------------------------- griglia
def genera_configurazioni(cap: int) -> list[dict]:
    rng = np.random.default_rng(SEED)
    spazio = []
    for famiglia in FAMIGLIE:
        for tf in TF_LISTA:
            for sessione in SESSIONI_UTC:
                for rr in RR_LISTA:
                    for stop_mode in STOP_LISTA:
                        for rischio in RISCHIO_LISTA:
                            for cooldown in COOLDOWN_LISTA:
                                for be in BE_LISTA:
                                    spazio.append((famiglia, tf, sessione, rr,
                                                   stop_mode, rischio, cooldown, be))
    indici_per_cella = defaultdict(list)
    for k, t in enumerate(spazio):
        indici_per_cella[(t[0], t[2])].append(k)
    scelti: set[int] = set()
    # copertura garantita famiglia x sessione, proporzionale al cap richiesto
    if cap >= len(indici_per_cella):
        per_cella = max(1, cap // len(indici_per_cella))
        for cella, indici in sorted(indici_per_cella.items()):
            quanti = min(per_cella, len(indici))
            for k in rng.choice(indici, size=quanti, replace=False):
                scelti.add(int(k))
    # completamento casuale con seed fisso (anche per cap piccoli)
    rimasti = [k for k in range(len(spazio)) if k not in scelti]
    quanti = max(0, cap - len(scelti))
    if quanti:
        for k in rng.choice(rimasti, size=min(quanti, len(rimasti)), replace=False):
            scelti.add(int(k))
    out = []
    for k in sorted(scelti):
        famiglia, tf, sessione, rr, stop_mode, rischio, cooldown, be = spazio[k]
        out.append({
            "famiglia": famiglia, "tf": tf, "sessione": sessione, "rr": rr,
            "stop_mode": stop_mode, "rischio_pct": rischio, "cooldown": cooldown,
            "be_dopo_r": be, "lookback": int(rng.choice(LOOKBACK_LISTA)),
            "k_atr": float(rng.choice((1.0, 1.8))),
            "variante": (
                str(rng.choice(VARIANTI_PATTERN)) if famiglia == "patterns"
                else str(rng.choice(VARIANTI_IND)) if famiglia == "indicatori"
                else ("pullback" if famiglia == "structure_bos" else
                      "val_retest" if famiglia == "profile_tpo" else "base")),
        })
    return out


# ----------------------------------------------------------------- esecuzione
def giorni_sopravvissuti(ris, m1: dict[str, np.ndarray]) -> int | None:
    t = m1["t"]
    giorni = {int(x) // 86400 for x in t}
    if not ris.metriche["challenge_fallita"]:
        return len(giorni)
    ts = [int(tr["t_chiusura"]) for tr in ris.trades
          if tr.get("uscita") == "challenge" and tr.get("t_chiusura")]
    if not ts:
        return None
    giorno_f = min(ts) // 86400
    return len({g for g in giorni if g < giorno_f})


class Banco:
    """Cache di serie e precalcoli: evita di ricalcolare gli indicatori."""

    def __init__(self):
        self.serie: dict[tuple[str, str], dict[str, np.ndarray]] = {}
        self.pre: dict[tuple[str, str, str], Precalc] = {}

    def m1(self, asset: str, chiave: str = "tutto") -> dict[str, np.ndarray]:
        k = (asset, chiave)
        if k not in self.serie:
            self.serie[k] = carica_asset(asset, PERIODO)
        return self.serie[k]

    def precalc(self, asset: str, tf: str, chiave: str = "tutto") -> Precalc:
        k = (asset, tf, chiave)
        if k not in self.pre:
            self.pre[k] = Precalc(self.m1(asset, chiave), MINUTI[tf])
        return self.pre[k]


def esegui_config(banco: Banco, asset: str, cfg: dict, modo: str, pip: float,
                  chiave_serie: str = "tutto", nome: str = "",
                  usa_dst: bool = False) -> dict:
    m1 = banco.m1(asset, chiave_serie)
    pre = banco.precalc(asset, cfg["tf"], chiave_serie)
    size = dimensione_da_rischio(pre, cfg, pip)
    seg = costruisci_segnale(pre, cfg, pip, size, usa_dst=usa_dst)
    timeout = max(8, int(180 / MINUTI[cfg["tf"]]))
    par = ParametriUscita(
        rr=cfg["rr"], dimensione=size, one_position=False,
        break_even_dopo_r=cfg["be_dopo_r"], break_even_a_r=0.0,
        massimo_barre_uscita=timeout,
    )
    ris = backtest_asset(
        asset, cfg["tf"], seg, par, periodo=PERIODO, modalita=modo,
        nome=nome or f"{asset}-{cfg['famiglia']}-{cfg['tf']}-{modo}",
        serie=m1, lotti=LOTTI, campiona_equity=False,
    )
    out = {"metriche": ris.metriche, "challenge": ris.challenge,
           "giorni_sopravvissuti": giorni_sopravvissuti(ris, m1),
           "size_euro_per_pip": round(size * pip, 4),
           "parametri": {"cfg": cfg, "dimensione": round(size, 2),
                         "lotti": LOTTI, "one_position": False,
                         "timeout_barre": timeout, "usa_dst": usa_dst}}
    return out


def media(valori) -> float | None:
    buoni = []
    for x in valori:
        if x is None or x == "":
            continue
        try:
            v = float(x)
        except (TypeError, ValueError):
            continue
        if np.isfinite(v):
            buoni.append(v)
    return round(float(np.mean(buoni)), 3) if buoni else None


# ----------------------------------------------------------------- report
COLONNE_CSV = [
    "id", "cfg_index", "asset", "famiglia", "tf", "sessione", "modalita", "finestra", "dst",
    "rr", "stop_mode", "rischio_pct", "cooldown", "be_dopo_r", "lookback",
    "k_atr", "variante", "size_euro_per_pip", "trade", "vinti", "persi",
    "win_rate_pct", "pnl_netto_euro", "profit_factor", "R_medio",
    "max_drawdown_euro", "max_drawdown_pct", "max_dd_giornaliero_euro",
    "max_dd_giornaliero_pct", "dd_da_iniziale_pct", "dd_da_massimo_storico_euro",
    "equity_finale_euro", "commissione_totale_euro", "slippage_totale_euro",
    "costo_per_trade_euro", "challenge_fallita", "motivo_fallimento",
    "giorni_sopravvissuti", "target_10pct", "valida_50trade",
]


def riga_csv(asset: str, cfg: dict, modo: str, finestra: str, esito: dict,
             rid: int, cfg_index: int, usa_dst: bool = False) -> dict:
    m = esito["metriche"]
    valida = m["trade_totali"] >= MIN_TRADE
    return {
        "id": rid, "cfg_index": cfg_index, "asset": asset,
        "famiglia": cfg["famiglia"], "tf": cfg["tf"],
        "sessione": cfg["sessione"], "modalita": modo, "finestra": finestra,
        "dst": usa_dst,
        "rr": cfg["rr"], "stop_mode": cfg["stop_mode"],
        "rischio_pct": cfg["rischio_pct"], "cooldown": cfg["cooldown"],
        "be_dopo_r": "" if cfg["be_dopo_r"] is None else cfg["be_dopo_r"],
        "lookback": cfg["lookback"], "k_atr": cfg["k_atr"],
        "variante": cfg["variante"],
        "size_euro_per_pip": esito["size_euro_per_pip"],
        "trade": m["trade_totali"], "vinti": m["vinti"], "persi": m["persi"],
        "win_rate_pct": m["win_rate_pct"], "pnl_netto_euro": m["pnl_netto_euro"],
        "profit_factor": "" if m["profit_factor"] is None else m["profit_factor"],
        "R_medio": m["R_medio"],
        "max_drawdown_euro": m["max_drawdown_euro"],
        "max_drawdown_pct": m["max_drawdown_pct"],
        "max_dd_giornaliero_euro": m["max_dd_giornaliero_euro"],
        "max_dd_giornaliero_pct": m["max_dd_giornaliero_pct"],
        "dd_da_iniziale_pct": m["dd_totale_da_iniziale_pct"],
        "dd_da_massimo_storico_euro": m["dd_totale_da_massimo_storico_euro"],
        "equity_finale_euro": m["equity_finale_euro"],
        "commissione_totale_euro": m["commissione_totale_euro"],
        "slippage_totale_euro": m["slippage_totale_euro"],
        "costo_per_trade_euro": m["costo_per_trade_euro"],
        "challenge_fallita": m["challenge_fallita"],
        "motivo_fallimento": m["motivo_fallimento"],
        "giorni_sopravvissuti": esito["giorni_sopravvissuti"],
        "target_10pct": bool(m["equity_finale_euro"] >= CAPITALE * 1.10
                             and not m["challenge_fallita"]),
        "valida_50trade": valida,
    }


def riepilogo_sessioni(righe: list[dict]) -> list[dict]:
    out = []
    controllo = [r for r in righe if r["modalita"] == "replay"
                 and r["sessione"] == "nessuno"]
    pf_c = media([r["profit_factor"] for r in controllo])
    dd_c = media([r["max_drawdown_pct"] for r in controllo])
    for nome in SESSIONI_UTC:
        sel = [r for r in righe if r["modalita"] == "replay" and r["sessione"] == nome]
        if not sel:
            continue
        pf = media([r["profit_factor"] for r in sel])
        dd = media([r["max_drawdown_pct"] for r in sel])
        out.append({
            "sessione": nome, "configurazioni": len(sel),
            "trade_medio": media([r["trade"] for r in sel]),
            "PF_medio": pf, "DD_pct_medio": dd,
            "DD_giornaliero_pct_medio": media([r["max_dd_giornaliero_pct"] for r in sel]),
            "win_rate_pct_media": media([r["win_rate_pct"] for r in sel]),
            "config_valide_50trade": sum(1 for r in sel if r["valida_50trade"]),
            "challenge_non_fallite": sum(1 for r in sel if not r["challenge_fallita"]),
            "delta_PF_vs_controllo": (round(pf - pf_c, 3)
                                      if pf is not None and pf_c is not None else None),
            "delta_DD_vs_controllo": (round(dd - dd_c, 3)
                                      if dd is not None and dd_c is not None else None),
        })
    return out


def riepilogo_modalita(righe: list[dict]) -> dict:
    out = {}
    for modo in ("replay", "live"):
        sel = [r for r in righe if r["modalita"] == modo]
        out[modo] = {
            "configurazioni": len(sel),
            "trade_medio": media([r["trade"] for r in sel]),
            "PF_medio": media([r["profit_factor"] for r in sel]),
            "R_medio": media([r["R_medio"] for r in sel]),
            "DD_pct_medio": media([r["max_drawdown_pct"] for r in sel]),
            "DD_giornaliero_pct_medio": media([r["max_dd_giornaliero_pct"] for r in sel]),
            "challenge_non_fallite": sum(1 for r in sel if not r["challenge_fallita"]),
        }
    return out


def top_liste(righe: list[dict]) -> dict:
    validi = [r for r in righe if r["valida_50trade"]]
    pf = sorted(validi, key=lambda r: (r["profit_factor"] or 0), reverse=True)[:10]
    dd = sorted(validi, key=lambda r: r["max_drawdown_pct"])[:10]
    return {"config_valide": len(validi),
            "top_pf": [{k: r[k] for k in ("id", "famiglia", "tf", "sessione",
                                          "modalita", "rr", "trade", "profit_factor",
                                          "win_rate_pct", "max_drawdown_pct",
                                          "equity_finale_euro")} for r in pf],
            "top_dd": [{k: r[k] for k in ("id", "famiglia", "tf", "sessione",
                                          "modalita", "rr", "trade", "profit_factor",
                                          "max_drawdown_pct", "max_dd_giornaliero_pct")}
                       for r in dd]}


def scrivi_csv(righe: list[dict], percorso: str) -> None:
    with open(percorso, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE_CSV)
        w.writeheader()
        for r in righe:
            w.writerow({k: r.get(k, "") for k in COLONNE_CSV})


def fmt(v, n=2):
    if v is None or v == "":
        return "n/d"
    if isinstance(v, bool):
        return "si" if v else "no"
    if isinstance(v, float):
        return f"{v:.{n}f}"
    return str(v)


def tabella_sessioni(sessioni: list[dict]) -> list[str]:
    L = ["| Sessione | config | trade | PF | DD% | DD giorn.% | win% | valide | ΔPF | ΔDD |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in sessioni:
        L.append(f"| {s['sessione']} | {s['configurazioni']} | {fmt(s['trade_medio'],1)} | "
                 f"{fmt(s['PF_medio'])} | {fmt(s['DD_pct_medio'])} | "
                 f"{fmt(s['DD_giornaliero_pct_medio'])} | {fmt(s['win_rate_pct_media'],1)} | "
                 f"{s['config_valide_50trade']} | {fmt(s['delta_PF_vs_controllo'])} | "
                 f"{fmt(s['delta_DD_vs_controllo'])} |")
    return L


def scrivi_report(payload: dict, percorso: str) -> None:
    L = []
    L.append("# Agente 10 — AUDUSD e NZDUSD (valute oz), ponte 2026 — sola simulazione\n")
    L.append(f"Generato il {payload['generato_utc']}. Seed fisso {SEED}. Nessun ordine reale, "
             "nessuna chiamata al ponte MT5 (porta 8001), nessuna modifica ad app.html, "
             "sw.js, installer o memoria del progetto.\n")
    L.append("## Dati, pip, costi e limiti\n")
    for asset in ASSET:
        info = payload["dati"][asset]
        L.append(f"- **{asset}**: pip {info['pip']} (manifesto, digits {info['digits']}); "
                 f"{info['candele_m1']} candele M1 ponte 2026 dal {info['prima_utc']} al "
                 f"{info['ultima_utc']}; {info['buchi']} buchi, nessuna candela inventata.")
    L.append(f"- Capitale {CAPITALE:.0f} EUR, target challenge {TARGET_PCT:.0f}%, limiti "
             f"{LIMITE_GIORNALIERO_PCT:.0f}% giornaliero e {LIMITE_TOTALE_PCT:.0f}% totale, "
             "calcolati sul piu' severo fra capitale iniziale e massimo storico dell'equity; "
             "alla violazione il motore chiude tutto, smette di aprire e qui riportiamo i "
             "giorni sopravvissuti (giorni UTC distinti prima della prima chiusura "
             "`challenge`).")
    L.append(f"- Costi: commissione {COMMISSIONE_LOTTO:.2f} EUR/lotto su ingresso e uscita "
             f"({2*COMMISSIONE_LOTTO:.2f} EUR/trade con {LOTTI:.1f} lotto) + 1 pip di "
             "slippage per lato (2 pip/trade), applicati da `backtest_asset`.")
    L.append("- **Posizioni illimitate**: `one_position=False`; nessun tetto al numero di "
             "posizioni aperte. Il controllo dell'esposizione e' affidato al sizing a "
             "rischio nominale fisso per configurazione e a una pausa temporale "
             "(cooldown 0 o 6 barre) scelta dall'ottimizzatore. Non esiste un limite "
             "di conteggio posizioni.\n")
    L.append("## Orari di sessione (UTC, non inventati)\n")
    for nome, finestra in SESSIONI_UTC.items():
        if finestra is None:
            continue
        L.append(f"- {nome}: {finestra[0]:02d}:00–{finestra[1]:02d}:00 UTC"
                 + (" (scavalca mezzanotte)" if finestra[1] <= finestra[0] else "") + ".")
    L.append("Fonti: " + "; ".join(FONTI_ORARI) + ".")
    L.append("Il dataset ponte copre il 12 ottobre–27 novembre 2026: fino al 25 ottobre "
             "l'ora legale europea e' ancora attiva, quindi le finestre derivate "
             "dall'offset invernale +1 possono essere sfalsate di un'ora in quel periodo. "
             "La verifica di robustezza con le finestre Sydney/Tokyo spostate di ±1 ora "
             "e' riportata qui sotto e nello JSON.\n")
    L.append("## Famiglie e metodo\n")
    L.append("Otto famiglie testate: " + ", ".join(FAMIGLIE) + ". Tutte usano solo barre "
             "chiuse o la barra corrente in formazione: session H/L, prev-day H/L, "
             "sweep di liquidita', inversione di FVG, profilo TPO del giorno precedente "
             "(nessuna colonna volume nei file, quindi TPO e non volume reale), BOS con "
             "pullback, pin bar/inside bar, EMA cross/reversion. Uscite risolte sull'M1 "
             "con stop prima del target e vantaggio allo stop a pari candela; i buchi "
             "restano buchi. `walk-forward` interno: 4 finestre temporali contigue del "
             "ponte, tre fold con train espandente e test sulla finestra successiva; "
             "per ogni fold la selezione avviene solo sul train e la regola scelta viene "
             " applicata invariata al test. Essendo un unico periodo breve, questo "
             "non equivale a un fuori campione vero.\n")

    for asset in ASSET:
        r = payload["riepiloghi"][asset]
        L.append(f"\n## {asset} — risultati\n")
        L.append(f"Configurazioni eseguite: {payload['configurazioni_per_asset']} × 2 modalita' "
                 f"(replay + live). Valide (≥{MIN_TRADE} trade): {r['top']['config_valide']} in replay.")
        L.append("\n### Confronto replay / live\n")
        L.append("| Modalita | config | trade | PF | R medio | DD% | DD giorn.% | challenge non fallite |")
        L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for modo, v in r["replay_live"].items():
            L.append(f"| {modo} | {v['configurazioni']} | {fmt(v['trade_medio'],1)} | "
                     f"{fmt(v['PF_medio'])} | {fmt(v['R_medio'],3)} | "
                     f"{fmt(v['DD_pct_medio'])} | {fmt(v['DD_giornaliero_pct_medio'])} | "
                     f"{v['challenge_non_fallite']} |")
        L.append("\n### Sessioni (replay, media delle configurazioni)\n")
        L.extend(tabella_sessioni(r["sessioni"]))
        L.append("\nIl confronto e' a parita' di regole ma su medie di strategie diverse: "
                 "indica quale fascia e' piu' favorevole, non che una strategia funzioni. "
                 "Le medie di PF escludono i casi con PF non definito (nessuna perdita), "
                 "quindi un PF medio alto puo' venire da pochi casi e non e' una stima "
                 "affidabile: leggere sempre il numero di configurazioni e di valide.\n")
        L.append("\n### Top 10 per profit factor (≥50 trade)\n")
        L.append("| # | famiglia | TF | sessione | modo | RR | trade | PF | win% | DD% | equity |")
        L.append("|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|")
        for i, x in enumerate(r["top"]["top_pf"], 1):
            L.append(f"| {i} | {x['famiglia']} | {x['tf']} | {x['sessione']} | "
                     f"{x['modalita']} | {x['rr']} | {x['trade']} | "
                     f"{fmt(x['profit_factor'])} | {fmt(x['win_rate_pct'],1)} | "
                     f"{fmt(x['max_drawdown_pct'])} | {fmt(x['equity_finale_euro'])} |")
        L.append("\n### Top 10 per drawdown (≥50 trade)\n")
        L.append("| # | famiglia | TF | sessione | modo | trade | PF | DD% | DD giorn.% |")
        L.append("|---:|---|---|---|---:|---:|---:|---:|")
        for i, x in enumerate(r["top"]["top_dd"], 1):
            L.append(f"| {i} | {x['famiglia']} | {x['tf']} | {x['sessione']} | "
                     f"{x['modalita']} | {x['trade']} | {fmt(x['profit_factor'])} | "
                     f"{fmt(x['max_drawdown_pct'])} | {fmt(x['max_dd_giornaliero_pct'])} |")
        wf = payload["walk_forward"][asset]
        L.append("\n### Walk-forward interno (finestre contigue del ponte)\n")
        L.append("| Fold | train | test | config train | scelta (PF train) | trade test | "
                 "PF test | DD% test | challenge test |")
        L.append("|---|---|---|---:|---|---:|---:|---:|---|")
        for f in wf["fold"]:
            L.append(f"| {f['fold']} | {f['train']} | {f['test']} | {f['config_train']} | "
                     f"{f['regola_scelta']} [{f['selezione']}] | {f['trade_test']} | "
                     f"{fmt(f['PF_test'])} | "
                     f"{fmt(f['DD_test_pct'])} | {fmt(f['challenge_test_fallita'])} |")
        L.append(f"Regole che reggono ( trade test ≥ {MIN_TRADE}, PF test ≥ 1, challenge "
                 f"test non fallita): {wf['regge']} su {len(wf['fold'])}.")
        sc = payload["scalato"][asset]
        L.append("\n### Seconda iterazione — uscita scalata (`motore_scalato.py`)\n")
        L.append(f"Top 3 regole per PF, prime 25 trade ciascuna "
                 f"({sc['trade_campione']} trade campione totali). "
                 "Stessi ingresso/stop/sizing, quote 40/30/30%, TP1=1R, TP2=2R, TP3=3R, "
                 "stop a break-even dopo TP1 e a +0.5R dopo TP2 (mai peggiorato). "
                 "Costi: 1,50 EUR/lotto e 1 pip su OGNI riempimento. "
                 "La tabella e' aggregata sulle tre regole; il dettaglio per regola "
                 "e' nello JSON (`scalato.<asset>.strategie`).\n")
        L.append("| Versione | trade | PF | PnL netto EUR | costi EUR (comm+slip) | "
                 "max DD EUR | TP1/TP2/TP3 | PnL minimo garantito EUR |")
        L.append("|---|---:|---:|---:|---:|---:|---|---:|")
        for key, nome in (("prima", "uscita unica"), ("dopo", "uscita scalata")):
            v = sc[key]
            L.append(f"| {nome} | {v['trade']} | {fmt(v['PF'])} | {fmt(v['pnl_netto_euro'])} | "
                     f"{fmt(v['costi_euro'])} | {fmt(v['max_dd_euro'])} | "
                     f"{v.get('tp', '-')} | {fmt(v.get('pnl_minimo_garantito_euro'),3)} |")
        L.append(f"`pnl_minimo_garantito` positivo: {fmt(sc['garanzia_positiva'])}.\n")
        if "quote_schemi" in sc:
            L.append("\nConfronto fra schemi di quote (stessi trade, costi pieni):\n")
            L.append("| Quote | PF | PnL netto EUR | costi fill EUR | DD EUR | "
                     "minimo garantito EUR | TP1/TP2/TP3 |")
            L.append("|---|---:|---:|---:|---:|---:|---|")
            for etichetta, s in sc["quote_schemi"].items():
                L.append(f"| {etichetta} | {fmt(s['dopo']['PF'])} | "
                         f"{fmt(s['dopo']['pnl_netto_euro'])} | "
                         f"{fmt(s['dopo']['costi_euro'])} | "
                         f"{fmt(s['dopo']['max_dd_euro'])} | "
                         f"{fmt(s['dopo']['pnl_minimo_garantito_euro'])} | "
                         f"{s['dopo']['tp']} |")
            cq = sc.get("confronto_quote", {})
            L.append("\n" + cq.get("spiegazione", "") +
                     f" Costi piu' bassi con quote concentrate: "
                     f"{fmt(cq.get('costi_calano_con_quote_piu_concentrate'))}; "
                     f"DD migliore: {fmt(cq.get('dd_migliora_con_quote_piu_concentrate'))}.\n")

    L.append("\n## Confronto AUDUSD contro NZDUSD — Sydney/Tokyo\n")
    confronto = payload["confronto_oz"]
    L.append("| Sessione | AUDUSD PF / DD% | NZDUSD PF / DD% | chi e' migliore |")
    L.append("|---|---|---|---|")
    for nome, v in confronto.items():
        L.append(f"| {nome} | {fmt(v['AUDUSD']['PF'])} / {fmt(v['AUDUSD']['DD'])} | "
                 f"{fmt(v['NZDUSD']['PF'])} / {fmt(v['NZDUSD']['DD'])} | {v['vincitore']} |")
    L.append(f"\nRisposta sintetica: {payload['risposta_sessioni']}\n")
    L.append("\n### Quanto e' robusto il PF medio Sydney 19,07 (AUDUSD)?\n")
    L.append("| Asset | config | valide ≥50 trade | con PF definito | valide con PF | "
             "senza perdite | PF medio | PF mediano | PF massimo | outlier PF>10 | "
             "PF medio senza outlier |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for asset in ASSET:
        a = payload["analisi_PF_sydney"][asset]
        L.append(f"| {asset} | {a['config_totali']} | {a['config_valide_50trade']} | "
                 f"{a['config_con_PF_definito']} | {a['valide_con_PF_definito']} | "
                 f"{a['config_senza_perdite']} | {fmt(a['PF_medio'])} | "
                 f"{fmt(a['PF_mediano'])} | {fmt(a['PF_massimo'],1)} | "
                 f"{a['outlier_PF_oltre_10']} | {fmt(a['PF_medio_senza_outlier'])} |")
    L.append("La media e' inquinata da un singolo PF molto alto: il mediano e' il "
             "numero da guardare. Il PF medio 19,07 NON va presentato come risultato "
             "robusto.\n")
    L.append("\n### Finestre Sydney/Tokyo con e senza ora legale\n")
    L.append("Senza DST: finestre UTC fisse derivate dall'offset invernale +1 (cio' "
             "che e' stato usato in tutto lo sweep). Con DST: fino al 25/10/2026 "
             "01:00 UTC le stesse finestre sono applicate a UTC+1, cioe' un'ora "
             "prima in UTC; anche gli H/L di sessione sono ricalcolati. "
             f"Passaggio CEST→CET: {payload['dst']['fine_ora_legale_utc']}.\n")
    L.append("| Asset | Sessione | config | PF medio senza/con DST | PF mediano "
             "senza/con DST | DD% medio senza/con DST | valide senza/con DST |")
    L.append("|---|---|---:|---|---|---|---|")
    for asset in ASSET:
        for nome, v in payload["dst"]["sessioni"][asset].items():
            s, c = v["senza_DST"], v["con_DST"]
            L.append(f"| {asset} | {nome} | {v['config']} | "
                     f"{fmt(s['PF_medio'])} / {fmt(c['PF_medio'])} | "
                     f"{fmt(s['PF_mediano'])} / {fmt(c['PF_mediano'])} | "
                     f"{fmt(s['DD_pct_medio'])} / {fmt(c['DD_pct_medio'])} | "
                     f"{s['valide_50trade']} / {c['valide_50trade']} |")
    L.append("\nConclusione per sessione con DST (PF mediano): "
             + "; ".join(f"{k}: {v}" for k, v in
                         payload["dst"]["conclusione_per_sessione"].items()) + ".")
    L.append("A Tokyo la differenza e' di pochi millesimi (0,436 AUDUSD contro "
             "0,438 NZDUSD): e' un pareggio tecnico, non un'inversione affidabile. "
             "La correzione DST non cambia la conclusione qualitativa: AUDUSD resta "
             "avanti a Sydney e nella fascia oz, ma il presunto vantaggio non e' "
             "robusto una volta tolti gli outlier.\n")
    L.append("\n### Robustezza delle finestre Sydney/Tokyo (±1 ora)\n")
    L.append("Campione: prime 12 configurazioni replay per sessione e asset, non tutte "
             "le 320: e' un controllo di direzione, non una stima.\n")
    L.append("| Asset | Sessione | PF -1h | PF 0h | PF +1h |")
    L.append("|---|---|---:|---:|---:|")
    for asset in ASSET:
        for nome in ("sydney", "tokyo"):
            v = payload["robustezza_sessioni_plus_minus_1h"][asset][nome]
            L.append(f"| {asset} | {nome} | {fmt(v['-1h'])} | {fmt(v['+0h'])} | "
                     f"{fmt(v['+1h'])} |")
    L.append("")
    L.append("## Limiti e avvertenze\n")
    for a in payload["avvertenze"]:
        L.append(f"- {a}")
    L.append("- Nessuna modifica ad `app.html`, `sw.js`, installer, ponte, `PROGETTO.md`, "
             "`DIARIO`, chiavi o file altrui. Solo simulazione su dati storici.\n")
    with open(percorso, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def aggiorna_comunicazione(testo: str) -> None:
    percorso = os.path.join(RISULTATI, "COMUNICAZIONE.md")
    vecchio = ""
    if os.path.exists(percorso):
        with open(percorso, encoding="utf-8") as f:
            vecchio = f.read()
    with open(percorso, "w", encoding="utf-8") as f:
        f.write(vecchio.rstrip() + "\n\n" + testo.strip() + "\n")


# ------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", type=int, default=320,
                    help="numero massimo di configurazioni per asset (default 320)")
    ap.add_argument("--resume", action="store_true",
                    help="riusa il checkpoint del sweep principale se compatibile")
    ap.add_argument("--no-com", action="store_true",
                    help="non accodare righe a COMUNICAZIONE.md (prove)")
    args = ap.parse_args()
    cap = max(8, args.cap)
    os.makedirs(RISULTATI, exist_ok=True)
    t0 = time.perf_counter()
    manifesto = carica_manifesto()
    banco = Banco()
    configs = genera_configurazioni(cap)
    print(f"AGENTE 10 — {len(configs)} configurazioni per asset, seed {SEED}", flush=True)

    checkpoint = os.path.join(QUI, "agente10_checkpoint.pkl")
    righe: list[dict] = []
    esiti: dict[tuple[str, int, str], dict] = {}
    rid = 0
    if args.resume and os.path.exists(checkpoint):
        with open(checkpoint, "rb") as f:
            snap = pickle.load(f)
        if snap.get("cap") == cap and snap.get("n_cfg") == len(configs):
            righe, esiti = snap["righe"], snap["esiti"]
            rid = max(r["id"] for r in righe)
            t0 -= float(snap.get("sweep_secondi", 0.0))  # conserva il tempo vero del sweep
            print(f"Checkpoint caricato: {len(righe)} righe", flush=True)
        else:
            print("Checkpoint incompatibile: rieseguo il sweep", flush=True)
    for asset in ASSET:
        if args.resume and righe and any(r["asset"] == asset for r in righe):
            continue
        pip = pip_size(asset, manifesto)
        info = manifesto["asset"][asset]
        per = next(p for p in info["periodi"] if p["nome"] == PERIODO)
        print(f"{asset}: pip {pip}, {per['candele_m1']} M1", flush=True)
        for n, cfg in enumerate(configs, 1):
            for modo in ("replay", "live"):
                esito = esegui_config(banco, asset, cfg, modo, pip)
                rid += 1
                riga = riga_csv(asset, cfg, modo, "tutto", esito, rid, n - 1)
                righe.append(riga)
                esiti[(asset, n - 1, modo)] = esito
            if n % 50 == 0:
                print(f"  {asset} {n}/{len(configs)} in {time.perf_counter()-t0:.0f}s",
                      flush=True)

    with open(checkpoint, "wb") as f:
        pickle.dump({"cap": cap, "n_cfg": len(configs),
                     "righe": righe, "esiti": esiti,
                     "sweep_secondi": time.perf_counter() - t0},
                    f, protocol=pickle.HIGHEST_PROTOCOL)
    print(f"Sweep principale salvato in {checkpoint} in {time.perf_counter()-t0:.0f}s",
          flush=True)

    # ---------------------------------------------------------- walk-forward
    t_finestre = [
        int(datetime(2026, 10, 12, tzinfo=timezone.utc).timestamp()),
        int(datetime(2026, 10, 25, tzinfo=timezone.utc).timestamp()),
        int(datetime(2026, 11, 6, tzinfo=timezone.utc).timestamp()),
        int(datetime(2026, 11, 18, tzinfo=timezone.utc).timestamp()),
        int(datetime(2026, 11, 28, tzinfo=timezone.utc).timestamp()),
    ]
    nomi_finestre = ["w1 12-24 ott", "w2 25 ott-5 nov",
                     "w3 6-17 nov", "w4 18-27 nov"]
    wf_out: dict[str, dict] = {}
    rng_wf = np.random.default_rng(SEED + 1)
    shortlist = sorted(rng_wf.choice(len(configs), size=min(60, len(configs)),
                                     replace=False).tolist())
    for asset in ASSET:
        pip = pip_size(asset, manifesto)
        m1_tutto = banco.m1(asset)
        folds = []
        for fine_train_idx in (1, 2, 3):
            train_t = m1_tutto["t"][(m1_tutto["t"] >= t_finestre[0])
                                    & (m1_tutto["t"] < t_finestre[fine_train_idx])]
            serie_train = {k: v[(m1_tutto["t"] >= t_finestre[0])
                                & (m1_tutto["t"] < t_finestre[fine_train_idx])]
                           for k, v in m1_tutto.items()}
            serie_test = {k: v[(m1_tutto["t"] >= t_finestre[fine_train_idx])
                               & (m1_tutto["t"] < t_finestre[fine_train_idx + 1])]
                          for k, v in m1_tutto.items()}
            chiave_tr = f"train{fine_train_idx}"
            chiave_te = f"test{fine_train_idx}"
            banco.serie[(asset, chiave_tr)] = serie_train
            banco.serie[(asset, chiave_te)] = serie_test
            candidati = []
            for k in shortlist:
                cfg = configs[k]
                es = esegui_config(banco, asset, cfg, "replay", pip, chiave_tr,
                                   nome=f"wf-train-{asset}")
                m = es["metriche"]
                if m["trade_totali"] >= MIN_TRADE and not m["challenge_fallita"]:
                    candidati.append(((m["profit_factor"] or 0), k, es))
            candidati.sort(key=lambda x: x[0], reverse=True)
            scelti = candidati[:1]
            selezione = "miglior PF su train" if scelti else "fallback (nessuna config valida su train)"
            if not scelti:
                for k in shortlist[:1]:
                    es = esegui_config(banco, asset, configs[k], "replay", pip,
                                       chiave_tr, nome="wf-train-fallback")
                    scelti.append((es["metriche"]["profit_factor"] or 0, k, es))
            pf_tr, k_best, _ = scelti[0]
            cfg_best = configs[k_best]
            es_te = esegui_config(banco, asset, cfg_best, "replay", pip, chiave_te,
                                  nome=f"wf-test-{asset}")
            m_te = es_te["metriche"]
            folds.append({
                "fold": fine_train_idx,
                "train": f"w1..w{fine_train_idx} ({len(train_t)} M1)",
                "test": nomi_finestre[fine_train_idx] + f" ({len(serie_test['t'])} M1)",
                "config_train": len(shortlist),
                "selezione": selezione,
                "regola_scelta": (f"{cfg_best['famiglia']} {cfg_best['tf']} "
                                  f"{cfg_best['sessione']} RR{cfg_best['rr']} "
                                  f"(PF train {fmt(pf_tr)})"),
                "cfg": cfg_best,
                "PF_train": round(pf_tr, 3),
                "trade_test": m_te["trade_totali"],
                "PF_test": m_te["profit_factor"],
                "DD_test_pct": m_te["max_drawdown_pct"],
                "challenge_test_fallita": m_te["challenge_fallita"],
                "regge": bool(m_te["trade_totali"] >= MIN_TRADE
                              and (m_te["profit_factor"] or 0) >= 1.0
                              and not m_te["challenge_fallita"]),
                "metriche_test": m_te,
            })
        wf_out[asset] = {
            "finestre": {n: int(np.sum((m1_tutto["t"] >= t_finestre[i])
                                       & (m1_tutto["t"] < t_finestre[i + 1])))
                         for i, n in enumerate(nomi_finestre)},
            "shortlist_seed": SEED + 1,
            "config_shortlist": len(shortlist),
            "fold": folds,
            "regge": sum(1 for f in folds if f["regge"]),
        }
        print(f"{asset} walk-forward: {wf_out[asset]['regge']}/{len(folds)} reggono",
              flush=True)

    # ------------------------------------------------- seconda iterazione scalata
    scalato_out: dict[str, dict] = {}

    def scala_strategia(asset: str, cfg: dict, es: dict, pip: float,
                        m1: dict[str, np.ndarray],
                        quote: list[float]) -> dict:
        """Confronta uscita unica e uscita scalata sugli stessi trade campione."""
        size = es["parametri"]["dimensione"]
        pre = banco.precalc(asset, cfg["tf"])
        seg = costruisci_segnale(pre, cfg, pip, size)
        par = ParametriUscita(
            rr=cfg["rr"], dimensione=size, one_position=False,
            break_even_dopo_r=cfg["be_dopo_r"], break_even_a_r=0.0,
            massimo_barre_uscita=max(8, int(180 / MINUTI[cfg["tf"]])),
        )
        ris = backtest_asset(asset, cfg["tf"], seg, par, periodo=PERIODO,
                             modalita="replay", serie=m1, lotti=LOTTI,
                             campiona_equity=False)
        campione = ris.trades[:25]
        pnl_prima = [float(t["pnl_euro"]) for t in campione]
        eq_prima = np.cumsum(pnl_prima) if pnl_prima else np.array([0.0])
        dd_prima = float(np.max(np.maximum.accumulate(eq_prima) - eq_prima))
        v_prima = sum(x for x in pnl_prima if x > 0)
        p_prima = abs(sum(x for x in pnl_prima if x < 0))

        pnl_dopo: list[float] = []
        comm_dopo = 0.0
        garanzie: list[float] = []
        tp_colpiti = [0, 0, 0]
        be_cont = prof_cont = 0
        for tr in campione:
            d = int(tr["dir"])
            ingresso = float(tr["prezzo_segnale"])
            stop0 = float(tr["stop_iniziale"])
            r_prezzo = abs(ingresso - stop0)
            if r_prezzo <= 0:
                continue
            i0 = int(tr["indice_m1_apertura"])
            i1 = min(len(m1["t"]) - 1, int(tr["indice_m1_chiusura"]) + 5)
            if i1 <= i0 + 1:
                i1 = min(len(m1["t"]) - 1, i0 + 10)
            slice_m1 = {k: v[max(0, i0 - 1):i1 + 1] for k, v in m1.items()}
            config_scalata = ConfigurazioneScalata(
                dir=d, entry=ingresso, stop_iniziale=stop0,
                quote=list(quote),
                tp=[ingresso + d * r_prezzo * m for m in (1.0, 2.0, 3.0)],
                regole_stop={1: "be", 2: {"tipo": "profitto", "r": 0.5}},
                dimensione=LOTTI, valore_unita_euro=size,
                pip_size=pip, commissione_lotto_euro=COMMISSIONE_LOTTO,
                slippage_pips=1.0,
            )
            rs = backtest_scalato(slice_m1, "M1", config_scalata, modalita="replay",
                                  campiona_equity=False)
            if not rs.trades:
                continue
            piano = rs.trades[0]
            pnl_dopo.append(float(piano["pnl_euro"]))
            # Lo scalatore puo' riaprire altri piani sullo stesso prezzo dentro
            # la fetta: per il confronto conta SOLO il primo piano, il mesmo
            # trade del motore multi-asset. I costi sono quelli dei suoi fill.
            comm_dopo += float(piano["costo_ingresso_euro"] + sum(
                q["costo_euro"] for q in piano["quote"] if q["uscita"] is not None))
            for k in range(1, 4):
                tp_colpiti[k - 1] += rs.metriche[f"tp{k}_colpiti"]
            be_cont += rs.metriche["stop_portato_a_be"]
            prof_cont += rs.metriche["stop_portato_a_profitto"]
            if rs.metriche["pnl_minimo_garantito_euro"] > 0:
                garanzie.append(rs.metriche["pnl_minimo_garantito_euro"])
        eq_dopo = np.cumsum(pnl_dopo) if pnl_dopo else np.array([0.0])
        dd_dopo = float(np.max(np.maximum.accumulate(eq_dopo) - eq_dopo))
        v_dopo = sum(x for x in pnl_dopo if x > 0)
        p_dopo = abs(sum(x for x in pnl_dopo if x < 0))

        def riepilogo(pnl, comm, dd, v, p, extra=None):
            out = {
                "trade": len(pnl), "PF": round(v / p, 3) if p > 0 else None,
                "pnl_netto_euro": round(float(sum(pnl)), 2),
                "costi_euro": round(float(comm), 2),
                "max_dd_euro": round(dd, 2),
                "somma_vinti": round(float(v), 2), "somma_perdite": round(float(p), 2),
            }
            if extra:
                out.update(extra)
            return out

        return {
            "quote": list(quote),
            "regola": {k: cfg[k] for k in
                       ("famiglia", "tf", "sessione", "rr", "stop_mode",
                        "rischio_pct", "cooldown", "be_dopo_r", "lookback", "k_atr")},
            "trade_campione": len(campione),
            "prima": riepilogo(
                pnl_prima,
                len(campione) * (2.0 * COMMISSIONE_LOTTO * LOTTI + 2.0 * pip * size),
                dd_prima, v_prima, p_prima),
            "dopo": riepilogo(
                pnl_dopo, comm_dopo, dd_dopo, v_dopo, p_dopo,
                {"tp": "/".join(str(x) for x in tp_colpiti),
                 "stop_be": be_cont, "stop_profitto": prof_cont,
                 "pnl_minimo_garantito_euro": round(min(garanzie), 2) if garanzie else 0.0}),
            "garanzia_positiva": bool(garanzie),
        }

    for asset in ASSET:
        pip = pip_size(asset, manifesto)
        m1 = banco.m1(asset)
        validi = [r for r in righe if r["asset"] == asset and r["modalita"] == "replay"
                  and r["valida_50trade"] and not r["challenge_fallita"]]
        if not validi:
            validi = [r for r in righe if r["asset"] == asset and r["modalita"] == "replay"
                      and r["valida_50trade"]]
        if not validi:
            scalato_out[asset] = {
                "trade_campione": 0, "strategie": [],
                "prima": {"trade": 0, "PF": None, "pnl_netto_euro": 0.0,
                          "costi_euro": 0.0, "max_dd_euro": 0.0},
                "dopo": {"trade": 0, "PF": None, "pnl_netto_euro": 0.0,
                         "costi_euro": 0.0, "max_dd_euro": 0.0,
                         "pnl_minimo_garantito_euro": 0.0},
                "garanzia_positiva": False,
                "nota": "nessuna configurazione con almeno 50 trade",
            }
            continue
        scelti = sorted(validi, key=lambda r: r["profit_factor"] or 0,
                        reverse=True)[:3]

        def aggrega(strategie: list[dict], chiave: str) -> dict:
            v = sum(s[chiave]["somma_vinti"] for s in strategie)
            p = sum(s[chiave]["somma_perdite"] for s in strategie)
            return {
                "trade": sum(s[chiave]["trade"] for s in strategie),
                "PF": round(v / p, 3) if p > 0 else None,
                "pnl_netto_euro": round(sum(s[chiave]["pnl_netto_euro"]
                                            for s in strategie), 2),
                "costi_euro": round(sum(s[chiave]["costi_euro"]
                                        for s in strategie), 2),
                "max_dd_euro": round(max(s[chiave]["max_dd_euro"]
                                         for s in strategie), 2),
            }

        schemi = ([0.4, 0.3, 0.3], [0.5, 0.3, 0.2], [0.6, 0.2, 0.2])
        schema_out: dict[str, dict] = {}
        for quote in schemi:
            strategie = []
            for r in scelti:
                n_cfg = int(r["cfg_index"])
                st = scala_strategia(asset, configs[n_cfg],
                                     esiti[(asset, n_cfg, "replay")], pip, m1,
                                     quote=quote)
                st["cfg_index"] = n_cfg
                st["PF_replay_completo"] = r["profit_factor"]
                strategie.append(st)
            prima_agg = aggrega(strategie, "prima")
            dopo_agg = aggrega(strategie, "dopo")
            garanzie = [s["dopo"]["pnl_minimo_garantito_euro"] for s in strategie
                        if s["garanzia_positiva"]]
            dopo_agg.update({
                "pnl_minimo_garantito_euro": round(min(garanzie), 2) if garanzie else 0.0,
                "stop_be": sum(s["dopo"]["stop_be"] for s in strategie),
                "stop_profitto": sum(s["dopo"]["stop_profitto"] for s in strategie),
                "tp": "/".join(str(sum(int(s["dopo"]["tp"].split("/")[k])
                                       for s in strategie)) for k in range(3)),
            })
            etichetta = "/".join(str(int(x * 100)) for x in quote)
            schema_out[etichetta] = {
                "quote": list(quote), "strategie": strategie,
                "trade_campione": sum(s["trade_campione"] for s in strategie),
                "prima": prima_agg, "dopo": dopo_agg,
                "garanzia_positiva": bool(garanzie),
            }
        base = schema_out["40/30/30"]
        scalato_out[asset] = {
            "regola_migliore": base["strategie"][0]["regola"],
            "strategie": base["strategie"],
            "trade_campione": base["trade_campione"],
            "prima": base["prima"], "dopo": base["dopo"],
            "garanzia_positiva": base["garanzia_positiva"],
            "quote_schemi": schema_out,
            "confronto_quote": {
                "costi_euro": {k: v["dopo"]["costi_euro"] for k, v in schema_out.items()},
                "dd_euro": {k: v["dopo"]["max_dd_euro"] for k, v in schema_out.items()},
                "costi_calano_con_quote_piu_concentrate": bool(
                    schema_out["60/20/20"]["dopo"]["costi_euro"]
                    < schema_out["40/30/30"]["dopo"]["costi_euro"]),
                "dd_migliora_con_quote_piu_concentrate": bool(
                    schema_out["60/20/20"]["dopo"]["max_dd_euro"]
                    < schema_out["40/30/30"]["dopo"]["max_dd_euro"]),
                "spiegazione": ("Il numero di fill e' lo stesso (3 ingressi e fino a "
                                "3 uscite per trade): cambiando le proporzioni cambia "
                                "la dimensione di ogni fill, non il loro conteggio, "
                                "quindi la commissione totale resta uguale."),
            },
            "nota": ("Confronto sulle prime 25 trade di ciascuna delle top 3 regole; "
                     "TP1=1R, TP2=2R, TP3=3R, stop a BE dopo TP1 e a +0,5R dopo TP2 "
                     "senza mai peggiorare. Tre schemi di quote (40/30/30, 50/30/20, "
                     "60/20/20) con costi pieni: 1,50 EUR/lotto e 1 pip su OGNI "
                     "riempimento. Lo scalatore puo' riaprire piu' piani sullo stesso "
                     "prezzo: si conta solo il PRIMO piano, corrispondente al trade "
                     "del motore multi-asset, e solo i costi dei suoi fill. "
                     "`costi_euro` include commissione e slippage in entrambe le "
                     "versioni. DD sulla sequenza dei trade campione, non su equity "
                     "M1 continua."),
        }
        for etichetta, s in schema_out.items():
            print(f"{asset} quote {etichetta}: costi {s['dopo']['costi_euro']} EUR, "
                  f"DD {s['dopo']['max_dd_euro']} EUR, PnL "
                  f"{s['dopo']['pnl_netto_euro']} EUR", flush=True)

    # ------------------------------------------------------------- riepiloghi
    riep = {}
    for asset in ASSET:
        ra = [r for r in righe if r["asset"] == asset]
        riep[asset] = {
            "configurazioni": len(configs),
            "sessioni": riepilogo_sessioni(ra),
            "replay_live": riepilogo_modalita(ra),
            "top": top_liste(ra),
            "trade_totali_replay": sum(r["trade"] for r in ra if r["modalita"] == "replay"),
            "challenge_fallite_replay": sum(1 for r in ra
                                            if r["modalita"] == "replay"
                                            and r["challenge_fallita"]),
            "target_raggiunti": sum(1 for r in ra if r["target_10pct"]),
        }

    confronto = {}
    for nome in ("sydney", "tokyo", "oz_22_09", "asia_00_07",
                 "londra", "newyork", "nessuno"):
        v = {}
        for asset in ASSET:
            s = next((x for x in riep[asset]["sessioni"] if x["sessione"] == nome), None)
            v[asset] = {"PF": s["PF_medio"] if s else None,
                        "DD": s["DD_pct_medio"] if s else None,
                        "trade": s["trade_medio"] if s else None}
        a, n = v["AUDUSD"]["PF"], v["NZDUSD"]["PF"]
        v["vincitore"] = ("AUDUSD" if a is not None and n is not None and a > n
                          else "NZDUSD" if a is not None and n is not None else "n/d")
        confronto[nome] = v

    # robustezza: finestre Sydney/Tokyo spostate di +-1 ora
    robustezza = {}
    for asset in ASSET:
        pip = pip_size(asset, manifesto)
        robustezza[asset] = {}
        for nome in ("sydney", "tokyo"):
            originale = SESSIONI_UTC[nome]
            robustezza[asset][nome] = {}
            for delta in (-1, 0, 1):
                SESSIONI_UTC[nome] = ((originale[0] + delta) % 24,
                                      (originale[1] + delta) % 24)
                candidati = [r for r in righe if r["asset"] == asset
                             and r["modalita"] == "replay" and r["sessione"] == nome]
                usati = candidati[:12]
                pf_val = []
                for r in usati:
                    n_cfg = int(r["cfg_index"])
                    cfg = configs[n_cfg] if 0 <= n_cfg < len(configs) else None
                    if cfg is None:
                        continue
                    es = esegui_config(banco, asset, cfg, "replay", pip)
                    if es["metriche"]["trade_totali"]:
                        pf_val.append(es["metriche"]["profit_factor"])
                robustezza[asset][nome][f"{delta:+d}h"] = media(pf_val)
            SESSIONI_UTC[nome] = originale

    # --------------------------- verifica PF Sydney: quante config lo reggono?
    def mediana(valori) -> float | None:
        buoni = []
        for x in valori:
            if x is None or x == "":
                continue
            try:
                v = float(x)
            except (TypeError, ValueError):
                continue
            if np.isfinite(v):
                buoni.append(v)
        return round(float(np.median(buoni)), 3) if buoni else None

    analisi_pf = {}
    for asset in ASSET:
        sel = [r for r in righe if r["asset"] == asset and r["modalita"] == "replay"
               and r["sessione"] == "sydney"]
        pf_def = [r["profit_factor"] for r in sel
                  if r["profit_factor"] not in (None, "")]
        valide = [r for r in sel if r["valida_50trade"]]
        valide_pf = [r["profit_factor"] for r in valide
                     if r["profit_factor"] not in (None, "")]
        outlier = [x for x in pf_def if float(x) > 10.0]
        senza_outlier = [x for x in pf_def if float(x) <= 10.0]
        analisi_pf[asset] = {
            "config_totali": len(sel),
            "config_valide_50trade": len(valide),
            "config_con_PF_definito": len(pf_def),
            "valide_con_PF_definito": len(valide_pf),
            "config_senza_perdite": sum(1 for r in sel if r["persi"] == 0),
            "valide_senza_perdite": sum(1 for r in valide if r["persi"] == 0),
            "PF_medio": media(pf_def), "PF_mediano": mediana(pf_def),
            "PF_mediano_valide": mediana(valide_pf),
            "PF_massimo": max((float(x) for x in pf_def), default=None),
            "outlier_PF_oltre_10": len(outlier),
            "PF_medio_senza_outlier": media(senza_outlier),
        }

    # ---------------- finestre con/senza ora legale (fino al 25/10/2026)
    dst_out: dict[str, dict] = {}
    righe_dst: list[dict] = []
    rid_dst = max(r["id"] for r in righe)
    for asset in ASSET:
        pip = pip_size(asset, manifesto)
        dst_out[asset] = {}
        for nome in ("sydney", "tokyo", "oz_22_09"):
            senza = [r for r in righe if r["asset"] == asset
                     and r["modalita"] == "replay" and r["sessione"] == nome]
            con = []
            for r in senza:
                rid_dst += 1
                es = esegui_config(banco, asset, configs[int(r["cfg_index"])],
                                   "replay", pip, usa_dst=True)
                nr = riga_csv(asset, configs[int(r["cfg_index"])], "replay",
                              "dst_2026_CEST", es, rid_dst,
                              int(r["cfg_index"]), usa_dst=True)
                con.append(nr)
                righe_dst.append(nr)
            pf_s = media([r["profit_factor"] for r in senza])
            pf_c = media([r["profit_factor"] for r in con])
            med_s = mediana([r["profit_factor"] for r in senza])
            med_c = mediana([r["profit_factor"] for r in con])
            dst_out[asset][nome] = {
                "config": len(senza),
                "senza_DST": {"PF_medio": pf_s, "PF_mediano": med_s,
                              "DD_pct_medio": media([r["max_drawdown_pct"] for r in senza]),
                              "valide_50trade": sum(1 for r in senza if r["valida_50trade"])},
                "con_DST": {"PF_medio": pf_c, "PF_mediano": med_c,
                            "DD_pct_medio": media([r["max_drawdown_pct"] for r in con]),
                            "valide_50trade": sum(1 for r in con if r["valida_50trade"]) },
            }
    righe.extend(righe_dst)

    oz_s = {a: {n: next((x for x in riep[a]["sessioni"] if x["sessione"] == n), None)
                for n in ("sydney", "tokyo", "oz_22_09", "nessuno")} for a in ASSET}
    def migliore_tra(asset):
        vals = [(n, s["PF_medio"] or 0) for n, s in oz_s[asset].items() if s]
        return max(vals, key=lambda x: x[1])[0] if vals else "n/d"
    dst_conclusione = {}
    for nome in ("sydney", "tokyo", "oz_22_09"):
        a = dst_out["AUDUSD"][nome]["con_DST"]["PF_mediano"]
        n = dst_out["NZDUSD"][nome]["con_DST"]["PF_mediano"]
        dst_conclusione[nome] = (
            "AUDUSD" if a is not None and n is not None and a > n
            else "NZDUSD" if a is not None and n is not None else "n/d")
    a_s = analisi_pf["AUDUSD"]
    risposta = (
        f"A parita' di regole, la sessione oz con PF medio piu' alto e' "
        f"{migliore_tra('AUDUSD')} per AUDUSD e {migliore_tra('NZDUSD')} per NZDUSD, "
        f"MA il PF medio Sydney 19,07 di AUDUSD e' sorretto da sole "
        f"{a_s['config_valide_50trade']} configurazioni con almeno 50 trade su "
        f"{a_s['config_totali']}, con {a_s['outlier_PF_oltre_10']} outlier "
        f"(PF massimo {fmt(a_s['PF_massimo'],1)}) e PF mediano "
        f"{fmt(a_s['PF_mediano'])}: NON e' un risultato robusto. "
        f"AUDUSD ha PF medio piu' alto in "
        f"{sum(1 for x in confronto.values() if x['vincitore']=='AUDUSD')} "
        f"su {len(confronto)} fasce, ma la correzione per l'ora legale "
        f"(fino al 25/10/2026) lascia la vittoria a "
        + ", ".join(f"{k}: {v}" for k, v in dst_conclusione.items()) +
        ". Il campione e' un solo periodo ponte di circa 47 giorni: confronto "
        "relativo, non validazione."
    )

    payload = {
        "agente": 10,
        "generato_utc": datetime.now(timezone.utc).isoformat(),
        "seed": SEED,
        "asset": list(ASSET),
        "periodo": PERIODO,
        "dati": {},
        "vincoli": {
            "capitale_iniziale_euro": CAPITALE, "target_pct": TARGET_PCT,
            "limite_giornaliero_pct": LIMITE_GIORNALIERO_PCT,
            "limite_totale_pct": LIMITE_TOTALE_PCT,
            "base_limit": "capitale iniziale e massimo storico (vince il piu' severo)",
            "alla_violazione": "stop, nessuna nuova apertura, giorni sopravvissuti riportati",
            "min_trade": MIN_TRADE,
            "commissione_euro_lotto_per_lato": COMMISSIONE_LOTTO,
            "lotti": LOTTI, "slippage_pip_per_lato": 1.0,
            "posizioni_massime": None,
            "posizioni_note": "one_position=False, nessun tetto al conteggio; sizing e cooldown a scelta dell'ottimizzatore",
        },
        "orari_sessione_utc": SESSIONI_UTC,
        "fonti_orari": FONTI_ORARI,
        "famiglie": list(FAMIGLIE),
        "configurazioni_per_asset": len(configs),
        "tempo_secondi": round(time.perf_counter() - t0, 2),
        "conteggio_righe_csv": len(righe),
        "riepiloghi": riep,
        "walk_forward": wf_out,
        "analisi_PF_sydney": analisi_pf,
        "dst": {
            "fine_ora_legale_utc": datetime.fromtimestamp(
                DST_FINE_2026, tz=timezone.utc).isoformat(),
            "metodo": ("senza DST: finestre UTC fisse derivate dall'offset "
                       "invernale +1; con DST: fino al 25/10/2026 01:00 UTC si "
                       "applicano le stesse finestre a UTC+1 (cioe' un'ora prima "
                       "in UTC); anche gli H/L di sessione sono ricalcolati"),
            "sessioni": dst_out,
            "conclusione_per_sessione": dst_conclusione,
        },
        "scalato": scalato_out,
        "confronto_oz": confronto,
        "robustezza_sessioni_plus_minus_1h": robustezza,
        "risposta_sessioni": risposta,
        "avvertenze": [
            "Il ponte 2026 e' l'unico periodo disponibile per AUDUSD e NZDUSD: "
            "il walk-forward e' interno e non sostituisce un fuori campione vero.",
            "Nessuna colonna volume: il profilo e' TPO sulle barre, non volume reale.",
            "Il wrapper applica il limite totale rispetto al massimo storico usando "
            "il minimo assoluto della serie: puo' scattare anche quando il minimo "
            "precede il massimo e il drawdown effettivo dal picco e' inferiore. "
            "Qui il comportamento del motore e' riportato senza modificarlo.",
            "Il target 10% e' dichiarato raggiunto solo se l'equity finale supera "
            "11.000 EUR senza violazioni; non viene usato il picco intraday.",
            "Le finestre UTC derivano dall'offset invernale +1; nel ponte fino al "
            "25 ottobre 2026 l'ora legale e' attiva, da qui la verifica ±1 ora.",
            "Le medie di PF per sessione escludono i PF non definiti (nessuna "
            "perdita): un PF medio alto su pochi casi non e' una stima affidabile.",
            "La verifica di robustezza ±1 ora usa le prime 12 configurazioni replay "
            "per sessione e asset, non tutte: e' un controllo di direzione.",
        ],
        "risultati": righe,
    }
    for asset in ASSET:
        info = manifesto["asset"][asset]
        per = next(p for p in info["periodi"] if p["nome"] == PERIODO)
        payload["dati"][asset] = {
            "pip": info["pip_size"], "digits": info["digits"],
            "candele_m1": per["candele_m1"], "prima_utc": per["prima_utc"],
            "ultima_utc": per["ultima_utc"], "buchi": per["buchi_conteggio"],
            "offset_utc_secondi": per["utc_offset_seconds_applied"],
        }

    json_path = os.path.join(RISULTATI, "agente10_oz.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    scrivi_csv(righe, os.path.join(RISULTATI, "agente10_metriche.csv"))
    scrivi_report(payload, os.path.join(RISULTATI, "agente10_report.md"))
    if not args.no_com:
        aggiorna_comunicazione(
            "**Agente 10 — approfondimento:** " + risposta +
            " Scalata con quote 40/30/30, 50/30/20 e 60/20/20 (costi pieni): "
            "costi di fill e DD per schema nello JSON e nel report. "
            "Nessuna modifica all'app o a file altrui.")
    print(f"Scritti agente10_* in {RISULTATI} in {time.perf_counter()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
