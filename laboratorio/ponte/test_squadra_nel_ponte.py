"""La rotta /squadra/stato: dice chi lavora al progetto, e non puo' fare altro.

Il proprietario l'ha chiesta l'8 dicembre 2026 quando il terzo e' entrato nella squadra. Il
rischio da tenere fermo non e' che risponda male: e' che un giorno qualcuno ci attacchi la
possibilita' di comandare qualcosa. Qui si misura che resti di sola lettura e che nessuno dei
tre nomi della squadra possa passare la guardia degli apritori.
"""
from __future__ import annotations

import re
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
PONTE = RADICE / "installer_build" / "build" / "bridge.py"
SORGENTE = PONTE.read_text(encoding="utf-8", errors="replace")


def _corpo_della_rotta() -> str:
    i = SORGENTE.index('@app.get("/squadra/stato")')
    j = SORGENTE.index("def _challenge_health_snapshot", i)
    return SORGENTE[i:j]


def test_la_rotta_esiste_ed_e_una_get():
    assert '@app.get("/squadra/stato")' in SORGENTE
    assert '@app.post("/squadra' not in SORGENTE


def test_la_rotta_non_puo_mandare_ordini():
    """Sola lettura, e si vede dal codice: niente order_send, niente scritture, niente lock."""
    corpo = _corpo_della_rotta()
    for vietato in ("order_send", "position_close", "mt5.order", "subprocess", "os.system",
                    "os.remove", "shutil", ".write(", "json.dump"):
        assert vietato not in corpo, f"la rotta della squadra non deve contenere {vietato!r}"
    # Legge il file di configurazione del terzo: la lettura va bene, la scrittura no.
    modi_di_scrittura = [chr(34) + m + chr(34) for m in ("w", "a", "w+", "r+")]
    modi_di_scrittura += [chr(39) + m + chr(39) for m in ("w", "a", "w+", "r+")]
    for modo in modi_di_scrittura:
        assert modo not in corpo, "la rotta non deve aprire niente in scrittura"


def test_i_nomi_della_squadra_non_possono_aprire_posizioni():
    """Il terzo e' un lettore. Se un giorno qualcosa firmasse un ordine col suo nome, la
    guardia dell'apritore unico deve rifiutarlo."""
    m = re.search(r'grezzo = "([^"]+)"', SORGENTE)
    assert m, "non trovo la lista di rifiuto degli apritori"
    bloccati = m.group(1).split(",")
    assert "FBL-Terzo" in bloccati
    assert "FBL-Squadra" in bloccati


def test_la_lista_resta_di_rifiuto_non_di_permesso():
    """Regola 16: girarla in lista di permesso zittirebbe l'app del proprietario."""
    m = re.search(r'grezzo = "([^"]+)"', SORGENTE)
    bloccati = m.group(1).split(",")
    for passa in ("FBL-Demo", "Manuale"):
        assert passa not in bloccati, f"{passa} viene dall'app e non va bloccato"
