import json, os, subprocess, sys, tempfile
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
GUARDIA = RADICE / ".claude" / "hooks" / "guardia_git.py"


def esegui(stdin, cwd=None, env_extra=None):
    env = os.environ.copy()
    # La guardia legge CLAUDE_PROJECT_DIR; nei test temp va isolata.
    env.pop("CLAUDE_PROJECT_DIR", None)
    if env_extra:
        env.update(env_extra)
    r = subprocess.run(
        [sys.executable, str(GUARDIA)],
        input=stdin,
        text=True,
        capture_output=True,
        cwd=cwd or str(RADICE),
        env=env,
        timeout=30,
    )
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def test_comando_innocuo_passa():
    code, _ = esegui('{"tool_input":{"command":"git status"}}')
    assert code == 0


def test_push_force_bloccato():
    code, out = esegui('{"tool_input":{"command":"git push --force origin main"}}')
    assert code == 2
    assert "forzati" in out.lower()


def test_reset_hard_bloccato():
    code, out = esegui('{"tool_input":{"command":"git reset --hard HEAD~1"}}')
    assert code == 2
    assert "reset --hard" in out.lower()


def test_push_main_senza_collaudo_verde_blocca():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init"], cwd=d, capture_output=True, check=True)
        code, out = esegui('{"tool_input":{"command":"git push origin main"}}', cwd=d)
    assert code == 2
    assert "collaudo" in out.lower()


def test_prepush_non_main_passa():
    code, _ = esegui("abc123 def456 refs/heads/feature/test def789\n")
    assert code == 0


def test_prepush_main_senza_collaudo_verde_blocca():
    # Modalita' hook git nativo: stesso controllo del push su main.
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init"], cwd=d, capture_output=True, check=True)
        code, out = esegui("abc123 def456 refs/heads/main def789\n", cwd=d)
    assert code == 2
    assert "collaudo" in out.lower()


def test_prepush_main_con_collaudo_verde_recente_passa_fino_a_check_github():
    # Con collaudo locale verde/fresco ma senza origin/main remoto, la guardia
    # non puo' verificare il CACHE_NAME ne' GitHub: deve fermarsi al check GitHub
    # (blocco), NON passare in silenzio. Questo prova che il gancio e' davvero attivo.
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init"], cwd=d, capture_output=True, check=True)
        ris = Path(d) / "laboratorio" / "risultati"
        ris.mkdir(parents=True)
        (ris / "ultimo.md").write_text("OK\nFalliti: 0\n", encoding="utf-8")
        code, out = esegui("abc123 def456 refs/heads/main def789\n", cwd=d)
    # Deve bloccare (o per gh mancante/fallito o per assenza run verde) - MAI exit 0.
    assert code == 2
    assert "github" in out.lower() or "gh" in out.lower() or "collaudo" in out.lower()
