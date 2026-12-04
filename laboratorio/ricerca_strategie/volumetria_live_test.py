"""Test comportamentali per volumetria_live (punto 12).

Misurano il comportamento: numeri, campi, limiti dichiarati. Nessuna prova
cerca stringhe nel sorgente. Nessuna rete, nessun ordine, nessun POST.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

import volumetria_live as vl  # noqa: E402


def candele_semplici():
    # Tre candele con range sovrapposti: il livello 100.2-100.4 viene toccato da tutte.
    # Volumi: 10, 30, 10 = totale 50. Passo 0.1.
    return [
        {"t": 1000, "o": 100.0, "h": 100.5, "l": 100.0, "c": 100.3, "v": 10.0},
        {"t": 1060, "o": 100.2, "h": 100.6, "l": 100.2, "c": 100.4, "v": 30.0},
        {"t": 1120, "o": 100.3, "h": 100.7, "l": 100.3, "c": 100.5, "v": 10.0},
    ]


def test_profilo_conserva_volume_totale_e_trova_poc():
    profilo = vl.profilo_volume(candele_semplici(), passo_prezzo=0.1)
    assert profilo["ok"] is True
    assert profilo["volume_totale"] == pytest.approx(50.0)
    # Il POC deve stare nel cuore sovrapposto (100.2-100.4), dove passa piu' volume.
    assert 100.2 <= profilo["poc"] <= 100.4
    # La somma dei volumi per livello deve tornare al totale (nessun volume inventato/perso).
    somma = sum(liv["volume"] for liv in profilo["volume_per_livello"])
    assert somma == pytest.approx(50.0)


def test_value_area_copre_almeno_la_percentuale_dichiarata():
    profilo = vl.profilo_volume(candele_semplici(), passo_prezzo=0.1, valore_area_pct=0.70)
    assert profilo["val"] <= profilo["poc"] <= profilo["vah"]
    volume_va = sum(
        liv["volume"] for liv in profilo["volume_per_livello"]
        if profilo["val"] <= liv["prezzo"] <= profilo["vah"]
    )
    assert volume_va >= profilo["volume_totale"] * 0.70 - 1e-9
    assert profilo["valore_area_pct"] == 0.70


def test_zero_print_e_zone_a_basso_volume_sono_dichiarati():
    # Due candele separate da un buco: 100.0-100.1 e 100.4-100.5, passo 0.1.
    # I livelli 100.2 e 100.3 non sono toccati da nessuna candela -> zero print.
    candele = [
        {"t": 1000, "o": 100.0, "h": 100.1, "l": 100.0, "c": 100.1, "v": 20.0},
        {"t": 1060, "o": 100.4, "h": 100.5, "l": 100.4, "c": 100.5, "v": 20.0},
    ]
    profilo = vl.profilo_volume(candele, passo_prezzo=0.1)
    zero = set(profilo["zero_print"])
    assert 100.2 in zero
    assert 100.3 in zero
    # Le zone a basso volume devono essere una lista esplicita (anche vuota), mai omessa.
    assert isinstance(profilo["zone_basso_volume"], list)
    # I livelli zero print rientrano nel concetto di basso volume / assenza volume.
    prezzi_lvn = set()
    for z in profilo["zone_basso_volume"]:
        for p in z.get("livelli", []):
            prezzi_lvn.add(p)
        if "prezzo" in z:
            prezzi_lvn.add(z["prezzo"])
    assert 100.2 in prezzi_lvn or 100.2 in zero


def test_senza_volume_dichiara_limitazione_e_non_inventa():
    candele = [
        {"t": 1000, "o": 100.0, "h": 100.2, "l": 99.9, "c": 100.1, "v": 0.0},
        {"t": 1060, "o": 100.1, "h": 100.3, "l": 100.0, "c": 100.2, "v": 0.0},
    ]
    profilo = vl.profilo_volume(candele, passo_prezzo=0.1)
    assert profilo["volume_totale"] == pytest.approx(0.0)
    # Nessun POC inventato quando non c'e' volume.
    assert profilo["poc"] is None
    assert profilo["val"] is None
    assert profilo["vah"] is None
    assert profilo["volume_disponibile"] is False
    assert profilo["avvertenze"]
    # Footprint bid/ask non disponibile con soli tick volume: va dichiarato.
    assert profilo["footprint_bid_ask_disponibile"] is False


def test_report_scrive_json_con_campi_richiesti(tmp_path):
    candele = candele_semplici()
    out = tmp_path / "VOLUMETRIA_LIVE.json"
    report = vl.genera_report_volumetria(
        {"XAUUSD": {"M5": candele}},
        percorso_out=out,
        passo_per_asset={"XAUUSD": 0.1},
        generato_utc="2026-12-04T00:00:00Z",
    )
    assert out.exists()
    scritto = json.loads(out.read_text(encoding="utf-8"))
    assert scritto["schema"] == "volumetria-live-1"
    assert scritto["generato_utc"] == "2026-12-04T00:00:00Z"
    asset = scritto["asset"]["XAUUSD"]["timeframe"]["M5"]
    for chiave in ("poc", "val", "vah", "volume_per_livello", "zero_print", "zone_basso_volume"):
        assert chiave in asset
    assert asset["footprint_bid_ask_disponibile"] is False
    assert "tipo_volume" in asset
    # Il report restituito corrisponde a cio' che e' stato scritto.
    assert report["asset"]["XAUUSD"]["timeframe"]["M5"]["poc"] == asset["poc"]


def test_profilo_senza_candele_e_onesto():
    profilo = vl.profilo_volume([], passo_prezzo=0.1)
    assert profilo["volume_totale"] == pytest.approx(0.0)
    assert profilo["poc"] is None
    assert profilo["val"] is None
    assert profilo["vah"] is None
    assert profilo["volume_per_livello"] == []
    assert profilo["zero_print"] == []
    assert profilo["zone_basso_volume"] == []
    assert profilo["volume_disponibile"] is False


def test_genera_da_magazzino_senza_dati_dichiara_limitazione(tmp_path):
    class MagazzinoVuoto:
        def leggi(self, asset, tf, max_barre=None):
            return []

    out = tmp_path / "VOLUMETRIA_LIVE.json"
    report = vl.genera_da_magazzino(
        {"XAUUSD": ["M5"]},
        percorso_out=out,
        magazzino=MagazzinoVuoto(),
        passo_per_asset={"XAUUSD": 0.1},
        generato_utc="2026-12-04T00:00:00Z",
    )
    nodo = report["asset"]["XAUUSD"]["timeframe"]["M5"]
    assert nodo["volume_disponibile"] is False
    assert nodo["poc"] is None
    assert any("nessuna candela" in a.lower() or "volume" in a.lower() for a in nodo["avvertenze"])
    scritto = json.loads(out.read_text(encoding="utf-8"))
    assert scritto["asset"]["XAUUSD"]["timeframe"]["M5"]["poc"] is None


def test_genera_da_magazzino_errore_lettura_non_inventa(tmp_path):
    class MagazzinoRotto:
        def leggi(self, asset, tf, max_barre=None):
            raise RuntimeError("file illeggibile")

    out = tmp_path / "VOLUMETRIA_LIVE.json"
    report = vl.genera_da_magazzino(
        {"XAUUSD": ["M5"]},
        percorso_out=out,
        magazzino=MagazzinoRotto(),
        passo_per_asset={"XAUUSD": 0.1},
        generato_utc="2026-12-04T00:00:00Z",
    )
    nodo = report["asset"]["XAUUSD"]["timeframe"]["M5"]
    assert nodo["volume_disponibile"] is False
    assert nodo["poc"] is None
    assert nodo["volume_per_livello"] == []
