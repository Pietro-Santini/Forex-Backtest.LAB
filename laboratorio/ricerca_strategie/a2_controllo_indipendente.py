# -*- coding: utf-8 -*-
"""Misura indipendente, scritta senza importare a2_misure.py.

Serve a controllare che i numeri chiave del rapporto non siano un artefatto
del codice che li produce: qui il conto e' rifatto da zero con json e loop.
"""
import json
import os
from statistics import median

QUI = os.path.dirname(os.path.abspath(__file__))
RIS = os.path.join(QUI, "risultati")
raw = json.load(open(os.path.join(RIS, "STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json"), encoding="utf-8"))
base = json.load(open(os.path.join(RIS, "MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json"), encoding="utf-8"))
stato = {r["positionId"]: r["mfe_mae"] for r in base["risultati"]}


def wrpf(ts):
    pos = [t["profit"] for t in ts if t["profit"] > 0]
    neg = [t["profit"] for t in ts if t["profit"] < 0]
    return len(ts), 100.0 * len(pos) / len(ts) if ts else None, (sum(pos) / abs(sum(neg))) if neg else None


n, wr, pf = wrpf(raw)
print("TOT n=%d WR=%.4f PF=%.6f" % (n, wr, pf))
vend = sum(1 for t in raw if t["side"] == "SELL")
print("SELL n=%d" % vend, "WR=%.4f PF=%.6f" % wrpf([t for t in raw if t["side"] == "SELL"])[1:])

# percorso rifatto da zero
perd_mfe, vinc_mfe = [], []
no_sl = 0
esclusi_noncalc = 0
for t in raw:
    m = stato.get(t["positionId"])
    if m is None or m.get("stato") != "calcolato":
        esclusi_noncalc += 1
        continue
    sl = t.get("sl")
    po = t.get("priceOpen")
    if sl is None or not (sl > 0) or not (po > 0):
        no_sl += 1
        continue
    r = abs(po - sl)
    if r <= 0:
        no_sl += 1
        continue
    mr = m["mfe"] / r
    if t["profit"] < 0:
        perd_mfe.append(mr)
    elif t["profit"] > 0:
        vinc_mfe.append(mr)

print("non_calcolabile=%d senza_sl=%d percorso=%d" % (esclusi_noncalc, no_sl, len(perd_mfe) + len(vinc_mfe)))
print("perdenti=%d vincenti=%d" % (len(perd_mfe), len(vinc_mfe)))
for s in (0.5, 1.0, 1.5):
    print("  perdenti >=%.1fR: %d (%.2f%%) | vincenti >=%.1fR: %d (%.2f%%)" % (
        s, sum(1 for x in perd_mfe if x >= s), 100.0 * sum(1 for x in perd_mfe if x >= s) / len(perd_mfe),
        s, sum(1 for x in vinc_mfe if x >= s), 100.0 * sum(1 for x in vinc_mfe if x >= s) / len(vinc_mfe)))
print("mediana mfe_r perdenti=%.4f vincenti=%.4f" % (median(perd_mfe), median(vinc_mfe)))
for s in (0.05, 0.10, 0.20):
    print("  <=%.2fR: perdenti %d | vincenti %d" % (s, sum(1 for x in perd_mfe if x <= s), sum(1 for x in vinc_mfe if x <= s)))
print("mfe==0 perdenti=%d vincenti=%d" % (
    sum(1 for t in raw if stato.get(t["positionId"], {}).get("stato") == "calcolato"
        and t["profit"] < 0 and stato[t["positionId"]]["mfe"] == 0),
    sum(1 for t in raw if stato.get(t["positionId"], {}).get("stato") == "calcolato"
        and t["profit"] > 0 and stato[t["positionId"]]["mfe"] == 0)))
