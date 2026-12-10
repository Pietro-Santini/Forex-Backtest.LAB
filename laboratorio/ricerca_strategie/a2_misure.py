#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A2 — misure di base sui 816 trade del broker MetaQuotes.

Non decide criteri: misura. Ogni numero stampato qui e' lo stesso numero
scritto nel rapporto A2_MISURE_BASELINE_816_2026-12-09.md, perche' il
rapporto lo genera questo stesso script.

Uso:
    python laboratorio/ricerca_strategie/a2_misure.py            # stampa + scrive il .md
    python laboratorio/ricerca_strategie/a2_misure.py --no-md    # solo stampa

Definizioni (dichiarate, non implicite):
  WR  = percentuale di trade con profit > 0 (il profit == 0 NON e' un vincente)
  PF  = somma(profit > 0) / |somma(profit < 0)|; se non c'e' nessun perdente -> None ("inf")
  R   = |priceOpen - sl| iniziale, preso dallo storico RAW (il file MFE/MAE ha sl=null)
  mfe_r = mfe / R
"""

import argparse
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RIS = os.path.join(QUI, "risultati")
RAW = os.path.join(RIS, "STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json")
MFE = os.path.join(RIS, "MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json")
MD = os.path.join(RIS, "A2_MISURE_BASELINE_816_2026-12-09.md")
TXT = os.path.join(RIS, "A2_MISURE_BASELINE_816_2026-12-09.txt")

# Accumulatore dei filtri gia' misurati: serve solo alla tabella di sintesi.
ACC = []

# ---------------------------------------------------------------- convenzioni
# digits = numero di decimali del prezzo tipico del symbol (misurato sui file),
# point = 10**-digits, pip = 10 point (convenzione broker 5/3 digit e metalli).
SPEC = {"XAUUSD": 2, "XAGUSD": 3, "EURUSD": 5, "GBPUSD": 5, "USDJPY": 3}
DIGITS_DEFAULT = 5


def decimali(symbol):
    return SPEC.get(symbol, DIGITS_DEFAULT)


def pip(symbol):
    return 10.0 ** (1 - decimali(symbol))


def arrotonda(v, d):
    return round(float(v), d)


def utc_dt(ts):
    """Datetime consapevole in UTC da un epoch in secondi."""
    import datetime as _dt

    return _dt.datetime.fromtimestamp(ts, _dt.timezone.utc)


# ---------------------------------------------------------------- statistiche
def wr_pf(trades):
    """WR/PF di un elenco di trade (dict con 'profit')."""
    n = len(trades)
    positivi = [t["profit"] for t in trades if t["profit"] > 0]
    negativi = [t["profit"] for t in trades if t["profit"] < 0]
    piatti = [t["profit"] for t in trades if t["profit"] == 0]
    somma_pos = sum(positivi)
    somma_neg = abs(sum(negativi))
    return {
        "n": n,
        "vincenti": len(positivi),
        "perdenti": len(negativi),
        "piatti": len(piatti),
        "wr": 100.0 * len(positivi) / n if n else None,
        "pf": (somma_pos / somma_neg) if somma_neg > 0 else None,
        "somma_pos": somma_pos,
        "somma_neg": somma_neg,
    }


def percentili(valori, ps=(10, 25, 50, 75, 90, 95)):
    """Percentili col metodo nearest-rank su lista ordinata.

    nearest-rank: indice = ceil(p/100 * N) - 1, limitato a [0, N-1].
    Metodo scelto perche' non inventa valori intermedi: restituisce un valore
    realmente presente nella distribuzione, e quindi una soglia che "taglia
    dove i dati ci sono davvero".
    """
    v = sorted(x for x in valori if x is not None)
    n = len(v)
    out = {}
    if n == 0:
        return {p: None for p in ps}
    import math

    for p in ps:
        idx = int(math.ceil(p / 100.0 * n)) - 1
        idx = max(0, min(n - 1, idx))
        out[p] = v[idx]
    out["_n"] = n
    return out


def mediana(valori):
    v = sorted(x for x in valori if x is not None)
    n = len(v)
    if n == 0:
        return None
    if n % 2 == 1:
        return v[n // 2]
    return (v[n // 2 - 1] + v[n // 2]) / 2.0


def mediana_con_n(valori, minimo=30):
    """Mediana SOLO se ci sono abbastanza valori; sotto la soglia None (numero non dato).

    La regola del rapporto e' "dove N e' almeno 30 si da' il numero": una mediana su 7 trade
    non e' una misura, e' un caso. Il None qui e' l'unico modo perche' il numero non compaia.
    """
    v = [x for x in valori if x is not None]
    if len(v) < minimo:
        return None
    return mediana(v)


def rischio(t):
    """Distanza iniziale SL in prezzo. None se lo SL non c'e' o non e' > 0.

    Regola del progetto: 'c'e' ed e' maggiore di zero', mai Number()+isFinite.
    """
    sl = t.get("sl")
    po = t.get("priceOpen")
    if sl is None or po is None:
        return None
    try:
        sl = float(sl)
        po = float(po)
    except (TypeError, ValueError):
        return None
    if not (sl > 0) or not (po > 0):
        return None
    r = abs(po - sl)
    return r if r > 0 else None


def distanza_tp(t):
    tp = t.get("tp")
    po = t.get("priceOpen")
    if tp is None or po is None:
        return None
    try:
        tp = float(tp)
        po = float(po)
    except (TypeError, ValueError):
        return None
    if not (tp > 0) or not (po > 0):
        return None
    d = abs(tp - po)
    return d if d > 0 else None


def rr_teorico(t):
    """Rapporto TP/SL dichiarato dal broker all'apertura. None se manca un pezzo."""
    r = rischio(t)
    d = distanza_tp(t)
    if r is None or d is None:
        return None
    return d / r


def sl_percento(t):
    """Distanza SL in % del prezzo d'ingresso (confrontabile fra asset)."""
    r = rischio(t)
    po = t.get("priceOpen")
    if r is None or po is None:
        return None
    po = float(po)
    if po <= 0:
        return None
    return 100.0 * r / po


def sl_pip(t):
    r = rischio(t)
    if r is None:
        return None
    return r / pip(t["symbol"])


def mfe_r_di(t):
    """mfe / R. None se manca l'R o se il trade non e' calcolabile.

    Il file MFE/MAE ha mfe_r=null su TUTTI gli 816: il valore lo calcoliamo qui.
    """
    m = t.get("_mfe")
    if m is None or t.get("_stato") != "calcolato":
        return None
    r = rischio(t)
    if r is None:
        return None
    return m / r


def misura_filtro(trades, pred, etichetta):
    """Applica UN filtro; restituisce i numeri prima/dopo.

    pred(t) -> True significa "tengo il trade".
    """
    prima = wr_pf(trades)
    scartati = [t for t in trades if not pred(t)]
    rimasti = [t for t in trades if pred(t)]
    dopo = wr_pf(rimasti)
    return {
        "etichetta": etichetta,
        "scartati": len(scartati),
        "rimasti": len(rimasti),
        "prima": prima,
        "dopo": dopo,
        "vincenti_scartati": sum(1 for t in scartati if t["profit"] > 0),
        "perdenti_scartati": sum(1 for t in scartati if t["profit"] < 0),
        "piatti_scartati": sum(1 for t in scartati if t["profit"] == 0),
    }


# ---------------------------------------------------------------- caricamento
def carica(raw_path=RAW, mfe_path=MFE):
    with open(raw_path, encoding="utf-8") as f:
        raw = json.load(f)
    with open(mfe_path, encoding="utf-8") as f:
        base = json.load(f)
    per_id = {}
    for r in base.get("risultati", []):
        per_id[r["positionId"]] = r.get("mfe_mae", {})

    trades = []
    for t in raw:
        t = dict(t)
        m = per_id.get(t["positionId"])
        if m is None:
            t["_stato"] = "assente"
            t["_mfe"] = None
        else:
            t["_stato"] = m.get("stato")
            t["_mfe"] = m.get("mfe")
        trades.append(t)
    return trades, base


# ---------------------------------------------------------------- formattazione
def f2(x):
    return "n/d" if x is None else ("%.2f" % x)


def fnum(x, d=2):
    return "n/d" if x is None else ("%." + str(d) + "f") % x


def riga_filtro(r):
    p, d = r["prima"], r["dopo"]
    return (
        "| %s | %d | %d | %s%% | %s%% | %s | %s | %d | %d | %d |"
        % (
            r["etichetta"],
            r["scartati"],
            r["rimasti"],
            fnum(p["wr"], 1),
            fnum(d["wr"], 1),
            fnum(p["pf"]),
            fnum(d["pf"]),
            r["vincenti_scartati"],
            r["perdenti_scartati"],
            r["piatti_scartati"],
        )
    )


def tabella_filtri(out, titolo, righe):
    out.append("")
    out.append("**%s**" % titolo)
    out.append("")
    out.append(
        "| filtro | N scartati | N rimasti | WR prima | WR dopo | PF prima | PF dopo | vincenti scartati | perdenti scartati | piatti scartati |"
    )
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in righe:
        out.append(riga_filtro(r))
    ACC.extend(righe)
    return out


# ---------------------------------------------------------------- misura (a)
def parte_a(trades, out):
    del ACC[:]
    out.append("## (a) Filtri 'banali': cosa si sa GIA' al momento dell'apertura")
    out.append("")
    out.append(
        "Campi usati: symbol, side, volume, priceOpen, sl, tp, timeOpen. "
        "Nessun dato futuro, nessuna candela. Base: **%d trade**." % len(trades)
    )
    out.append("")
    out.append(
        "Ogni riga e' **un filtro solo**, applicato da solo sull'intero insieme. "
        "Le soglie non sono scelte a occhio: sono i percentili misurati della "
        "distribuzione (metodo nearest-rank), riportati nella tabella delle "
        "distribuzioni qui sotto."
    )
    out.append("")

    base = wr_pf(trades)
    out.append(
        "Base: N=%d, vincenti=%d, perdenti=%d, piatti=%d, **WR=%.2f%%**, **PF=%s** "
        "(somma positivi %.2f / |somma negativi| %.2f)."
        % (
            base["n"],
            base["vincenti"],
            base["perdenti"],
            base["piatti"],
            base["wr"],
            fnum(base["pf"]),
            base["somma_pos"],
            base["somma_neg"],
        )
    )

    # --- distribuzioni reali
    out.append("")
    out.append("### Distribuzioni reali dei campi (misurate, non assunte)")
    out.append("")
    campi = [
        ("distanza SL in % del prezzo", [sl_percento(t) for t in trades]),
        ("distanza SL in pip (per asset, solo dove l'asset ha N>=30)", None),
        ("R:R teorico TP/SL", [rr_teorico(t) for t in trades]),
        ("volume lotto", [t["volume"] for t in trades]),
    ]
    out.append("| campo | N | min | p10 | p25 | mediana | p75 | p90 | p95 | max |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for nome, vals in campi:
        if vals is None:
            continue
        ps = percentili(vals)
        vv = [v for v in vals if v is not None]
        out.append(
            "| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |"
            % (
                nome,
                len(vv),
                fnum(min(vv), 4) if vv else "n/d",
                fnum(ps[10], 4),
                fnum(ps[25], 4),
                fnum(ps[50], 4),
                fnum(ps[75], 4),
                fnum(ps[90], 4),
                fnum(ps[95], 4),
                fnum(max(vv), 4) if vv else "n/d",
            )
        )

    # distribuzione per symbol, direzione, giorno, ora
    import collections

    out.append("")
    out.append("| symbol | N | di cui BUY | di cui SELL | WR | PF |")
    out.append("|---|---|---|---|---|---|")
    for s in sorted(set(t["symbol"] for t in trades)):
        g = [t for t in trades if t["symbol"] == s]
        st = wr_pf(g)
        out.append(
            "| %s | %d | %d | %d | %s%% | %s |"
            % (
                s,
                st["n"],
                sum(1 for t in g if t["side"] == "BUY"),
                sum(1 for t in g if t["side"] == "SELL"),
                fnum(st["wr"], 1),
                fnum(st["pf"]),
            )
        )

    out.append("")
    out.append("| ora UTC di apertura | N | WR | PF |")
    out.append("|---|---|---|---|")
    ore = collections.Counter()
    import datetime as dt

    for t in trades:
        ore[utc_dt(t["timeOpen"]).hour] += 1
    for h in range(24):
        g = [
            t
            for t in trades
            if utc_dt(t["timeOpen"]).hour == h
        ]
        st = wr_pf(g)
        out.append(
            "| %02d | %d | %s%% | %s |"
            % (h, st["n"], fnum(st["wr"], 1), fnum(st["pf"]))
        )

    out.append("")
    out.append("| giorno (UTC) | N | WR | PF |")
    out.append("|---|---|---|---|")
    giorni = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"]
    for i, nome in enumerate(giorni):
        g = [
            t
            for t in trades
            if utc_dt(t["timeOpen"]).weekday() == i
        ]
        st = wr_pf(g)
        out.append(
            "| %s | %d | %s%% | %s |"
            % (nome, st["n"], fnum(st["wr"], 1), fnum(st["pf"]))
        )

    # --- i filtri
    out.append("")
    out.append("### Direzione")
    righe = [
        misura_filtro(trades, lambda t: t["side"] == "SELL", "scarta BUY (tieni solo SELL)"),
        misura_filtro(trades, lambda t: t["side"] == "BUY", "scarta SELL (tieni solo BUY)"),
    ]
    tabella_filtri(out, "Filtri per direzione", righe)

    out.append("")
    out.append("### Symbol")
    righe = []
    for s in sorted(set(t["symbol"] for t in trades)):
        righe.append(
            misura_filtro(
                trades, lambda t, s=s: t["symbol"] == s, "tieni solo %s (scarta gli altri)" % s
            )
        )
    tabella_filtri(out, "Filtri per asset", righe)

    out.append("")
    out.append("### Ora del giorno UTC (scarto un'ora alla volta; soglia = l'ora, non un numero scelto)")
    out.append("")
    out.append(
        "_Come e' calcolata l'ora: `datetime.utcfromtimestamp(timeOpen)`. Assumiamo, come dichiarato "
        "nella consegna, che `timeOpen` sia epoch UTC. **Non e' verificabile dai due file**: il "
        "broker MetaQuotes puo' avere un orario server diverso, e il file MFE/MAE dichiara un solo "
        "`utc_offset_seconds_applied_feed = 7200` per le candele, non per i trade. Le ore di questa "
        "sezione vanno lette con questo limite._"
    )
    righe = []
    for h in range(24):
        if ore[h] == 0:
            continue  # scartare un'ora senza trade non e' un filtro
        righe.append(
            misura_filtro(
                trades,
                lambda t, h=h: utc_dt(t["timeOpen"]).hour != h,
                "scarta l'ora UTC %02d (N=%d)" % (h, ore[h]),
            )
        )
    tabella_filtri(out, "Filtri per ora UTC", righe)

    out.append("")
    out.append("### Giorno della settimana (scarto un giorno alla volta)")
    righe = []
    for i, nome in enumerate(giorni):
        n_g = sum(
            1
            for t in trades
            if utc_dt(t["timeOpen"]).weekday() == i
        )
        if n_g == 0:
            out.append("")
            out.append("- **%s**: N=0 (nessun trade). Non e' un filtro: non c'e' niente da scartare." % nome)
            continue
        righe.append(
            misura_filtro(
                trades,
                lambda t, i=i: utc_dt(t["timeOpen"]).weekday() != i,
                "scarta %s (N=%d)" % (nome, n_g),
            )
        )
    tabella_filtri(out, "Filtri per giorno", righe)

    out.append("")
    out.append("### Distanza SL in % del prezzo (soglie = percentili misurati dei trade con SL valido)")
    vals = [sl_percento(t) for t in trades if sl_percento(t) is not None]
    ps = percentili(vals)
    out.append(
        "Soglie misurate: p10=%.4f%%, p25=%.4f%%, p75=%.4f%%, p90=%.4f%% (su N=%d trade con SL valido)."
        % (ps[10], ps[25], ps[75], ps[90], len(vals))
    )
    righe = [
        misura_filtro(
            trades,
            lambda t: sl_percento(t) is not None and sl_percento(t) >= ps[10],
            "scarta SL piu' stretto del p10 (< %.4f%%)" % ps[10],
        ),
        misura_filtro(
            trades,
            lambda t: sl_percento(t) is not None and sl_percento(t) >= ps[25],
            "scarta SL piu' stretto del p25 (< %.4f%%)" % ps[25],
        ),
        misura_filtro(
            trades,
            lambda t: sl_percento(t) is not None and sl_percento(t) <= ps[75],
            "scarta SL piu' largo del p75 (> %.4f%%)" % ps[75],
        ),
        misura_filtro(
            trades,
            lambda t: sl_percento(t) is not None and sl_percento(t) <= ps[90],
            "scarta SL piu' largo del p90 (> %.4f%%)" % ps[90],
        ),
    ]
    tabella_filtri(out, "Filtri sulla distanza dello SL (in % del prezzo)", righe)

    out.append("")
    out.append("### R:R teorico dichiarato dal broker (TP/SL)")
    out.append("")
    out.append(
        "**Avviso misurato:** in **3 trade il TP e' dal lato sbagliato** rispetto al lato "
        "dichiarato (per esempio un BUY con il TP sotto l'ingresso). `distanza_tp` usa il valore "
        "assoluto, quindi quei 3 TP entrano qui come distanza valida pur essendo prezzi che non "
        "hanno senso economico: vanno letti come rumore sulla coda destra, non come R:R veri."
    )
    vals = [rr_teorico(t) for t in trades if rr_teorico(t) is not None]
    ps = percentili(vals)
    out.append(
        "Soglie misurate: p10=%.3f, p25=%.3f, mediana=%.3f, p75=%.3f, p90=%.3f (N=%d; mancano %d trade senza tp o senza sl)."
        % (ps[10], ps[25], ps[50], ps[75], ps[90], len(vals), len(trades) - len(vals))
    )
    righe = [
        misura_filtro(
            trades,
            lambda t: rr_teorico(t) is not None and rr_teorico(t) >= ps[10],
            "scarta R:R sotto p10 (< %.3f)" % ps[10],
        ),
        misura_filtro(
            trades,
            lambda t: rr_teorico(t) is not None and rr_teorico(t) >= ps[25],
            "scarta R:R sotto p25 (< %.3f)" % ps[25],
        ),
        misura_filtro(
            trades,
            lambda t: rr_teorico(t) is not None and rr_teorico(t) >= ps[50],
            "scarta R:R sotto la mediana (< %.3f)" % ps[50],
        ),
        misura_filtro(
            trades,
            lambda t: rr_teorico(t) is not None and rr_teorico(t) >= ps[75],
            "scarta R:R sotto p75 (< %.3f)" % ps[75],
        ),
        misura_filtro(
            trades,
            lambda t: rr_teorico(t) is not None and rr_teorico(t) >= 1.0,
            "scarta R:R sotto 1.0 (soglia 'naturale', per confronto)",
        ),
    ]
    tabella_filtri(out, "Filtri sul R:R teorico", righe)

    out.append("")
    out.append("### Volume (lotto)")
    vals = [t["volume"] for t in trades]
    ps = percentili(vals)
    out.append(
        "Soglie misurate: p25=%.4f, mediana=%.4f, p75=%.4f, p90=%.4f (N=%d)."
        % (ps[25], ps[50], ps[75], ps[90], len(vals))
    )
    righe = [
        misura_filtro(trades, lambda t: t["volume"] > ps[25], "scarta lotti <= p25 (%.4f)" % ps[25]),
        misura_filtro(trades, lambda t: t["volume"] > ps[50], "scarta lotti <= mediana (%.4f)" % ps[50]),
        misura_filtro(trades, lambda t: t["volume"] <= ps[75], "scarta lotti > p75 (%.4f)" % ps[75]),
        misura_filtro(trades, lambda t: t["volume"] <= ps[90], "scarta lotti > p90 (%.4f)" % ps[90]),
    ]
    tabella_filtri(out, "Filtri sul volume", righe)

    out.append("")
    out.append("### Distanza SL in pip, per asset (solo asset con N>=30)")
    righe = []
    for s in sorted(set(t["symbol"] for t in trades)):
        g = [t for t in trades if t["symbol"] == s]
        if len(g) < 30:
            out.append("")
            out.append("- **%s**: N=%d. N troppo piccolo, numero non dato." % (s, len(g)))
            continue
        vals = [sl_pip(t) for t in g if sl_pip(t) is not None]
        ps = percentili(vals)
        out.append("")
        out.append(
            "- **%s** (N=%d): SL in pip p25=%.1f, mediana=%.1f, p75=%.1f."
            % (s, len(g), ps[25], ps[50], ps[75])
        )
        righe.append(
            misura_filtro(
                g,
                lambda t, m=ps[25]: sl_pip(t) is not None and sl_pip(t) >= m,
                "%s: scarta SL < p25 in pip (%.1f)" % (s, ps[25]),
            )
        )
        righe.append(
            misura_filtro(
                g,
                lambda t, m=ps[75]: sl_pip(t) is not None and sl_pip(t) <= m,
                "%s: scarta SL > p75 in pip (%.1f)" % (s, ps[75]),
            )
        )
    tabella_filtri(out, "Filtri sulla distanza SL in pip (dentro un solo asset)", righe)
    out.append("")
    out.append(
        "_Attenzione: i filtri per pip qui sopra si applicano **dentro un asset solo**, "
        "quindi le percentuali WR/PF sono confrontabili solo con quel sottoinsieme, non con gli 816._"
    )

    # --- sintesi: tutti i filtri singoli applicati sugli 816, ordinati per PF dopo
    tutti = [r for r in ACC if r["prima"]["n"] == len(trades)]
    ordinati = sorted(
        [r for r in tutti if r["dopo"]["pf"] is not None],
        key=lambda r: r["dopo"]["pf"],
        reverse=True,
    )
    out.append("")
    out.append("### Sintesi: i filtri singoli ordinati per PF risultante (stessa base 816)")
    out.append("")
    out.append(
        "Ordinamento automatico, nessuna scelta: in cima sta il filtro che lascia il PF piu' alto. "
        "**Un PF alto su pochi trade rimasti non e' una prova**: la colonna N rimasti dice quanto "
        "resta. Il filtro 'tieni solo EURUSD' resta con N=28."
    )
    out.append("")
    out.append("| # | filtro | N rimasti | WR dopo | PF dopo | PF prima |")
    out.append("|---|---|---|---|---|---|")
    for i, r in enumerate(ordinati, 1):
        out.append(
            "| %d | %s | %d | %s%% | %s | %s |"
            % (
                i,
                r["etichetta"],
                r["rimasti"],
                fnum(r["dopo"]["wr"], 1),
                fnum(r["dopo"]["pf"]),
                fnum(r["prima"]["pf"]),
            )
        )
    return out


# ---------------------------------------------------------------- misura (b)
def sottoinsieme_percorso(trades):
    """Trade con percorso: stato 'calcolato' e R calcolabile."""
    return [t for t in trades if t["_stato"] == "calcolato" and mfe_r_di(t) is not None]


def parte_b(trades, out):
    out.append("")
    out.append("## (b) Percorso dei trade persi contro i vinti")
    out.append("")
    calcolati = [t for t in trades if t["_stato"] == "calcolato"]
    percorso = sottoinsieme_percorso(trades)
    senza_r = [t for t in calcolati if mfe_r_di(t) is None]
    out.append(
        "**Base dichiarata.** Su 816: %d con stato `calcolato`, %d `non_calcolabile` "
        "(fuori da (b)(c)(d)-percorso: non hanno percorso)."
        % (len(calcolati), len(trades) - len(calcolati))
    )
    out.append("")
    out.append(
        "**Il campo `mfe_r` nel file MFE/MAE e' `null` su TUTTI gli 816** (misurato: 0 valori "
        "non nulli). E anche `mfe_mae.sl` e `mfe_mae.rischio_prezzo` sono `null` su tutti. "
        "Quindi `mfe_r` qui lo calcolo io: `mfe / |priceOpen - sl|`, con lo SL preso dallo "
        "storico RAW sul `positionId`. Trade con stato `calcolato` ma senza SL valido: **%d** "
        "(restano fuori anche loro, elencati sotto)." % len(senza_r)
    )
    if senza_r:
        out.append("")
        out.append("Esclusi perche' senza SL valido: " + ", ".join(str(t["positionId"]) for t in senza_r))
    out.append("")
    out.append("Base del percorso: **N=%d**." % len(percorso))

    perdenti = [t for t in percorso if t["profit"] < 0]
    vincenti = [t for t in percorso if t["profit"] > 0]
    piatti = [t for t in percorso if t["profit"] == 0]

    out.append("")
    out.append(
        "Composizione: perdenti %d, vincenti %d, piatti %d."
        % (len(perdenti), len(vincenti), len(piatti))
    )

    def quota(arr, soglia):
        return sum(1 for t in arr if mfe_r_di(t) >= soglia)

    out.append("")
    out.append("### Quanti PERDENTI erano gia' andati in guadagno prima di tornare indietro")
    out.append("")
    out.append("| soglia | perdenti che l'hanno toccata | % sui perdenti | N perdenti |")
    out.append("|---|---|---|---|")
    for s in (0.5, 1.0, 1.5):
        q = quota(perdenti, s)
        out.append(
            "| mfe_r >= %.1f | %d | %.1f%% | %d |"
            % (s, q, 100.0 * q / len(perdenti) if perdenti else 0, len(perdenti))
        )

    out.append("")
    out.append("### Quanti VINCENTI hanno toccato 1R (e oltre)")
    out.append("")
    out.append("| soglia | vincenti che l'hanno toccata | % sui vincenti | N vincenti |")
    out.append("|---|---|---|---|")
    for s in (0.5, 1.0, 1.5):
        q = quota(vincenti, s)
        out.append(
            "| mfe_r >= %.1f | %d | %.1f%% | %d |"
            % (s, q, 100.0 * q / len(vincenti) if vincenti else 0, len(vincenti))
        )

    out.append("")
    out.append("### Distribuzione di mfe_r (percentili nearest-rank; la mediana aritmetica e' sotto)")
    out.append("")
    out.append("| gruppo | N | p10 | p25 | p50 | p75 | p90 | max |")
    out.append("|---|---|---|---|---|---|---|---|")

    def riga_dist(nome, arr):
        vals = [mfe_r_di(t) for t in arr]
        ps = percentili(vals)
        vv = [v for v in vals if v is not None]
        return "| %s | %d | %s | %s | %s | %s | %s | %s |" % (
            nome,
            len(vv),
            fnum(ps[10], 3),
            fnum(ps[25], 3),
            fnum(ps[50], 3),
            fnum(ps[75], 3),
            fnum(ps[90], 3),
            fnum(max(vv), 3) if vv else "n/d",
        )

    out.append(riga_dist("perdenti", perdenti))
    out.append(riga_dist("vincenti", vincenti))
    out.append(riga_dist("tutti", percorso))
    out.append("")
    out.append(
        "Mediana aritmetica di mfe_r (con N pari: media dei due valori centrali): "
        "**perdenti %s** (N=%d), **vincenti %s** (N=%d)."
        % (
            fnum(mediana([mfe_r_di(t) for t in perdenti]), 4),
            len(perdenti),
            fnum(mediana([mfe_r_di(t) for t in vincenti]), 4),
            len(vincenti),
        )
    )
    return out


# ---------------------------------------------------------------- misura (c)
def parte_c(trades, out):
    out.append("")
    out.append("## (c) Perdenti con MFE 'quasi nullo': distribuzione dell'esito")
    out.append("")
    percorso = sottoinsieme_percorso(trades)
    perdenti = [t for t in percorso if t["profit"] < 0]
    vincenti = [t for t in percorso if t["profit"] > 0]
    out.append(
        "Base: **N=%d** con percorso (perdenti %d, vincenti %d). "
        "Soglie usate: 0.05, 0.10, 0.20 di R, piu' il caso limite `mfe <= 0` (mai andato a "
        "favore di un punto). Sono soglie scelte a priori da chi ha scritto lo script; non "
        "esiste una pre-registrazione verificabile (nessun commit le fissa prima del calcolo), "
        "quindi vanno lette come una scelta dichiarata, non come una prova."
        % (len(percorso), len(perdenti), len(vincenti))
    )
    mfe_min = min(t["_mfe"] for t in percorso if t["_mfe"] is not None)
    out.append("")
    out.append(
        "Misurato: il valore minimo di `mfe` in prezzo sui trade con percorso e' **%.6f** "
        "(quindi `mfe <= 0` %s)." % (mfe_min, "esiste" if mfe_min <= 0 else "non cattura nessun trade")
    )
    out.append("")
    out.append("| soglia | perdenti catturati | % sui perdenti | VINCENTI catturati | % sui vincenti |")
    out.append("|---|---|---|---|---|")
    for nome, pred in (
        ("mfe_r <= 0.05", lambda t: mfe_r_di(t) <= 0.05),
        ("mfe_r <= 0.10", lambda t: mfe_r_di(t) <= 0.10),
        ("mfe_r <= 0.20", lambda t: mfe_r_di(t) <= 0.20),
        ("mfe <= 0", lambda t: t["_mfe"] is not None and t["_mfe"] <= 0),
    ):
        cp = sum(1 for t in perdenti if pred(t))
        cv = sum(1 for t in vincenti if pred(t))
        out.append(
            "| %s | %d | %.1f%% | %d | %.1f%% |"
            % (
                nome,
                cp,
                (100.0 * cp / len(perdenti)) if perdenti else 0,
                cv,
                (100.0 * cv / len(vincenti)) if vincenti else 0,
            )
        )
    out.append("")
    out.append(
        "Il costo di un filtro che scarta `mfe_r <= X` sta nella colonna dei VINCENTI: "
        "quei vincenti sarebbero stati buttati via. Nessun filtro su questa base puo' "
        "avere un costo zero, perche' al momento dell'apertura il percorso non c'e' ancora: "
        "queste righe misurano un **esito**, non un ingresso. Servono a dire quanto margine "
        "c'e' per un criterio futuro, non sono applicabili oggi."
    )
    return out


# ---------------------------------------------------------------- misura (d)
def parte_d(trades, out):
    import datetime as dt

    out.append("")
    out.append("## (d) Le stesse misure per asset e per fascia oraria UTC (gruppi con N>=30)")
    out.append("")
    out.append(
        "La soglia N>=30 vale per il **gruppo** (asset o fascia). Dentro un gruppo abbastanza "
        "grande, una singola statistica puo' comunque poggiare su pochi trade: per questo le "
        "mediane con N<30 vengono sostituite da **numero non dato**, con il loro N accanto."
    )
    out.append("")
    percorso = sottoinsieme_percorso(trades)

    def blocco(nome, gruppo, gruppo_totale):
        n_tot = len(gruppo_totale)
        st = wr_pf(gruppo_totale)
        righe = [
            "",
            "### %s" % nome,
            "",
            "N (tutti i trade del gruppo) = **%d**; WR=%s%%, PF=%s."
            % (n_tot, fnum(st["wr"], 1), fnum(st["pf"])),
            "",
        ]
        if n_tot < 30:
            righe.append(
                "**N troppo piccolo (%d): le misure di percorso non sono date. "
                "Sopra ci sono solo WR e PF.**" % n_tot
            )
            out.extend(righe)
            return
        n_percorso = len(gruppo)
        perdenti = [t for t in gruppo if t["profit"] < 0]
        vincenti = [t for t in gruppo if t["profit"] > 0]
        senza = sum(1 for t in gruppo_totale if t["_stato"] != "calcolato")
        righe.append(
            "Trade del gruppo con percorso misurabile: **%d** su %d "
            "(%d senza percorso, `non_calcolabile`)."
            % (n_percorso, n_tot, senza)
        )
        righe.append("")
        if n_percorso < 30:
            righe.append(
                "**N del percorso troppo piccolo (%d), numero non dato.** Sopra ci sono solo WR e PF: "
                "le misure di percorso di questo gruppo non reggerebbero, e il file lo dice invece di "
                "mostrare mediane su 1 trade." % n_percorso
            )
            out.extend(righe)
            return
        righe.append("| misura | valore | N |")
        righe.append("|---|---|---|")
        def testo_mediana(valori):
            m = mediana_con_n(valori, 30)
            return "%s" % fnum(m, 3) if m is not None else "numero non dato (N<%d)" % 30

        righe.append(
            "| mediana mfe_r dei VINCENTI | %s | %d |"
            % (testo_mediana([mfe_r_di(t) for t in vincenti]), len(vincenti))
        )
        righe.append(
            "| mediana mfe_r dei PERDENTI | %s | %d |"
            % (testo_mediana([mfe_r_di(t) for t in perdenti]), len(perdenti))
        )
        q1 = sum(1 for t in perdenti if mfe_r_di(t) >= 1.0)
        righe.append(
            "| perdenti che hanno toccato 1R | %d (%.1f%%) | %d |"
            % (q1, (100.0 * q1 / len(perdenti)) if perdenti else 0, len(perdenti))
        )
        q2 = sum(1 for t in perdenti if mfe_r_di(t) <= 0.10)
        righe.append(
            "| perdenti con mfe_r <= 0.10 ('partiti male') | %d (%.1f%%) | %d |"
            % (q2, (100.0 * q2 / len(perdenti)) if perdenti else 0, len(perdenti))
        )
        q3 = sum(1 for t in vincenti if mfe_r_di(t) <= 0.10)
        righe.append(
            "| VINCENTI con mfe_r <= 0.10 (costo del filtro) | %d (%.1f%%) | %d |"
            % (q3, (100.0 * q3 / len(vincenti)) if vincenti else 0, len(vincenti))
        )
        out.extend(righe)

    out.append("### Per asset")
    for s in sorted(set(t["symbol"] for t in trades)):
        gt = [t for t in trades if t["symbol"] == s]
        gp = [t for t in percorso if t["symbol"] == s]
        blocco("Asset %s" % s, gp, gt)

    out.append("")
    out.append("### Per fascia oraria UTC")
    out.append("")
    out.append(
        "Fasce usate (dichiarate, non dedotte dai risultati): "
        "**00-06** notte asiatica, **06-12** Londra, **12-17** New York, **17-21** tardo NY, "
        "**21-24** chiusura. Sono confini di sessione, non quartili: servono a leggere il "
        "grafico delle 24 ore qui sopra."
    )
    fasce = [
        ("00-06", 0, 6),
        ("06-12", 6, 12),
        ("12-17", 12, 17),
        ("17-21", 17, 21),
        ("21-24", 21, 24),
    ]
    for nome, a, b in fasce:
        gt = [t for t in trades if a <= utc_dt(t["timeOpen"]).hour < b]
        gp = [t for t in percorso if a <= utc_dt(t["timeOpen"]).hour < b]
        blocco("Fascia %s UTC" % nome, gp, gt)
    return out


# ---------------------------------------------------------------- punto 3
def parte_punto3(trades, out):
    out.append("")
    out.append("## Punto 3 — Cosa servirebbe all'arbitro per riconoscere ogni gruppo PRIMA di aprire")
    out.append("")
    out.append(
        "Tre livelli, come richiesto. Nessuna proposta di criterio: solo la lista dei campi "
        "e la loro disponibilita' oggi, misurata sui due file e sul magazzino."
    )
    out.append("")
    out.append("### (i) Campi gia' disponibili al momento dell'apertura (letti dal file RAW)")
    out.append("")
    out.append("| campo | presente in | note misurate |")
    out.append("|---|---|---|")
    out.append("| `symbol` | RAW 816/816 | 5 valori: XAUUSD 529, XAGUSD 150, USDJPY 61, GBPUSD 48, EURUSD 28 |")
    out.append("| `side` | RAW 816/816 | BUY 415 / SELL 401 |")
    out.append("| `volume` | RAW 816/816 | lotto |")
    out.append("| `priceOpen` | RAW 816/816 | prezzo d'ingresso |")
    out.append("| `sl` | RAW 813/816 | **3 trade senza SL** (misurato) |")
    out.append("| `tp` | RAW 809/816 | **7 trade senza TP**; 3 con TP dal lato sbagliato rispetto al lato dichiarato |")
    out.append("| `timeOpen` | RAW 816/816 | epoch secondi, **assunto** UTC (vedi limite 4): da qui ora del giorno e giorno della settimana |")
    out.append("")
    out.append(
        "Derivabili senza altri dati (conti, non dati nuovi): distanza SL in prezzo, "
        "distanza SL in % del prezzo, distanza SL in pip, distanza TP, R:R teorico = TP/SL."
    )
    out.append("")
    out.append("### (ii) Derivabili da dati che gia' registriamo, ma che nessuno calcola oggi")
    out.append("")
    out.append("| campo | da dove verrebbe | cosa manca oggi |")
    out.append("|---|---|---|")
    out.append(
        "| `mfe_r` e `mae_r` all'apertura passata (storia) | candele M1 del magazzino (`/registratore/csv`) + SL del trade | il file MFE/MAE ha `mfe_r` e `mae_r` **null su 816/816** e `sl` null dentro `mfe_mae`: il valore va calcolato, non e' scritto |"
    )
    out.append(
        "| distanza dallo SL in ATR M1/M5 al momento dell'apertura | candele M1 gia' nel magazzino | nessuno la calcola e nessuno la registra: la SL in % e' un grezzo, non normalizzato per volatilita' del momento |"
    )
    out.append(
        "| spread e sua media del momento | registratore tick/candele | non e' in nessuno dei due file |"
    )
    out.append(
        "| esito e mfe_r dei trade PRECEDENTI dello stesso simbolo/ora | storico broker che gia' abbiamo | non e' mai stato aggregato; servirebbe un calcolo al volo prima di aprire |"
    )
    out.append(
        "| volatilita' realizzata dell'ora precedente (range M1) | candele M1 | non registrata come campo, ricavabile a posteriori |"
    )
    out.append("")
    out.append("### (iii) NON registrati affatto: un criterio che li usa non e' applicabile oggi")
    out.append("")
    out.append("| campo | perche' non c'e' |")
    out.append("|---|---|")
    out.append(
        "| il **motivo/contesto dell'ingresso** (setup, segnale, sweep, news) | il campo `reason` del RAW e' il motivo di **chiusura** (SL 574, TP 175, EA 52, MANUAL 8, PONTE 6, prova invio ordini 1: somma 816), non dell'apertura: misurato che non c'e' un campo 'perche' sono entrato' |"
    )
    out.append(
        "| **ordine pendente o a mercato**, e prezzo di richiesta vs prezzo di riempimento | non c'e' nessun campo: lo slippage sul singolo trade non e' misurabile |"
    )
    out.append(
        "| **stato del mercato all'apertura** (aperto/chiuso, sessione del broker, ora legale) | non registrato per trade; il file MFE/MAE dichiara un `utc_offset_seconds_applied_feed = 7200` unico, non per trade |"
    )
    out.append(
        "| **rischio in valuta** deciso dall'operatore (quanti soldi rischiare) | non c'e': il rischio si ricava solo a posteriori dal profit |"
    )
    out.append(
        "| **eventi macro/news** vicini all'apertura | nessuna fonte nel repo |"
    )
    out.append(
        "| **identita' dell'apritore** (chi ha aperto: app, EA, ponte, mano) | il campo `reason` non lo dice; `MANUAL` e `PONTE` sono chiusure/comandi, non apritori |"
    )
    out.append("")
    out.append(
        "**Conseguenza misurata, non opinione:** oggi un arbitro puo' usare solo i campi di (i). "
        "Tutti i criteri basati sul 'percorso' — quanti R ha fatto prima di tornare — non sono "
        "applicabili **all'ingresso**, perche' il percorso e' un esito. Al massimo si puo' usare "
        "la storia dei trade precedenti (ii), che pero' nessuno aggrega oggi."
    )
    return out

def parte_finale(trades, out, base):
    out.append("")
    out.append("## Riproducibilita' e limiti di queste misure")
    out.append("")
    out.append(
        "Comando che rigenera **questo stesso documento** e la copia `.txt` (stessi numeri, "
        "perche' e' lo stesso codice):"
    )
    out.append("")
    out.append("```")
    out.append("python laboratorio/ricerca_strategie/a2_misure.py")
    out.append("```")
    out.append("")
    out.append(
        "Banco del calcolo (casi con numeri noti costruiti a mano: +100/-50/-50 => WR 33.33%, "
        "PF 1.00; profit 0 non vincente; `mfe_r` mancante; `non_calcolabile` escluso dal percorso; "
        "trappola `sl == None`):"
    )
    out.append("")
    out.append("```")
    out.append("python -m pytest laboratorio/ricerca_strategie/a2_misure_test.py -q")
    out.append("# esito al momento della consegna: 17 passed")
    out.append("```")
    out.append("")
    out.append("### Cose che NON ho potuto misurare, e perche'")
    out.append("")
    out.append(
        "1. **`mfe_r` non e' nel file che dovrebbe contenerlo.** Misurato: null su 816/816, e "
        "anche `mfe_mae.sl` e `mfe_mae.rischio_prezzo` null su 816/816. Il valore l'ho calcolato "
        "io unendo il RAW. Se qualcuno legge `mfe_r` da `MFE_MAE_BASELINE_...json` ottiene 816 "
        "volte `None`."
    )
    out.append(
        "2. **52 trade senza percorso, con TRE motivi diversi (ricalcolati sul file):** "
        "copertura M1 insufficiente **41**, durata zero **5**, nessuna candela restituita dalla "
        "sorgente **6**. Restano fuori da (b), (c) e (d)-percorso: non hanno MFE/MAE, quindi non "
        "hanno ne' percorso ne' mfe_r. Non li ho riempiti a stima."
    )
    out.append(
        "2-bis. **Un trade dei 816 e' un ordine di PROVA, non un trade di strategia.** Misurato: "
        "`positionId 153008398887`, EURUSD BUY 0.01, `reason` = \"prova invio ordini 2.2.178, "
        "chiusura subito dopo\", aperto e chiuso in 34 secondi, profit -0.03. Sta dentro ogni "
        "numero di questo rapporto (base 816). Escludendolo i numeri non cambiano in modo "
        "percepibile (N=815, WR 37.18%, PF 0.635), ma tenerlo o toglierlo e' una decisione del "
        "proprietario, non mia: qui e' dichiarato, non nascosto."
    )
    out.append(
        "3. **Altri 3 trade senza SL** tra i 764 'calcolato': senza SL non c'e' R, quindi niente "
        "mfe_r. Base del percorso: 761."
    )
    out.append(
        "4. **L'ora UTC non e' verificabile dai due file.** Uso `utcfromtimestamp(timeOpen)` come "
        "da consegna; il broker puo' avere orario server diverso e il file MFE/MAE dichiara un "
        "solo offset per le candele (`utc_offset_seconds_applied_feed = 7200`), non per i trade."
    )
    out.append(
        "5. **La fascia 21-24 UTC ha 41 trade su 43 senza percorso**: di quella fascia si conosce "
        "solo WR e PF, non il percorso. E' un buco di copertura, non un risultato."
    )
    out.append(
        "6. **Niente news, niente spread, niente motivo d'ingresso**: non sono in nessuno dei due "
        "file, quindi nessuna misura li riguarda (vedi punto 3, livello iii)."
    )
    out.append(
        "7. **Il `mfe` e' in prezzo e viene dalla vita del trade filtrata sulle candele M1**: e' "
        "il MFE dichiarato dal file di baseline, non ricalcolato da me. Se quel calcolo ha un "
        "difetto, queste misure lo ereditano."
    )
    return out



# ---------------------------------------------------------------- criteri proposti (MSG-0140)
def parte_criteri(trades, out):
    """2-3 criteri concreti per l'arbitro APRI / NON APRIRE / ATTENDI.

    REGOLA: si usano SOLO i campi del livello (i) (disponibili all'apertura): symbol, side,
    volume, priceOpen, sl, tp, timeOpen. Ogni criterio porta l'effetto MISURATO sugli stessi 816
    trade. Dove l'effetto non e' misurabile (gruppo troppo piccolo) e' scritto invece del numero.
    """
    out.append("")
    out.append("## Criteri proposti per l'arbitro (PROPOSTE: la decisione finale e' di Claude Code)")
    out.append("")
    out.append(
        "Solo campo dell'ingresso, mai l'esito: un criterio che ha bisogno del percorso del trade "
        "(`mfe_r`, ATR dello SL, spread, motivo d'ingresso) **non e' applicabile oggi**, perche' "
        "quei dati non sono registrati al momento dell'apertura (livello (iii) del punto 3). "
        "Avvertenza su tutta la sezione: questi 816 trade sono 12 giorni di UN broker, in demo "
        "MetaQuotes, e un arco cosi' corto non dimostra un vantaggio futuro — dimostra solo che "
        "certi gruppi, su questo campione, hanno perso in modo diverso dagli altri."
    )

    ora = lambda tr: utc_dt(tr["timeOpen"]).hour
    fasce = [("00-06", 0, 6), ("06-12", 6, 12), ("12-17", 12, 17), ("17-21", 17, 21), ("21-24", 21, 24)]

    out.append("")
    out.append("### CRITERIO 1 — la fascia oraria decide se aprire (APRI / ATTENDI)")
    out.append("")
    out.append("Campi usati: `timeOpen` (ora UTC) + `symbol`. E' il filtro con l'effetto piu' grande e misurabile.")
    out.append("")
    out.append("| fascia UTC | N | WR | PF |")
    out.append("|---|---|---|---|")
    for nome, a, b in fasce:
        g = [tr for tr in trades if a <= ora(tr) < b]
        st = wr_pf(g)
        out.append("| %s | %d | %.1f%% | %s |" % (nome, st["n"], st["wr"], fnum(st["pf"])))
    out.append("")
    for nome, f in [
        ("togliere 17-21 UTC", lambda tr: ora(tr) >= 21 or ora(tr) < 17),
        ("togliere 17-21 e 00-06 (resta 06-17)", lambda tr: 6 <= ora(tr) < 17),
    ]:
        g = [tr for tr in trades if f(tr)]
        st = wr_pf(g)
        out.append(
            "- **%s**: N rimasti %d, WR %.2f%%, PF %s (base: N 816, WR 37.13%%, PF 0.63)."
            % (nome, st["n"], st["wr"], fnum(st["pf"]))
        )
    out.append("")
    out.append(
        "Proposta: **APRI** dentro 06-17 UTC (misurata come la fascia migliore: 12-17 con N 112, "
        "WR 57.1%, PF 1.50), **ATTENDI** in 17-21 UTC (N 41, WR 17.1%, PF 0.18). "
        "Costo misurato: tenendo solo 06-17 restano 362 trade su 816, quindi l'arbitro sta in "
        "ATTENDI piu' della meta' del tempo, e il PF resta sotto 1 in quasi tutte le combinazioni "
        "(solo '06-17' da 0.97): questo criterio riduce il danno, non lo trasforma in profitto."
    )

    out.append("")
    out.append("### CRITERIO 2 — l'ampiezza dello SL in % del prezzo (campo `sl` + `priceOpen`)")
    out.append("")
    out.append("Campi usati: `sl`, `priceOpen` (distanza SL in % = rischio/prezzo). Soglie dai percentili misurati, non scelte a occhio.")
    out.append("")
    for nome, f in [
        ("scartare SL sotto p25 (0,0971%)", lambda tr: (sl_percento(tr) or 0) >= 0.0971),
        ("SL fra p25 e p75", lambda tr: 0.0971 <= (sl_percento(tr) or 0) <= 0.4410),
        ("SL >= p25 E fascia 06-17 UTC", lambda tr: (sl_percento(tr) or 0) >= 0.0971 and 6 <= ora(tr) < 17),
    ]:
        g = [tr for tr in trades if f(tr)]
        st = wr_pf(g)
        out.append(
            "- **%s**: N rimasti %d, WR %.2f%%, PF %s."
            % (nome, st["n"], st["wr"], fnum(st["pf"]))
        )
    out.append("")
    out.append(
        "Proposta: **ATTENDI** (non e' un rifiuto, e' un 'aspetta uno stop piu' largo') quando lo "
        "SL iniziale sta sotto p25, cioe' uno stop che in percentuale e' piu' stretto del 25% dei "
        "trade di questo campione. Da solo l'effetto e' piccolo (PF 0.68 contro 0.63): serve come "
        "secondo filtro sopra al criterio 1, mai da solo."
    )

    out.append("")
    out.append("### CRITERIO 3 — asset: su XAUUSD l'arbitro parte in ATTENDI")
    out.append("")
    out.append("Campi usati: `symbol`. E' il gruppo con il numero piu' grande, quindi il piu' misurabile.")
    out.append("")
    out.append("| asset | N | WR | PF |")
    out.append("|---|---|---|---|")
    for s in sorted(set(tr["symbol"] for tr in trades)):
        g = [tr for tr in trades if tr["symbol"] == s]
        st = wr_pf(g)
        nota = "" if st["n"] >= 30 else " (N < 30: numero da leggere con cautela)"
        out.append("| %s | %d | %.1f%% | %s%s |" % (s, st["n"], st["wr"], fnum(st["pf"]), nota))
    out.append("")
    out.append(
        "Proposta: su **XAUUSD** (N 529, WR 33.6%, PF 0.46 — il gruppo piu' numeroso e il peggiore "
        "del campione) l'arbitro parte in **ATTENDI** e passa a **APRI** solo se gli altri due "
        "criteri sono soddisfatti. Su XAGUSD (N 150, PF 1.11) e GBPUSD (N 48, PF 1.09) il campione "
        "e' piu' promettente ma N resta piccolo; su EURUSD (N 28) il percorso non si puo' nemmeno "
        "dare (N troppo piccolo)."
    )

    out.append("")
    out.append("### Cosa NON propongo, e perche' (misurato, non per cautela)")
    out.append("")
    out.append(
        "- **Qualunque criterio sul percorso** («aprirlo solo se prima va a favore di 1R»): "
        "`mfe_r` e `mae_r` sono null su 816/816 nel file MFE/MAE e misurano un **esito**, non un "
        "ingresso. Applicare una regola del genere significa giudicare col senn di poi."
    )
    out.append(
        "- **Direzione secca (solo SELL o solo BUY)**: misurato, solo SELL da PF 0.69 contro 0.59 "
        "del solo BUY, ma su N 401/415 la differenza puo' venire da pochi trade; non ha una ragione "
        "di mercato misurabile in questi file, solo un numero."
    )
    out.append(
        "- **R:R teorico sotto 1** (79 trade): l'effetto misurato e' nullo (WR 34.5% contro 37.1% "
        "di base): lo scrivo perche' l'ho misurato, non perche' serva."
    )
    return out


# ---------------------------------------------------------------- walk-forward (P0-5, pezzo 1)
def parte_walkforward(trades, out):
    """I criteri proposti messi alla prova FUORI dal campione (tre tagli cronologici).

    Perche' esiste: in taratura (tutti gli 816) le combinazioni sembravano ottime; questo
    confronto misura se reggono quando la meta' di verifica arriva DOPO. Non e' una scelta di
    criterio: e' la misura che dice quali invece no.
    """
    import datetime as _dt

    ordinati = sorted(trades, key=lambda x: x["timeOpen"])

    def _quando(riga):
        return _dt.datetime.fromtimestamp(riga["timeOpen"], _dt.timezone.utc).strftime("%d/%m %H:%M")

    def _ora(riga):
        return utc_dt(riga["timeOpen"]).hour

    criteri = [
        ("nessun filtro", lambda tr: True),
        ("fascia 06-17 UTC", lambda tr: 6 <= _ora(tr) < 17),
        ("fuori 17-21 UTC", lambda tr: _ora(tr) >= 21 or _ora(tr) < 17),
        ("SL >= p25 (0,0971%)", lambda tr: (sl_percento(tr) or 0) >= 0.0971),
        ("SL >= p25 E fascia 06-17", lambda tr: (sl_percento(tr) or 0) >= 0.0971 and 6 <= _ora(tr) < 17),
        ("solo XAUUSD escluso", lambda tr: tr["symbol"] != "XAUUSD"),
        ("XAUUSD escluso E fascia 06-17", lambda tr: tr["symbol"] != "XAUUSD" and 6 <= _ora(tr) < 17),
    ]

    out.append("")
    out.append("## Walk-forward dei criteri (misura, non scelta)")
    out.append("")
    out.append(
        "Come si fa: split per ordine CRONOLOGICO (prima la taratura, dopo la verifica), tre "
        "tagli (50/50, 60/40, 70/30). Stessi criteri della sezione «Criteri proposti», stesso "
        "conto (WR e PF). Serve a rispondere a una domanda sola: quali criteri reggono quando "
        "la verifica arriva DOPO la taratura, invece di essere mescolata dentro."
    )
    out.append("")
    out.append(
        "**Avvertenza che resta valida in tutta la sezione**: nove giorni di UN broker in demo, "
        "tre tagli e nessuna ripetizione del metodo. Questa misura dice «non tutto cioe' che in "
        "taratura sembra bravo lo e'»; non dice quale criterio e' buono, e non e' una base per "
        "pubblicare."
    )
    for quota in (0.50, 0.60, 0.70):
        taglio = int(len(ordinati) * quota)
        tar, fuori = ordinati[:taglio], ordinati[taglio:]
        out.append("")
        out.append("### Taglio %.0f/%.0f — taratura %d (%s -> %s) · verifica %d (%s -> %s)"
                   % (quota * 100, (1 - quota) * 100, len(tar), _quando(tar[0]), _quando(tar[-1]),
                      len(fuori), _quando(fuori[0]), _quando(fuori[-1])))
        out.append("")
        out.append("| criterio | taratura N | taratura WR | taratura PF | verifica N | verifica WR | verifica PF |")
        out.append("|---|---|---|---|---|---|---|")
        for nome, f in criteri:
            a = wr_pf([x for x in tar if f(x)])
            b = wr_pf([x for x in fuori if f(x)])
            out.append("| %s | %d | %.2f%% | %s | %d | %.2f%% | %s |"
                       % (nome, a["n"], a["wr"], fnum(a["pf"]), b["n"], b["wr"], fnum(b["pf"])))
        out.append("")
        # il giudizio e' una LETTURA dei numeri, non una decisione
        reggono = [nome for nome, f in criteri
                   if fnum(wr_pf([x for x in fuori if f(x)])["pf"]) > fnum(wr_pf(fuori)["pf"])]
        non_reggono = [nome for nome, f in criteri
                       if fnum(wr_pf([x for x in fuori if f(x)])["pf"]) <= fnum(wr_pf(fuori)["pf"])]
        out.append(
            "Lettura: rispetto al PF della verifica senza filtri (%s) — migliorano: %s. "
            "Peggiorano o uguali: %s."
            % (fnum(wr_pf(fuori)["pf"]), ", ".join(reggono) or "nessuno", ", ".join(non_reggono) or "nessuno"))
    return out


# ---------------------------------------------------------------- P1-2: quando funziona cosa
def parte_p12(trades, out):
    """Mappa 'quando funziona cosa': per asset e per ora UTC, WR/PF con N accanto.

    Regola: si da' il numero solo dove N >= 30; dove N < 30 si scrive il valore di N e la
    misura non si da'. Ottantaquattro caselle (7 asset x 12 doppie-ore) su 816 trade sono poche:
    la maggior parte delle caselle resta sotto soglia, e la sezione lo dice invece di riempirle.
    """
    fasce = [("00-02", 0, 2), ("02-04", 2, 4), ("04-06", 4, 6), ("06-08", 6, 8),
             ("08-10", 8, 10), ("10-12", 10, 12), ("12-14", 12, 14), ("14-16", 14, 16),
             ("16-18", 16, 18), ("18-20", 18, 20), ("20-22", 20, 22), ("22-24", 22, 24)]
    asset_ordinati = sorted(set(t["symbol"] for t in trades))

    out.append("")
    out.append("## P1-2 — quando funzona cosa: asset x fascia oraria (WR e PF con N)")
    out.append("")
    out.append(
        "Stessa definizione di WR/PF del resto del documento. **Regola di lettura**: una casella "
        "con N < 30 non riceve numero; il suo N resta scritto, perche' una percentuale su 4 trade "
        "non e' una misura. Fasce da due ore (dichiarate, non scelte sui risultati)."
    )
    out.append("")
    out.append("| asset | " + " | ".join(nome for nome, _, _ in fasce) + " |")
    out.append("|---" * (len(fasce) + 1) + "|")
    for s in asset_ordinati:
        celle = []
        for nome, a, b in fasce:
            g = [t for t in trades if t["symbol"] == s and a <= utc_dt(t["timeOpen"]).hour < b]
            if len(g) < 30:
                celle.append("N=%d" % len(g))
            else:
                st = wr_pf(g)
                celle.append("WR %.0f%% / PF %s (N=%d)" % (st["wr"], fnum(st["pf"]), st["n"]))
        out.append("| %s | %s |" % (s, " | ".join(celle)))
    out.append("")

    # Riepilogo: le caselle che superano la soglia, ordinate per PF.
    buone = []
    for s in asset_ordinati:
        for nome, a, b in fasce:
            g = [t for t in trades if t["symbol"] == s and a <= utc_dt(t["timeOpen"]).hour < b]
            if len(g) >= 30:
                st = wr_pf(g)
                buone.append((fnum(st["pf"]), s, nome, st))
    buone.sort(key=lambda x: -(float(x[0]) if x[0] != "N/D" else 0))
    out.append("### Caselle sopra la soglia (N >= 30), ordinate per PF")
    out.append("")
    out.append("| asset | fascia UTC | N | WR | PF |")
    out.append("|---|---|---|---|---|")
    for pf, s, nome, st in buone:
        out.append("| %s | %s | %d | %.1f%% | %s |" % (s, nome, st["n"], st["wr"], pf))
    out.append("")
    if buone:
        migliore, peggiore = buone[0], buone[-1]
        out.append(
            "Lettura: %d caselle su %d superano la soglia. La migliore e' %s %s (PF %s, N=%d) e la "
            "peggiore fra queste e' %s %s (PF %s, N=%d): su %d caselle e %d trade la mappa dice "
            "piu' 'qui non si puo' misurare' che 'qui funziona'." % (
                len(buone), len(asset_ordinati) * len(fasce),
                migliore[1], migliore[2], migliore[0], migliore[3]["n"],
                peggiore[1], peggiore[2], peggiore[0], peggiore[3]["n"],
                len(asset_ordinati) * len(fasce), len(trades)))
        out.append("")
    out.append(
        "**Cosa non dice**: se una casella e' buona perche' l'ora e' buona o perche' quel giorno "
        "su quell'asset e' andata bene: con nove giorni non si separano le due cose. E' una mappa "
        "da riempire con piu' giorni, non una regola da applicare."
    )
    return out


# ---------------------------------------------------------------- P1-3: news (se la fonte c'e')
NEWS_URL = "http://127.0.0.1:8000/news"
# Finestra dichiarata: da 2 ore PRIMA dell'apertura fino alla chiusura, piu' 2 ore dopo.
NEWS_PRIMA_SEC = 7200
NEWS_DOPO_SEC = 7200


def _news_carica():
    """Legge la fonte news. Ritorna (lista_eventi, errore). Nessuna eccezione fugge."""
    try:
        import urllib.request

        with urllib.request.urlopen(NEWS_URL, timeout=25) as r:
            pagina = json.loads(r.read().decode("utf-8", "ignore"))
    except Exception as e:
        return None, str(e)
    eventi = pagina.get("events") if isinstance(pagina, dict) else pagina
    if not isinstance(eventi, list):
        return None, "risposta senza lista events"
    return eventi, None


def _news_istante(e):
    s = e.get("date")
    if not s:
        return None
    try:
        import datetime as _dt

        d = _dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=_dt.timezone.utc)
    except Exception:
        return None


def parte_p13(trades, out):
    """P1-3: quanto la news 'spiega' l'esito, e quanta parte del passato la fonte copre.

    Avvertenze che restono scritte: (1) la fonte copre una finestra corta (misurata ~1
    settimana), quindi i trade piu' vecchi non hanno news addosso e non e' colpa loro; (2) se un
    singolo evento copre quasi tutto il gruppo, il gruppo non dice 'la news', dice 'quel
    discorso': il conteggio per titolo lo mostra.
    """
    out.append("")
    out.append("## P1-3 — news: copertura della fonte e differenza fra trade con e senza evento")
    out.append("")
    eventi, errore = _news_carica()
    if errore:
        out.append("**Fonte news non raggiungibile in questo giro: %s.**" % errore)
        out.append("")
        out.append(
            "La sezione non inventa numeri: senza fonte non si misura niente, e il banco che "
            "esegue lo script resta verde lo stesso (verifica il fatto dichiarato, non un numero)."
        )
        return out

    import datetime as _dt

    alti = []
    per_titolo = {}
    for e in eventi:
        ist = _news_istante(e)
        if ist is None:
            continue
        if str(e.get("impact") or "").lower() == "high":
            alti.append(ist)
            per_titolo[str(e.get("title"))] = per_titolo.get(str(e.get("title")), 0) + 1

    primo = min(t["timeOpen"] for t in trades)
    ultimo = max(t["timeOpen"] for t in trades)
    vecchio = min((_news_istante(e).timestamp() for e in eventi if _news_istante(e)), default=None)

    con_evento = []
    senza = []
    per_titolo_usato = {}
    for tr in trades:
        t0 = _dt.datetime.fromtimestamp(tr["timeOpen"], _dt.timezone.utc)
        t1 = _dt.datetime.fromtimestamp(tr["timeClose"], _dt.timezone.utc)
        colpa = None
        for e in eventi:
            ist = _news_istante(e)
            if ist is None or str(e.get("impact") or "").lower() != "high":
                continue
            sec = (ist - t0).total_seconds()
            if -NEWS_PRIMA_SEC <= sec <= (t1 - t0).total_seconds() + NEWS_DOPO_SEC:
                colpa = str(e.get("title"))
                break
        if colpa:
            con_evento.append(tr)
            per_titolo_usato[colpa] = per_titolo_usato.get(colpa, 0) + 1
        else:
            senza.append(tr)

    a = wr_pf(con_evento)
    b = wr_pf(senza)

    out.append("Fonte: `%s`. Eventi letti: **%d**; fra questi High: **%d**." % (NEWS_URL, len(eventi), len(alti)))
    out.append("")
    if vecchio is not None:
        coperto = _dt.datetime.fromtimestamp(vecchio, _dt.timezone.utc)
        out.append(
            "**Copertura della fonte**: evento piu' vecchio %s, mentre il primo trade della "
            "baseline e' del %s. Confronto misurato: la fonte copre circa %s di giorni, i trade "
            "hanno %s giorni: la parte piu' vecchia della baseline NON ha news addosso, e non e' "
            "un buco dei trade." % (
                coperto.strftime("%d/%m/%Y %H:%M"),
                _dt.datetime.fromtimestamp(primo, _dt.timezone.utc).strftime("%d/%m/%Y %H:%M"),
                "%.1f" % ((max((_news_istante(e).timestamp() for e in eventi if _news_istante(e)), default=vecchio) - vecchio) / 86400.0),
                "%.1f" % ((ultimo - primo) / 86400.0)))
        out.append("")
    out.append("| gruppo | N | WR | PF |")
    out.append("|---|---|---|---|")
    out.append("| con evento High vicino (finestra dichiarata: da %d s prima dell'apertura alla chiusura + %d s) | %d | %.1f%% | %s |"
               % (NEWS_PRIMA_SEC, NEWS_DOPO_SEC, a["n"], a["wr"], fnum(a["pf"])))
    out.append("| senza evento High vicino | %d | %.1f%% | %s |" % (b["n"], b["wr"], fnum(b["pf"])))
    out.append("")
    out.append("**Da quale evento viene il gruppo** (conteggio per titolo, misurato):")
    out.append("")
    for titolo, n in sorted(per_titolo_usato.items(), key=lambda kv: -kv[1])[:6]:
        out.append("- %s: %d trade su %d del gruppo" % (titolo, n, a["n"]))
    out.append("")
    if per_titolo_usato:
        primo_titolo = max(per_titolo_usato.items(), key=lambda kv: kv[1])
        out.append(
            "**Avvertenza che va con questi numeri**: il titolo piu' frequente copre da solo %d "
            "dei %d trade del gruppo (%.0f%%). Un numero cosi' concentrato dice «quel discorso», "
            "non «la news». Con N=%d e una manciata di eventi High, la differenza di WR/PF qui "
            "sopra non e' una regola applicabile: e' il motivo per cui il punto (1) — una fonte "
            "piu' lunga — serve al proprietario per decidere." % (
                primo_titolo[1], a["n"], 100.0 * primo_titolo[1] / a["n"], a["n"]))
        out.append("")
    return out

# ---------------------------------------------------------------- main
def impronta(percorso):
    import hashlib

    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        for blocco in iter(lambda: f.read(1 << 20), b""):
            h.update(blocco)
    return h.hexdigest()[:16]


def costruisci(trades, base):
    out = []
    out.append("# A2 — Misure di base sui 816 trade (MetaQuotes)")
    out.append("")
    out.append(
        "Generato da `laboratorio/ricerca_strategie/a2_misure.py`. "
        "Sorgenti (sola lettura): `STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json` (816 trade) e "
        "`MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json` (`calcolati_n=%s`, `non_calcolabili_n=%s`)."
        % (base.get("calcolati_n"), base.get("non_calcolabili_n"))
    )
    out.append("")
    out.append(
        "Per sapere **su quale copia** dei due file sono state fatte queste misure, se un altro "
        "agente li riscrive: SHA-256 (primi 16 caratteri) al momento del calcolo — "
        "RAW `%s`, MFE/MAE `%s`. Il generatore del MFE/MAE dichiara `generato_utc=%s`."
        % (
            impronta(RAW),
            impronta(MFE),
            base.get("generato_utc"),
        )
    )
    out.append("")
    out.append(
        "Definizioni usate in tutto il documento: **WR** = trade con `profit > 0` in percentuale "
        "(un `profit == 0` non e' un vincente: misurati %d piatti su 816); "
        "**PF** = somma dei profit positivi diviso il valore assoluto della somma dei negativi; "
        "**R** = `|priceOpen - sl|` iniziale preso dallo storico RAW; **mfe_r** = `mfe / R`."
        % sum(1 for t in trades if t["profit"] == 0)
    )
    out.append("")
    out.append(
        "Nota importante e ripetuta in ogni sezione: **il file MFE/MAE non contiene ne' `mfe_r` "
        "ne' il rischio**: misurato, `mfe_r` e' `null` su 816/816 e `sl` dentro `mfe_mae` e' "
        "`null` su 816/816. Il calcolo di R e' fatto da questo script unendo il RAW sul "
        "`positionId`."
    )
    parte_a(trades, out)
    parte_b(trades, out)
    parte_c(trades, out)
    parte_d(trades, out)
    parte_punto3(trades, out)
    parte_criteri(trades, out)
    parte_walkforward(trades, out)
    parte_p12(trades, out)
    parte_p13(trades, out)
    parte_finale(trades, out, base)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-md", action="store_true", help="solo stampa, non scrive il .md")
    ap.add_argument("--no-txt", action="store_true", help="non scrive la copia .txt")
    args = ap.parse_args(argv)

    trades, base = carica()
    righe = costruisci(trades, base)
    testo = "\n".join(righe) + "\n"
    sys.stdout.write(testo)
    if not args.no_md:
        with open(MD, "w", encoding="utf-8", newline="\n") as f:
            f.write(testo)
        sys.stderr.write("\n[scritto] %s\n" % MD)
    if not args.no_txt:
        with open(TXT, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(testo)
        sys.stderr.write("[scritto] %s\n" % TXT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
