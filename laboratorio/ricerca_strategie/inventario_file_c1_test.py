import json
from pathlib import Path

import inventario_file_c1 as inv


def test_inventario_contiene_campi_richiesti(tmp_path):
    base = tmp_path / "base"
    (base / "sub").mkdir(parents=True)
    (base / "a.py").write_text("print(1)\n", encoding="utf-8")
    (base / "sub" / "b.txt").write_text("x", encoding="utf-8")
    out = tmp_path / "inv.json"
    inv.salva_inventario(out, base_dir=base, repo_root=tmp_path)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["schema"] == "inventario-file-c1-1"
    assert data["totale"] == 2
    r = {x["percorso"]: x for x in data["file"]}
    assert "base/a.py" in r
    row = r["base/a.py"]
    for k in ["percorso", "dimensione", "ultima_modifica_utc", "tracciato_git", "referenziato_collaudo"]:
        assert k in row
    assert row["dimensione"] > 0
