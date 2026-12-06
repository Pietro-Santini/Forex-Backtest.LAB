"""Motore di backtest comune per la ricerca strategie (sola simulazione).

REGOLA: qui non si invia nessun ordine, non si legge nessun conto reale e non si
toccano chiavi. Tutto e' simulato su candele storiche. Vedi LEGGIMI.md.

Uso minimo:

    from motore_comune_backtest import backtest, carica_m1, ParametriUscita

    risultato = backtest(carica_m1(), "M15", la_mia_funzione_segnale,
                         ParametriUscita(rr=3.0), modalita="replay")
    print(risultato.metriche)

LA FUNZIONE SEGNALE (contratto obbligatorio):

    def segnale(i, barre, contesto):
        # `barre` = {"t","o","h","l","c"}: arrays troncati a i INCLUSO.
        #            In replay l'ultima e' chiusa; in live e' in formazione
        #            (o/h/l/c parziali, aggiornati a ogni candela M1).
        # `contesto` = {"modalita","tf","i","in_formazione","passo_m1",
        #               "params","cache","percorso"}.
        # `cache` e' un dict personale del segnale, utile per indicatori
        # incrementali (evita di ricalcolare tutta la serie a ogni barra).
        # Ritorno: None oppure
        #   {"dir": 1|-1, "stop": prezzo, "barra": i, "prezzo": prezzo,
        #    "tp": prezzo_opzionale}
        #   oppure (dir, stop) / (dir, barra, stop).
        # "barra" deve essere i: serve a dichiarare su quale barra il segnale
        # nasce, non a guardare avanti. Valori diversi sono scartati.

Perche' le candele passate sono troncate, un segnale NON PUO' vedere il futuro
con l'API normale. La prova e' in selftest.py.

PERCORSO DI ESECUZIONE (dichiarato, non ottimistico):
  - replay: ingresso alla chiusura della barra; uscite cercate sulle candele M1
    successive alla chiusura della barra;
  - live: ingresso sulla candela in formazione, dopo ogni M1 completato della
    barra; uscite cercate dall'M1 successivo a quello che ha dato il segnale.
  - dentro ogni candela M1: per un long si controlla prima il LOW (stop), poi
    l'HIGH (target), poi si aggiornano break-even/trailing per la candela dopo.
    Se stop e target cadono nella stessa candela, VINCE LO STOP.
  - i buchi dei dati restano buchi: non si inventa nessun prezzo.
"""

from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
CARTELLA_DATI = os.path.join(QUI, "dati")
CARTELLA_RISULTATI = os.path.join(QUI, "risultati")

CAPITALE_INIZIALE = 10000.0          # euro, come da specifica
COSTO_DEFAULT = 0.20                 # euro a operazione (FBL_MOTORE_COSTO dell'app)
LIMITE_GIORNALIERO_PCT = 5.0         # prop firm: 5% del capitale iniziale al giorno
LIMITE_TOTALE_PCT = 10.0             # prop firm: 10% del capitale iniziale in totale
MINUTI_TF = {"M1": 1, "M5": 5, "M15": 15, "M30": 30, "H1": 60, "H4": 240, "D1": 1440}


# ---------------------------------------------------------------------- dati

def carica_m1() -> dict[str, np.ndarray]:
    """Carica l'M1 pulito generato da dati/costrisci_dati.py."""
    return carica_tf("M1")


def carica_tf(timeframe: str) -> dict[str, np.ndarray]:
    """Carica un timeframe. `t` e' unix secondi UTC; `i0`/`i1` indicano l'M1."""
    tf = str(timeframe).upper()
    percorso = os.path.join(CARTELLA_DATI, f"candele_{tf}.npz")
    if not os.path.exists(percorso):
        raise FileNotFoundError(f"Timeframe {tf} non trovato: {percorso}")
    z = np.load(percorso, allow_pickle=False)
    # n_m1 e minuti sono scalari di corredo: non fanno parte della serie OHLC.
    return {k: z[k] for k in z.files if z[k].ndim == 1}


def aggrega_da_m1(m1: dict[str, np.ndarray], minuti: int) -> dict[str, np.ndarray]:
    """Costruisce barre da una serie M1 senza inventare candele nei buchi."""
    m1 = prepara_serie(m1)
    chiave = m1["t"] // (minuti * 60)
    nuovo = np.empty(len(chiave), dtype=bool)
    nuovo[0] = True
    nuovo[1:] = chiave[1:] != chiave[:-1]
    i0 = np.flatnonzero(nuovo).astype(np.int64)
    i1 = np.empty_like(i0)
    i1[:-1] = i0[1:]
    i1[-1] = len(chiave)
    return {
        "t": chiave[i0] * minuti * 60,
        "o": m1["o"][i0],
        "h": np.maximum.reduceat(m1["h"], i0),
        "l": np.minimum.reduceat(m1["l"], i0),
        "c": m1["c"][i1 - 1],
        "i0": i0,
        "i1": i1,
    }


def prepara_serie(serie: dict[str, Any]) -> dict[str, np.ndarray]:
    """Valida e normalizza una serie OHLC con `t` in secondi unix UTC."""
    out = {}
    for k in ("t", "o", "h", "l", "c"):
        if k not in serie:
            raise ValueError(f"Serie senza colonna {k!r}")
        out[k] = np.asarray(serie[k])
    if len(out["t"]) == 0:
        raise ValueError("Serie vuota")
    if not (len(out["t"]) == len(out["o"]) == len(out["h"]) == len(out["l"]) == len(out["c"])):
        raise ValueError("Colonne di lunghezza diversa")
    if np.any(np.diff(out["t"]) <= 0):
        raise ValueError("Timestamp non strettamente crescenti (ordinare e deduplicare prima)")
    out["t"] = out["t"].astype(np.int64)
    for k in ("o", "h", "l", "c"):
        out[k] = out[k].astype(np.float64)
    if not all(np.isfinite(out[k]).all() for k in ("o", "h", "l", "c")):
        raise ValueError("Prezzi non finiti nella serie")
    if (out["h"] < np.maximum(out["o"], out["c"])).any() or (out["l"] > np.minimum(out["o"], out["c"])).any():
        raise ValueError("OHLC incoerente (high/low non contengono open/close)")
    return out


def _minuti(timeframe: Any) -> int:
    if isinstance(timeframe, int):
        minuti = timeframe
    else:
        minuti = MINUTI_TF.get(str(timeframe).upper(), 0)
    # Accetta TF che dividono il giorno (M1..H1, H4, D1). 1440 copre anche i divisori di 60.
    if minuti <= 0 or 1440 % minuti != 0:
        raise ValueError(f"Timeframe non supportato: {timeframe!r} (usare M1/M5/M15/M30/H1/H4/D1)")
    return minuti


# ------------------------------------------------------------------ parametri

@dataclass
class ParametriUscita:
    """Regole di uscita e di costo. Tutto in euro e in multipli di R."""
    rr: float = 2.0                            # target = ingresso + dir * rischio * rr
    tp: float | None = None                    # prezzo assoluto alternativo (opzionale)
    sl_pips: float | None = None               # usato solo se il segnale non da' lo stop
    pip: float = 0.01                          # XAU/USD: 1 pip = 0.01
    break_even_dopo_r: float | None = None     # muove lo stop a pari dopo N R favorevoli
    break_even_a_r: float = 0.0                # dove mette lo stop (0 = ingresso)
    trailing_dopo_r: float | None = None       # attiva il trailing dopo N R favorevoli
    trailing_distanza_r: float = 1.0           # distanza del trailing in R
    one_position: bool = True                  # una posizione alla volta
    costo: float = COSTO_DEFAULT               # euro, andata e ritorno
    commissione: float = 0.0                   # euro addizionali a operazione
    dimensione: float = 1.0                    # "oncie"/unità; scala il PnL in euro
    massimo_barre_uscita: int | None = None    # timeout in barre del timeframe
    limite_giornaliero_pct: float | None = LIMITE_GIORNALIERO_PCT
    limite_totale_pct: float | None = LIMITE_TOTALE_PCT

    @classmethod
    def da(cls, valore: Any) -> "ParametriUscita":
        if isinstance(valore, cls):
            return valore
        if valore is None:
            return cls()
        if isinstance(valore, dict):
            return cls(**valore)
        raise TypeError("parametri deve essere ParametriUscita, dict o None")

    def come_detto(self) -> dict[str, Any]:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class Risultato:
    """Esito di una configurazione: metriche, trade, equity, decisioni."""
    nome: str
    metriche: dict[str, Any]
    trades: list[dict[str, Any]] = field(default_factory=list)
    equity: np.ndarray = field(default_factory=lambda: np.empty((0, 2), dtype=np.float64))
    decisioni: list[dict[str, Any]] = field(default_factory=list)
    parametri: dict[str, Any] = field(default_factory=dict)
    challenge: dict[str, Any] = field(default_factory=dict)

    def to_dict(self, equity_punti: int | None = 2000) -> dict[str, Any]:
        """Serializzabile in JSON. Equity (t, valore) opzionalmente ridotta."""
        eq = self.equity
        if equity_punti is not None and len(eq) > equity_punti:
            idx = np.linspace(0, len(eq) - 1, equity_punti).astype(int)
            eq = eq[idx]
        return {
            "metriche": self.metriche,
            "parametri": self.parametri,
            "challenge": self.challenge,
            "trades": self.trades,
            "decisioni": self.decisioni,
            "equity": [[int(t), float(v)] for t, v in eq],
        }


class _SerieParziale:
    """Vista in sola lettura dell'ultima barra in formazione (senza copiare)."""

    def __init__(self, array: np.ndarray, valore: float):
        self.array = array
        self.valore = float(valore)

    def __len__(self) -> int:
        return len(self.array)

    def __getitem__(self, chiave):
        ultimo = len(self.array) - 1
        if isinstance(chiave, slice):
            copia = np.array(self.array[chiave], copy=True)
            indici = list(range(*chiave.indices(len(self.array))))
            for pos, k in enumerate(indici):
                if k == ultimo:
                    copia[pos] = self.valore
            return copia
        k = int(chiave)
        if k < 0:
            k += len(self.array)
        return self.valore if k == ultimo else self.array[k]


# ---------------------------------------------------------------- segnali

def _normalizza_segnale(ris: Any, i: int, prezzo_default: float,
                        p: ParametriUscita) -> dict[str, Any] | None:
    if ris is None:
        return None
    if isinstance(ris, dict):
        d = int(ris.get("dir", ris.get("direzione", 0)))
        barra = ris.get("barra", i)
        stop = ris.get("stop", ris.get("sl"))
        prezzo = ris.get("prezzo", prezzo_default)
        tp_esplicito = ris.get("tp")
        nota = ris.get("nota", "")
    elif isinstance(ris, (tuple, list)):
        if len(ris) == 2:
            d, stop = ris
            barra, prezzo, tp_esplicito, nota = i, prezzo_default, None, ""
        elif len(ris) == 3:
            d, barra, stop = ris
            prezzo, tp_esplicito, nota = prezzo_default, None, ""
        else:
            raise ValueError("Segnale tupla non valido: usare (dir, stop) o (dir, barra, stop)")
    else:
        raise TypeError(f"Segnale di tipo non riconosciuto: {type(ris).__name__}")

    if d not in (1, -1):
        return None
    if barra is not None and int(barra) != i:
        return None                      # vieta dichiarazioni su barre future/passate
    prezzo = float(prezzo)
    if stop is None:
        if p.sl_pips is None:
            return None
        stop = prezzo - d * float(p.sl_pips) * float(p.pip)
    stop = float(stop)
    if not (np.isfinite(prezzo) and prezzo > 0 and np.isfinite(stop)):
        return None
    rischio = abs(prezzo - stop)
    if rischio <= 0 or (d == 1 and stop >= prezzo) or (d == -1 and stop <= prezzo):
        return None                      # stop dal lato sbagliato
    if tp_esplicito is not None:
        tp = float(tp_esplicito)
        if not np.isfinite(tp) or (d == 1 and tp <= prezzo) or (d == -1 and tp >= prezzo):
            return None
    elif p.tp is not None:
        tp = float(p.tp)
        if (d == 1 and tp <= prezzo) or (d == -1 and tp >= prezzo):
            return None
    else:
        tp = prezzo + d * rischio * float(p.rr)
    return {
        "dir": d, "barra": i, "prezzo": prezzo, "stop": stop,
        "tp": tp, "rischio_prezzo": rischio, "nota": str(nota),
    }


# ----------------------------------------------------------------- backtest

def backtest(m1: dict[str, np.ndarray],
             timeframe: str | int,
             segnale: Callable[[int, dict, dict], Any],
             parametri: ParametriUscita | dict | None = None,
             modalita: str = "replay",
             nome: str = "",
             campiona_equity: bool = True) -> Risultato:
    """Esegue un backtest simulato e restituisce metriche, trade ed equity.

    `m1` deve essere la serie M1 (quella di `carica_m1()`); il timeframe serve
    solo a costruire le barre su cui viene chiamato `segnale`. Le uscite sono
    sempre risolte sull'M1, senza prezzi inventati.
    """
    modalita = str(modalita).lower()
    if modalita not in ("replay", "live"):
        raise ValueError("modalita' deve essere 'replay' o 'live'")
    p = ParametriUscita.da(parametri)
    minuti = _minuti(timeframe)
    m1 = prepara_serie(m1)
    _nomi_tf = {v: k for k, v in MINUTI_TF.items()}
    tf = _nomi_tf.get(minuti, f"M{minuti}")
    if minuti == 1:
        barre = {
            "t": m1["t"], "o": m1["o"], "h": m1["h"], "l": m1["l"], "c": m1["c"],
            "i0": np.arange(len(m1["t"]), dtype=np.int64),
            "i1": np.arange(1, len(m1["t"]) + 1, dtype=np.int64),
        }
    else:
        barre = aggrega_da_m1(m1, minuti)

    t = m1["t"]
    o, h, l, c = (m1[k] for k in ("o", "h", "l", "c"))
    n_tf = len(barre["t"])
    size = float(p.dimensione)
    costo_tot = float(p.costo) + float(p.commissione)
    limite_giorno = (CAPITALE_INIZIALE * p.limite_giornaliero_pct / 100.0
                     if p.limite_giornaliero_pct is not None else None)
    limite_totale = (CAPITALE_INIZIALE * p.limite_totale_pct / 100.0
                     if p.limite_totale_pct is not None else None)

    trades: list[dict[str, Any]] = []
    decisioni: list[dict[str, Any]] = []
    aperte: list[dict[str, Any]] = []
    eq_t: list[int] = []
    eq_v: list[float] = []
    cache_segnale: dict[str, Any] = {}

    realizzato = 0.0
    equity = CAPITALE_INIZIALE
    massimo = CAPITALE_INIZIALE
    minimo = CAPITALE_INIZIALE
    max_dd = 0.0
    giorno = int(t[0] // 86400)
    giorno_start = CAPITALE_INIZIALE
    giorno_min = CAPITALE_INIZIALE
    max_dd_giorno = 0.0
    fallita = False
    motivo_fallimento = ""
    valutati = 0
    scartati = 0
    id_trade = 0

    def valore_corrente() -> float:
        nonlocal equity
        non_realizzato = 0.0
        for tr in aperte:
            non_realizzato += tr["dir"] * (c_ora - tr["prezzo"]) * size
        equity = CAPITALE_INIZIALE + realizzato + non_realizzato
        return equity

    def chiudi(tr: dict[str, Any], uscita: str, prezzo: float, indice_m1: int) -> None:
        nonlocal realizzato, id_trade
        pnl = tr["dir"] * (prezzo - tr["prezzo"]) * size - costo_tot
        realizzato += pnl
        tr.update({
            "uscita": uscita,
            "t_chiusura": int(t[indice_m1]) if indice_m1 < len(t) else int(tr["t_apertura"]),
            "indice_m1_chiusura": int(indice_m1),
            "prezzo_chiusura": float(prezzo),
            "pnl_euro": round(pnl, 6),
            "R": round(pnl / tr["rischio_euro"], 6) if tr["rischio_euro"] > 0 else 0.0,
        })
        trades.append(tr)
        try:
            aperte.remove(tr)
        except ValueError:
            pass

    c_ora = c[0]

    def apri(seg: dict[str, Any], k: int, indice_m1: int, in_formazione: bool) -> None:
        nonlocal id_trade, scartati
        if p.one_position and aperte:
            scartati += 1
            return
        prezzo = seg["prezzo"]
        rischio_euro = seg["rischio_prezzo"] * size
        if rischio_euro <= 0:
            scartati += 1
            return
        id_trade += 1
        aperte.append({
            "id": id_trade, "nome": nome, "tf": tf, "modalita": modalita,
            "dir": seg["dir"], "barra": int(k), "t_barra": int(barre["t"][k]),
            "t_apertura": int(t[indice_m1]) if indice_m1 < len(t) else int(barre["t"][k]) + minuti * 60,
            "indice_m1_apertura": int(indice_m1),
            "in_formazione": bool(in_formazione),
            "prezzo": float(prezzo), "stop_iniziale": float(seg["stop"]),
            "stop_ora": float(seg["stop"]), "tp": float(seg["tp"]),
            "rischio_prezzo": float(seg["rischio_prezzo"]),
            "rischio_euro": float(rischio_euro), "dimensione": size,
            "costo_euro": costo_tot, "nota": seg["nota"],
            "uscita": None, "t_chiusura": None, "prezzo_chiusura": None,
            "pnl_euro": None, "R": None,
        })

    for k in range(n_tf):
        i0 = int(barre["i0"][k])
        i1 = int(barre["i1"][k])

        # ---------------------------------------- M1 dentro la barra del grafico
        for m in range(i0, i1):
            c_ora = float(c[m])
            giorno_m1 = int(t[m] // 86400)
            if giorno_m1 != giorno:
                max_dd_giorno = max(max_dd_giorno, giorno_start - giorno_min)
                giorno = giorno_m1
                giorno_start = equity
                giorno_min = equity

            # --- uscite: stop prima, target dopo, poi aggiornamento stop
            for tr in list(aperte):
                d = tr["dir"]
                stop = tr["stop_ora"]
                uscita = None
                prezzo_uscita = None
                if d == 1:
                    if l[m] <= stop:
                        uscita, prezzo_uscita = "stop", stop
                    elif h[m] >= tr["tp"]:
                        uscita, prezzo_uscita = "obiettivo", tr["tp"]
                else:
                    if h[m] >= stop:
                        uscita, prezzo_uscita = "stop", stop
                    elif l[m] <= tr["tp"]:
                        uscita, prezzo_uscita = "obiettivo", tr["tp"]
                if uscita is not None:
                    chiudi(tr, uscita, prezzo_uscita, m)
                    continue

                # break-even e trailing: entrano in vigore dalla candela DOPO
                fav = h[m] if d == 1 else l[m]
                nuovo_stop = tr["stop_ora"]
                if p.break_even_dopo_r is not None:
                    soglia = tr["prezzo"] + d * p.break_even_dopo_r * tr["rischio_prezzo"]
                    be = tr["prezzo"] + d * p.break_even_a_r * tr["rischio_prezzo"]
                    if (d == 1 and fav >= soglia and be > nuovo_stop) or \
                       (d == -1 and fav <= soglia and be < nuovo_stop):
                        nuovo_stop = be
                if p.trailing_dopo_r is not None:
                    soglia = tr["prezzo"] + d * p.trailing_dopo_r * tr["rischio_prezzo"]
                    trail = fav - d * p.trailing_distanza_r * tr["rischio_prezzo"]
                    if (d == 1 and fav >= soglia and trail > nuovo_stop) or \
                       (d == -1 and fav <= soglia and trail < nuovo_stop):
                        nuovo_stop = trail
                tr["stop_ora"] = nuovo_stop

                if p.massimo_barre_uscita is not None:
                    limite_t = tr["t_apertura"] + p.massimo_barre_uscita * minuti * 60
                    if t[m] >= limite_t:
                        chiudi(tr, "timeout", c_ora, m)

            # --- equity mark-to-market e limiti prop
            equity = valore_corrente()
            massimo = max(massimo, equity)
            minimo = min(minimo, equity)
            max_dd = max(max_dd, massimo - equity)
            giorno_min = min(giorno_min, equity)

            if not fallita:
                if limite_giorno is not None and giorno_start - giorno_min > limite_giorno:
                    fallita = True
                    motivo_fallimento = f"challenge fallita: limite giornaliero {p.limite_giornaliero_pct}% superato"
                elif limite_totale is not None and CAPITALE_INIZIALE - minimo > limite_totale:
                    fallita = True
                    motivo_fallimento = f"challenge fallita: limite totale {p.limite_totale_pct}% superato"
                if fallita:
                    for tr in list(aperte):
                        chiudi(tr, "challenge", c_ora, m)

            if campiona_equity:
                eq_t.append(int(t[m]))
                eq_v.append(float(equity))

            # --- live: segnale sulla candela in formazione
            if modalita == "live" and not fallita:
                vista = {
                    "t": barre["t"][:k + 1],
                    "o": _SerieParziale(barre["o"][:k + 1], float(o[i0])),
                    "h": _SerieParziale(barre["h"][:k + 1], float(np.max(h[i0:m + 1]))),
                    "l": _SerieParziale(barre["l"][:k + 1], float(np.min(l[i0:m + 1]))),
                    "c": _SerieParziale(barre["c"][:k + 1], float(c[m])),
                }
                contesto = {
                    "modalita": "live", "tf": tf, "i": k, "in_formazione": True,
                    "passo_m1": m - i0, "params": p, "cache": cache_segnale,
                    "percorso": "open -> max/min -> close (M1), uscite dall'M1 dopo",
                }
                valutati += 1
                seg = _normalizza_segnale(segnale(k, vista, contesto), k, float(c[m]), p)
                decisioni.append({"barra": k, "t": int(barre["t"][k]),
                                  "in_formazione": True, "seg": seg})
                if seg is None:
                    scartati += 1
                else:
                    apri(seg, k, m + 1, True)

        # -------------------------------------- replay: segnale a barra chiusa
        if modalita == "replay" and not fallita:
            vista = {chiave: array[:k + 1] for chiave, array in
                     (("t", barre["t"]), ("o", barre["o"]), ("h", barre["h"]),
                      ("l", barre["l"]), ("c", barre["c"]))}
            contesto = {
                "modalita": "replay", "tf": tf, "i": k, "in_formazione": False,
                "passo_m1": i1 - i0, "params": p, "cache": cache_segnale,
                "percorso": "barra chiusa; uscite dall'M1 dopo la chiusura",
            }
            valutati += 1
            seg = _normalizza_segnale(segnale(k, vista, contesto), k,
                                      float(barre["c"][k]), p)
            decisioni.append({"barra": k, "t": int(barre["t"][k]),
                              "in_formazione": False, "seg": seg})
            if seg is None:
                scartati += 1
            else:
                apri(seg, k, i1, False)

    # chiusura delle posizioni ancora aperte a fine dati
    max_dd_giorno = max(max_dd_giorno, giorno_start - giorno_min)
    for tr in list(aperte):
        chiudi(tr, "fine_dati", float(c[-1]), len(t) - 1)
    if campiona_equity:
        equity = valore_corrente()
        eq_t.append(int(t[-1]))
        eq_v.append(float(equity))

    # ------------------------------------------------------------------ metriche
    pnl = [x["pnl_euro"] for x in trades]
    Rs = [x["R"] for x in trades]
    vinti = [x for x in pnl if x > 0]
    persi = [x for x in pnl if x < 0]
    somma_vinti = sum(vinti)
    somma_persi = abs(sum(persi))
    dd_totale = CAPITALE_INIZIALE - minimo
    challenge = {
        "fallita": fallita,
        "motivo": motivo_fallimento,
        "limite_giornaliero_euro": limite_giorno,
        "limite_totale_euro": limite_totale,
        "massima_perdita_giornaliera_euro": round(max_dd_giorno, 2),
        "massima_perdita_totale_da_iniziale_euro": round(dd_totale, 2),
        "aperture_dopo_fallimento": 0,
    }
    metriche = {
        "nome": nome,
        "modalita": modalita,
        "timeframe": tf,
        "candele_m1": int(len(t)),
        "candele_tf": int(n_tf),
        "trade_totali": len(trades),
        "vinti": len(vinti),
        "persi": len(persi),
        "win_rate_pct": round(100.0 * len(vinti) / len(trades), 2) if trades else 0.0,
        "pnl_netto_euro": round(sum(pnl), 2),
        "profit_factor": round(somma_vinti / somma_persi, 3) if somma_persi > 0 else None,
        "R_totale": round(sum(Rs), 3),
        "R_medio": round(sum(Rs) / len(Rs), 4) if Rs else 0.0,
        "max_drawdown_euro": round(max_dd, 2),
        "max_drawdown_pct": round(100.0 * max_dd / CAPITALE_INIZIALE, 2),
        "max_dd_giornaliero_euro": round(max_dd_giorno, 2),
        "max_dd_giornaliero_pct": round(100.0 * max_dd_giorno / CAPITALE_INIZIALE, 2),
        "dd_totale_da_iniziale_euro": round(dd_totale, 2),
        "dd_totale_da_iniziale_pct": round(100.0 * dd_totale / CAPITALE_INIZIALE, 2),
        "equity_finale_euro": round(equity, 2),
        "costo_per_trade_euro": costo_tot,
        "segnali_valutati": valutati,
        "segnali_aperti": len(trades),
        "segnali_scartati": scartati,
        "challenge_fallita": fallita,
        "motivo_fallimento": motivo_fallimento,
    }
    equity_curve = np.column_stack((np.asarray(eq_t, dtype=np.int64),
                                    np.asarray(eq_v, dtype=np.float64)))
    return Risultato(
        nome=nome or f"{tf}-{modalita}",
        metriche=metriche,
        trades=trades,
        equity=equity_curve,
        decisioni=decisioni,
        parametri={"timeframe": tf, "modalita": modalita, **p.come_detto()},
        challenge=challenge,
    )


# --------------------------------------------------------------- esportazione

def esegui_configurazioni(m1: dict[str, np.ndarray],
                          configurazioni: Iterable[dict[str, Any]],
                          modalita: str = "replay") -> tuple[list[Risultato], list[dict[str, Any]]]:
    """Esegue piu' configurazioni e restituisce (risultati, righe_metriche).

    Ogni configurazione e' un dict con: nome, tf, segnale (callable) e
    parametri (ParametriUscita o dict).
    """
    risultati = []
    for cfg in configurazioni:
        risultati.append(backtest(
            m1, cfg["tf"], cfg["segnale"], cfg.get("parametri"),
            modalita=cfg.get("modalita", modalita), nome=cfg.get("nome", ""),
            campiona_equity=cfg.get("campiona_equity", False),
        ))
    return risultati, [r.metriche for r in risultati]


def salva_csv(risultati: Iterable[Risultato], percorso: str) -> str:
    """CSV con una riga di metriche per configurazione."""
    righe = [r.metriche for r in risultati]
    if not righe:
        raise ValueError("Nessun risultato da salvare")
    chiavi = list(righe[0].keys())
    os.makedirs(os.path.dirname(os.path.abspath(percorso)), exist_ok=True)
    with open(percorso, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=chiavi)
        w.writeheader()
        for riga in righe:
            w.writerow({k: ("" if v is None else v) for k, v in riga.items()})
    return percorso


def salva_risultato_json(risultato: Risultato, percorso: str,
                         equity_punti: int | None = 2000) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(percorso)), exist_ok=True)
    with open(percorso, "w", encoding="utf-8") as f:
        json.dump(risultato.to_dict(equity_punti), f, ensure_ascii=False, indent=2)
        f.write("\n")
    return percorso


def salva_trades_csv(risultato: Risultato, percorso: str) -> str:
    if not risultato.trades:
        raise ValueError("Nessun trade da salvare")
    chiavi = list(risultato.trades[0].keys())
    os.makedirs(os.path.dirname(os.path.abspath(percorso)), exist_ok=True)
    with open(percorso, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=chiavi)
        w.writeheader()
        for riga in risultato.trades:
            w.writerow({k: ("" if v is None else v) for k, v in riga.items()})
    return percorso
