# -*- coding: utf-8 -*-
"""Test comportamentali di strumenti/squadra.py.

Misurano il comportamento (stato della board, contenuto delle caselle, exit code),
non la presenza di stringhe nel sorgente. Ogni test lavora su una copia temporanea
della board: i file veri non vengono toccati.

    python cervello/SQUADRA/test_squadra.py
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

QUI = Path(__file__).resolve().parent
STRUMENTO = QUI / "strumenti" / "squadra.py"
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))
from test_squadra_fixture import board as board_fittizia


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="squadra_test_"))
        # BOARD SINTETICA, fissa: il banco non legge (e non dipende da) la board vera.
        # Misurato il 9 dicembre 2026: con la board vera copiata, P0-1 risultava in_corso e i test
        # che devono prenderlo fallivano — il collaudo si rompeva ogni volta che cambiava lo
        # stato reale, senza che il codice avesse un difetto.
        (self.tmp / "BOARD.json").write_text(
            json.dumps(board_fittizia(), ensure_ascii=False, indent=2), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def esegui(self, *argomenti):
        ambiente = dict(os.environ)
        # Il figlio deve parlare UTF-8 anche su console Windows (cp1252), altrimenti
        # gli accenti diventano byte non decodificabili e il test misura la console,
        # non lo strumento.
        ambiente["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, str(STRUMENTO), "--radice", str(self.tmp)] + list(argomenti),
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=ambiente,
        )

    def board(self):
        return json.loads((self.tmp / "BOARD.json").read_text(encoding="utf-8"))

    def task(self, id_task):
        for t in self.board()["task"]:
            if t["id"] == id_task:
                return t
        raise AssertionError("task %s assente" % id_task)


class TestBoard(Base):
    def test_bacheca_elenca_tutti_i_task(self):
        esito = self.esegui("bacheca")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        testo = (self.tmp / "BACHECA.md").read_text(encoding="utf-8")
        for t in self.board()["task"]:
            self.assertIn("| %s |" % t["id"], testo)
        self.assertIn("P0 — primi 30 giorni", testo)

    def test_stato_mostra_owner_leggibile(self):
        esito = self.esegui("stato")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertIn("P0-7", esito.stdout)
        self.assertIn("OC", esito.stdout)

    def test_prossimo_salta_task_gia_in_corso(self):
        # P0-7 e' in_corso da opencode: per opencode il prossimo deve essere un altro
        esito = self.esegui("prossimo", "--per", "opencode")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertNotIn("P0-7 ·", esito.stdout)
        self.assertIn("P0-1", esito.stdout)


class TestPrenotazione(Base):
    def test_prendi_assegna_owner_e_stato(self):
        esito = self.esegui("prendi", "--id", "P0-1", "--per", "claude")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        t = self.task("P0-1")
        self.assertEqual(t["owner"], "claude")
        self.assertEqual(t["stato"], "in_corso")
        self.assertIsNotNone(t["iniziato_utc"])

    def test_non_si_prende_un_task_di_un_altro(self):
        self.esegui("prendi", "--id", "P0-1", "--per", "claude")
        esito = self.esegui("prendi", "--id", "P0-1", "--per", "opencode")
        self.assertEqual(esito.returncode, 2)
        self.assertIn("già in_corso", esito.stderr)
        t = self.task("P0-1")
        self.assertEqual(t["owner"], "claude")
        self.assertEqual(t["stato"], "in_corso")

    def test_dipendenza_non_soddisfatta_blocca(self):
        esito = self.esegui("prendi", "--id", "P0-2", "--per", "claude")
        self.assertEqual(esito.returncode, 2)
        self.assertIn("dipende da", esito.stderr)
        self.assertEqual(self.task("P0-2")["stato"], "da_fare")

    def test_dopo_la_dipendenza_si_puo_prendere(self):
        self.esegui("prendi", "--id", "P0-1", "--per", "claude")
        self.esegui(
            "chiudi", "--id", "P0-1", "--per", "claude",
            "--esito", "report pronto", "--test", "python test.py -> 5/5",
            "--misura-prima", "0 trade classificati", "--misura-dopo", "154 trade classificati",
        )
        esito = self.esegui("prendi", "--id", "P0-2", "--per", "claude")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertEqual(self.task("P0-2")["stato"], "in_corso")

    def test_owner_inventato_rifiutato(self):
        esito = self.esegui("prendi", "--id", "P0-1", "--per", "gpt")
        self.assertEqual(esito.returncode, 2)
        self.assertIn("non valido", esito.stderr)


class TestChiusura(Base):
    def test_chiusura_senza_numeri_rifiutata(self):
        self.esegui("prendi", "--id", "P0-1", "--per", "opencode")
        esito = self.esegui("chiudi", "--id", "P0-1", "--per", "opencode", "--esito", "fatto")
        self.assertEqual(esito.returncode, 2)
        self.assertIn("mancano", esito.stderr)
        self.assertEqual(self.task("P0-1")["stato"], "in_corso")

    def test_chiusura_completa_registra_misure(self):
        self.esegui("prendi", "--id", "P0-1", "--per", "opencode")
        esito = self.esegui(
            "chiudi", "--id", "P0-1", "--per", "opencode",
            "--esito", "report per sessione", "--test", "python test_esiti.py -> 12/12",
            "--misura-prima", "WR 36.36%", "--misura-dopo", "WR 36.36% per sessione",
        )
        self.assertEqual(esito.returncode, 0, esito.stderr)
        t = self.task("P0-1")
        self.assertEqual(t["stato"], "fatto")
        self.assertEqual(t["misura_prima"], "WR 36.36%")
        self.assertEqual(t["test"], "python test_esiti.py -> 12/12")
        self.assertIsNotNone(t["chiuso_utc"])

    def test_chiusura_da_agente_sbagliato_rifiutata(self):
        self.esegui("prendi", "--id", "P0-1", "--per", "claude")
        esito = self.esegui(
            "chiudi", "--id", "P0-1", "--per", "opencode",
            "--esito", "x", "--test", "y", "--misura-prima", "a", "--misura-dopo", "b",
        )
        self.assertEqual(esito.returncode, 2)
        self.assertIn("non di opencode", esito.stderr)

    def test_blocco_richiede_motivo(self):
        esito = self.esegui("sblocca", "--id", "P0-2", "--motivo", "  ")
        self.assertEqual(esito.returncode, 2)
        esito = self.esegui("sblocca", "--id", "P0-2", "--motivo", "manca il feed /news")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        t = self.task("P0-2")
        self.assertEqual(t["stato"], "bloccato")
        self.assertEqual(t["blocco"], "manca il feed /news")


class TestMessaggi(Base):
    def _testo(self):
        return "1) FATTO: creato report\n2) TEST: 5/5\n3) SERVE DA TE: leggi il report\n4) RISCHI: nessuno"

    def test_messaggio_senza_punti_obbligatori_rifiutato(self):
        esito = self.esegui(
            "messaggio", "--da", "opencode", "--a", "claude", "--task", "P0-1",
            "--testo", "ciao, fatto",
        )
        self.assertEqual(esito.returncode, 2)
        self.assertIn("punti obbligatori", esito.stderr)

    def test_messaggio_valido_finisce_nella_casella_giusta(self):
        esito = self.esegui(
            "messaggio", "--da", "opencode", "--a", "claude", "--task", "P0-1",
            "--testo", self._testo(),
        )
        self.assertEqual(esito.returncode, 0, esito.stderr)
        inbox = (self.tmp / "INBOX-CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("MSG-0001", inbox)
        self.assertIn("opencode -> claude", inbox)
        self.assertIn("SERVE DA TE", inbox)
        self.assertFalse((self.tmp / "INBOX-OPENCODE.md").exists())

    def test_numerazione_progressiva(self):
        for _ in range(3):
            self.esegui(
                "messaggio", "--da", "opencode", "--a", "claude", "--testo", self._testo()
            )
        inbox = (self.tmp / "INBOX-CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("MSG-0003", inbox)

    def test_leggi_archivia_e_lascia_traccia_nel_log(self):
        self.esegui(
            "messaggio", "--da", "claude", "--a", "opencode", "--task", "P0-3",
            "--testo", self._testo(),
        )
        esito = self.esegui("leggi", "--per", "opencode", "--archivia")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertIn("MSG-0001", esito.stdout)
        inbox = (self.tmp / "INBOX-OPENCODE.md").read_text(encoding="utf-8")
        self.assertNotIn("MSG-0001", inbox)
        log = (self.tmp / "LOG.md").read_text(encoding="utf-8")
        self.assertIn("INBOX-OPENCODE archiviata", log)

    def test_messaggio_a_se_stessi_rifiutato(self):
        esito = self.esegui(
            "messaggio", "--da", "claude", "--a", "claude", "--testo", self._testo()
        )
        self.assertEqual(esito.returncode, 2)

    def test_task_inesistente_rifiutato(self):
        esito = self.esegui(
            "messaggio", "--da", "opencode", "--a", "claude", "--task", "P9-9",
            "--testo", self._testo(),
        )
        self.assertEqual(esito.returncode, 2)
        self.assertIn("inesistente", esito.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
