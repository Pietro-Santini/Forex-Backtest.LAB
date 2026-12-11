"""Tiene la finestra di MetaTrader 5 ridotta a icona mentre gira il collaudo.

PERCHE' (8 dicembre 2026, chiesto dal proprietario). A ogni collaudo la finestra di MT5
saltava in primo piano e copriva quello che stava facendo: «tienila nascosta come icona,
sempre, perche' ogni volta che fai il collaudo viene mostrata e da' fastidio».

Non e' colpa dei banchi: usano un MetaTrader5 finto e non aprono niente. E' `mt5.initialize()`
sul terminale GIA' aperto che lo porta in primo piano, e succede a ogni passo che tocca il
ponte. Per questo non basta ridurla una volta alla fine: serve qualcuno che la rimetta giu'
ogni volta che risale. Da qui `sorveglia`, che gira per tutta la durata del collaudo.

RIDOTTA A ICONA, NON NASCOSTA. Windows sa anche togliere una finestra del tutto, ma allora
sparirebbe pure dalla barra delle applicazioni e il proprietario non la ritroverebbe piu' senza
chiudere il programma. Ridotta a icona resta sua: un clic e torna. Il banco tiene ferma questa
scelta.

Non chiude MT5, non tocca il conto, non manda ordini. Sposta solo una finestra.

UNA VOLTA SOLA PER FINESTRA (11 dicembre 2026, chiesto dal proprietario). All'inizio il
sorvegliante ributtava giu' la finestra ogni volta che risaliva, per tutta la durata del
collaudo: comodo quando e' MT5 a risalire da solo, fastidioso quando e' il proprietario ad
aprirla a mano per guardarci dentro - gli spariva sotto le dita. Non si puo' distinguere le due
cause (Windows non dice chi ha alzato una finestra), quindi la regola e' un'altra: ogni finestra
(hwnd) si tocca una volta sola per corsa di `sorveglia`. La prima volta che sale, giu' va; da
quel momento in poi, qualunque cosa la rialzi, resta dov'e'.
"""
from __future__ import annotations

import argparse
import ctypes
import sys
import time
from ctypes import wintypes

PROGRAMMA = "terminal64.exe"
SW_SHOWMINNOACTIVE = 7

if sys.platform == "win32":
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    psapi = ctypes.windll.psapi
else:  # il collaudo gira anche su Linux, in GitHub: li' MT5 non esiste e non si fa niente
    user32 = kernel32 = psapi = None


def _nome_processo(pid: int) -> str:
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not h:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(512)
        n = wintypes.DWORD(512)
        if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)):
            return buf.value.rsplit("\\", 1)[-1].lower()
        return ""
    finally:
        kernel32.CloseHandle(h)


def finestre_mt5() -> list[int]:
    """Le finestre di primo livello del terminale MT5, visibili."""
    if user32 is None:
        return []
    trovate: list[int] = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visita(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if _nome_processo(pid.value) == PROGRAMMA:
            trovate.append(hwnd)
        return True

    user32.EnumWindows(visita, 0)
    return trovate


def riduci_a_icona() -> int:
    """Riduce a icona ogni finestra di MT5 non gia' ridotta. Ritorna quante ne ha toccate."""
    if user32 is None:
        return 0
    n = 0
    for hwnd in finestre_mt5():
        if not user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, SW_SHOWMINNOACTIVE)
            n += 1
    return n


def riduci_non_ancora_toccate(hwnds, toccate: set, iconica, riduci) -> int:
    """Riduce a icona solo le finestre MAI toccate finora in questa corsa di sorveglianza.

    Una finestra entra in `toccate` alla prima riduzione e ci resta: se risale dopo (il
    proprietario la riapre, o MT5 la rialza da solo) non viene piu' ributtata giu'.
    `iconica(hwnd)` e `riduci(hwnd)` sono iniettate per il banco di prova.
    """
    n = 0
    for hwnd in hwnds:
        if hwnd in toccate:
            continue
        if not iconica(hwnd):
            riduci(hwnd)
            n += 1
        toccate.add(hwnd)
    return n


def sorveglia(secondi: float, intervallo: float = 1.5) -> int:
    """Ributta giu' ogni finestra MT5 la prima volta che la vede su, mai una seconda."""
    if user32 is None:
        return 0
    fine = time.time() + secondi
    toccate: set[int] = set()
    totale = 0
    while time.time() < fine:
        totale += riduci_non_ancora_toccate(
            finestre_mt5(), toccate, user32.IsIconic, lambda h: user32.ShowWindow(h, SW_SHOWMINNOACTIVE)
        )
        time.sleep(intervallo)
    return totale


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Tiene MT5 ridotta a icona.")
    s = p.add_subparsers(dest="cosa", required=True)
    s.add_parser("riduci", help="una volta sola")
    s.add_parser("quante", help="quante finestre di MT5 sono aperte adesso")
    v = s.add_parser("sorveglia", help="la rimette giu' ogni volta che risale")
    v.add_argument("--secondi", type=float, default=3600)
    a = p.parse_args(argv)

    if a.cosa == "quante":
        print(len(finestre_mt5()))
    elif a.cosa == "riduci":
        print(riduci_a_icona())
    else:
        print(sorveglia(a.secondi))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
