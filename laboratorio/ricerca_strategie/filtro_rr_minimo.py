from __future__ import annotations

import os
from typing import Any


def rr_minimo_attivo() -> bool:
    return str(os.environ.get("FBL_RR_MINIMO_ATTIVO", "0")).strip() == "1"


def rr_minimo_target() -> float:
    raw = os.environ.get("FBL_RR_MINIMO_TARGET", "2.0")
    try:
        return float(str(raw).strip())
    except (TypeError, ValueError):
        return 2.0


def valuta_rr_minimo(*, rr: Any) -> tuple[bool, str]:
    """Filtro RR minimo SOFT. Default DISATTIVATO.

    - flag spento: nessun effetto.
    - flag acceso: blocca solo se rr è noto e < target.
    - rr mancante/non valido: fail-open (non blocca qui; altri controlli possono bloccare).
    """
    if not rr_minimo_attivo():
        return False, "filtro RR minimo disattivato (FBL_RR_MINIMO_ATTIVO=0)"

    target = rr_minimo_target()
    try:
        rr_val = float(rr)
    except (TypeError, ValueError):
        return False, "filtro RR minimo attivo ma RR non disponibile (fail-open)"
    if rr_val != rr_val or rr_val in (float("inf"), float("-inf")):
        return False, "filtro RR minimo attivo ma RR non valido (fail-open)"

    if rr_val < target:
        return True, f"RR_MINIMO: RR {rr_val:.2f} < target {target:.2f} (flag FBL_RR_MINIMO_ATTIVO=1)"
    return False, f"RR minimo ok: {rr_val:.2f} >= {target:.2f}"
