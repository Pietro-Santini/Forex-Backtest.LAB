import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function prepara(pagina){
  await pagina.waitForTimeout(1500);
  await pagina.evaluate(() => {
    // garantisce che c'è abbastanza contenuto da poter scrollare
    const b = document.querySelector('.chartWrap');
    if(b){ b.style.minHeight = '700px'; }
    // forza layout stabile
    window.scrollTo(0,0);
  });
}

test('BUY non deve scrollare il grafico (pannello/ingresso gia in zona)', async () => {
  const {browser, pagina} = await apriApp();
  try{
    await prepara(pagina);
    // porta grafico in vista, poi scrolla giù un po' per simulare utente su altro pannello
    const r = await pagina.evaluate(async () => {
      const buy = document.getElementById('buyBtn') || document.querySelector('[data-side="buy"]');
      const wrap=document.querySelector('.chartWrap');
      // mettiamo utente "sopra" al grafico già visibile
      wrap.scrollIntoView({block:'center'});
      await new Promise(res=>setTimeout(res, 100));
      const y0 = window.scrollY;
      // simula click buy (se esiste) oppure chiama la funzione buy diretta
      if(buy) buy.click(); else if(typeof openMarketTrade==='function') openMarketTrade('buy');
      await new Promise(res=>setTimeout(res, 400));
      return {y0, y1: window.scrollY, pos: Array.isArray(positions)?positions.length:-1};
    });
    console.log('buy scroll:', JSON.stringify(r));
    // l'utente non deve essere sbalzato: scroll invariato (o quasi, tolleranza 2px)
    assert.ok(Math.abs(r.y1 - r.y0) <= 2, 'dopo ingresso BUY la pagina non deve scrollare (y0='+r.y0+' y1='+r.y1+')');
  } finally { await browser.close(); }
});

test('scrollToChart() non esplicito non scrolla anche se grafico fuori vista', async () => {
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

      // caso 2: grafico fuori vista (utente in basso) - forza fuori vista con spacer
      let spacer=document.getElementById('__test_spacer_scroll');
      if(!spacer){ spacer=document.createElement('div'); spacer.id='__test_spacer_scroll'; spacer.style.height='2000px'; document.body.prepend(spacer); }
      window.scrollTo(0, 2000);
      await new Promise(res=>setTimeout(res, 120));
      const yOut0 = window.scrollY;
      const rectBefore = document.querySelector('.chartWrap').getBoundingClientRect();
      const vh0 = window.innerHeight;
      const visibleBefore = Math.max(0, Math.min(rectBefore.bottom, vh0) - Math.max(rectBefore.top, 0));
      const chartHBefore = rectBefore.height;
      scrollToChart(true);
      await new Promise(res=>setTimeout(res, 700));
      const yOut1 = window.scrollY;
      const rectAfter = document.querySelector('.chartWrap').getBoundingClientRect();
      const vh = window.innerHeight;
      const visibleH = Math.max(0, Math.min(rectAfter.bottom, vh) - Math.max(rectAfter.top, 0));
      return {yVis0,yVis1,yOut0,yOut1,chartTopBefore:rectBefore.top,chartTopAfter:rectAfter.top,visibleH,chartH:rectAfter.height,visibleBefore,chartHBefore};
    });
    console.log('esplicito:', JSON.stringify(r));
    assert.equal(r.yVis1, r.yVis0, 'esplicito ma grafico gia visibile: non deve scrollare');
    assert.ok(r.yOut0 > 100, 'precondizione: pagina scrollata in basso');
    assert.ok(r.visibleBefore < r.chartHBefore * 0.5, 'precondizione: grafico realmente fuori vista (vis='+r.visibleBefore+' h='+r.chartHBefore+')');
    assert.notEqual(r.yOut1, r.yOut0, 'esplicito e grafico fuori vista: deve scrollare verso il grafico');
    assert.ok(r.visibleH >= r.chartH * 0.5, 'dopo scroll esplicito il grafico deve essere in zona');
  } finally { await browser.close(); }
});
