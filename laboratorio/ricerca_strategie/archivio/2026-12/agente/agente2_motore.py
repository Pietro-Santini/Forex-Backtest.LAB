"""AGENTE 2 — motore di simulazione sessioni/fasce orarie (solo dati storici).

NON invia ordini, NON legge conti, NON tocca il ponte (porta 8001).
Riutilizza i dati puliti del banco comune (carica_m1, aggrega_da_m1).

Il motore comune_backtest.py ha limiti prop sul solo capitale iniziale e una sola
posizione: qui si implementano i vincoli richiesti dal prompt (massimo 2 posizioni,
limiti 5%/10% calcolati sul piu' severo fra capitale iniziale e massimo storico,
commissione 1,50 EUR/lotto + slippage 1 pip per lato, sizing a rischio fisso).
Le uscite M1 seguono la stessa regola del motore comune: stop prima del target,
a pari candela vince lo stop, nessun prezzo inventato nei buchi.
"""

from __future__ import annotations

from collections import deque

import os
import sys

import numpy as np

from motore_comune_backtest import CAPITALE_INIZIALE, aggrega_da_m1, carica_m1

SEED = 20261129
CAPITALE = CAPITALE_INIZIALE          # 10.000 EUR
TARGET_PCT = 10.0
LIMITE_GIORNALIERO_PCT = 5.0
LIMITE_TOTALE_PCT = 10.0
MIN_TRADE = 50

COMMISSIONE_LOTTO_EUR = 1.50
OZ_PER_LOTTO = 100.0                  # 1 lotto XAU/USD standard = 100 once
PIP_PREZZO = 0.01                     # 1 pip XAU/USD = 0,01 di prezzo
COSTO_PER_OZ_EUR = COMMISSIONE_LOTTO_EUR / OZ_PER_LOTTO + 2.0 * PIP_PREZZO


# ---------------------------------------------------------------- orari sessione
# ORARI UTC ESPLICITI — provenienza documentata, non inventati:
#  - `VP_IND_SESSIONS_DEFAULT` in app.html (sola lettura): Sydney 23:00-08:00,
#    Tokyo 01:00-10:00, Londra 09:00-18:00, New York 14:00-23:00 in ORA ITALIANA
#    (Europe/Rome). Convertiti in UTC con l'offset invernale UTC+1 documentato
#    in app.html (la giornata forex cambia alle 17:00 NY): Sydney 22-07,
#    Tokyo 00-09, Londra 08-17, New York 13-22.
#  - `ricerca_sweep/squadra/analista_ifvginv_trendline.py` sul Desktop (sola
#    lettura): fasce UTC 00-07 Asia, 07-12 Londra, 12-16 NY+Londra, 16-21 NY,
#    21-24 chiusura.
#  - `ricerca_sweep/ponte_minuti.py` sul Desktop (sola lettura): finestra
#    "ore 13-21 UTC" della configurazione scelta.
#
# FONTE UNICA (punto 13 scaletta, 4 dicembre 2026): i valori non sono più
# riscritti qui — erano la copia numero uno di quattro — ma importati da
# `sessioni_mercato.py` (`SESSIONI_RICERCA_UTC`), che è la stessa sorgente usata
# dal percorso live. Resta la convenzione invernale: per un uso DST-aware
# (CEST, un'ora prima) la stessa tavola va convertita con
# `sessioni_mercato.finestre_trading_utc(istante)`.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sessioni_mercato import SESSIONI_RICERCA_UTC as _SESSIONI_CANONICHE  # noqa: E402

# Le chiavi che questo agente usa davvero: "oz_22_09" appartiene all'agente 10.
_CHIAVI_AGENTE2 = tuple(k for k in _SESSIONI_CANONICHE if k != "oz_22_09")
SESSIONI_UTC = {k: tuple(_SESSIONI_CANONICHE[k]) for k in _CHIAVI_AGENTE2}


def fascia_oraria(ora: np.ndarray, inizio: int, fine: int) -> np.ndarray:
    """Maschera UTC [inizio, fine), con finestre che scavalcano la mezzanotte."""
    durata = (fine - inizio) % 24 or 24
    return ((ora - inizio) % 24) < durata


# ------------------------------------------------------------------ indicatori
def ema(x: np.ndarray, periodo: int) -> np.ndarray:
    out = np.empty(len(x), dtype=np.float64)
    k = 2.0 / (periodo + 1.0)
    val = float(x[0])
    out[0] = val
    for i in range(1, len(x)):
        val += k * (float(x[i]) - val)
        out[i] = val
    return out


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


def rolling_media(x: np.ndarray, n: int) -> np.ndarray:
    cum = np.cumsum(np.r_[0.0, x], dtype=np.float64)
    out = np.full(len(x), np.nan, dtype=np.float64)
    out[n - 1:] = (cum[n:] - cum[:-n]) / n
    return out


def atr_semplice(h: np.ndarray, l: np.ndarray, c: np.ndarray, n: int = 14) -> np.ndarray:
    prec = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prec), np.abs(l - prec)))
    return rolling_media(tr, n)


# ------------------------------------------------------------------- dati/barre
class Serie:
    """M1 + barre dei tre timeframe, con indicatori precalcolati una sola volta."""

    def __init__(self, m1: dict[str, np.ndarray]):
        self.m1 = {
            "t": np.asarray(m1["t"], dtype=np.int64),
            "o": np.asarray(m1["o"], dtype=np.float64),
            "h": np.asarray(m1["h"], dtype=np.float64),
            "l": np.asarray(m1["l"], dtype=np.float64),
            "c": np.asarray(m1["c"], dtype=np.float64),
        }
        self.n = len(self.m1["t"])
        self.ora_m1 = (self.m1["t"] // 3600) % 24
        self.giorno_m1 = self.m1["t"] // 86400
        self.barre: dict[str, dict[str, np.ndarray]] = {}
        for tf, minuti in (("M1", 1), ("M5", 5), ("M15", 15)):
            self.barre[tf] = self._prepara_barre(minuti)

    def _prepara_barre(self, minuti: int) -> dict[str, np.ndarray]:
        m = self.m1
        if minuti == 1:
            b = {
                "t": m["t"], "o": m["o"], "h": m["h"], "l": m["l"], "c": m["c"],
                "i0": np.arange(self.n, dtype=np.int64),
                "i1": np.arange(1, self.n + 1, dtype=np.int64),
            }
        else:
            b = aggrega_da_m1(m, minuti)
        b["ora"] = (b["t"] // 3600) % 24
        b["giorno"] = b["t"] // 86400
        b["atr"] = atr_semplice(b["h"], b["l"], b["c"], 14)
        return b

    def indici_periodo(self, t: np.ndarray, periodo: str) -> np.ndarray:
        if periodo == "tutto":
            return np.arange(len(t))
        dt = t.astype(np.int64)
        if periodo == "train_2022_2023":
            return np.flatnonzero((dt >= 1640995200) & (dt < 1704067200))
        if periodo == "test_2024_2025":
            return np.flatnonzero((dt >= 1704067200) & (dt < 1767225600))
        if periodo.startswith("finestre_"):
            idx = int(periodo.split("_")[-1])
            inizi = [1640995200, 1656633600, 1672531200, 1688169600,
                     1704067200, 1719792000, 1735689600, 1751328000]
            fine = inizi[idx + 1] if idx + 1 < len(inizi) else 1767225600
            return np.flatnonzero((dt >= inizi[idx]) & (dt < fine))
        raise ValueError(f"periodo sconosciuto: {periodo}")


# ---------------------------------------------------------------------- segnali
def genera_candidati(serie: Serie, tf: str, famiglia: str, lookback: int,
                     stop_k: float, rr: float, modalita: str,
                     max_candidati: int = 40000) -> dict[str, np.ndarray]:
    """Costruisce gli ingressi e risolve le uscite sull'M1 (stop prima del target)."""
    b = serie.barre[tf]
    m = serie.m1
    c, h, l = b["c"], b["h"], b["l"]
    n = len(c)
    atr = b["atr"]
    prec = np.r_[c[0], c[:-1]]
    with np.errstate(all="ignore"):
        if famiglia == "breakout":
            up = np.r_[-np.inf, rolling_max(h[:-1], lookback)]
            dn = np.r_[np.inf, rolling_min(l[:-1], lookback)]
            longi = (c > up) & (prec <= up)
            shorti = (c < dn) & (prec >= dn)
        elif famiglia == "pullback":
            veloce = ema(c, lookback)
            lenta = ema(c, lookback * 3)
            longi = (veloce > lenta) & (l <= veloce) & (c > veloce)
            shorti = (veloce < lenta) & (h >= veloce) & (c < veloce)
        elif famiglia == "reversion":
            media = rolling_media(c, lookback)
            media_prec = np.r_[media[0], media[:-1]]
            atr_prec = np.r_[atr[0], atr[:-1]]
            soglia = media - 1.5 * atr
            soglia_prec = media_prec - 1.5 * atr_prec
            longi = (c < soglia) & (prec >= soglia_prec)
            shorti = (c > soglia) & (prec <= soglia_prec)
        else:
            raise ValueError(f"famiglia sconosciuta: {famiglia}")

    direzione = np.where(longi, 1, np.where(shorti, -1, 0)).astype(np.int8)
    idx_bar = np.flatnonzero(direzione != 0)
    if len(idx_bar) == 0:
        return _candidati_vuoti()

    seme = SEED + sum(ord(ch) * (i + 1) for i, ch in enumerate(f"{tf}{famiglia}{lookback}"))
    rng = np.random.default_rng(seme)
    if len(idx_bar) > max_candidati:
        idx_bar = np.sort(rng.choice(idx_bar, size=max_candidati, replace=False))

    d = direzione[idx_bar].astype(np.float64)
    prezzo_bar = c[idx_bar]
    rischio = atr[idx_bar] * stop_k
    buoni = np.isfinite(rischio) & (rischio > 0) & np.isfinite(prezzo_bar)
    idx_bar, d, prezzo_bar, rischio = idx_bar[buoni], d[buoni], prezzo_bar[buoni], rischio[buoni]
    if len(idx_bar) == 0:
        return _candidati_vuoti()

    if modalita == "replay":
        ingresso_idx = b["i1"][idx_bar].astype(np.int64) - 1
        prezzo = prezzo_bar
    else:  # live: segnale a meta' barra in formazione, uscite dall'M1 dopo
        ampiezza = b["i1"][idx_bar] - b["i0"][idx_bar]
        ingresso_idx = (b["i0"][idx_bar] + np.maximum(1, ampiezza // 2)).astype(np.int64)
        prezzo = m["c"][np.minimum(ingresso_idx, serie.n - 1)]
    ingresso_idx = np.clip(ingresso_idx, 0, serie.n - 1)

    stop = prezzo - d * rischio
    target = prezzo + d * rischio * rr
    validi = ((d == 1) & (stop < prezzo) & (target > prezzo)) | \
             ((d == -1) & (stop > prezzo) & (target < prezzo))
    if not validi.all():
        idx_bar, d, prezzo, stop, target, rischio, ingresso_idx = (
            x[validi] for x in (idx_bar, d, prezzo, stop, target, rischio, ingresso_idx))
    if len(idx_bar) == 0:
        return _candidati_vuoti()

    # --- uscite vettoriali: per ogni offset M1 si controlla prima lo stop ---
    H, L, C = m["h"], m["l"], m["c"]
    nc = len(idx_bar)
    esito = np.zeros(nc, dtype=np.int8)       # 0 aperto, 1 target, -1 stop, 2 timeout
    uscita_idx = np.full(nc, serie.n - 1, dtype=np.int64)
    prezzo_uscita = np.full(nc, np.nan, dtype=np.float64)
    max_offset = 240                          # 4 ore di M1
    for j in range(1, max_offset + 1):
        attivi = np.flatnonzero(esito == 0)
        if attivi.size == 0:
            break
        mm = ingresso_idx[attivi] + j
        dentro = mm < serie.n
        if not dentro.any():
            break
        attivi, mm = attivi[dentro], mm[dentro]
        dd = d[attivi]
        colpito_stop = ((dd == 1) & (L[mm] <= stop[attivi])) | \
                       ((dd == -1) & (H[mm] >= stop[attivi]))
        colpito_tp = ((dd == 1) & (H[mm] >= target[attivi])) | \
                     ((dd == -1) & (L[mm] <= target[attivi]))
        if colpito_stop.any():
            q = attivi[colpito_stop]
            esito[q] = -1
            uscita_idx[q] = mm[colpito_stop]
            prezzo_uscita[q] = stop[q]
        restanti = np.flatnonzero(esito == 0)
        if restanti.size == 0:
            break
        mm2 = ingresso_idx[restanti] + j
        dentro2 = mm2 < serie.n
        restanti, mm2 = restanti[dentro2], mm2[dentro2]
        dd2 = d[restanti]
        colpito2 = ((dd2 == 1) & (H[mm2] >= target[restanti])) | \
                   ((dd2 == -1) & (L[mm2] <= target[restanti]))
        if colpito2.any():
            q = restanti[colpito2]
            esito[q] = 1
            uscita_idx[q] = mm2[colpito2]
            prezzo_uscita[q] = target[q]
    aperture = np.flatnonzero(esito == 0)
    if aperture.size:
        esito[aperture] = 2
        uscita_idx[aperture] = np.minimum(ingresso_idx[aperture] + max_offset, serie.n - 1)
        prezzo_uscita[aperture] = C[uscita_idx[aperture]]

    return {
        "barra": idx_bar.astype(np.int64),
        "t_barra": b["t"][idx_bar].astype(np.int64),
        "dir": d.astype(np.int8),
        "ingresso_idx": ingresso_idx.astype(np.int64),
        "uscita_idx": uscita_idx.astype(np.int64),
        "prezzo": prezzo,
        "stop": stop,
        "target": target,
        "rischio_prezzo": rischio,
        "esito": esito,
        "prezzo_uscita": prezzo_uscita,
    }


def _candidati_vuoti() -> dict[str, np.ndarray]:
    z = np.zeros(0)
    return {
        "barra": z.astype(np.int64), "t_barra": z.astype(np.int64),
        "dir": z.astype(np.int8), "ingresso_idx": z.astype(np.int64),
        "uscita_idx": z.astype(np.int64), "prezzo": z, "stop": z, "target": z,
        "rischio_prezzo": z, "esito": z.astype(np.int8), "prezzo_uscita": z,
    }


def filtra_candidati(cand: dict[str, np.ndarray],
                     selezione: np.ndarray) -> dict[str, np.ndarray]:
    return {k: v[selezione] for k, v in cand.items()}


def maschera_sessione(serie: Serie, cand: dict[str, np.ndarray],
                      modo: str) -> np.ndarray:
    """Maschera sui candidati. Le market keys sono calcolate solo dal passato."""
    t = cand["t_barra"]
    if not len(t):
        return np.zeros(0, dtype=bool)
    ora = (t // 3600) % 24
    if modo == "nessuno":
        return np.ones(len(t), dtype=bool)
    if modo in SESSIONI_UTC:
        a, z = SESSIONI_UTC[modo]
        return fascia_oraria(ora, a, z)
    # market keys: massimi/minimi della sessione corrente e del giorno precedente
    tf = "M15"
    bar = serie.barre[tf]
    tb, hb, lb, cb = bar["t"], bar["h"], bar["l"], bar["c"]
    ob = bar["ora"]
    gb = bar["giorno"]
    n = len(tb)
    if modo == "session_hl_break":
        chiave = np.where(ob >= 22, gb, np.where(ob < 7, gb - 1, np.where(ob < 17, gb + 100, gb + 200)))
        massimo: dict[int, float] = {}
        minimo: dict[int, float] = {}
        pm = np.full(n, np.nan)
        pn = np.full(n, np.nan)
        for k in range(n):
            chi = int(chiave[k])
            pm[k] = massimo.get(chi, np.nan)
            pn[k] = minimo.get(chi, np.nan)
            massimo[chi] = hb[k] if not np.isfinite(massimo.get(chi, np.nan)) else max(massimo[chi], hb[k])
            minimo[chi] = lb[k] if not np.isfinite(minimo.get(chi, np.nan)) else min(minimo[chi], lb[k])
        # Ultima barra M15 INIZIATA a t o prima: mai una barra futura.
        indici = np.searchsorted(tb, t, side="right") - 1
        indici = np.clip(indici, 0, n - 1)
        pmc, pnc = pm[indici], pn[indici]
        prezzo = cand["prezzo"]
        return ((cand["dir"] == 1) & (prezzo > pmc)) | \
               ((cand["dir"] == -1) & (prezzo < pnc))
    if modo == "prevday_hl_break":
        giorni, primo = np.unique(gb, return_index=True)
        massimi = np.array([np.max(hb[i:j]) for i, j in zip(primo, np.r_[primo[1:], n])])
        minimi = np.array([np.min(lb[i:j]) for i, j in zip(primo, np.r_[primo[1:], n])])
        giorno_cand = t // 86400
        pos = np.searchsorted(giorni, giorno_cand, side="left") - 1
        valido = pos >= 0
        pm = np.full(len(t), np.nan)
        pn = np.full(len(t), np.nan)
        pm[valido] = massimi[pos[valido]]
        pn[valido] = minimi[pos[valido]]
        prezzo = cand["prezzo"]
        return ((cand["dir"] == 1) & (prezzo > pm)) | \
               ((cand["dir"] == -1) & (prezzo < pn))
    raise ValueError(f"modo sessione sconosciuto: {modo}")


# ------------------------------------------------------------------- simulazione
def simula(serie: Serie, cand: dict[str, np.ndarray], rischio_pct: float,
           periodo: str = "tutto", max_esposizione_euro: float | None = None) -> dict:
    """Applica sizing, costi, limiti prop piu' severi e (facoltativo) tetto di
    esposizione totale in euro. NON c'e' piu' alcun limite al numero di posizioni
    aperte: decisione del proprietario valida per tutta la ricerca."""
    n = serie.n
    t = cand["t_barra"]
    if not len(t):
        return _risultato_vuoto(rischio_pct, periodo)
    sel = serie.indici_periodo(t, periodo)
    if not len(sel):
        return _risultato_vuoto(rischio_pct, periodo)
    c = {k: v[sel] for k, v in cand.items()}
    ordine = np.argsort(c["ingresso_idx"], kind="stable")
    c = {k: v[ordine] for k, v in c.items()}

    risk_eur = CAPITALE * rischio_pct / 100.0
    size = risk_eur / c["rischio_prezzo"]
    costo = COSTO_PER_OZ_EUR * size
    d = c["dir"].astype(np.float64)
    entrata = c["prezzo"]
    uscita = c["prezzo_uscita"]
    pnl = d * (uscita - entrata) * size - costo
    Rd = pnl / risk_eur
    ingressi = c["ingresso_idx"]
    uscite = c["uscita_idx"]
    C = serie.m1["c"]

    # La curva si costruisce con array di differenze: il realized entra in
    # `real_diff` alla chiusura, il non realizzato in `non_real` sull'intervallo.
    # Cosi' ogni controllo costa O(lunghezza del segmento), non O(n) per trade.
    real_diff = np.zeros(n + 1, dtype=np.float64)
    non_real = np.zeros(n, dtype=np.float64)
    real_base = 0.0
    aperti: list[int] = []
    esposizione_aperta = 0.0
    esposizione_massima = 0.0
    posizioni_massime = 0
    trade_accettati: list[int] = []
    fallita = False
    motivo = ""
    giorno_violazione = None
    indice_violazione = None
    ultimo_controllo = 0
    hwm = CAPITALE

    for q in range(len(ingressi)):
        e, x = int(ingressi[q]), int(uscite[q])
        if fallita:
            break
        # Nessun tetto al numero di posizioni: si controlla solo l'esposizione
        # totale (facoltativa), cioe' il capitale nominale contemporaneamente aperto.
        ancora = [j for j in aperti if uscite[j] > e]
        if len(ancora) != len(aperti):
            esposizione_aperta = sum(size[j] * entrata[j] for j in ancora)
            aperti = ancora
        nuova_esposizione = size[q] * entrata[q]
        if (max_esposizione_euro is not None and
                esposizione_aperta + nuova_esposizione > max_esposizione_euro):
            continue
        if e >= x or e >= n:
            continue
        x = min(x, n - 1)

        non_real[e:x] += d[q] * (C[e:x] - entrata[q]) * size[q]
        real_diff[x] += pnl[q]
        aperti.append(q)
        esposizione_aperta += nuova_esposizione
        esposizione_massima = max(esposizione_massima, esposizione_aperta)
        posizioni_massime = max(posizioni_massime, len(aperti))
        trade_accettati.append(q)

        limite_g = LIMITE_GIORNALIERO_PCT / 100.0 * min(CAPITALE, hwm)
        limite_t = LIMITE_TOTALE_PCT / 100.0 * min(CAPITALE, hwm)
        a, z = ultimo_controllo, x + 1
        segmento = CAPITALE + real_base + np.cumsum(real_diff[a:z]) + non_real[a:z]
        if segmento.size == 0:
            continue
        hwm = max(hwm, float(np.max(segmento)))
        minimo_seg = float(np.min(segmento))
        if CAPITALE - minimo_seg > limite_t or hwm - minimo_seg > limite_t:
            fallita = True
            motivo = "limite totale 10% (iniziale e massimo storico)"
            indice_violazione = int(a + np.argmin(segmento))
        else:
            giorni_seg = serie.giorno_m1[a:z]
            for g in np.unique(giorni_seg):
                pos = np.flatnonzero(giorni_seg == g)
                valori = segmento[pos]
                if valori[0] - float(np.min(valori)) > limite_g:
                    fallita = True
                    motivo = "limite giornaliero 5% (iniziale e massimo storico)"
                    indice_violazione = int(a + pos[np.argmin(valori)])
                    break
        real_base += float(np.sum(real_diff[a:z]))
        if fallita:
            giorno_violazione = int(serie.giorno_m1[indice_violazione])
            break
        ultimo_controllo = z

    # --- ricostruzione della curva; alla violazione il conto e' chiuso ---
    if fallita and indice_violazione is not None:
        v = min(indice_violazione, n - 1)
        prezzo_v = C[v]
        for q in trade_accettati:
            if uscite[q] > v:
                pnl[q] = d[q] * (prezzo_v - entrata[q]) * size[q] - costo[q]
                Rd[q] = pnl[q] / risk_eur
                uscite[q] = v
        real_diff[:] = 0.0
        non_real[:] = 0.0
        for q in trade_accettati:
            e, x = int(ingressi[q]), int(uscite[q])
            if e >= x:
                continue
            non_real[e:x] += d[q] * (C[e:x] - entrata[q]) * size[q]
            real_diff[x] += pnl[q]
    curva = CAPITALE + np.cumsum(real_diff[:n]) + non_real
    if fallita and indice_violazione is not None:
        v = min(indice_violazione, n - 1)
        curva[v + 1:] = curva[v]

    picchi = np.maximum.accumulate(curva)
    dd_euro = float(np.max(picchi - curva)) if len(curva) else 0.0
    dd_pct = 100.0 * dd_euro / CAPITALE
    dd_iniziale = float(CAPITALE - np.min(curva)) if len(curva) else 0.0
    giorni = serie.giorno_m1
    dd_giorno_euro = 0.0
    if len(curva):
        _, primi = np.unique(giorni, return_index=True)
        for a, z in zip(primi, np.r_[primi[1:], len(curva)]):
            dd_giorno_euro = max(dd_giorno_euro, float(curva[a] - np.min(curva[a:z])))
    dd_giorno_pct = 100.0 * dd_giorno_euro / CAPITALE

    pnl_t = np.array([pnl[q] for q in trade_accettati], dtype=np.float64)
    Rd_t = np.array([Rd[q] for q in trade_accettati], dtype=np.float64)
    vinti = pnl_t[pnl_t > 0]
    persi = pnl_t[pnl_t < 0]
    pf = float(vinti.sum() / abs(persi.sum())) if persi.sum() < 0 else None
    tt = len(pnl_t)
    giorni_totali = len(np.unique(giorni)) if len(giorni) else 0
    if fallita and giorno_violazione is not None:
        giorni_sopravvissuti = len(np.unique(giorni[giorni < giorno_violazione]))
    else:
        giorni_sopravvissuti = giorni_totali

    target_raggiunto = bool(len(curva) and np.max(curva) >= CAPITALE * (1 + TARGET_PCT / 100.0))
    superata = bool(not fallita and target_raggiunto and tt >= MIN_TRADE)
    return {
        "trade_totali": tt,
        "vinti": int((pnl_t > 0).sum()),
        "persi": int((pnl_t < 0).sum()),
        "win_rate_pct": round(100.0 * (pnl_t > 0).mean(), 2) if tt else 0.0,
        "profit_factor": round(pf, 3) if pf is not None else None,
        "R_medio": round(float(Rd_t.mean()), 4) if tt else 0.0,
        "R_totale": round(float(Rd_t.sum()), 3) if tt else 0.0,
        "pnl_netto_euro": round(float(pnl_t.sum()), 2),
        "max_drawdown_euro": round(dd_euro, 2),
        "max_drawdown_pct": round(dd_pct, 2),
        "max_dd_giornaliero_euro": round(dd_giorno_euro, 2),
        "max_dd_giornaliero_pct": round(dd_giorno_pct, 2),
        "dd_totale_da_iniziale_euro": round(dd_iniziale, 2),
        "dd_totale_da_iniziale_pct": round(100.0 * dd_iniziale / CAPITALE, 2),
        "equity_finale_euro": round(float(curva[-1]), 2) if len(curva) else CAPITALE,
        "equity_massima_euro": round(float(np.max(curva)), 2) if len(curva) else CAPITALE,
        "challenge_fallita": bool(fallita),
        "motivo_fallimento": motivo,
        "challenge_superata": superata,
        "target_10pct_raggiunto": target_raggiunto,
        "giorni_sopravvissuti": int(giorni_sopravvissuti),
        "giorni_totali": int(giorni_totali),
        "costo_per_trade_euro_medio": round(float(costo.mean()), 4) if tt else 0.0,
        "rischio_per_trade_euro": round(risk_eur, 2),
        "esposizione_massima_euro": round(esposizione_massima, 2),
        "posizioni_massime_aperte": int(posizioni_massime),
    }


def _risultato_vuoto(rischio_pct: float, periodo: str) -> dict:
    return {
        "trade_totali": 0, "vinti": 0, "persi": 0, "win_rate_pct": 0.0,
        "profit_factor": None, "R_medio": 0.0, "R_totale": 0.0,
        "pnl_netto_euro": 0.0, "max_drawdown_euro": 0.0, "max_drawdown_pct": 0.0,
        "max_dd_giornaliero_euro": 0.0, "max_dd_giornaliero_pct": 0.0,
        "dd_totale_da_iniziale_euro": 0.0, "dd_totale_da_iniziale_pct": 0.0,
        "equity_finale_euro": CAPITALE, "equity_massima_euro": CAPITALE,
        "challenge_fallita": False, "motivo_fallimento": "",
        "challenge_superata": False, "target_10pct_raggiunto": False,
        "giorni_sopravvissuti": 0, "giorni_totali": 0,
        "costo_per_trade_euro_medio": 0.0,
        "rischio_per_trade_euro": round(CAPITALE * rischio_pct / 100.0, 2),
        "esposizione_massima_euro": 0.0,
        "posizioni_massime_aperte": 0,
    }


def carica() -> Serie:
    return Serie(carica_m1())
