from __future__ import annotations

import os
from typing import Any

try:
    from macro_report_a6 import genera_report_macro, MacroReport
except Exception:
    from laboratorio.ricerca_strategie.macro_report_a6 import genera_report_macro, MacroReport


def veto_macro_attivo() -> bool:
    return str(os.environ.get("FBL_MACRO_VETO_ATTIVO", "0")).strip() == "1"


def valuta_veto_macro(*, report: Any = None, ora_utc: int | None = None) -> tuple[bool, str]:
    """Veto macro SOFT. Default DISATTIVATO.

    - flag spento: nessun effetto.
    - flag acceso: blocca solo se report.decisione_rischio == 'veto' (evento High vicino/regime estremo).
    Non tocca ordini esistenti; usato solo prima di nuove aperture.
    """
    if not veto_macro_attivo():
        return False, "macro veto disattivato (FBL_MACRO_VETO_ATTIVO=0)"

    try:
        rep = report if report is not None else genera_report_macro(ora_utc=ora_utc)
    except Exception as e:
        # fail-open: se la fonte macro non è disponibile, non bloccare per errore tecnico
        return False, f"macro veto attivo ma report non disponibile ({e.__class__.__name__}); nessun blocco"

    decisione = str(getattr(rep, "decisione_rischio", "") or (rep.get("decisione_rischio") if isinstance(rep, dict) else "") or "")
    if decisione == "veto":
        eventi = getattr(rep, "eventi_high_oggi", None)
        if eventi is None and isinstance(rep, dict):
            eventi = rep.get("eventi_high_oggi") or []
        nomi = []
        for ev in (eventi or [])[:3]:
            tipo = getattr(ev, "tipo", None) or (ev.get("tipo") if isinstance(ev, dict) else None) or "High"
            nomi.append(str(tipo))
        dettaglio = f" eventi={','.join(nomi)}" if nomi else ""
        return True, f"MACRO_VETO: decisione_rischio=veto{dettaglio} (flag FBL_MACRO_VETO_ATTIVO=1)"
    return False, f"macro veto attivo: decisione_rischio={decisione or 'normale'} (nessun blocco)"
