import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('PUNTO 66: slot duplicato (PIP) salva il backup disegni invece di uscire', async () => {
  const {browser, pagina} = await apriApp();
  const contesto = pagina.context();
  try {
    const pip = await contesto.newPage();
    await pip.route('**', r => r.request().url().startsWith('file://') ? r.continue() : r.abort());
    await pip.goto(pagina.url() + '?pipSlot=2', { waitUntil: 'domcontentloaded' });
    await pip.waitForTimeout(1500);
    const r = await pip.evaluate(() => {
      try{ localStorage.removeItem('fxbt_drawings_backup_v1'); }catch(e){}
      // assicura contesto asset/mode
      if (typeof currentAssetKey !== 'undefined' && !currentAssetKey) currentAssetKey = 'EURUSD';
      if (typeof rowsAssetKey !== 'undefined' && !rowsAssetKey) rowsAssetKey = currentAssetKey || 'EURUSD';
      drawings = [
        { id: 'pip-rect', type: 'rectangle', aIdx: 1, bIdx: 5, aPrice: 1.1, bPrice: 1.2 }
      ];
      if (typeof mirrorCurrentDrawingsIntoAssetDrawings === 'function') mirrorCurrentDrawingsIntoAssetDrawings();
      if (typeof persistDrawingsBackupNow === 'function') persistDrawingsBackupNow();
      let backup = null;
      try{ backup = JSON.parse(localStorage.getItem('fxbt_drawings_backup_v1') || 'null'); }catch(e){}
      let n = 0;
      try{
        const ad = backup && backup.assetDrawings || {};
        Object.values(ad).forEach(m=>Object.values(m||{}).forEach(l=>{ if(Array.isArray(l)) n += l.length; }));
      }catch(e){}
      const tipi = (()=>{ try{ const ad=backup.assetDrawings||{}; const out=[]; Object.values(ad).forEach(m=>Object.values(m||{}).forEach(l=>{ if(Array.isArray(l)) l.forEach(d=>d&&d.type&&out.push(d.type)); })); return out; }catch(e){ return []; } })();
      return { slot: typeof PIP_SLOT!=='undefined'?PIP_SLOT:null, backupN: n, tipi, hasKey: currentAssetKey, mode: typeof currentMode==='function'?currentMode():null };
    });
    assert.equal(r.slot, 2, 'deve essere slot duplicato');
    assert.ok(r.backupN >= 1, 'il PIP deve salvare il backup (non uscire per PIP_SLOT>0); debug=' + JSON.stringify(r));
    assert.ok(r.tipi.includes('rectangle'), 'il disegno creato sul PIP deve finire nel backup');
    await pip.close();
  } finally {
    await browser.close();
  }
});
