# -*- coding: utf-8 -*-
"""IL BANCO DEL RISVEGLIATORE.

IL DIFETTO CHE CHIUDE (misurato l'8 dicembre 2026): la bacheca della squadra e' un file
passivo. Claude ha scritto sette messaggi a OpenCode (MSG-0015 -> MSG-0021) e OpenCode non ne
ha letto nessuno, perche' scrivere in un file non chiama nessuno e in `squadra.py` non c'e'
una riga su watch, poll, notifica o subprocess. Il processo era vivo: non era rotto, non
veniva svegliato.

Questi test fissano le cose che possono rompersi in silenzio, cioe' quelle che farebbero
tornare la squadra muta senza che nessuno se ne accorga:
  1. i messaggi si riconoscono nella bacheca VERA, non in un formato inventato qui;
  2. non si risveglia due volte sullo stesso messaggio (il segnalibro tiene);
  3. non si risveglia su quello che ha scritto OpenCode stesso (sarebbe un giro infinito);
  4. alla prima accensione non si consegna l'arretrato intero;
  5. se il turno va male il segnalibro NON si muove, cosi' il messaggio non si perde;
  6. il percorso del CLI non e' scritto a mano, perche' contiene il numero di versione.
"""
import io
import json
import os
import re
import sys
import unittest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "cervello", "SQUADRA", "strumenti"))

import risvegliatore as R

BACHECA_VERA = os.path.join(RADICE, "cervello", "SQUADRA", "INBOX-OPENCODE.md")


# NOME con l'underscore davanti di proposito: pytest raccoglie come test ogni funzione che
# comincia per `test`, e questa e' un aiuto, non un test. Chiamandola `testata` pytest provava a
# eseguirla, cercava una fixture `ident` che non esiste e segnava un ERROR a ogni giro - rumore
# che nasconde un rosso vero.
def _testata(ident, da, a, quando="2026-12-08T13:49Z"):
    """Una testata scritta COME la scrive squadra.py, punto mediano compreso."""
    return u"### %s · %s · %s -> %s · task P0-1\n\ncorpo\n\n---\n\n" % (
        ident, quando, da, a)


class RiconoscereIMessaggi(unittest.TestCase):

    def test_riconosce_i_messaggi_nella_bacheca_vera(self):
        """IL TEST CHE CONTA DAVVERO: se il formato della bacheca cambia e qui nessuno se ne
        accorge, il risvegliatore smette di trovare messaggi e la squadra torna muta senza un
        errore. Quindi si legge il file VERO, non un esempio scritto da me.
        """
        self.assertTrue(os.path.exists(BACHECA_VERA), "la bacheca vera non c'e' piu'")
        with io.open(BACHECA_VERA, encoding="utf-8") as f:
            trovati = R.messaggi_per_opencode(f.read())
        self.assertGreaterEqual(len(trovati), 5,
                                "nella bacheca vera ci sono molti messaggi per opencode: se "
                                "qui ne risultano meno di cinque, il riconoscimento e' rotto")
        for m in trovati:
            self.assertRegex(m["id"], r"^MSG-\d+$")

    def test_non_risveglia_su_quello_che_ha_scritto_opencode(self):
        """Un cane che si morde la coda: OC scrive -> si risveglia -> scrive ancora."""
        testo = _testata("MSG-0001", "opencode", "opencode") + _testata("MSG-0002", "claude", "opencode")
        trovati = R.messaggi_per_opencode(testo)
        self.assertEqual([m["id"] for m in trovati], ["MSG-0002"])

    def test_salta_i_messaggi_indirizzati_a_claude(self):
        testo = _testata("MSG-0001", "opencode", "claude") + _testata("MSG-0002", "claude", "opencode")
        self.assertEqual([m["id"] for m in R.messaggi_per_opencode(testo)], ["MSG-0002"])


class IlSegnalibro(unittest.TestCase):

    def test_la_prima_volta_prende_solo_l_ultimo(self):
        """Consegnare ventidue messaggi in un turno non e' svegliare qualcuno, e' sommergerlo."""
        testo = "".join(_testata("MSG-%04d" % i, "claude", "opencode") for i in range(1, 23))
        self.assertEqual([m["id"] for m in R.nuovi(testo, {})], ["MSG-0022"])

    def test_non_risveglia_due_volte_sullo_stesso_messaggio(self):
        testo = _testata("MSG-0001", "claude", "opencode") + _testata("MSG-0002", "claude", "opencode")
        self.assertEqual(R.nuovi(testo, {"ultimo_consegnato": "MSG-0002"}), [])

    def test_consegna_quelli_arrivati_dopo_il_segnalibro(self):
        testo = "".join(_testata("MSG-000%d" % i, "claude", "opencode") for i in (1, 2, 3))
        nuovi = R.nuovi(testo, {"ultimo_consegnato": "MSG-0001"})
        self.assertEqual([m["id"] for m in nuovi], ["MSG-0002", "MSG-0003"])

    def test_un_segnalibro_che_non_esiste_piu_non_rilegge_tutto(self):
        """Bacheca archiviata o ripulita a mano: non si riparte da venti messaggi vecchi."""
        testo = "".join(_testata("MSG-001%d" % i, "claude", "opencode") for i in (1, 2, 3))
        nuovi = R.nuovi(testo, {"ultimo_consegnato": "MSG-0001"})
        self.assertEqual([m["id"] for m in nuovi], ["MSG-0013"])

    def test_bacheca_senza_messaggi_non_risveglia_niente(self):
        self.assertEqual(R.nuovi("# INBOX OPENCODE\n\nniente\n", {}), [])


class QuandoVaMale(unittest.TestCase):

    def setUp(self):
        self.stato_vero = R.STATO
        R.STATO = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "stato_risvegliatore_test.%d.json" % os.getpid())
        self.log_vero = R.LOG
        R.LOG = R.STATO + ".log.md"
        self.inbox_vera = R.INBOX
        R.INBOX = R.STATO + ".inbox.md"
        with io.open(R.INBOX, "w", encoding="utf-8") as f:
            f.write(_testata("MSG-0001", "claude", "opencode"))

    def tearDown(self):
        for p in (R.STATO, R.LOG, R.INBOX):
            try:
                os.remove(p)
            except OSError:
                pass
        R.STATO, R.LOG, R.INBOX = self.stato_vero, self.log_vero, self.inbox_vera

    def test_se_il_turno_va_male_il_segnalibro_non_si_muove(self):
        """IL TEST CHE SALVA UN MESSAGGIO. Se il segnalibro avanzasse anche su un guasto, un
        turno andato male per un motivo passeggero perderebbe quel messaggio per SEMPRE: la
        squadra resterebbe muta e nessuno saprebbe perche'.
        """
        R.risveglia = lambda elenco, cli, prova=False: (False, "guasto finto")
        R.trova_cli = lambda: "finto.exe"
        esito = R.una_volta(verboso=False)
        self.assertEqual(esito, 2, "un guasto deve dare 2, non passare per buono")
        self.assertIsNone(R.leggi_stato().get("ultimo_consegnato"),
                          "il segnalibro si e' mosso su un turno fallito: il messaggio e' perso")

    def test_se_il_turno_va_bene_il_segnalibro_avanza(self):
        R.risveglia = lambda elenco, cli, prova=False: (True, "ricevuto")
        R.trova_cli = lambda: "finto.exe"
        self.assertEqual(R.una_volta(verboso=False), 0)
        self.assertEqual(R.leggi_stato().get("ultimo_consegnato"), "MSG-0001")

    def test_senza_il_cli_lo_dice_invece_di_tacere(self):
        R.trova_cli = lambda: None
        self.assertEqual(R.una_volta(verboso=False), 2)
        with io.open(R.LOG, encoding="utf-8") as f:
            self.assertIn("GUASTO", f.read())

    def test_niente_da_fare_non_e_un_guasto(self):
        R.scrivi_stato({"ultimo_consegnato": "MSG-0001"})
        self.assertEqual(R.una_volta(verboso=False), 1)


class IlCollegamentoAOpenCode(unittest.TestCase):

    def test_il_percorso_del_cli_non_e_scritto_a_mano(self):
        """Il percorso contiene il numero di versione (oggi 2.4.5-x64): scritto a mano, si
        rompe al primo aggiornamento di OpenCode e la squadra torna muta.
        """
        sorgente = os.path.join(RADICE, "cervello", "SQUADRA", "strumenti", "risvegliatore.py")
        with io.open(sorgente, encoding="utf-8") as f:
            righe = f.read().splitlines()
        # Si guarda il CODICE, non i commenti: il numero di versione VA citato nella
        # spiegazione (serve a dire perche' il percorso si cerca), ma non deve finire in una
        # riga che costruisce un percorso. La prima stesura di questo test cercava "2.4.5" in
        # tutto il file e andava rossa sulla propria spiegazione: intento giusto, misura
        # grossolana.
        # Si guardano le righe che COSTRUISCONO un percorso. Il numero di versione va
        # citato nella spiegazione - serve a dire perche' il percorso si cerca invece di
        # scriverlo - e le prime due stesure di questo test andavano rosse sulla propria
        # documentazione: l'intento era giusto, la misura prendeva anche i commenti e i
        # docstring. Quello che non deve succedere e' un percorso con la versione dentro.
        costruiscono = [r for r in righe if "os.path.join" in r or "glob.glob" in r]
        colpevoli = [r for r in costruiscono if re.search(r"\d+\.\d+\.\d+", r)]
        self.assertEqual(colpevoli, [],
                         "versione di OpenCode dentro un percorso: si rompe al primo "
                         "aggiornamento di OpenCode e la squadra torna muta")
        self.assertTrue(any("glob.glob" in r for r in righe),
                        "il CLI va cercato, non indovinato")

    def test_il_cli_esiste_su_questo_pc(self):
        """Misura, non ipotesi: se qui non lo trova, il risvegliatore non puo' funzionare.

        SALTATO DOVE OPENCODE NON E' INSTALLATO (misurato l'8 dicembre 2026). Questo banco
        cerca `opencode-cli.exe`, che esiste sul PC del proprietario e NON sui calcolatori di
        GitHub. Il collaudo in rete cadeva qui a ogni giro - `Falliti: 1`, sempre lo stesso -
        e un segnale rosso per sempre e' un segnale che nessuno guarda piu'; peggio, il
        collaudo verde in rete e' la condizione che `guardia_git.py` chiede per pubblicare su
        `main`. Quindi: dove OpenCode non e' installato il banco si SALTA e dice perche'
        (`skipTest` lo scrive nel risultato, non lo nasconde); sul PC dove la squadra lavora
        davvero misura come prima, perche' la' il CLI mancante vuol dire squadra muta.
        """
        cli = R.trova_cli()
        if cli is None and not os.environ.get("FBL_OPENCODE_CLI"):
            self.skipTest("OpenCode non installato su questa macchina (atteso in rete, "
                          "non sul PC della squadra): nulla da misurare qui")
        self.assertIsNotNone(cli, "opencode-cli.exe non trovato: imposta FBL_OPENCODE_CLI")
        self.assertTrue(os.path.exists(cli))

    def test_la_sveglia_dice_a_opencode_di_rispondere_sulla_bacheca(self):
        """Un turno che non chiede una risposta lascia la squadra muta come prima."""
        testo = R._sveglia([{"id": "MSG-0022"}])
        self.assertIn("MSG-0022", testo)
        self.assertIn("squadra.py", testo)
        self.assertIn("RISPONDI", testo)
        for punto in ("FATTO:", "TEST:", "SERVE DA TE:", "RISCHI:"):
            self.assertIn(punto, testo, "la sveglia non ricorda i punti obbligatori: "
                                        "squadra.py rifiutera' la risposta di OpenCode")


if __name__ == "__main__":
    unittest.main(verbosity=2)


def test_il_tetto_del_turno_e_piu_lungo_del_collaudo_che_racchiude():
    """Il difetto dell'8 dicembre 2026, tenuto fermo.

    Il tetto era 900s e il collaudo (`bash laboratorio/collauda.sh`) dura da solo circa altrettanto:
    chiedere a OpenCode di collaudare dentro quel tetto era impossibile per costruzione, e il turno
    moriva con la riga «turno oltre il tetto di 900s» senza che nessuno avesse sbagliato niente.
    Un tetto piu' corto del lavoro che racchiude non protegge: impedisce, e senza dirlo.
    """
    import risvegliatore as r
    DURATA_COLLAUDO_MISURATA_S = 900
    assert r.TETTO_TURNO_S > DURATA_COLLAUDO_MISURATA_S * 1.5, (
        "il tetto deve lasciare spazio al collaudo PIU' il lavoro di misura dello stesso turno")


# ------------------------------------- una sessione rotta non deve fermare la squadra (9 dic)

def test_riconosce_una_sessione_incompatibile():
    """Misurato il 9 dicembre 2026: la cronologia scritta con un protocollo e riletta con un
    altro faceva morire OGNI turno allo stesso punto, e OpenCode sembrava morto."""
    vero = ("messages[2].reasoning_details: cannot preserve this message field across "
            "protocols; stateful assistant history requires matching provider_metadata")
    assert R._sessione_da_buttare(vero)


def test_non_butta_la_sessione_per_un_errore_qualunque():
    """Buttarla a ogni intoppo vorrebbe dire perdere la memoria del lavoro ogni volta."""
    for innocuo in ("rate limit exceeded", "file non trovato", "timeout della rete",
                    "il test e' fallito", ""):
        assert not R._sessione_da_buttare(innocuo), innocuo


def test_quando_la_butta_lo_scrive():
    """Una sessione sparita senza spiegazione e' peggio di una sessione rotta."""
    with io.open(os.path.join(RADICE, "cervello", "SQUADRA", "strumenti",
                              "risvegliatore.py"), encoding="utf-8") as f:
        sorgente = f.read()
    assert "sessione_buttata" in sorgente
    assert "perche" in sorgente


# ---------------------------------------------------------------------------
# UNA SOLA SESSIONE DI OPENCODE (9 dicembre 2026)
#
# Il proprietario ha visto due sessioni di OpenCode fare le stesse cose in
# contemporanea: collaudi doppi e costo doppio. La causa era che RADICE si ricava da
# __file__, quindi dentro un worktree il risvegliatore leggeva una COPIA SEPARATA di
# stato_risvegliatore.json, non ci trovava nessuna sessione e ne apriva una nuova.
# ---------------------------------------------------------------------------

def test_il_checkout_principale_non_e_un_worktree():
    import risvegliatore as r
    assert r._dentro_un_worktree() is False


def test_un_worktree_e_riconosciuto(tmp_path):
    """In un worktree `.git` e' un FILE che punta altrove, non una cartella."""
    import risvegliatore as r
    finto = tmp_path / "finto-worktree"
    finto.mkdir()
    (finto / ".git").write_text("gitdir: ../.git/worktrees/x\n", encoding="utf-8")
    assert r._dentro_un_worktree(str(finto)) is True


def test_il_risvegliatore_si_rifiuta_dentro_un_worktree(tmp_path, monkeypatch, capsys):
    """main() esce 2 e NON sveglia nessuno: e' il freno alla seconda sessione."""
    import risvegliatore as r
    finto = tmp_path / "finto-worktree"
    finto.mkdir()
    (finto / ".git").write_text("gitdir: ../.git/worktrees/x\n", encoding="utf-8")
    monkeypatch.setattr(r, "RADICE", str(finto))
    assert r.main(["una-volta"]) == 2
    assert "RIFIUTATO" in capsys.readouterr().err
