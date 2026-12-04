"""Tracciamento interno della volumetria live (punto 12 scaletta).

Calcola VAL/VAH/POC, volume per livello, zero print e zone a basso volume
da candele OHLCV. Nessun disegno a grafico: produce solo dati in
``risultati/VOLUMETRIA_LIVE.json``.

LIMITAZIONI DICHIARATE (nessun dato inventato):
- Il volume usato e' ``tick_volume`` del feed/MT5 (conteggio tick), non volume
  reale di borsa. Su Forex/CFD il volume reale non e' disponibile dal feed.
- Il footprint bid x ask per livello NON e' disponibile: il feed espone solo
  il tick_volume aggregato per candela, non i tick bid/ask per prezzo.
- La distribuzione del tick_volume dentro la candela e' una APPROSSIMAZIONE
  dichiarata: il volume della candela viene distribuito in modo uniforme sui
  livelli di prezzo toccati nel range [low, high]. Non e' una misura intra-bar.
- Gli zero print sono i livelli, nel range del profilo, non toccati da nessuna
  candela secondo questa griglia: con la distribuzione uniforme nel range non
  rappresentano veri "buchi di tick" intra-bar, ma assenza di copertura da parte
  delle candele della finestra.

Nessuna rete, nessun POST, nessun ordine. Scrittura atomica del JSON.
"""
from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

SCHEMA = "volumetria-live-1"
VALORE_AREA_PCT_DEFAULT = 0.70
SOGLIA_LVN_PCT_POC_DEFAULT = 0.25  # livello con volume <= 25% del POC = basso volume
EPS = 1e-9


def _iso_utc(adesso: float | None = None) -> str:
    ts = datetime.now(timezone.utc) if adesso is None else datetime.fromtimestamp(adesso, tz=timezone.utc)
    return ts.strftime("%Y-%m-%dT%H:%M:%SZ")


def _numero(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    return v


def _livello(prezzo: float, passo: float) -> float:
    # Griglia stabile: arrotonda al multiplo piu' vicino del passo.
    # Il passo e' dichiarato nel report; l'arrotondamento evita chiavi float instabili.
    q = round(prezzo / passo)
    return round(q * passo, 10)


def _livelli_candela(low: float, high: float, passo: float) -> list[float]:
    if passo <= 0:
        raise ValueError("passo_prezzo deve essere > 0")
    lo = _livello(low, passo)
    hi = _livello(high, passo)
    if hi < lo:
        lo, hi = hi, lo
    n = int(round((hi - lo) / passo))
    return [round(lo + i * passo, 10) for i in range(n + 1)]


def profilo_volume(
    candele: Iterable[dict[str, Any]] | None,
    passo_prezzo: float,
    valore_area_pct: float = VALORE_AREA_PCT_DEFAULT,
    soglia_lvn_pct_poc: float = SOGLIA_LVN_PCT_POC_DEFAULT,
) -> dict[str, Any]:
    """Calcola il profilo di volume per una finestra di candele.

    Ritorna un dizionario con POC/VAL/VAH, volume per livello, zero print e
    zone a basso volume. Non inventa dati: se il volume manca e' dichiarato.
    """
    if passo_prezzo <= 0:
        raise ValueError("passo_prezzo deve essere > 0")
    if not (0 < valore_area_pct <= 1):
        raise ValueError("valore_area_pct deve essere in (0, 1]")

    candele = list(candele or [])
    avvertenze: list[str] = []
    volumi: dict[float, float] = {}
    volume_totale = 0.0
    candele_usate = 0
    candele_senza_volume = 0

    for c in candele:
        o = _numero(c.get("o", c.get("open")))
        h = _numero(c.get("h", c.get("high")))
        l = _numero(c.get("l", c.get("low")))
        cl = _numero(c.get("c", c.get("close")))
        v = _numero(c.get("v", c.get("volume", c.get("tick_volume"))))
        t = c.get("t", c.get("time"))
        if None in (o, h, l, cl):
            avvertenze.append(f"candela scartata: OHLC mancante/invalido (t={t!r})")
            continue
        if h < l:
            avvertenze.append(f"candela scartata: high < low (t={t!r})")
            continue
        livelli = _livelli_candela(l, h, passo_prezzo)
        if not livelli:
            continue
        candele_usate += 1
        if v is None or v <= 0:
            candele_senza_volume += 1
            continue
        quota = float(v) / len(livelli)
        for p in livelli:
            volumi[p] = volumi.get(p, 0.0) + quota
        volume_totale += float(v)

    volume_disponibile = volume_totale > 0
    if not volume_disponibile:
        avvertenze.append(
            "volume assente o nullo: POC/VAL/VAH non calcolabili senza inventare dati"
        )
    if candele_senza_volume:
        avvertenze.append(
            f"{candele_senza_volume} candele senza tick_volume: escluse dal profilo"
        )

    livelli_ordinati = sorted(volumi.keys())
    volume_per_livello = [
        {"prezzo": p, "volume": round(volumi[p], 10)} for p in livelli_ordinati
    ]

    poc = None
    val = None
    vah = None
    if volume_disponibile and livelli_ordinati:
        poc = max(livelli_ordinati, key=lambda p: (volumi[p], -p))
        val, vah = _value_area(livelli_ordinati, volumi, volume_totale, valore_area_pct)

    zero_print = _zero_print(livelli_ordinati, volumi)
    zone_basso_volume = _zone_basso_volume(livelli_ordinati, volumi, poc, soglia_lvn_pct_poc)

    return {
        "ok": True,
        "passo_prezzo": passo_prezzo,
        "valore_area_pct": valore_area_pct,
        "soglia_lvn_pct_poc": soglia_lvn_pct_poc,
        "tipo_volume": "tick_volume",
        "volume_disponibile": volume_disponibile,
        "footprint_bid_ask_disponibile": False,
        "footprint_nota": (
            "Footprint bid/ask per livello non disponibile: il feed espone solo "
            "tick_volume aggregato per candela. Disponibile solo il volume per livello "
            "calcolato con distribuzione uniforme nel range [low,high] (approssimazione)."
        ),
        "distribuzione_intra_bar": "uniforme_range_low_high_approssimazione",
        "candele_totali": len(candele),
        "candele_usate": candele_usate,
        "candele_senza_volume": candele_senza_volume,
        "volume_totale": round(volume_totale, 10),
        "poc": poc,
        "val": val,
        "vah": vah,
        "volume_per_livello": volume_per_livello,
        "zero_print": zero_print,
        "zone_basso_volume": zone_basso_volume,
        "avvertenze": avvertenze,
    }


def _value_area(
    livelli: list[float], volumi: dict[float, float], volume_totale: float, pct: float
) -> tuple[float, float]:
    if not livelli or volume_totale <= 0:
        return (None, None)  # type: ignore[return-value]
    idx_poc = max(range(len(livelli)), key=lambda i: (volumi[livelli[i]], -livelli[i]))
    lo = idx_poc
    hi = idx_poc
    coperto = volumi[livelli[idx_poc]]
    target = volume_totale * pct
    while coperto < target - EPS and (lo > 0 or hi < len(livelli) - 1):
        vol_su = volumi[livelli[hi + 1]] if hi < len(livelli) - 1 else -1.0
        vol_giu = volumi[livelli[lo - 1]] if lo > 0 else -1.0
        if vol_su > vol_giu:
            hi += 1
            coperto += volumi[livelli[hi]]
        elif vol_giu > vol_su:
            lo -= 1
            coperto += volumi[livelli[lo]]
        else:
            # Parita': includi entrambi se disponibili (espansione simmetrica dichiarata).
            if hi < len(livelli) - 1:
                hi += 1
                coperto += volumi[livelli[hi]]
            if coperto < target - EPS and lo > 0:
                lo -= 1
                coperto += volumi[livelli[lo]]
            if vol_su < 0 and vol_giu < 0:
                break
    return livelli[lo], livelli[hi]


def _zero_print(livelli: list[float], volumi: dict[float, float]) -> list[float]:
    if not livelli:
        return []
    minimo = livelli[0]
    massimo = livelli[-1]
    passo = _passo_dominante(livelli)
    if passo <= 0:
        return []
    out: list[float] = []
    p = minimo
    # Cammina sulla griglia osservata; include solo livelli nel range coperto.
    n = int(round((massimo - minimo) / passo))
    presenti = set(livelli)
    for i in range(n + 1):
        p = round(minimo + i * passo, 10)
        if p not in presenti or volumi.get(p, 0.0) <= EPS:
            # un livello "presente" ma a 0 non dovrebbe accadere; lo trattiamo come zero.
            if p not in presenti:
                out.append(p)
    return out


def _passo_dominante(livelli: list[float]) -> float:
    if len(livelli) < 2:
        return 0.0
    diff = [round(b - a, 10) for a, b in zip(livelli, livelli[1:]) if b - a > EPS]
    if not diff:
        return 0.0
    # passo minimo positivo osservato
    return min(diff)


def _zone_basso_volume(
    livelli: list[float], volumi: dict[float, float], poc: float | None, soglia_pct_poc: float
) -> list[dict[str, Any]]:
    if not livelli:
        return []
    if poc is None or volumi.get(poc, 0.0) <= EPS:
        # Senza POC non si puo' definire "basso rispetto al POC": dichiara livelli a zero.
        soglia = 0.0
    else:
        soglia = volumi[poc] * soglia_pct_poc
    zone: list[dict[str, Any]] = []
    corrente: list[float] = []
    for p in livelli:
        v = volumi.get(p, 0.0)
        if v <= soglia + EPS:
            corrente.append(p)
        else:
            if corrente:
                zone.append(_zona_da_livelli(corrente, volumi, soglia))
                corrente = []
    if corrente:
        zone.append(_zona_da_livelli(corrente, volumi, soglia))
    # Aggiungi anche i buchi interni al range come zone a volume zero esplicite.
    zp = _zero_print(livelli, volumi)
    presenti_zone = {p for z in zone for p in z.get("livelli", [])}
    for p in zp:
        if p not in presenti_zone:
            zone.append({
                "da": p,
                "a": p,
                "livelli": [p],
                "volume_medio": 0.0,
                "tipo": "zero_print",
            })
    zone.sort(key=lambda z: (z["da"], z["a"]))
    return zone


def _zona_da_livelli(livelli: list[float], volumi: dict[float, float], soglia: float) -> dict[str, Any]:
    vols = [volumi.get(p, 0.0) for p in livelli]
    media = sum(vols) / len(vols) if vols else 0.0
    tipo = "zero_print" if max(vols) <= EPS else "basso_volume"
    return {
        "da": livelli[0],
        "a": livelli[-1],
        "livelli": list(livelli),
        "volume_medio": round(media, 10),
        "volume_max": round(max(vols), 10) if vols else 0.0,
        "soglia": round(soglia, 10),
        "tipo": tipo,
    }


def genera_report_volumetria(
    dati_per_asset_tf: dict[str, dict[str, list[dict[str, Any]]]],
    percorso_out: str | Path,
    passo_per_asset: dict[str, float] | None = None,
    passo_default: float = 0.1,
    valore_area_pct: float = VALORE_AREA_PCT_DEFAULT,
    soglia_lvn_pct_poc: float = SOGLIA_LVN_PCT_POC_DEFAULT,
    generato_utc: str | None = None,
) -> dict[str, Any]:
    """Genera VOLUMETRIA_LIVE.json da dati gia' caricati (nessuna rete).

    ``dati_per_asset_tf``: {asset: {tf: [candele...]}}
    ``passo_per_asset``: passo prezzo per asset (griglia del profilo).
    """
    passo_per_asset = passo_per_asset or {}
    report: dict[str, Any] = {
        "schema": SCHEMA,
        "generato_utc": generato_utc or _iso_utc(),
        "avvertenze_globali": [
            "Volume = tick_volume (conteggio tick), non volume reale: su Forex/CFD il volume reale non e' disponibile dal feed.",
            "Footprint bid/ask per livello non disponibile con questo feed: fornito solo volume_per_livello da tick_volume.",
            "Distribuzione intra-bar approssimata: tick_volume distribuito uniformemente nel range [low,high] di ogni candela.",
        ],
        "parametri": {
            "valore_area_pct": valore_area_pct,
            "soglia_lvn_pct_poc": soglia_lvn_pct_poc,
            "passo_default": passo_default,
        },
        "asset": {},
    }
    for asset in sorted(dati_per_asset_tf.keys()):
        tf_map = dati_per_asset_tf[asset] or {}
        passo = float(passo_per_asset.get(asset, passo_default))
        out_asset: dict[str, Any] = {"asset": asset, "passo_prezzo": passo, "timeframe": {}}
        for tf in sorted(tf_map.keys()):
            candele = tf_map[tf] or []
            profilo = profilo_volume(
                candele,
                passo_prezzo=passo,
                valore_area_pct=valore_area_pct,
                soglia_lvn_pct_poc=soglia_lvn_pct_poc,
            )
            profilo["asset"] = asset
            profilo["timeframe"] = tf
            out_asset["timeframe"][tf] = profilo
        report["asset"][asset] = out_asset

    percorso_out = Path(percorso_out)
    scrivi_atomico_json(percorso_out, report)
    return report


def scrivi_atomico_json(percorso: str | Path, oggetto: Any) -> None:
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    testo = json.dumps(oggetto, ensure_ascii=False, indent=2) + "\n"
    tmp = percorso.with_name(f".{percorso.name}.{os.getpid()}.tmp")
    for tentativo in range(3):
        try:
            tmp.write_text(testo, encoding="utf-8", newline="\n")
            os.replace(tmp, percorso)
            return
        except PermissionError:
            try:
                tmp.unlink()
            except OSError:
                pass
            if tentativo < 2:
                import time
                time.sleep(0.2 * (tentativo + 1))
    tmp.write_text(testo, encoding="utf-8", newline="\n")
    os.replace(tmp, percorso)


def genera_da_magazzino(
    asset_tf: dict[str, list[str]],
    percorso_out: str | Path,
    magazzino: Any = None,
    max_barre: int = 200,
    passo_per_asset: dict[str, float] | None = None,
    passo_default: float = 0.1,
    valore_area_pct: float = VALORE_AREA_PCT_DEFAULT,
    soglia_lvn_pct_poc: float = SOGLIA_LVN_PCT_POC_DEFAULT,
    generato_utc: str | None = None,
) -> dict[str, Any]:
    """Legge candele dal magazzino (nessuna rete) e genera VOLUMETRIA_LIVE.json."""
    if magazzino is None:
        import magazzino_candele as mc  # import locale: modulo gia' nel repo
        magazzino = mc.MAGAZZINO
    dati: dict[str, dict[str, list[dict[str, Any]]]] = {}
    errori_lettura: dict[tuple[str, str], str] = {}
    for asset, tfs in asset_tf.items():
        dati[asset] = {}
        for tf in tfs:
            try:
                candele = magazzino.leggi(asset, tf, max_barre=max_barre)
            except Exception as exc:
                errori_lettura[(asset, tf)] = str(exc)
                candele = []
            dati[asset][tf] = candele
    report = genera_report_volumetria(
        dati,
        percorso_out=percorso_out,
        passo_per_asset=passo_per_asset,
        passo_default=passo_default,
        valore_area_pct=valore_area_pct,
        soglia_lvn_pct_poc=soglia_lvn_pct_poc,
        generato_utc=generato_utc,
    )
    # annota asset/tf senza dati o con errore di lettura
    for asset, tfs in asset_tf.items():
        for tf in tfs:
            nodo = report["asset"].setdefault(asset, {"asset": asset, "timeframe": {}})["timeframe"].get(tf)
            if not nodo:
                continue
            err = errori_lettura.get((asset, tf))
            if err:
                nodo.setdefault("avvertenze", []).append(
                    f"errore lettura magazzino: {err}"
                )
            if nodo.get("candele_totali") == 0:
                nodo.setdefault("avvertenze", []).append(
                    "nessuna candela letta dal magazzino per questa voce (magazzino assente o errore lettura)"
                )
    scrivi_atomico_json(percorso_out, report)
    return report


# Default dichiarati: usati solo dal CLI/main, non imposti ai chiamanti.
ASSET_DEFAULT = ["XAUUSD", "XAGUSD", "US30", "US500", "EURUSD", "GBPUSD", "USDJPY"]
TF_DEFAULT = ["M15", "H1"]
# Passi prezzo dichiarati (griglia profilo). Vanno calibrati sul simbolo/feed reale;
# questi sono valori iniziali conservativi, riportati nel JSON.
PASSO_PER_ASSET_DEFAULT = {
    "XAUUSD": 0.5,
    "XAGUSD": 0.01,
    "US30": 1.0,
    "US500": 0.5,
    "EURUSD": 0.0001,
    "GBPUSD": 0.0001,
    "USDJPY": 0.01,
}
PERCORSO_OUT_DEFAULT = Path(__file__).resolve().parent / "risultati" / "VOLUMETRIA_LIVE.json"


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Genera VOLUMETRIA_LIVE.json dal magazzino candele.")
    parser.add_argument("--asset", nargs="*", default=ASSET_DEFAULT)
    parser.add_argument("--tf", nargs="*", default=TF_DEFAULT)
    parser.add_argument("--max-barre", type=int, default=200)
    parser.add_argument("--passo-default", type=float, default=0.1)
    parser.add_argument("--valore-area-pct", type=float, default=VALORE_AREA_PCT_DEFAULT)
    parser.add_argument("--out", default=str(PERCORSO_OUT_DEFAULT))
    args = parser.parse_args(argv)

    asset_tf = {a: list(args.tf) for a in args.asset}
    report = genera_da_magazzino(
        asset_tf,
        percorso_out=args.out,
        max_barre=args.max_barre,
        passo_per_asset=dict(PASSO_PER_ASSET_DEFAULT),
        passo_default=args.passo_default,
        valore_area_pct=args.valore_area_pct,
    )
    n_profili = sum(len(v.get("timeframe", {})) for v in report.get("asset", {}).values())
    print(f"VOLUMETRIA_LIVE.json scritto: {args.out} ({n_profili} profili)")
    return 0


__all__ = [
    "SCHEMA",
    "profilo_volume",
    "genera_report_volumetria",
    "genera_da_magazzino",
    "scrivi_atomico_json",
    "main",
]


if __name__ == "__main__":
    raise SystemExit(main())
