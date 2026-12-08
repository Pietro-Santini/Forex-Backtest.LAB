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
