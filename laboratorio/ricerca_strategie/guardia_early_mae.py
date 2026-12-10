"""Guardia Early MAE Cut - Pattern 3 (Blocco A, derivato da A18/A2).

Chiude prematuramente trade che mostrano MAE eccessivo nei primi minuti.
Basato su baseline RAW 816: 51.5% perdenti toccano 0.5R MFE prima di perdere;
12.6% perdenti hanno MAE > 0.1R nei primi minuti vs 1% vincenti.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class MAEState:
    """Stato MAE per un trade aperto."""
    max_mae_r: float = 0.0
    tempo_trascorso_sec: int = 0
    early_cut_triggered: bool = False


SOGLIA_MAE_R_DEFAULT = 0.15      # MAE > 15% del rischio iniziale
TEMPO_MAX_SECONDI_DEFAULT = 300  # 5 minuti (300 sec)


def valuta_early_mae(
    *,
    mae_r: float,
    tempo_trascorso_sec: int,
    soglia_mae_r: float = SOGLIA_MAE_R_DEFAULT,
    tempo_max_sec: int = TEMPO_MAX_SECONDI_DEFAULT,
) -> dict[str, Any]:
    """Valuta se attivare early cut per MAE eccessivo.

    Args:
        mae_r: MAE corrente in unità di R (rischio iniziale = 1R)
        tempo_trascorso_sec: secondi dall'apertura
        soglia_mae_r: soglia MAE/R per trigger (default 0.15)
        tempo_max_sec: finestra temporale in secondi (default 300 = 5 min)

    Returns:
        dict con ok (True = non tagliare, False = tagliare), motivo, trigger
    """
    if not isinstance(mae_r, (int, float)):
        return {"ok": True, "motivo": "MAE non disponibile", "trigger": False}
    if not isinstance(tempo_trascorso_sec, (int, float)) or tempo_trascorso_sec < 0:
        return {"ok": True, "motivo": "tempo non valido", "trigger": False}

    # Fuori finestra temporale: non applicare early cut
    if tempo_trascorso_sec > tempo_max_sec:
        return {"ok": True, "motivo": f"fuori finestra early cut ({tempo_trascorso_sec}s > {tempo_max_sec}s)", "trigger": False}

    if mae_r > soglia_mae_r:
        return {
            "ok": False,
            "motivo": f"Early MAE cut: MAE/R {mae_r:.3f} > soglia {soglia_mae_r:.3f} a {tempo_trascorso_sec}s",
            "trigger": True,
            "mae_r": mae_r,
            "soglia": soglia_mae_r,
            "tempo_sec": tempo_trascorso_sec,
        }

    return {"ok": True, "motivo": f"MAE/R {mae_r:.3f} < soglia {soglia_mae_r:.3f}", "trigger": False}


def aggiorna_mae_state(
    state: MAEState,
    prezzo_corrente: float,
    prezzo_apertura: float,
    stop_iniziale: float,
    direzione: str,
    tempo_trascorso_sec: int,
) -> MAEState:
    """Aggiorna stato MAE con prezzo corrente.

    Args:
        state: stato MAE corrente
        prezzo_corrente: prezzo attuale
        prezzo_apertura: prezzo apertura trade
        stop_iniziale: stop loss iniziale
        direzione: "buy" o "sell"
        tempo_trascorso_sec: secondi dall'apertura

    Returns:
        Nuovo MAEState aggiornato
    """
    if direzione.lower() == "buy":
        mae_prezzo = max(0.0, prezzo_apertura - prezzo_corrente)
    else:
        mae_prezzo = max(0.0, prezzo_corrente - prezzo_apertura)

    rischio_iniziale = abs(prezzo_apertura - stop_iniziale)
    if rischio_iniziale <= 0:
        return state

    mae_r = mae_prezzo / rischio_iniziale
    nuovo_mae = max(state.max_mae_r, mae_r)

    return MAEState(
        max_mae_r=nuovo_mae,
        tempo_trascorso_sec=tempo_trascorso_sec,
        early_cut_triggered=state.early_cut_triggered or (mae_r > SOGLIA_MAE_R_DEFAULT and tempo_trascorso_sec <= TEMPO_MAX_SECONDI_DEFAULT),
    )


def calcola_statistiche_early_cut(
    trades: list[dict],
    soglia_mae_r: float = SOGLIA_MAE_R_DEFAULT,
    tempo_max_sec: int = TEMPO_MAX_SECONDI_DEFAULT,
) -> dict[str, Any]:
    """Calcola statistiche early cut su storico trade (richiede dati MAE per minuto).

    Args:
        trades: lista trade con campi mae_r, tempo_chiusura_sec, profit
        soglia_mae_r: soglia MAE/R
        tempo_max_sec: finestra temporale

    Returns:
        dict con statistiche early cut
    """
    if not trades:
        return {"N": 0, "triggered": 0, "salvati_R": 0.0, "falsi_positivi": 0}

    triggered = [t for t in trades if t.get("mae_r", 0) > soglia_mae_r and t.get("tempo_primi_minuti", 0) <= tempo_max_sec]
    salvati = [t for t in triggered if t.get("profit", 0) < 0]
    falsi_positivi = [t for t in triggered if t.get("profit", 0) > 0]

    return {
        "N_totali": len(trades),
        "triggered": len(triggered),
        "pct_triggered": round(100.0 * len(triggered) / len(trades), 2) if trades else 0.0,
        "salvati_perdenti": len(salvati),
        "falsi_positivi_vincenti": len(falsi_positivi),
        "pct_falsi_positivi": round(100.0 * len(falsi_positivi) / len(triggered), 2) if triggered else 0.0,
        "R_medio_salvato": round(sum(-t.get("profit", 0) for t in salvati) / len(salvati), 4) if salvati else 0.0,
    }
