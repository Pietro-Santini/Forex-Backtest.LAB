import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('Replay/backtest: chiusura salva orario reale per journal e orario grafico nei dettagli', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const setup = `
      (() => {
        liveModeActive = true;
        liveReplayActive = true;
        fblBacktestModeAttivo = true;
        const asset = (typeof currentAssetKey !== 'undefined' && currentAssetKey) ? currentAssetKey : 'EURUSD';
        if(typeof currentAssetKey!=='undefined') currentAssetKey = asset;
        if (!Array.isArray(rows) || rows.length < 5) {
          rows = [];
          for(let i=0;i<30;i++) rows.push({time:1700000000+i*60,open:1.1,high:1.105,low:1.095,close:1.1010,date:new Date((1700000000+i*60)*1000).toISOString()});
        }
        idx = rows.length - 2;
        const chartClose = rows[idx].date;
        const chartOpen = rows[idx-2].date;
        const pos = {
          id: 123456,
          asset, side:'BUY', entry:1.1000, sl:1.0990, tp:1.1050,
          lots:0.1, risk:0, dist:0, hasRiskModel:false,
          start: idx-2,
          startTime: chartOpen,
          realOpenAt: Date.now() - 60000,
          openTF: 1,
          marginUsed: 0,
          historical: true,
          backtest: true,
          rrSl: 1.0990,
        };
        positions.length = 0;
        positions.push(pos);
        trades.length = 0;
        try{ if(typeof sessionByMode!=='undefined' && sessionByMode && sessionByMode.backtest && Array.isArray(sessionByMode.backtest.trades)) sessionByMode.backtest.trades.length = 0; }catch(e){}
        const beforeReal = Date.now();
        try { closeTrade('TP', 1.1050, pos, null, true, {chiusuraVera:true,motivoChiusura:'TP'}); } catch(e) { return {error:String(e)}; }
        const afterReal = Date.now();
        const bt = (typeof sessionByMode!=='undefined'&&sessionByMode&&sessionByMode.backtest&&Array.isArray(sessionByMode.backtest.trades)) ? sessionByMode.backtest.trades : [];
        const tr = trades[0] || bt[0] || null;
        positions.length = 0;
        return {
          chartClose,
          chartOpen,
          hasTrade: !!tr,
          closedAt: tr ? tr.closedAt : null,
          chartClosedAt: tr ? tr.chartClosedAt : null,
          realCloseAt: tr ? tr.realCloseAt : null,
          startTime: tr ? tr.startTime : null,
          historical: tr ? tr.historical : null,
          beforeReal, afterReal,
          closedAtIsChart: tr ? (tr.closedAt === chartClose) : null,
          realCloseAtIsRecent: tr ? (Number(tr.realCloseAt) >= beforeReal && Number(tr.realCloseAt) <= afterReal + 2000) : null,
        };
      })()
    `;
    const r = await valuta(pagina, setup);
    console.log('misura:', JSON.stringify(r));
    assert.ok(!r.error, 'errore: ' + r.error);
    assert.equal(r.hasTrade, true, 'trade deve essere registrato');
    assert.equal(r.historical, true);
    // orario chiusura reale per ordinamento/journal
    assert.equal(r.realCloseAtIsRecent, true, 'realCloseAt deve essere timestamp reale di chiusura');
    assert.notEqual(r.closedAt, r.chartClose, 'closedAt non deve essere il tempo grafico per replay historical');
    // dettaglio grafico preservato
    assert.equal(r.chartClosedAt, r.chartClose, 'chartClosedAt deve mantenere il tempo grafico di chiusura');
    assert.equal(r.startTime, r.chartOpen, 'startTime (apertura grafico) deve restare il tempo chart');
  } finally {
    await browser.close();
  }
});
