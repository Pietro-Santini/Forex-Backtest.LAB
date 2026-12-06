#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Normalizzazione idempotente dei record apprendimento/feedback (gap 0B).

Obiettivo: assicurare campi top-level `confidenza` e `candela_apertura`
quando sono derivabili con certezza dai campi esistenti.
Non inventa valori: se non derivabile, lascia il campo assente/None.

Uso come script (sicuro, backup .bak):
  python laboratorio/ricerca_strategie/normalizza_record_apprendimento.py --file percorso.json --tipo auto

Senza --scrivi fa solo misura (dry-run).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
from typing import Any

NON_DISP = "dato non disponibile"

# mappatura esplicita motivo chiusura (Cap. 3.15): categorie stabili per apprendimento
_MOTIVO_CHIUSURA_CATEGORIE = ("TP", "SL", "manuale", "struttura invalidata", "altro")


def normalizza_motivo_chiusura(valore: Any) -> str | None:
    """Mappa un motivo di chiusura grezzo in una categoria esplicita.

    Ritorna una delle categorie TP/SL/manuale/struttura invalidata/altro,
    oppure None se il valore non è derivabile (assente / dato non disponibile).
    Non inventa: usa solo pattern testuali presenti nel valore.
    """
    if valore is None:
        return None
    if not isinstance(valore, str):
        valore = str(valore)
    t = valore.strip()
    if not t:
        return None
    tl = t.lower()
    if tl == NON_DISP.lower() or tl in {"none", "null", "n/d", "nd", "nan"}:
        return None
    # struttura invalidata prima di SL/TP generici (può contenere "stop" in testi futuri)
    if "invalidat" in tl or "struttura rotta" in tl or "struttura non valida" in tl:
        return "struttura invalidata"
    # TP / target
    if (
        tl == "tp"
        or "take profit" in tl
        or "target raggiunto" in tl
        or "target struttura raggiunto" in tl
        or "toccato tp" in tl
        or "hit tp" in tl
        or tl.startswith("tp ")
        or tl.endswith(" tp")
    ):
        return "TP"
    # SL / stop (escluso stop-profit che è gestione, non motivo di chiusura broker)
    if (
        tl == "sl"
        or "stop loss" in tl
        or "stop struttura colpito" in tl
        or "stop out" in tl
        or "stopped out" in tl
        or "toccato sl" in tl
        or "hit sl" in tl
        or tl.startswith("sl ")
        or tl.endswith(" sl")
    ) and "stop-profit" not in tl and "stop profit" not in tl:
        return "SL"
    # manuale / chiusura da utente
    if (
        "manual" in tl
        or ("chius" in tl and "utente" in tl)
        or "closed by client" in tl
        or "close by client" in tl
        or "closed_by_client" in tl
        or "client" in tl and "clos" in tl
        or ("disattivato" in tl and "manual" in tl)
    ):
        return "manuale"
    # broker reason noti MT5
    if tl in {"so", "stopout"}:
        return "SL"
    return "altro"


def motivo_chiusura_derivato(record: dict) -> tuple[Any, str | None]:
    """Restituisce (categoria, fonte) o (None, None) se non derivabile."""
    # se già normalizzato valido
    esistente = record.get("motivo_chiusura_normalizzato")
    if _valore_presente(esistente) and str(esistente) in _MOTIVO_CHIUSURA_CATEGORIE:
        return str(esistente), "top-level"

    for chiave in ("motivo_chiusura", "reason", "motivo", "perche_chiusa", "motivo_esito"):
        v = record.get(chiave)
        cat = normalizza_motivo_chiusura(v)
        if cat is not None:
            return cat, chiave
    # nested comuni
    er = record.get("esito_reale")
    if isinstance(er, dict):
        for chiave in ("motivo_chiusura", "motivo", "esito"):
            cat = normalizza_motivo_chiusura(er.get(chiave))
            if cat is not None:
                return cat, f"esito_reale.{chiave}"
    return None, None

# campi noti da cui la confidenza top-level puo' essere derivata con certezza
_CONFIDENZA_ALTERNATIVE = (
    "confidenza",
    "confidence",
    "score_confidenza",
    "confidenza_punteggio",
    "confidenza_etichetta",
)
_CONFIDENZA_NESTED = (
    ("ml", "confidenza"),
    ("ml", "confidence"),
    ("ml", "score_confidenza"),
    ("analisi", "confidenza"),
    ("strategia", "confidenza"),
)


def _estrai_annidato_profondo(record: dict, percorso: tuple[str, ...]) -> Any:
    cur: Any = record
    for k in percorso:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur

_CONFIDENZA_NESTED_PROFONDO = (
    ("strategia", "dettaglio", "confidenza"),
)

# campi noti da cui candela_apertura puo' essere derivata con certezza
_CANDELA_ALTERNATIVE = (
    "candela_apertura",
    "candela",
    "candle_open",
    "apertura_candela",
    "candela_entry",
)
_CANDELA_NESTED = (
    ("ml", "candela_apertura"),
    ("ml", "candela"),
    ("apertura", "candela"),
)


def _valore_presente(v: Any) -> bool:
    if v is None:
        return False
    if isinstance(v, str) and v.strip() == "":
        return False
    if isinstance(v, str) and v.strip().lower() == NON_DISP.lower():
        return False
    return True


def _estrai_annidato(record: dict, percorso: tuple[str, str]) -> Any:
    a, b = percorso
    contenitore = record.get(a)
    if not isinstance(contenitore, dict):
        return None
    return contenitore.get(b)


def confidenza_derivata(record: dict) -> tuple[Any, str | None]:
    """Restituisce (valore, fonte) o (None, None) se non derivabile."""
    # top-level già valido
    if _valore_presente(record.get("confidenza")):
        return record.get("confidenza"), "top-level"

    # alternative top-level: preferisce struttura ricca punteggio+etichetta
    punteggio = record.get("confidenza_punteggio")
    etichetta = record.get("confidenza_etichetta")
    if _valore_presente(punteggio) or _valore_presente(etichetta):
        return {
            "punteggio": punteggio if _valore_presente(punteggio) else None,
            "etichetta": etichetta if _valore_presente(etichetta) else None,
        }, "confidenza_punteggio/etichetta"

    for k in ("confidence", "score_confidenza"):
        v = record.get(k)
        if _valore_presente(v):
            return v, k

    # nested noti
    for percorso in _CONFIDENZA_NESTED:
        v = _estrai_annidato(record, percorso)
        if _valore_presente(v):
            return v, ".".join(percorso)
    for percorso in _CONFIDENZA_NESTED_PROFONDO:
        v = _estrai_annidato_profondo(record, percorso)
        if _valore_presente(v):
            return v, ".".join(percorso)

    return None, None


def candela_apertura_derivata(record: dict) -> tuple[Any, str | None]:
    """Restituisce (valore, fonte) o (None, None) se non derivabile con certezza."""
    if _valore_presente(record.get("candela_apertura")):
        return record.get("candela_apertura"), "top-level"

    for k in ("candela", "candle_open", "apertura_candela", "candela_entry"):
        v = record.get(k)
        if _valore_presente(v):
            return v, k

    for percorso in _CANDELA_NESTED:
        v = _estrai_annidato(record, percorso)
        if _valore_presente(v):
            return v, ".".join(percorso)

    return None, None


def normalizza_record(record: dict) -> tuple[dict, dict]:
    """Normalizza un record (copia superficiale). Ritorna (record_nuovo, info)."""
    if not isinstance(record, dict):
        return record, {"modificato": False, "motivo": "non_dict"}
    out = dict(record)
    info = {
        "modificato": False,
        "confidenza_prima_mancante": False,
        "confidenza_ora_popolata": False,
        "confidenza_fonte": None,
        "candela_prima_mancante": False,
        "candela_ora_popolata": False,
        "candela_fonte": None,
        "motivo_chiusura_prima_mancante": False,
        "motivo_chiusura_ora_popolato": False,
        "motivo_chiusura_fonte": None,
    }

    conf_val, conf_fonte = confidenza_derivata(out)
    conf_manca = not _valore_presente(out.get("confidenza"))
    info["confidenza_prima_mancante"] = conf_manca
    if conf_manca and conf_val is not None:
        out["confidenza"] = conf_val
        info["modificato"] = True
        info["confidenza_ora_popolata"] = True
        info["confidenza_fonte"] = conf_fonte
    elif not conf_manca:
        info["confidenza_ora_popolata"] = True
        info["confidenza_fonte"] = conf_fonte

    cand_val, cand_fonte = candela_apertura_derivata(out)
    cand_manca = not _valore_presente(out.get("candela_apertura"))
    info["candela_prima_mancante"] = cand_manca
    if cand_manca and cand_val is not None:
        out["candela_apertura"] = cand_val
        info["modificato"] = True
        info["candela_ora_popolata"] = True
        info["candela_fonte"] = cand_fonte
    elif not cand_manca:
        info["candela_ora_popolata"] = True
        info["candela_fonte"] = cand_fonte

    mot_val, mot_fonte = motivo_chiusura_derivato(out)
    mot_manca = not _valore_presente(out.get("motivo_chiusura_normalizzato"))
    info["motivo_chiusura_prima_mancante"] = mot_manca
    if mot_manca and mot_val is not None:
        out["motivo_chiusura_normalizzato"] = mot_val
        info["modificato"] = True
        info["motivo_chiusura_ora_popolato"] = True
        info["motivo_chiusura_fonte"] = mot_fonte
    elif not mot_manca:
        info["motivo_chiusura_ora_popolato"] = True
        info["motivo_chiusura_fonte"] = mot_fonte

    return out, info


def _stats_vuote() -> dict:
    return {
        "record_totali": 0,
        "confidenza_mancante_prima": 0,
        "confidenza_derivata": 0,
        "confidenza_non_derivabile": 0,
        "candela_mancante_prima": 0,
        "candela_derivata": 0,
        "candela_non_derivabile": 0,
        "motivo_chiusura_mancante_prima": 0,
        "motivo_chiusura_derivato": 0,
        "motivo_chiusura_non_derivabile": 0,
        "record_modificati": 0,
    }


def _aggiorna_stats(stats: dict, info: dict) -> None:
    stats["record_totali"] += 1
    if info.get("confidenza_prima_mancante"):
        stats["confidenza_mancante_prima"] += 1
        if info.get("confidenza_ora_popolata"):
            stats["confidenza_derivata"] += 1
        else:
            stats["confidenza_non_derivabile"] += 1
    if info.get("candela_prima_mancante"):
        stats["candela_mancante_prima"] += 1
        if info.get("candela_ora_popolata"):
            stats["candela_derivata"] += 1
        else:
            stats["candela_non_derivabile"] += 1
    if info.get("motivo_chiusura_prima_mancante"):
        stats["motivo_chiusura_mancante_prima"] += 1
        if info.get("motivo_chiusura_ora_popolato"):
            stats["motivo_chiusura_derivato"] += 1
        else:
            stats["motivo_chiusura_non_derivabile"] += 1
    if info.get("modificato"):
        stats["record_modificati"] += 1


def normalizza_lista(records: list) -> tuple[list, dict]:
    stats = _stats_vuote()
    out = []
    for r in records:
        nr, info = normalizza_record(r)
        if isinstance(info, dict) and "record_totali" not in info and "modificato" in info:
            _aggiorna_stats(stats, info)
        out.append(nr)
    return out, stats


def normalizza_struttura_file(dati: Any) -> tuple[Any, dict]:
    """Normalizza le strutture note (ML_POST_TRADE, REGISTRO, ESITI, eventi lista)."""
    # lista top-level (es. osserva_trade_eventi.json)
    if isinstance(dati, list):
        nuova, stats = normalizza_lista(dati)
        return nuova, {"root:list": stats}

    if not isinstance(dati, dict):
        return dati, {}

    report = {}
    out = dict(dati)

    # chiavi lista note
    for chiave in ("posizioni", "trade", "tentativi", "eventi", "events", "record", "segnali"):
        if isinstance(out.get(chiave), list):
            nuova, stats = normalizza_lista(out[chiave])
            out[chiave] = nuova
            report[chiave] = stats

    # REGISTRO_TRADE_LIVE: posizioni_per_asset.{asset} = [..]
    ppa = out.get("posizioni_per_asset")
    if isinstance(ppa, dict):
        ppa2 = {}
        for asset, lista in ppa.items():
            if isinstance(lista, list):
                nuova, stats = normalizza_lista(lista)
                ppa2[asset] = nuova
                report[f"posizioni_per_asset.{asset}"] = stats
            else:
                ppa2[asset] = lista
        out["posizioni_per_asset"] = ppa2

    # dict annidati generici una profondità (es. posizioni_per_simbolo)
    for chiave, val in list(out.items()):
        if chiave in report or not isinstance(val, dict):
            continue
        # evita di scendere in dict di config
        nested_report = {}
        changed = False
        val2 = dict(val)
        for k2, v2 in val.items():
            if isinstance(v2, list) and v2 and isinstance(v2[0], dict):
                nuova, stats = normalizza_lista(v2)
                val2[k2] = nuova
                nested_report[f"{chiave}.{k2}"] = stats
                changed = True
        if changed:
            out[chiave] = val2
            report.update(nested_report)

    return out, report


def normalizza_file(percorso: str, scrivi: bool = False, backup: bool = True) -> dict:
    with open(percorso, "r", encoding="utf-8") as fh:
        dati = json.load(fh)
    normalizzato, report = normalizza_struttura_file(dati)
    cambiato = json.dumps(dati, ensure_ascii=False, sort_keys=True) != json.dumps(
        normalizzato, ensure_ascii=False, sort_keys=True
    )
    risultato = {
        "percorso": percorso,
        "cambiato": cambiato,
        "scritto": False,
        "backup": None,
        "report": report,
    }
    if scrivi and cambiato:
        if backup:
            bak = percorso + ".bak"
            if not os.path.exists(bak):
                shutil.copy2(percorso, bak)
                risultato["backup"] = bak
            else:
                # backup già esiste: non sovrascrivere
                risultato["backup"] = bak + " (gia esistente, non sovrascritto)"
        with open(percorso, "w", encoding="utf-8") as fh:
            json.dump(normalizzato, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        risultato["scritto"] = True
    return risultato


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", action="append", required=True, help="Percorso JSON da normalizzare/misurare")
    ap.add_argument("--scrivi", action="store_true", help="Scrive il file normalizzato (default: dry-run)")
    ap.add_argument("--no-backup", action="store_true", help="Non creare .bak (sconsigliato)")
    args = ap.parse_args(argv)

    for percorso in args.file:
        res = normalizza_file(percorso, scrivi=args.scrivi, backup=not args.no_backup)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
