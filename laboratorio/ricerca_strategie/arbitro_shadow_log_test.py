# -*- coding: utf-8 -*-
import json, os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from arbitro_shadow_log import append_shadow_log


def test_append_shadow_log_scrive_jsonl(tmp_path):
    p = tmp_path / "shadow.jsonl"
    append_shadow_log({"decisione_reale": "SCARTATO", "arbitro": "NON_APRIRE"}, path=p)
    append_shadow_log({"decisione_reale": "INVIATO", "arbitro": "APRI"}, path=p)
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(rows) == 2
    assert rows[0]["decisione_reale"] == "SCARTATO"
    assert rows[1]["arbitro"] == "APRI"
    assert "ts_utc" in rows[0]
