import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('P/L live in replay+modalità backtest conta solo posizioni backtest (non MT5 live real-time)', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const setup = `
      (() => {
        liveModeActive = true;
        liveReplayActive = true;
        fblBacktestModeAttivo = true;
        mt5Connected = true; // posizioni MT5 real-time live presenti
        const asset = (typeof currentAssetKey !== 'undefined' && currentAssetKey) ? currentAssetKey : 'EURUSD';
        // garantisci un prezzo corrente valido
        if (!Array.isArray(rows) || rows.length === 0) {
          rows = [{time:1700000000,open:1.1,high:1.2,low:1.0,close:1.1010}];
        } else {
          rows[rows.length-1] = Object.assign({}, rows[rows.length-1], {close: 1.1010});
        }
        idx = rows.length - 1;
        const px = (typeof currentPrice==='function') ? currentPrice() : (rows[idx] ? rows[idx].close : null);
        const entryBt = Number.isFinite(px) ? px - 0.0010 : 1.1000;
        positions.length = 0;
        // posizione MT5 live real-time (NON historical, ticket reale) => deve essere esclusa dal P/L globale in replay+backtest
        positions.push({id:'mt5real', side:'BUY', entry:1.1000, lots:1, asset, mt5Ticket: 99999, historical:false});
        // posizione aperta in backtest/replay (historical) => deve contare
        positions.push({id:'bt1', side:'BUY', entry:entryBt, lots:1, asset, historical:true});
        const out = {
          px,
          refMt5: (typeof isMt5ReferenceOnly==='function') ? isMt5ReferenceOnly(positions[0]) : null,
          plBacktest: (typeof calculateForexPL==='function' && Number.isFinite(px)) ? calculateForexPL('BUY', entryBt, px, 1, asset) : null,
          plMt5: (typeof calculateForexPL==='function' && Number.isFinite(px)) ? calculateForexPL('BUY', 1.1000, px, 1, asset) : null,
          plTot: (typeof computeTotalLivePL==='function') ? computeTotalLivePL() : 'NO',
          plFloat: (typeof floatingPL==='function') ? floatingPL() : 'NO'
        };
        // caso 2: solo posizione MT5 reale, nessuna posizione backtest
        const saved = positions.slice();
        positions.length = 0; positions.push(saved[0]);
        out.plTotSoloMt5 = (typeof computeTotalLivePL==='function') ? computeTotalLivePL() : 'NO';
        out.plFloatSoloMt5 = (typeof floatingPL==='function') ? floatingPL() : 'NO';
        positions.length = 0; saved.forEach(p=>positions.push(p));
        // pulizia minima
        liveModeActive = false; liveReplayActive = false; fblBacktestModeAttivo = false; mt5Connected = false;
        return out;
      })()
    `;
    const r = await valuta(pagina, setup);
    console.log('misura:', JSON.stringify(r));
    assert.ok(Number.isFinite(r.px), 'serve prezzo valido per misurare, px=' + r.px);
    assert.equal(r.refMt5, false, 'la posizione MT5 deve essere reale (non reference-only) in questo scenario');
    // caso 2: solo MT5 reale, nessuna posizione backtest => P/L globale 0.00 / 0
    assert.equal(r.plTotSoloMt5 === 0 || r.plTotSoloMt5 === null, true,
      'computeTotalLivePL replay+backtest mode: senza posizioni backtest deve essere 0 (non P/L MT5 reale). got=' + r.plTotSoloMt5);
    assert.equal(r.plFloatSoloMt5 === 0 || r.plFloatSoloMt5 === null, true,
      'floatingPL replay+backtest mode: senza posizioni backtest deve essere 0. got=' + r.plFloatSoloMt5);
    // caso 1: con posizione backtest presente conta solo quella (non somma MT5)
    if (Number.isFinite(r.plBacktest) && Math.abs(r.plBacktest) > 0.0001) {
      assert.ok(Number.isFinite(r.plTot), 'computeTotalLivePL deve dare un numero. got=' + r.plTot);
      // deve essere uguale al solo P/L backtest, NON backtest+MT5
      assert.ok(Math.abs(r.plTot - r.plBacktest) < 0.01,
        'P/L globale deve contare SOLO posizione backtest ('+r.plBacktest+') e non includere MT5 ('+r.plMt5+'). got=' + r.plTot);
    }
  } finally {
    await browser.close();
  }
});
