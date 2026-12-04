# -*- coding: utf-8 -*-
"""Cervello unico di decisione tracciata (16A).

API pura, senza I/O: riceve dati e restituisce decisioni. Le decisioni sono
dizionari serializzabili, consumabili da altri moduli (esecutore, controllo,
gestione, apprendimento).

Decisioni coperte:
- 14B: puo' cambiare anche gestione posizione (BE/trailing/chiusura anticipata),
  ma ogni scelta e' tracciata.
- 15A: ogni ciclo puo' proporre parametri, applicati solo con campione minimo e
  guardrail superati; scrive prima/dopo/perche'.
- 16A: modulo unico che produce decisione tracciata (input -> regola -> azione).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha1
import json
from typing import Any, Mapping

SCHEMA_VERSIONE = 1

# Soglie di default (sovrascrivibili dal contesto/guardrail).
DEFAULT_CAMPIONE_MINIMO = 30
DEFAULT_CONFIDENZA_MINIMA = 0.55
DEFAULT_MAX_POSIZIONI_STESSA_DIREZIONE = 1
DEFAULT_LIMITE_RISCHIO_PERC = 1.0
DEFAULT_LIMITE_DRAWDOWN_PERC = 10.0
DEFAULT_SOGLIA_CHIUSURA_ANTICIPATA = 0.6


def _ts_ora(ts: Any = None) -> str:
    if isinstance(ts, str) and ts.strip():
        return ts
    if isinstance(ts, datetime):
        dt = ts
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _id_decisione(modulo: str, contesto: Mapping[str, Any], ts: str) -> str:
    if contesto.get("id"):
        return str(contesto["id"])
    base = {
        "modulo": modulo,
        "ts": ts,
        "asset": contesto.get("asset"),
        "direzione": contesto.get("direzione"),
        "azione_richiesta": contesto.get("azione_richiesta"),
        "parametro": contesto.get("parametro"),
    }
    impronta = json.dumps(base, sort_keys=True, ensure_ascii=True, default=str)
    return "dec_" + sha1(impronta.encode("utf-8")).hexdigest()[:16]


def _num(valore: Any, default: float | None = None) -> float | None:
    if valore is None or isinstance(valore, bool):
        return default
    try:
        return float(valore)
    except (TypeError, ValueError):
        return default


def _mancanti(contesto: Mapping[str, Any], campi: list[str]) -> list[str]:
    mancanti = []
    for campo in campi:
        valore = contesto.get(campo)
        if valore is None or (isinstance(valore, str) and not valore.strip()):
            mancanti.append(campo)
    return mancanti


def _decisione(
    *,
    modulo: str,
    contesto: Mapping[str, Any],
    input_dati: Mapping[str, Any],
    regola: str,
    azione: str,
    prima: Any = None,
    dopo: Any = None,
    perche: str,
    campione: int | None = None,
    applicata: bool,
    motivo_blocco: str | None = None,
) -> dict[str, Any]:
    ts = _ts_ora(contesto.get("ts"))
    return {
        "schema_versione": SCHEMA_VERSIONE,
        "id": _id_decisione(modulo, contesto, ts),
        "ts": ts,
        "modulo": modulo,
        "contesto": {
            "asset": contesto.get("asset"),
            "direzione": contesto.get("direzione"),
            "timeframe": contesto.get("timeframe"),
            "sessione": contesto.get("sessione"),
        },
        "input": dict(input_dati),
        "regola": regola,
        "azione": azione,
        "prima": prima,
        "dopo": dopo,
        "perche": perche,
        "campione": campione,
        "applicata": bool(applicata),
        "motivo_blocco": motivo_blocco,
    }


def _conta_stessa_direzione(posizioni_aperte: Any, direzione: str | None, asset: str | None) -> int:
    if not isinstance(posizioni_aperte, list) or not direzione:
        return 0
    direzione = str(direzione).upper()
    conta = 0
    for p in posizioni_aperte:
        if not isinstance(p, Mapping):
            continue
        p_dir = str(p.get("direzione") or "").upper()
        if p_dir != direzione:
            continue
        if asset is not None and p.get("asset") not in (None, asset):
            continue
        conta += 1
    return conta


def _conta_direzione_opposta(posizioni_aperte: Any, direzione: str | None, asset: str | None) -> int:
    if not isinstance(posizioni_aperte, list) or not direzione:
        return 0
    direzione = str(direzione).upper()
    opposta = "SELL" if direzione == "BUY" else "BUY" if direzione == "SELL" else None
    if opposta is None:
        return 0
    conta = 0
    for p in posizioni_aperte:
        if not isinstance(p, Mapping):
            continue
        p_dir = str(p.get("direzione") or "").upper()
        if p_dir != opposta:
            continue
        if asset is not None and p.get("asset") not in (None, asset):
            continue
        conta += 1
    return conta


def decidi_apertura(contesto: Mapping[str, Any]) -> dict[str, Any]:
    """Decide se aprire una posizione. Restituisce sempre decisione tracciata."""
    direzione = str(contesto.get("direzione") or "").upper() or None
    asset = contesto.get("asset")
    posizioni_aperte = contesto.get("posizioni_aperte") or []
    confidenza = _num(contesto.get("confidenza"))
    confidenza_min = _num(contesto.get("confidenza_minima"), DEFAULT_CONFIDENZA_MINIMA)
    rischio_perc = _num(contesto.get("rischio_perc"))
    limite_rischio = _num(contesto.get("limite_rischio_perc"), DEFAULT_LIMITE_RISCHIO_PERC)
    drawdown_perc = _num(contesto.get("drawdown_perc"))
    limite_drawdown = _num(contesto.get("limite_drawdown_perc"), DEFAULT_LIMITE_DRAWDOWN_PERC)
    max_stessa_dir = int(_num(contesto.get("max_posizioni_stessa_direzione"), DEFAULT_MAX_POSIZIONI_STESSA_DIREZIONE) or 1)
    campione = _num(contesto.get("campione"))
    campione_int = int(campione) if campione is not None else None

    input_dati = {
        "direzione": direzione,
        "asset": asset,
        "confidenza": confidenza,
        "confidenza_minima": confidenza_min,
        "rischio_perc": rischio_perc,
        "limite_rischio_perc": limite_rischio,
        "drawdown_perc": drawdown_perc,
        "limite_drawdown_perc": limite_drawdown,
        "posizioni_aperte_stessa_direzione": _conta_stessa_direzione(posizioni_aperte, direzione, asset),
        "posizioni_aperte_direzione_opposta": _conta_direzione_opposta(posizioni_aperte, direzione, asset),
        "max_posizioni_stessa_direzione": max_stessa_dir,
        "news_rischio": contesto.get("news_rischio"),
        "sessione_ok": contesto.get("sessione_ok"),
        "challenge_attiva": contesto.get("challenge_attiva"),
    }

    mancanti = _mancanti(contesto, ["asset", "direzione"])
    if confidenza is None:
        mancanti.append("confidenza")
    if rischio_perc is None:
        mancanti.append("rischio_perc")
    if mancanti:
        return _decisione(
            modulo="apertura",
            contesto=contesto,
            input_dati=input_dati,
            regola="blocco_dati_mancanti",
            azione="BLOCCA",
            prima=None,
            dopo=None,
            perche=f"Dati mancanti per decidere apertura: {', '.join(mancanti)}.",
            campione=campione_int,
            applicata=False,
            motivo_blocco="dati_mancanti",
        )

    if drawdown_perc is not None and limite_drawdown is not None and drawdown_perc > limite_drawdown:
        return _decisione(
            modulo="apertura", contesto=contesto, input_dati=input_dati,
            regola="blocco_drawdown",
            azione="BLOCCA", prima=None, dopo=None,
            perche=f"Drawdown {drawdown_perc:.2f}% oltre limite {limite_drawdown:.2f}%.",
            campione=campione_int, applicata=False, motivo_blocco="drawdown_oltre_limite",
        )

    if contesto.get("challenge_attiva") and contesto.get("challenge_bloccata"):
        return _decisione(
            modulo="apertura", contesto=contesto, input_dati=input_dati,
            regola="blocco_challenge",
            azione="BLOCCA", prima=None, dopo=None,
            perche="Challenge attiva in stato bloccato: nessuna nuova apertura.",
            campione=campione_int, applicata=False, motivo_blocco="challenge_bloccata",
        )

    if contesto.get("news_rischio") is True:
        return _decisione(
            modulo="apertura", contesto=contesto, input_dati=input_dati,
            regola="blocco_news",
            azione="BLOCCA", prima=None, dopo=None,
            perche="News ad alto rischio: apertura sospesa.",
            campione=campione_int, applicata=False, motivo_blocco="news_rischio",
        )

    if contesto.get("sessione_ok") is False:
        return _decisione(
            modulo="apertura", contesto=contesto, input_dati=input_dati,
            regola="blocco_sessione",
            azione="BLOCCA", prima=None, dopo=None,
            perche="Sessione non ammessa dalla configurazione.",
            campione=campione_int, applicata=False, motivo_blocco="sessione_non_ammessa",
        )

    if rischio_perc is not None and limite_rischio is not None and rischio_perc > limite_rischio:
        return _decisione(
            modulo="apertura", contesto=contesto, input_dati=input_dati,
            regola="blocco_rischio",
            azione="BLOCCA", prima=None, dopo=None,
            perche=f"Rischio {rischio_perc:.2f}% oltre limite {limite_rischio:.2f}%.",
            campione=campione_int, applicata=False, motivo_blocco="rischio_oltre_limite",
        )

    if confidenza is not None and confidenza_min is not None and confidenza < confidenza_min:
        return _decisione(
            modulo="apertura", contesto=contesto, input_dati=input_dati,
            regola="blocco_confidenza",
            azione="BLOCCA", prima=None, dopo=None,
            perche=f"Confidenza {confidenza:.2f} sotto soglia {confidenza_min:.2f}.",
            campione=campione_int, applicata=False, motivo_blocco="confidenza_bassa",
        )

    stessa_dir = _conta_stessa_direzione(posizioni_aperte, direzione, asset)
    if stessa_dir >= max_stessa_dir:
        return _decisione(
            modulo="apertura", contesto=contesto, input_dati=input_dati,
            regola="blocco_accumulo_stessa_direzione",
            azione="BLOCCA", prima={"posizioni_stessa_direzione": stessa_dir},
            dopo={"posizioni_stessa_direzione": stessa_dir},
            perche=(
                f"Accumulo stessa direzione: {stessa_dir} posizioni {direzione} gia' aperte "
                f"su {asset} (max {max_stessa_dir})."
            ),
            campione=campione_int, applicata=False, motivo_blocco="accumulo_stessa_direzione",
        )

    opposte = _conta_direzione_opposta(posizioni_aperte, direzione, asset)
    if opposte > 0 and contesto.get("blocca_se_oppesta", True):
        return _decisione(
            modulo="apertura", contesto=contesto, input_dati=input_dati,
            regola="blocco_direzione_opposta",
            azione="BLOCCA", prima={"posizioni_direzione_opposta": opposte},
            dopo={"posizioni_direzione_opposta": opposte},
            perche=f"Esiste gia' posizione opposta su {asset}: evito conflitto.",
            campione=campione_int, applicata=False, motivo_blocco="direzione_opposta",
        )

    return _decisione(
        modulo="apertura", contesto=contesto, input_dati=input_dati,
        regola="apertura_consentita",
        azione="APRI", prima=None, dopo={"direzione": direzione, "asset": asset},
        perche="Controlli superati: nessun accumulo, rischio/confidenza entro limiti.",
        campione=campione_int, applicata=True, motivo_blocco=None,
    )

def _progresso_tp(contesto: Mapping[str, Any]) -> float | None:
    progresso = _num(contesto.get("progresso_tp"))
    if progresso is not None:
        return progresso
    entry = _num(contesto.get("entry"))
    tp = _num(contesto.get("tp"))
    prezzo = _num(contesto.get("prezzo_attuale"))
    direzione = str(contesto.get("direzione") or "").upper()
    if None in (entry, tp, prezzo) or not direzione:
        return None
    if direzione == "BUY":
        distanza = tp - entry
        fatto = prezzo - entry
    elif direzione == "SELL":
        distanza = entry - tp
        fatto = entry - prezzo
    else:
        return None
    if distanza == 0:
        return None
    return fatto / distanza


def decidi_gestione(contesto: Mapping[str, Any]) -> dict[str, Any]:
    """Decide gestione posizione (BE/trailing/chiusura anticipata/hold)."""
    direzione = str(contesto.get("direzione") or "").upper() or None
    asset = contesto.get("asset")
    progresso = _progresso_tp(contesto)
    struttura_invalida = bool(contesto.get("struttura_invalida"))
    soglia_anticipata = _num(contesto.get("soglia_chiusura_anticipata"), DEFAULT_SOGLIA_CHIUSURA_ANTICIPATA)
    be_attivo = bool(contesto.get("be_attivo"))
    trailing_attivo = bool(contesto.get("trailing_attivo"))
    stop_profit_attivo = bool(contesto.get("stop_profit_attivo"))
    campione = _num(contesto.get("campione"))
    campione_int = int(campione) if campione is not None else None

    input_dati = {
        "asset": asset,
        "direzione": direzione,
        "progresso_tp": progresso,
        "soglia_chiusura_anticipata": soglia_anticipata,
        "struttura_invalida": struttura_invalida,
        "be_attivo": be_attivo,
        "trailing_attivo": trailing_attivo,
        "stop_profit_attivo": stop_profit_attivo,
        "prezzo_attuale": _num(contesto.get("prezzo_attuale")),
    }

    mancanti = _mancanti(contesto, ["asset", "direzione"])
    if progresso is None:
        mancanti.append("progresso_tp_o_prezzi")
    if mancanti:
        return _decisione(
            modulo="gestione", contesto=contesto, input_dati=input_dati,
            regola="blocco_dati_mancanti",
            azione="HOLD", prima={"stato": "invariato"}, dopo={"stato": "invariato"},
            perche=f"Dati mancanti per gestione: {', '.join(mancanti)}.",
            campione=campione_int, applicata=False, motivo_blocco="dati_mancanti",
        )

    # 14B/16A: chiusura anticipata quando vicino al TP ma struttura invalidata.
    if progresso >= (soglia_anticipata or DEFAULT_SOGLIA_CHIUSURA_ANTICIPATA) and struttura_invalida:
        return _decisione(
            modulo="gestione", contesto=contesto, input_dati=input_dati,
            regola="chiusura_anticipata_vicino_tp_struttura_invalida",
            azione="CHIUDI_ANTICIPATA",
            prima={"posizione": "aperta", "be_attivo": be_attivo, "trailing_attivo": trailing_attivo},
            dopo={"posizione": "chiusa", "motivo": "tp_vicino_struttura_invalida"},
            perche=(
                f"Progresso TP {progresso:.2f} >= {float(soglia_anticipata):.2f} e struttura invalidata: "
                "chiudo prima per proteggere il profitto."
            ),
            campione=campione_int, applicata=True, motivo_blocco=None,
        )

    if progresso >= 1.0:
        return _decisione(
            modulo="gestione", contesto=contesto, input_dati=input_dati,
            regola="tp_raggiunto",
            azione="CHIUDI_TP",
            prima={"posizione": "aperta"},
            dopo={"posizione": "chiusa", "motivo": "tp_raggiunto"},
            perche="Target raggiunto o superato.",
            campione=campione_int, applicata=True, motivo_blocco=None,
        )

    if progresso >= 0.8 and not trailing_attivo:
        return _decisione(
            modulo="gestione", contesto=contesto, input_dati=input_dati,
            regola="attiva_trailing_vicino_tp",
            azione="ATTIVA_TRAILING",
            prima={"trailing_attivo": trailing_attivo, "stop_profit_attivo": stop_profit_attivo},
            dopo={"trailing_attivo": True, "stop_profit_attivo": True},
            perche=f"Progresso TP {progresso:.2f}: attivo trailing/stop profit per proteggere.",
            campione=campione_int, applicata=True, motivo_blocco=None,
        )

    if progresso >= 0.5 and not be_attivo:
        return _decisione(
            modulo="gestione", contesto=contesto, input_dati=input_dati,
            regola="sposta_break_even",
            azione="MUOVI_BE",
            prima={"be_attivo": be_attivo},
            dopo={"be_attivo": True},
            perche=f"Progresso TP {progresso:.2f}: sposto stop a break-even.",
            campione=campione_int, applicata=True, motivo_blocco=None,
        )

    return _decisione(
        modulo="gestione", contesto=contesto, input_dati=input_dati,
        regola="nessuna_azione_gestione",
        azione="HOLD",
        prima={"be_attivo": be_attivo, "trailing_attivo": trailing_attivo},
        dopo={"be_attivo": be_attivo, "trailing_attivo": trailing_attivo},
        perche=f"Progresso TP {progresso:.2f}: nessuna condizione di gestione attiva.",
        campione=campione_int, applicata=True, motivo_blocco=None,
    )


PARAMETRI_AMMESSI = {
    "pausa_dopo_stop",
    "rr_min",
    "distanza_min_pip",
    "attiva",
}


def decidi_parametri(contesto: Mapping[str, Any]) -> dict[str, Any]:
    """Decide modifica parametri (15A). Applica solo con campione minimo."""
    parametro = contesto.get("parametro")
    prima = contesto.get("prima")
    dopo = contesto.get("dopo")
    campione = _num(contesto.get("campione"), 0)
    campione_int = int(campione or 0)
    campione_minimo = int(_num(contesto.get("campione_minimo"), DEFAULT_CAMPIONE_MINIMO) or DEFAULT_CAMPIONE_MINIMO)
    motivo = str(contesto.get("motivo") or "").strip()

    input_dati = {
        "parametro": parametro,
        "prima": prima,
        "dopo_proposto": dopo,
        "campione": campione_int,
        "campione_minimo": campione_minimo,
        "motivo": motivo,
    }

    mancanti = _mancanti(contesto, ["parametro"])
    if "dopo" not in contesto:
        mancanti.append("dopo")
    if mancanti:
        return _decisione(
            modulo="parametri", contesto=contesto, input_dati=input_dati,
            regola="blocco_dati_mancanti",
            azione="BLOCCA", prima=prima, dopo=prima,
            perche=f"Dati mancanti per modifica parametro: {', '.join(mancanti)}.",
            campione=campione_int, applicata=False, motivo_blocco="dati_mancanti",
        )

    if parametro not in PARAMETRI_AMMESSI:
        return _decisione(
            modulo="parametri", contesto=contesto, input_dati=input_dati,
            regola="blocco_parametro_non_ammesso",
            azione="BLOCCA", prima=prima, dopo=prima,
            perche=f"Parametro non ammesso: {parametro!r}.",
            campione=campione_int, applicata=False, motivo_blocco="parametro_non_ammesso",
        )

    if campione_int < campione_minimo:
        return _decisione(
            modulo="parametri", contesto=contesto, input_dati=input_dati,
            regola="blocco_campione_insufficiente",
            azione="BLOCCA", prima=prima, dopo=prima,
            perche=(
                f"Campione insufficiente: {campione_int} < {campione_minimo}; "
                "non modifico il parametro."
            ),
            campione=campione_int, applicata=False, motivo_blocco="campione_insufficiente",
        )

    # Guardrail specifici per parametro (limiti prudenziali).
    if parametro == "rr_min":
        valore = _num(dopo)
        if valore is None or valore < 0.5 or valore > 5.0:
            return _decisione(
                modulo="parametri", contesto=contesto, input_dati=input_dati,
                regola="blocco_guardrail_valore",
                azione="BLOCCA", prima=prima, dopo=prima,
                perche=f"rr_min fuori guardrail prudenziale (0.5..5.0): {dopo!r}.",
                campione=campione_int, applicata=False, motivo_blocco="guardrail_valore",
            )
    if parametro == "distanza_min_pip":
        valore = _num(dopo)
        if valore is None or valore < 0 or valore > 500:
            return _decisione(
                modulo="parametri", contesto=contesto, input_dati=input_dati,
                regola="blocco_guardrail_valore",
                azione="BLOCCA", prima=prima, dopo=prima,
                perche=f"distanza_min_pip fuori guardrail (0..500): {dopo!r}.",
                campione=campione_int, applicata=False, motivo_blocco="guardrail_valore",
            )
    if parametro == "pausa_dopo_stop":
        valore = _num(dopo)
        if valore is None or valore < 0 or valore > 1440:
            return _decisione(
                modulo="parametri", contesto=contesto, input_dati=input_dati,
                regola="blocco_guardrail_valore",
                azione="BLOCCA", prima=prima, dopo=prima,
                perche=f"pausa_dopo_stop fuori guardrail (0..1440 min): {dopo!r}.",
                campione=campione_int, applicata=False, motivo_blocco="guardrail_valore",
            )
    if parametro == "attiva" and not isinstance(dopo, bool):
        return _decisione(
            modulo="parametri", contesto=contesto, input_dati=input_dati,
            regola="blocco_guardrail_valore",
            azione="BLOCCA", prima=prima, dopo=prima,
            perche="attiva deve essere booleano.",
            campione=campione_int, applicata=False, motivo_blocco="guardrail_valore",
        )

    return _decisione(
        modulo="parametri", contesto=contesto, input_dati=input_dati,
        regola="modifica_parametro_applicata",
        azione="APPLICA_PARAMETRO",
        prima=prima,
        dopo=dopo,
        perche=motivo or f"Campione {campione_int} >= {campione_minimo}: modifica prudente applicabile.",
        campione=campione_int, applicata=True, motivo_blocco=None,
    )

def applica_guardrail(decisione: Mapping[str, Any], guardrail: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Applica guardrail a una decisione gia' prodotta.

    Non muta la decisione originale. Ritorna una decisione tracciata con esito
    guardrail (applicata/bloccata) e motivo.
    """
    g = dict(guardrail or {})
    out = json.loads(json.dumps(decisione, default=str))  # copia profonda JSON-safe
    out["guardrail"] = {
        "campione_minimo": g.get("campione_minimo", DEFAULT_CAMPIONE_MINIMO),
        "limite_rischio_perc": g.get("limite_rischio_perc", DEFAULT_LIMITE_RISCHIO_PERC),
    }

    def blocca(motivo: str, regola: str) -> dict[str, Any]:
        out["applicata"] = False
        out["motivo_blocco"] = motivo
        out["regola_guardrail"] = regola
        out["azione_originale"] = out.get("azione")
        out["azione"] = "BLOCCA"
        if out.get("dopo") not in (None, out.get("prima")):
            # non applicare il "dopo" proposto
            out["dopo"] = out.get("prima")
        out["perche"] = f"{out.get('perche', '')} Guardrail: {motivo}.".strip()
        return out

    # dati mancanti
    if out.get("motivo_blocco") == "dati_mancanti":
        return blocca("dati_mancanti", "guardrail_dati_mancanti")
    if g.get("dati_mancanti"):
        return blocca("dati_mancanti", "guardrail_dati_mancanti")

    # campione minimo
    campione_minimo = _num(g.get("campione_minimo"), DEFAULT_CAMPIONE_MINIMO)
    campione = _num(out.get("campione"))
    if campione is not None and campione_minimo is not None and campione < campione_minimo:
        return blocca("campione_insufficiente", "guardrail_campione_minimo")

    # no aumento rischio oltre limite
    limite_rischio = _num(g.get("limite_rischio_perc"), DEFAULT_LIMITE_RISCHIO_PERC)
    rischio_nuovo = _num(g.get("rischio_nuovo_perc"))
    rischio_attuale = _num(g.get("rischio_attuale_perc"))
    # fallback: usa input/dopo della decisione se presenti
    if rischio_nuovo is None:
        rischio_nuovo = _num((out.get("input") or {}).get("rischio_perc"))
        if isinstance(out.get("dopo"), Mapping):
            rischio_nuovo = _num(out["dopo"].get("rischio_perc"), rischio_nuovo)
    if rischio_attuale is None:
        if isinstance(out.get("prima"), Mapping):
            rischio_attuale = _num(out["prima"].get("rischio_perc"))

    if (
        rischio_nuovo is not None
        and limite_rischio is not None
        and rischio_nuovo > limite_rischio
    ):
        return blocca("rischio_oltre_limite", "guardrail_limite_rischio")
    if (
        rischio_nuovo is not None
        and rischio_attuale is not None
        and limite_rischio is not None
        and rischio_nuovo > rischio_attuale
        and rischio_nuovo > limite_rischio
    ):
        return blocca("aumento_rischio_oltre_limite", "guardrail_aumento_rischio")

    # se la decisione era gia' bloccata, resta bloccata (trasparente)
    if not out.get("applicata", False):
        out["regola_guardrail"] = "guardrail_rispetta_blocco_originale"
        return out

    out["regola_guardrail"] = "guardrail_superati"
    out["applicata"] = True
    out["motivo_blocco"] = None
    return out
