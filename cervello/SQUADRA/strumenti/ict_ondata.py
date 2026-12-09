"""Un'ondata di agenti del terzo sui post ICT che hanno gia' l'OCR sul PC.

PERCHE' (9 dicembre 2026, chiesto dal proprietario: «fagli applicare multi agenti per
estrapolare tutti i contenuti rimasti sulla pagina Instagram ICT»).

Misurato prima di partire, non dedotto: la griglia @ict ha 139 post; 60 COPERTO, 68 DA
LEGGERE, 11 PARZIALE, 1 SALTATO. Di quelli non coperti, **59 hanno gia' l'OCR** in
cervello/ICT-STUDIO/ocr/: su quelli si puo' lavorare adesso, senza toccare Instagram. Gli
altri 19 vanno prima scaricati, e quello richiede l'account del proprietario.

Ogni post va a un agente per conto suo, in parallelo: un testo corto per agente sbaglia meno
di un testo lungo per uno solo, e il ruolo e' `ict`, stretto. L'uscita NON e' una verita':
e' una proposta in cervello/SQUADRA/dal-terzo/ict/, che qualcuno rilegge prima di farne regole.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import json
import os
import re
import sys
import time
from pathlib import Path

RADICE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import terzo  # noqa: E402

OCR = RADICE / "cervello" / "ICT-STUDIO" / "ocr"
INDICE = RADICE / "cervello" / "ICT-STUDIO" / "INDICE-COMPLETO-GRIGLIA.md"
USCITA = RADICE / "cervello" / "SQUADRA" / "dal-terzo" / "ict"

ISTRUZIONI = (
    "Questo e' il testo letto dalle immagini di un post didattico di trading ICT. "
    "Scrivi una scheda in italiano e in markdown con ESATTAMENTE queste sezioni: "
    "'## Concetto' (una riga: come si chiama); "
    "'## Che cosa dice' (tre-sei righe in prosa, senza elenchi); "
    "'## Timeframe' (solo se il testo lo dice, altrimenti 'non e' nel testo'); "
    "'## Struttura di mercato' (quali elementi servono: liquidita', order block, FVG, "
    "sessione, eccetera; solo quelli nominati nel testo); "
    "'## Proposta per renderlo misurabile' (due-quattro righe: quale condizione si potrebbe "
    "controllare sulle candele per riconoscerlo. E' una PROPOSTA, scrivilo come tale); "
    "'## Cosa il testo NON dice' (i buchi: cosa servirebbe e non c'e'). "
    "Non inventare numeri, orari o percentuali che non siano scritti nel testo."
)


def post_da_fare() -> list[Path]:
    """Quelli non coperti dall'indice, per cui l'OCR esiste gia'."""
    testo = INDICE.read_text(encoding="utf-8", errors="replace")
    aperti = set()
    for riga in testo.split("\n"):
        if "DA LEGGERE" in riga or "PARZIALE" in riga:
            m = re.findall(r"`([A-Za-z0-9_-]{11})`", riga) or re.findall(
                r"\b(D[A-Za-z0-9_-]{10})\b", riga)
            if m:
                aperti.add(m[0])
    fatti = {f.stem.split("-")[0] for f in USCITA.glob("*.md")} if USCITA.exists() else set()
    scelti = []
    for f in sorted(OCR.glob("*.md")):
        codice = f.name.split("-")[0]
        if codice in aperti and codice not in fatti:
            scelti.append(f)
    return scelti


def _uno(f: Path) -> dict:
    t0 = time.time()
    try:
        testo = f.read_text(encoding="utf-8", errors="replace")
        if len(testo) > terzo.TETTO_CARATTERI:
            return {"file": f.name, "ok": False, "motivo": "OCR troppo lungo: va spezzato"}
        r = terzo.chiedi(ISTRUZIONI, testo, ruolo="ict")
        USCITA.mkdir(parents=True, exist_ok=True)
        intestazione = (f"<!-- scheda proposta dal terzo (FreeLLMAPI), modello "
                        f"{r['modello_servito']}, da {f.name}. DA RILEGGERE prima di farne "
                        f"una regola. -->\n\n")
        (USCITA / f.name).write_text(intestazione + r["risposta"], encoding="utf-8",
                                     newline="")
        return {"file": f.name, "ok": True, "modello": r["modello_servito"],
                "token": r["token"], "secondi": round(time.time() - t0, 1)}
    except Exception as e:
        return {"file": f.name, "ok": False, "motivo": f"{type(e).__name__}: {e}"[:200]}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Ondata di agenti del terzo sui post ICT.")
    p.add_argument("--quanti", type=int, default=0, help="0 = tutti quelli pronti")
    p.add_argument("--paralleli", type=int, default=4,
                   help="pochi: il router instrada su fornitori gratuiti con limiti")
    p.add_argument("--elenca", action="store_true")
    a = p.parse_args(argv)

    lista = post_da_fare()
    if a.quanti:
        lista = lista[:a.quanti]
    if a.elenca:
        print(json.dumps([f.name for f in lista], ensure_ascii=False, indent=1))
        return 0
    print(f"post da estrarre in questa ondata: {len(lista)}")
    fatti, falliti = [], []
    with cf.ThreadPoolExecutor(max_workers=a.paralleli) as ex:
        for r in ex.map(_uno, lista):
            (fatti if r["ok"] else falliti).append(r)
            print(("  ok  " if r["ok"] else "  NO  ") + r["file"] +
                  ("" if r["ok"] else " - " + r["motivo"]))
    print(f"\nriusciti: {len(fatti)} | falliti: {len(falliti)}")
    print(f"token spesi: {sum(x.get('token') or 0 for x in fatti)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
