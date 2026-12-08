# -*- coding: utf-8 -*-
"""Guardia MSG-0020: una posizione APERTA non deve mai portare WIN/LOSS.

Test comportamentale: chiama le funzioni reali del modulo, non cerca stringhe.
"""
import os
import sys
import unittest

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)

import ml_post_trade as mod


def _sorgenti_minime():
    return {
        "fonti": {"esiti": {}, "opportunita": [], "registro": {}, "uscita2": {}, "mercato": {}},
        "posizioni": {"aperte": [], "chiuse": []},
        "candele": {},
        "offset_utc": {},
        "controllo_posizioni_eventi": [],
        "controllo_posizioni_risultati_dir": QUI,
    }


def _stats_minime():
    return {
        "campione_chiuse": 0, "pnl_netto_medio_eur": mod.NON_DISP, "win_rate_pct": mod.NON_DISP,
        "sl_count": 0, "tp_count": 0, "frequenza_sl_pct": mod.NON_DISP, "frequenza_sl_campione": 0,
        "regole_uscita2": [], "regola_migliore_dichiarata": None, "classifica_tecniche_mercato1": {},
        "regimi_mercato2": {}, "per_asset_direzione_sessione": {}, "_righe": [],
    }


class TestEsitoAperta(unittest.TestCase):
    def _record(self, pos):
        # Monkeypatch delle funzioni pesanti: il test misura la guardia esito, non le candele.
        orig = (mod.attribuisci_strategia, mod.analisi_post_apertura, mod.costo_round_trip,
                mod.proposte_miglioramento, mod.esito_e_lezione, mod.motivo_apertura)
        try:
            mod.attribuisci_strategia = lambda *a, **k: (mod.NON_DISP, {}, "test")
            mod.analisi_post_apertura = lambda *a, **k: {"per_timeframe": {}, "sintesi": {}}
            mod.costo_round_trip = lambda *a, **k: {"costo_price": mod.NON_DISP, "costo_eur": mod.NON_DISP, "componenti": mod.NON_DISP}
            mod.proposte_miglioramento = lambda *a, **k: []
            mod.esito_e_lezione = lambda *a, **k: ({"esito": mod.NON_DISP}, [])
            mod.motivo_apertura = lambda *a, **k: mod.NON_DISP
            return mod.costruisci_record(pos, _sorgenti_minime(), _stats_minime())
        finally:
            (mod.attribuisci_strategia, mod.analisi_post_apertura, mod.costo_round_trip,
             mod.proposte_miglioramento, mod.esito_e_lezione, mod.motivo_apertura) = orig

    def test_aperta_con_pnl_positivo_non_diventa_win(self):
        pos = {"ticket": 1, "asset": "XAUUSD", "lato": "BUY", "stato": "APERTA",
               "ingresso": 100.0, "pnl_netto_eur": 55.0, "apertura_ts": 1700000000,
               "extra": {}, "sl": 99.0, "tp": 102.0, "lotti": 0.01}
        rec = self._record(pos)
        self.assertNotIn(rec["esito"], ("WIN", "LOSS", "BE"))
        self.assertEqual(rec["esito_provvisorio_non_chiuso"], "WIN")
        self.assertEqual(rec["pnl_non_realizzato_eur"], 55.0)

    def test_aperta_con_pnl_negativo_non_diventa_loss(self):
        pos = {"ticket": 2, "asset": "XAUUSD", "lato": "SELL", "stato": "APERTA",
               "ingresso": 100.0, "pnl_netto_eur": -12.0, "apertura_ts": 1700000000,
               "extra": {}, "sl": 101.0, "tp": 98.0, "lotti": 0.01}
        rec = self._record(pos)
        self.assertNotIn(rec["esito"], ("WIN", "LOSS", "BE"))
        self.assertEqual(rec["esito_provvisorio_non_chiuso"], "LOSS")
        self.assertEqual(rec["pnl_non_realizzato_eur"], -12.0)

    def test_chiusa_con_pnl_positivo_resta_win(self):
        pos = {"ticket": 3, "asset": "XAUUSD", "lato": "BUY", "stato": "CHIUSA",
               "ingresso": 100.0, "pnl_netto_eur": 55.0, "apertura_ts": 1700000000,
               "extra": {}, "sl": 99.0, "tp": 102.0, "lotti": 0.01}
        rec = self._record(pos)
        self.assertEqual(rec["esito"], "WIN")
        self.assertEqual(rec["esito_provvisorio_non_chiuso"], mod.NON_DISP)

    def test_chiusa_con_pnl_negativo_resta_loss(self):
        pos = {"ticket": 4, "asset": "XAUUSD", "lato": "BUY", "stato": "CHIUSA",
               "ingresso": 100.0, "pnl_netto_eur": -10.0, "apertura_ts": 1700000000,
               "extra": {}, "sl": 99.0, "tp": 102.0, "lotti": 0.01}
        rec = self._record(pos)
        self.assertEqual(rec["esito"], "LOSS")


class TestWinRateDenominatore(unittest.TestCase):
    def test_win_rate_esclude_righe_aperte_dal_denominatore(self):
        # 2 chiuse (1 win, 1 loss) + 2 aperte con pnl positivo: il WR deve essere 50%, non 75%.
        sorgenti = _sorgenti_minime()
        sorgenti["fonti"]["esiti"] = {
            "trade": [
                {"stato": "CHIUSA", "pnl_netto_eur": 10, "motivo_broker": "TP", "asset": "XAUUSD", "direzione": "BUY", "sessione_apertura": "Londra"},
                {"stato": "CHIUSA", "pnl_netto_eur": -5, "motivo_broker": "SL", "asset": "XAUUSD", "direzione": "BUY", "sessione_apertura": "Londra"},
                {"stato": "APERTA", "pnl_netto_eur": 20, "motivo_broker": "", "asset": "XAUUSD", "direzione": "BUY", "sessione_apertura": "Londra"},
                {"stato": "APERTA", "pnl_netto_eur": 30, "motivo_broker": "", "asset": "XAUUSD", "direzione": "BUY", "sessione_apertura": "Londra"},
            ]
        }
        stats = mod.statistiche_apprese(sorgenti)
        self.assertEqual(stats["campione_chiuse"], 2)
        self.assertEqual(stats["escluse_aperte"], 2)
        self.assertEqual(stats["win_rate_pct"], 50.0)

    def test_win_rate_senza_stato_non_esclude_righe_legacy(self):
        # Righe senza campo stato (formato vecchio) non vanno buttate: si contano.
        sorgenti = _sorgenti_minime()
        sorgenti["fonti"]["esiti"] = {
            "trade": [
                {"pnl_netto_eur": 10, "motivo_broker": "TP"},
                {"pnl_netto_eur": -5, "motivo_broker": "SL"},
            ]
        }
        stats = mod.statistiche_apprese(sorgenti)
        self.assertEqual(stats["campione_chiuse"], 2)
        self.assertEqual(stats["escluse_aperte"], 0)
        self.assertEqual(stats["win_rate_pct"], 50.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
