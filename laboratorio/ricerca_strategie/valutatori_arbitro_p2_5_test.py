import valutatori_arbitro_p2_5 as v


def test_arbitro_unanime_apri():
    out = v.arbitra([
        {"nome":"tecnico","decisione":"APRI","motivo":"setup ok"},
        {"nome":"rischio","decisione":"APRI","motivo":"rr ok"},
    ])
    assert out["decisione"] == "APRI"
    assert out["disaccordo"] is False
    assert out["motivo_arbitro"]


def test_arbitro_disaccordo_blocca_su_veto():
    out = v.arbitra([
        {"nome":"tecnico","decisione":"APRI","motivo":"setup ok"},
        {"nome":"rischio","decisione":"NON_APRIRE","motivo":"spread alto"},
    ])
    assert out["decisione"] == "NON_APRIRE"
    assert out["disaccordo"] is True
    assert any("rischio" in m for m in out["voti"])


def test_registra_log_disaccordo(tmp_path):
    rec = v.registra_decisione([
        {"nome":"tecnico","decisione":"APRI","motivo":"ok"},
        {"nome":"news","decisione":"ATTENDI","motivo":"news vicina"},
    ], contesto={"asset":"XAUUSD"}, path_log=tmp_path/"log.jsonl")
    assert rec["disaccordo"] is True
    righe = (tmp_path/"log.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(righe) == 1
