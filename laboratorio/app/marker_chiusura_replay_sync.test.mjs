import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('Marker replay: la chiusura usa orario grafico (chartClosedAt), non l orario reale', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const r = await valuta(pagina, `(() => {
      const t0 = Date.UTC(2026, 9, 20, 0, 0, 0);
      rows = [];
      for (let i = 0; i < 300; i++) rows.push({date:new Date(t0+i*60000).toISOString(), open:100, high:100.4, low:99.6, close:100, volume:10});
      baseRows = rows; idx = rows.length - 1;
      currentAssetKey = 'EURUSD';
      if (typeof rowsAssetKey !== 'undefined') rowsAssetKey = 'EURUSD';
      liveModeActive = false; mt5Connected = false;
      positions = []; pendingOrders = []; active = null; replayForm = null;
      positionsVisible = true;
      try { localStorage.setItem('fbl_posizioni_chiuse', '1'); } catch(e) {}
      try { localStorage.setItem('fbl_connettori', '1'); } catch(e) {}
      followLatest = false;
      visibleCount = 300; viewEnd = 300;
      trades = [{
        id:'T1', asset:'EURUSD', side:'BUY', mode:'backtest', mt5Ticket:null,
        entry:100, exit:100.2, sl:99.5, tp:100.5, rrSl:99.5, lots:0.1,
        result:'TP', pips:0, pl:5, pct:0.5, account:1000, strategy:'',
        startTime: t0 + 100*60000,
        chartClosedAt: new Date(t0 + 170*60000).toISOString(),
        closedAt: new Date().toISOString(),
        realCloseAt: Date.now(),
        historical: true, backtest: true
      }];
      draw();
      const g = chartGeometry();
      const expectedCloseIdx = rowIndexContainingTime(new Date(trades[0].chartClosedAt).getTime());
      const wrongCloseIdx = rowIndexContainingTime(new Date(trades[0].closedAt).getTime());
      const seg = (closedTradeHitSegments||[]).find(s => s && s.tradeId === 'T1');
      const expectedX = g.xLocal(expectedCloseIdx);
      const wrongX = g.xLocal(wrongCloseIdx);
      const segMaxX = seg ? Math.max(seg.x1, seg.x2) : null;
      return { hasSeg: !!seg, segMaxX, expectedCloseIdx, wrongCloseIdx, lastIdx: rows.length-1, expectedX, wrongX };
    })()`);
    console.log('misura:', JSON.stringify(r));
    assert.equal(r.hasSeg, true, 'segmento trade chiuso deve esistere');
    assert.equal(r.wrongCloseIdx, r.lastIdx, 'precondizione: closedAt reale aggancia ultima candela');
    assert.ok(Math.abs(r.expectedCloseIdx - 170) <= 1, 'precondizione: chartClosedAt = candela 170');
    const distAtteso = Math.abs(r.segMaxX - r.expectedX);
    const distSbagliato = Math.abs(r.segMaxX - r.wrongX);
    assert.ok(distAtteso < 15, 'chiusura deve essere sulla candela grafica (dist=' + distAtteso + 'px, attesoX=' + r.expectedX + ', segMaxX=' + r.segMaxX + ', wrongX=' + r.wrongX + ')');
    assert.ok(distSbagliato > 100, 'chiusura NON deve essere sull ultima candela/orario reale (dist=' + distSbagliato + 'px)');
  } finally {
    await browser.close();
  }
});
