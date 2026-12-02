#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
motore_apprendimento.py — impara dalle posizioni demo chiuse e corregge i parametri.

SOLA LETTURA dei dati del trade journal: nessun ordine, nessuna modifica diretta a MT5,
nessuna chiamata di rete. Legge:
  risultati/ML_POST_TRADE.json      (motivo reale di chiusura dal broker, sessione,
                                      R realizzato — vedi ml_post_trade.py)
  risultati/REGISTRO_TRADE_LIVE.json (strategia dichiarata all'apertura, regola §12)

L'UNICA scrittura che l'esecutore legge e' risultati/PARAMETRI_STRATEGIA.json: un file
di soli numeri (RR minimo, distanza minima, acceso/spento) per (strategia, asset) e,
quando i dati lo mostrano, per (strategia, asset, sessione). esecutore_demo_live.py lo
legge con parametri_strategia() prima di valutare ogni candidata; se il file manca o non
contiene quella chiave, il comportamento resta IDENTICO a oggi (nessuna regressione).
Questo motore non invia e non modifica nessun ordine da solo.

Richiesta del proprietario (2 dicembre 2026): "fai un'azione, la impari, la metti da
parte, la correggi, la replichi" — un ciclo di apprendimento sulle operazioni reali del
conto demo. Autorizzato a creare varianti nuove di una strategia esistente quando il
campione lo mostra (es. condizionata alla sessione), MAI a inventare indicatori o
pattern dal nulla: ogni variante resta un sottoinsieme misurato di una strategia che
esiste gia' e che ha generato il campione.

Soglia di campione: 25 posizioni chiuse per (strategia, asset) prima di qualunque
correzione automatica (deciso dal proprietario: "almeno 20-30 trade", preso il centro).
Sotto soglia il motore scrive solo la lezione misurata, MAI un parametro: non si
corregge nulla sul rumore di pochi trade.

Uscite (scritte SOLO qui):
  risultati/APPRENDIMENTO_STRATEGIE.json   (tutti i gruppi, misurati, anche sotto soglia)
  risultati/APPRENDIMENTO_STRATEGIE.md     (stessa cosa, leggibile)
  risultati/PARAMETRI_STRATEGIA.json       (SOLO i gruppi sopra soglia con una correzione;
                                             rigenerato per intero a ogni corsa — e'
                                             generato, non va mai modificato a mano)

MISURATO (2 dicembre 2026): oggi nessuna posizione chiusa ha una strategia attribuita
('nome_formazione': 'dato non disponibile' per tutte le 65 chiuse) — sono posizioni
precedenti alla regola §12. Il motore funziona comunque (bucket 'NON_ATTRIBUITA'), e
comincera' a segmentare per strategia vera non appena le posizioni aperte da ora in
avanti (§12 gia' attivo) si chiuderanno in numero sufficiente.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import statistics
import sys

NON_DISP = "dato non disponibile"
SCHEMA = "motore-apprendimento-1"
NON_ATTRIBUITA = "NON_ATTRIBUITA"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(BASE_DIR, "risultati")
P_ML_POST_TRADE = os.path.join(RISULTATI, "ML_POST_TRADE.json")
P_REGISTRO = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.json")
OUT_JSON = os.path.join(RISULTATI, "APPRENDIMENTO_STRATEGIE.json")
OUT_MD = os.path.join(RISULTATI, "APPRENDIMENTO_STRATEGIE.md")
OUT_PARAMETRI = os.path.join(RISULTATI, "PARAMETRI_STRATEGIA.json")

SOGLIA_CAMPIONE = int(os.environ.get("FBL_SOGLIA_APPRENDIMENTO", "25"))
SOGLIA_CAMPIONE_VARIANTE = int(os.environ.get("FBL_SOGLIA_APPRENDIMENTO_VARIANTE", "15"))
DIFFERENZA_WINRATE_VARIANTE = 0.15   # 15 punti percentuali, per creare una variante per sessione
RR_MIN_BASE = float(os.environ.get("FBL_RR_MIN", "1.5"))
RR_MIN_TETTO = 3.0
DISTANZA_MIN_PIP_BASE = float(os.environ.get("FBL_DISTANZA_MIN_PIP", "3"))
SOGLIA_SL_SISTEMATICO = 0.60   # frequenza SL sopra cui, con R medio negativo, si spegne

CHIAVE_SEP = "::"


def chiave(strategia: str, asset: str, sessione: str | None = None) -> str:
    base = f"{strategia}{CHIAVE_SEP}{asset}"
    return f"{base}{CHIAVE_SEP}{sessione}" if sessione else base


def _leggi_json(percorso: str) -> dict | None:
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def nome_strategia(pos: dict) -> str:
    nome = ((pos.get("strategia") or {}).get("nome_formazione") or "").strip()
    if not nome or nome == NON_DISP:
        return NON_ATTRIBUITA
    return nome


def sessione_apertura(pos: dict) -> str | None:
    sess = (pos.get("perche_aperta") or {}).get("sessione")
    if not sess or sess == NON_DISP:
        return None
    return str(sess)


def posizioni_chiuse(ml_post_trade: dict | None) -> list[dict]:
    if not isinstance(ml_post_trade, dict):
        return []
    pos = ml_post_trade.get("posizioni") or []
    return [p for p in pos if isinstance(p, dict) and p.get("stato") == "CHIUSA"
            and isinstance(p.get("esito_reale"), dict)]


def raggruppa(chiuse: list[dict]) -> dict[tuple[str, str], list[dict]]:
    """Raggruppa per (strategia, asset). Non attribuisce mai una strategia che la
    posizione non dichiara: usa NON_ATTRIBUITA, mai indovinata da altri campi."""
    gruppi: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    for p in chiuse:
        asset = str(p.get("asset") or "")
        if not asset:
            continue
        gruppi[(nome_strategia(p), asset)].append(p)
    return dict(gruppi)


def statistiche(trades: list[dict]) -> dict:
    """Numeri misurati su un gruppo di posizioni chiuse. Nessuna stima oltre il
    campione dato: con 0 trade ogni percentuale e' NON_DISP, non 0%."""
    n = len(trades)
    out = {
        "n_chiuse": n,
        "win_rate": NON_DISP, "sl_rate": NON_DISP, "tp_rate": NON_DISP,
        "r_medio": NON_DISP, "pnl_netto_totale_eur": NON_DISP,
        "durata_media_minuti": NON_DISP,
    }
    if n == 0:
        return out
    esiti = [str((t.get("esito_reale") or {}).get("esito_dichiarato")) for t in trades]
    motivi = [str((t.get("esito_reale") or {}).get("motivo_broker")) for t in trades]
    r = [t.get("esito_reale", {}).get("r_realizzato") for t in trades
         if isinstance(t.get("esito_reale", {}).get("r_realizzato"), (int, float))]
    pnl = [t.get("esito_reale", {}).get("pnl_netto_eur") for t in trades
           if isinstance(t.get("esito_reale", {}).get("pnl_netto_eur"), (int, float))]
    durate = [t.get("esito_reale", {}).get("durata_minuti") for t in trades
              if isinstance(t.get("esito_reale", {}).get("durata_minuti"), (int, float))]
    out["win_rate"] = round(esiti.count("WIN") / n, 4)
    out["sl_rate"] = round(motivi.count("SL") / n, 4)
    out["tp_rate"] = round(motivi.count("TP") / n, 4)
    if r:
        out["r_medio"] = round(statistics.fmean(r), 4)
    if pnl:
        out["pnl_netto_totale_eur"] = round(sum(pnl), 2)
    if durate:
        out["durata_media_minuti"] = round(statistics.fmean(durate), 2)
    return out


def decidi_parametro(stat: dict, base_rr_min: float = RR_MIN_BASE,
                      base_distanza: float = DISTANZA_MIN_PIP_BASE) -> dict | None:
    """Decide una correzione per un gruppo SOPRA soglia. None = nessuna correzione
    (campione buono com'e'). Non decide nulla sotto SOGLIA_CAMPIONE: lo verifica il
    chiamante, non questa funzione, cosi' resta testabile in isolamento.

    Regole (dichiarate, nessuna euristica nascosta):
      1) r_medio negativo E sl_rate >= 60% -> spegni (campione mostra perdita
         sistematica, non rumore: sl_rate alto e R medio negativo insieme).
      2) r_medio positivo ma sotto 60% del RR minimo dichiarato -> alza rr_min di
         0,5 (fino al tetto 3.0): il campione mostra che si entra con un target
         raramente raggiunto rispetto al rischio preso.
      3) altrimenti -> nessuna correzione, il campione non giustifica un cambio.
    """
    r_medio = stat.get("r_medio")
    sl_rate = stat.get("sl_rate")
    if not isinstance(r_medio, (int, float)):
        return None
    if r_medio < 0 and isinstance(sl_rate, (int, float)) and sl_rate >= SOGLIA_SL_SISTEMATICO:
        return {"attiva": False,
                "motivo": (f"campione di {stat['n_chiuse']} trade: R medio {r_medio:.2f} negativo "
                           f"con il {sl_rate*100:.0f}% chiuse a stop loss - perdita sistematica, "
                           "non rumore")}
    if 0 <= r_medio < base_rr_min * 0.6:
        nuovo_rr = min(base_rr_min + 0.5, RR_MIN_TETTO)
        if nuovo_rr <= base_rr_min:
            return None
        return {"rr_min": nuovo_rr,
                "motivo": (f"campione di {stat['n_chiuse']} trade: R medio {r_medio:.2f} sotto il "
                           f"60% dell'RR minimo dichiarato ({base_rr_min}) - si restringe l'ingresso "
                           f"a RR >= {nuovo_rr}")}
    return None


def variante_per_sessione(trades: list[dict], stat_gruppo: dict) -> tuple[str, dict, dict] | None:
    """Cerca una sessione con campione sufficiente e winrate chiaramente migliore del
    gruppo intero. Se la trova, resta un SOTTOINSIEME misurato della stessa strategia
    (mai un pattern nuovo inventato). None se nessuna sessione si distingue."""
    win_rate_gruppo = stat_gruppo.get("win_rate")
    if not isinstance(win_rate_gruppo, (int, float)):
        return None
    per_sessione: dict[str, list[dict]] = collections.defaultdict(list)
    for t in trades:
        sess = sessione_apertura(t)
        if sess:
            per_sessione[sess].append(t)
    migliore: tuple[str, dict, dict] | None = None
    for sess, sotto in per_sessione.items():
        if len(sotto) < SOGLIA_CAMPIONE_VARIANTE:
            continue
        stat_sotto = statistiche(sotto)
        wr = stat_sotto.get("win_rate")
        if not isinstance(wr, (int, float)):
            continue
        if wr - win_rate_gruppo >= DIFFERENZA_WINRATE_VARIANTE:
            if migliore is None or wr > migliore[2]["win_rate"]:
                migliore = (sess, stat_sotto, stat_sotto)
    if migliore is None:
        return None
    sess, stat_sotto, _ = migliore
    return sess, stat_sotto, {
        "motivo": (f"sessione {sess}: winrate {stat_sotto['win_rate']*100:.0f}% su "
                   f"{stat_sotto['n_chiuse']} trade, contro {win_rate_gruppo*100:.0f}% del gruppo "
                   "intero - variante creata, resta la stessa strategia solo con il filtro di "
                   "sessione in piu'")
    }


def costruisci_report(ml_post_trade: dict | None) -> dict:
    chiuse = posizioni_chiuse(ml_post_trade)
    gruppi = raggruppa(chiuse)
    righe = []
    parametri: dict[str, dict] = {}
    for (strategia, asset), trades in sorted(gruppi.items()):
        stat = statistiche(trades)
        sopra_soglia = stat["n_chiuse"] >= SOGLIA_CAMPIONE
        correzione = decidi_parametro(stat) if sopra_soglia else None
        riga = {
            "strategia": strategia, "asset": asset, "statistiche": stat,
            "sopra_soglia_campione": sopra_soglia, "soglia_campione": SOGLIA_CAMPIONE,
            "correzione": correzione,
        }
        variante = None
        if sopra_soglia:
            variante = variante_per_sessione(trades, stat)
            if variante:
                sess, stat_sotto, info = variante
                riga["variante_sessione_creata"] = {
                    "sessione": sess, "statistiche": stat_sotto, **info,
                }
                parametri[chiave(strategia, asset, sess)] = {
                    "attiva": True,
                    "rr_min": (decidi_parametro(stat_sotto) or {}).get("rr_min", RR_MIN_BASE),
                    "motivo": info["motivo"],
                }
        if correzione is not None:
            parametri[chiave(strategia, asset)] = {
                k: v for k, v in correzione.items() if k != "motivo"
            } | {"motivo": correzione["motivo"]}
        righe.append(riga)
    return {
        "schema": SCHEMA,
        "soglia_campione": SOGLIA_CAMPIONE,
        "soglia_campione_variante": SOGLIA_CAMPIONE_VARIANTE,
        "n_posizioni_chiuse_totali": len(chiuse),
        "gruppi": righe,
        "parametri_generati": parametri,
    }


def scrivi_md(report: dict) -> str:
    righe = ["# Apprendimento dalle strategie — generato automaticamente", "",
             f"Posizioni chiuse analizzate: **{report['n_posizioni_chiuse_totali']}**. "
             f"Soglia di campione per correggere un parametro: **{report['soglia_campione']}** trade "
             f"per (strategia, asset); per creare una variante per sessione: "
             f"**{report['soglia_campione_variante']}**.", ""]
    for g in report["gruppi"]:
        s = g["statistiche"]
        righe.append(f"## {g['strategia']} — {g['asset']}")
        righe.append(f"- Trade chiusi: {s['n_chiuse']} "
                      f"({'sopra' if g['sopra_soglia_campione'] else 'sotto'} soglia)")
        righe.append(f"- Win rate: {s['win_rate']} · SL: {s['sl_rate']} · TP: {s['tp_rate']} · "
                      f"R medio: {s['r_medio']} · P/L netto: {s['pnl_netto_totale_eur']} EUR")
        if g.get("correzione"):
            righe.append(f"- **Correzione applicata**: {g['correzione']}")
        elif g["sopra_soglia_campione"]:
            righe.append("- Nessuna correzione: il campione non la giustifica.")
        else:
            righe.append("- Nessuna correzione: campione sotto soglia, solo lezione misurata.")
        if g.get("variante_sessione_creata"):
            v = g["variante_sessione_creata"]
            righe.append(f"- **Variante creata per sessione {v['sessione']}**: {v['motivo']}")
        righe.append("")
    return "\n".join(righe)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)

    if args.selftest:
        return _selftest()

    ml_post_trade = _leggi_json(P_ML_POST_TRADE)
    report = costruisci_report(ml_post_trade)
    os.makedirs(RISULTATI, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(scrivi_md(report))
    with open(OUT_PARAMETRI, "w", encoding="utf-8") as f:
        json.dump({"schema": SCHEMA, "parametri": report["parametri_generati"]},
                   f, ensure_ascii=False, indent=2)
    print(f"Gruppi analizzati: {len(report['gruppi'])} · "
          f"parametri generati: {len(report['parametri_generati'])} · "
          f"posizioni chiuse: {report['n_posizioni_chiuse_totali']}")
    return 0


# ------------------------------------------------------------------ selftest


def _trade(esito, motivo_broker, r, sessione="Londra (08-13)", asset="XAUUSD",
           strategia=NON_DISP, pnl=10.0, durata=30.0):
    return {
        "stato": "CHIUSA", "asset": asset,
        "strategia": {"nome_formazione": strategia},
        "perche_aperta": {"sessione": sessione},
        "esito_reale": {"esito_dichiarato": esito, "motivo_broker": motivo_broker,
                         "r_realizzato": r, "pnl_netto_eur": pnl, "durata_minuti": durata},
    }


def _selftest() -> int:
    casi = []

    def prova(nome, cond):
        casi.append((nome, bool(cond)))

    # 1) chiave() e NON_ATTRIBUITA
    prova("01 chiave senza sessione", chiave("StrategiaX", "XAUUSD") == "StrategiaX::XAUUSD")
    prova("02 chiave con sessione",
          chiave("StrategiaX", "XAUUSD", "Londra") == "StrategiaX::XAUUSD::Londra")
    prova("03 nome_strategia dato non disponibile -> NON_ATTRIBUITA",
          nome_strategia({"strategia": {"nome_formazione": NON_DISP}}) == NON_ATTRIBUITA)
    prova("04 nome_strategia reale",
          nome_strategia({"strategia": {"nome_formazione": "OB+CHoCH"}}) == "OB+CHoCH")

    # 5) statistiche su zero trade: NON_DISP, non 0
    s0 = statistiche([])
    prova("05 zero trade -> win_rate non disponibile", s0["win_rate"] == NON_DISP)

    # 6) statistiche misurate
    trades = [_trade("WIN", "TP", 2.0), _trade("WIN", "TP", 2.0), _trade("LOSS", "SL", -1.0)]
    s = statistiche(trades)
    prova("06 win_rate 2/3", abs(s["win_rate"] - 2 / 3) < 1e-3)
    prova("07 sl_rate 1/3", abs(s["sl_rate"] - 1 / 3) < 1e-3)
    prova("08 r_medio", abs(s["r_medio"] - (2.0 + 2.0 - 1.0) / 3) < 1e-9)

    # 9) decidi_parametro: perdita sistematica -> spegni
    stat_persa = {"n_chiuse": 30, "r_medio": -0.4, "sl_rate": 0.7}
    corr = decidi_parametro(stat_persa)
    prova("09 perdita sistematica -> attiva False", corr is not None and corr["attiva"] is False)

    # 10) decidi_parametro: R medio basso ma positivo -> alza RR minimo
    stat_debole = {"n_chiuse": 30, "r_medio": 0.5, "sl_rate": 0.3}
    corr2 = decidi_parametro(stat_debole, base_rr_min=1.5)
    prova("10 R medio debole -> rr_min alzato", corr2 is not None and corr2["rr_min"] == 2.0)

    # 11) decidi_parametro: buon campione -> nessuna correzione
    stat_buona = {"n_chiuse": 30, "r_medio": 2.0, "sl_rate": 0.2}
    prova("11 buon campione -> nessuna correzione", decidi_parametro(stat_buona) is None)

    # 12) decidi_parametro: R medio None -> nessuna correzione (dato non disponibile)
    prova("12 r_medio non numerico -> nessuna correzione",
          decidi_parametro({"n_chiuse": 30, "r_medio": NON_DISP, "sl_rate": 0.5}) is None)

    # 13) variante per sessione: una sessione molto migliore -> variante creata
    molti = ([_trade("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(18)]
             + [_trade("LOSS", "SL", -1.0, sessione="Tokyo (00-08)") for _ in range(12)]
             + [_trade("WIN", "TP", 2.0, sessione="Tokyo (00-08)") for _ in range(3)])
    stat_molti = statistiche(molti)
    v = variante_per_sessione(molti, stat_molti)
    prova("13 variante trovata per Londra", v is not None and v[0] == "Londra (08-13)")

    # 14) variante per sessione: nessuna differenza -> nessuna variante
    uniforme = [_trade("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(10)] + \
               [_trade("WIN", "TP", 2.0, sessione="Tokyo (00-08)") for _ in range(10)]
    prova("14 nessuna differenza -> nessuna variante",
          variante_per_sessione(uniforme, statistiche(uniforme)) is None)

    # 15) raggruppa: NON_ATTRIBUITA e asset diversi separati
    misti = [_trade("WIN", "TP", 1.0, asset="XAUUSD"), _trade("WIN", "TP", 1.0, asset="EURUSD")]
    gr = raggruppa(misti)
    prova("15 raggruppa per asset separa i gruppi", len(gr) == 2)

    # 16) costruisci_report: sotto soglia -> nessun parametro generato
    report_sotto = costruisci_report({"posizioni": trades})
    prova("16 sotto soglia -> nessun parametro", report_sotto["parametri_generati"] == {})

    # 17) costruisci_report: sopra soglia con perdita sistematica -> parametro spento
    persi = [_trade("LOSS", "SL", -1.0, asset="GBPUSD") for _ in range(26)]
    report_sopra = costruisci_report({"posizioni": persi})
    chiavi = list(report_sopra["parametri_generati"].keys())
    prova("17 sopra soglia -> parametro generato", len(chiavi) == 1)
    prova("18 parametro spegne la strategia",
          report_sopra["parametri_generati"][chiavi[0]].get("attiva") is False)

    # 19) ml_post_trade assente/malformato -> report vuoto, nessun crash
    report_vuoto = costruisci_report(None)
    prova("19 input assente -> nessun gruppo", report_vuoto["gruppi"] == [])

    # 20) scrivi_md non lancia eccezioni e contiene il nome strategia
    md = scrivi_md(report_sopra)
    prova("20 md contiene la strategia", NON_ATTRIBUITA in md)

    passati = sum(1 for _, ok in casi if ok)
    for nome, ok in casi:
        print(f"{'PASS' if ok else 'FAIL'}  {nome}")
    print(f"SELFTEST: {passati}/{len(casi)} passati")
    return 0 if passati == len(casi) else 1


if __name__ == "__main__":
    sys.exit(main())
