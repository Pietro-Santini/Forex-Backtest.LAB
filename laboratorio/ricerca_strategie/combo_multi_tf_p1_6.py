from __future__ import annotations

"""P1-6: valutazione combo multi-TF (shadow). Nessuna attivazione automatica."""

from typing import Any

SCHEMA = "combo-multi-tf-p1-6-1"


def valuta_combo(*, htf: dict[str, Any], ltf: dict[str, Any], rr: float | None, invalidazione: str | None,
                 volume_imbalance_dato_reale: bool = False, volume_imbalance_segnale: str | None = None) -> dict[str, Any]:
    dir_htf = str(htf.get("direzione") or "").upper()
    dir_ltf = str(ltf.get("direzione") or "").upper()
    allineato = bool(dir_htf and dir_ltf and dir_htf == dir_ltf)
    motivi = []
    if not allineato:
        motivi.append(f"HTF {dir_htf or '?'} != LTF {dir_ltf or '?'}")
    if not invalidazione:
        motivi.append("invalidazione mancante")
    rr_ok = rr is not None and rr >= 1.0
    if not rr_ok:
        motivi.append("RR mancante o < 1.0")
    # volume/imbalance solo con dato reale
    vi_usato = bool(volume_imbalance_dato_reale and volume_imbalance_segnale)
    if volume_imbalance_segnale and not volume_imbalance_dato_reale:
        motivi.append("volume/imbalance ignorato: dato reale non disponibile")
    esito = "OK" if allineato and invalidazione and rr_ok else "NON_ALLINEATO" if not allineato else "INCOMPLETO"
    return {
        "schema": SCHEMA,
        "esito": esito,
        "allineato": allineato,
        "rr": rr,
        "rr_ok": rr_ok,
        "invalidazione_presente": bool(invalidazione),
        "volume_imbalance_usato": vi_usato,
        "volume_imbalance_segnale": volume_imbalance_segnale if vi_usato else None,
        "motivi": motivi,
        "nota": "Valutazione P1-6 shadow: non abilita esecuzione da sola.",
    }
