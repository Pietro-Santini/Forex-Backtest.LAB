# -*- coding: utf-8 -*-
"""Calcola MFE/MAE per la baseline broker MetaQuotes (MSG-0119).

- Legge SOLO il grezzo baseline (non lo modifica).
- Scarica M1 da /registratore/csv (copy_rates_range) con autocalibrazione finestra.
- Scrive risultato accanto al grezzo.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
import urllib.parse
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

from mfe_mae_m1 import calcola_mfe_mae_autocalibrato  # noqa: E402

RAW_DEFAULT = QUI / 'risultati' / 'STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json'
OUT_DEFAULT = QUI / 'risultati' / 'MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json'
FEED_DEFAULT = 'http://127.0.0.1:8001'


def fetch_csv(feed_base: str, symbol: str, da_ms: int, a_ms: int, timeout: int = 20) -> str:
    params = {
        'asset': symbol,
        'simbolo': symbol,
        'tipo': 'mt5',
        'cosa': 'candele',
        'da_ms': str(int(da_ms)),
        'a_ms': str(int(a_ms)),
    }
    url = feed_base.rstrip('/') + '/registratore/csv?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', errors='ignore')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw', default=str(RAW_DEFAULT))
    ap.add_argument('--out', default=str(OUT_DEFAULT))
    ap.add_argument('--feed', default=str(FEED_DEFAULT))
    ap.add_argument('--limit', type=int, default=0, help='0 = tutti')
    args = ap.parse_args()

    raw_path = Path(args.raw)
    raw = json.loads(raw_path.read_text(encoding='utf-8'))
    rows = raw if isinstance(raw, list) else raw.get('deals') or raw.get('rows') or []
    if args.limit and args.limit > 0:
        rows = rows[:args.limit]

    # misura offset feed una volta (per dichiararlo)
    utc_offset = None
    try:
        info = json.loads(urllib.request.urlopen(args.feed.rstrip('/') + '/history?symbol=XAUUSD&timeframe=M1&count=1', timeout=10).read().decode('utf-8'))
        utc_offset = info.get('utc_offset_seconds_applied')
    except Exception as e:
        utc_offset = {'errore_misura': str(e)}

    risultati = []
    motivi = Counter()
    stati = Counter()

    for i, r in enumerate(rows, 1):
        trade = {
            'side': r.get('side'),
            'timeOpen': r.get('timeOpen'),
            'timeClose': r.get('timeClose'),
            'entry': r.get('priceOpen'),
            'positionId': r.get('positionId'),
            'symbol': r.get('symbol'),
        }
        symbol = r.get('symbol') or 'XAUUSD'

        def _fetch(da_ms, a_ms, _symbol=symbol):
            return fetch_csv(args.feed, _symbol, da_ms, a_ms)

        try:
            res = calcola_mfe_mae_autocalibrato(
                trade,
                _fetch,
                sorgente=f'registratore/csv mt5 ({args.feed})',
                utc_offset_seconds_applied=utc_offset,
            )
        except Exception as e:
            res = {
                'stato': 'non_calcolabile',
                'motivo': f'errore fetch/calcolo: {type(e).__name__}: {e}',
                'mfe': None,
                'mae': None,
                'candele_n': 0,
                'sorgente': f'registratore/csv mt5 ({args.feed})',
            }
        rec = {
            'positionId': r.get('positionId'),
            'symbol': r.get('symbol'),
            'side': r.get('side'),
            'timeOpen': r.get('timeOpen'),
            'timeClose': r.get('timeClose'),
            'priceOpen': r.get('priceOpen'),
            'priceClose': r.get('priceClose'),
            'profit': r.get('profit'),
            'volume': r.get('volume'),
            'mfe_mae': res,
        }
        risultati.append(rec)
        stati[res.get('stato') or 'sconosciuto'] += 1
        if res.get('stato') != 'calcolato':
            motivi[res.get('motivo') or 'motivo mancante'] += 1
        if i % 100 == 0:
            print(f'... {i}/{len(rows)}', dict(stati), flush=True)

    out = {
        'generato_utc': datetime.now(timezone.utc).isoformat(),
        'fonte_dati': str(raw_path),
        'fonte_candele': f'registratore/csv mt5 ({args.feed}) cosa=candele M1 copy_rates_range',
        'nota': 'MFE/MAE calcolati da candele M1; NON inferiti. Autocalibrazione finestra attiva (misura scarto, retry, verifica).',
        'utc_offset_seconds_applied_feed': utc_offset,
        'baseline_n': len(rows),
        'calcolati_n': stati.get('calcolato', 0),
        'non_calcolabili_n': len(rows) - stati.get('calcolato', 0),
        'stati': dict(stati),
        'motivi_non_calcolabile': dict(motivi.most_common()),
        'risultati': risultati,
    }

    out_path = Path(args.out)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print('SCRITTO', out_path)
    print('N=', len(rows), 'calcolati=', out['calcolati_n'], 'non_calcolabili=', out['non_calcolabili_n'])
    print('stati=', dict(stati))
    print('motivi=', dict(motivi.most_common()))


if __name__ == '__main__':
    main()
