import combo_multi_tf_p1_6 as c


def test_allineamento_htf_ltf_ok():
    out = c.valuta_combo(
        htf={"direzione":"BUY","struttura":"bullish"},
        ltf={"direzione":"BUY","trigger":"bos"},
        rr=2.0,
        invalidazione="sotto_minimo_sweep",
        volume_imbalance_dato_reale=False,
    )
    assert out["esito"] == "OK"
    assert out["allineato"] is True


def test_disallineato_blocca():
    out = c.valuta_combo(
        htf={"direzione":"BUY","struttura":"bullish"},
        ltf={"direzione":"SELL","trigger":"bos"},
        rr=2.0,
        invalidazione="x",
        volume_imbalance_dato_reale=True,
    )
    assert out["esito"] == "NON_ALLINEATO"


def test_volume_imbalance_senza_dato_reale_non_usato():
    out = c.valuta_combo(
        htf={"direzione":"BUY"}, ltf={"direzione":"BUY","trigger":"sweep"}, rr=1.5, invalidazione="livello",
        volume_imbalance_dato_reale=False, volume_imbalance_segnale="buy")
    assert out["volume_imbalance_usato"] is False
