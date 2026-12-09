# -*- coding: utf-8 -*-
"""Calcolo MFE/MAE da candele M1 (MSG-0117/0119/0121/0123).

CALCOLARE da sorgente dichiarata != INFERIRE.
- MFE/MAE calcolato da candele M1 con sorgente e numero candele dichiarati = dato misurato.
- Se la finestra non ha candele / non copre il trade: stato non_calcolabile + motivo esplicito.
  Mai zero finto.

Nota tempo: la sorgente feed va misurata (utc_offset_seconds_applied). Questo modulo
lavora su candele gia' normalizzate passate dal chiamante; il chiamante deve dichiarare
la sorgente e l'offset misurato.

Autocalibrazione finestra (MSG-0119): /registratore/csv puo' avere scarto fra finestra
richiesta e candele restituite (etichette UTC corrette, selezione finestra spostata).
Non compensare mai con +3600 fisso: misurare lo scarto, ritentare, verificare.

Criterio di ammissione (MSG-0121): NON l'allineamento, ma la COPERTURA.
Le candele ammesse devono contenere tutta la vita del trade:
- prima candela con tempo <= timeOpen
- ultima candela con tempo+60 >= timeClose (copre la chiusura)
Se copertura manca => non_calcolabile col motivo. Lo scarto resta diagnostica.
La finestra richiesta viene arrotondata al minuto precedente/successivo per separare
fuso da arrotondamento al minuto. Nessuna tolleranza "perdonata" sull'allineamento.

MFE/MAE (MSG-0121): calcolati SOLO sulle candele dentro la vita del trade
(intersezione con [timeOpen, timeClose]). Si dichiara candele_n dopo filtro.
BUY:  MFE = max(max_high-entry, 0), MAE = max(entry-min_low, 0)
SELL: MFE = max(entry-min_low, 0),  MAE = max(max_high-entry, 0)
Valori >= 0 (mai negativi). Anche in R se stop iniziale disponibile.
"""
from __future__ import annotations

from typing import Any, Callable
import math
import csv
import io
from datetime import datetime, timezone


def _n(v: Any):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)) and math.isfinite(float(v)):
        return float(v)
    if isinstance(v, str):
        s = v.strip().replace(',', '.')
        if s:
            try:
                n = float(s)
                if math.isfinite(n):
                    return n
            except Exception:
                return None
    return None


def _ts(v: Any):
    n = _n(v)
    if n is None:
        # prova ISO
        if isinstance(v, str) and v.strip():
            s = v.strip()
            try:
                if s.endswith('Z'):
                    s = s[:-1] + '+00:00'
                dt = datetime.fromisoformat(s)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return int(dt.timestamp())
            except Exception:
                return None
        return None
    # ms epoch
    if n > 10_000_000_000:
        n = n / 1000.0
    return int(n)


def _floor_minute(ts_sec: int) -> int:
    return (int(ts_sec) // 60) * 60


def _ceil_minute(ts_sec: int) -> int:
    t = int(ts_sec)
    return ((t + 59) // 60) * 60


def parse_candele_csv(testo_csv: str) -> list[dict]:
    """Parse CSV /registratore/csv (date,open,high,low,close,volume)."""
    rows = []
    if not testo_csv or not testo_csv.strip():
        return rows
    f = io.StringIO(testo_csv)
    reader = csv.DictReader(f)
    for r in reader:
        if not isinstance(r, dict):
            continue
        t = _ts(r.get('date') or r.get('time') or r.get('datetime'))
        o = _n(r.get('open'))
        h = _n(r.get('high'))
        l = _n(r.get('low'))
        c = _n(r.get('close'))
        vol = _n(r.get('volume'))
        if t is None or h is None or l is None:
            continue
        rows.append({
            'time': t,
            'open': o,
            'high': h,
            'low': l,
            'close': c,
            'volume': vol,
            'date': r.get('date'),
        })
    return rows


def _candela_copre(candela_time: int, t_open: int, t_close: int) -> bool:
    # candela M1 copre [ct, ct+60) - sovrapposizione STRETTA con vita trade (open..close).
    # MSG-0126: t <= timeClose e' SBAGLIATO quando la chiusura cade esatta sul minuto:
    # la candela che INIZIA alla chiusura e' dopo la chiusura (t < timeClose).
    # Caso limite open==close (durata 0): la candela che contiene l'istante e' evidenza valida.
    ct = int(candela_time)
    to = int(t_open); tc = int(t_close)
    if tc == to:
        return ct <= to < (ct + 60)
    return ct < tc and (ct + 60) > to


def massimo_teorico_candele_vita_trade(t_open: int, t_close: int) -> int:
    # numero di minuti-candela M1 t con sovrapposizione stretta: t < timeClose and t+60 > timeOpen
    # Caso limite open==close (durata 0): 1 candela (quella che contiene l'istante).
    if t_open is None or t_close is None:
        return 0
    to = int(t_open); tc = int(t_close)
    if tc < to:
        return 0
    if tc == to:
        return 1
    ct0 = (to // 60) * 60
    n = 0
    ct = ct0 - 60
    while ct <= tc + 60:
        if ct < tc and (ct + 60) > to:
            n += 1
        ct += 60
    return n


def _filtra_candele_vita_trade(candele: list[dict], t_open: int, t_close: int) -> list[dict]:
    finestra = []
    viste = set()
    for c in candele or []:
        ct = _ts(c.get('time') or c.get('t') or c.get('timestamp'))
        if ct is None:
            continue
        if _candela_copre(ct, t_open, t_close):
            if _n(c.get('high')) is not None and _n(c.get('low')) is not None:
                if ct in viste:
                    continue  # dedupe: stessa etichetta minuto duplicata nella sorgente
                viste.add(ct)
                cc = dict(c)
                cc['time'] = ct
                finestra.append(cc)
    finestra.sort(key=lambda x: x['time'])
    return finestra


def _copre_vita_trade(candele_filtrate: list[dict], t_open: int, t_close: int) -> tuple[bool, str]:
    if not candele_filtrate:
        return False, 'nessuna candela nella vita del trade'
    prima = int(candele_filtrate[0]['time'])
    ultima = int(candele_filtrate[-1]['time'])
    if prima > int(t_open):
        return False, f'copertura insufficiente: prima candela {prima} > apertura {int(t_open)}'
    # ultima candela deve coprire la chiusura (candela copre fino a ultima+60)
    if (ultima + 60) < int(t_close):
        return False, f'copertura insufficiente: ultima candela {ultima} (copre fino a {ultima+60}) < chiusura {int(t_close)}'
    # criterio esplicito CC: esista copertura su entrambi gli estremi
    if not (prima <= int(t_open) and (ultima + 60) >= int(t_close)):
        return False, f'copertura insufficiente: prima={prima} open={int(t_open)} ultima={ultima} close={int(t_close)}'
    return True, ''


def autocalibra_finestra_candele(
    fetch_csv: Callable[[int, int], str],
    da_ms: int,
    a_ms: int,
    *,
    sorgente: str,
) -> dict:
    """Autocalibra la finestra candele (MSG-0119/0121).

    fetch_csv(da_ms, a_ms) -> testo CSV.
    Ritorna dict con: stato_fetch, candele, scarto_sec, tentativi, motivo.
    L'ammissione finale e' sulla COPERTURA del trade (fa il chiamante).
    """
    esito = {
        'stato_fetch': 'errore',
        'candele': [],
        'scarto_sec_misurato': None,
        'scarto_correzione_sec': None,
        'scarto_sec_dopo_retry': None,
        'tentativi': 0,
        'motivo': '',
        'da_ms_richiesto': da_ms,
        'a_ms_richiesto': a_ms,
        'da_ms_effettivo': da_ms,
        'a_ms_effettivo': a_ms,
        'sorgente': sorgente,
    }

    def _fetch(da, a):
        testo = fetch_csv(int(da), int(a))
        return parse_candele_csv(testo)

    # tentativo 1
    esito['tentativi'] = 1
    c1 = _fetch(da_ms, a_ms)
    if not c1:
        esito['motivo'] = f'nessuna candela restituita dalla sorgente (da_ms={da_ms} a_ms={a_ms})'
        esito['candele'] = []
        return esito

    prima = c1[0].get('time')
    richiesta_sec = int(da_ms // 1000)
    scarto = int(prima) - int(richiesta_sec)  # diagnostica
    esito['scarto_sec_misurato'] = scarto

    # allineato perfettamente: usa c1 (nessuna tolleranza; scarto = diagnostica)
    if scarto == 0:
        esito['stato_fetch'] = 'ok'
        esito['stato'] = 'ok'
        esito['candele'] = c1
        esito['scarto_correzione_sec'] = 0
        esito['motivo'] = ''
        return esito

    # tentativo 2: correggi spostando la richiesta dello scarto misurato
    # scarto = prima_candela - richiesta_sec; se negativo (candela prima della richiesta)
    # bisogna chiedere PIU' avanti: da2 = da_ms - scarto*1000
    da2 = da_ms - scarto * 1000
    a2 = a_ms - scarto * 1000
    esito['tentativi'] = 2
    esito['da_ms_effettivo'] = da2
    esito['a_ms_effettivo'] = a2
    esito['scarto_correzione_sec'] = scarto
    c2 = _fetch(da2, a2)
    if not c2:
        esito['motivo'] = (
            f'finestra non allineata dopo retry: scarto misurato {scarto} secondi; '
            f'retry da_ms={da2} a_ms={a2} senza candele'
        )
        esito['candele'] = []
        return esito

    prima2 = c2[0].get('time')
    scarto2 = int(prima2) - int(richiesta_sec)
    esito['scarto_sec_dopo_retry'] = scarto2
    # candidato il retry; copertura decide a valle (NON l'allineamento)
    esito['stato_fetch'] = 'ok'
    esito['candele'] = c2
    esito['motivo'] = ''
    return esito


def calcola_mfe_mae_m1(
    trade: dict,
    candele: list[dict],
    *,
    sorgente: str,
    utc_offset_seconds_applied: Any = None,
    utc_offset_note: str = "dichiarato da /history, non verificato per /registratore/csv",
) -> dict:
    """Calcola MFE/MAE nella vita del trade [timeOpen, timeClose] usando candele M1."""
    side = str(trade.get("side") or trade.get("direzione") or trade.get("direction") or "").upper()
    is_buy = side in {"BUY", "LONG"}
    is_sell = side in {"SELL", "SHORT"}
    t_open = _ts(trade.get("timeOpen") or trade.get("orario_apertura_utc_ts") or trade.get("open_time"))
    t_close = _ts(trade.get("timeClose") or trade.get("orario_chiusura_utc_ts") or trade.get("close_time"))
    entry = _n(trade.get("entry") or trade.get("prezzo_apertura") or trade.get("openPrice") or trade.get("priceOpen"))
    sl = _n(trade.get("sl") or trade.get("stop_loss") or trade.get("stopLoss") or trade.get("stop"))

    base = {
        "stato": "non_calcolabile",
        "sorgente": sorgente,
        "utc_offset_seconds_applied": utc_offset_seconds_applied,
        "utc_offset_note": utc_offset_note,
        "candele_n": 0,
        "candele_n_filtrate_vita_trade": 0,
        "candele_n_totali_sorgente": len(candele or []),
        "timeOpen": t_open,
        "timeClose": t_close,
        "side": side,
        "mfe": None,
        "mae": None,
        "mfe_r": None,
        "mae_r": None,
    }

    if not (is_buy or is_sell):
        base["motivo"] = "direzione non disponibile o non riconosciuta"
        return base
    if t_open is None or t_close is None:
        base["motivo"] = "finestra non disponibile: timeOpen/timeClose mancanti"
        return base
    if t_close < t_open:
        base["motivo"] = "finestra non valida: timeClose precedente a timeOpen"
        return base
    if t_close == t_open:
        base["motivo"] = "durata zero: nessun intervallo da misurare (open==close stesso secondo)"
        return base

    candele_vita = _filtra_candele_vita_trade(candele or [], t_open, t_close)
    base["candele_n_filtrate_vita_trade"] = len(candele_vita)
    base["candele_n"] = len(candele_vita)  # dichiarato DOPO filtro (MSG-0121)
    max_teorico = massimo_teorico_candele_vita_trade(t_open, t_close)
    base["candele_n_massimo_teorico"] = max_teorico

    if not candele_vita:
        base["motivo"] = f"candele M1 mancanti nella vita del trade {t_open}-{t_close} (sorgente: {sorgente})"
        return base

    copre, motivo_copertura = _copre_vita_trade(candele_vita, t_open, t_close)
    if not copre:
        base["motivo"] = f"copertura M1 insufficiente: {motivo_copertura}"
        return base

    # MSG-0128 invariante: nessuna etichetta duplicata e nessuna candela oltre il massimo teorico
    times_vita = [int(c["time"]) for c in candele_vita]
    if len(times_vita) != len(set(times_vita)):
        base["motivo"] = f"duplicati timestamp candele nella vita trade ({len(times_vita)-len(set(times_vita))} duplicati)"
        return base
    if len(candele_vita) > max_teorico:
        base["motivo"] = f"candele filtrate {len(candele_vita)} > massimo teorico {max_teorico}"
        return base

    highs = [_n(c.get("high")) for c in candele_vita]
    lows = [_n(c.get("low")) for c in candele_vita]
    max_high = max(highs)
    min_low = min(lows)

    if is_buy:
        mfe = max((max_high - entry), 0.0) if entry is not None else None
        mae = max((entry - min_low), 0.0) if entry is not None else None
    else:
        mfe = max((entry - min_low), 0.0) if entry is not None else None
        mae = max((max_high - entry), 0.0) if entry is not None else None

    rischio = None
    if entry is not None and sl is not None:
        dist = abs(entry - sl)
        if dist > 0:
            rischio = dist
    mfe_r = (mfe / rischio) if (mfe is not None and rischio is not None) else None
    mae_r = (mae / rischio) if (mae is not None and rischio is not None) else None

    durata_sec = int(t_close) - int(t_open)
    # MSG-0126: M1 = limite superiore quando granularita insufficiente.
    granularita_m1_insufficiente = bool(durata_sec < 120 or len(candele_vita) <= 2)
    nota_granularita = (
        "MFE/MAE da M1: limite superiore (parte della candela puo essere fuori vita trade); con tick si misurerebbe"
        if granularita_m1_insufficiente else ""
    )

    return {
        "stato": "calcolato",
        "sorgente": sorgente,
        "utc_offset_seconds_applied": utc_offset_seconds_applied,
        "utc_offset_note": utc_offset_note,
        "candele_n": len(candele_vita),
        "candele_n_filtrate_vita_trade": len(candele_vita),
        "candele_n_totali_sorgente": len(candele or []),
        "timeOpen": t_open,
        "timeClose": t_close,
        "durata_sec": durata_sec,
        "granularita_m1_insufficiente": granularita_m1_insufficiente,
        "nota_granularita": nota_granularita,
        "side": side,
        "entry": entry,
        "sl": sl,
        "rischio_prezzo": rischio,
        "max_high_vita_trade": max_high,
        "min_low_vita_trade": min_low,
        "mfe": mfe,
        "mae": mae,
        "mfe_r": mfe_r,
        "mae_r": mae_r,
        "unita": "prezzo" if entry is not None else "prezzo_senza_entry",
        "motivo": "",
        "candele_n_massimo_teorico": max_teorico,
    }


def calcola_mfe_mae_autocalibrato(
    trade: dict,
    fetch_csv: Callable[[int, int], str],
    *,
    sorgente: str,
    utc_offset_seconds_applied: Any = None,
    utc_offset_note: str = "dichiarato da /history, non verificato per /registratore/csv",
    pad_sec: int = 120,
) -> dict:
    """Scarica candele via fetch_csv(da_ms,a_ms), autocalibra, poi calcola MFE/MAE."""
    t_open = _ts(trade.get("timeOpen") or trade.get("open_time"))
    t_close = _ts(trade.get("timeClose") or trade.get("close_time"))
    if t_open is None or t_close is None:
        return {
            "stato": "non_calcolabile",
            "sorgente": sorgente,
            "utc_offset_seconds_applied": utc_offset_seconds_applied,
            "utc_offset_note": utc_offset_note,
            "motivo": "finestra non disponibile: timeOpen/timeClose mancanti",
            "candele_n": 0,
            "candele_n_filtrate_vita_trade": 0,
            "mfe": None,
            "mae": None,
            "mfe_r": None,
            "mae_r": None,
        }
    # MSG-0121: arrotonda a minuto precedente/successivo per separare fuso da arrotondamento
    da_sec = _floor_minute(t_open - pad_sec)
    a_sec = _ceil_minute(t_close + pad_sec)
    da_ms = da_sec * 1000
    a_ms = a_sec * 1000
    calib = autocalibra_finestra_candele(fetch_csv, da_ms, a_ms, sorgente=sorgente)
    base_meta = {
        "sorgente": sorgente,
        "utc_offset_seconds_applied": utc_offset_seconds_applied,
        "utc_offset_note": utc_offset_note,
        "calibrazione": {
            "scarto_sec_misurato": calib.get("scarto_sec_misurato"),
            "scarto_correzione_sec": calib.get("scarto_correzione_sec"),
            "scarto_sec_dopo_retry": calib.get("scarto_sec_dopo_retry"),
            "tentativi": calib.get("tentativi"),
            "da_ms_richiesto": calib.get("da_ms_richiesto"),
            "a_ms_richiesto": calib.get("a_ms_richiesto"),
            "da_ms_effettivo": calib.get("da_ms_effettivo"),
            "a_ms_effettivo": calib.get("a_ms_effettivo"),
            "finestra_arrotondata_minuto": True,
            "richiesta_inizio_sec": da_sec,
            "richiesta_fine_sec": a_sec,
        },
    }
    if calib.get("stato_fetch") != "ok":
        return {
            "stato": "non_calcolabile",
            **base_meta,
            "motivo": calib.get("motivo") or "finestra non disponibile",
            "candele_n": 0,
            "candele_n_filtrate_vita_trade": 0,
            "timeOpen": t_open,
            "timeClose": t_close,
            "mfe": None,
            "mae": None,
            "mfe_r": None,
            "mae_r": None,
        }
    out = calcola_mfe_mae_m1(
        trade,
        calib.get("candele") or [],
        sorgente=sorgente,
        utc_offset_seconds_applied=utc_offset_seconds_applied,
        utc_offset_note=utc_offset_note,
    )
    out["calibrazione"] = base_meta["calibrazione"]
    if out.get("stato") != "calcolato":
        sc = calib.get("scarto_sec_misurato")
        sc2 = calib.get("scarto_sec_dopo_retry")
        diag = f"scarto_sec_misurato={sc}"
        if sc2 is not None:
            diag += f" scarto_sec_dopo_retry={sc2}"
        out["motivo"] = (out.get("motivo") or "") + f" | diagnostica: {diag}"
    return out
