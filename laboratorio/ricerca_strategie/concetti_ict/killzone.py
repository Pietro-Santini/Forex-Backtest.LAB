"""Killzone orarie — le finestre in cui i modelli ICT hanno diritto di esistere.

REGOLA IN PAROLE SEMPLICI
I modelli ICT non valgono a tutte le ore: valgono dentro finestre precise, dove
la liquidità si muove. Questo concetto non genera un segnale: MARCA le finestre
(Londra, New York, Silver Bullet) e per ognuna dice quanto è stata grande e dove
si è fermata, così gli altri concetti — e chi legge i file per asset — sanno in
che contesto orario sono nati gli oggetti. "No setup. No trade. Wait patiently" e'
la regola esplicita del framework.

FONTE
cervello/ICT-STUDIO/london-open-model-killzone.md (killzone Londra 02:00-05:00 EST);
cervello/ICT-STUDIO/silver-bullet-finestre-orarie.md (tre finestre, ore date in IST).

IPOTESI DICHIARATA — IL FUSO
Le fonti danno gli orari in EST/IST, i dati del ponte sono in UTC
(utc_offset_seconds_applied). Qui le finestre sono dichiarate in UTC con la
conversione EST = UTC-5 e IST = UTC+5:30 (ora solare, senza ora legale). Gli
appunti stessi avvertono che la conversione è contestata nei commenti del post e
va verificata sui dati reali del broker prima di fidarsi: finche' quella verifica
non c'e', questi orari sono una dichiarazione, non una misura.
"""

from __future__ import annotations

from ._base import Contesto, giorno_utc, finestra_giorno, iso, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "killzone"
FAMIGLIA = "sessioni"
DESCRIZIONE = "finestre orarie ICT (Londra, Silver Bullet) con il range formato dentro ciascuna"
FONTE_POST = ("Studio ICT-STUDIO london-open-model-killzone.md; silver-bullet-finestre-orarie.md; "
              "REGOLE-OPERATIVE.md (sezione Sessioni e timing)")
TETTO_MS = 20.0
FINESTRA_BARRE = 300         # 5 ore di M1 bastano e avanzano per tutte le finestre
MAX_OGGETTI = 8
INCREMENTALE = True

# (nome, inizio, fine) in UTC — conversioni dichiarate nel docstring.
# Londra 02:00-05:00 EST -> 07:00-10:00 UTC.
# Silver Bullet London Open 12:30-13:30 IST -> 07:00-07:30 UTC.
# Silver Bullet NY AM 19:30-20:30 IST -> 14:00-14:30 UTC.
# Silver Bullet NY PM 23:30-00:30 IST -> 18:00-18:30 UTC (oltre la mezzanotte).
FINESTRE: tuple[tuple[str, str, str], ...] = (
    ("londra", "07:00", "10:00"),
    ("silver_bullet_londra", "07:00", "07:30"),
    ("silver_bullet_ny_am", "14:00", "14:30"),
    ("silver_bullet_ny_pm", "18:00", "18:30"),
)
MIN_BARRE = 1                # una sola barra dentro la finestra basta a marcarla


def calcola(stato: Contesto) -> list[dict]:
    """Un oggetto per ogni finestra ICT coperta dalle barre recenti."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    out: list[dict] = []
    for nome, da, a in FINESTRE:
        # raggruppo le barre della coda per giorno UTC, poi filtro la finestra
        giorni: dict[int, list[dict]] = {}
        for c in coda:
            giorni.setdefault(giorno_utc(int(c["t"])), []).append(c)
        for gg in sorted(giorni):
            inizio, fine = finestra_giorno(gg, da, a)
            dentro = [c for c in giorni[gg] if inizio <= int(c["t"]) < fine]
            if len(dentro) < MIN_BARRE:
                continue
            alto = max(float(c["h"]) for c in dentro)
            basso = min(float(c["l"]) for c in dentro)
            ultima = int(dentro[-1]["t"])
            out.append(oggetto(
                NOME, stato.timeframe, iso(ultima),
                basso, alto,
                (f"killzone {nome} {da}-{a} UTC: {len(dentro)} barre, range "
                 f"{basso:.5f}-{alto:.5f} ({alto - basso:.5f})"),
                "media", FONTE_POST,
                killzone=nome, inizio_utc=iso(inizio), fine_utc=iso(fine),
                barre=len(dentro), alto=alto, basso=basso,
            ))
    return limita(out, MAX_OGGETTI)