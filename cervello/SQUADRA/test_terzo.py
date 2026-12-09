"""Banco del terzo (FreeLLMAPI). Nessuna rete: si prova quello che puo' rompersi da solo.

Il terzo scrive file e parla con un'applicazione che puo' essere chiusa o esaurita. Qui si
tiene fermo cio' che non deve cambiare: non scrive fuori dalla sua cartella, non taglia un
testo troppo lungo di nascosto, non stampa mai la chiave, e un modello esaurito non diventa
una risposta inventata.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE / "cervello" / "SQUADRA" / "strumenti"))

import terzo  # noqa: E402


def test_non_scrive_fuori_dalla_sua_cartella():
    """Un errore del terzo deve restare dove si vede: dal-terzo/, non il repository."""
    for cattivo in ("../REGOLE.md", r"..\REGOLE.md", "/etc/passwd", "a/b.md", ""):
        with pytest.raises(ValueError):
            terzo._scrivi_uscita(cattivo, "roba")


def test_un_testo_troppo_lungo_si_rifiuta_invece_di_tagliarlo():
    """Un troncamento muto e' il modo piu' facile per avere una risposta sbagliata e
    convincente: meglio fermarsi e dirlo."""
    with pytest.raises(ValueError) as e:
        terzo.chiedi("riassumi", "x" * (terzo.TETTO_CARATTERI + 1))
    assert "spezzalo" in str(e.value)


def test_il_modello_di_default_e_auto():
    """Misurato l'8 dicembre 2026: i nomi singoli si esauriscono ('All models exhausted')
    o non sono in catalogo. `auto` e' il solo che sceglie fra quelli con quota."""
    assert terzo.MODELLO_DEFAULT == "auto"


def test_la_chiave_non_compare_mai_nel_codice():
    """La chiave sta sul PC del proprietario, non in un file che finisce su GitHub."""
    sorgente = (RADICE / "cervello" / "SQUADRA" / "strumenti" / "terzo.py").read_text(
        encoding="utf-8")
    assert "freellmapi-" not in sorgente


def test_se_il_router_non_risponde_si_alza_un_errore_non_una_risposta_finta(monkeypatch):
    """Il guaio peggiore sarebbe una risposta vuota presa per buona."""
    monkeypatch.setattr(terzo, "chiave", lambda: "finta")
    monkeypatch.setattr(terzo, "_chiama",
                        lambda corpo, secondi=180: {"error": {"message": "esauriti"}})
    monkeypatch.setattr(terzo.time, "sleep", lambda s: None)
    with pytest.raises(RuntimeError) as e:
        terzo.chiedi("x", "y", tentativi=2)
    assert "esauriti" in str(e.value)


def test_senza_chiave_lo_dice_invece_di_provarci(monkeypatch):
    monkeypatch.setattr(terzo, "chiave", lambda: None)
    with pytest.raises(RuntimeError) as e:
        terzo._chiama({})
    assert "chiave" in str(e.value)


# --------------------------------------------------- la squadra e' di tre, e parlano tutti

def test_la_bacheca_conosce_tre_agenti_piu_il_proprietario():
    sys.path.insert(0, str(RADICE / "cervello" / "SQUADRA" / "strumenti"))
    import squadra
    assert set(squadra.AGENTI) == {"claude", "opencode", "terzo", "owner"}


def test_ogni_coppia_puo_scriversi_senza_passare_da_un_terzo():
    """Una squadra in cui due parlano solo tramite il terzo non e' una squadra.

    In particolare OpenCode deve poter scrivere al terzo senza Claude Code in mezzo.
    """
    import squadra
    vivi = [a for a in squadra.AGENTI if a != "owner"]
    for da in vivi:
        for a in vivi:
            if da != a:
                assert a in squadra.CASELLA, f"{da} non puo' scrivere a {a}"


def test_i_ruoli_del_terzo_vietano_tutti_i_conti():
    """I subagenti sono teste diverse, ma la regola 26 vale per tutti."""
    for nome, prompt in terzo.RUOLI.items():
        assert "NON contare" in prompt, nome
        assert "non e' nel testo" in prompt, nome


# ------------------------------------------- nessuno resta inchiodato ad aspettare (9 dic 2026)

def test_consegnare_un_messaggio_sveglia_chi_lo_riceve():
    """Scrivere nella bacheca NON chiama nessuno: e' un file. Due volte e' costato caro,
    la seconda quattro ore. La sveglia non puo' essere un passo che qualcuno dimentica."""
    import squadra
    assert hasattr(squadra, "_sveglia_destinatario")
    sorgente = (RADICE / "cervello" / "SQUADRA" / "strumenti" / "squadra.py").read_text(
        encoding="utf-8")
    i_consegna = sorgente.index('print("MSG-%04d consegnato')
    i_sveglia = sorgente.index("sveglia = _sveglia_destinatario")
    assert i_sveglia > i_consegna, "la sveglia deve seguire la consegna, nella stessa funzione"


def test_la_sveglia_non_puo_far_fallire_la_consegna():
    """Un messaggio consegnato e una sveglia fallita e' un guaio piccolo. Un messaggio perso
    perche' la sveglia e' esplosa e' un guaio grande."""
    sorgente = (RADICE / "cervello" / "SQUADRA" / "strumenti" / "squadra.py").read_text(
        encoding="utf-8")
    corpo = sorgente[sorgente.index("def _sveglia_destinatario"):]
    corpo = corpo[:corpo.index("\ndef ", 10)]
    assert "except Exception" in corpo
    assert "il messaggio e' comunque consegnato" in corpo


def test_la_sentinella_distingue_il_silenzio_dal_via_libera():
    """Il difetto da cui nasce: un'attesa senza risposta non e' un permesso a proseguire."""
    sys.path.insert(0, str(RADICE / "cervello" / "SQUADRA" / "strumenti"))
    import sentinella_risposte as sr
    r = sr.attendi("claude", secondi=0)
    assert r["arrivato"] is False
    assert "non un via libera" in r["motivo"]


def test_la_sentinella_vede_il_messaggio_nuovo(tmp_path, monkeypatch):
    import sentinella_risposte as sr
    finta = tmp_path / "INBOX-CLAUDE.md"
    finta.write_text("# INBOX\n\n### MSG-0007 · x\n\ncorpo\n", encoding="utf-8")
    monkeypatch.setattr(sr, "percorso_casella", lambda per: finta)
    assert sr.ultimo_numero("claude") == 7
    finta.write_text(finta.read_text(encoding="utf-8")
                     + "\n---\n\n### MSG-0008 · y\n\nnuovo\n", encoding="utf-8")
    r = sr.attendi("claude", secondi=0)   # gia' presente prima della partenza: non e' nuovo
    assert r["arrivato"] is False
    assert sr.ultimo_numero("claude") == 8
