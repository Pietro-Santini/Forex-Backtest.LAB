"""P0-3: il PROFILO di rischio deve vincere sul numero digitato nel pannello.

Regole del proprietario (8 dicembre 2026): conto LIBERO rischio 1%; conto PROP (prop firm
two step standard, no swing) rischio fra 0,5% e 1%.

MISURA PRIMA (8 dicembre 2026): esecutore_demo_loop.env_da_impostazioni() leggeva solo
generale.rischioPct, cioe' la RICHIESTA dell'utente. Un 2% scritto a mano arrivava identico
al motore anche con una challenge attiva, e nessuna variabile diceva in quale regime si
stesse operando.

Nessuna prova usa la rete: env_da_impostazioni() e' una funzione pura.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import esecutore_demo_loop as edl  # noqa: E402

BASE = {"FBL_MAX_ORDINI_GIORNO": "500", "FBL_MAX_POSIZIONI_PER_ASSET": "5"}


def test_senza_blocco_profilo_vale_ancora_il_numero_del_pannello():
    """Controprova: le impostazioni vecchie (senza profilo_rischio) non cambiano."""
    env = edl.env_da_impostazioni({"generale": {"rischioPct": 0.75}}, BASE)
    assert env["FBL_RISCHIO_FRAZIONE"] == "0.0075"
    assert "FBL_PROFILO_RISCHIO" not in env


def test_profilo_prop_riporta_il_rischio_dentro_i_limiti():
    """Il 2% digitato non arriva al motore: il profilo PROP lo riporta a 1%."""
    dati = {
        "generale": {"rischioPct": 2.0},
        "profilo_rischio": {"chiave": "prop", "rischio_chiesto_pct": 2.0,
                            "rischio_applicato_pct": 1.0, "swing_ammesso": False},
    }
    env = edl.env_da_impostazioni(dati, BASE)
    assert env["FBL_RISCHIO_FRAZIONE"] == "0.01", "deve passare l'applicato (1%), non il chiesto (2%)"
    assert env["FBL_PROFILO_RISCHIO"] == "prop"
    assert env["FBL_SWING_AMMESSO"] == "0", "sul profilo PROP lo Swing e' vietato"


def test_profilo_libero_porta_il_rischio_a_uno_per_cento():
    dati = {
        "generale": {"rischioPct": 0.5},
        "profilo_rischio": {"chiave": "libero", "rischio_chiesto_pct": 0.5,
                            "rischio_applicato_pct": 1.0, "swing_ammesso": True},
    }
    env = edl.env_da_impostazioni(dati, BASE)
    assert env["FBL_RISCHIO_FRAZIONE"] == "0.01"
    assert env["FBL_PROFILO_RISCHIO"] == "libero"
    assert "FBL_SWING_AMMESSO" not in env, "sul conto libero lo Swing non si vieta"


def test_un_profilo_senza_numero_non_cancella_il_valore_del_pannello():
    dati = {"generale": {"rischioPct": 0.6}, "profilo_rischio": {"chiave": "prop"}}
    env = edl.env_da_impostazioni(dati, BASE)
    assert env["FBL_RISCHIO_FRAZIONE"] == "0.006"
    assert env["FBL_PROFILO_RISCHIO"] == "prop"
