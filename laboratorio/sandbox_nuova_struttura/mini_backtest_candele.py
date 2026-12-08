# -*- coding: utf-8 -*-
"""
Mini backtest su candele (solo lettura metadati/prime barre da file .npz).

Legge laboratorio/ricerca_strategie/dati/MANIFESTO.json, sceglie un asset/tf disponibile
(es. il primo nel manifest), se il file .npz esiste legge SOLO le prime N barre (default 200)
con numpy se disponibile; altrimenti scrive una nota. Nessuna rete, percorsi relativi al repo.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional, Tuple


def trova_radice_repo(script_path: Path) -> Path:
    """
    Trova la radice del repository (cartella che contiene 'laboratorio').
    """
    corrente = script_path.resolve().parent
    for _ in range(10):
        if corrente.name == "laboratorio":
            return corrente.parent
        if (corrente / "laboratorio").is_dir() and corrente.name != "laboratorio":
            return corrente
        if corrente.parent == corrente:
            break
        corrente = corrente.parent
    # Fallback: .../laboratorio/sandbox_nuova_struttura -> risali di due
    if script_path.resolve().parent.name == "sandbox_nuova_struttura":
        return script_path.resolve().parents[2]
    return script_path.resolve().parents[2]


def leggi_prime_candele_npz(
    percorso_npz: Path, num_barre: int = 200
) -> Tuple[Optional[int], Optional[float], Optional[float], Optional[float], str]:
    """
    Legge solo le prime num_barre dal file .npz (chiave 'c' per close).
    Ritorna (barre_lette, close_min, close_max, close_ultimo, nota).
    Se numpy non disponibile o errore, nota descrittiva e valori None.
    """
    try:
        import numpy as np  # type: ignore
    except Exception:
        return (None, None, None, None, "numpy non disponibile: impossibile leggere le candele .npz")

    if not percorso_npz.is_file():
        return (None, None, None, None, f"File .npz non trovato: {percorso_npz.name}")

    try:
        dati = np.load(str(percorso_npz), allow_pickle=False)
    except Exception as exc:  # noqa: BLE001
        return (None, None, None, None, f"Errore apertura .npz: {exc}")

    try:
        if "c" not in dati:
            return (None, None, None, None, "Chiave 'c' (close) assente nel file .npz")
        close_arr = dati["c"]
        totale = int(close_arr.shape[0]) if hasattr(close_arr, "shape") else len(close_arr)
        if totale <= 0:
            return (0, None, None, None, "Nessuna barra presente nel file .npz")
        n = min(num_barre, totale)
        chunk = close_arr[:n]
        # Calcolo su chunk (prime n barre)
        close_min = float(chunk.min())
        close_max = float(chunk.max())
        close_ultimo = float(chunk[-1])
        return (int(n), close_min, close_max, close_ultimo, "")
    except Exception as exc:  # noqa: BLE001
        return (None, None, None, None, f"Errore lettura close: {exc}")
    finally:
        try:
            dati.close()
        except Exception:
            pass


def scegli_primo_asset_tf(manifest: Dict[str, Any]) -> Tuple[str, str, Dict[str, Any]]:
    """
    Sceglie un asset/tf disponibile: usa asset 'XAUUSD' se deducibile, altrimenti 'SCONOSCIUTO',
    e il primo timeframe nel dict 'timeframe'.
    Ritorna (asset, tf, info_tf).
    """
    asset = "XAUUSD"
    # Prova a dedurre da ponte_metadati se presente
    ponte = manifest.get("ponte_metadati")
    if isinstance(ponte, list) and len(ponte) > 0 and isinstance(ponte[0], dict):
        sym = ponte[0].get("symbol")
        if isinstance(sym, str) and sym.strip():
            asset = sym.strip()

    tf_map = manifest.get("timeframe")
    if not isinstance(tf_map, dict) or len(tf_map) == 0:
        return (asset, "", {})
    # Prendi il primo in ordine di iterazione (Python 3.7+ mantiene inserimento; manifest tipicamente ordinato)
    primo_tf = next(iter(tf_map.keys()))
    info_tf = tf_map.get(primo_tf) or {}
    if not isinstance(info_tf, dict):
        info_tf = {}
    return (asset, str(primo_tf), info_tf)


def esegui_mini_backtest_candele(num_barre: int = 200) -> Dict[str, Any]:
    script_path = Path(__file__)
    radice = trova_radice_repo(script_path)
    dati_dir = radice / "laboratorio" / "ricerca_strategie" / "dati"
    manifesto_path = dati_dir / "MANIFESTO.json"

    risultato: Dict[str, Any] = {
        "asset": None,
        "tf": None,
        "file": None,
        "barre_lette": None,
        "close_min": None,
        "close_max": None,
        "close_ultimo": None,
        "nota": "",
    }

    if not manifesto_path.is_file():
        risultato["nota"] = f"MANIFESTO.json non trovato: {manifesto_path}"
        return risultato

    try:
        with manifesto_path.open("r", encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as exc:  # noqa: BLE001
        risultato["nota"] = f"Errore lettura MANIFESTO.json: {exc}"
        return risultato

    asset, tf, info_tf = scegli_primo_asset_tf(manifest)
    risultato["asset"] = asset
    risultato["tf"] = tf if tf else None

    if not tf or not info_tf:
        risultato["nota"] = "Nessun timeframe disponibile nel MANIFESTO.json."
        return risultato

    nome_file = info_tf.get("file")
    if not isinstance(nome_file, str) or not nome_file.strip():
        risultato["nota"] = "Campo 'file' non presente o vuoto per il timeframe scelto."
        risultato["file"] = None
        return risultato

    risultato["file"] = nome_file.strip()
    percorso_npz = dati_dir / risultato["file"]

    if not percorso_npz.is_file():
        risultato["nota"] = f"File dati non trovato: {risultato['file']}"
        return risultato

    barre_lette, cmin, cmax, clast, nota_npz = leggi_prime_candele_npz(percorso_npz, num_barre=num_barre)
    risultato["barre_lette"] = barre_lette
    risultato["close_min"] = cmin
    risultato["close_max"] = cmax
    risultato["close_ultimo"] = clast
    if nota_npz:
        risultato["nota"] = nota_npz
    else:
        risultato["nota"] = f"Lette le prime {barre_lette} barre da {risultato['file']} (su massimo richiesto {num_barre})."

    return risultato


def main() -> int:
    res = esegui_mini_backtest_candele(num_barre=200)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
