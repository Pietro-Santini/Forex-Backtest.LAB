"""Test comportamentali guardie Cap 4.18-19 (misura CAP4_18_19_MISURA_PROPOSTA.md)."""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

import guardie_stop_rr as g  # noqa: E402
import sizing_rischio as sr  # noqa: E402


def test_19_2_blocca_stop_sotto_pavimento_010_pct():
    # EURUSD entry 1.1000, stop a 0.05% = 0.00055 (5.5 pip) ma pavimento è 0.10%
    r = g.valuta_distanza_stop(asset="EURUSD", entry=1.1000, stop=1.09945, pip_size=0.0001,
                               equity=10000, valore_unita_per_lotto=100000)
    assert r["ok"] is False
    assert "0.10%" in (r["motivo"] or "")


def test_19_2_non_blocca_stop_sopra_pavimento():
    r = g.valuta_distanza_stop(asset="EURUSD", entry=1.1000, stop=1.0980, pip_size=0.0001,
                               equity=10000, valore_unita_per_lotto=100000)
    assert r["ok"] is True


def test_19_2_nessun_tetto_080_pct():
    # XAGUSD caso misurato: sopra 0.80% era positivo; non deve essere bloccato dalla guardia
    r = g.valuta_distanza_stop(asset="XAGUSD", entry=30.0, stop=29.70, pip_size=0.01,
                               equity=10000, valore_unita_per_lotto=5000)
    assert r["ok"] is True


def test_19_1_stop_minimo_per_asset_blocca_xauusd_25_pip():
    # 25 pip XAUUSD: sopra pavimento 0.10% (20 pip = 2.0) ma sotto minimo asset 30 pip.
    # rischio obiettivo 0.5% => eccezione P2 NON applicabile.
    r = g.valuta_distanza_stop(asset="XAUUSD", entry=2000.0, stop=1997.5, pip_size=0.1,
                               equity=10000, valore_unita_per_lotto=100, frazione_rischio=0.005)
    assert r["ok"] is False
    assert "minimo" in (r["motivo"] or "").lower()
    assert "30" in (r["motivo"] or "")


def test_p2_eccezione_rischio_piccolo_permette_stop_corto_sopra_pavimento():
    # 25 pip XAUUSD (sopra pavimento 0.10%, sotto min 30) ma rischio obiettivo 0.25% => ammesso.
    r = g.valuta_distanza_stop(asset="XAUUSD", entry=2000.0, stop=1997.5, pip_size=0.1,
                               equity=10000, valore_unita_per_lotto=100, frazione_rischio=0.0025)
    assert r["ok"] is True
    assert r["eccezione_rischio_piccolo_applicabile"] is True


def test_p2_stop_corto_bloccato_se_rischio_oltre_025_pct():
    # stesso caso: rischio 0.5% => bloccato
    r = g.valuta_distanza_stop(asset="XAUUSD", entry=2000.0, stop=1997.5, pip_size=0.1,
                               equity=10000, valore_unita_per_lotto=100, frazione_rischio=0.005)
    assert r["ok"] is False
    assert "0.25%" in (r["motivo"] or "") or "eccezione" in (r["motivo"] or "").lower()


def test_19_2_floor_vince_anche_su_p2():
    # EURUSD 4 pip = 0.036%: sotto pavimento 0.10%, quindi bloccato anche se rischio piccolo.
    r = g.valuta_distanza_stop(asset="EURUSD", entry=1.1000, stop=1.0996, pip_size=0.0001,
                               equity=10000, valore_unita_per_lotto=100000, frazione_rischio=0.0025)
    assert r["ok"] is False
    assert "0.10%" in (r["motivo"] or "")


def test_19_1_xauusd_minimo_30_pip():
    # 10 pip XAUUSD sotto minimo 30
    r = g.valuta_distanza_stop(asset="XAUUSD", entry=2000.0, stop=1999.0, pip_size=0.1,
                               equity=10000, valore_unita_per_lotto=100, frazione_rischio=0.005)
    assert r["ok"] is False
    assert "XAUUSD" in (r["motivo"] or "")


def test_p3_blocca_rr_sotto_1():
    r = g.valuta_rr(0.9)
    assert r["ok"] is False
    assert "1.0" in (r["motivo"] or "")


def test_p3_non_blocca_rr_1_2():
    r = g.valuta_rr(1.2)
    assert r["ok"] is True


def test_p3_target_piccolo_non_bloccato_da_guardia_rr():
    # La guardia RR non ha concetto di target minimo pip: P3 dice NON bloccare target<10pip.
    r = g.valuta_rr(1.6)
    assert r["ok"] is True


def test_p1_backstop_blocca_rischio_sopra_05_pct():
    r = g.valuta_backstop_rischio(equity=10000, rischio_euro_effettivo=60.0, frazione_massima=0.005)
    assert r["ok"] is False
    assert "backstop" in (r["motivo"] or "").lower()


def test_p1_backstop_accetta_rischio_entro_05_pct():
    r = g.valuta_backstop_rischio(equity=10000, rischio_euro_effettivo=49.0, frazione_massima=0.005)
    assert r["ok"] is True


def test_p5_attribuzione_completa_ok():
    opp = {"nome_formazione": "FVG", "timeframe": "M15", "sessione": "Londra", "confidenza_punteggio": 72}
    r = g.valuta_attribuzione(opp)
    assert r["ok"] is True
    assert r["mancanti"] == []


def test_p5_attribuzione_mancante_blocca():
    opp = {"nome_formazione": "FVG", "timeframe": "M15"}  # manca sessione e motivo numerico
    r = g.valuta_attribuzione(opp)
    assert r["ok"] is False
    assert "sessione" in r["mancanti"]
    assert "motivo_numerico" in r["mancanti"]


def test_p5_attribuzione_senza_strategia_blocca():
    r = g.valuta_attribuzione({"timeframe": "M1", "sessione": "NY", "confidenza_punteggio": 80})
    assert r["ok"] is False
    assert "strategia" in r["mancanti"]


def test_p6_coerenza_prezzo_blocca_fuori_scala():
    r = g.valuta_coerenza_simbolo_prezzo(asset_atteso="EURUSD", prezzo_vivo=1.30, entry=1.10, stop=1.09, direzione="buy")
    assert r["ok"] is False
    assert any("incoerente" in p.lower() for p in r["problemi"])


def test_p6_coerenza_simbolo_diverso_blocca():
    r = g.valuta_coerenza_simbolo_prezzo(asset_atteso="EURUSD", asset_tick="XAUUSD", prezzo_vivo=1.1001, entry=1.1000, stop=1.0990, direzione="buy")
    assert r["ok"] is False


def test_p6_coerenza_ok():
    r = g.valuta_coerenza_simbolo_prezzo(asset_atteso="EURUSD", asset_tick="EURUSD", prezzo_vivo=1.1002, entry=1.1000, stop=1.0990, direzione="buy")
    assert r["ok"] is True


def test_shadow_anti_chase_non_blocca_ma_segnala():
    r = g.shadow_anti_chase(direzione="buy", prezzo_vivo=1.1050, entry=1.1000, distanza_stop=0.0050)
    assert r["shadow"] is True
    assert r["blocco"] is False
    assert r["anti_chase_rilevato"] is True


def test_shadow_spread_non_blocca():
    r = g.shadow_spread(spread=2.3, asset="XAUUSD")
    assert r["shadow"] is True
    assert r["blocco"] is False
    assert r["spread_disponibile"] is True


def test_sizing_0_5_pct_restano_invariati():
    # regressione: sizing 0A non deve cambiare
    r = sr.calcola_lotti_per_rischio(10000, 10, 100, frazione_rischio=0.005, passo_lotto=0.01)
    assert r["scartato"] is False
    assert r["rischio_euro_obiettivo"] == 50.0


def test_valuta_rr_minimo_bloccante_1_2():
    # A2: minimo_bloccante=1.2
    r = g.valuta_rr(1.15, minimo_bloccante=1.2)
    assert r["ok"] is False
    motivo = r.get("motivo") or ""
    assert "1.20" in motivo or "1.2" in motivo
    assert "sotto" in motivo.lower() or "blocc" in motivo.lower()
    r2 = g.valuta_rr(1.2, minimo_bloccante=1.2)
    assert r2["ok"] is True
    r3 = g.valuta_rr(2.0, minimo_bloccante=1.2)
    assert r3["ok"] is True
