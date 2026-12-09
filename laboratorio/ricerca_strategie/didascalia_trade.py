# -*- coding: utf-8 -*-
"""Didascalia trade (MSG-0095/0115/0117) - generata SOLO da fatti registrati.

Regole:
- Ogni numero nella didascalia deve provenire da un dato registrato nel record
  (o da un calcolo MFE/MAE dichiarato con sorgente candele/finestra).
- Se un dato manca, la didascalia lo dichiara esplicitamente (mai inventato).
- Nessuna inferenza su chiusura anticipata/invalidazione senza campo esplicito.
"""
from __future__ import annotations

from typing import Any
import math
import re

ND = "dato non disponibile"


def _is_num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v))


def _n(v: Any):
    if _is_num(v):
        return float(v)
    if isinstance(v, str):
        s = v.strip().replace(",", ".")
        if re.fullmatch(r"-?\d+(?:\.\d+)?", s):
            try:
                return float(s)
            except Exception:
                return None
    return None


def _fmt_num(v: Any) -> str:
    n = _n(v)
    if n is None:
        return ND
    if abs(n - round(n)) < 1e-9:
        return str(int(round(n)))
    s = f"{n:.5f}".rstrip("0").rstrip(".")
    return s


def _txt(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return ""
    return str(v).strip()


def _pick(record: dict, *keys: str):
    for k in keys:
        if k in record:
            v = record.get(k)
            if v is not None and not (isinstance(v, str) and not v.strip()):
                return v
    return None


def _motivo_chiusura(record: dict) -> str:
    er = record.get("esito_reale") if isinstance(record.get("esito_reale"), dict) else {}
    for src in (record, er):
        v = src.get("motivo_chiusura") or src.get("motivo_broker") or src.get("reason")
        s = _txt(v)
        if s and s.lower() not in {"dato non disponibile", "n/a", "na", "none", "null"}:
            return s
    return ""


def _esito(record: dict) -> str:
    er = record.get("esito_reale") if isinstance(record.get("esito_reale"), dict) else {}
    for src in (record, er):
        v = src.get("esito") or src.get("risultato")
        s = _txt(v)
        if s:
            return s
    return ""


def _perche_aperta(record: dict) -> str:
    pa = record.get("perche_aperta")
    if isinstance(pa, dict):
        s = _txt(pa.get("motivazione") or pa.get("motivo") or pa.get("testo"))
        if s:
            return s
    elif isinstance(pa, str) and _txt(pa):
        return _txt(pa)
    return _txt(record.get("motivazione"))


def _analisi_post(record: dict) -> str:
    ap = record.get("analisi_post_apertura")
    if isinstance(ap, dict):
        return _txt(ap.get("sintesi") or ap.get("testo") or ap.get("motivo"))
    return _txt(ap)


def _mfe_mae(record: dict):
    mfe = mae = None
    mfe_src = mae_src = None
    for k in ("mfe_pip", "mfe_eur", "mfe_punti", "mfe"):
        if _n(record.get(k)) is not None:
            mfe, mfe_src = _n(record.get(k)), k
            break
    for k in ("mae_pip", "mae_eur", "mae_punti", "mae"):
        if _n(record.get(k)) is not None:
            mae, mae_src = _n(record.get(k)), k
            break
    # nested calc result
    calc = record.get("mfe_mae")
    if isinstance(calc, dict):
        if mfe is None and _n(calc.get("mfe")) is not None:
            mfe, mfe_src = _n(calc.get("mfe")), "mfe_mae.mfe"
        if mae is None and _n(calc.get("mae")) is not None:
            mae, mae_src = _n(calc.get("mae")), "mfe_mae.mae"
    return mfe, mfe_src, mae, mae_src


def _distanza_stop_pip(record: dict):
    for k in ("distanza_stop_pip", "stop_pip", "sl_pip", "distanza_sl_pip"):
        n = _n(record.get(k))
        if n is not None:
            return n, k
    return None, None


def _atr(record: dict):
    for k in ("atr", "atr_value", "atr_pip", "atr_m1"):
        n = _n(record.get(k))
        if n is not None:
            return n, k
    return None, None


def genera_didascalia_trade(record: dict) -> dict:
    """Genera didascalia da fatti registrati.

    Ritorna:
      testo: 2-3 frasi + riga Fatti/Mancanti
      didascalia: alias di testo (per CSV)
      didascalia_dati_mancanti: elenco mancanze
      fatti_usati: [{campo,valore}] numeri/fatti usati
    """
    r = record if isinstance(record, dict) else {}
    fatti = []
    mancanti = []

    asset = _txt(_pick(r, "asset", "symbol", "simbolo")) or ND
    direzione = _txt(_pick(r, "direzione", "direction", "side")) or ND
    entry = _pick(r, "entry", "prezzo_apertura", "ingresso", "open_price")
    sl = _pick(r, "sl", "stop_loss")
    tp = _pick(r, "tp", "take_profit")
    close = _pick(r, "prezzo_chiusura", "close_price", "exit")
    pnl = _pick(r, "pnl_eur", "pnl", "profit")
    rr = _pick(r, "rr_realizzato", "r_multiple", "r")
    durata = _pick(r, "durata_minuti")
    conf = _txt(_pick(r, "confidenza", "confidenza_etichetta"))
    esito = _esito(r) or ND
    motivo = _motivo_chiusura(r)
    stop_toccato = r.get("stop_toccato")
    target_toccato = r.get("target_toccato")
    perche = _perche_aperta(r)
    analisi = _analisi_post(r)

    for k, v in [("entry", entry), ("sl", sl), ("tp", tp), ("prezzo_chiusura", close), ("pnl_eur", pnl), ("rr_realizzato", rr), ("durata_minuti", durata)]:
        if _n(v) is not None:
            fatti.append({"campo": k, "valore": _n(v)})

    frasi = []
    # 1) cosa si è visto all'apertura
    if perche:
        frasi.append(f"Apertura {asset} {direzione}: motivazione registrata = {perche}.")
    else:
        frasi.append(f"Apertura {asset} {direzione}: motivazione registrata non disponibile.")
        mancanti.append("motivazione/perche_aperta")

    # 2) perché si è validato / livelli noti
    livelli = []
    if _n(entry) is not None:
        livelli.append(f"entry {_fmt_num(entry)}")
    else:
        mancanti.append("entry")
    if _n(sl) is not None:
        livelli.append(f"SL {_fmt_num(sl)}")
    else:
        mancanti.append("sl")
    if _n(tp) is not None:
        livelli.append(f"TP {_fmt_num(tp)}")
    else:
        mancanti.append("tp")
    validazione = "Validazione: " + (", ".join(livelli) if livelli else "livelli non disponibili")
    if conf:
        validazione += f", confidenza registrata {conf}"
    validazione += "."
    frasi.append(validazione)

    # 3) come è finita e perché
    fine = [f"Esito {esito}"]
    if motivo:
        fine.append(f"motivo chiusura registrato: {motivo}")
    else:
        fine.append("motivo di chiusura non registrato")
        mancanti.append("motivo_chiusura")
    if stop_toccato is True:
        fine.append("stop toccato sì")
    elif stop_toccato is False:
        fine.append("stop toccato no")
    if target_toccato is True:
        fine.append("target toccato sì")
    elif target_toccato is False:
        fine.append("target toccato no")
    if _n(close) is not None:
        fine.append(f"prezzo chiusura {_fmt_num(close)}")
    if _n(pnl) is not None:
        fine.append(f"P&L EUR {_fmt_num(pnl)}")
    if _n(rr) is not None:
        fine.append(f"R realizzato {_fmt_num(rr)}")
    if _n(durata) is not None:
        fine.append(f"durata {_fmt_num(durata)} minuti")
    frasi.append("Chiusura: " + "; ".join(fine) + ".")

    # MFE/MAE / ATR / distanza stop - dichiarati esplicitamente
    mfe, mfe_src, mae, mae_src = _mfe_mae(r)
    dist_pip, dist_k = _distanza_stop_pip(r)
    atr, atr_k = _atr(r)
    extra = []
    if dist_pip is not None:
        fatti.append({"campo": dist_k, "valore": dist_pip})
        extra.append(f"distanza stop {_fmt_num(dist_pip)} pip")
    else:
        extra.append("distanza stop in pip non disponibile (nessun campo distanza_stop_pip registrato)")
        mancanti.append("distanza_stop_pip")
    if atr is not None:
        fatti.append({"campo": atr_k, "valore": atr})
        extra.append(f"ATR {_fmt_num(atr)}")
    else:
        extra.append("ATR non disponibile (campo ATR assente)")
        mancanti.append("atr")

    if mfe is not None or mae is not None:
        if mfe is not None:
            fatti.append({"campo": mfe_src, "valore": mfe})
        if mae is not None:
            fatti.append({"campo": mae_src, "valore": mae})
        extra.append(f"MFE {_fmt_num(mfe) if mfe is not None else 'dato non disponibile'}")
        extra.append(f"MAE {_fmt_num(mae) if mae is not None else 'dato non disponibile'}")
        # provenance if from calculator
        calc = r.get("mfe_mae")
        if isinstance(calc, dict):
            src = _txt(calc.get("sorgente"))
            n_c = calc.get("candele_n")
            if src:
                extra.append(f"sorgente MFE/MAE: {src}" + (f", candele {n_c}" if n_c is not None else ""))
    else:
        calc = r.get("mfe_mae")
        if isinstance(calc, dict) and calc.get("stato") == "non_calcolabile":
            motivo_nc = _txt(calc.get("motivo")) or "candele M1 mancanti"
            extra.append(f"MFE/MAE non calcolabili: {motivo_nc}")
        else:
            extra.append("MFE/MAE non disponibili: nessun percorso M1 salvato per questo ticket (campi MFE/MAE assenti)")
        mancanti.append("mfe")
        mancanti.append("mae")
    frasi.append("Misure: " + "; ".join(extra) + ".")

    if analisi:
        frasi.append(f"Analisi post-apertura registrata: {analisi}.")

    # Riga fissa verificabile
    nomi_fatti = []
    for f in fatti:
        nomi_fatti.append(f["campo"])
    # also include explicit textual facts
    if perche:
        nomi_fatti.append("motivazione/perche_aperta")
    if motivo:
        nomi_fatti.append("motivo_chiusura")
    if analisi:
        nomi_fatti.append("analisi_post_apertura")
    if stop_toccato is True or stop_toccato is False:
        nomi_fatti.append("stop_toccato")
    if target_toccato is True or target_toccato is False:
        nomi_fatti.append("target_toccato")
    nomi_fatti = list(dict.fromkeys(nomi_fatti))
    mancanti = list(dict.fromkeys(mancanti))
    riga_fatti = "Fatti: " + (", ".join(nomi_fatti) if nomi_fatti else "nessuno") + ". Mancanti: " + (", ".join(mancanti) if mancanti else "nessuno") + "."
    frasi.append(riga_fatti)

    testo = " ".join(frasi)
    return {
        "testo": testo,
        "didascalia": testo,
        "didascalia_dati_mancanti": "; ".join(mancanti),
        "fatti_usati": fatti,
        "dati_mancanti": mancanti,
        "esito": esito,
        "motivo_chiusura": motivo,
    }


def numeri_nel_testo(testo: str) -> list[str]:
    # numeri/token numerici (incl. decimali e negativi). Esclude date ISO semplici spezzandole dopo.
    return re.findall(r"(?<![A-Za-z_])[-+]?\d+(?:[.,]\d+)?", testo or "")
