"""SEGNALATO dal proprietario (2 dicembre 2026, notte): FBL_CHIUSURA_AUTOMATICA viveva solo
come variabile d'ambiente del sistema, senza nessun interruttore nel pannello Bot automatico -
l'allineamento stop loss e la chiusura per rottura struttura venivano calcolati ma mai inviati
per davvero. Richiesto: un interruttore vero, ACCESO di default. Nessuna prova usa la rete:
env_da_impostazioni_py() e' una funzione pura.

ESTESO il 4 dicembre 2026: quell'unico interruttore comandava INSIEME la chiusura anticipata
e lo spostamento degli stop (post_modify era bloccato da FBL_CHIUSURA_AUTOMATICA). Ora il
pannello ha DUE campi distinti, letti qui come il primo: generale.chiusuraAutomatica (chiusura
anticipata) e generale.breakEvenTrailing (break-even/trailing/allineamento stop), entrambi
accesi di default e ognuno spento solo dal proprio false.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import controllo_posizioni_loop as cpl  # noqa: E402


def test_senza_impostazioni_salvate_resta_acceso_di_default():
    env = cpl.env_da_impostazioni_py(None, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_pannello_vuoto_resta_acceso_di_default():
    env = cpl.env_da_impostazioni_py({"generale": {}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_salvataggio_vecchio_senza_la_chiave_resta_acceso():
    """Un pannello salvato prima che esistesse questo interruttore non deve spegnerlo."""
    env = cpl.env_da_impostazioni_py({"generale": {"tettoAsset": 5, "rrMinimo": 1.5}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_spento_esplicito_nel_pannello_spegne_davvero():
    env = cpl.env_da_impostazioni_py({"generale": {"chiusuraAutomatica": False}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "0"


def test_acceso_esplicito_nel_pannello_resta_acceso():
    env = cpl.env_da_impostazioni_py({"generale": {"chiusuraAutomatica": True}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_leggi_impostazioni_bot_torna_none_se_il_ponte_non_risponde():
    assert cpl.leggi_impostazioni_bot(bridge="http://127.0.0.1:1", timeout=1) is None

# ===================== DUE INTERRUTTORI, NON UNO =====================
# MISURATO (3 dicembre 2026): un solo interruttore accendeva insieme la chiusura anticipata
# e lo spostamento degli stop (break-even/trailing/allineamento), perche' post_modify era
# bloccato da FBL_CHIUSURA_AUTOMATICA. Cura del 4 dicembre 2026: due campi distinti nel
# pannello, letti qui come gia' si leggeva il primo.

def test_secondo_interruttore_acceso_di_default_come_il_primo():
    """general.chiusuraAutomatica e generale.breakEvenTrailing sono due campi distinti,
    entrambi accesi quando il pannello non ha mai salvato nulla."""
    env = cpl.env_da_impostazioni_py(None, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"
    assert env["FBL_STOP_AUTOMATICO"] == "1"


def test_secondo_interruttore_acceso_con_pannello_vuoto():
    env = cpl.env_da_impostazioni_py({"generale": {}}, {})
    assert env["FBL_STOP_AUTOMATICO"] == "1"
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"


def test_salvataggio_vecchio_senza_il_secondo_interruttore_lo_lascia_acceso():
    """Un pannello salvato prima che esistesse il campo breakEvenTrailing non deve spegnerlo
    per assenza, come giÃ  per chiusuraAutomatica."""
    env = cpl.env_da_impostazioni_py({"generale": {"tettoAsset": 5, "rrMinimo": 1.5}}, {})
    assert env["FBL_STOP_AUTOMATICO"] == "1"


def test_spento_solo_il_secondo_interruttore_lascia_accesa_la_chiusura():
    env = cpl.env_da_impostazioni_py({"generale": {"breakEvenTrailing": False}}, {})
    assert env["FBL_STOP_AUTOMATICO"] == "0"
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1", "spegnere gli stop non deve spegnere la chiusura"


def test_spenta_solo_la_chiusura_lascia_accesi_gli_stop():
    env = cpl.env_da_impostazioni_py({"generale": {"chiusuraAutomatica": False}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "0"
    assert env["FBL_STOP_AUTOMATICO"] == "1", "spegnere la chiusura non deve spegnere gli stop"


def test_entrambi_accesi_esplicitamente_nel_pannello():
    env = cpl.env_da_impostazioni_py(
        {"generale": {"chiusuraAutomatica": True, "breakEvenTrailing": True}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "1"
    assert env["FBL_STOP_AUTOMATICO"] == "1"


def test_entrambi_spenti_esplicitamente_nel_pannello():
    env = cpl.env_da_impostazioni_py(
        {"generale": {"chiusuraAutomatica": False, "breakEvenTrailing": False}}, {})
    assert env["FBL_CHIUSURA_AUTOMATICA"] == "0"
    assert env["FBL_STOP_AUTOMATICO"] == "0"


def test_le_variabili_di_base_non_vengono_perse():
    """Il modulo del loop aggiunge i suoi due interruttori a quelli gia' presenti: il resto
    dell'ambiente (FBL_FINESTRA_CANDELE, PATH, ...) deve restare intatto."""
    base = {"PATH": "C:\\qualcosa", "FBL_FINESTRA_CANDELE": "20"}
    env = cpl.env_da_impostazioni_py(None, base)
    assert env["PATH"] == base["PATH"] and env["FBL_FINESTRA_CANDELE"] == "20"
    assert len(env) == len(base) + 2
