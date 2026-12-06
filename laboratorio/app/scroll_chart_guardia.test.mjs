import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function prepara(pagina){
  return pagina.evaluate(() => {
    // Dati minimi per avere un grafico e poter aprire un trade.
    const t0=Date.UTC(2026,9,25,8,0,0);
    rows=[]; for(let i=0;i<120;i++){ const p=4000+i*0.1; rows.push({date:new Date(t0+i*60000).toISOString(),open:p,high:p+1,low:p-1,close:p+0.2,volume:10}); }
    baseRows=rows; idx=rows.length-1; viewEnd=rows.length; currentAssetKey='XAUUSD';
    const sel=document.getElementById('market'); if(sel) sel.value='XAUUSD';
    liveModeActive=false; liveReplayActive=false; mt5Connected=false;
    positions.length=0; trades.length=0; equity=[10000]; if($('capital')) $('capital').value='10000';
    if($('sl')) $('sl').value='';
    if($('tp')) $('tp').value='';
    draw(); update();
    const wrap=document.querySelector('.chartWrap');
    const r=wrap.getBoundingClientRect();
    return {scrollH:document.documentElement.scrollHeight, vh:window.innerHeight, wrapTop:r.top, wrapBottom:r.bottom, wrapH:r.height};
  });
}

test('BUY non scrolla la pagina quando il grafico e gia in zona (bug 34C)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const prep = await prepara(pagina);
    // Metto la pagina in una posizione dove il grafico e gia visibile (top).
    const prima = await pagina.evaluate(() => { window.scrollTo(0,0); return window.scrollY; });
    assert.equal(prima, 0);
    const r = await pagina.evaluate(async () => {
      const y0 = window.scrollY;
      document.getElementById('buyBtn').click();
      // aspetta eventuale smooth scroll
      await new Promise(res=>setTimeout(res, 500));
      const pos = positions.length;
      const entry = positions[0] ? positions[0].entry : null;
      return {y0, y1: window.scrollY, pos, entry};
    });
    console.log('BUY scroll:', JSON.stringify(r), 'prep:', JSON.stringify(prep));
    assert.equal(r.pos, 1, 'il BUY deve aprire una posizione');
    assert.ok(Number.isFinite(r.entry) && r.entry > 0, 'entry valida');
    assert.equal(r.y1, r.y0, 'dopo BUY la pagina non deve scrollare se il grafico e gia in zona');
    const errGravi = errori.filter(e=>!/favicon|ResizeObserver|chart/i.test(String(e)));
    assert.deepEqual(errGravi, []);
  } finally { await browser.close(); }
});

test('scrollToChart non esplicito non muove la pagina anche se il grafico e fuori vista', async () => {
  const {browser, pagina} = await apriApp();
  try{
    await prepara(pagina);
    const r = await pagina.evaluate(async () => {
      window.scrollTo(0, document.documentElement.scrollHeight);
      await new Promise(res=>setTimeout(res, 100));
      const y0 = window.scrollY;
      const wrap=document.querySelector('.chartWrap');
      const rectBefore=wrap.getBoundingClientRect();
      scrollToChart(); // non esplicito
      await new Promise(res=>setTimeout(res, 500));
      return {y0, y1: window.scrollY, chartTopBefore: rectBefore.top, chartBottomBefore: rectBefore.bottom, vh: window.innerHeight};
    });
    console.log('non esplicito fuori vista:', JSON.stringify(r));
    assert.ok(r.y0 > 100, 'precondizione: pagina scrollata in basso');
    assert.equal(r.y1, r.y0, 'chiamata non esplicita non deve scrollare verso il grafico');
  } finally { await browser.close(); }
});

test('scrollToChart(true) non scrolla se grafico gia visibile, ma scrolla se fuori vista', async () => {
  const {browser, pagina} = await apriApp();
  try{
    await prepara(pagina);
    const r = await pagina.evaluate(async () => {
      // caso 1: grafico gia visibile (lo metto in vista, poi chiedo scroll esplicito)
      const wrap=document.querySelector('.chartWrap');
      wrap.scrollIntoView({block:'center'});
      await new Promise(res=>setTimeout(res, 100));
      const yVis0 = window.scrollY;
      scrollToChart(true);
      await new Promise(res=>setTimeout(res, 500));
      const yVis1 = window.scrollY;

      // caso 2: grafico fuori vista (utente in basso)
      window.scrollTo(0, document.documentElement.scrollHeight);
      await new Promise(res=>setTimeout(res, 100));
      const yOut0 = window.scrollY;
      const rectBefore = document.querySelector('.chartWrap').getBoundingClientRect();
      scrollToChart(true);
      await new Promise(res=>setTimeout(res, 500));
      const yOut1 = window.scrollY;
      const rectAfter = document.querySelector('.chartWrap').getBoundingClientRect();
      const vh = window.innerHeight;
      const visibleH = Math.max(0, Math.min(rectAfter.bottom, vh) - Math.max(rectAfter.top, 0));
      return {yVis0,yVis1,yOut0,yOut1,chartTopBefore:rectBefore.top,chartTopAfter:rectAfter.top,visibleH,chartH:rectAfter.height};
    });
    console.log('esplicito:', JSON.stringify(r));
    assert.equal(r.yVis1, r.yVis0, 'esplicito ma grafico gia visibile: non deve scrollare');
    assert.ok(r.yOut0 > 100, 'precondizione: pagina scrollata in basso');
    assert.notEqual(r.yOut1, r.yOut0, 'esplicito e grafico fuori vista: deve scrollare verso il grafico');
    assert.ok(r.visibleH >= r.chartH * 0.5, 'dopo scroll esplicito il grafico deve essere in zona');
  } finally { await browser.close(); }
});
