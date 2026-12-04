"""Banco comportamentale del modulo DXY come CONFERMA (mai come blocco).

Regole rispettate:
  - italiano, nessun identificativo di modello, nessuna chiave, solo conto demo;
  - le prove misurano COMPORTAMENTO (esiti, numeri, campioni), non cercano
    stringhe nel sorgente;
  - nessuna prova di rete obbligatoria: l'unica lettura vera (USDX sul ponte
    demo) e' opzionale e si salta se il ponte non risponde;
  - nessun ordine, nessun POST, nessuna scrittura fuori da questo file.
"""
from __future__ import annotations

import math
import re
import sys
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

import dxy_conferma as dc  # noqa: E402

ORA = 1_800_000_000  # istante fisso: nessuna prova dipende dall'orologio
PASSO = 3600


def prezzi(ritorni: list[float], base: float = 100.0, t_fine: int = ORA) -> dict[int, float]:
    """Serie H1 a manuale: l'ultimo ritorno cade esattamente su `t_fine`."""
    ts = [t_fine - (len(ritorni) - i) * PASSO for i in range(len(ritorni) + 1)]
    out = {ts[0]: base}
    for i, r in enumerate(ritorni):
        out[ts[i + 1]] = out[ts[i]] * (1.0 + r)
    return out


def ritorni_antifase(n: int = 80, ultimo: float = 0.01) -> list[float]:
    """Sequenza deterministica, con l'ultimo movimento deciso in su."""
    seq = [0.004 * math.sin(i * 0.7) for i in range(n - 1)]
    seq.append(ultimo)
    return seq


def feed_finto(serie: dict[str, dict[int, float]], simboli: list[dict] | None = None):
    """Feed iniettabile: solo GET simulati, nessuna rete."""
    def fake(path: str) -> dict:
        if "/symbols" in path:
            return {"simboli": simboli or []}
        if "/history" in path:
            m = re.search(r"symbol=([^&]+)", path)
            simbolo = urllib.parse.unquote(m.group(1)) if m else ""
            s = serie.get(simbolo)
            if not s:
                return {"ok": False}
            return {"ok": True, "candles": [
                {"time": t, "close": c} for t, c in sorted(s.items())]}
        return {}
    return fake


SIMBOLO_DXY_REALE = {
    "nome": "DXY", "descrizione": "US Dollar Index",
    "percorso": "Index\\DXY", "tipo": "index",
}


# (a) IL SEGNO MISURATO CAMBIA L'ESITO — e il test deve cadere senza la regola.
def test_segno_positivo_e_negativo_danno_esiti_diversi():
    base = ritorni_antifase()
    dxy = prezzi(base)
    positiva = prezzi(list(base))            # XAUUSD sale col dollaro
    negativa = prezzi([-r for r in base])    # XAUUSD scende col dollaro
    rd = dc.ritorni_contigui(dxy)

    cal_p = dc.calibra(rd, dc.ritorni_contigui(positiva), "XAUUSD")
    cal_n = dc.calibra(rd, dc.ritorni_contigui(negativa), "XAUUSD")

    assert cal_p.applicabile and cal_n.applicabile
    assert cal_p.segno == "positivo" and cal_n.segno == "negativo"
    segnale = {"asset": "XAUUSD", "direzione": "LONG", "sessione": "tutte", "timeframe": "H1"}
    es_p = dc.conferma(segnale, cal_p, rd)
    es_n = dc.conferma(segnale, cal_n, rd)
    assert es_p["esito"] == "favorevole"
    assert es_n["esito"] == "sfavorevole"
    assert es_p["blocca"] is False and es_n["blocca"] is False


def test_direzione_short_inverte_la_conferma():
    base = ritorni_antifase()
    rd = dc.ritorni_contigui(prezzi(base))
    cal = dc.calibra(rd, dc.ritorni_contigui(prezzi(list(base))), "XAUUSD")
    segnale = {"asset": "XAUUSD", "direzione": "SHORT", "sessione": "tutte", "timeframe": "H1"}
    assert dc.conferma(segnale, cal, rd)["esito"] == "sfavorevole"


# (b) CAMPIONE SOTTO SOGLIA: nessuna componente, nessun blocco.
def test_campione_sotto_soglia_non_si_applica_e_non_blocca():
    base = ritorni_antifase(12, ultimo=0.01)
    rd = dc.ritorni_contigui(prezzi(base))
    ra = dc.ritorni_contigui(prezzi(list(base)))
    cal = dc.calibra(rd, ra, "XAUUSD")
    assert cal.applicabile is False
    assert cal.n < dc.CAMPIONE_MINIMO
    es = dc.conferma({"asset": "XAUUSD", "direzione": "LONG"}, cal, rd)
    assert es["esito"] == "non disponibile"
    assert es["blocca"] is False


# (c) SIMBOLO ASSENTE: None, e nessun blocco.
def test_simbolo_assente_ritorna_none_e_non_blocca():
    feed = feed_finto({})
    assert dc.rileva_fonte_dxy(feed, ora=ORA) is None
    es = dc.valuta_segnale(
        {"asset": "XAUUSD", "direzione": "LONG", "sessione": "tutte", "timeframe": "H1"},
        feed=feed, ora=ORA)
    assert es["fonte"] is None
    assert es["esito"] == "non disponibile"
    assert es["blocca"] is False


# (d) SERIE REALE, SOLA LETTURA: stampa il numero confrontabile con +0,156.
def test_serie_reale_usdx_stampa_il_numero_misurato():
    try:
        feed = dc.feed_demo
        dxy = dc.carica_serie(feed, "USDX")
        xau = dc.carica_serie(feed, "XAUUSD")
    except Exception as exc:  # ponte spento: la prova si salta, non inventa numeri
        pytest.skip("ponte demo non raggiungibile in sola lettura: %s" % exc)
    if not dxy or not xau:
        pytest.skip("il terminale non ha dato candele USDX/XAUUSD")

    n_naive, rho_naive = dc.misura_confronto_storico(dxy, xau)
    n_h1, rho_h1 = dc.misura_contigua(dxy, xau)
    print("\nMISURA REALE (MetaQuotes-Demo, sola lettura):")
    print("  USDX/XAUUSD metodo storico (49 ritorni, buchi inclusi): n=%d rho=%+.4f" % (n_naive, rho_naive))
    print("  USDX/XAUUSD solo passi H1 veri:                        n=%d rho=%+.4f" % (n_h1, rho_h1))
    assert n_naive >= 2 and n_h1 >= 2
    assert -1.0 <= rho_naive <= 1.0 and -1.0 <= rho_h1 <= 1.0
    # La conferma non blocca mai, anche se la correlazione e' sfavorevole.
    es = dc.valuta_segnale({"asset": "XAUUSD", "direzione": "LONG"}, feed=feed)
    assert es["blocca"] is False


def test_falso_amico_usdx_non_e_indice_dollaro():
    falso = {"nome": "USDX", "descrizione": "SGI Enhanced Core ETF",
             "percorso": "Nasdaq\\ETF\\USDX", "tipo": "other"}
    feed = feed_finto({"USDX": prezzi(ritorni_antifase())}, [falso])
    assert dc.rileva_fonte_dxy(feed, ora=ORA) is None


def test_simbolo_presente_ma_senza_tick_live_non_usato():
    vecchia = prezzi(ritorni_antifase(), t_fine=ORA - 10 * PASSO)
    feed = feed_finto({"DXY": vecchia}, [SIMBOLO_DXY_REALE])
    diag: list[str] = []
    assert dc.rileva_fonte_dxy(feed, ora=ORA, diagnostico=diag) is None
    assert any("fresco" in m or "tick" in m for m in diag)


def test_proxy_euro_sale_dollaro_si_indebolisce():
    n = 60
    ts = [ORA - (n - i) * PASSO for i in range(n + 1)]
    piatti = {t: 1.1000 for t in ts}
    eur = dict(piatti)
    eur[ts[-1]] = eur[ts[-2]] * 1.005          # EURUSD +0,5%
    jpy = dict(piatti)
    jpy[ts[-1]] = jpy[ts[-2]] * 1.005          # USDJPY +0,5% = dollaro forte
    feed = feed_finto({
        "EURUSD": eur, "USDJPY": jpy, "GBPUSD": piatti,
        "USDCHF": piatti, "AUDUSD": piatti, "USDCAD": piatti,
    })
    rp, fonte = dc.ritorni_proxy(feed, ora=ORA)
    assert fonte is not None and fonte.tipo == "proxy"
    assert rp[-1][1] < 0      # solo euro su: il paniere dice dollaro debole
    rp2, _ = dc.ritorni_proxy(feed_finto({
        "EURUSD": piatti, "USDJPY": jpy, "GBPUSD": piatti,
        "USDCHF": piatti, "AUDUSD": piatti, "USDCAD": piatti,
    }), ora=ORA)
    assert rp2[-1][1] > 0     # solo USDJPY su: dollaro forte
    assert fonte.copertura >= dc.COPERTURA_MINIMA_PROXY


def test_copertura_del_proxy_e_uno_con_tutte_le_gambe():
    """I pesi dichiarati sommano 1,026: la copertura non puo' superare 1."""
    n = 60
    ts = [ORA - (n - i) * PASSO for i in range(n + 1)]
    piatti = {t: 1.1000 for t in ts}
    feed = feed_finto({g: piatti for g in dc.PESI_PROXY})
    _, fonte = dc.ritorni_proxy(feed, ora=ORA)
    assert fonte is not None
    assert abs(fonte.copertura - 1.0) < 1e-9
    assert abs(sum(fonte.pesi.values()) - 1.0) < 1e-9


def test_proxy_con_meno_di_quattro_gambe_non_usato():
    """Con tre majors soli l'euro pesa il 69%: il proxy si rifiuta."""
    n = 60
    ts = [ORA - (n - i) * PASSO for i in range(n + 1)]
    piatti = {t: 1.1000 for t in ts}
    feed = feed_finto({g: piatti for g in ("EURUSD", "USDJPY", "GBPUSD")})
    rp, fonte = dc.ritorni_proxy(feed, ora=ORA)
    assert rp == [] and fonte is None


def test_segno_instabile_non_si_applica():
    n = 80
    metà = n // 2
    base = [0.005 + 0.002 * math.sin(i * 0.7) for i in range(n)]
    # Prima meta' il dollaro e l'oro si muovono insieme, seconda meta' si oppongono.
    xau = base[:metà] + [-r for r in base[metà:]]
    rd = dc.ritorni_contigui(prezzi(base))
    ra = dc.ritorni_contigui(prezzi(xau))
    cal = dc.calibra(rd, ra, "XAUUSD")
    assert cal.applicabile is False
    es = dc.conferma({"asset": "XAUUSD", "direzione": "LONG"}, cal, rd)
    assert es["esito"] == "non disponibile" and es["blocca"] is False


def test_buchi_non_diventano_ritorni_h1():
    # Serie bucata come USDX: 3 giorni di buchi fra barre consecutive.
    ts = [ORA - i * 3 * PASSO for i in range(60)][::-1]
    serie = {t: 100.0 + i for i, t in enumerate(ts)}
    contigui = dc.ritorni_contigui(serie)
    n_naive, _ = dc.misura_confronto_storico(serie, dict(serie))
    assert len(contigui) == 0
    assert n_naive > 0   # il vecchio metodo li avrebbe contati come "H1"


def test_sessione_filtra_il_campione():
    n = 240
    ts = [ORA - (n - i) * PASSO for i in range(n + 1)]
    dxy = {ts[0]: 100.0}
    xau = {ts[0]: 50.0}
    for i, t in enumerate(ts[1:]):
        r = 0.002 * math.sin(i * 0.7)
        dxy[t] = dxy[ts[i]] * (1.0 + r)
        ora_locale = datetime.fromtimestamp(t, tz=timezone.utc).hour
        xau[t] = xau[ts[i]] * (1.0 + (r if 7 <= ora_locale < 12 else 0.0))

    def sessione(t: int) -> str:
        h = datetime.fromtimestamp(t, tz=timezone.utc).hour
        if 7 <= h < 12:
            return "londra"
        return "asia"

    rd = dc.ritorni_contigui(dxy)
    ra = dc.ritorni_contigui(xau)
    buona = dc.calibra(rd, ra, "EURUSD", sessione="londra", classifica_sessione=sessione)
    cattiva = dc.calibra(rd, ra, "EURUSD", sessione="asia", classifica_sessione=sessione)
    assert buona.applicabile and buona.n >= dc.CAMPIONE_MINIMO
    assert cattiva.applicabile is False


@pytest.mark.parametrize("esito", ["favorevole", "sfavorevole", "neutro", "non disponibile"])
def test_conferma_non_blocca_mai(esito):
    cal = dc.Calibrazione(asset="XAUUSD", sessione="tutte", finestra=60, n=60,
                         valore=0.5, segno="positivo", stabile=True, applicabile=True,
                         motivo="")
    rd = [(ORA, 0.02 if esito == "favorevole" else 0.0)]
    segnale = {"asset": "XAUUSD", "direzione": "LONG"}
    out = dc.conferma(segnale, cal, rd)
    assert out["blocca"] is False
