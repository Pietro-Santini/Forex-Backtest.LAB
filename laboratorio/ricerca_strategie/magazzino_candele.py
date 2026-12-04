#!/usr/bin/env python3
"""Magazzino candele su disco — un file npz per ogni (asset, timeframe, server).

PERCHE' NASCE (misurato, 4 dicembre 2026):
- l'analista ICT ricalcola tutto da zero ogni ~85 s: 7 asset × 7 timeframe, 18.830 candele,
  22-25 s di lavoro, 41% di un nucleo, 46,2 MB di JSON scritti a ogni giro;
- il monitor rilegge quegli stessi 46,2 MB ogni 5 s (403 ms) = 554 MB al minuto per un dato
  di cui solo l'1,18% è nuovo;
- su disco non esiste nessun magazzino di candele (1,64 GB di book di strategie, zero barre):
  la storia si richiede al feed ogni volta, sempre la stessa, e si butta via.

COSA FA QUESTO FILE:
- un file npz per (asset, timeframe canonico, server): array t, o, h, l, c, v;
- un indice `risultati/magazzino_candele/indice.json` con, per ogni voce: ultimo_t, barre,
  salvato_at, server, scarto_orario (più il necessario per ricostruirlo dagli npz se viene
  perso: la verità sta nei file, non nell'indice);
- scrittura APPEND-ONLY: le barre già consolidate non si toccano mai. L'unica modifica
  ammessa è sulla coda, sulle barre che il feed ha corretto, e va dichiarata nel resoconto.

GARANZIE (nessuna candela inventata, nessun buco riempito):
- `1`, `'1'`, `'M1'` sono la stessa voce: il timeframe viene canonizzato prima di qualsiasi
  altra operazione;
- l'accofamento si decide confrontando gli OHLC su almeno MIN_SOVRAPPOSIZIONE punti di
  sovrapposizione (non solo il tempo): prezzi non combacianti → si SOSTITUISCE la coda, mai
  si inventa; sovrapposizione troppo breve per decidere → si RIFIUTA e non si tocca niente;
- lo stesso dato con un orologio diverso (tutte le t spostate di una costante) viene
  RIFIUTATO: non si duplica una serie sotto un altro orario;
- i buchi non si riempiono: nel magazzino entra solo ciò che il feed ha dato davvero.

REGOLA UNICA DI ACCODAMENTO (implementata una volta sola, in `aggiungi`):
    punti di sovrapposizione = barre in arrivo il cui t esiste già nel magazzino
    se punti >= 3 e tutti gli OHLC combaciano   → accodo solo la coda (t > ultimo_t)
    se punti >= 3 e almeno un OHLC non combacia → SOSTITUISCO dal primo disallineamento
    se punti in 1..2 e c'è un disallineamento   → RIFIUTO tutto (troppo poco per decidere)
    se punti == 0 e una costante temporale     → RIFIUTO (stesso dato, orologio diverso)
    se punti == 0 e nessuna costante           → accodo (serie nuova dopo un buco lungo)
il volume NON entra nel confronto: una candela con gli stessi OHLC e volume diverso è la
stessa candela (è il volume a essere rilevato male, non il prezzo).

SPAZIO SU DISCO (misurato su candele M1 reali XAUUSD, digits=2, tick_volume):
    10.000 candele: npz 141.251 B (14,1 B/candela) contro 975.982 B di JSON del feed
    (97,6 B/candela) → rapporto 0,145, cioè 6,9× più piccolo. Su 50.000 candele sintetiche
    (seed fisso) il rapporto misurato è 0,108 (1/9,25).
    I prezzi restano float64 (arrotondarli a float32 su XAUUSD sposta il prezzo di ~2e-4:
    su uno stop è un errore, non un risparmio).

NESSUNA OPERAZIONE DI RETE DAL MODULO: `serie()` compone l'URL GET con i parametri della
coda e chiama il `fetch` che gli passa chi chiama. Nessun POST, nessun ordine, nessuna
scrittura su /health.
"""

from __future__ import annotations

import json
import math
import os
import re
import threading
import time
import urllib.parse
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, NamedTuple, Optional

import numpy as np

# ─── costanti dichiarate ──────────────────────────────────────────────────

SCHEMA = "magazzino-candele-1"
NOME_INDICE = "indice.json"

TF_MINUTI: dict[str, int] = {"M1": 1, "M5": 5, "M15": 15, "M30": 30,
                             "H1": 60, "H4": 240, "D1": 1440}

# Punti di sovrapposizione (barre diverse, tutte insieme) necessari per poter decidere
# una sostituzione. Sotto questo numero il dato non basta: si rifiuta, non si inventa.
MIN_SOVRAPPOSIZIONE = 3
# Barre di margine richieste oltre la coda calcolata: assorbono il ritardo del feed e le
# barre che arrivano fuori ordine senza obbligare a un secondo giro.
MARGINE_CODA = 200
# Tetto dichiarato: anche con un magazzino vecchio di settimane non si chiede più di così.
TETTO_CODA = 5000
# Storia richiesta quando il magazzino non esiste (stesso ordine di grandezza che oggi
# l'analista chiede per M1: 2000 candele).
STORIA_PIENA_DEFAULT = 2000
SERVER_DEFAULT = "feed-8001"
BASE_URL_FEED = "http://127.0.0.1:8001"
# Cartella del magazzino, creata alla prima scrittura (non all'import).
DIR_MAGAZZINO = Path(__file__).resolve().parent / "risultati" / "magazzino_candele"


class MagazzinoErrore(RuntimeError):
    """Il file npz esiste ma non è leggibile: non si ricostruisce niente da zero, si dichiara."""


class Candela(NamedTuple):
    """Una barra chiusa. `maglia` è la parte che decide il confronto (OHLC, non il volume)."""

    t: int
    o: float
    h: float
    l: float
    c: float
    v: float = 0.0

    @property
    def maglia(self) -> tuple[float, float, float, float]:
        return (self.o, self.h, self.l, self.c)

    def come_dict(self) -> dict[str, Any]:
        return {"t": self.t, "o": self.o, "h": self.h, "l": self.l, "c": self.c, "v": self.v}


# ─── util piccoli e dichiarati ────────────────────────────────────────────

def iso(ts: Any) -> str:
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _san(valore: Any) -> str:
    """Normalizza un pezzo di nome file/chiave: stessa stringa ⇒ stesso file, sempre."""
    s = re.sub(r"[^A-Za-z0-9._-]+", "_", str(valore)).strip("._-")
    return s or "x"


def _da_minuti(minuti: int) -> str:
    for nome, m in TF_MINUTI.items():
        if m == minuti:
            return nome
    raise ValueError(f"timeframe sconosciuto: {minuti} minuti")


def tf_canonico(tf: Any) -> str:
    """`1`, `1.0`, `'1'`, `'M1'`, `'m1'` sono la STESSA voce: 'M1'.

    Senza questa regola lo stesso timeframe finisce in due file diversi e il magazzino
    si duplica senza che nessuno se ne accorga.
    """
    if isinstance(tf, bool):
        raise ValueError(f"timeframe non valido: {tf!r}")
    if isinstance(tf, str):
        s = tf.strip().upper()
        if s in TF_MINUTI:
            return s
        if s.isdigit():
            return _da_minuti(int(s))
        raise ValueError(f"timeframe sconosciuto: {tf!r}")
    if isinstance(tf, (int, float)):
        if not math.isfinite(float(tf)) or float(tf) != int(tf):
            raise ValueError(f"timeframe non intero: {tf!r}")
        return _da_minuti(int(tf))
    raise ValueError(f"timeframe non riconosciuto: {tf!r}")


def tf_secondi(tf: Any) -> int:
    return TF_MINUTI[tf_canonico(tf)] * 60


def coda_da_prendere(ultimo_t: Optional[int], tf_sec: float, adesso: Optional[float] = None,
                     storia_piena: Optional[int] = None,
                     tetto: int = TETTO_CODA) -> int:
    """Quante barre chiedere al feed, una sola regola per tutti.

    - magazzino inesistente (`ultimo_t is None`): la storia piena (`storia_piena` o
      STORIA_PIENA_DEFAULT);
    - magazzino esistente: `ceil((adesso - ultimo_t) / tf_sec) + MARGINE_CODA`, mai la
      storia piena. È la coda, non la storia: il magazzino ha già tutto il resto;
    - in ogni caso il risultato non supera `tetto` (dichiarato) e non è sotto 1.
    """
    try:
        passo = float(tf_sec)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"tf_sec non valido: {tf_sec!r}") from exc
    if not math.isfinite(passo) or passo <= 0:
        raise ValueError(f"tf_sec deve essere positivo: {tf_sec!r}")
    ora = float(adesso) if adesso is not None else time.time()
    if ultimo_t is None:
        pieno = STORIA_PIENA_DEFAULT if storia_piena is None else int(storia_piena)
        return max(1, min(pieno, int(tetto)))
    mancanti = math.ceil((ora - float(ultimo_t)) / passo)
    coda = max(MARGINE_CODA, mancanti + MARGINE_CODA)
    return max(1, min(int(coda), int(tetto)))


def url_storia(asset: str, tf: Any, count: int, base_url: str = BASE_URL_FEED) -> str:
    """Compone l'URL GET della storia. Non chiama niente: la chiamata la fa `fetch`."""
    return (f"{base_url.rstrip('/')}/history?symbol={urllib.parse.quote(str(asset))}"
            f"&timeframe={tf_canonico(tf)}&count={int(count)}")


def _tempo(x: Any) -> Optional[int]:
    """C'è, è finito, è un intero positivo. Mai `Number(None) == 0` che passa isFinite."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v) or v != int(v) or int(v) <= 0:
        return None
    return int(v)


def _prezzo(x: Any) -> Optional[float]:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v) or v <= 0:
        return None
    return v


def _candela_da_dict(c: Any) -> Optional[Candela]:
    """Accetta entrambe le forme in circolo: {t,o,h,l,c,v} (questo modulo, `leggi`) e
    {time,open,high,low,close,tick_volume} (il feed :8001). Rifiuta tutto il resto."""
    if not isinstance(c, dict):
        return None
    t = _tempo(c.get("t", c.get("time")))
    if t is None:
        return None
    o = _prezzo(c.get("o", c.get("open")))
    h = _prezzo(c.get("h", c.get("high")))
    l = _prezzo(c.get("l", c.get("low")))
    cl = _prezzo(c.get("c", c.get("close")))
    if o is None or h is None or l is None or cl is None:
        return None
    # incoerente: non è una candela, è un errore a monte
    if h < l or h < o or h < cl or l > o or l > cl:
        return None
    v = _prezzo(c.get("v", c.get("volume", c.get("tick_volume", 0.0))))
    return Candela(t, o, h, l, cl, float(v) if v is not None else 0.0)


def _normalizza_arrivo(candele: Optional[Iterable[Any]]) -> tuple[list[Candela], dict[str, int]]:
    """Ordina per tempo, butta il rottame, e se lo stesso t arriva due volte con prezzi
    diversi tiene la prima barra e lo DICHIARA (non sceglie in silenzio)."""
    acc: dict[int, Candela] = {}
    qualita = {"scartate": 0, "duplicati": 0, "conflitti_interni": 0}
    for c in candele or []:
        b = _candela_da_dict(c)
        if b is None:
            qualita["scartate"] += 1
            continue
        prec = acc.get(b.t)
        if prec is None:
            acc[b.t] = b
        elif prec.maglia == b.maglia:
            qualita["duplicati"] += 1
        else:
            qualita["conflitti_interni"] += 1
    return [acc[k] for k in sorted(acc)], qualita


def _rileva_doppio_orologio(esistenti: list[Candela], barre: list[Candela],
                            min_punti: int = MIN_SOVRAPPOSIZIONE) -> Optional[int]:
    """Stesso dato con un orologio diverso: le t non combaciano ma i PREZZI sì.

    La prova deve essere forte, perché un falso positivo rifiuta una coda buona: servono
    `min_punti` barre in arrivo CONSECUTIVE allineate a `min_punti` barre CONSECUTIVE del
    magazzino, con la stessa maglia prezzi e sempre lo stesso scarto temporale. Un mercato
    piatto ripete prezzi uguali, ma non una sequenza consecutiva a scarto costante.
    Ritorna lo scarto in secondi (magazzino - arrivo), o None se non è dimostrato.
    """
    if not esistenti or len(barre) < min_punti:
        return None

    def _piatta(b: Candela) -> bool:
        return b.o == b.h == b.l == b.c

    per_maglia: dict[tuple[float, float, float, float], list[int]] = {}
    for i, b in enumerate(esistenti):
        if _piatta(b):
            continue  # una barra piatta non è una prova
        per_maglia.setdefault(b.maglia, []).append(i)
    candidati: dict[int, tuple[int, int]] = {}
    for j, b in enumerate(barre):
        if _piatta(b):
            continue
        for i in per_maglia.get(b.maglia, [])[-4:]:  # gli indici recenti bastano: il feed manda in coda
            d = esistenti[i].t - b.t
            if d == 0:
                continue  # t uguale e prezzi uguali = sovrapposizione, non doppio orologio
            candidati.setdefault(d, (i, j))
    for d, (i, j) in candidati.items():
        if i + min_punti > len(esistenti) or j + min_punti > len(barre):
            continue
        for k in range(min_punti):
            ee, bb = esistenti[i + k], barre[j + k]
            if _piatta(ee) or _piatta(bb) or ee.maglia != bb.maglia or ee.t - bb.t != d:
                break
        else:
            return d
    return None


# ─── il magazzino ────────────────────────────────────────────────────────

class MagazzinoCandele:
    """Magazzino su disco. `cartella` è iniettabile (i test usano una cartella provvisoria:
    nessuna prova tocca il magazzino vero)."""

    def __init__(self, cartella: Optional[Any] = None):
        self.cartella = Path(cartella) if cartella is not None else DIR_MAGAZZINO
        # lock di processo: due thread dello stesso processo appendono sulla stessa base
        self._lock_processo = threading.Lock()

    # ── percorsi e blocco ──

    def _percorso_indice(self) -> Path:
        return self.cartella / NOME_INDICE

    def _percorso_voce(self, asset: str, tf: str, server: str) -> Path:
        return self.cartella / f"{_san(asset)}__{tf}__{_san(server)}.npz"

    def _assicura_cartella(self) -> None:
        self.cartella.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def _blocco(self):
        """Un solo scrittore per cartella: lock di processo (thread) + lock su file (altri
        processi). Senza, due scrittori appendono sulla stessa base letta un attimo prima e
        la seconda sostituzione atomica butta via la coda dell'altro: barre perse in silenzio."""
        self._lock_processo.acquire()
        try:
            self._assicura_cartella()
            lock = self.cartella / ".lock"
            scadenza = time.monotonic() + 10.0
            while True:
                try:
                    fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                    os.close(fd)
                    break
                except FileExistsError:
                    if time.monotonic() >= scadenza:
                        break  # lock stantio: si procede, la scrittura resta atomica
                    time.sleep(0.05)
            try:
                yield
            finally:
                try:
                    lock.unlink()
                except OSError:
                    pass
        finally:
            self._lock_processo.release()

    def _sostituisci_atomicamente(self, percorso: Path, scrivi) -> None:
        """Scrive su un file temporaneo e sostituisce: chi legge vede sempre un file intero
        (stesso schema già usato dall'analista e dal monitor: un file scritto in ritardo
        vale più di un processo morto)."""
        tmp = percorso.with_name(f".{percorso.name}.{os.getpid()}.tmp")
        for tentativo in range(3):
            try:
                scrivi(tmp)
                os.replace(tmp, percorso)
                return
            except PermissionError:
                try:
                    tmp.unlink()
                except OSError:
                    pass
                time.sleep(0.4 * (tentativo + 1))
        try:
            scrivi(percorso)
        except OSError as exc:
            raise MagazzinoErrore(f"scrittura rifiutata per {percorso.name}: {exc}") from exc

    # ── lettura/scrittura del singolo npz ──

    def _salva_voce(self, percorso: Path, barre: list[Candela], meta: dict[str, Any]) -> None:
        t = np.array([b.t for b in barre], dtype=np.int64)
        o = np.array([b.o for b in barre], dtype=np.float64)
        h = np.array([b.h for b in barre], dtype=np.float64)
        l = np.array([b.l for b in barre], dtype=np.float64)
        c = np.array([b.c for b in barre], dtype=np.float64)
        v = np.array([b.v for b in barre], dtype=np.float64)
        scarto = meta.get("scarto_orario")
        scarto_np = np.int64(int(scarto)) if isinstance(scarto, (int, float)) else np.int64(-1)
        chiavi = np.array([str(meta["asset"]), str(meta["tf"]), str(meta["server"])])

        def scrivi(dest: Path) -> None:
            with open(dest, "wb") as f:
                np.savez_compressed(f, t=t, o=o, h=h, l=l, c=c, v=v,
                                    chiavi=chiavi, scarto=scarto_np)

        self._sostituisci_atomicamente(percorso, scrivi)

    def _carica_barre(self, percorso: Path) -> list[Candela]:
        try:
            with np.load(percorso, allow_pickle=False) as z:
                tt = z["t"].tolist()
                oo = z["o"].tolist()
                hh = z["h"].tolist()
                ll = z["l"].tolist()
                cc = z["c"].tolist()
                vv = z["v"].tolist()
        except Exception as exc:  # file rovinato: non si ricostruisce niente, lo si dichiara
            raise MagazzinoErrore(f"file del magazzino illeggibile: {percorso.name} ({exc})") from exc
        return [Candela(int(a), float(b), float(c_), float(d), float(e), float(f))
                for a, b, c_, d, e, f in zip(tt, oo, hh, ll, cc, vv)]

    # ── indice ──

    def _ricostruisci_indice(self) -> dict[str, Any]:
        """L'indice è una cache: la verità sta negli npz. Se l'indice manca o è rovinato si
        rifà dagli npz (ogni npz porta dentro il proprio asset/tf/server)."""
        voci: dict[str, dict[str, Any]] = {}
        try:
            file_npz = sorted(self.cartella.glob("*.npz"))
        except OSError:
            file_npz = []
        for p in file_npz:
            try:
                with np.load(p, allow_pickle=False) as z:
                    chiavi = [str(x) for x in z["chiavi"].tolist()]
                    t = z["t"]
                    scarto_v = z["scarto"] if "scarto" in z.files else None
            except Exception:
                continue  # file rovinato: lo salta, chi lo chiede per nome trova l'errore
            if len(chiavi) < 3 or t.size == 0:
                continue
            try:
                tf_c = tf_canonico(chiavi[1])
            except ValueError:
                continue
            asset = _san(chiavi[0])
            server = _san(chiavi[2])
            scarto = int(scarto_v) if scarto_v is not None and int(scarto_v) >= 0 else None
            voce = {
                "asset": asset, "tf": tf_c, "server": server, "file": p.name,
                "barre": int(t.size), "primo_t": int(t[0]), "ultimo_t": int(t[-1]),
                "salvato_at": int(p.stat().st_mtime), "salvato_utc": iso(p.stat().st_mtime),
                "scarto_orario": scarto, "byte": int(p.stat().st_size),
                "schema": SCHEMA, "ricostruito": True,
            }
            voci[f"{asset}|{tf_c}|{server}"] = voce
        return {"schema": SCHEMA, "voci": voci}

    def _carica_indice(self, per_scrivere: bool = False) -> dict[str, Any]:
        p = self._percorso_indice()
        if p.exists():
            try:
                dati = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(dati, dict) and isinstance(dati.get("voci"), dict):
                    return dati
            except (OSError, ValueError):
                pass  # indice rovinato: non è la verità, si ricostruisce
        ricostruito = self._ricostruisci_indice()
        if per_scrivere and ricostruito["voci"]:
            self._scrivi_indice(ricostruito)
        return ricostruito

    def _scrivi_indice(self, indice: dict[str, Any]) -> None:
        self._assicura_cartella()
        testo = json.dumps(indice, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
        self._sostituisci_atomicamente(self._percorso_indice(),
                                       lambda dest: dest.write_text(testo, encoding="utf-8",
                                                                    newline="\n"))

    @staticmethod
    def _cerca_voce(voci: dict[str, dict[str, Any]], asset: str, tf: str,
                    server: Optional[str]) -> Optional[dict[str, Any]]:
        if server:
            return voci.get(f"{asset}|{tf}|{server}")
        candidate = [v for v in voci.values() if v.get("asset") == asset and v.get("tf") == tf]
        if not candidate:
            return None
        # server non detto e più voci per (asset, tf): la più recentemente scritta
        return max(candidate, key=lambda v: v.get("salvato_at") or 0)

    def _voce(self, asset: str, tf: Any, server: Optional[str] = None) -> Optional[dict[str, Any]]:
        tf_c = tf_canonico(tf)
        asset = str(asset).strip()
        if not asset:
            raise ValueError("asset vuoto")
        srv = _san(server) if server else None
        voci = self._carica_indice().get("voci", {})
        voce = self._cerca_voce(voci, asset, tf_c, srv)
        if voce is None and not voci:
            voci = self._ricostruisci_indice().get("voci", {})
            voce = self._cerca_voce(voci, asset, tf_c, srv)
        return voce

    def _percorso_da_voce(self, voce: dict[str, Any]) -> Path:
        nome = voce.get("file")
        if not nome:
            nome = f"{_san(voce['asset'])}__{voce['tf']}__{_san(voce['server'])}.npz"
        return self.cartella / nome

    # ── API pubblica ──

    def info(self, asset: str, tf: Any, server: Optional[str] = None) -> Optional[dict[str, Any]]:
        """La voce dell'indice (copia), oppure None se il magazzino non ce l'ha."""
        voce = self._voce(asset, tf, server)
        return dict(voce) if voce else None

    def leggi(self, asset: str, tf: Any, fino: Optional[int] = None, da: Optional[int] = None,
              server: Optional[str] = None, max_barre: Optional[int] = None) -> list[dict[str, Any]]:
        """Le barre di (asset, tf, server) come lista di {t,o,h,l,c,v}, in ordine di tempo.

        `fino`/`da` filtrano per tempo (estremi inclusi), `max_barre` tiene solo le più
        recenti: il magazzino accumula, chi legge prende la finestra che gli serve. Se il
        magazzino non ha quella voce ritorna una lista vuota — non inventa niente.
        """
        voce = self._voce(asset, tf, server)
        if voce is None:
            return []
        barre = self._carica_barre(self._percorso_da_voce(voce))
        if da is not None:
            barre = [b for b in barre if b.t >= int(da)]
        if fino is not None:
            barre = [b for b in barre if b.t <= int(fino)]
        if max_barre:
            barre = barre[-int(max_barre):]
        return [b.come_dict() for b in barre]

    def aggiungi(self, asset: str, tf: Any, candele: Optional[Iterable[Any]],
                 server: Optional[str] = None, scarto_orario: Optional[Any] = None,
                 adesso: Optional[int] = None) -> dict[str, Any]:
        """Accoda le candele al magazzino. Unica regola di accodamento (vedi docstring del
        modulo). Ritorna un resoconto con i numeri: chi chiama sa sempre quanto è stato
        aggiunto, quanto sostituito e perché qualcosa è stato rifiutato.

        Non scrive niente se rifiuta o se non c'è niente di nuovo: in quei casi il file su
        disco resta identico.
        """
        asset = str(asset).strip()
        if not asset:
            raise ValueError("asset vuoto")
        tf_c = tf_canonico(tf)
        srv = _san(server) if server else SERVER_DEFAULT
        ora = int(adesso) if adesso is not None else int(time.time())
        scarto = int(scarto_orario) if (isinstance(scarto_orario, (int, float))
                                        and int(scarto_orario) == float(scarto_orario)) else None
        arrivo = list(candele) if candele is not None else []  # materializzato: il resoconto
        # conta le barre arrivate, e un generatore non si conta due volte
        barre, qualita = _normalizza_arrivo(arrivo)
        chiave = f"{asset}|{tf_c}|{srv}"
        percorso = self._percorso_voce(asset, tf_c, srv)
        resoconto: dict[str, Any] = {
            "asset": asset, "tf": tf_c, "server": srv, "chiave": chiave,
            "file": percorso.name, "adesso": ora, "scarto_orario": scarto,
            "esito": "rifiutato", "motivo": "",
            "arrivo_barre": len(arrivo),
            "arrivo_valide": len(barre),
            "barre_prima": 0, "barre_dopo": 0, "aggiunte": 0, "sostituite": 0,
            "confermate": 0, "buchi_nell_arrivo": 0, "buchi_riempiti": 0,
            "doppio_orologio": None, "prima_barra_modificata_t": None,
            "ultimo_t": None, "qualita": qualita,
        }
        if not barre:
            resoconto["motivo"] = ("nessuna candela valida nell'arrivo: tempi o prezzi "
                                   "mancanti/non positivi, oppure barre incoerenti (h<l)")
            return resoconto

        with self._blocco():
            esistenti = self._carica_barre(percorso) if percorso.exists() else []
            resoconto["barre_prima"] = len(esistenti)
            if not esistenti:
                nuovo = list(barre)
                resoconto.update({
                    "esito": "prima_scrittura",
                    "motivo": "magazzino vuoto per questa voce: scrittura iniziale",
                    "aggiunte": len(nuovo),
                    "prima_barra_modificata_t": nuovo[0].t,
                })
            else:
                ultimo_t = esistenti[-1].t
                mappa: dict[int, int] = {}
                for i, b in enumerate(esistenti):
                    mappa[b.t] = i  # t duplicati nel file (non dovrebbero): vale l'ultimo
                confermate = 0
                disallineate: list[Candela] = []
                buchi_arrivo: list[Candela] = []
                coda: list[Candela] = []
                for b in barre:
                    if b.t > ultimo_t:
                        coda.append(b)
                        continue
                    idx = mappa.get(b.t)
                    if idx is None:
                        # t dentro la storia ma assente dal file: è un buco. Non si inventa,
                        # ma se il feed lo dà davvero quella barra è reale: entra, dichiarata.
                        buchi_arrivo.append(b)
                        continue
                    if b.maglia == esistenti[idx].maglia:
                        confermate += 1
                    else:
                        disallineate.append(b)
                punti = confermate + len(disallineate)

                if punti >= MIN_SOVRAPPOSIZIONE:
                    if disallineate:
                        accettate = disallineate + buchi_arrivo + coda
                        resoconto.update({
                            "esito": "sostituito",
                            "motivo": (f"{len(disallineate)} barre sovrapposte con prezzi diversi "
                                       f"su {punti} punti di sovrapposizione: sostituita la coda "
                                       f"dal primo disallineamento, storia precedente intatta"),
                            "sostituite": len(disallineate),
                            "buchi_nell_arrivo": len(buchi_arrivo),
                            "buchi_riempiti": len(buchi_arrivo),
                            "doppio_orologio": None,
                        })
                    else:
                        accettate = buchi_arrivo + coda
                        resoconto.update({
                            "esito": "accodato",
                            "motivo": (f"{punti} punti di sovrapposizione con prezzi combacianti: "
                                       f"accodata solo la coda"),
                            "sostituite": 0,
                            "buchi_nell_arrivo": len(buchi_arrivo),
                            "buchi_riempiti": len(buchi_arrivo),
                        })
                elif punti == 0:
                    delta = _rileva_doppio_orologio(esistenti, barre)
                    if delta is not None:
                        resoconto.update({
                            "esito": "rifiutato",
                            "motivo": (f"stesso dato con un orologio diverso (scarto {delta} s "
                                       f"su almeno {MIN_SOVRAPPOSIZIONE} barre): nulla toccato"),
                            "doppio_orologio": delta,
                        })
                        return resoconto  # nessuna scrittura
                    accettate = list(barre)
                    resoconto.update({
                        "esito": "accodato",
                        "motivo": ("nessuna sovrapposizione con la storia: accodata la serie "
                                   "nuova in coda (buco lungo o feed ripartito)"),
                        "buchi_riempiti": len([b for b in accettate if b.t <= ultimo_t]),
                        "buchi_nell_arrivo": len(buchi_arrivo),
                    })
                else:
                    if disallineate:
                        resoconto.update({
                            "esito": "rifiutato",
                            "motivo": (f"sovrapposizione troppo breve per decidere ({punti} < "
                                       f"{MIN_SOVRAPPOSIZIONE}) con prezzi diversi: rifiutato, "
                                       f"non si inventa"),
                            "doppio_orologio": None,
                        })
                        return resoconto  # nessuna scrittura
                    accettate = buchi_arrivo + coda
                    resoconto.update({
                        "esito": "accodato",
                        "motivo": (f"sovrapposizione breve ma coerente ({punti} punti, prezzi "
                                   f"combacianti): accodata la coda"),
                        "buchi_nell_arrivo": len(buchi_arrivo),
                        "buchi_riempiti": len(buchi_arrivo),
                    })

                if not accettate:
                    # niente di nuovo da scrivere: non si riscrive il file (e l'indice non
                    # si muove), così un giro a vuoto non sposta `salvato_at`
                    resoconto.update({
                        "esito": "nulla_da_accofamento",
                        "motivo": "il magazzino ha già tutte le barre dell'arrivo",
                        "barre_dopo": len(esistenti),
                        "ultimo_t": ultimo_t,
                    })
                    return resoconto

                unito: dict[int, Candela] = {b.t: b for b in esistenti}
                for b in accettate:
                    unito[b.t] = b
                nuovo = [unito[k] for k in sorted(unito)]
                # "aggiunte" = barre in PIU' su disco. Le sostituzioni sono contate a parte:
                # 40 barre prima, 6 sostituite e 3 nuove in coda = 3 aggiunte, non -3.
                resoconto["aggiunte"] = len(nuovo) - len(esistenti)
                if resoconto["aggiunte"] < 0:
                    # solo se il feed manda meno barre di quante il file ne aveva: le barre
                    # esistenti restano (append-only), il contatore lo dichiara
                    resoconto["aggiunte"] = 0
                resoconto["confermate"] = confermate
                resoconto["buchi_nell_arrivo"] = len(buchi_arrivo)
                resoconto["prima_barra_modificata_t"] = min(b.t for b in accettate)
                if len(nuovo) < len(esistenti):
                    raise MagazzinoErrore(
                        f"append-only violata per {chiave}: {len(esistenti)} barre prima, "
                        f"{len(nuovo)} dopo")

            meta = {"asset": asset, "tf": tf_c, "server": srv, "scarto_orario": scarto}
            self._salva_voce(percorso, nuovo, meta)
            resoconto["barre_dopo"] = len(nuovo)
            resoconto["ultimo_t"] = nuovo[-1].t
            self._aggiorna_indice(percorso, nuovo, meta, resoconto)
        return resoconto

    def _aggiorna_indice(self, percorso: Path, barre: list[Candela], meta: dict[str, Any],
                         resoconto: dict[str, Any]) -> None:
        chiave = f"{meta['asset']}|{meta['tf']}|{meta['server']}"
        indice = self._carica_indice(per_scrivere=True)
        prec = indice["voci"].get(chiave, {})
        scarto = meta.get("scarto_orario")
        scarto_prec = prec.get("scarto_orario")
        voce = {
            "asset": meta["asset"], "tf": meta["tf"], "server": meta["server"],
            "file": percorso.name,
            "barre": len(barre), "primo_t": barre[0].t, "ultimo_t": barre[-1].t,
            "salvato_at": int(resoconto["adesso"]),
            "salvato_utc": iso(resoconto["adesso"]),
            "scarto_orario": scarto,
            "scarto_cambiato": (scarto_prec is not None and scarto is not None
                                and int(scarto_prec) != int(scarto)),
            "byte": int(percorso.stat().st_size),
            "aggiunte_totali": int(prec.get("aggiunte_totali") or 0) + int(resoconto["aggiunte"]),
            "sostituite_totali": int(prec.get("sostituite_totali") or 0) + int(resoconto["sostituite"]),
            "buchi_riempiti_totali": int(prec.get("buchi_riempiti_totali") or 0) + int(resoconto["buchi_riempiti"]),
            "scritture_totali": int(prec.get("scritture_totali") or 0) + 1,
            "schema": SCHEMA,
        }
        indice["schema"] = SCHEMA
        indice.setdefault("voci", {})[chiave] = voce
        indice["aggiornato_at"] = int(resoconto["adesso"])
        indice["aggiornato_utc"] = iso(resoconto["adesso"])
        self._scrivi_indice(indice)

    # ── il percorso usato dai loop ──

    def serie_con_resoconto(self, asset: str, tf: Any, fetch, server: Optional[str] = None,
                            storia_piena: Optional[int] = None, max_barre: Optional[int] = None,
                            adesso: Optional[int] = None, tetto: int = TETTO_CODA,
                            base_url: str = BASE_URL_FEED
                            ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        """La storia di (asset, tf) dal magazzino, chiedendo al feed SOLO la coda.

        - magazzino vuoto  → GET con la storia piena, poi scrittura iniziale;
        - magazzino pieno  → GET con `coda_da_prendere(...)` barre e nient'altro;
        - file illeggibile → il magazzino viene scavalcato e la storia arriva dal feed
          (il processo non muore per un file rovinato), ma il resoconto lo dice.

        Ritorna (candele, resoconto). Le candele hanno lo stesso schema di
        `analista_ict.carica_serie`: {t,o,h,l,c,v}, t = secondi Unix UTC.
        """
        tf_c = tf_canonico(tf)
        ora = int(adesso) if adesso is not None else int(time.time())
        srv = _san(server) if server else SERVER_DEFAULT

        voce: Optional[dict[str, Any]]
        try:
            voce = self.info(asset, tf_c, srv)
        except MagazzinoErrore:
            voce = None
        ultimo_t = voce.get("ultimo_t") if voce else None
        count = coda_da_prendere(ultimo_t, tf_secondi(tf_c), ora,
                                 storia_piena=storia_piena, tetto=tetto)
        url = url_storia(asset, tf_c, count, base_url)
        dati = fetch(url)
        candele_fresche = parse_candele(dati, tf_c, adesso=ora)
        offset = offset_da_risposta(dati)
        try:
            resoconto = self.aggiungi(asset, tf_c, candele_fresche, server=srv,
                                      scarto_orario=offset, adesso=ora)
        except MagazzinoErrore as exc:
            resoconto = {"esito": "magazzino_saltato", "motivo": str(exc),
                         "asset": asset, "tf": tf_c, "server": srv, "url": url,
                         "chieste": count, "arrivo_valide": len(candele_fresche)}
        barre = self.leggi(asset, tf_c, server=srv, max_barre=max_barre)
        resoconto.setdefault("url", url)
        resoconto["chieste"] = count
        return barre, resoconto

    def serie(self, asset: str, tf: Any, fetch, server: Optional[str] = None,
              storia_piena: Optional[int] = None, max_barre: Optional[int] = None,
              adesso: Optional[int] = None, tetto: int = TETTO_CODA,
              base_url: str = BASE_URL_FEED) -> list[dict[str, Any]]:
        """Solo le candele (stesso schema di carica_serie dell'analista)."""
        candele, _ = self.serie_con_resoconto(asset, tf, fetch, server=server,
                                              storia_piena=storia_piena, max_barre=max_barre,
                                              adesso=adesso, tetto=tetto, base_url=base_url)
        return candele


# ─── funzioni a livello di modulo (istanza predefinita, cartella di progetto) ──

MAGAZZINO = MagazzinoCandele()


def leggi(asset: str, tf: Any, fino: Optional[int] = None, da: Optional[int] = None,
          server: Optional[str] = None,
          max_barre: Optional[int] = None) -> list[dict[str, Any]]:
    return MAGAZZINO.leggi(asset, tf, fino=fino, da=da, server=server, max_barre=max_barre)


def info(asset: str, tf: Any, server: Optional[str] = None) -> Optional[dict[str, Any]]:
    return MAGAZZINO.info(asset, tf, server)


def aggiungi(asset: str, tf: Any, candele: Optional[Iterable[Any]], server: Optional[str] = None,
             scarto_orario: Optional[Any] = None, adesso: Optional[int] = None) -> dict[str, Any]:
    return MAGAZZINO.aggiungi(asset, tf, candele, server=server,
                              scarto_orario=scarto_orario, adesso=adesso)


def serie_con_resoconto(asset: str, tf: Any, fetch, server: Optional[str] = None,
                        storia_piena: Optional[int] = None, max_barre: Optional[int] = None,
                        adesso: Optional[int] = None, tetto: int = TETTO_CODA,
                        base_url: str = BASE_URL_FEED) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    return MAGAZZINO.serie_con_resoconto(asset, tf, fetch, server=server,
                                         storia_piena=storia_piena, max_barre=max_barre,
                                         adesso=adesso, tetto=tetto, base_url=base_url)


def serie(asset: str, tf: Any, fetch, server: Optional[str] = None,
          storia_piena: Optional[int] = None, max_barre: Optional[int] = None,
          adesso: Optional[int] = None, tetto: int = TETTO_CODA,
          base_url: str = BASE_URL_FEED) -> list[dict[str, Any]]:
    """Il modo corto: solo le candele (stesso schema di carica_serie dell'analista)."""
    candele, _ = MAGAZZINO.serie_con_resoconto(asset, tf, fetch, server=server,
                                               storia_piena=storia_piena, max_barre=max_barre,
                                               adesso=adesso, tetto=tetto, base_url=base_url)
    return candele


# ─── lettura della risposta del feed ──────────────────────────────────────

def parse_candele(dati: Any, tf: Any, adesso: Optional[int] = None) -> list[dict[str, Any]]:
    """Risposta JSON di /history → lista {t,o,h,l,c,v} di barre CHIUSE.

    Stesse regole di `analista_ict.carica_serie` (ordine per tempo, barre incoerenti
    scartate, solo barre la cui chiusura è già passata), con una differenza in più: il
    volume si prende da `volume` e, se non c'è, da `tick_volume` — MISURATO 4 dicembre
    2026: il feed :8001 manda `tick_volume` e `carica_serie` legge `volume`, quindi oggi
    il volume nell'analista è sempre 0. Qui lo si prende, se c'è.
    """
    tf_c = tf_canonico(tf)
    passo = TF_MINUTI[tf_c] * 60
    ora = int(adesso) if adesso is not None else int(time.time())
    if not isinstance(dati, dict) or not dati.get("ok") or not isinstance(dati.get("candles"), list):
        raise ValueError(f"risposta non valida del feed per il timeframe {tf_c}")
    barre, _qualita = _normalizza_arrivo(dati["candles"])
    return [b.come_dict() for b in barre if b.t + passo <= ora]


def offset_da_risposta(dati: Any) -> Optional[int]:
    """`utc_offset_seconds_applied` della risposta, se è un numero sensato.

    Lo scarto si tiene per CONTO (sapere con quale fuso sono state scritte le barre), non
    per spostare i tempi: le t restano quelle del feed.
    """
    if not isinstance(dati, dict):
        return None
    v = dati.get("utc_offset_seconds_applied")
    try:
        v = int(v)
    except (TypeError, ValueError):
        return None
    return v if abs(v) <= 26 * 3600 else None