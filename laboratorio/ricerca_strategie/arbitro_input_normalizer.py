"""Normalizza una riga esecutore/registro in input per arbitro_apertura (A2/A4).

Puro, nessun side effect. Serve per shadow log e test.
"""
from __future__ import annotations

from typing import Any


def normalizza_riga_per_arbitro(riga: dict[str, Any]) -> dict[str, Any]:
    guardia_stop = riga.get("guardia_stop") if isinstance(riga.get("guardia_stop"), dict) else None
    guardia_rr = riga.get("guardia_rr") if isinstance(riga.get("guardia_rr"), dict) else None

    punteggio = riga.get("confidenza_punteggio")
    soglia = riga.get("soglia_confidenza", 50)
    confidenza = None
    try:
        if punteggio is not None and str(punteggio) != "":
            pnum = float(punteggio)
            snum = float(soglia) if soglia is not None and str(soglia) != "" else 50.0
            confidenza = {
                "ok": pnum >= snum,
                "punteggio": pnum,
                "soglia": snum,
                "motivo": f"confidenza {pnum:.1f} soglia {snum:.1f}",
            }
    except Exception:
        confidenza = None

    news = riga.get("news") if isinstance(riga.get("news"), dict) else {}
    motivo_news = str(news.get("motivo") or news.get("stato") or "")
    blocca_news = bool(news.get("evento_bloccante")) or ("blocco news" in str(riga.get("motivo", "")).lower())
    news_in = {"blocca": blocca_news, "motivo": motivo_news}

    contesto: dict[str, Any] = {}
    motivo_riga = str(riga.get("motivo") or "").lower()
    if "prezzo vivo non disponibile" in motivo_riga or "dati mercato" in motivo_riga:
        contesto["dati_ok"] = False
        contesto["motivo"] = "dati/prezzo non disponibili"

    return {
        "guardia_stop": guardia_stop,
        "guardia_rr": guardia_rr,
        "confidenza": confidenza,
        "news": news_in,
        "contesto": contesto,
    }
