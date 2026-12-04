#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Riconciliazione delle quattro fonti di verita' dei trade demo.

Fonti (sola lettura):
  1. Registro   - risultati/REGISTRO_TRADE_LIVE.json (tentativi[])
  2. Ordini ponte - dati/ordini_ponte.json (mappa ticket -> {tipo,motivo,at})
  3. ML_POST_TRADE - risultati/ML_POST_TRADE.json (posizioni[])
  4. Eventi - risultati/osserva_trade_eventi.json (lista eventi)

Chiave primaria: commento broker `FBL-Demo-*` quando presente.
Fallback: ticket, se collega in modo univoco a un FBL-Demo noto; altrimenti
record dichiarato senza chiave FBL-Demo.

Nessuna rete, nessun ordine, nessuna modifica ai file sorgente. Scrive solo il
report JSON nella cartella richiesta.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
from typing import Any

SCHEMA = "riconciliazione-fonti-1"
CHIAVE_PRIMARIA = (
    "commento broker FBL-Demo-* quando presente; "
    "fallback ticket collegato a un FBL-Demo noto; "
    "altrimenti record senza chiave FBL-Demo dichiarato esplicitamente"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(BASE_DIR))
RISULTATI = os.path.join(BASE_DIR, "risultati")

DEFAULT_REGISTRO = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.json")
DEFAULT_ORDINI_PONTE = os.path.join(REPO_ROOT, "dati", "ordini_ponte.json")
DEFAULT_ML = os.path.join(RISULTATI, "ML_POST_TRADE.json")
DEFAULT_EVENTI = os.path.join(RISULTATI, "osserva_trade_eventi.json")
DEFAULT_REPORT_DIR = RISULTATI
NOME_REPORT = "RICONCILIAZIONE_FONTI.json"

FONTI = ("registro", "ordini_ponte", "ml_post_trade", "eventi")


def ora_utc() -> str:
    return (
        datetime.datetime.now(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def _leggi_json(percorso: str) -> tuple[Any, dict]:
    meta = {
        "percorso": percorso,
        "esiste": os.path.isfile(percorso),
        "leggibile": False,
        "errore": None,
        "record_totali": 0,
    }
    if not meta["esiste"]:
        meta["errore"] = "file assente"
        return None, meta
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            dati = json.load(f)
        meta["leggibile"] = True
        return dati, meta
    except Exception as exc:  # pragma: no cover - caso difensivo, comportamento verificato via meta
        meta["errore"] = f"{type(exc).__name__}: {exc}"
        return None, meta


def _ticket_str(valore: Any) -> str | None:
    if valore is None:
        return None
    if isinstance(valore, bool):
        return None
    if isinstance(valore, int):
        return str(valore)
    if isinstance(valore, float):
        if valore.is_integer():
            return str(int(valore))
        return str(valore)
    if isinstance(valore, str):
        s = valore.strip()
        if not s or s.lower() == "dato non disponibile":
            return None
        # normalizza "1001.0"
        if s.isdigit():
            return s
        try:
            f = float(s)
            if f.is_integer():
                return str(int(f))
        except ValueError:
            pass
        return s
    return str(valore)


def _commento_fbl(valore: Any) -> str | None:
    if not isinstance(valore, str):
        return None
    s = valore.strip()
    if s.startswith("FBL-Demo-"):
        return s
    return None


def _norm_direzione(valore: Any) -> str | None:
    if not isinstance(valore, str):
        return None
    s = valore.strip().upper()
    if s in {"BUY", "LONG"}:
        return "LONG"
    if s in {"SELL", "SHORT"}:
        return "SHORT"
    return s or None


def _record_registro(raw: dict) -> dict:
    ticket = _ticket_str(raw.get("ticket"))
    commento = _commento_fbl(raw.get("ordine_commento"))
    return {
        "fonte": "registro",
        "chiave_fbl_demo": commento,
        "ticket": ticket,
        "id_opportunita": raw.get("id_opportunita"),
        "asset": raw.get("asset"),
        "direzione": _norm_direzione(raw.get("direzione_testo")),
        "esito": raw.get("esito"),
        "timestamp": raw.get("timestamp_opportunita_utc") or raw.get("timestamp_rilevamento_utc"),
        "dettaglio": {
            "ordine_commento": raw.get("ordine_commento"),
            "invio_tentato": raw.get("invio_tentato"),
            "esito_finale": raw.get("esito_finale"),
            "nome_formazione": raw.get("nome_formazione"),
        },
    }


def _record_ordini_ponte(ticket: str, raw: dict) -> dict:
    return {
        "fonte": "ordini_ponte",
        "chiave_fbl_demo": None,
        "ticket": _ticket_str(ticket),
        "id_opportunita": None,
        "asset": None,
        "direzione": None,
        "esito": raw.get("tipo"),
        "timestamp": raw.get("at"),
        "dettaglio": {
            "tipo": raw.get("tipo"),
            "motivo": raw.get("motivo"),
            "at": raw.get("at"),
        },
    }


def _record_ml(raw: dict) -> dict:
    ticket = _ticket_str(raw.get("ticket"))
    return {
        "fonte": "ml_post_trade",
        "chiave_fbl_demo": None,
        "ticket": ticket,
        "id_opportunita": None,
        "asset": raw.get("asset"),
        "direzione": _norm_direzione(raw.get("direzione")),
        "esito": raw.get("stato"),
        "timestamp": raw.get("apertura_utc"),
        "dettaglio": {
            "stato": raw.get("stato"),
            "chiusura_utc": raw.get("chiusura_utc"),
            "pnl_eur": raw.get("pnl_eur"),
            "strategia": (raw.get("strategia") or {}).get("nome_formazione"),
            "fonte_attribuzione": (raw.get("strategia") or {}).get("fonte_attribuzione"),
        },
    }


def _record_evento(raw: dict) -> dict:
    ticket = _ticket_str(raw.get("ticket"))
    return {
        "fonte": "eventi",
        "chiave_fbl_demo": None,
        "ticket": ticket,
        "id_opportunita": None,
        "asset": raw.get("asset"),
        "direzione": _norm_direzione(raw.get("direzione")),
        "esito": raw.get("tipo"),
        "timestamp": raw.get("rilevato_utc") or raw.get("apertura_utc"),
        "dettaglio": {
            "id_evento": raw.get("id_evento"),
            "tipo": raw.get("tipo"),
            "apertura_utc": raw.get("apertura_utc"),
            "chiusura_utc": raw.get("chiusura_utc"),
            "pl_eur": raw.get("pl_eur"),
            "strategia": raw.get("strategia"),
        },
    }


def _carica_registro(percorso: str) -> tuple[list[dict], dict]:
    dati, meta = _leggi_json(percorso)
    records = []
    if meta["leggibile"] and isinstance(dati, dict):
        tentativi = dati.get("tentativi")
        if isinstance(tentativi, list):
            for raw in tentativi:
                if isinstance(raw, dict):
                    records.append(_record_registro(raw))
            meta["record_totali"] = len(records)
        else:
            meta["errore"] = "formato inatteso: manca lista tentativi[]"
    elif meta["leggibile"]:
        meta["errore"] = "formato inatteso: atteso oggetto con tentativi[]"
    return records, meta


def _carica_ordini_ponte(percorso: str) -> tuple[list[dict], dict]:
    dati, meta = _leggi_json(percorso)
    records = []
    if meta["leggibile"] and isinstance(dati, dict):
        for ticket, raw in dati.items():
            if isinstance(raw, dict):
                records.append(_record_ordini_ponte(str(ticket), raw))
        meta["record_totali"] = len(records)
    elif meta["leggibile"]:
        meta["errore"] = "formato inatteso: atteso oggetto ticket->record"
    return records, meta


def _carica_ml(percorso: str) -> tuple[list[dict], dict]:
    dati, meta = _leggi_json(percorso)
    records = []
    if meta["leggibile"] and isinstance(dati, dict):
        posizioni = dati.get("posizioni")
        if isinstance(posizioni, list):
            for raw in posizioni:
                if isinstance(raw, dict):
                    records.append(_record_ml(raw))
            meta["record_totali"] = len(records)
        else:
            meta["errore"] = "formato inatteso: manca lista posizioni[]"
    elif meta["leggibile"]:
        meta["errore"] = "formato inatteso: atteso oggetto con posizioni[]"
    return records, meta


def _carica_eventi(percorso: str) -> tuple[list[dict], dict]:
    dati, meta = _leggi_json(percorso)
    records = []
    if meta["leggibile"] and isinstance(dati, list):
        for raw in dati:
            if isinstance(raw, dict):
                records.append(_record_evento(raw))
        meta["record_totali"] = len(records)
    elif meta["leggibile"]:
        # tollera anche {"eventi":[...]} per robustezza, ma lo dichiara
        if isinstance(dati, dict) and isinstance(dati.get("eventi"), list):
            for raw in dati["eventi"]:
                if isinstance(raw, dict):
                    records.append(_record_evento(raw))
            meta["record_totali"] = len(records)
            meta["avviso"] = "formato non canonico: eventi letti da oggetto.eventi[]"
        else:
            meta["errore"] = "formato inatteso: attesa lista eventi"
    return records, meta


def _nuovo_gruppo(chiave: str, chiave_tipo: str) -> dict:
    return {
        "chiave_fbl_demo": chiave if chiave_tipo == "fbl_demo" else None,
        "chiave_gruppo": chiave,
        "chiave_tipo": chiave_tipo,
        "ticket_collegati": [],
        "presenza": {f: False for f in FONTI},
        "conteggio_per_fonte": {f: 0 for f in FONTI},
        "mancanti": [],
        "record_per_fonte": {f: [] for f in FONTI},
        "collegamenti": [],
        "problemi": [],
    }


def _aggiungi_record(gruppo: dict, record: dict, via: str) -> None:
    fonte = record["fonte"]
    gruppo["record_per_fonte"][fonte].append(record)
    gruppo["conteggio_per_fonte"][fonte] += 1
    gruppo["presenza"][fonte] = gruppo["conteggio_per_fonte"][fonte] > 0
    ticket = record.get("ticket")
    if ticket and ticket not in gruppo["ticket_collegati"]:
        gruppo["ticket_collegati"].append(ticket)
    gruppo["collegamenti"].append({
        "fonte": fonte,
        "via": via,
        "ticket": ticket,
        "chiave_fbl_demo_record": record.get("chiave_fbl_demo"),
    })


def _finalizza_gruppo(gruppo: dict) -> dict:
    gruppo["mancanti"] = [f for f in FONTI if not gruppo["presenza"][f]]

    # ambiguita'/problemi
    ticket_set = set(gruppo["ticket_collegati"])
    if gruppo["chiave_tipo"] == "fbl_demo":
        # ticket mancante nel registro?
        reg_senza_ticket = [
            r for r in gruppo["record_per_fonte"]["registro"] if not r.get("ticket")
        ]
        if reg_senza_ticket:
            gruppo["problemi"].append(
                "ambiguo: record registro con chiave FBL-Demo ma ticket mancante"
            )
        # duplicati: stesso commento con piu ticket o piu record registro
        if len(ticket_set) > 1:
            gruppo["problemi"].append(
                "ambiguo: duplicato/conflitto, stessa chiave FBL-Demo collegata a piu ticket: "
                + ", ".join(sorted(ticket_set))
            )
        if len(gruppo["record_per_fonte"]["registro"]) > 1:
            gruppo["problemi"].append(
                "ambiguo: duplicato, piu record registro per la stessa chiave FBL-Demo"
            )
    else:
        gruppo["problemi"].append(
            "ambiguo: commento FBL-Demo assente, gruppo basato su fallback ticket"
        )
        if not ticket_set:
            gruppo["problemi"].append("ambiguo: ticket mancante")

    # mismatch fattuali tra fonti (asset/direzione)
    asset_vals = {}
    dir_vals = {}
    for fonte in FONTI:
        for r in gruppo["record_per_fonte"][fonte]:
            if r.get("asset"):
                asset_vals.setdefault(str(r["asset"]).upper(), set()).add(fonte)
            if r.get("direzione"):
                dir_vals.setdefault(str(r["direzione"]).upper(), set()).add(fonte)
    if len(asset_vals) > 1:
        gruppo["problemi"].append(
            "mismatch/incoerenza asset tra fonti: " + ", ".join(sorted(asset_vals.keys()))
        )
    if len(dir_vals) > 1:
        gruppo["problemi"].append(
            "mismatch/incoerenza direzione tra fonti: " + ", ".join(sorted(dir_vals.keys()))
        )

    # stato sintetico
    has_mismatch = any(
        ("mismatch" in p.lower()) or ("incoerenza" in p.lower()) for p in gruppo["problemi"]
    )
    has_ambiguo = any("ambiguo" in p.lower() for p in gruppo["problemi"])
    if has_mismatch:
        gruppo["stato"] = "mismatch"
    elif gruppo["mancanti"]:
        gruppo["stato"] = "incompleto"
    elif has_ambiguo:
        gruppo["stato"] = "ambiguo"
    else:
        gruppo["stato"] = "match"

    # dedup problemi mantenendo ordine
    visti = set()
    puliti = []
    for p in gruppo["problemi"]:
        if p not in visti:
            visti.add(p)
            puliti.append(p)
    gruppo["problemi"] = puliti
    return gruppo


def riconcilia(
    file_registro: str | None = None,
    file_ordini_ponte: str | None = None,
    file_ml_post_trade: str | None = None,
    file_eventi: str | None = None,
    cartella_report: str | None = None,
    nome_report: str = NOME_REPORT,
) -> dict:
    file_registro = file_registro or DEFAULT_REGISTRO
    file_ordini_ponte = file_ordini_ponte or DEFAULT_ORDINI_PONTE
    file_ml_post_trade = file_ml_post_trade or DEFAULT_ML
    file_eventi = file_eventi or DEFAULT_EVENTI
    cartella_report = cartella_report or DEFAULT_REPORT_DIR

    reg_records, reg_meta = _carica_registro(file_registro)
    ponte_records, ponte_meta = _carica_ordini_ponte(file_ordini_ponte)
    ml_records, ml_meta = _carica_ml(file_ml_post_trade)
    ev_records, ev_meta = _carica_eventi(file_eventi)

    fonti_meta = {
        "registro": reg_meta,
        "ordini_ponte": ponte_meta,
        "ml_post_trade": ml_meta,
        "eventi": ev_meta,
    }

    # Indici da registro: FBL-Demo -> gruppo, ticket -> FBL-Demo
    gruppi: dict[str, dict] = {}
    ticket_a_fbl: dict[str, str] = {}
    ticket_conflitto: set[str] = set()

    for rec in reg_records:
        commento = rec.get("chiave_fbl_demo")
        ticket = rec.get("ticket")
        if commento:
            g = gruppi.get(commento)
            if g is None:
                g = _nuovo_gruppo(commento, "fbl_demo")
                gruppi[commento] = g
            _aggiungi_record(g, rec, "commento_fbl_demo")
            if ticket:
                prev = ticket_a_fbl.get(ticket)
                if prev and prev != commento:
                    ticket_conflitto.add(ticket)
                else:
                    ticket_a_fbl[ticket] = commento
        else:
            # senza commento: gruppo ticket-only, o senza_chiave
            if ticket:
                k = f"TICKET-{ticket}"
                g = gruppi.get(k)
                if g is None:
                    g = _nuovo_gruppo(k, "ticket")
                    gruppi[k] = g
                _aggiungi_record(g, rec, "ticket_senza_commento")
            else:
                k = f"SENZA-CHIAVE-registro-{len([x for x in gruppi if x.startswith('SENZA-CHIAVE-registro-')]) + 1}"
                g = _nuovo_gruppo(k, "senza_chiave")
                gruppi[k] = g
                _aggiungi_record(g, rec, "senza_commento_ne_ticket")

    # Altre fonti: collegamento per ticket
    def _allega(records: list[dict], nome_fonte: str) -> None:
        for rec in records:
            ticket = rec.get("ticket")
            if ticket and ticket in ticket_a_fbl and ticket not in ticket_conflitto:
                k = ticket_a_fbl[ticket]
                _aggiungi_record(gruppi[k], rec, "ticket")
            elif ticket and ticket in ticket_conflitto:
                k = f"TICKET-CONFLITTO-{ticket}"
                g = gruppi.get(k)
                if g is None:
                    g = _nuovo_gruppo(k, "ticket_conflitto")
                    g["problemi"].append(
                        "ambiguo: ticket collegato a piu chiavi FBL-Demo diverse nel registro"
                    )
                    gruppi[k] = g
                _aggiungi_record(g, rec, "ticket_conflitto")
            elif ticket:
                # prova a trovare gruppo ticket-only creato dal registro
                k = f"TICKET-{ticket}"
                g = gruppi.get(k)
                if g is None:
                    g = _nuovo_gruppo(k, "ticket")
                    gruppi[k] = g
                _aggiungi_record(g, rec, "ticket")
            else:
                k = f"SENZA-CHIAVE-{nome_fonte}-{len([x for x in gruppi if x.startswith(f'SENZA-CHIAVE-{nome_fonte}-')]) + 1}"
                g = _nuovo_gruppo(k, "senza_chiave")
                gruppi[k] = g
                _aggiungi_record(g, rec, "senza_commento_ne_ticket")

    _allega(ponte_records, "ordini_ponte")
    _allega(ml_records, "ml_post_trade")
    _allega(ev_records, "eventi")

    # Se un ticket è in conflitto, segnala anche nei gruppi FBL-Demo coinvolti
    if ticket_conflitto:
        for g in gruppi.values():
            if g["chiave_tipo"] != "fbl_demo":
                continue
            inter = ticket_conflitto.intersection(set(g["ticket_collegati"]))
            for t in sorted(inter):
                g["problemi"].append(
                    f"ambiguo: ticket {t} appare associato a piu chiavi FBL-Demo (conflitto di join)"
                )

    gruppi_finali = [_finalizza_gruppo(g) for g in gruppi.values()]
    # ordina: FBL-Demo prima, poi ticket, poi senza chiave; stabile per chiave
    ordine_tipo = {"fbl_demo": 0, "ticket": 1, "ticket_conflitto": 2, "senza_chiave": 3}
    gruppi_finali.sort(key=lambda g: (ordine_tipo.get(g["chiave_tipo"], 9), g["chiave_gruppo"]))

    senza_chiave = [g for g in gruppi_finali if g["chiave_tipo"] == "senza_chiave"]
    gruppi_normali = [g for g in gruppi_finali if g["chiave_tipo"] != "senza_chiave"]

    mancanti_per_fonte = {f: 0 for f in FONTI}
    mismatch = 0
    ambigui = 0
    match = 0
    incompleti = 0
    for g in gruppi_finali:
        for f in g["mancanti"]:
            mancanti_per_fonte[f] += 1
        if g["stato"] == "mismatch":
            mismatch += 1
        if g["stato"] == "match":
            match += 1
        if g["stato"] == "incompleto":
            incompleti += 1
        if any("ambiguo" in p.lower() for p in g["problemi"]):
            ambigui += 1

    report = {
        "schema": SCHEMA,
        "generato_utc": ora_utc(),
        "chiave_primaria": CHIAVE_PRIMARIA,
        "fonti": fonti_meta,
        "gruppi": gruppi_normali,
        "senza_chiave": senza_chiave,
        "riepilogo": {
            "totale_gruppi": len(gruppi_normali),
            "totale_senza_chiave": len(senza_chiave),
            "match": match,
            "mismatch": mismatch,
            "incompleti": incompleti,
            "ambigui": ambigui,
            "mancanti_per_fonte": mancanti_per_fonte,
            "record_per_fonte": {f: fonti_meta[f].get("record_totali", 0) for f in FONTI},
        },
        "limiti": [
            "Sola lettura: nessuna rete, nessun ordine, nessuna modifica ai file sorgente.",
            "Il commento FBL-Demo-* e' presente nel registro come ordine_commento; ordini_ponte, ML_POST_TRADE ed eventi non lo espongono e vengono collegati per ticket quando possibile.",
            "ordini_ponte.json registra ticket/tipo/motivo/at del ponte; non contiene commento broker ne asset/direzione, quindi match per asset/direzione con questa fonte non e' verificabile.",
            "Un match indica presenza/coerenza verificabile tra le fonti disponibili, non la verita' assoluta del trade.",
            "Record senza ticket e senza FBL-Demo non sono riconciliabili automaticamente: riportati in senza_chiave.",
        ],
    }

    os.makedirs(cartella_report, exist_ok=True)
    out_path = os.path.join(cartella_report, nome_report)
    tmp_path = out_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, out_path)
    report["_percorso_report"] = out_path
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Riconcilia le 4 fonti trade demo per chiave FBL-Demo-*.")
    parser.add_argument("--registro", default=DEFAULT_REGISTRO)
    parser.add_argument("--ordini-ponte", default=DEFAULT_ORDINI_PONTE)
    parser.add_argument("--ml-post-trade", default=DEFAULT_ML)
    parser.add_argument("--eventi", default=DEFAULT_EVENTI)
    parser.add_argument("--cartella-report", default=DEFAULT_REPORT_DIR)
    parser.add_argument("--nome-report", default=NOME_REPORT)
    args = parser.parse_args()
    report = riconcilia(
        file_registro=args.registro,
        file_ordini_ponte=args.ordini_ponte,
        file_ml_post_trade=args.ml_post_trade,
        file_eventi=args.eventi,
        cartella_report=args.cartella_report,
        nome_report=args.nome_report,
    )
    r = report["riepilogo"]
    print(
        f"RICONCILIAZIONE_FONTI: gruppi={r['totale_gruppi']} match={r['match']} "
        f"mismatch={r['mismatch']} incompleti={r['incompleti']} ambigui={r['ambigui']} "
        f"senza_chiave={r['totale_senza_chiave']} -> {report['_percorso_report']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
