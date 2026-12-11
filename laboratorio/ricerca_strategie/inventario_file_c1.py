from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "inventario-file-c1-1"
ROOT_DEFAULT = Path(__file__).resolve().parent


def _tracked_set(repo_root: Path) -> set[str]:
    try:
        out = subprocess.check_output(["git", "ls-files"], cwd=str(repo_root), text=True, encoding="utf-8", errors="ignore")
        return {line.strip().replace("\\", "/") for line in out.splitlines() if line.strip()}
    except Exception:
        return set()


def _collaudo_text(repo_root: Path) -> str:
    txt = []
    for rel in ["laboratorio/collauda.sh", "laboratorio/collauda.py"]:
        p = repo_root / rel
        if p.exists():
            try:
                txt.append(p.read_text(encoding="utf-8", errors="ignore").lower())
            except Exception:
                pass
    return "\n".join(txt)


def costruisci_inventario(base_dir: str | Path | None = None, repo_root: str | Path | None = None) -> dict[str, Any]:
    base = Path(base_dir) if base_dir else ROOT_DEFAULT
    repo = Path(repo_root) if repo_root else Path(__file__).resolve().parents[2]
    tracked = _tracked_set(repo)
    collaudo = _collaudo_text(repo)
    rows = []
    for dirpath, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in files:
            p = Path(dirpath) / f
            rel_repo = p.resolve().relative_to(repo.resolve()).as_posix()
            try:
                st = p.stat()
            except Exception:
                continue
            mtime = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            base_name = f.lower()
            ref = (base_name in collaudo) or (rel_repo.lower() in collaudo)
            rows.append({
                "percorso": rel_repo,
                "dimensione": st.st_size,
                "ultima_modifica_utc": mtime,
                "tracciato_git": rel_repo in tracked,
                "referenziato_collaudo": ref,
            })
    rows.sort(key=lambda x: x["percorso"])
    return {
        "schema": SCHEMA,
        "generato_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "base": base.resolve().relative_to(repo.resolve()).as_posix(),
        "totale": len(rows),
        "tracciati": sum(1 for r in rows if r["tracciato_git"]),
        "non_tracciati": sum(1 for r in rows if not r["tracciato_git"]),
        "referenziati_collaudo": sum(1 for r in rows if r["referenziato_collaudo"]),
        "file": rows,
    }


def salva_inventario(percorso_out: str | Path, base_dir: str | Path | None = None, repo_root: str | Path | None = None) -> str:
    out = Path(percorso_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    inv = costruisci_inventario(base_dir=base_dir, repo_root=repo_root)
    out.write_text(json.dumps(inv, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(out)


if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[2]
    out = repo / "laboratorio" / "ricerca_strategie" / "risultati" / "INVENTARIO_FILE_C1.json"
    print(salva_inventario(out))
