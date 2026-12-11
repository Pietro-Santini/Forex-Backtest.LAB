import ordini_pending_sim_p2_3 as p


def test_buy_limit_valido():
    r = p.simula_pending(tipo="BUY_LIMIT", prezzo_corrente=100.0, entry=99.0, sl=98.0, tp=101.0, asset="EURUSD")
    assert r["esito"] == "SIM_OK"
    assert r["rr"] == 2.0


def test_tipo_incompatibile_rifiutato():
    r = p.simula_pending(tipo="BUY_LIMIT", prezzo_corrente=100.0, entry=101.0, sl=99.0, tp=105.0, asset="EURUSD")
    assert r["esito"] == "SIM_RIFIUTO"
    assert "direzione" in r["motivo"].lower() or "prezzo" in r["motivo"].lower()


def test_flag_default_disattivo():
    cfg = p.config_default()
    assert cfg["attivo"] is False
    assert cfg["max_pending_per_asset"] == 1
