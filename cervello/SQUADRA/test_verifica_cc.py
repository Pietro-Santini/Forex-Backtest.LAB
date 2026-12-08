# -*- coding: utf-8 -*-
"""Banco della SECONDA VERIFICA (REGOLE.md §2.2): comandi `verifica` e `riapri`.

ISOLATO DI PROPOSITO, e il motivo è una misura: l'8 dicembre 2026 il secondo passaggio ha
trovato che `test_squadra.py` lavora sulla BOARD.json VERA e non su una copia, come la chiusura
di P0-7 dichiarava. Risultato: 6 test su 18 rossi appena P0-1 è passato a `fatto`, e di nuovo
18/18 verdi appena P0-1 è tornato `da_fare`. Un banco che cambia esito perché qualcuno ha
lavorato non misura il codice: misura il calendario.

Qui ogni prova parte da una copia temporanea con una board costruita a mano. La board vera non
viene mai letta né scritta.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

QUI = Path(__file__).resolve().parent
STRUMENTO = QUI / "strumenti" / "squadra.py"


def board_finta() -> dict:
    return {
        "aggiornato_utc": "2026-12-08T00:00:00Z",
        "task": [
            {"id": "T-FATTO", "fase": "P0", "titolo": "chiuso da opencode", "sforzo": "S",
             "giorni": 1, "owner": "opencode", "stato": "fatto", "dipendenze": []},
            {"id": "T-DOPO", "fase": "P0", "titolo": "dipende da T-FATTO", "sforzo": "S",
             "giorni": 1, "owner": "claude", "stato": "da_fare", "dipendenze": ["T-FATTO"]},
            {"id": "T-APERTO", "fase": "P0", "titolo": "ancora da fare", "sforzo": "S",
             "giorni": 1, "owner": "opencode", "stato": "da_fare", "dipendenze": []},
        ],
    }


class BancoVerifica(unittest.TestCase):
    def setUp(self):
        self.cartella = Path(tempfile.mkdtemp(prefix="banco-verifica-"))
        (self.cartella / "strumenti").mkdir()
        shutil.copy2(STRUMENTO, self.cartella / "strumenti" / "squadra.py")
        self.scrivi(board_finta())

    def tearDown(self):
        shutil.rmtree(self.cartella, ignore_errors=True)

    def scrivi(self, board):
        (self.cartella / "BOARD.json").write_text(
            json.dumps(board, ensure_ascii=False, indent=2), encoding="utf-8")

    def board(self):
        return json.loads((self.cartella / "BOARD.json").read_text(encoding="utf-8"))

    def stato(self, ident):
        for t in self.board()["task"]:
            if t["id"] == ident:
                return t
        raise AssertionError("task %s assente" % ident)

    def esegui(self, *argomenti):
        return subprocess.run(
            [sys.executable, "-I", str(STRUMENTO), "--radice", str(self.cartella), *argomenti],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)

    # --- il verdetto che passa -------------------------------------------------
    def test_passato_porta_a_terminato(self):
        r = self.esegui("verifica", "--id", "T-FATTO", "--per", "claude",
                        "--esito", "passato", "--motivo", "18 test su 18 verdi, rieseguiti")
        self.assertEqual(r.returncode, 0, r.stderr)
        t = self.stato("T-FATTO")
        self.assertEqual(t["stato"], "terminato")
        self.assertEqual(t["verificato_da"], "claude")
        self.assertIn("18", t["verifica_motivo"])

    def test_riaperto_torna_da_fare_col_motivo(self):
        r = self.esegui("verifica", "--id", "T-FATTO", "--per", "claude",
                        "--esito", "riaperto", "--motivo", "6 test falliti su 18")
        self.assertEqual(r.returncode, 0, r.stderr)
        t = self.stato("T-FATTO")
        self.assertEqual(t["stato"], "da_fare")
        self.assertEqual(t["riaperto_da"], "claude")
        self.assertIn("6 test falliti", t["motivo_riapertura"])

    # --- le guardie -----------------------------------------------------------
    def test_solo_claude_da_il_verdetto_finale(self):
        r = self.esegui("verifica", "--id", "T-FATTO", "--per", "opencode",
                        "--esito", "passato", "--motivo", "18 su 18")
        self.assertEqual(r.returncode, 2)
        self.assertIn("solo claude", r.stderr)
        self.assertEqual(self.stato("T-FATTO")["stato"], "fatto", "la board non deve cambiare")

    def test_motivo_senza_numeri_rifiutato(self):
        r = self.esegui("verifica", "--id", "T-FATTO", "--per", "claude",
                        "--esito", "riaperto", "--motivo", "non mi convince")
        self.assertEqual(r.returncode, 2)
        self.assertIn("numero", r.stderr)
        self.assertEqual(self.stato("T-FATTO")["stato"], "fatto")

    def test_esito_inventato_rifiutato(self):
        r = self.esegui("verifica", "--id", "T-FATTO", "--per", "claude",
                        "--esito", "quasi", "--motivo", "3 cose")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(self.stato("T-FATTO")["stato"], "fatto")

    def test_non_si_verifica_un_task_non_chiuso(self):
        r = self.esegui("verifica", "--id", "T-APERTO", "--per", "claude",
                        "--esito", "passato", "--motivo", "0 problemi")
        self.assertEqual(r.returncode, 2)
        self.assertIn("da_fare", r.stderr)

    def test_riapri_senza_autorizzazione_owner_rifiutato(self):
        r = self.esegui("riapri", "--id", "T-FATTO", "--per", "claude",
                        "--motivo", "180 MB invece di 87 MB")
        self.assertEqual(r.returncode, 2)
        self.assertIn("OWNER", r.stderr)
        self.assertEqual(self.stato("T-FATTO")["stato"], "fatto")

    def test_riapri_con_autorizzazione_owner_funziona(self):
        r = self.esegui("riapri", "--id", "T-FATTO", "--per", "claude",
                        "--motivo", "180 MB invece di 87 MB", "--autorizzato-owner")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.stato("T-FATTO")["stato"], "da_fare")

    # --- il difetto che si poteva introdurre ----------------------------------
    def test_un_task_terminato_non_blocca_chi_dipende_da_lui(self):
        """`terminato` è PIÙ avanti di `fatto`: chi dipende da lui deve poter partire.

        Senza la riga che accetta anche `terminato` fra le dipendenze soddisfatte, dare il
        verdetto finale a un task bloccherebbe tutti i suoi dipendenti: il contrario di quello
        che la regola serve a ottenere.
        """
        self.esegui("verifica", "--id", "T-FATTO", "--per", "claude",
                    "--esito", "passato", "--motivo", "1 verifica rifatta")
        self.assertEqual(self.stato("T-FATTO")["stato"], "terminato")
        r = self.esegui("prendi", "--id", "T-DOPO", "--per", "claude")
        self.assertEqual(r.returncode, 0, "una dipendenza terminata deve bastare: " + r.stderr)
        self.assertEqual(self.stato("T-DOPO")["stato"], "in_corso")


if __name__ == "__main__":
    unittest.main(verbosity=2)
