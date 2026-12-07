import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('Replay+backtest: bosAutoApriOpsSetup apre posizione simulata anche senza MT5 demo connesso', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const setup = `
      (() => {
        liveModeActive = true;
        liveReplayActive = true;
        fblBacktestModeAttivo = true;
        mt5Connected = false;
        mt5AccountInfo = null;
        try{ localStorage.setItem('fbl_replay_auto_bot','1'); }catch(e){}
        let asset = (typeof currentAssetKey !== 'undefined' && currentAssetKey) ? currentAssetKey : 'EURUSD';
        if(typeof currentAssetKey!=='undefined') currentAssetKey = asset;
        const mkt = document.getElementById('market'); if(mkt && !mkt.value) { try{ mkt.value = asset; }catch(e){} }
        if (!Array.isArray(rows) || rows.length < 5) {
          rows = [];
          for(let i=0;i<30;i++) rows.push({time:1700000000+i*60,open:1.1,high:1.105,low:1.095,close:1.1010});
        }
        idx = rows.length - 2;
        const p = {autoOpenDemo:true, lots:0.1};
        const st = {ops:[]};
        positions.length = 0;
        const before = positions.length;
        const entry = 1.1010, sl = 1.0990, tp = 1.1050;
        const setupId = 't_setup';
        st.ops.push({setupId, dir:1, type:'buy', nome:'TEST', entry, sl, tp, rr:2, conferma:'TEST', entryMode:'market', i:idx, autoOpenAttempted:false, indicatore:'pullback'});
        try { bosAutoApriOpsSetup(st,p,setupId,idx); } catch(e) { return {error:String(e)}; }
        const after = positions.length;
        const pos = positions[0] || null;
        positions.length = 0; liveModeActive=false; liveReplayActive=false; fblBacktestModeAttivo=false;
        return {before, after, pos: pos ? {historical:pos.historical, backtest:pos.backtest, side:pos.side, entry:pos.entry, bosAuto:pos.bosAuto} : null,
          bloccato: (typeof fblReplayAutoBotBloccato==='function'?fblReplayAutoBotBloccato():null),
          puoDemo: (typeof bosPuoAutoAprireDemo==='function'?bosPuoAutoAprireDemo(p):null)};
      })()
    `;
    const r = await valuta(pagina, setup);
    console.log('misura:', JSON.stringify(r));
    assert.ok(!r.error, 'errore setup: ' + r.error);
    assert.equal(r.bloccato, false, 'toggle auto-bot ON non deve bloccare');
    assert.equal(r.after, 1, 'deve aprire 1 posizione simulata in replay+backtest (anche senza MT5 demo). got=' + r.after + ' puoDemo=' + r.puoDemo);
    assert.equal(r.pos?.historical, true);
    assert.equal(r.pos?.backtest, true);
  } finally {
    await browser.close();
  }
});
