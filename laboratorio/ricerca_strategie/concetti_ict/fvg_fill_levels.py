"""FVG fill levels — CE 50%, IOFED 25%, full 100% e prima reazione al ritocco.

REGOLA IN PAROLE SEMPLICI
Un Fair Value Gap (FVG) è una zona di sbilanciamento. Quando il prezzo ci torna
(retrace), livelli di riferimento interni al gap guidano la reazione:
- IOFED 25%: ingresso "conservativo" (25% di riempimento del gap).
- CE 50% (Consequent Encroachment): metà gap, livello chiave di equilibrio.
- FULL 100%: gap completamente riempito (il bordo opposto).

Per ogni FVG recente questo modulo calcola questi livelli e annota il PRIMO
tocco/reazione: quanto è stato riempito (riempimento_pct), quale livello
nominale è stato raggiunto, e se la reazione è stata nella direzione del FVG.

Direzioni (coerenti con gli oggetti FVG del motore):
- FVG rialzista (direzione +1): gap sotto il prezzo; il retrace scende nel gap.
  IOFED 25% = gap_alto - 25%*H, CE 50% = metà, FULL 100% = gap_basso.
- FVG ribassista (direzione -1): gap sopra il prezzo; il retrace sale nel gap.
  IOFED 25% = gap_basso + 25%*H, CE 50% = metà, FULL 100% = gap_alto.

FONTE
Studio ICT: Fair Value Gap (CE 50% / consequent encroachment, IOFED, full fill).
Riferimento interno: cervello/ICT-STUDIO (concetti FVG / IOFED-CE).
"""

from __future__ import annotations

from typing import Optional

from ._base import Contesto, iso, limita, oggetto

# --- attivazione e parametri ---
ATTIVO = True
NOME = "fvg_fill_levels"
FAMIGLIA = "zone"
DESCRIZIONE = "Livelli IOFED/CE/FULL del FVG e primo tocco/reazione con riempimento %"
FONTE_POST = "Studio ICT-STUDIO FVG (CE 50% consequent encroachment, IOFED 25%, full fill)"
TETTO_MS = 15.0
FINESTRA_BARRE = 200
MAX_FVG = 20
MAX_OGGETTI = 20
INCREMENTALE = True


def calcola(stato: Contesto) -> list[dict]:
    """Calcola livelli di fill e prima reazione per i FVG recenti."""
    coda, offset = stato.coda(FINESTRA_BARRE)
    if len(coda) < 3:
        return []
    fvg_recenti = _piu_recenti(stato.oggetti("fvg"), MAX_FVG)
    out: list[dict] = []
    for f in fvg_recenti:
        dir_fvg = int(f.get("direzione", 0) or 0)
        if dir_fvg not in (1, -1):
            continue
        gap_basso = float(f.get("gap_basso", f.get("prezzo_a", 0.0)) or 0.0)
        gap_alto = float(f.get("gap_alto", f.get("prezzo_b", 0.0)) or 0.0)
        if gap_alto <= gap_basso:
            continue
        altezza = gap_alto - gap_basso
        ce_50 = (gap_basso + gap_alto) / 2.0
        if dir_fvg == 1:
            # rialzista: retrace scende nel gap (dall'alto verso il basso)
            iofed_25 = gap_alto - 0.25 * altezza
            full_100 = gap_basso
        else:
            # ribassista: retrace sale nel gap (dal basso verso l'alto)
            iofed_25 = gap_basso + 0.25 * altezza
            full_100 = gap_alto

        i_fvg = stato.indice_da_utc(str(f.get("barra_utc") or ""))
        if i_fvg is None:
            continue
        i_coda = i_fvg - offset
        partenza = i_coda + 1
        if partenza < 0:
            partenza = 0

        tocco = _primo_tocco(coda, partenza, gap_basso, gap_alto, dir_fvg, altezza)

        livello_toccato = tocco["livello_toccato"]
        riempimento_pct = tocco["riempimento_pct"]
        barra_reazione_utc = tocco["barra_reazione_utc"]
        reazione_direzione = tocco["reazione_direzione"]

        motivo = _motivo(dir_fvg, gap_basso, gap_alto, ce_50, iofed_25, full_100,
                         livello_toccato, riempimento_pct, barra_reazione_utc)
        out.append(oggetto(
            NOME, stato.timeframe, str(f.get("barra_utc") or ""),
            gap_basso, gap_alto,
            motivo,
            "media" if livello_toccato == "nessuno" else "alta",
            FONTE_POST,
            fvg_utc=str(f.get("barra_utc") or ""),
            direzione=dir_fvg,
            gap_basso=gap_basso,
            gap_alto=gap_alto,
            ce_50=ce_50,
            iofed_25=iofed_25,
            full_100=full_100,
            livello_toccato=livello_toccato,
            barra_reazione_utc=barra_reazione_utc,
            reazione_direzione=reazione_direzione,
            riempimento_pct=riempimento_pct,
        ))
    return limita(out, MAX_OGGETTI)


def _piu_recenti(oggetti: list[dict], quanti: int) -> list[dict]:
    ordinati = sorted(oggetti, key=lambda o: str(o.get("barra_utc") or ""))
    return list(reversed(ordinati[-quanti:]))


def _primo_tocco(coda: list[dict], partenza: int, gap_basso: float, gap_alto: float,
                 dir_fvg: int, altezza: float) -> dict:
    """Prima visita del prezzo nel gap: misura riempimento massimo e reazione."""
    nessuno = {
        "livello_toccato": "nessuno",
        "riempimento_pct": 0.0,
        "barra_reazione_utc": None,
        "reazione_direzione": 0,
    }
    in_visita = False
    max_pct = 0.0
    barra_reazione_utc: Optional[str] = None
    reazione_direzione = 0
    for i in range(max(0, partenza), len(coda)):
        c = coda[i]
        lo = float(c["l"])
        hi = float(c["h"])
        tocca = not (lo > gap_alto or hi < gap_basso)
        if tocca:
            if not in_visita:
                in_visita = True
                barra_reazione_utc = iso(int(c["t"]))
                # reazione: candela chiude a favore della direzione del FVG?
                if dir_fvg == 1:
                    reazione_direzione = 1 if float(c["c"]) >= float(c["o"]) else -1
                else:
                    reazione_direzione = -1 if float(c["c"]) <= float(c["o"]) else 1
            pct = _riempimento_pct(lo, hi, gap_basso, gap_alto, dir_fvg, altezza)
            if pct > max_pct:
                max_pct = pct
            # continua a misurare finché resta nella/attraverso la visita corrente
            # (se la barra esce completamente dall'altro lato, la visita è finita)
            if dir_fvg == 1 and lo <= gap_basso:
                break  # ha raggiunto/oltrepassato il full fill
            if dir_fvg == -1 and hi >= gap_alto:
                break
        else:
            if in_visita:
                break  # prima visita terminata
    if not in_visita:
        return nessuno
    max_pct = round(max(0.0, min(100.0, max_pct)), 2)
    livello = _livello_da_pct(max_pct)
    return {
        "livello_toccato": livello,
        "riempimento_pct": max_pct,
        "barra_reazione_utc": barra_reazione_utc,
        "reazione_direzione": reazione_direzione,
    }


def _riempimento_pct(lo: float, hi: float, gap_basso: float, gap_alto: float,
                     dir_fvg: int, altezza: float) -> float:
    if altezza <= 0:
        return 0.0
    if dir_fvg == 1:
        # retrace scende: penetrazione dal bordo alto verso il basso
        penetrazione = gap_alto - max(lo, gap_basso)
    else:
        # retrace sale: penetrazione dal bordo basso verso l'alto
        penetrazione = min(hi, gap_alto) - gap_basso
    return (penetrazione / altezza) * 100.0


def _livello_da_pct(pct: float) -> str:
    if pct >= 100.0:
        return "full_100"
    if pct >= 50.0:
        return "ce_50"
    if pct >= 25.0:
        return "iofed_25"
    if pct > 0.0:
        return "bordo"
    return "nessuno"


def _motivo(dir_fvg: int, gap_basso: float, gap_alto: float, ce_50: float,
            iofed_25: float, full_100: float, livello_toccato: str,
            riempimento_pct: float, barra_reazione_utc: Optional[str]) -> str:
    verso = "rialzista" if dir_fvg == 1 else "ribassista"
    base = (f"FVG {verso} {gap_basso:.5f}-{gap_alto:.5f} "
            f"(IOFED25={iofed_25:.5f}, CE50={ce_50:.5f}, FULL100={full_100:.5f})")
    if livello_toccato == "nessuno":
        return f"{base}: nessun ritocco nella finestra osservata"
    return (f"{base}: primo tocco a {barra_reazione_utc}, livello={livello_toccato}, "
            f"riempimento={riempimento_pct:.2f}%")
