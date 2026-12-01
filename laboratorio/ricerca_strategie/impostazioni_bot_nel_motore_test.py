"""Le impostazioni salvate dal pannello (tetto per asset, tetto giornaliero, RR minimo,
rischio %) devono arrivare al motore che apre gli ordini demo, non restare solo nel pannello.

MISURATO (1 dicembre 2026): esecutore_demo_loop.py usava SOLO valori fissi nell'ambiente;
le scelte del proprietario nel pannello bot non arrivavano mai qui. Nessuna prova usa la
rete: env_da_impostazioni() e' una funzione pura.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import esecutore_demo_loop as edl  # noqa: E402


def test_senza_impostazioni_salvate_l_ambiente_di_base_non_cambia():
    base = {"FBL_MAX_ORDINI_GIORNO": "500", "FBL_MAX_POSIZIONI_PER_ASSET": "5"}
    assert edl.env_da_impostazioni(None, base) == base
    assert edl.env_da_impostazioni({}, base) == base


def test_tetto_asset_e_giornaliero_e_rr_vengono_applicati():
    base = {"FBL_MAX_ORDINI_GIORNO": "500", "FBL_MAX_POSIZIONI_PER_ASSET": "5"}
    dati = {"generale": {"tettoAsset": 3, "tettoGiornaliero": 0, "rrMinimo": 1.8, "rischioPct": 1.0}}
    env = edl.env_da_impostazioni(dati, base)
    assert env["FBL_MAX_POSIZIONI_PER_ASSET"] == "3"
    assert env["FBL_MAX_ORDINI_GIORNO"] == "0"  # 0 = nessun tetto (regola del proprietario)
    assert env["FBL_RR_MIN"] == "1.8"
    assert env["FBL_RISCHIO_FRAZIONE"] == "0.01"


def test_campi_mancanti_nel_pannello_non_toccano_quel_singolo_valore():
    base = {"FBL_MAX_ORDINI_GIORNO": "500", "FBL_MAX_POSIZIONI_PER_ASSET": "5"}
    env = edl.env_da_impostazioni({"generale": {"tettoAsset": 2}}, base)
    assert env["FBL_MAX_POSIZIONI_PER_ASSET"] == "2"
    assert env["FBL_MAX_ORDINI_GIORNO"] == "500"  # non presente nel pannello: resta il base


def test_leggi_impostazioni_bot_torna_none_se_il_ponte_non_risponde():
    assert edl.leggi_impostazioni_bot(bridge="http://127.0.0.1:1", timeout=1) is None


# MISURATO (1 dicembre 2026, sera): "verifica che il bot automatico sia attivo" - il campo
# 'master' del pannello non spegneva mai davvero il motore che apre gli ordini: FBL_ORDINI_DEMO
# restava '1' fisso in main(), qualunque fosse l'interruttore. Queste prove misurano la cura.

def test_master_spento_disattiva_davvero_l_invio_ordini():
    base = {"FBL_ORDINI_DEMO": "1", "FBL_MAX_ORDINI_GIORNO": "500"}
    env = edl.env_da_impostazioni({"master": False, "generale": {}}, base)
    assert env["FBL_ORDINI_DEMO"] == "0", "master=false deve spegnere l'invio ordini, non solo il pannello"


def test_master_acceso_lascia_l_invio_ordini_attivo():
    base = {"FBL_ORDINI_DEMO": "1", "FBL_MAX_ORDINI_GIORNO": "500"}
    env = edl.env_da_impostazioni({"master": True, "generale": {}}, base)
    assert env["FBL_ORDINI_DEMO"] == "1"


def test_master_assente_dal_pannello_non_tocca_l_invio_ordini():
    """Nessuna regressione per chi ha salvato impostazioni prima che esistesse 'master' qui."""
    base = {"FBL_ORDINI_DEMO": "1", "FBL_MAX_ORDINI_GIORNO": "500"}
    env = edl.env_da_impostazioni({"generale": {"tettoAsset": 2}}, base)
    assert env["FBL_ORDINI_DEMO"] == "1"
