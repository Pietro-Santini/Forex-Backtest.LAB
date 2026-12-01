"""CHoCH (Change of Character): il primo BOS in direzione OPPOSTA al trend in corso.

MISURATO (1 dicembre 2026): choch_detector() era uno stub vuoto, mai richiamato da
analizza_asset(). Nessuna prova usa la rete.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import analista_ict as ai  # noqa: E402


def _bos(barra_utc: str, direzione: int) -> dict:
    return {"nome": "bos", "timeframe": "M1", "barra_utc": barra_utc,
            "prezzo_a": 100.0, "prezzo_b": 101.0, "direzione": direzione, "livello_rotto": 100.0}


def test_bos_tutti_nella_stessa_direzione_nessun_choch():
    bos = [_bos("2026-12-01T10:00:00Z", 1), _bos("2026-12-01T10:05:00Z", 1),
           _bos("2026-12-01T10:10:00Z", 1)]
    assert ai.choch_detector([], [], bos) == []


def test_primo_bos_opposto_al_trend_e_un_choch():
    bos = [_bos("2026-12-01T10:00:00Z", 1), _bos("2026-12-01T10:05:00Z", 1),
           _bos("2026-12-01T10:10:00Z", -1)]
    choch = ai.choch_detector([], [], bos)
    assert len(choch) == 1
    assert choch[0]["nome"] == "choch"
    assert choch[0]["direzione"] == -1
    assert choch[0]["barra_utc"] == "2026-12-01T10:10:00Z"


def test_due_inversioni_consecutive_danno_due_choch():
    bos = [_bos("2026-12-01T10:00:00Z", 1), _bos("2026-12-01T10:05:00Z", -1),
           _bos("2026-12-01T10:10:00Z", 1)]
    choch = ai.choch_detector([], [], bos)
    assert [c["direzione"] for c in choch] == [-1, 1]


def test_analizza_asset_include_choch_nella_pipeline():
    # Il bug reale: analizza_asset() non richiamava affatto choch_detector(). Qui si
    # verifica che, chiamando analizza_asset con un fetch finto che fa crescere un
    # trend e poi lo inverte, compaia almeno un oggetto 'choch' nell'output.
    base_t = 1_800_000_000
    candele = []
    prezzo = 4000.0
    for i in range(600):
        # Trend rialzista pulito per le prime 400, poi ribassista deciso: garantisce BOS
        # in entrambe le direzioni, quindi almeno un CHoCH.
        passo = 0.6 if i < 400 else -0.6
        prezzo += passo
        candele.append({"t": base_t + i * 60, "o": prezzo - 0.1, "h": prezzo + 0.3,
                         "l": prezzo - 0.3, "c": prezzo, "v": 100})

    def fetch_finto(url):
        return {"candele": candele, "utc_offset_seconds_applied": 0}

    r = ai.analizza_asset("XAUUSD", adesso_ts=base_t + 600 * 60, fetch=fetch_finto)
    trovato = any(o.get("nome") == "choch" for lista in r["oggetti"].values() for o in lista)
    assert trovato, "nessun CHoCH rilevato in un trend che si inverte nettamente"
