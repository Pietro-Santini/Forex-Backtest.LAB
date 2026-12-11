from __future__ import annotations

"""P2-5: squadra di valutatori indipendenti + arbitro (shadow/log).

Non attiva nessun blocco reale: produce decisione e log disaccordi per analisi.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "valutatori-arbitro-p2-5-1"
PRIORITA = {"NON_APRIRE": 3, "ATTENDI": 2, "APRI": 1}


def arbitra(valutazioni: list[dict[str, Any]]) -> dict[str, Any]:
    voti = []
    for v in valutazioni:
        nome = str(v.get("nome") or "valutatore")
        decisione = str(v.get("decisione") or "ATTENDI").upper()
        if decisione not in PRIORITA:
            decisione = "ATTENDI"
        motivo = str(v.get("motivo") or "")
        voti.append({"nome": nome, "decisione": decisione, "motivo": motivo})
    if not voti:
        return {"schema": SCHEMA, "decisione": "ATTENDI", "disaccordo": False, "motivo_arbitro": "nessun valutatore", "voti": []}
    decisioni = [v["decisione"] for v in voti]
    disaccordo = len(set(decisioni)) > 1
    # arbitro prudente: vince il piu' restrittivo (veto/attesa) per evitare aperture non condivise
    decisione_finale = max(decisioni, key=lambda d: PRIORITA[d])
    motivi = [f"{v['nome']}={v['decisione']}" + (f" ({v['motivo']})" if v['motivo'] else "") for v in voti]
    motivo_arbitro = "unanime" if not disaccordo else "disaccordo: prevale il piu' restrittivo"
    return {
        "schema": SCHEMA,
        "decisione": decisione_finale,
        "disaccordo": disaccordo,
        "motivo_arbitro": motivo_arbitro,
        "voti": motivi,
    }


def registra_decisione(valutazioni: list[dict[str, Any]], contesto: dict[str, Any] | None = None, path_log: str | Path | None = None) -> dict[str, Any]:
    out = arbitra(valutazioni)
    rec = {
        "ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "contesto": contesto or {},
        **out,
        "valutazioni": valutazioni,
    }
    if path_log:
        p = Path(path_log)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec
